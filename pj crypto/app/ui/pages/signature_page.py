"""Digital Signatures page — RSA-PSS, DSA, ECDSA."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QStackedWidget, QComboBox,
)
from PySide6.QtCore import Qt
from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.ui.widgets.crypto_card import CryptoCard
from app.ui.widgets.input_area import CryptoTextArea
from app.ui.widgets.action_button import ActionButton
from app.services.signatures import (
    rsa_pss_generate_keys, rsa_pss_sign, rsa_pss_verify,
    dsa_generate_keys, dsa_sign, dsa_verify,
    ecdsa_generate_keys, ecdsa_sign, ecdsa_verify,
)
from app.utils.logger import log


class SignaturePage(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(32, 30, 32, 30)
        self._layout.setSpacing(28)
        self.setWidget(container)

        self._keys: dict[str, dict] = {}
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
                border-left: 4px solid {Colors.ACCENT_CYAN};
                border-bottom: 1px solid {Colors.BORDER};
                padding-left: 8px;
            }}
        """)
        
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(35, 0, 35, 0)
        banner_layout.setSpacing(4)
        banner_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        title = QLabel("✍️  Digital Signatures")
        title.setFont(Fonts.sans(24, bold=True))
        title.setStyleSheet(f"color: #ffffff; font-family: 'Segoe UI Emoji', {Fonts.SANS_FONT};")
        
        subtitle = QLabel("Sign messages and verify authenticity with public-key signatures.")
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
            ("rsa_pss", "RSA-PSS",  "PKCS#1 PSS",  "🔏"),
            ("dsa",     "DSA",      "Digital Sig",   "📝"),
            ("ecdsa",   "ECDSA",    "Elliptic curve", "🌀"),
        ]
        self._cards: dict[str, CryptoCard] = {}
        for key, title, desc, icon in algos:
            card = CryptoCard(key, title, desc, icon, Colors.ACCENT_CYAN)
            card.selected.connect(self._on_algo_selected)
            self._cards[key] = card
            row.addWidget(card)
        self._cards["rsa_pss"].set_active(True)
        self._content_layout.addLayout(row)

    def _build_algo_stack(self) -> None:
        self._stack = QStackedWidget()
        self._panels = {
            "rsa_pss": self._make_sig_panel("rsa_pss", "RSA-PSS",
                rsa_pss_generate_keys, rsa_pss_sign, rsa_pss_verify),
            "dsa": self._make_sig_panel("dsa", "DSA",
                dsa_generate_keys, dsa_sign, dsa_verify),
            "ecdsa": self._make_ecdsa_panel(),
        }
        for p in self._panels.values():
            self._stack.addWidget(p)
        self._content_layout.addWidget(self._stack)

    def _on_algo_selected(self, key: str) -> None:
        for k, c in self._cards.items():
            c.set_active(k == key)
        self._stack.setCurrentWidget(self._panels[key])

    def _make_sig_panel(self, algo_key, algo_name, gen_fn, sign_fn, verify_fn) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)

        gen = ActionButton(f"Generate {algo_name} Keys", "primary", "🔑")
        layout.addWidget(gen)

        keys_display = CryptoTextArea("Keys", "Generate keys first…",
                                       read_only=True, accent=Colors.ACCENT_CYAN)
        layout.addWidget(keys_display)

        msg_input = CryptoTextArea("Message", "Enter message to sign…", accent=Colors.ACCENT_GREEN)
        layout.addWidget(msg_input)

        sig_output = CryptoTextArea("Signature (Base64)", "", read_only=True,
                                     accent=Colors.ACCENT_PURPLE)
        layout.addWidget(sig_output)

        btns = QHBoxLayout()
        sign_btn = ActionButton("Sign", "primary", "✍️")
        verify_btn = ActionButton("Verify", "success", "✓")
        btns.addWidget(sign_btn)
        btns.addWidget(verify_btn)
        
        clr_btn = ActionButton("Clear", "ghost", "🧹")
        clr_btn.clicked.connect(lambda: (msg_input.clear(), sig_output.clear(), verify_result.setText("")))
        btns.addWidget(clr_btn)
        
        btns.addStretch()
        layout.addLayout(btns)

        verify_result = QLabel("")
        verify_result.setFont(Fonts.sans(13, bold=True))
        layout.addWidget(verify_result)

        def do_gen():
            self._keys[algo_key] = gen_fn()
            k = self._keys[algo_key]
            keys_display.set_text(
                f"=== PUBLIC KEY ===\n{k['public_key']}\n"
                f"=== PRIVATE KEY ===\n{k['private_key']}"
            )
            log.success(f"{algo_name} key pair generated")

        def do_sign():
            if algo_key not in self._keys:
                log.warning(f"Generate {algo_name} keys first")
                return
            msg = msg_input.get_text()
            if not msg:
                return
            r = sign_fn(msg, self._keys[algo_key]["private_key"])
            sig_output.set_text(r.output_text)
            if r.success:
                log.crypto(f"{algo_name} sign → {r.duration_ms:.2f}ms")
            else:
                log.error(f"{algo_name} error: {r.error}")

        def do_verify():
            if algo_key not in self._keys:
                return
            msg = msg_input.get_text()
            sig = sig_output.get_text().strip()
            if not msg or not sig:
                return
            r = verify_fn(msg, sig, self._keys[algo_key]["public_key"])
            if r.success:
                verify_result.setStyleSheet(f"color: {Colors.ACCENT_GREEN};")
                verify_result.setText("✓ Signature is VALID")
                log.success(f"{algo_name} verify: VALID")
            else:
                verify_result.setStyleSheet(f"color: {Colors.ACCENT_RED};")
                verify_result.setText("✗ Signature is INVALID")
                log.warning(f"{algo_name} verify: INVALID")

        gen.clicked.connect(do_gen)
        sign_btn.clicked.connect(do_sign)
        verify_btn.clicked.connect(do_verify)
        return panel

    def _make_ecdsa_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Curve:"))
        self._ecdsa_curve = QComboBox()
        self._ecdsa_curve.addItems(["SECP256R1", "SECP384R1", "SECP521R1"])
        ctrl.addWidget(self._ecdsa_curve)
        gen = ActionButton("Generate ECDSA Keys", "primary", "🔑")
        ctrl.addWidget(gen)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        keys_display = CryptoTextArea("Keys", "", read_only=True, accent=Colors.ACCENT_CYAN)
        layout.addWidget(keys_display)

        msg_input = CryptoTextArea("Message", "Enter message…", accent=Colors.ACCENT_GREEN)
        layout.addWidget(msg_input)

        sig_output = CryptoTextArea("Signature", "", read_only=True, accent=Colors.ACCENT_PURPLE)
        layout.addWidget(sig_output)

        btns = QHBoxLayout()
        sign_btn = ActionButton("Sign", "primary", "✍️")
        verify_btn = ActionButton("Verify", "success", "✓")
        btns.addWidget(sign_btn)
        btns.addWidget(verify_btn)
        btns.addStretch()
        layout.addLayout(btns)

        result_lbl = QLabel("")
        result_lbl.setFont(Fonts.sans(13, bold=True))
        layout.addWidget(result_lbl)

        def do_gen():
            curve = self._ecdsa_curve.currentText()
            self._keys["ecdsa"] = ecdsa_generate_keys(curve)
            k = self._keys["ecdsa"]
            keys_display.set_text(
                f"Curve: {curve}\n\n=== PUBLIC KEY ===\n{k['public_key']}\n"
                f"=== PRIVATE KEY ===\n{k['private_key']}"
            )
            log.success(f"ECDSA key pair generated ({curve})")

        def do_sign():
            if "ecdsa" not in self._keys:
                log.warning("Generate ECDSA keys first")
                return
            msg = msg_input.get_text()
            if not msg:
                return
            r = ecdsa_sign(msg, self._keys["ecdsa"]["private_key"])
            sig_output.set_text(r.output_text)
            if r.success:
                log.crypto(f"ECDSA sign → {r.duration_ms:.2f}ms")

        def do_verify():
            if "ecdsa" not in self._keys:
                return
            msg = msg_input.get_text()
            sig = sig_output.get_text().strip()
            if not msg or not sig:
                return
            r = ecdsa_verify(msg, sig, self._keys["ecdsa"]["public_key"])
            if r.success:
                result_lbl.setStyleSheet(f"color: {Colors.ACCENT_GREEN};")
                result_lbl.setText("✓ Signature is VALID")
                log.success("ECDSA verify: VALID")
            else:
                result_lbl.setStyleSheet(f"color: {Colors.ACCENT_RED};")
                result_lbl.setText("✗ Signature is INVALID")
                log.warning("ECDSA verify: INVALID")

        gen.clicked.connect(do_gen)
        sign_btn.clicked.connect(do_sign)
        verify_btn.clicked.connect(do_verify)
        return panel
