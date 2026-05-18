"""Signatures numériques — RSA-PSS, DSA, ECDSA.

La signature garantit l'authenticité et la non-répudiation :
le signataire ne peut pas nier avoir signé le document.
"""
import time
import base64

from cryptography.hazmat.primitives.asymmetric import (
    rsa, dsa, ec, padding as asym_padding, utils as asym_utils,
)
from cryptography.hazmat.primitives import hashes, serialization

from app.models.crypto_result import CryptoResult


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


# ═══════════════════════════════════════════════════
#  RSA-PSS (Probabilistic Signature Scheme)
#  Schéma de signature recommandé pour RSA.
#  Le sel aléatoire rend chaque signature unique même pour le même message.
# ═══════════════════════════════════════════════════

def rsa_pss_generate_keys(key_size: int = 2048) -> dict:
    """Génère une paire de clés RSA pour la signature PSS."""
    priv = rsa.generate_private_key(public_exponent=65537, key_size=key_size)
    pub = priv.public_key()
    return {
        "private_key": priv.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        ).decode(),
        "public_key": pub.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode(),
    }


def rsa_pss_sign(message: str, private_key_pem: str) -> CryptoResult:
    """Signe un message avec RSA-PSS + SHA-256."""
    t0 = time.perf_counter()
    try:
        priv = serialization.load_pem_private_key(
            private_key_pem.encode(), password=None,
        )
        sig = priv.sign(
            message.encode(),
            asym_padding.PSS(
                mgf=asym_padding.MGF1(hashes.SHA256()),
                salt_length=asym_padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )
        output = _b64(sig)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="RSA-PSS", operation="sign",
            input_text=message, output_text=output,
            key_info="PSS-SHA256", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="RSA-PSS", operation="sign",
            input_text=message, output_text="",
            success=False, error=str(e),
        )


def rsa_pss_verify(message: str, signature_b64: str,
                   public_key_pem: str) -> CryptoResult:
    """Vérifie une signature RSA-PSS avec la clé publique."""
    t0 = time.perf_counter()
    try:
        pub = serialization.load_pem_public_key(public_key_pem.encode())
        pub.verify(
            base64.b64decode(signature_b64),
            message.encode(),
            asym_padding.PSS(
                mgf=asym_padding.MGF1(hashes.SHA256()),
                salt_length=asym_padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="RSA-PSS", operation="verify",
            input_text=message, output_text="✓ Signature VALID",
            duration_ms=dur,
        )
    except Exception as e:
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="RSA-PSS", operation="verify",
            input_text=message, output_text="✗ Signature INVALID",
            success=False, error=str(e), duration_ms=dur,
        )


# ═══════════════════════════════════════════════════
#  DSA (Digital Signature Algorithm)
#  Basé sur le logarithme discret (standard FIPS 186).
#  Ne sert qu'à la signature, pas au chiffrement.
# ═══════════════════════════════════════════════════

def dsa_generate_keys(key_size: int = 2048) -> dict:
    """Génère une paire de clés DSA."""
    priv = dsa.generate_private_key(key_size=key_size)
    pub = priv.public_key()
    return {
        "private_key": priv.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        ).decode(),
        "public_key": pub.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode(),
    }


def dsa_sign(message: str, private_key_pem: str) -> CryptoResult:
    """Signe un message avec DSA + SHA-256."""
    t0 = time.perf_counter()
    try:
        priv = serialization.load_pem_private_key(
            private_key_pem.encode(), password=None,
        )
        sig = priv.sign(message.encode(), hashes.SHA256())
        output = _b64(sig)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="DSA", operation="sign",
            input_text=message, output_text=output,
            key_info="DSA-SHA256", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="DSA", operation="sign",
            input_text=message, output_text="",
            success=False, error=str(e),
        )


def dsa_verify(message: str, signature_b64: str,
               public_key_pem: str) -> CryptoResult:
    """Vérifie une signature DSA."""
    t0 = time.perf_counter()
    try:
        pub = serialization.load_pem_public_key(public_key_pem.encode())
        pub.verify(
            base64.b64decode(signature_b64),
            message.encode(),
            hashes.SHA256(),
        )
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="DSA", operation="verify",
            input_text=message, output_text="✓ Signature VALID",
            duration_ms=dur,
        )
    except Exception as e:
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="DSA", operation="verify",
            input_text=message, output_text="✗ Signature INVALID",
            success=False, error=str(e), duration_ms=dur,
        )


# ═══════════════════════════════════════════════════
#  ECDSA (Elliptic Curve DSA)
#  Même principe que DSA mais sur courbe elliptique.
#  Avantage : clés plus courtes pour un niveau de sécurité équivalent.
# ═══════════════════════════════════════════════════

def ecdsa_generate_keys(curve_name: str = "SECP256R1") -> dict:
    """Génère une paire de clés ECDSA sur la courbe choisie."""
    curves = {
        "SECP256R1": ec.SECP256R1(),
        "SECP384R1": ec.SECP384R1(),
        "SECP521R1": ec.SECP521R1(),
    }
    curve = curves.get(curve_name, ec.SECP256R1())
    priv = ec.generate_private_key(curve)
    pub = priv.public_key()
    return {
        "private_key": priv.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        ).decode(),
        "public_key": pub.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode(),
        "curve": curve_name,
    }


def ecdsa_sign(message: str, private_key_pem: str) -> CryptoResult:
    """Signe un message avec ECDSA + SHA-256."""
    t0 = time.perf_counter()
    try:
        priv = serialization.load_pem_private_key(
            private_key_pem.encode(), password=None,
        )
        sig = priv.sign(message.encode(), ec.ECDSA(hashes.SHA256()))
        output = _b64(sig)
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="ECDSA", operation="sign",
            input_text=message, output_text=output,
            key_info="ECDSA-SHA256", duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm="ECDSA", operation="sign",
            input_text=message, output_text="",
            success=False, error=str(e),
        )


def ecdsa_verify(message: str, signature_b64: str,
                 public_key_pem: str) -> CryptoResult:
    """Vérifie une signature ECDSA."""
    t0 = time.perf_counter()
    try:
        pub = serialization.load_pem_public_key(public_key_pem.encode())
        pub.verify(
            base64.b64decode(signature_b64),
            message.encode(),
            ec.ECDSA(hashes.SHA256()),
        )
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="ECDSA", operation="verify",
            input_text=message, output_text="✓ Signature VALID",
            duration_ms=dur,
        )
    except Exception as e:
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm="ECDSA", operation="verify",
            input_text=message, output_text="✗ Signature INVALID",
            success=False, error=str(e), duration_ms=dur,
        )
