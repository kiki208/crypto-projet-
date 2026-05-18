"""Placeholder pages for each algorithm category (Phase 1 stubs)."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt

from app.theme.colors import Colors
from app.theme.fonts import Fonts


class PlaceholderPage(QWidget):
    """Temporary page shown before algorithm UI is built."""

    def __init__(self, icon: str, title: str, description: str,
                 accent: str = Colors.ACCENT_BLUE, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 60, 40, 40)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)

        # Icon
        ic = QLabel(icon)
        ic.setFont(Fonts.sans(48))
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(ic)

        # Title
        t = QLabel(title)
        t.setFont(Fonts.sans(22, bold=True))
        t.setStyleSheet(f"color: {accent};")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(t)

        # Description
        d = QLabel(description)
        d.setFont(Fonts.sans(13))
        d.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        d.setAlignment(Qt.AlignmentFlag.AlignCenter)
        d.setWordWrap(True)
        layout.addWidget(d)

        # Status badge
        badge = QLabel("🚧  Coming in Phase 3")
        badge.setFont(Fonts.sans(10))
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setStyleSheet(f"""
            color: {Colors.ACCENT_ORANGE};
            background-color: {Colors.BG_CARD};
            border: 1px solid {Colors.ACCENT_ORANGE};
            border-radius: 12px;
            padding: 6px 16px;
        """)
        badge.setFixedWidth(200)
        layout.addWidget(badge, alignment=Qt.AlignmentFlag.AlignCenter)


def make_placeholders() -> dict[str, QWidget]:
    """Create all placeholder pages keyed by nav key."""
    return {
        "classical":  PlaceholderPage(
            "🔤", "Classical Ciphers",
            "Caesar, Vigenère, Hill cipher, One-Time Pad",
            Colors.ACCENT_BLUE,
        ),
        "symmetric":  PlaceholderPage(
            "🔑", "Symmetric Cryptography",
            "RC4, DES, 3DES, AES (ECB/CBC/CTR)",
            Colors.ACCENT_PURPLE,
        ),
        "asymmetric": PlaceholderPage(
            "🔐", "Asymmetric Cryptography",
            "RSA, Diffie-Hellman, ElGamal, ECC, ECDH",
            Colors.ACCENT_GREEN,
        ),
        "hashing":    PlaceholderPage(
            "🧬", "Hashing Algorithms",
            "MD5, SHA-256, SHA-512, HMAC",
            Colors.ACCENT_ORANGE,
        ),
        "signatures": PlaceholderPage(
            "✍️", "Digital Signatures",
            "RSA-PSS, DSA, ECDSA",
            Colors.ACCENT_CYAN,
        ),
        "tools":      PlaceholderPage(
            "🛠️", "Advanced Tools",
            "Benchmark, frequency analysis, brute-force, MITM simulation",
            Colors.ACCENT_RED,
        ),
    }
