"""Fonctions de hachage — MD5, SHA-256, SHA-512, HMAC.

Le hachage produit une empreinte de taille fixe à partir d'un message
de taille arbitraire. Propriétés essentielles : résistance aux collisions,
résistance à la préimage, effet avalanche.
"""
import hashlib
import hmac as hmac_lib
import time

from app.models.crypto_result import CryptoResult


def md5_hash(data: str) -> CryptoResult:
    """MD5 — empreinte de 128 bits. Obsolète pour la sécurité (collisions connues)."""
    t0 = time.perf_counter()
    digest = hashlib.md5(data.encode()).hexdigest()
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="MD5", operation="hash",
        input_text=data, output_text=digest,
        duration_ms=dur,
    )


def sha256_hash(data: str) -> CryptoResult:
    """SHA-256 — empreinte de 256 bits (famille SHA-2, standard actuel)."""
    t0 = time.perf_counter()
    digest = hashlib.sha256(data.encode()).hexdigest()
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="SHA-256", operation="hash",
        input_text=data, output_text=digest,
        duration_ms=dur,
    )


def sha512_hash(data: str) -> CryptoResult:
    """SHA-512 — empreinte de 512 bits (plus lent mais plus résistant)."""
    t0 = time.perf_counter()
    digest = hashlib.sha512(data.encode()).hexdigest()
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="SHA-512", operation="hash",
        input_text=data, output_text=digest,
        duration_ms=dur,
    )


def hmac_hash(data: str, key: str, algo: str = "sha256") -> CryptoResult:
    """HMAC — code d'authentification utilisant une clé secrète + hash.

    Garantit à la fois l'intégrité et l'authenticité du message.
    """
    t0 = time.perf_counter()
    try:
        h = hmac_lib.new(
            key.encode(),
            data.encode(),
            getattr(hashlib, algo),
        )
        digest = h.hexdigest()
        dur = (time.perf_counter() - t0) * 1000
        return CryptoResult(
            algorithm=f"HMAC-{algo.upper()}", operation="hash",
            input_text=data, output_text=digest,
            key_info=f"key_len={len(key)}, algo={algo}",
            duration_ms=dur,
        )
    except Exception as e:
        return CryptoResult(
            algorithm=f"HMAC-{algo.upper()}", operation="hash",
            input_text=data, output_text="",
            success=False, error=str(e),
        )


def verify_hash(data: str, expected: str, algo: str = "sha256") -> CryptoResult:
    """Vérifie qu'un hash correspond à la valeur attendue."""
    t0 = time.perf_counter()
    funcs = {
        "md5": hashlib.md5,
        "sha256": hashlib.sha256,
        "sha512": hashlib.sha512,
    }
    fn = funcs.get(algo.lower(), hashlib.sha256)
    actual = fn(data.encode()).hexdigest()
    match = actual.lower() == expected.lower()
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm=algo.upper(), operation="verify",
        input_text=data, output_text=f"Match: {match}",
        success=match, duration_ms=dur,
        details={"expected": expected, "actual": actual, "match": match},
    )
