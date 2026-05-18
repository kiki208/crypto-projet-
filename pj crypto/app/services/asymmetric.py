"""Cryptographie asymétrique — RSA, Diffie-Hellman, ElGamal, ECC, ECDH.

Utilise la bibliothèque `cryptography` (hazmat) pour RSA, DH, ECC.
ElGamal est implémenté manuellement à des fins pédagogiques.
"""
import time
import base64

from cryptography.hazmat.primitives.asymmetric import (
    rsa, dh, ec, padding as asym_padding, utils as asym_utils,
)
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.backends import default_backend

from app.models.crypto_result import CryptoResult


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


# ═══════════════════════════════════════════════════
#  RSA (Rivest–Shamir–Adleman)
#  Sécurité basée sur la difficulté de factoriser n = p × q.
#  Padding OAEP + SHA-256 pour le chiffrement (standard PKCS#1 v2).
# ═══════════════════════════════════════════════════

def rsa_generate_keys(key_size: int = 2048) -> dict:
    """Génère une paire de clés RSA (PEM)."""
    private_key = rsa.generate_private_key(
        public_exponent=65537, key_size=key_size,
    )
    public_key = private_key.public_key()

    priv_pem = private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()

    pub_pem = public_key.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()

    return {"private_key": priv_pem, "public_key": pub_pem,
            "_private": private_key, "_public": public_key}


def rsa_encrypt(plaintext: str, public_key_pem: str) -> CryptoResult:
    """Chiffrement RSA-OAEP avec SHA-256 comme fonction de hachage."""
    t0 = time.perf_counter()
    try:
        pub = serialization.load_pem_public_key(public_key_pem.encode())
        ct = pub.encrypt(
            plaintext.encode(),
            asym_padding.OAEP(
                mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(), label=None,
            ),
        )
        output = _b64(ct)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="RSA", operation="encrypt",
            input_text=plaintext, output_text=output,
            key_info=f"OAEP-SHA256", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="RSA", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False, error=str(e),
        )


def rsa_decrypt(ciphertext_b64: str, private_key_pem: str) -> CryptoResult:
    """Déchiffrement RSA-OAEP avec la clé privée."""
    t0 = time.perf_counter()
    try:
        priv = serialization.load_pem_private_key(
            private_key_pem.encode(), password=None,
        )
        pt = priv.decrypt(
            base64.b64decode(ciphertext_b64),
            asym_padding.OAEP(
                mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(), label=None,
            ),
        )
        output = pt.decode()
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="RSA", operation="decrypt",
            input_text=ciphertext_b64, output_text=output,
            key_info="OAEP-SHA256", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="RSA", operation="decrypt",
            input_text=ciphertext_b64, output_text="",
            success=False, error=str(e),
        )


# ═══════════════════════════════════════════════════
#  DIFFIE-HELLMAN (échange de clés)
#  Permet à deux parties d'établir un secret partagé
#  sur un canal non sécurisé, sans jamais transmettre la clé.
# ═══════════════════════════════════════════════════

# Cache des paramètres DH pour éviter la régénération coûteuse
_dh_params_cache: dict[int, object] = {}


def dh_generate_parameters(key_size: int = 2048, use_cache: bool = True) -> dict:
    """Simule un échange DH entre Alice et Bob.

    Les paramètres (p, g) sont mis en cache après la première génération
    pour que les appels suivants soient quasi-instantanés.
    """
    t0 = time.perf_counter()

    if use_cache and key_size in _dh_params_cache:
        params = _dh_params_cache[key_size]
    else:
        params = dh.generate_parameters(generator=2, key_size=key_size)
        _dh_params_cache[key_size] = params

    # Chaque partie génère sa paire de clés
    alice_priv = params.generate_private_key()
    alice_pub = alice_priv.public_key()

    bob_priv = params.generate_private_key()
    bob_pub = bob_priv.public_key()

    # Calcul du secret partagé : g^(ab) mod p
    alice_shared = alice_priv.exchange(bob_pub)
    bob_shared = bob_priv.exchange(alice_pub)

    # Dérivation d'une clé symétrique via HKDF-SHA256
    alice_key = HKDF(
        algorithm=hashes.SHA256(), length=32,
        salt=None, info=b"dh-key-exchange",
    ).derive(alice_shared)

    dur = (time.perf_counter() - t0) * 1000
    cached = key_size in _dh_params_cache
    return {
        "alice_shared": _b64(alice_shared),
        "bob_shared": _b64(bob_shared),
        "derived_key": _b64(alice_key),
        "match": alice_shared == bob_shared,
        "duration_ms": dur,
        "cached_params": cached,
    }


