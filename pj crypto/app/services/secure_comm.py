"""TP6 — Secure Communications backend.

Provides:
  • TCP/IP secured channel (socket + ssl)
  • Bluetooth RFCOMM stub (requires pybluez)
  • UDP Wi-Fi chat with AES-GCM
  • Paillier homomorphic e-voting
"""
import socket
import ssl
import threading
import json
import os
import time
import hashlib
import base64
import ipaddress
from dataclasses import dataclass, field
from typing import Optional, Callable
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import rsa, padding as asym_padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.backends import default_backend
from cryptography.x509 import (
    CertificateBuilder, Name, NameAttribute,
    BasicConstraints, SubjectAlternativeName,
    DNSName, IPAddress,
)
from cryptography.x509.oid import NameOID
import datetime


# ═══════════════════════════════════════════════════════
#  DATACLASSES
# ═══════════════════════════════════════════════════════

@dataclass
class CommResult:
    success: bool = True
    message: str = ""
    data: dict = field(default_factory=dict)


# ═══════════════════════════════════════════════════════
#  CERTIFICATE GENERATION (self-signed for demo)
# ═══════════════════════════════════════════════════════

def generate_self_signed_cert(cert_dir: str = ".certs",
                              force_regen: bool = False) -> tuple[str, str]:
    """Generate a self-signed certificate + private key for TLS.

    The certificate includes SAN entries for localhost, 127.0.0.1,
    and the machine's current LAN IP so that TLS works across
    different machines on the same network.
    """
    cert_path = os.path.join(cert_dir, "server.pem")
    key_path = os.path.join(cert_dir, "server-key.pem")
    os.makedirs(cert_dir, exist_ok=True)

    if not force_regen and os.path.exists(cert_path) and os.path.exists(key_path):
        return cert_path, key_path

    # Delete old certs if regenerating
    for p in (cert_path, key_path):
        if os.path.exists(p):
            os.remove(p)

    key = rsa.generate_private_key(
        public_exponent=65537, key_size=2048, backend=default_backend()
    )

    local_ip = get_local_ip()

    subject = issuer = Name([
        NameAttribute(NameOID.COUNTRY_NAME, "DZ"),
        NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Algiers"),
        NameAttribute(NameOID.ORGANIZATION_NAME, "CryptVault Pro"),
        NameAttribute(NameOID.COMMON_NAME, local_ip),
    ])

    # Build SAN list: localhost + 127.0.0.1 + actual LAN IP + 0.0.0.0
    san_entries = [
        DNSName("localhost"),
        IPAddress(ipaddress.IPv4Address("127.0.0.1")),
        IPAddress(ipaddress.IPv4Address("0.0.0.0")),
    ]
    if local_ip != "127.0.0.1":
        san_entries.append(IPAddress(ipaddress.IPv4Address(local_ip)))

    cert = (
        CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(1000)
        .not_valid_before(datetime.datetime.utcnow())
        .not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=365))
        .add_extension(BasicConstraints(ca=True, path_length=None), critical=True)
        .add_extension(
            SubjectAlternativeName(san_entries), critical=False
        )
        .sign(key, hashes.SHA256(), default_backend())
    )

    with open(key_path, "wb") as f:
        f.write(key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption(),
        ))
    with open(cert_path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))

    return cert_path, key_path


# ═══════════════════════════════════════════════════════
#  6.1 — TCP/IP SECURED CHANNEL (Real-time bidirectional)
# ═══════════════════════════════════════════════════════

