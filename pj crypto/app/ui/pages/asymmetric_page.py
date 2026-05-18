"""Asymmetric Crypto page — RSA, DH, ElGamal, ECC, ECDH.

All heavy crypto operations are dispatched to background threads so the UI
never freezes.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QStackedWidget, QComboBox, QTextEdit,
)
from PySide6.QtCore import Qt, QTimer

from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.ui.widgets.crypto_card import CryptoCard
from app.ui.widgets.input_area import CryptoTextArea
from app.ui.widgets.action_button import ActionButton
from app.utils.crypto_worker import CryptoWorker
from app.services.asymmetric import (
    rsa_generate_keys, rsa_encrypt, rsa_decrypt,
    dh_generate_parameters,
    elgamal_generate_keys, elgamal_encrypt, elgamal_decrypt,
    ecc_generate_keys, ecdh_key_exchange,
)
from app.utils.logger import log


class AsymmetricPage(QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(32, 30, 32, 30)
        self._layout.setSpacing(28)
        self.setWidget(container)

        self._rsa_keys = {}
        self._eg_keys = {}
        # Keep references to active workers so they aren't garbage-collected
        self._active_workers: list[CryptoWorker] = []
        self._build_header()
        self._build_algo_cards()
        self._build_algo_stack()

    # ── helpers ──────────────────────────────────────
    def _run_async(self, fn, on_done, on_error=None, btn=None, loading_text=None):
        """Fire *fn* on a background thread.

        Optionally puts *btn* into a loading state while the work runs.
        """
        original_text = None
        if btn and loading_text:
            original_text = btn.text()
            btn.setText(loading_text)
            btn.setEnabled(False)

        worker = CryptoWorker(fn)

        def _on_done(result):
            if btn and original_text is not None:
                btn.setText(original_text)
                btn.setEnabled(True)
            on_done(result)
            self._cleanup_worker(worker)

        def _on_error(err):
            if btn and original_text is not None:
                btn.setText(original_text)
                btn.setEnabled(True)
            if on_error:
                on_error(err)
            else:
                log.error(f"Crypto error: {err}")
            self._cleanup_worker(worker)

        worker.finished_with_result.connect(_on_done)
        worker.error_occurred.connect(_on_error)
        self._active_workers.append(worker)
        worker.start()

    def _cleanup_worker(self, worker: CryptoWorker):
        """Remove finished worker from the keep-alive list."""
        try:
            self._active_workers.remove(worker)
        except ValueError:
            pass
        # Schedule deletion on next event loop tick
        worker.deleteLater()

    # ── header ───────────────────────────────────────
    def _build_header(self) -> None:
        from PySide6.QtWidgets import QFrame
        banner = QFrame()
        banner.setFixedHeight(100)
        banner.setObjectName("page_banner")
        banner.setStyleSheet(f"""
            QFrame#page_banner {{
                background: transparent;
                border-left: 4px solid {Colors.ACCENT_GREEN};
                border-bottom: 1px solid {Colors.BORDER};
                padding-left: 8px;
            }}
        """)
        
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(35, 0, 35, 0)
        banner_layout.setSpacing(4)
        banner_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        title = QLabel("🔐  Asymmetric Cryptography")
        title.setFont(Fonts.sans(24, bold=True))
        title.setStyleSheet(f"color: #ffffff; font-family: 'Segoe UI Emoji', {Fonts.SANS_FONT};")
        
        subtitle = QLabel("Public-key cryptography and key exchange protocols.")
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
            ("rsa",  "RSA",  "Public-key encryption", "🔐"),
            ("dh",   "DH",   "Key exchange",          "🤝"),
            ("eg",   "ElGamal", "Probabilistic",      "🎲"),
            ("ecc",  "ECC",  "Elliptic curves",       "🌀"),
            ("ecdh", "ECDH", "EC key exchange",        "🔗"),
        ]
        self._cards: dict[str, CryptoCard] = {}
        for key, title, desc, icon in algos:
            card = CryptoCard(key, title, desc, icon, Colors.ACCENT_GREEN)
            card.selected.connect(self._on_algo_selected)
            self._cards[key] = card
            row.addWidget(card)
        self._cards["rsa"].set_active(True)
        self._content_layout.addLayout(row)

    def _build_algo_stack(self) -> None:
        self._stack = QStackedWidget()
        self._panels = {
            "rsa":  self._make_rsa_panel(),
            "dh":   self._make_dh_panel(),
            "eg":   self._make_elgamal_panel(),
            "ecc":  self._make_ecc_panel(),
            "ecdh": self._make_ecdh_panel(),
        }
        for p in self._panels.values():
            self._stack.addWidget(p)
        self._content_layout.addWidget(self._stack)

    def _on_algo_selected(self, key: str) -> None:
        for k, c in self._cards.items():
            c.set_active(k == key)
        self._stack.setCurrentWidget(self._panels[key])

    # ═══ RSA ════════════════════════════════════════
    def _make_rsa_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(24)
        layout.setContentsMargins(10, 10, 10, 10)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Key size:"))
        self._rsa_ks = QComboBox()
        self._rsa_ks.addItems(["1024", "2048", "4096"])
        self._rsa_ks.setCurrentText("2048")
        ctrl.addWidget(self._rsa_ks)
        self._rsa_gen_btn = ActionButton("Generate Keys", "primary", "🔑")
        self._rsa_gen_btn.clicked.connect(self._rsa_gen)
        ctrl.addWidget(self._rsa_gen_btn)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        self._rsa_keys_display = CryptoTextArea("Keys (PEM)", "Generate keys first…",
                                                 read_only=True, accent=Colors.ACCENT_CYAN)
        layout.addWidget(self._rsa_keys_display)

        io = QHBoxLayout()
        io.setSpacing(28)
        self._rsa_input = CryptoTextArea("Plaintext", "Enter text (< 190 bytes for 2048-bit)…",
                                          accent=Colors.ACCENT_GREEN)
        self._rsa_output = CryptoTextArea("Ciphertext (Base64)", "", read_only=True,
                                           accent=Colors.ACCENT_PURPLE)
        io.addWidget(self._rsa_input)
        io.addWidget(self._rsa_output)
        layout.addLayout(io)

        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        enc.clicked.connect(self._rsa_enc)
        dec = ActionButton("Decrypt", "success", "🔓")
        dec.clicked.connect(self._rsa_dec)
        btns.addWidget(enc)
        btns.addWidget(dec)
        btns.addStretch()
        layout.addLayout(btns)
        return panel

    def _rsa_gen(self) -> None:
        ks = int(self._rsa_ks.currentText())
        log.info(f"Generating RSA-{ks} keys…")

        def _on_done(keys):
            self._rsa_keys = keys
            display = (
                f"=== PUBLIC KEY ===\n{keys['public_key']}\n"
                f"=== PRIVATE KEY ===\n{keys['private_key']}"
            )
            self._rsa_keys_display.set_text(display)
            log.success(f"RSA-{ks} key pair generated")

        self._run_async(
            lambda: rsa_generate_keys(ks),
            on_done=_on_done,
            btn=self._rsa_gen_btn,
            loading_text="  ⏳  Generating…",
        )

    def _rsa_enc(self) -> None:
        if not self._rsa_keys:
            log.warning("Generate RSA keys first")
            return
        text = self._rsa_input.get_text()
        if not text:
            return
        r = rsa_encrypt(text, self._rsa_keys["public_key"])
        self._rsa_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"RSA encrypt → {r.duration_ms:.2f}ms")
        else:
            log.error(f"RSA error: {r.error}")

    def _rsa_dec(self) -> None:
        if not self._rsa_keys:
            return
        ct = self._rsa_output.get_text()
        if not ct:
            return
        r = rsa_decrypt(ct.strip(), self._rsa_keys["private_key"])
        self._rsa_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"RSA decrypt → {r.duration_ms:.2f}ms")
        else:
            log.error(f"RSA error: {r.error}")

    # ═══ DH ═════════════════════════════════════════
    def _make_dh_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)

        desc = QLabel(
            "Diffie-Hellman key exchange simulation — Alice and Bob agree on "
            "a shared secret over an insecure channel."
        )
        desc.setFont(Fonts.sans(12))
        desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        self._dh_run_btn = ActionButton("Run DH Key Exchange", "primary", "🤝")
        layout.addWidget(self._dh_run_btn)

        self._dh_output = CryptoTextArea("Results", "", read_only=True, accent=Colors.ACCENT_GREEN)
        layout.addWidget(self._dh_output)

        self._dh_run_btn.clicked.connect(self._do_dh)
        return panel

    def _do_dh(self) -> None:
        log.info("Running DH key exchange (2048-bit)…")
        self._dh_output.set_text("⏳ Generating DH parameters — please wait…")

        def _on_done(r):
            cached_tag = " (cached params)" if r.get("cached_params") else ""
            text = (
                f"Alice shared secret: {r['alice_shared'][:64]}…\n"
                f"Bob shared secret:   {r['bob_shared'][:64]}…\n"
                f"Secrets match: {'✓ YES' if r['match'] else '✗ NO'}\n"
                f"Derived key (AES-256): {r['derived_key']}\n"
                f"Time: {r['duration_ms']:.1f}ms{cached_tag}"
            )
            self._dh_output.set_text(text)
            log.success(
                f"DH exchange complete — match={r['match']} "
                f"({r['duration_ms']:.1f}ms){cached_tag}"
            )

        def _on_error(err):
            self._dh_output.set_text(f"❌ Error: {err}")
            log.error(f"DH exchange failed: {err}")

        self._run_async(
            lambda: dh_generate_parameters(2048),
            on_done=_on_done,
            on_error=_on_error,
            btn=self._dh_run_btn,
            loading_text="  ⏳  Computing…",
        )

    # ═══ ElGamal ════════════════════════════════════
    def _make_elgamal_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)

        self._eg_gen_btn = ActionButton("Generate ElGamal Keys", "primary", "🔑")
        self._eg_gen_btn.clicked.connect(self._eg_gen)
        layout.addWidget(self._eg_gen_btn)

        self._eg_keys_display = CryptoTextArea("Keys", "", read_only=True, accent=Colors.ACCENT_CYAN)
        layout.addWidget(self._eg_keys_display)

        io = QHBoxLayout()
        self._eg_input = CryptoTextArea("Plaintext", "Enter short text…", accent=Colors.ACCENT_GREEN)
        self._eg_output = CryptoTextArea("Ciphertext", "", read_only=True, accent=Colors.ACCENT_PURPLE)
        io.addWidget(self._eg_input)
        io.addWidget(self._eg_output)
        layout.addLayout(io)

        btns = QHBoxLayout()
        enc = ActionButton("Encrypt", "primary", "🔒")
        enc.clicked.connect(self._eg_enc)
        dec = ActionButton("Decrypt", "success", "🔓")
        dec.clicked.connect(self._eg_dec)
        btns.addWidget(enc)
        btns.addWidget(dec)
        btns.addStretch()
        layout.addLayout(btns)
        return panel

    def _eg_gen(self) -> None:
        def _on_done(keys):
            self._eg_keys = keys
            display = (
                f"p = {keys['p']}\n"
                f"g = {keys['g']}\n"
                f"y (pub) = {keys['y']}\n"
                f"x (priv) = {keys['x']}"
            )
            self._eg_keys_display.set_text(display)
            log.success("ElGamal keys generated")

        self._run_async(
            lambda: elgamal_generate_keys(128),
            on_done=_on_done,
            btn=self._eg_gen_btn,
            loading_text="  ⏳  Generating…",
        )

    def _eg_enc(self) -> None:
        if not self._eg_keys:
            log.warning("Generate ElGamal keys first")
            return
        text = self._eg_input.get_text()
        if not text:
            return
        r = elgamal_encrypt(text, self._eg_keys['p'], self._eg_keys['g'], self._eg_keys['y'])
        self._eg_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"ElGamal encrypt → {r.duration_ms:.2f}ms")

    def _eg_dec(self) -> None:
        if not self._eg_keys:
            return
        ct = self._eg_output.get_text()
        if not ct:
            return
        r = elgamal_decrypt(ct, self._eg_keys['p'], self._eg_keys['x'])
        self._eg_output.set_text(r.output_text)
        if r.success:
            log.crypto(f"ElGamal decrypt → {r.duration_ms:.2f}ms")

    # ═══ ECC ════════════════════════════════════════
    def _make_ecc_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Curve:"))
        self._ecc_curve = QComboBox()
        self._ecc_curve.addItems(["SECP256R1", "SECP384R1", "SECP521R1"])
        ctrl.addWidget(self._ecc_curve)
        self._ecc_gen_btn = ActionButton("Generate ECC Keys", "primary", "🔑")
        ctrl.addWidget(self._ecc_gen_btn)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        self._ecc_output = CryptoTextArea("ECC Key Pair (PEM)", "", read_only=True,
                                           accent=Colors.ACCENT_GREEN)
        layout.addWidget(self._ecc_output)

        def do_gen():
            curve = self._ecc_curve.currentText()

            def _on_done(keys):
                display = (
                    f"Curve: {curve}\n\n"
                    f"=== PUBLIC KEY ===\n{keys['public_key']}\n"
                    f"=== PRIVATE KEY ===\n{keys['private_key']}"
                )
                self._ecc_output.set_text(display)
                log.success(f"ECC key pair generated ({curve})")

            self._run_async(
                lambda: ecc_generate_keys(curve),
                on_done=_on_done,
                btn=self._ecc_gen_btn,
                loading_text="  ⏳  Generating…",
            )

        self._ecc_gen_btn.clicked.connect(do_gen)
        return panel

    # ═══ ECDH ═══════════════════════════════════════
    def _make_ecdh_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(12)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Curve:"))
        self._ecdh_curve = QComboBox()
        self._ecdh_curve.addItems(["SECP256R1", "SECP384R1", "SECP521R1"])
        ctrl.addWidget(self._ecdh_curve)
        self._ecdh_run_btn = ActionButton("Run ECDH Exchange", "primary", "🔗")
        ctrl.addWidget(self._ecdh_run_btn)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        self._ecdh_output = CryptoTextArea("Results", "", read_only=True, accent=Colors.ACCENT_GREEN)
        layout.addWidget(self._ecdh_output)

        def do_ecdh():
            curve = self._ecdh_curve.currentText()
            log.info(f"Running ECDH exchange ({curve})…")

            def _on_done(r):
                text = (
                    f"Curve: {r['curve']}\n"
                    f"Alice shared: {r['alice_shared'][:64]}…\n"
                    f"Bob shared:   {r['bob_shared'][:64]}…\n"
                    f"Match: {'✓ YES' if r['match'] else '✗ NO'}\n"
                    f"Derived key: {r['derived_key']}\n"
                    f"Time: {r['duration_ms']:.1f}ms"
                )
                self._ecdh_output.set_text(text)
                log.success(f"ECDH exchange complete ({r['duration_ms']:.1f}ms)")

            self._run_async(
                lambda: ecdh_key_exchange(curve),
                on_done=_on_done,
                btn=self._ecdh_run_btn,
                loading_text="  ⏳  Computing…",
            )

        self._ecdh_run_btn.clicked.connect(do_ecdh)
        return panel