# ═══════════════════════════════════════════════════
#  ELGAMAL (implémentation pédagogique)
#  Basé sur le logarithme discret dans Z/pZ.
#  Chiffrement caractère par caractère pour la démonstration.
# ═══════════════════════════════════════════════════

def _elgamal_keygen(bits: int = 256):
    """Génère les paramètres et clés ElGamal."""
    from sympy import nextprime, randprime
    import random
    p = nextprime(randprime(2**(bits-1), 2**bits))
    g = 2
    x = random.randint(2, p - 2)  # clé privée
    y = pow(g, x, p)              # clé publique = g^x mod p
    return {"p": p, "g": g, "x": x, "y": y}


def elgamal_encrypt(plaintext: str, p: int, g: int, y: int) -> CryptoResult:
    """Chiffrement ElGamal : c1 = g^k mod p, c2 = m · y^k mod p."""
    import random
    t0 = time.perf_counter()
    try:
        encrypted = []
        for ch in plaintext:
            m = ord(ch)
            k = random.randint(2, p - 2)  # éphémère aléatoire
            c1 = pow(g, k, p)
            c2 = (m * pow(y, k, p)) % p
            encrypted.append(f"({c1},{c2})")
        output = " ".join(encrypted)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="ElGamal", operation="encrypt",
            input_text=plaintext, output_text=output,
            key_info=f"p={p}, g={g}", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="ElGamal", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False, error=str(e),
        )


def elgamal_decrypt(ciphertext: str, p: int, x: int) -> CryptoResult:
    """Déchiffrement ElGamal : m = c2 · (c1^x)^(-1) mod p."""
    t0 = time.perf_counter()
    try:
        import re
        pairs = re.findall(r"\((\d+),(\d+)\)", ciphertext)
        result = []
        for c1_s, c2_s in pairs:
            c1, c2 = int(c1_s), int(c2_s)
            s = pow(c1, x, p)
            # Inverse modulaire via le petit théorème de Fermat
            m = (c2 * pow(s, p - 2, p)) % p
            result.append(chr(m))
        output = "".join(result)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="ElGamal", operation="decrypt",
            input_text=ciphertext, output_text=output,
            key_info=f"p={p}", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="ElGamal", operation="decrypt",
            input_text=ciphertext, output_text="",
            success=False, error=str(e),
        )


def elgamal_generate_keys(bits: int = 256) -> dict:
    """Génère un jeu de clés ElGamal."""
    return _elgamal_keygen(bits)


# ═══════════════════════════════════════════════════
#  ECC & ECDH
#  Courbes elliptiques — même niveau de sécurité que RSA
#  avec des clés beaucoup plus courtes (256 bits ≈ RSA 3072 bits).
# ═══════════════════════════════════════════════════

def ecc_generate_keys(curve_name: str = "SECP256R1") -> dict:
    """Génère une paire de clés ECC sur la courbe spécifiée."""
    curves = {
        "SECP256R1": ec.SECP256R1(),
        "SECP384R1": ec.SECP384R1(),
        "SECP521R1": ec.SECP521R1(),
    }
    curve = curves.get(curve_name, ec.SECP256R1())
    private_key = ec.generate_private_key(curve)
    public_key = private_key.public_key()

    priv_pem = private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()

    pub_pem = public_key.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()

    return {"private_key": priv_pem, "public_key": pub_pem, "curve": curve_name}


def ecdh_key_exchange(curve_name: str = "SECP256R1") -> dict:
    """Simule un échange ECDH : les deux parties obtiennent le même secret."""
    t0 = time.perf_counter()
    curves = {
        "SECP256R1": ec.SECP256R1(),
        "SECP384R1": ec.SECP384R1(),
        "SECP521R1": ec.SECP521R1(),
    }
    curve = curves.get(curve_name, ec.SECP256R1())

    alice_priv = ec.generate_private_key(curve)
    bob_priv = ec.generate_private_key(curve)

    # Chaque partie calcule le point partagé avec sa clé privée
    # et la clé publique de l'autre
    alice_shared = alice_priv.exchange(ec.ECDH(), bob_priv.public_key())
    bob_shared = bob_priv.exchange(ec.ECDH(), alice_priv.public_key())

    # Dérivation d'une clé AES-256 via HKDF
    derived = HKDF(
        algorithm=hashes.SHA256(), length=32,
        salt=None, info=b"ecdh-key-exchange",
    ).derive(alice_shared)

    dur = (time.perf_counter() - t0) * 1000
    return {
        "alice_shared": _b64(alice_shared),
        "bob_shared": _b64(bob_shared),
        "derived_key": _b64(derived),
        "match": alice_shared == bob_shared,
        "curve": curve_name,
        "duration_ms": dur,
    }
