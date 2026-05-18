"""Hashing page — MD5, SHA-256, SHA-512, HMAC."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QStackedWidget, QComboBox, QLineEdit,
)
from PySide6.QtCore import Qt
from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.ui.widgets.crypto_card import CryptoCard
from app.ui.widgets.input_area import CryptoTextArea
from app.ui.widgets.action_button import ActionButton
from app.services.hashing import md5_hash, sha256_hash, sha512_hash, hmac_hash, verify_hash
from app.utils.logger import log


class HashingPage(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(40, 35, 40, 35)
        self._layout.setSpacing(35)
        self.setWidget(container)

        self._build_header()
        self._build_algo_cards()
        self._build_algo_stack()

    def _build_header(self) -> None:
        from PySide6.QtWidgets import QFrame
        banner = QFrame()
        banner.setFixedHeight(100)
        banner.setObjectName("page_banner")
        banner.setStyleSheet(f"""
            QFrame#page_banner {{
                background: transparent;
                border-left: 4px solid {Colors.ACCENT_ORANGE};
                border-bottom: 1px solid {Colors.BORDER};
                padding-left: 8px;
            }}
        """)
        
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(35, 0, 35, 0)
        banner_layout.setSpacing(4)
        banner_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        title = QLabel("🧬  Hashing Algorithms")
        title.setFont(Fonts.sans(24, bold=True))
        title.setStyleSheet(f"color: #ffffff; font-family: 'Segoe UI Emoji', {Fonts.SANS_FONT};")
        
        subtitle = QLabel("One-way cryptographic hash functions for data integrity.")
        subtitle.setFont(Fonts.sans(12))
        subtitle.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        
        banner_layout.addWidget(title)
        banner_layout.addWidget(subtitle)
        
        self._layout.setContentsMargins(0, 0, 0, 40)
        self._layout.setSpacing(30)
        self._layout.addWidget(banner)
        
        # Content layout for the rest of the page
        self._content_margin_widget = QWidget()
        self._content_layout = QVBoxLayout(self._content_margin_widget)
        self._content_layout.setContentsMargins(35, 0, 35, 0)
        self._content_layout.setSpacing(30)
        self._layout.addWidget(self._content_margin_widget)

    def _build_algo_cards(self) -> None:
        row = QHBoxLayout()
        row.setSpacing(12)
        algos = [
            ("md5",    "MD5",     "128-bit digest",   "🔵"),
            ("sha256", "SHA-256", "256-bit digest",   "🟢"),
            ("sha512", "SHA-512", "512-bit digest",   "🟣"),
            ("hmac",   "HMAC",   "Keyed-hash MAC",    "🔑"),
        ]
        self._cards: dict[str, CryptoCard] = {}
        for key, title, desc, icon in algos:
            card = CryptoCard(key, title, desc, icon, Colors.ACCENT_ORANGE)
            card.selected.connect(self._on_algo_selected)
            self._cards[key] = card
            row.addWidget(card)
        self._cards["sha256"].set_active(True)
        self._content_layout.addLayout(row)

    def _build_algo_stack(self) -> None:
        self._stack = QStackedWidget()
        self._panels = {
            "md5":    self._make_hash_panel("md5", "MD5"),
            "sha256": self._make_hash_panel("sha256", "SHA-256"),
            "sha512": self._make_hash_panel("sha512", "SHA-512"),
            "hmac":   self._make_hmac_panel(),
        }
        for p in self._panels.values():
            self._stack.addWidget(p)
        self._stack.setCurrentWidget(self._panels["sha256"])
        self._content_layout.addWidget(self._stack)

    def _on_algo_selected(self, key: str) -> None:
        for k, c in self._cards.items():
            c.set_active(k == key)
        self._stack.setCurrentWidget(self._panels[key])

    def _make_hash_panel(self, algo_key: str, algo_name: str) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        inp = CryptoTextArea("Input Data", "Enter text to hash…", accent=Colors.ACCENT_ORANGE)
        layout.addWidget(inp)

        out = CryptoTextArea("Hash Digest (hex)", "", read_only=True, accent=Colors.ACCENT_GREEN)
        layout.addWidget(out)

        btns = QHBoxLayout()
        hash_btn = ActionButton(f"Hash ({algo_name})", "primary", "🧬")
        btns.addWidget(hash_btn)

        # Verify section
        verify_lbl = QLabel("Expected hash:")
        verify_lbl.setFont(Fonts.sans(11))
        btns.addWidget(verify_lbl)
        expected = QLineEdit()
        expected.setPlaceholderText("Paste expected hash to verify")
        expected.setMinimumWidth(300)
        btns.addWidget(expected, 1)
        verify_btn = ActionButton("Verify", "success", "✓")
        btns.addWidget(verify_btn)
        
        clr = ActionButton("Clear", "ghost", "🧹")
        clr.clicked.connect(lambda: (inp.clear(), out.clear(), expected.clear()))
        btns.addWidget(clr)
        
        layout.addLayout(btns)

        fns = {"md5": md5_hash, "sha256": sha256_hash, "sha512": sha512_hash}

        def do_hash():
            text = inp.get_text()
            if not text:
                return
            r = fns[algo_key](text)
            out.set_text(r.output_text)
            log.crypto(f"{algo_name} hash → {r.duration_ms:.2f}ms")

        def do_verify():
            text = inp.get_text()
            exp = expected.text().strip()
            if not text or not exp:
                return
            r = verify_hash(text, exp, algo_key)
            if r.success:
                out.set_text(f"✓ MATCH — Hash verified successfully")
                log.success(f"{algo_name} hash verification: MATCH")
            else:
                out.set_text(f"✗ MISMATCH — Hash does not match")
                log.warning(f"{algo_name} hash verification: MISMATCH")

        hash_btn.clicked.connect(do_hash)
        verify_btn.clicked.connect(do_verify)
        return panel

    def _make_hmac_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("HMAC Key:"))
        self._hmac_key = QLineEdit()
        self._hmac_key.setPlaceholderText("Enter HMAC secret key")
        ctrl.addWidget(self._hmac_key, 1)
        ctrl.addWidget(QLabel("Algorithm:"))
        self._hmac_algo = QComboBox()
        self._hmac_algo.addItems(["sha256", "sha512", "md5"])
        ctrl.addWidget(self._hmac_algo)
        layout.addLayout(ctrl)

        self._hmac_input = CryptoTextArea("Input Data", "Enter text…", accent=Colors.ACCENT_ORANGE)
        layout.addWidget(self._hmac_input)

        self._hmac_output = CryptoTextArea("HMAC Digest (hex)", "", read_only=True,
                                            accent=Colors.ACCENT_GREEN)
        layout.addWidget(self._hmac_output)

        btns = QHBoxLayout()
        btn = ActionButton("Compute HMAC", "primary", "🔑")
        btn.clicked.connect(self._hmac_compute)
        btns.addWidget(btn)
        btns.addStretch()
        layout.addLayout(btns)
        return panel

    def _hmac_compute(self) -> None:
        text = self._hmac_input.get_text()
        key = self._hmac_key.text()
        algo = self._hmac_algo.currentText()
        if not text or not key:
            return
        r = hmac_hash(text, key, algo)
        self._hmac_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"HMAC-{algo.upper()} → {r.duration_ms:.2f}ms")
        else:
            log.error(f"HMAC error: {r.error}")
