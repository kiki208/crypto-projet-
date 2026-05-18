"""Cryptographie symétrique — RC4, DES, 3DES, AES (ECB/CBC/CTR).

Utilise PyCryptodome pour les algorithmes standards.
Chaque fonction retourne un CryptoResult uniforme.
"""
import os
import time
import base64

from Crypto.Cipher import AES, DES, DES3, ARC4
from Crypto.Util.Padding import pad, unpad

from app.models.crypto_result import CryptoResult


def _b64(data: bytes) -> str:
    """Encode en Base64 pour un affichage/transport texte du chiffré."""
    return base64.b64encode(data).decode()


def _from_b64(data: str) -> bytes:
    """Décode une chaîne Base64."""
    return base64.b64decode(data)


# ═══════════════════════════════════════════════════
#  RC4 (ARC4)
#  Chiffrement par flux — rapide mais considéré obsolète.
#  La même opération sert au chiffrement et déchiffrement (XOR).
# ═══════════════════════════════════════════════════

def rc4_encrypt(plaintext: str, key: bytes) -> CryptoResult:
    t0 = time.perf_counter()
    try:
        cipher = ARC4.new(key)
        ct = cipher.encrypt(plaintext.encode())
        output = _b64(ct)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="RC4", operation="encrypt",
            input_text=plaintext, output_text=output,
            key_info=f"key_len={len(key)*8}bit", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="RC4", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False, error=str(e),
        )


def rc4_decrypt(ciphertext_b64: str, key: bytes) -> CryptoResult:
    t0 = time.perf_counter()
    try:
        cipher = ARC4.new(key)
        pt = cipher.decrypt(_from_b64(ciphertext_b64))
        output = pt.decode("utf-8", errors="replace")
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="RC4", operation="decrypt",
            input_text=ciphertext_b64, output_text=output,
            key_info=f"key_len={len(key)*8}bit", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="RC4", operation="decrypt",
            input_text=ciphertext_b64, output_text="",
            success=False, error=str(e),
        )


# ═══════════════════════════════════════════════════
#  DES (Data Encryption Standard)
#  Bloc de 64 bits, clé de 56 bits effectifs.
#  Modes supportés : ECB (sans IV) et CBC (avec IV aléatoire).
# ═══════════════════════════════════════════════════

def des_encrypt(plaintext: str, key: bytes, mode: str = "CBC") -> CryptoResult:
    t0 = time.perf_counter()
    try:
        data = pad(plaintext.encode(), DES.block_size)
        iv_hex = ""
        if mode == "ECB":
            cipher = DES.new(key, DES.MODE_ECB)
            ct = cipher.encrypt(data)
            output = _b64(ct)
        else:
            # En mode CBC, l'IV est généré aléatoirement
            iv = os.urandom(DES.block_size)
            iv_hex = iv.hex()
            cipher = DES.new(key, DES.MODE_CBC, iv)
            ct = cipher.encrypt(data)
            output = _b64(ct)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="DES", operation="encrypt",
            input_text=plaintext, output_text=output,
            key_info=f"mode={mode}", duration_ms=dur,
            details={"iv_hex": iv_hex, "mode": mode},
        )
    except Exception as e:
        return CryptoResult(
            algorithm="DES", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False, error=str(e),
        )


def des_decrypt(ciphertext_b64: str, key: bytes, mode: str = "CBC",
                iv_hex: str = "") -> CryptoResult:
    t0 = time.perf_counter()
    try:
        raw = _from_b64(ciphertext_b64)
        if mode == "ECB":
            cipher = DES.new(key, DES.MODE_ECB)
            pt = unpad(cipher.decrypt(raw), DES.block_size)
        else:
            if iv_hex:
                iv = bytes.fromhex(iv_hex)
                ct = raw
            else:
                # Backward compat: IV prefixed to ciphertext
                iv, ct = raw[:DES.block_size], raw[DES.block_size:]
            cipher = DES.new(key, DES.MODE_CBC, iv)
            pt = unpad(cipher.decrypt(ct), DES.block_size)
        output = pt.decode()
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="DES", operation="decrypt",
            input_text=ciphertext_b64, output_text=output,
            key_info=f"mode={mode}", duration_ms=dur,
            details={"iv_hex": iv_hex, "mode": mode},
        )
    except Exception as e:
        return CryptoResult(
            algorithm="DES", operation="decrypt",
            input_text=ciphertext_b64, output_text="",
            success=False, error=str(e),
        )


# ═══════════════════════════════════════════════════
#  3DES (Triple DES)
#  Applique DES trois fois (E-D-E) avec une clé de 168 bits.
#  Plus sûr que DES simple, mais plus lent qu'AES.
# ═══════════════════════════════════════════════════

def triple_des_encrypt(plaintext: str, key: bytes, mode: str = "CBC") -> CryptoResult:
    t0 = time.perf_counter()
    try:
        data = pad(plaintext.encode(), DES3.block_size)
        iv_hex = ""
        if mode == "ECB":
            cipher = DES3.new(key, DES3.MODE_ECB)
            ct = cipher.encrypt(data)
            output = _b64(ct)
        else:
            iv = os.urandom(DES3.block_size)
            iv_hex = iv.hex()
            cipher = DES3.new(key, DES3.MODE_CBC, iv)
            ct = cipher.encrypt(data)
            output = _b64(ct)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="3DES", operation="encrypt",
            input_text=plaintext, output_text=output,
            key_info=f"mode={mode}, key_len={len(key)*8}bit", duration_ms=dur,
            details={"iv_hex": iv_hex, "mode": mode},
        )
    except Exception as e:
        return CryptoResult(
            algorithm="3DES", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False, error=str(e),
        )