def get_local_ip() -> str:
    """Get the machine's LAN IP address."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class SecureTCPServer:
    """SSL-wrapped TCP server for encrypted real-time chat.
    
    Listens on 0.0.0.0 so clients from other machines can connect.
    Supports multiple clients and bidirectional messaging.
    """

    def __init__(self, host: str = "0.0.0.0", port: int = 9443,
                 on_message: Optional[Callable] = None,
                 on_log: Optional[Callable] = None):
        self.host = host
        self.port = port
        self._on_message = on_message  # (sender_label, message)
        self._on_log = on_log
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._server_sock: Optional[socket.socket] = None
        self._clients: list[tuple] = []  # (ssl_sock, addr)
        self._lock = threading.Lock()

    def _log(self, msg: str):
        if self._on_log:
            self._on_log(msg)

    def start(self) -> CommResult:
        if self._running:
            return CommResult(False, "Server already running")
        try:
            # Always regenerate cert so it includes the current LAN IP in SAN
            cert_path, key_path = generate_self_signed_cert(force_regen=True)
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(cert_path, key_path)
            # Allow older TLS for max compatibility between machines
            ctx.minimum_version = ssl.TLSVersion.TLSv1_2

            raw = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            raw.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            raw.bind((self.host, self.port))
            raw.listen(5)
            raw.settimeout(1.0)

            self._server_sock = raw
            self._ssl_ctx = ctx
            self._running = True
            self._thread = threading.Thread(target=self._accept_loop, daemon=True)
            self._thread.start()

            local_ip = get_local_ip()
            self._log(f"🔒 TLS Server listening on {self.host}:{self.port}")
            self._log(f"🌐 Your LAN IP: {local_ip}")
            self._log(f"📋 Client doit entrer: {local_ip}  port: {self.port}")
            self._log(f"🔑 Certificat régénéré avec SAN pour {local_ip}")
            return CommResult(True, f"Server started — LAN IP: {local_ip}:{self.port}",
                              {"cert": cert_path, "key": key_path, "lan_ip": local_ip})
        except Exception as e:
            return CommResult(False, f"Server error: {e}")

    def _accept_loop(self):
        while self._running:
            try:
                client_sock, addr = self._server_sock.accept()
                ssl_sock = self._ssl_ctx.wrap_socket(client_sock, server_side=True)
                with self._lock:
                    self._clients.append((ssl_sock, addr))
                client_label = f"{addr[0]}:{addr[1]}"
                self._log(f"✅ Client connected: {client_label}")
                cipher = ssl_sock.cipher()
                if cipher:
                    self._log(f"🔐 Cipher: {cipher[0]} | {cipher[1]}")
                threading.Thread(target=self._handle_client,
                                 args=(ssl_sock, addr), daemon=True).start()
            except socket.timeout:
                continue
            except Exception as e:
                if self._running:
                    self._log(f"❌ Accept error: {e}")

    def _handle_client(self, sock, addr):
        client_label = f"{addr[0]}:{addr[1]}"
        try:
            while self._running:
                data = sock.recv(4096)
                if not data:
                    break
                msg = data.decode("utf-8", errors="replace")
                self._log(f"📩 [{client_label}]: {msg}")
                if self._on_message:
                    self._on_message(client_label, msg)
        except Exception as e:
            if self._running:
                self._log(f"⚠️ Client {client_label} disconnected: {e}")
        finally:
            sock.close()
            with self._lock:
                self._clients = [(s, a) for s, a in self._clients if s != sock]
            self._log(f"🔌 Client {client_label} removed")

    def send_to_all(self, message: str) -> CommResult:
        """Send a message to all connected clients."""
        if not self._clients:
            return CommResult(False, "No clients connected")
        sent = 0
        with self._lock:
            for sock, addr in list(self._clients):
                try:
                    sock.sendall(message.encode("utf-8"))
                    sent += 1
                except Exception as e:
                    self._log(f"⚠️ Failed to send to {addr}: {e}")
        self._log(f"📤 [Server → {sent} client(s)]: {message}")
        if self._on_message:
            self._on_message("Moi (Server)", message)
        return CommResult(True, f"Sent to {sent} client(s)")

    def stop(self) -> CommResult:
        self._running = False
        with self._lock:
            for s, _ in self._clients:
                try:
                    s.close()
                except Exception:
                    pass
            self._clients.clear()
        if self._server_sock:
            self._server_sock.close()
        self._log("🛑 TLS Server stopped")
        return CommResult(True, "Server stopped")

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def client_count(self) -> int:
        return len(self._clients)


class SecureTCPClient:
    """SSL-wrapped TCP client for real-time encrypted chat."""

    def __init__(self, host: str = "127.0.0.1", port: int = 9443,
                 on_message: Optional[Callable] = None,
                 on_log: Optional[Callable] = None):
        self.host = host
        self.port = port
        self._on_message = on_message  # (sender_label, message)
        self._on_log = on_log
        self._sock: Optional[ssl.SSLSocket] = None
        self._running = False
        self._recv_thread: Optional[threading.Thread] = None

    def _log(self, msg: str):
        if self._on_log:
            self._on_log(msg)

    def connect(self) -> CommResult:
        try:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE  # Self-signed for demo
            ctx.minimum_version = ssl.TLSVersion.TLSv1_2

            self._log(f"🔄 Connecting to {self.host}:{self.port}…")

            raw = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            raw.settimeout(15)  # 15s timeout for LAN connections
            raw.connect((self.host, self.port))
            self._sock = ctx.wrap_socket(raw)
            self._sock.settimeout(2.0)

            cipher = self._sock.cipher()
            self._log(f"🔗 Connected to {self.host}:{self.port}")
            if cipher:
                self._log(f"🔐 Cipher: {cipher[0]} | Protocol: {cipher[1]}")

            # Start background receive thread
            self._running = True
            self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
            self._recv_thread.start()

            return CommResult(True, f"Connected — Cipher: {cipher[0] if cipher else 'N/A'}",
                              {"cipher": cipher[0] if cipher else "N/A"})
        except ConnectionRefusedError:
            self._sock = None
            return CommResult(False,
                f"❌ Connexion refusée par {self.host}:{self.port} — "
                f"Vérifie que le serveur tourne et que le pare-feu est ouvert")
        except socket.timeout:
            self._sock = None
            return CommResult(False,
                f"❌ Timeout — Le serveur {self.host}:{self.port} ne répond pas. "
                f"Vérifie l'IP, le port et le pare-feu Windows")
        except Exception as e:
            self._sock = None
            return CommResult(False, f"Connection error: {e}")

    def _recv_loop(self):
        """Background thread that listens for incoming messages from the server."""
        while self._running and self._sock:
            try:
                data = self._sock.recv(4096)
                if not data:
                    self._log("⚠️ Server closed connection")
                    break
                msg = data.decode("utf-8", errors="replace")
                self._log(f"📩 [Server]: {msg}")
                if self._on_message:
                    self._on_message("Server", msg)
            except socket.timeout:
                continue
            except Exception as e:
                if self._running:
                    self._log(f"⚠️ Receive error: {e}")
                break
        self._running = False

    def send(self, message: str) -> CommResult:
        if not self._sock or not self._running:
            return CommResult(False, "Not connected")
        try:
            self._sock.sendall(message.encode("utf-8"))
            self._log(f"📤 [Moi (Client)]: {message}")
            if self._on_message:
                self._on_message("Moi (Client)", message)
            return CommResult(True, f"Sent: {message}")
        except Exception as e:
            return CommResult(False, f"Send error: {e}")

    def disconnect(self) -> CommResult:
        self._running = False
        if self._sock:
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None
            self._log("🔌 Disconnected from server")
        return CommResult(True, "Disconnected")


# ═══════════════════════════════════════════════════════
#  6.3 — UDP CHAT with AES-GCM
# ═══════════════════════════════════════════════════════

class SecureUDPChat:
    """UDP-based chat with AES-256-GCM encryption — real-time between 2 PCs."""

    def __init__(self, local_port: int = 9500,
                 on_message: Optional[Callable] = None,
                 on_log: Optional[Callable] = None):
        self.local_port = local_port
        self._on_message = on_message  # (sender_label, plaintext)
        self._on_log = on_log
        self._running = False
        self._sock: Optional[socket.socket] = None
        self._key: Optional[bytes] = None
        self._thread: Optional[threading.Thread] = None

    def _log(self, msg: str):
        if self._on_log:
            self._on_log(msg)

    def generate_key(self) -> str:
        self._key = AESGCM.generate_key(bit_length=256)
        hex_key = self._key.hex()
        self._log(f"🔑 AES-256-GCM key generated: {hex_key[:16]}…")
        return hex_key

    def set_key(self, hex_key: str):
        self._key = bytes.fromhex(hex_key)
        self._log(f"🔑 Key imported: {hex_key[:16]}…")

    def start_listener(self) -> CommResult:
        if self._running:
            return CommResult(False, "Already listening")
        try:
            self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self._sock.bind(("0.0.0.0", self.local_port))
            self._sock.settimeout(1.0)
            self._running = True
            self._thread = threading.Thread(target=self._listen_loop, daemon=True)
            self._thread.start()
            local_ip = get_local_ip()
            self._log(f"📡 UDP listener on port {self.local_port}")
            self._log(f"🌐 LAN IP: {local_ip}:{self.local_port}")
            return CommResult(True, f"Listening on UDP:{self.local_port} | IP: {local_ip}")
        except Exception as e:
            return CommResult(False, f"Listen error: {e}")

    def _listen_loop(self):
        while self._running:
            try:
                data, addr = self._sock.recvfrom(65536)
                if not self._key:
                    self._log(f"⚠️ Message from {addr} but no key set!")
                    continue
                nonce = data[:12]
                ct = data[12:]
                aesgcm = AESGCM(self._key)
                plaintext = aesgcm.decrypt(nonce, ct, None).decode("utf-8")
                sender = f"{addr[0]}:{addr[1]}"
                self._log(f"📩 [{sender}]: {plaintext}")
                if self._on_message:
                    self._on_message(sender, plaintext)
            except socket.timeout:
                continue
            except Exception as e:
                if self._running:
                    self._log(f"⚠️ Decrypt/recv error: {e}")

    def send_message(self, target_host: str, target_port: int,
                     message: str) -> CommResult:
        if not self._key:
            return CommResult(False, "No encryption key — generate or import one")
        try:
            nonce = os.urandom(12)
            aesgcm = AESGCM(self._key)
            ct = aesgcm.encrypt(nonce, message.encode("utf-8"), None)
            payload = nonce + ct
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(payload, (target_host, target_port))
            sock.close()
            self._log(f"📤 → {target_host}:{target_port} | AES-GCM ({len(payload)}B)")
            if self._on_message:
                self._on_message("Moi", message)
            return CommResult(True, f"Sent encrypted ({len(payload)} bytes)")
        except Exception as e:
            return CommResult(False, f"Send error: {e}")

    def stop(self):
        self._running = False
        if self._sock:
            self._sock.close()
        self._log("🛑 UDP chat stopped")


# ═══════════════════════════════════════════════════════
#  6.4 — PAILLIER HOMOMORPHIC E-VOTING
# ═══════════════════════════════════════════════════════

import random
import math


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b)


def _modinv(a: int, m: int) -> int:
    """Extended Euclidean to find modular inverse."""
    g, x, _ = _extended_gcd(a, m)
    if g != 1:
        raise ValueError("Modular inverse does not exist")
    return x % m


def _extended_gcd(a: int, b: int):
    if a == 0:
        return b, 0, 1
    g, x, y = _extended_gcd(b % a, a)
    return g, y - (b // a) * x, x


def _L(x: int, n: int) -> int:
    return (x - 1) // n


class PaillierKeypair:
    """Paillier public/private key for additive homomorphic encryption."""

    def __init__(self, bits: int = 512):
        self.bits = bits
        self.n = 0
        self.n_sq = 0
        self.g = 0
        self.lam = 0
        self.mu = 0

    def generate(self):
        """Generate Paillier keypair."""
        p = self._gen_prime(self.bits // 2)
        q = self._gen_prime(self.bits // 2)
        while p == q:
            q = self._gen_prime(self.bits // 2)

        self.n = p * q
        self.n_sq = self.n * self.n
        self.g = self.n + 1  # Simplified generator

        self.lam = _lcm(p - 1, q - 1)
        x = _L(pow(self.g, self.lam, self.n_sq), self.n)
        self.mu = _modinv(x, self.n)

        return self

    def _gen_prime(self, bits: int) -> int:
        """Generate a probable prime of given bit length."""
        while True:
            n = random.getrandbits(bits) | (1 << (bits - 1)) | 1
            if self._is_probable_prime(n):
                return n

    @staticmethod
    def _is_probable_prime(n: int, k: int = 20) -> bool:
        """Miller-Rabin primality test."""
        if n < 2:
            return False
        if n == 2 or n == 3:
            return True
        if n % 2 == 0:
            return False
        r, d = 0, n - 1
        while d % 2 == 0:
            r += 1
            d //= 2
        for _ in range(k):
            a = random.randrange(2, n - 1)
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(r - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else:
                return False
        return True

    def encrypt(self, m: int) -> int:
        """Encrypt a plaintext integer m ∈ [0, n)."""
        assert 0 <= m < self.n, f"Plaintext must be in [0, {self.n})"
        r = random.randrange(1, self.n)
        while math.gcd(r, self.n) != 1:
            r = random.randrange(1, self.n)
        c = (pow(self.g, m, self.n_sq) * pow(r, self.n, self.n_sq)) % self.n_sq
        return c

    def decrypt(self, c: int) -> int:
        """Decrypt a ciphertext integer."""
        x = _L(pow(c, self.lam, self.n_sq), self.n)
        return (x * self.mu) % self.n

    def add_encrypted(self, c1: int, c2: int) -> int:
        """Homomorphic addition: E(m1) ⊕ E(m2) = E(m1 + m2)."""
        return (c1 * c2) % self.n_sq

    def get_public_key_info(self) -> dict:
        return {"n": str(self.n)[:40] + "…", "bits": self.bits, "g": "n+1"}


class SecureVoting:
    """Electronic voting using Paillier homomorphic encryption."""

    def __init__(self, candidates: list[str], key_bits: int = 512,
                 on_log: Optional[Callable] = None):
        self.candidates = candidates
        self._on_log = on_log
        self._paillier = PaillierKeypair(key_bits)
        self._encrypted_tallies: dict[str, int] = {}
        self._voter_hashes: set[str] = set()  # anonymous voter tracking
        self._total_votes = 0
        self._initialized = False

    def _log(self, msg: str):
        if self._on_log:
            self._on_log(msg)

    def initialize(self) -> CommResult:
        """Generate Paillier keys and initialize encrypted tallies."""
        self._log("⏳ Generating Paillier keypair (this may take a moment)…")
        self._paillier.generate()

        # Initialize each candidate tally with E(0)
        for c in self.candidates:
            self._encrypted_tallies[c] = self._paillier.encrypt(0)

        self._initialized = True
        self._log(f"✅ Voting system initialized — {len(self.candidates)} candidates")
        self._log(f"🔑 Paillier {self._paillier.bits}-bit keys generated")
        return CommResult(True, "Voting system ready",
                          self._paillier.get_public_key_info())

    def cast_vote(self, voter_id: str, candidate: str) -> CommResult:
        """Cast an encrypted vote for a candidate."""
        if not self._initialized:
            return CommResult(False, "System not initialized")
        if candidate not in self.candidates:
            return CommResult(False, f"Unknown candidate: {candidate}")

        # Anonymous voter tracking via hash
        voter_hash = hashlib.sha256(voter_id.encode()).hexdigest()
        if voter_hash in self._voter_hashes:
            return CommResult(False, "⚠️ This voter has already voted (double-vote blocked)")

        # Encrypt a vote of 1 for the chosen candidate
        encrypted_vote = self._paillier.encrypt(1)

        # Homomorphic addition to the tally
        self._encrypted_tallies[candidate] = self._paillier.add_encrypted(
            self._encrypted_tallies[candidate], encrypted_vote
        )

        self._voter_hashes.add(voter_hash)
        self._total_votes += 1

        self._log(f"🗳️ Vote #{self._total_votes} cast (voter hash: {voter_hash[:12]}…)")
        self._log(f"   → Encrypted tally updated homomorphically (no decryption needed)")

        return CommResult(True,
                          f"Vote recorded — Total votes: {self._total_votes}",
                          {"voter_hash": voter_hash[:16],
                           "encrypted_vote": str(encrypted_vote)[:40] + "…"})

    def tally_results(self) -> CommResult:
        """Decrypt final results — only the authority can do this."""
        if not self._initialized:
            return CommResult(False, "System not initialized")

        results = {}
        for candidate in self.candidates:
            decrypted = self._paillier.decrypt(self._encrypted_tallies[candidate])
            results[candidate] = decrypted

        self._log(f"\n{'═' * 50}")
        self._log(f"  📊 ELECTION RESULTS — {self._total_votes} total votes")
        self._log(f"{'═' * 50}")
        winner = max(results, key=results.get) if results else "N/A"
        for c, v in sorted(results.items(), key=lambda x: -x[1]):
            pct = (v / self._total_votes * 100) if self._total_votes > 0 else 0
            bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
            marker = " 🏆" if c == winner else ""
            self._log(f"  {c:>20}: {v:>4} votes ({pct:5.1f}%) {bar}{marker}")
        self._log(f"{'═' * 50}")

        return CommResult(True, f"Results tallied — Winner: {winner}",
                          {"results": results, "winner": winner,
                           "total_votes": self._total_votes})

    def get_status(self) -> dict:
        return {
            "initialized": self._initialized,
            "candidates": self.candidates,
            "total_votes": self._total_votes,
            "unique_voters": len(self._voter_hashes),
        }
