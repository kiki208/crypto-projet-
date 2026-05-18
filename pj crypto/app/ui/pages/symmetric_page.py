"""Symmetric Crypto page — RC4, DES, 3DES, AES (ECB/CBC/CTR)."""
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
from app.ui.widgets.iv_display import IVDisplay
from app.services.symmetric import (
    rc4_encrypt, rc4_decrypt,
    des_encrypt, des_decrypt,
    triple_des_encrypt, triple_des_decrypt,
    aes_encrypt, aes_decrypt,
    generate_key,
)
from app.utils.logger import log


class SymmetricPage(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(40, 35, 40, 35)
        self._layout.setSpacing(35)
        self.setWidget(container)

        self._current_algo = "aes"
        self._keys: dict[str, bytes] = {}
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
                border-left: 4px solid {Colors.ACCENT_PURPLE};
                border-bottom: 1px solid {Colors.BORDER};
                padding-left: 8px;
            }}
        """)
        
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(35, 0, 35, 0)
        banner_layout.setSpacing(4)
        banner_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        title = QLabel("🔑  Symmetric Cryptography")
        title.setFont(Fonts.sans(24, bold=True))
        title.setStyleSheet(f"color: #ffffff; font-family: 'Segoe UI Emoji', {Fonts.SANS_FONT};")
        
        subtitle = QLabel("Block and stream ciphers with symmetric key encryption.")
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
            ("aes",  "AES",  "Advanced Encryption Standard", "🛡️"),
            ("des",  "DES",  "Data Encryption Standard",     "🔐"),
            ("3des", "3DES", "Triple DES",                   "🔐"),
            ("rc4",  "RC4",  "Stream cipher",                "🌊"),
        ]
        self._cards: dict[str, CryptoCard] = {}
        for key, title, desc, icon in algos:
            card = CryptoCard(key, title, desc, icon, Colors.ACCENT_PURPLE)
            card.selected.connect(self._on_algo_selected)
            self._cards[key] = card
            row.addWidget(card)
        self._cards["aes"].set_active(True)
        self._content_layout.addLayout(row)

    def _build_algo_stack(self) -> None:
        self._stack = QStackedWidget()
        self._panels = {
            "aes":  self._make_aes_panel(),
            "des":  self._make_block_panel("DES", 8),
            "3des": self._make_block_panel("3DES", 24),
            "rc4":  self._make_rc4_panel(),
        }
        for p in self._panels.values():
            self._stack.addWidget(p)
        self._content_layout.addWidget(self._stack)

    def _on_algo_selected(self, key: str) -> None:
        for k, c in self._cards.items():
            c.set_active(k == key)
        self._current_algo = key
        self._stack.setCurrentWidget(self._panels[key])

    # ═══ AES Panel ══════════════════════════════════
    def _make_aes_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        # Controls
        ctrl = QHBoxLayout()
        ctrl.setSpacing(12)

        ctrl.addWidget(QLabel("Mode:"))
        self._aes_mode = QComboBox()
        self._aes_mode.addItems(["CBC", "ECB", "CTR"])
        ctrl.addWidget(self._aes_mode)

        ctrl.addWidget(QLabel("Key size:"))
        self._aes_keysize = QComboBox()
        self._aes_keysize.addItems(["128", "192", "256"])
        self._aes_keysize.setCurrentText("256")
        ctrl.addWidget(self._aes_keysize)

        ctrl.addWidget(QLabel("Key (hex):"))
        self._aes_key = QLineEdit()
        self._aes_key.setPlaceholderText("Generate or paste hex key")
        ctrl.addWidget(self._aes_key, 1)

        gen = ActionButton("Generate", "primary")
        gen.clicked.connect(self._aes_gen_key)
        ctrl.addWidget(gen)
        layout.addLayout(ctrl)

        # ── IV Display Widget ──
        self._aes_iv = IVDisplay()
        layout.addWidget(self._aes_iv)

        # Update IV visibility when mode changes
        self._aes_mode.currentTextChanged.connect(self._aes_iv.set_mode_visibility)

        # I/O
        io = QHBoxLayout()
        io.setSpacing(14)
        self._aes_input = CryptoTextArea("Plaintext", "Enter text…", accent=Colors.ACCENT_PURPLE)
        self._aes_output = CryptoTextArea("Ciphertext (Base64)", "", read_only=True,
                                           accent=Colors.ACCENT_GREEN)
        io.addWidget(self._aes_input)
        io.addWidget(self._aes_output)
        layout.addLayout(io)

        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        enc.clicked.connect(self._aes_enc)
        dec = ActionButton("Decrypt", "success", "🔓")
        dec.clicked.connect(self._aes_dec)
        btns.addWidget(enc)
        btns.addWidget(dec)
        
        clr = ActionButton("Clear", "ghost", "🧹")
        clr.clicked.connect(lambda: (self._aes_input.clear(), self._aes_output.clear(), self._aes_iv.clear()))
        btns.addWidget(clr)
        
        btns.addStretch()
        layout.addLayout(btns)
        return panel

    def _aes_gen_key(self) -> None:
        ks = int(self._aes_keysize.currentText())
        key = generate_key("AES", ks)
        self._keys["aes"] = key
        self._aes_key.setText(key.hex())
        log.info(f"AES-{ks} key generated")

    def _get_aes_key(self) -> bytes:
        hex_str = self._aes_key.text().strip()
        if hex_str:
            return bytes.fromhex(hex_str)
        if "aes" not in self._keys:
            self._aes_gen_key()
        return self._keys["aes"]

    def _aes_enc(self) -> None:
        text = self._aes_input.get_text()
        if not text:
            return
        key = self._get_aes_key()
        mode = self._aes_mode.currentText()
        r = aes_encrypt(text, key, mode)
        self._aes_output.set_text(r.output_text)

        # Show the IV/Nonce in the dedicated widget
        iv_hex = r.details.get("iv_hex", "")
        if iv_hex:
            label = "Nonce" if mode == "CTR" else "IV"
            self._aes_iv.set_iv(iv_hex, label=label)
        else:
            self._aes_iv.clear()

        if r.success:
            log.crypto(f"AES-{len(key)*8} {mode} encrypt → {r.duration_ms:.2f}ms")
        else:
            log.error(f"AES error: {r.error}")

    def _aes_dec(self) -> None:
        ct = self._aes_output.get_text() or self._aes_input.get_text()
        if not ct:
            return
        key = self._get_aes_key()
        mode = self._aes_mode.currentText()

        # Use the IV from the display widget if available
        iv_hex = self._aes_iv.get_iv()
        r = aes_decrypt(ct.strip(), key, mode, iv_hex=iv_hex)
        self._aes_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"AES-{len(key)*8} {mode} decrypt → {r.duration_ms:.2f}ms")
        else:
            log.error(f"AES error: {r.error}")

    # ═══ DES / 3DES Panel (generic) ═════════════════
    def _make_block_panel(self, algo: str, key_len: int) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Mode:"))
        mode_cb = QComboBox()
        mode_cb.addItems(["CBC", "ECB"])
        ctrl.addWidget(mode_cb)

        ctrl.addWidget(QLabel("Key (hex):"))
        key_input = QLineEdit()
        key_input.setPlaceholderText(f"{key_len} bytes hex key")
        ctrl.addWidget(key_input, 1)

        gen = ActionButton("Generate", "primary")
        ctrl.addWidget(gen)
        layout.addLayout(ctrl)

        # ── IV Display Widget ──
        iv_widget = IVDisplay()
        layout.addWidget(iv_widget)

        # Update IV visibility when mode changes
        mode_cb.currentTextChanged.connect(iv_widget.set_mode_visibility)

        io = QHBoxLayout()
        io.setSpacing(14)
        inp = CryptoTextArea("Plaintext", "Enter text…", accent=Colors.ACCENT_PURPLE)
        out = CryptoTextArea("Ciphertext (Base64)", "", read_only=True,
                              accent=Colors.ACCENT_GREEN)
        io.addWidget(inp)
        io.addWidget(out)
        layout.addLayout(io)

        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        dec = ActionButton("Decrypt", "success", "🔓")
        btns.addWidget(enc)
        btns.addWidget(dec)
        
        clr = ActionButton("Clear", "ghost", "🧹")
        clr.clicked.connect(lambda: (inp.clear(), out.clear(), key_input.clear(), iv_widget.clear()))
        btns.addWidget(clr)
        
        btns.addStretch()
        layout.addLayout(btns)

        # Wire up
        alg_lower = algo.lower().replace("3des", "3des")

        def do_gen():
            k = generate_key(algo, key_len * 8)
            self._keys[alg_lower] = k
            key_input.setText(k.hex())
            log.info(f"{algo} key generated ({key_len} bytes)")

        def get_key():
            h = key_input.text().strip()
            if h:
                return bytes.fromhex(h)
            if alg_lower not in self._keys:
                do_gen()
            return self._keys[alg_lower]

        def do_enc():
            t = inp.get_text()
            if not t:
                return
            k = get_key()
            m = mode_cb.currentText()
            if algo == "DES":
                r = des_encrypt(t, k, m)
            else:
                r = triple_des_encrypt(t, k, m)
            out.set_text(r.output_text)

            # Show IV in the dedicated widget
            iv_hex = r.details.get("iv_hex", "")
            if iv_hex:
                iv_widget.set_iv(iv_hex, label="IV")
            else:
                iv_widget.clear()

            if r.success:
                log.crypto(f"{algo} {m} encrypt → {r.duration_ms:.2f}ms")
            else:
                log.error(f"{algo} error: {r.error}")

        def do_dec():
            ct = out.get_text() or inp.get_text()
            if not ct:
                return
            k = get_key()
            m = mode_cb.currentText()

            # Use IV from the display widget if available
            iv_hex = iv_widget.get_iv()
            if algo == "DES":
                r = des_decrypt(ct.strip(), k, m, iv_hex=iv_hex)
            else:
                r = triple_des_decrypt(ct.strip(), k, m, iv_hex=iv_hex)
            out.set_text(r.output_text)
            if r.success:
                log.crypto(f"{algo} {m} decrypt → {r.duration_ms:.2f}ms")
            else:
                log.error(f"{algo} error: {r.error}")

        gen.clicked.connect(do_gen)
        enc.clicked.connect(do_enc)
        dec.clicked.connect(do_dec)
        return panel

    # ═══ RC4 Panel ══════════════════════════════════
    def _make_rc4_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Key (hex):"))
        self._rc4_key = QLineEdit()
        self._rc4_key.setPlaceholderText("16 bytes hex key")
        ctrl.addWidget(self._rc4_key, 1)
        gen = ActionButton("Generate", "primary")
        gen.clicked.connect(self._rc4_gen_key)
        ctrl.addWidget(gen)
        layout.addLayout(ctrl)

        io = QHBoxLayout()
        io.setSpacing(14)
        self._rc4_input = CryptoTextArea("Plaintext", "Enter text…", accent=Colors.ACCENT_PURPLE)
        self._rc4_output = CryptoTextArea("Ciphertext (Base64)", "", read_only=True,
                                           accent=Colors.ACCENT_GREEN)
        io.addWidget(self._rc4_input)
        io.addWidget(self._rc4_output)
        layout.addLayout(io)

        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        enc.clicked.connect(self._rc4_enc)
        dec = ActionButton("Decrypt", "success", "🔓")
        dec.clicked.connect(self._rc4_dec)
        btns.addWidget(enc)
        btns.addWidget(dec)
        
        clr = ActionButton("Clear", "ghost", "🧹")
        clr.clicked.connect(lambda: (self._rc4_input.clear(), self._rc4_output.clear(), self._rc4_key.clear()))
        btns.addWidget(clr)
        
        btns.addStretch()
        layout.addLayout(btns)
        return panel

    def _rc4_gen_key(self) -> None:
        k = generate_key("RC4", 128)
        self._keys["rc4"] = k
        self._rc4_key.setText(k.hex())
        log.info("RC4 key generated (16 bytes)")

    def _get_rc4_key(self) -> bytes:
        h = self._rc4_key.text().strip()
        if h:
            return bytes.fromhex(h)
        if "rc4" not in self._keys:
            self._rc4_gen_key()
        return self._keys["rc4"]

    def _rc4_enc(self) -> None:
        text = self._rc4_input.get_text()
        if not text:
            return
        r = rc4_encrypt(text, self._get_rc4_key())
        self._rc4_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"RC4 encrypt → {r.duration_ms:.2f}ms")

    def _rc4_dec(self) -> None:
        ct = self._rc4_output.get_text() or self._rc4_input.get_text()
        if not ct:
            return
        r = rc4_decrypt(ct.strip(), self._get_rc4_key())
        self._rc4_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"RC4 decrypt → {r.duration_ms:.2f}ms")