def triple_des_decrypt(ciphertext_b64: str, key: bytes, mode: str = "CBC",
                       iv_hex: str = "") -> CryptoResult:
    t0 = time.perf_counter()
    try:
        raw = _from_b64(ciphertext_b64)
        if mode == "ECB":
            cipher = DES3.new(key, DES3.MODE_ECB)
            pt = unpad(cipher.decrypt(raw), DES3.block_size)
        else:
            if iv_hex:
                iv = bytes.fromhex(iv_hex)
                ct = raw
            else:
                iv, ct = raw[:DES3.block_size], raw[DES3.block_size:]
            cipher = DES3.new(key, DES3.MODE_CBC, iv)
            pt = unpad(cipher.decrypt(ct), DES3.block_size)
        output = pt.decode()
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="3DES", operation="decrypt",
            input_text=ciphertext_b64, output_text=output,
            key_info=f"mode={mode}", duration_ms=dur,
            details={"iv_hex": iv_hex, "mode": mode},
        )
    except Exception as e:
        return CryptoResult(
            algorithm="3DES", operation="decrypt",
            input_text=ciphertext_b64, output_text="",
            success=False, error=str(e),
        )


# ═══════════════════════════════════════════════════
#  AES (Advanced Encryption Standard)
#  Standard actuel — blocs de 128 bits, clés de 128/192/256 bits.
#  Trois modes : ECB (sans IV), CBC (IV aléatoire), CTR (nonce + compteur).
# ═══════════════════════════════════════════════════

def aes_encrypt(plaintext: str, key: bytes, mode: str = "CBC") -> CryptoResult:
    t0 = time.perf_counter()
    try:
        iv_hex = ""
        if mode == "ECB":
            data = pad(plaintext.encode(), AES.block_size)
            cipher = AES.new(key, AES.MODE_ECB)
            ct = cipher.encrypt(data)
            output = _b64(ct)
        elif mode == "CTR":
            # CTR : pas besoin de padding, nonce retourné séparément
            cipher = AES.new(key, AES.MODE_CTR)
            ct = cipher.encrypt(plaintext.encode())
            iv_hex = cipher.nonce.hex()
            output = _b64(ct)
        else:  # CBC (mode par défaut, recommandé)
            iv = os.urandom(AES.block_size)
            iv_hex = iv.hex()
            data = pad(plaintext.encode(), AES.block_size)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            ct = cipher.encrypt(data)
            output = _b64(ct)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="AES", operation="encrypt",
            input_text=plaintext, output_text=output,
            key_info=f"mode={mode}, key_len={len(key)*8}bit", duration_ms=dur,
            details={"iv_hex": iv_hex, "mode": mode},
        )
    except Exception as e:
        return CryptoResult(
            algorithm="AES", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False, error=str(e),
        )


def aes_decrypt(ciphertext_b64: str, key: bytes, mode: str = "CBC",
                iv_hex: str = "") -> CryptoResult:
    t0 = time.perf_counter()
    try:
        raw = _from_b64(ciphertext_b64)
        if mode == "ECB":
            cipher = AES.new(key, AES.MODE_ECB)
            pt = unpad(cipher.decrypt(raw), AES.block_size)
        elif mode == "CTR":
            if iv_hex:
                nonce = bytes.fromhex(iv_hex)
                ct = raw
            else:
                # Backward compat: nonce prefixed to ciphertext
                nonce, ct = raw[:8], raw[8:]
            cipher = AES.new(key, AES.MODE_CTR, nonce=nonce)
            pt = cipher.decrypt(ct)
        else:  # CBC
            if iv_hex:
                iv = bytes.fromhex(iv_hex)
                ct = raw
            else:
                # Backward compat: IV prefixed to ciphertext
                iv, ct = raw[:AES.block_size], raw[AES.block_size:]
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = unpad(cipher.decrypt(ct), AES.block_size)
        output = pt.decode()
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="AES", operation="decrypt",
            input_text=ciphertext_b64, output_text=output,
            key_info=f"mode={mode}, key_len={len(key)*8}bit", duration_ms=dur,
            details={"iv_hex": iv_hex, "mode": mode},
        )
    except Exception as e:
        return CryptoResult(
            algorithm="AES", operation="decrypt",
            input_text=ciphertext_b64, output_text="",
            success=False, error=str(e),
        )


# ═══════════════════════════════════════════════════
#  GÉNÉRATION DE CLÉS
# ═══════════════════════════════════════════════════

def generate_key(algo: str, key_size: int = 128) -> bytes:
    """Génère une clé aléatoire adaptée à l'algorithme choisi."""
    sizes = {
        "DES": 8,      # 64 bits (56 effectifs)
        "3DES": 24,    # 192 bits (168 effectifs)
        "AES": key_size // 8,
        "RC4": key_size // 8,
    }
    n = sizes.get(algo, 16)
    if algo == "3DES":
        # adjust_key_parity corrige les bits de parité pour 3DES
        return DES3.adjust_key_parity(os.urandom(n))
    return os.urandom(n)
