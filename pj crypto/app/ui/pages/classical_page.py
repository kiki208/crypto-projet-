"""Classical Ciphers page — Caesar, Vigenère, Hill, One-Time Pad."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QStackedWidget, QSpinBox, QLineEdit, QFrame, QGridLayout,
    QPushButton,
)
from PySide6.QtCore import Qt

from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.ui.widgets.crypto_card import CryptoCard
from app.ui.widgets.input_area import CryptoTextArea
from app.ui.widgets.action_button import ActionButton
from app.services.classical import (
    caesar_encrypt, caesar_decrypt,
    vigenere_encrypt, vigenere_decrypt,
    hill_encrypt, hill_decrypt,
    otp_encrypt, otp_decrypt, otp_generate_key,
)
from app.utils.logger import log


class ClassicalPage(QScrollArea):
    """Interactive page for all classical cipher algorithms."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(32, 30, 32, 30)
        self._layout.setSpacing(28)
        self.setWidget(container)

        self._current_algo = "caesar"
        self._build_header()
        self._build_algo_cards()
        self._build_algo_stack()

    # ── Header ──────────────────────────────────────
    def _build_header(self) -> None:
        from PySide6.QtWidgets import QFrame
        banner = QFrame()
        banner.setFixedHeight(100)
        banner.setObjectName("page_banner")
        banner.setStyleSheet(f"""
            QFrame#page_banner {{
                background: transparent;
                border-left: 4px solid {Colors.ACCENT_BLUE};
                border-bottom: 1px solid {Colors.BORDER};
                padding-left: 8px;
            }}
        """)
        
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(35, 0, 35, 0)
        banner_layout.setSpacing(4)
        banner_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        title = QLabel("🔤  Classical Ciphers")
        title.setFont(Fonts.sans(24, bold=True))
        title.setStyleSheet(f"color: #ffffff; font-family: 'Segoe UI Emoji', {Fonts.SANS_FONT};")
        
        subtitle = QLabel("Traditional substitution and transposition ciphers for cryptographic foundations.")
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

    # ── Algorithm selector cards ────────────────────
    def _build_algo_cards(self) -> None:
        row = QHBoxLayout()
        row.setSpacing(12)
        algos = [
            ("caesar",   "Caesar",    "Shift cipher",   "🅰️"),
            ("vigenere", "Vigenère",  "Keyword cipher",  "🔡"),
            ("hill",     "Hill",      "Matrix cipher",   "📐"),
            ("otp",      "OTP",       "One-Time Pad",    "🎲"),
        ]
        self._cards: dict[str, CryptoCard] = {}
        for key, title, desc, icon in algos:
            card = CryptoCard(key, title, desc, icon, Colors.ACCENT_BLUE)
            card.selected.connect(self._on_algo_selected)
            self._cards[key] = card
            row.addWidget(card)

        self._cards["caesar"].set_active(True)
        self._content_layout.addLayout(row)

    # ── Stacked algorithm panels ────────────────────
    def _build_algo_stack(self) -> None:
        self._stack = QStackedWidget()
        self._panels = {
            "caesar":   self._make_caesar_panel(),
            "vigenere": self._make_vigenere_panel(),
            "hill":     self._make_hill_panel(),
            "otp":      self._make_otp_panel(),
        }
        for p in self._panels.values():
            self._stack.addWidget(p)
        self._stack.setCurrentWidget(self._panels["caesar"])
        self._content_layout.addWidget(self._stack)

    def _on_algo_selected(self, key: str) -> None:
        for k, card in self._cards.items():
            card.set_active(k == key)
        self._current_algo = key
        self._stack.setCurrentWidget(self._panels[key])

    # ═══════════════════════════════════════════════
    #  CAESAR PANEL
    # ═══════════════════════════════════════════════

    def _make_caesar_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        # Key: shift
        key_row = QHBoxLayout()
        key_lbl = QLabel("Shift (0-25):")
        key_lbl.setFont(Fonts.sans(12))
        key_row.addWidget(key_lbl)
        self._caesar_shift = QSpinBox()
        self._caesar_shift.setRange(0, 25)
        self._caesar_shift.setValue(3)
        self._caesar_shift.setFixedWidth(80)
        key_row.addWidget(self._caesar_shift)
        key_row.addStretch()
        layout.addLayout(key_row)

        # I/O
        io = QHBoxLayout()
        io.setSpacing(14)
        self._caesar_input = CryptoTextArea("Plaintext", "Enter text to encrypt…")
        self._caesar_output = CryptoTextArea("Ciphertext", "", read_only=True,
                                              accent=Colors.ACCENT_GREEN)
        io.addWidget(self._caesar_input)
        io.addWidget(self._caesar_output)
        layout.addLayout(io)

        # Buttons
        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        enc.clicked.connect(self._caesar_enc)
        dec = ActionButton("Decrypt", "success", "🔓")
        dec.clicked.connect(self._caesar_dec)
        clr = ActionButton("Clear", "ghost", "🧹")
        clr.clicked.connect(lambda: (self._caesar_input.clear(), self._caesar_output.clear()))
        btns.addWidget(enc)
        btns.addWidget(dec)
        btns.addWidget(clr)
        btns.addStretch()
        layout.addLayout(btns)

        return panel

    def _caesar_enc(self) -> None:
        text = self._caesar_input.get_text()
        if not text:
            return
        r = caesar_encrypt(text, self._caesar_shift.value())
        self._caesar_output.set_text(r.output_text)
        log.crypto(f"Caesar encrypt: shift={self._caesar_shift.value()} → {r.duration_ms:.2f}ms")

    def _caesar_dec(self) -> None:
        text = self._caesar_input.get_text() or self._caesar_output.get_text()
        if not text:
            return
        r = caesar_decrypt(text, self._caesar_shift.value())
        self._caesar_output.set_text(r.output_text)
        log.crypto(f"Caesar decrypt: shift={self._caesar_shift.value()} → {r.duration_ms:.2f}ms")

    # ═══════════════════════════════════════════════
    #  VIGENÈRE PANEL
    # ═══════════════════════════════════════════════

    def _make_vigenere_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        key_row = QHBoxLayout()
        key_lbl = QLabel("Keyword:")
        key_lbl.setFont(Fonts.sans(12))
        key_row.addWidget(key_lbl)
        self._vig_key = QLineEdit()
        self._vig_key.setPlaceholderText("e.g. SECRET")
        self._vig_key.setMaximumWidth(250)
        key_row.addWidget(self._vig_key)
        key_row.addStretch()
        layout.addLayout(key_row)

        io = QHBoxLayout()
        io.setSpacing(14)
        self._vig_input = CryptoTextArea("Plaintext", "Enter text…")
        self._vig_output = CryptoTextArea("Ciphertext", "", read_only=True,
                                           accent=Colors.ACCENT_GREEN)
        io.addWidget(self._vig_input)
        io.addWidget(self._vig_output)
        layout.addLayout(io)

        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        enc.clicked.connect(self._vig_enc)
        dec = ActionButton("Decrypt", "success", "🔓")
        dec.clicked.connect(self._vig_dec)
        clr = ActionButton("Clear", "ghost", "🧹")
        clr.clicked.connect(lambda: (self._vig_input.clear(), self._vig_output.clear()))
        btns.addWidget(enc)
        btns.addWidget(dec)
        btns.addWidget(clr)
        btns.addStretch()
        layout.addLayout(btns)

        return panel

    def _vig_enc(self) -> None:
        text = self._vig_input.get_text()
        key = self._vig_key.text()
        if not text or not key:
            return
        r = vigenere_encrypt(text, key)
        self._vig_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"Vigenère encrypt: key={key} → {r.duration_ms:.2f}ms")
        else:
            log.error(f"Vigenère error: {r.error}")

    def _vig_dec(self) -> None:
        text = self._vig_input.get_text() or self._vig_output.get_text()
        key = self._vig_key.text()
        if not text or not key:
            return
        r = vigenere_decrypt(text, key)
        self._vig_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"Vigenère decrypt: key={key} → {r.duration_ms:.2f}ms")

    # ═══════════════════════════════════════════════
    #  HILL PANEL
    # ═══════════════════════════════════════════════

    def _make_hill_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        # ── Size toggle (modern segmented control) ──
        size_row = QHBoxLayout()
        size_row.setSpacing(12)

        size_label = QLabel("Matrix Size:")
        size_label.setFont(Fonts.sans(12, bold=True))
        size_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY};")
        size_row.addWidget(size_label)

        # Toggle container
        toggle_frame = QFrame()
        toggle_frame.setFixedSize(180, 38)
        toggle_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_INPUT};
                border: 1px solid {Colors.BORDER};
                border-radius: 10px;
            }}
        """)
        toggle_layout = QHBoxLayout(toggle_frame)
        toggle_layout.setContentsMargins(3, 3, 3, 3)
        toggle_layout.setSpacing(3)

        self._hill_btn_2x2 = QPushButton("2 × 2")
        self._hill_btn_3x3 = QPushButton("3 × 3")

        for btn in (self._hill_btn_2x2, self._hill_btn_3x3):
            btn.setFixedHeight(32)
            btn.setFont(Fonts.sans(11, bold=True))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self._hill_size = 2
        self._update_hill_toggle_style()

        self._hill_btn_2x2.clicked.connect(lambda: self._set_hill_size(2))
        self._hill_btn_3x3.clicked.connect(lambda: self._set_hill_size(3))

        toggle_layout.addWidget(self._hill_btn_2x2)
        toggle_layout.addWidget(self._hill_btn_3x3)

        size_row.addWidget(toggle_frame)
        size_row.addStretch()
        layout.addLayout(size_row)

        # ── Key matrix label ──
        self._hill_matrix_label = QLabel("2×2 Key Matrix:")
        self._hill_matrix_label.setFont(Fonts.sans(12))
        self._hill_matrix_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        layout.addWidget(self._hill_matrix_label)

        # ── Matrix grid container ──
        self._hill_grid_container = QWidget()
        self._hill_grid_layout = QGridLayout(self._hill_grid_container)
        self._hill_grid_layout.setSpacing(6)
        self._hill_matrix = []
        self._build_hill_grid(2)
        layout.addWidget(self._hill_grid_container)

        # ── I/O ──
        io = QHBoxLayout()
        io.setSpacing(14)
        self._hill_input = CryptoTextArea("Plaintext", "Enter text (alpha only)…")
        self._hill_output = CryptoTextArea("Ciphertext", "", read_only=True,
                                            accent=Colors.ACCENT_GREEN)
        io.addWidget(self._hill_input)
        io.addWidget(self._hill_output)
        layout.addLayout(io)

        # ── Buttons ──
        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        enc.clicked.connect(self._hill_enc)
        dec = ActionButton("Decrypt", "success", "🔓")
        dec.clicked.connect(self._hill_dec)
        btns.addWidget(enc)
        btns.addWidget(dec)
        btns.addStretch()
        layout.addLayout(btns)

        return panel

    def _update_hill_toggle_style(self) -> None:
        """Style the active/inactive toggle buttons."""
        active_style = f"""
            QPushButton {{
                background-color: {Colors.ACCENT_BLUE};
                color: #ffffff;
                border: none;
                border-radius: 8px;
                font-weight: 700;
                outline: none;
            }}
        """
        inactive_style = f"""
            QPushButton {{
                background-color: transparent;
                color: {Colors.TEXT_MUTED};
                border: none;
                border-radius: 8px;
                outline: none;
            }}
            QPushButton:hover {{
                color: {Colors.TEXT_PRIMARY};
                background-color: {Colors.BG_HOVER};
            }}
        """
        if self._hill_size == 2:
            self._hill_btn_2x2.setStyleSheet(active_style)
            self._hill_btn_3x3.setStyleSheet(inactive_style)
        else:
            self._hill_btn_2x2.setStyleSheet(inactive_style)
            self._hill_btn_3x3.setStyleSheet(active_style)

    def _build_hill_grid(self, n: int) -> None:
        """Build the NxN spin-box grid for the key matrix."""
        # Clear existing widgets
        while self._hill_grid_layout.count():
            item = self._hill_grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        defaults_2 = [[6, 24], [1, 13]]
        defaults_3 = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        defaults = defaults_2 if n == 2 else defaults_3

        self._hill_matrix = []
        for r in range(n):
            row = []
            for c in range(n):
                spin = QSpinBox()
                spin.setRange(0, 25)
                spin.setValue(defaults[r][c])
                spin.setFixedSize(70, 36)
                spin.setFont(Fonts.mono(12))
                spin.setStyleSheet(f"""
                    QSpinBox {{
                        background-color: {Colors.BG_INPUT};
                        color: {Colors.TEXT_PRIMARY};
                        border: 1px solid {Colors.BORDER};
                        border-radius: 8px;
                        padding: 4px 8px;
                    }}
                    QSpinBox:focus {{
                        border-color: {Colors.ACCENT_BLUE};
                    }}
                """)
                self._hill_grid_layout.addWidget(spin, r, c)
                row.append(spin)
            self._hill_matrix.append(row)

    def _set_hill_size(self, n: int) -> None:
        """Switch between 2×2 and 3×3 matrix."""
        if self._hill_size == n:
            return
        self._hill_size = n
        self._update_hill_toggle_style()
        self._hill_matrix_label.setText(f"{n}×{n} Key Matrix:")
        self._build_hill_grid(n)

    def _get_hill_matrix(self) -> list:
        n = self._hill_size
        return [[self._hill_matrix[r][c].value() for c in range(n)] for r in range(n)]

    def _hill_enc(self) -> None:
        text = self._hill_input.get_text()
        if not text:
            return
        r = hill_encrypt(text, self._get_hill_matrix())
        self._hill_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"Hill {self._hill_size}×{self._hill_size} encrypt → {r.duration_ms:.2f}ms")
        else:
            log.error(f"Hill error: {r.error}")

    def _hill_dec(self) -> None:
        text = self._hill_input.get_text() or self._hill_output.get_text()
        if not text:
            return
        r = hill_decrypt(text, self._get_hill_matrix())
        self._hill_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"Hill {self._hill_size}×{self._hill_size} decrypt → {r.duration_ms:.2f}ms")
        else:
            log.error(f"Hill error: {r.error}")

    # ═══════════════════════════════════════════════
    #  ONE-TIME PAD PANEL
    # ═══════════════════════════════════════════════

    def _make_otp_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        key_row = QHBoxLayout()
        key_lbl = QLabel("Key:")
        key_lbl.setFont(Fonts.sans(12))
        key_row.addWidget(key_lbl)
        self._otp_key = QLineEdit()
        self._otp_key.setPlaceholderText("Auto-generated or enter manually")
        key_row.addWidget(self._otp_key, 1)
        gen = ActionButton("Generate Key", "primary")
        gen.clicked.connect(self._otp_gen_key)
        key_row.addWidget(gen)
        layout.addLayout(key_row)

        io = QHBoxLayout()
        io.setSpacing(14)
        self._otp_input = CryptoTextArea("Plaintext", "Enter text…")
        self._otp_output = CryptoTextArea("Ciphertext", "", read_only=True,
                                           accent=Colors.ACCENT_GREEN)
        io.addWidget(self._otp_input)
        io.addWidget(self._otp_output)
        layout.addLayout(io)

        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        enc.clicked.connect(self._otp_enc)
        dec = ActionButton("Decrypt", "success", "🔓")
        dec.clicked.connect(self._otp_dec)
        btns.addWidget(enc)
        btns.addWidget(dec)
        btns.addStretch()
        layout.addLayout(btns)

        return panel

    def _otp_gen_key(self) -> None:
        text = self._otp_input.get_text()
        length = max(len([c for c in text if c.isalpha()]), 16)
        self._otp_key.setText(otp_generate_key(length))
        log.info(f"OTP key generated: {length} characters")

    def _otp_enc(self) -> None:
        text = self._otp_input.get_text()
        key = self._otp_key.text()
        if not text or not key:
            return
        r = otp_encrypt(text, key)
        self._otp_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"OTP encrypt → {r.duration_ms:.2f}ms")
        else:
            log.error(f"OTP error: {r.error}")

    def _otp_dec(self) -> None:
        text = self._otp_input.get_text() or self._otp_output.get_text()
        key = self._otp_key.text()
        if not text or not key:
            return
        r = otp_decrypt(text, key)
        self._otp_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"OTP decrypt → {r.duration_ms:.2f}ms")
