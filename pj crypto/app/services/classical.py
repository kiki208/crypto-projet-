"""Chiffrements classiques — César, Vigenère, Hill, Masque jetable (OTP)."""
import random
import string
import time
from typing import Optional

import numpy as np

from app.models.crypto_result import CryptoResult


ALPHA = string.ascii_uppercase


# ═══════════════════════════════════════════════════
#  CHIFFREMENT DE CÉSAR
#  Principe : décalage fixe de chaque lettre dans Z/26Z
# ═══════════════════════════════════════════════════

def caesar_encrypt(plaintext: str, shift: int) -> CryptoResult:
    """Chiffre de César : C = (P + k) mod 26."""
    t0 = time.perf_counter()
    shift = shift % 26
    result = []
    for ch in plaintext:
        if ch.isalpha():
            base = ord('A') if ch.isupper() else ord('a')
            # Formule de chiffrement : on décale de `shift` positions
            result.append(chr((ord(ch) - base + shift) % 26 + base))
        else:
            result.append(ch)
    output = "".join(result)
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="Caesar", operation="encrypt",
        input_text=plaintext, output_text=output,
        key_info=f"shift={shift}", duration_ms=dur,
    )


def caesar_decrypt(ciphertext: str, shift: int) -> CryptoResult:
    """Déchiffrement César : P = (C - k) mod 26."""
    t0 = time.perf_counter()
    shift = shift % 26
    result = []
    for ch in ciphertext:
        if ch.isalpha():
            base = ord('A') if ch.isupper() else ord('a')
            result.append(chr((ord(ch) - base - shift) % 26 + base))
        else:
            result.append(ch)
    output = "".join(result)
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="Caesar", operation="decrypt",
        input_text=ciphertext, output_text=output,
        key_info=f"shift={shift}", duration_ms=dur,
    )


# ═══════════════════════════════════════════════════
#  CHIFFREMENT DE VIGENÈRE
#  Principe : chiffrement polyalphabétique — chaque lettre
#  du message est décalée par la lettre correspondante de la clé.
# ═══════════════════════════════════════════════════

def vigenere_encrypt(plaintext: str, key: str) -> CryptoResult:
    """Chiffrement Vigenère : Ci = (Pi + Ki) mod 26."""
    t0 = time.perf_counter()
    key = key.upper()
    if not key or not key.isalpha():
        return CryptoResult(
            algorithm="Vigenère", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False, error="Key must be alphabetic and non-empty",
        )
    result, ki = [], 0
    for ch in plaintext:
        if ch.isalpha():
            base = ord('A') if ch.isupper() else ord('a')
            # La clé est parcourue cycliquement
            shift = ord(key[ki % len(key)]) - ord('A')
            result.append(chr((ord(ch) - base + shift) % 26 + base))
            ki += 1
        else:
            result.append(ch)
    output = "".join(result)
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="Vigenère", operation="encrypt",
        input_text=plaintext, output_text=output,
        key_info=f"key={key}", duration_ms=dur,
    )


def vigenere_decrypt(ciphertext: str, key: str) -> CryptoResult:
    """Déchiffrement Vigenère : Pi = (Ci - Ki) mod 26."""
    t0 = time.perf_counter()
    key = key.upper()
    if not key or not key.isalpha():
        return CryptoResult(
            algorithm="Vigenère", operation="decrypt",
            input_text=ciphertext, output_text="",
            success=False, error="Key must be alphabetic and non-empty",
        )
    result, ki = [], 0
    for ch in ciphertext:
        if ch.isalpha():
            base = ord('A') if ch.isupper() else ord('a')
            shift = ord(key[ki % len(key)]) - ord('A')
            result.append(chr((ord(ch) - base - shift) % 26 + base))
            ki += 1
        else:
            result.append(ch)
    output = "".join(result)
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="Vigenère", operation="decrypt",
        input_text=ciphertext, output_text=output,
        key_info=f"key={key}", duration_ms=dur,
    )


# ═══════════════════════════════════════════════════
#  CHIFFREMENT DE HILL (matrice N×N — supporte 2×2 et 3×3)
#  Principe : le texte est découpé en blocs de N lettres,
#  chaque bloc est multiplié par la matrice-clé dans Z/26Z.
# ═══════════════════════════════════════════════════

def _mod_inverse(a: int, m: int) -> Optional[int]:
    """Inverse modulaire par recherche exhaustive (suffisant pour m=26)."""
    a = a % m
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None


def hill_encrypt(plaintext: str, key_matrix: list[list[int]]) -> CryptoResult:
    """Chiffrement Hill : C = K · P (mod 26), par blocs de N lettres."""
    t0 = time.perf_counter()
    km = np.array(key_matrix, dtype=int)
    n = km.shape[0]

    if km.shape != (n, n) or n not in (2, 3):
        return CryptoResult(
            algorithm="Hill", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False, error=f"Key must be a 2×2 or 3×3 matrix",
        )

    # Nettoyage : majuscules, suppression espaces, padding avec 'X'
    text = plaintext.upper().replace(" ", "")
    text = "".join(c for c in text if c.isalpha())
    while len(text) % n != 0:
        text += "X"

    result = []
    for i in range(0, len(text), n):
        # Convertir le bloc de lettres en vecteur numérique (A=0, B=1, ...)
        vec = np.array([ord(text[i + j]) - 65 for j in range(n)])
        enc = km.dot(vec) % 26
        for j in range(n):
            result.append(chr(int(enc[j]) + 65))

    output = "".join(result)
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="Hill", operation="encrypt",
        input_text=plaintext, output_text=output,
        key_info=f"matrix_{n}x{n}={key_matrix}", duration_ms=dur,
    )


