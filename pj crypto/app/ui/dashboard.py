"""Dashboard — home page with clean stats, quick access, and welcome banner."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QGridLayout, QScrollArea,
    QGraphicsDropShadowEffect,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont

from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.ui.widgets.stats_card import StatsCard
from app.ui.widgets.action_button import ActionButton


class QuickAccessCard(QFrame):
    """Clickable card for quick access to algorithm pages."""

    def __init__(self, icon: str, title: str, desc: str,
                 accent: str = Colors.ACCENT_BLUE, parent=None):
        super().__init__(parent)
        self.accent = accent
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setFixedHeight(110)

        self.setStyleSheet(f"""
            QuickAccessCard {{
                background-color: {Colors.BG_CARD};
                border: 1px solid {Colors.BORDER};
                border-left: 3px solid {accent};
                border-radius: 12px;
            }}
            QuickAccessCard:hover {{
                border-color: {Colors.BORDER_LIGHT};
                background-color: {Colors.BG_HOVER};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(8)

        # Top row: icon + title
        top = QHBoxLayout()
        top.setSpacing(10)

        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont("Segoe UI Emoji", 22))
        icon_lbl.setFixedWidth(32)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("background: transparent; border: none;")
        top.addWidget(icon_lbl)

        title_lbl = QLabel(title)
        title_lbl.setFont(Fonts.sans(14, bold=True))
        title_lbl.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; background: transparent; border: none;")
        top.addWidget(title_lbl, 1)

        layout.addLayout(top)

        # Description
        desc_lbl = QLabel(desc)
        desc_lbl.setFont(Fonts.sans(11))
        desc_lbl.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; background: transparent; border: none; padding-left: 42px;")
        layout.addWidget(desc_lbl)

    def enterEvent(self, event):
        super().enterEvent(event)

    def leaveEvent(self, event):
        super().leaveEvent(event)


class Dashboard(QScrollArea):
    """Main dashboard page with clean stats and quick access grid."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        container = QWidget()
        container.setObjectName("dashboard_container")
        self.setStyleSheet(f"""
            QScrollArea {{ border: none; background: transparent; }}
            QWidget#dashboard_container {{ background: transparent; border: none; }}
        """)

        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(0, 0, 0, 40)
        self._layout.setSpacing(0)
        self.setWidget(container)

        self._build_welcome()
        self._build_stats()
        self._build_quick_access()
        self._content_layout.addStretch()

    def _build_welcome(self) -> None:
        """Hero welcome banner."""
        banner = QFrame()
        banner.setFixedHeight(100)
        banner.setObjectName("page_banner")
        banner.setStyleSheet(f"""
            QFrame#page_banner {{
                background-color: transparent;
                border: none;
                border-bottom: 1px solid {Colors.BORDER};
            }}
        """)

        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(35, 0, 35, 0)
        banner_layout.setSpacing(6)
        banner_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        from app.config import CONFIG
        title = QLabel(f"🔒  CryptVault Pro {CONFIG.APP_VERSION}")
        title.setFont(Fonts.sans(24, bold=True))
        title.setStyleSheet(f"color: {Colors.TEXT_PRIMARY};")

        subtitle = QLabel(
            "The ultimate high-fidelity cryptography suite. "
            "Encrypt, decrypt, hash, sign, and analyze with 20+ advanced algorithms."
        )
        subtitle.setFont(Fonts.sans(12))
        subtitle.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")

        banner_layout.addWidget(title)
        banner_layout.addWidget(subtitle)
        self._layout.addWidget(banner)

        # Content layout for the rest of the dashboard
        self._content_margin_widget = QWidget()
        self._content_layout = QVBoxLayout(self._content_margin_widget)
        self._content_layout.setContentsMargins(35, 28, 35, 0)
        self._content_layout.setSpacing(28)
        self._layout.addWidget(self._content_margin_widget)

    def _build_stats(self) -> None:
        """Stats cards row."""
        label = QLabel("Overview")
        label.setFont(Fonts.sans(17, bold=True))
        label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY};")
        self._content_layout.addWidget(label)

        row = QHBoxLayout()
        row.setSpacing(16)

        cards = [
            ("Algorithms",  "24",   "Available",    "⚡", Colors.ACCENT_BLUE),
            ("Categories",  "6",    "Modules",      "📁", Colors.ACCENT_PURPLE),
            ("Key Sizes",   "4096", "Max RSA bits", "🛡️", Colors.ACCENT_EMERALD),
            ("Hash Algos",  "4",    "Supported",    "🔢", Colors.ACCENT_ORANGE),
        ]
        self._stat_cards = []
        for title, val, sub, icon, accent in cards:
            card = StatsCard(title, val, sub, icon, accent)
            self._stat_cards.append(card)
            row.addWidget(card)

        self._content_layout.addLayout(row)

    def _build_quick_access(self) -> None:
        """Quick-access grid with clean cards."""
        label = QLabel("Quick Access")
        label.setFont(Fonts.sans(17, bold=True))
        label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY};")
        self._content_layout.addWidget(label)

        grid = QGridLayout()
        grid.setSpacing(14)

        items = [
            ("📜", "Classical Ciphers",  "Caesar, Vigenère, Hill, OTP",        Colors.ACCENT_CYAN),
            ("🔐", "Symmetric Crypto",   "AES, DES, 3DES, RC4",              Colors.ACCENT_PURPLE),
            ("🔑", "Asymmetric Crypto",  "RSA, DH, ElGamal, ECC, ECDH",      Colors.ACCENT_PINK),
            ("🏷️", "Hashing",            "MD5, SHA-256, SHA-512, HMAC",       Colors.ACCENT_ORANGE),
            ("✍️",  "Digital Signatures", "RSA-PSS, DSA, ECDSA",             Colors.ACCENT_TEAL),
            ("🛠️",  "Advanced Tools",    "Benchmark, frequency, brute-force", Colors.ACCENT_RED),
        ]

        for i, (icon, title, desc, accent) in enumerate(items):
            card = QuickAccessCard(icon, title, desc, accent)
            grid.addWidget(card, i // 3, i % 3)

        self._content_layout.addLayout(grid)
