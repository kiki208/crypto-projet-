"""Advanced Tools page — Benchmark, Frequency Analysis, Brute-Force, Base64/Hex."""
import time
import string
from collections import Counter

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QStackedWidget, QSpinBox, QComboBox, QProgressBar, QTextEdit,
)
from PySide6.QtCore import Qt, QTimer

from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.ui.widgets.crypto_card import CryptoCard
from app.ui.widgets.input_area import CryptoTextArea
from app.ui.widgets.action_button import ActionButton
from app.services.symmetric import aes_encrypt, generate_key
from app.services.classical import caesar_encrypt, caesar_decrypt
from app.services.hashing import md5_hash, sha256_hash, sha512_hash
from app.utils.logger import log

import base64


class ToolsPage(QScrollArea):
    """Advanced crypto analysis and utility tools."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(32, 30, 32, 30)
        self._layout.setSpacing(28)
        self.setWidget(container)

        self._build_header()
        self._build_tool_cards()
        self._build_tool_stack()

    # ── Header ──────────────────────────────────────
    def _build_header(self) -> None:
        from PySide6.QtWidgets import QFrame
        banner = QFrame()
        banner.setFixedHeight(100)
        banner.setObjectName("page_banner")
        banner.setStyleSheet(f"""
            QFrame#page_banner {{
                background: transparent;
                border-left: 4px solid {Colors.ACCENT_RED};
                border-bottom: 1px solid {Colors.BORDER};
                padding-left: 8px;
            }}
        """)
        
        banner_layout = QVBoxLayout(banner)
        banner_layout.setContentsMargins(35, 0, 35, 0)
        banner_layout.setSpacing(4)
        banner_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        title = QLabel("🛠️  Advanced Tools")
        title.setFont(Fonts.sans(24, bold=True))
        title.setStyleSheet(f"color: #ffffff; font-family: 'Segoe UI Emoji', {Fonts.SANS_FONT};")
        
        subtitle = QLabel("Performance benchmarks, frequency analysis, and utilities.")
        subtitle.setFont(Fonts.sans(12))
        subtitle.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        
        banner_layout.addWidget(title)
        banner_layout.addWidget(subtitle)
        
        # We add the banner outside the main layout if possible, 
        # but since we're inside a scroll area container, we'll just add it first.
        self._layout.setContentsMargins(0, 0, 0, 40) # Banner handles top margin
        self._layout.setSpacing(30)
        self._layout.addWidget(banner)
        
        # Reset margins for subsequent content
        self._content_margin_widget = QWidget()
        self._content_layout = QVBoxLayout(self._content_margin_widget)
        self._content_layout.setContentsMargins(35, 0, 35, 0)
        self._content_layout.setSpacing(30)
        self._layout.addWidget(self._content_margin_widget)

    # ── Tool cards ──────────────────────────────────
    def _build_tool_cards(self) -> None:
        row = QHBoxLayout()
        row.setSpacing(12)
        tools = [
            ("bench",  "Benchmark",  "Speed comparison",   "⚡"),
            ("freq",   "Frequency",  "Letter analysis",    "📊"),
            ("brute",  "Brute-Force", "Caesar cracker",    "🔨"),
            ("encode", "Encoding",   "Base64 / Hex",       "🔄"),
        ]
        self._cards: dict[str, CryptoCard] = {}
        for key, title, desc, icon in tools:
            card = CryptoCard(key, title, desc, icon, Colors.ACCENT_RED)
            card.selected.connect(self._on_tool_selected)
            self._cards[key] = card
            row.addWidget(card)
        self._cards["bench"].set_active(True)
        self._content_layout.addLayout(row)

    def _build_tool_stack(self) -> None:
        self._stack = QStackedWidget()
        self._panels = {
            "bench":  self._make_benchmark_panel(),
            "freq":   self._make_frequency_panel(),
            "brute":  self._make_bruteforce_panel(),
            "encode": self._make_encoding_panel(),
        }
        for p in self._panels.values():
            self._stack.addWidget(p)
        self._content_layout.addWidget(self._stack)

    def _on_tool_selected(self, key: str) -> None:
        for k, c in self._cards.items():
            c.set_active(k == key)
        self._stack.setCurrentWidget(self._panels[key])

    # ═══════════════════════════════════════════════
    #  BENCHMARK
    # ═══════════════════════════════════════════════

    def _make_benchmark_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        desc = QLabel(
            "Compare encryption speed across algorithms. "
            "Runs each algorithm N iterations on a sample payload."
        )
        desc.setFont(Fonts.sans(11))
        desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Iterations:"))
        self._bench_iters = QSpinBox()
        self._bench_iters.setRange(10, 5000)
        self._bench_iters.setValue(100)
        self._bench_iters.setFixedWidth(100)
        ctrl.addWidget(self._bench_iters)

        ctrl.addWidget(QLabel("Payload size:"))
        self._bench_size = QComboBox()
        self._bench_size.addItems(["64 bytes", "256 bytes", "1 KB", "4 KB"])
        ctrl.addWidget(self._bench_size)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        self._bench_progress = QProgressBar()
        self._bench_progress.setValue(0)
        layout.addWidget(self._bench_progress)

        run = ActionButton("Run Benchmark", "primary", "⚡")
        run.clicked.connect(self._run_benchmark)
        layout.addWidget(run)

        self._bench_output = CryptoTextArea(
            "Results", "", read_only=True, accent=Colors.ACCENT_RED
        )
        layout.addWidget(self._bench_output)

        return panel

    def _run_benchmark(self) -> None:
        sizes = {"64 bytes": 64, "256 bytes": 256, "1 KB": 1024, "4 KB": 4096}
        payload_size = sizes[self._bench_size.currentText()]
        iters = self._bench_iters.value()
        payload = "A" * payload_size

        log.info(f"Benchmark starting: {iters} iterations, {payload_size} bytes")
        self._bench_progress.setValue(0)

        results = []
        algos = [
            ("Caesar (shift=3)", lambda: caesar_encrypt(payload, 3)),
            ("MD5", lambda: md5_hash(payload)),
            ("SHA-256", lambda: sha256_hash(payload)),
            ("SHA-512", lambda: sha512_hash(payload)),
        ]

        # AES needs a key
        aes_key = generate_key("AES", 256)
        algos.append(("AES-256-CBC", lambda: aes_encrypt(payload, aes_key, "CBC")))
        algos.append(("AES-256-CTR", lambda: aes_encrypt(payload, aes_key, "CTR")))

        total = len(algos)
        for idx, (name, fn) in enumerate(algos):
            t0 = time.perf_counter()
            for _ in range(iters):
                fn()
            elapsed = (time.perf_counter() - t0) * 1000
            avg = elapsed / iters
            ops_sec = (iters / elapsed) * 1000 if elapsed > 0 else 0
            results.append((name, elapsed, avg, ops_sec))
            self._bench_progress.setValue(int((idx + 1) / total * 100))

        # Sort by speed
        results.sort(key=lambda x: x[2])

        lines = [
            f"{'Algorithm':<20} {'Total (ms)':>12} {'Avg (ms)':>12} {'Ops/sec':>12}",
            "─" * 60,
        ]
        for name, total_ms, avg_ms, ops in results:
            lines.append(f"{name:<20} {total_ms:>12.2f} {avg_ms:>12.4f} {ops:>12.0f}")

        lines.append("")
        lines.append(f"Payload: {payload_size} bytes  |  Iterations: {iters}")
        lines.append(f"🏆 Fastest: {results[0][0]} ({results[0][2]:.4f}ms/op)")

        self._bench_output.set_text("\n".join(lines))
        log.success(f"Benchmark complete — fastest: {results[0][0]}")

    # ═══════════════════════════════════════════════
    #  FREQUENCY ANALYSIS
    # ═══════════════════════════════════════════════

    def _make_frequency_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        desc = QLabel(
            "Analyze character frequency distribution in text — "
            "useful for breaking classical substitution ciphers."
        )
        desc.setFont(Fonts.sans(11))
        desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        self._freq_input = CryptoTextArea(
            "Input Text", "Paste ciphertext to analyze…", accent=Colors.ACCENT_RED
        )
        layout.addWidget(self._freq_input)

        run = ActionButton("Analyze Frequency", "primary", "📊")
        run.clicked.connect(self._run_frequency)
        layout.addWidget(run)

        self._freq_output = CryptoTextArea(
            "Frequency Table", "", read_only=True, accent=Colors.ACCENT_ORANGE
        )
        layout.addWidget(self._freq_output)

        return panel

    def _run_frequency(self) -> None:
        text = self._freq_input.get_text()
        if not text:
            return

        # Count letters only
        alpha = [c.upper() for c in text if c.isalpha()]
        total = len(alpha)
        if total == 0:
            self._freq_output.set_text("No alphabetic characters found.")
            return

        freq = Counter(alpha)
        sorted_freq = sorted(freq.items(), key=lambda x: -x[1])

        # English expected frequency for reference
        eng_freq = {
            'E': 12.70, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97,
            'N': 6.75, 'S': 6.33, 'H': 6.09, 'R': 5.99, 'D': 4.25,
            'L': 4.03, 'C': 2.78, 'U': 2.76, 'M': 2.41, 'W': 2.36,
            'F': 2.23, 'G': 2.02, 'Y': 1.97, 'P': 1.93, 'B': 1.29,
            'V': 0.98, 'K': 0.77, 'J': 0.15, 'X': 0.15, 'Q': 0.10, 'Z': 0.07,
        }

        lines = [
            f"Total characters analyzed: {total}",
            "",
            f"{'Char':<6} {'Count':>7} {'Freq %':>8} {'Bar':<26} {'Eng %':>7}",
            "─" * 60,
        ]

        for ch, count in sorted_freq:
            pct = (count / total) * 100
            bar_len = int(pct / 100 * 25)
            bar = "█" * bar_len + "░" * (25 - bar_len)
            eng = eng_freq.get(ch, 0)
            lines.append(f"  {ch}    {count:>7} {pct:>7.2f}% {bar}  {eng:>6.2f}%")

        # IC (Index of Coincidence)
        ic = sum(c * (c - 1) for c in freq.values()) / (total * (total - 1)) if total > 1 else 0
        lines.append("")
        lines.append(f"Index of Coincidence: {ic:.4f}")
        lines.append(f"  (English ≈ 0.0667, Random ≈ 0.0385)")

        if ic > 0.06:
            lines.append("  → Likely monoalphabetic substitution")
        elif ic > 0.04:
            lines.append("  → Likely polyalphabetic cipher (e.g. Vigenère)")
        else:
            lines.append("  → Possibly random / strong encryption")

        self._freq_output.set_text("\n".join(lines))
        log.crypto(f"Frequency analysis: {total} chars, IC={ic:.4f}")

    # ═══════════════════════════════════════════════
    #  BRUTE-FORCE (Caesar)
    # ═══════════════════════════════════════════════

    def _make_bruteforce_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        desc = QLabel(
            "Brute-force all 26 shifts of a Caesar cipher — "
            "instantly shows all possible decryptions."
        )
        desc.setFont(Fonts.sans(11))
        desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        self._brute_input = CryptoTextArea(
            "Ciphertext", "Paste Caesar-encrypted text…", accent=Colors.ACCENT_RED
        )
        layout.addWidget(self._brute_input)

        run = ActionButton("Brute-Force All Shifts", "primary", "🔨")
        run.clicked.connect(self._run_bruteforce)
        layout.addWidget(run)

        self._brute_output = CryptoTextArea(
            "All 26 Decryptions", "", read_only=True, accent=Colors.ACCENT_ORANGE
        )
        layout.addWidget(self._brute_output)

        return panel

    def _run_bruteforce(self) -> None:
        text = self._brute_input.get_text()
        if not text:
            return

        lines = [f"{'Shift':<8} {'Decrypted Text'}"]
        lines.append("─" * 60)

        # Common English words for scoring
        common = {"the", "and", "for", "are", "but", "not", "you", "all",
                  "can", "had", "her", "was", "one", "our", "out", "has",
                  "his", "how", "its", "may", "new", "now", "old", "see",
                  "way", "who", "did", "get", "let", "say", "she", "too",
                  "use", "man", "day", "been", "have", "this", "that", "with"}

        best_shift = 0
        best_score = 0

        for shift in range(26):
            r = caesar_decrypt(text, shift)
            decrypted = r.output_text

            # Score by common English words found
            words = decrypted.lower().split()
            score = sum(1 for w in words if w.strip(string.punctuation) in common)

            if score > best_score:
                best_score = score
                best_shift = shift

            marker = " ★" if score > 0 else ""
            lines.append(f"  {shift:<6} {decrypted[:80]}{marker}")

        lines.append("")
        lines.append(f"🏆 Best guess: Shift {best_shift} (matched {best_score} common words)")
        lines.append(f"   → {caesar_decrypt(text, best_shift).output_text}")

        self._brute_output.set_text("\n".join(lines))
        log.crypto(f"Caesar brute-force: best shift={best_shift}, score={best_score}")

    # ═══════════════════════════════════════════════
    #  ENCODING (Base64 / Hex)
    # ═══════════════════════════════════════════════

    def _make_encoding_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(14)

        desc = QLabel("Encode and decode text using Base64 or Hexadecimal.")
        desc.setFont(Fonts.sans(11))
        desc.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        layout.addWidget(desc)

        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Format:"))
        self._enc_format = QComboBox()
        self._enc_format.addItems(["Base64", "Hex", "URL-safe Base64"])
        ctrl.addWidget(self._enc_format)
        ctrl.addStretch()
        layout.addLayout(ctrl)

        io = QHBoxLayout()
        io.setSpacing(14)
        self._enc_input = CryptoTextArea("Input", "Enter text…", accent=Colors.ACCENT_RED)
        self._enc_output = CryptoTextArea("Output", "", read_only=True, accent=Colors.ACCENT_GREEN)
        io.addWidget(self._enc_input)
        io.addWidget(self._enc_output)
        layout.addLayout(io)

        btns = QHBoxLayout()
        enc = ActionButton("Encode", "primary", "➡️")
        enc.clicked.connect(self._encode)
        dec = ActionButton("Decode", "success", "⬅️")
        dec.clicked.connect(self._decode)
        btns.addWidget(enc)
        btns.addWidget(dec)
        btns.addStretch()
        layout.addLayout(btns)

        return panel

    def _encode(self) -> None:
        text = self._enc_input.get_text()
        if not text:
            return
        fmt = self._enc_format.currentText()
        try:
            data = text.encode("utf-8")
            if fmt == "Base64":
                out = base64.b64encode(data).decode()
            elif fmt == "Hex":
                out = data.hex()
            else:  # URL-safe Base64
                out = base64.urlsafe_b64encode(data).decode()
            self._enc_output.set_text(out)
            log.info(f"{fmt} encode: {len(data)} bytes → {len(out)} chars")
        except Exception as e:
            self._enc_output.set_text(f"Error: {e}")
            log.error(f"Encode error: {e}")

    def _decode(self) -> None:
        text = self._enc_input.get_text() or self._enc_output.get_text()
        if not text:
            return
        fmt = self._enc_format.currentText()
        try:
            text = text.strip()
            if fmt == "Base64":
                out = base64.b64decode(text).decode("utf-8", errors="replace")
            elif fmt == "Hex":
                out = bytes.fromhex(text).decode("utf-8", errors="replace")
            else:
                out = base64.urlsafe_b64decode(text).decode("utf-8", errors="replace")
            self._enc_output.set_text(out)
            log.info(f"{fmt} decode complete")
        except Exception as e:
            self._enc_output.set_text(f"Error: {e}")
            log.error(f"Decode error: {e}")