def hill_decrypt(ciphertext: str, key_matrix: list[list[int]]) -> CryptoResult:
    """Déchiffrement Hill via la matrice inverse : P = K⁻¹ · C (mod 26)."""
    t0 = time.perf_counter()
    km = np.array(key_matrix, dtype=int)
    n = km.shape[0]

    if km.shape != (n, n) or n not in (2, 3):
        return CryptoResult(
            algorithm="Hill", operation="decrypt",
            input_text=ciphertext, output_text="",
            success=False, error=f"Key must be a 2×2 or 3×3 matrix",
        )

    # Calcul du déterminant mod 26 et vérification d'inversibilité
    det = int(round(np.linalg.det(km))) % 26
    det_inv = _mod_inverse(det, 26)
    if det_inv is None:
        return CryptoResult(
            algorithm="Hill", operation="decrypt",
            input_text=ciphertext, output_text="",
            success=False,
            error="Key matrix is not invertible mod 26",
        )

    # Calcul de la matrice adjointe (comatrice transposée)
    if n == 2:
        inv = np.array([
            [km[1, 1], -km[0, 1]],
            [-km[1, 0], km[0, 0]],
        ])
    else:  # 3×3 — cofacteurs classiques
        cofactors = np.zeros((3, 3), dtype=int)
        for i in range(3):
            for j in range(3):
                minor = np.delete(np.delete(km, i, axis=0), j, axis=1)
                cofactors[i, j] = ((-1) ** (i + j)) * int(round(np.linalg.det(minor)))
        inv = cofactors.T

    # K⁻¹ = det⁻¹ × adj(K) mod 26
    inv = (det_inv * inv) % 26

    text = ciphertext.upper().replace(" ", "")
    text = "".join(c for c in text if c.isalpha())
    while len(text) % n != 0:
        text += "X"

    result = []
    for i in range(0, len(text), n):
        vec = np.array([ord(text[i + j]) - 65 for j in range(n)])
        dec = inv.dot(vec) % 26
        for j in range(n):
            result.append(chr(int(dec[j]) % 26 + 65))

    output = "".join(result)
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="Hill", operation="decrypt",
        input_text=ciphertext, output_text=output,
        key_info=f"matrix_{n}x{n}={key_matrix}", duration_ms=dur,
    )


# ═══════════════════════════════════════════════════
#  MASQUE JETABLE (ONE-TIME PAD)
#  Principe : sécurité parfaite (Shannon) si la clé est
#  aléatoire, aussi longue que le message, et utilisée une seule fois.
# ═══════════════════════════════════════════════════

def otp_generate_key(length: int) -> str:
    """Génère une clé aléatoire de la taille demandée."""
    return "".join(random.choice(ALPHA) for _ in range(length))


def otp_encrypt(plaintext: str, key: str) -> CryptoResult:
    """Chiffrement OTP : Ci = (Pi + Ki) mod 26 — clé unique par message."""
    t0 = time.perf_counter()
    text = plaintext.upper()
    alpha_only = [c for c in text if c.isalpha()]

    # La clé doit être au moins aussi longue que le message
    if len(key) < len(alpha_only):
        return CryptoResult(
            algorithm="OTP", operation="encrypt",
            input_text=plaintext, output_text="",
            success=False,
            error=f"Key length ({len(key)}) must be >= message length ({len(alpha_only)})",
        )

    result, ki = [], 0
    for ch in text:
        if ch.isalpha():
            shift = ord(key[ki].upper()) - ord('A')
            result.append(chr((ord(ch) - ord('A') + shift) % 26 + ord('A')))
            ki += 1
        else:
            result.append(ch)
    output = "".join(result)
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="OTP", operation="encrypt",
        input_text=plaintext, output_text=output,
        key_info=f"key_len={len(key)}", duration_ms=dur,
    )


def otp_decrypt(ciphertext: str, key: str) -> CryptoResult:
    """Déchiffrement OTP : Pi = (Ci - Ki) mod 26."""
    t0 = time.perf_counter()
    text = ciphertext.upper()
    alpha_only = [c for c in text if c.isalpha()]

    if len(key) < len(alpha_only):
        return CryptoResult(
            algorithm="OTP", operation="decrypt",
            input_text=ciphertext, output_text="",
            success=False,
            error=f"Key length ({len(key)}) must be >= message length ({len(alpha_only)})",
        )

    result, ki = [], 0
    for ch in text:
        if ch.isalpha():
            shift = ord(key[ki].upper()) - ord('A')
            result.append(chr((ord(ch) - ord('A') - shift) % 26 + ord('A')))
            ki += 1
        else:
            result.append(ch)
    output = "".join(result)
    dur = (time.perf_counter() - t0) * 1000
    return CryptoResult(
        algorithm="OTP", operation="decrypt",
        input_text=ciphertext, output_text=output,
        key_info=f"key_len={len(key)}", duration_ms=dur,
    )
