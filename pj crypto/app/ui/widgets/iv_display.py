"""Compact IV / Nonce display — subtle inline bar.

Shows the Initialization Vector or Nonce as a slim, discreet
hex readout with a tiny copy button. Blends naturally into the UI.
"""
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QApplication,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor

from app.theme.colors import Colors
from app.theme.fonts import Fonts


class IVDisplay(QFrame):
    """Minimal IV/Nonce inline display — compact and discreet."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("iv_bar")
        self._iv_hex = ""
        self._build_ui()
        self.setVisible(False)

    def _build_ui(self) -> None:
        self.setFixedHeight(34)
        self.setStyleSheet(f"""
            QFrame#iv_bar {{
                background: transparent;
                border: none;
                padding: 0;
            }}
        """)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 2, 0, 2)
        lay.setSpacing(8)

        # Tiny label
        self._tag = QLabel("IV")
        self._tag.setFont(Fonts.mono(9, bold=True))
        self._tag.setFixedWidth(42)
        self._tag.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._tag.setStyleSheet(f"""
            background: rgba(34, 211, 238, 0.08);
            color: {Colors.ACCENT_CYAN};
            border: 1px solid rgba(34, 211, 238, 0.12);
            border-radius: 4px;
            padding: 2px 4px;
            letter-spacing: 1px;
        """)
        lay.addWidget(self._tag)

        # Hex input — slim monospace
        self._iv_input = QLineEdit()
        self._iv_input.setFont(Fonts.mono(10))
        self._iv_input.setPlaceholderText("—")
        self._iv_input.setObjectName("iv_inline")
        self._iv_input.setStyleSheet(f"""
            QLineEdit#iv_inline {{
                background: rgba(6, 6, 14, 0.5);
                color: {Colors.TEXT_SECONDARY};
                border: 1px solid {Colors.BORDER};
                border-radius: 4px;
                padding: 3px 8px;
                font-size: 11px;
                letter-spacing: 1.5px;
                selection-background-color: rgba(34, 211, 238, 0.15);
            }}
            QLineEdit#iv_inline:focus {{
                border-color: rgba(34, 211, 238, 0.3);
                color: {Colors.ACCENT_CYAN};
            }}
        """)
        lay.addWidget(self._iv_input, 1)

        # Size hint
        self._size_lbl = QLabel("")
        self._size_lbl.setFont(Fonts.mono(8))
        self._size_lbl.setStyleSheet(f"color: {Colors.TEXT_MUTED};")
        lay.addWidget(self._size_lbl)

        # Copy button — tiny text
        self._copy_btn = QPushButton("Copy")
        self._copy_btn.setFont(Fonts.sans(9, bold=True))
        self._copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._copy_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._copy_btn.setFixedHeight(26)
        self._copy_btn.setObjectName("iv_cp")
        self._copy_btn.setToolTip("Copy IV to clipboard")
        self._copy_btn.setStyleSheet(f"""
            QPushButton#iv_cp {{
                background: transparent;
                color: {Colors.TEXT_MUTED};
                border: 1px solid {Colors.BORDER};
                border-radius: 4px;
                padding: 2px 10px;
                outline: none;
            }}
            QPushButton#iv_cp:hover {{
                background: rgba(34, 211, 238, 0.08);
                border-color: rgba(34, 211, 238, 0.2);
                color: {Colors.ACCENT_CYAN};
            }}
            QPushButton#iv_cp:focus {{
                outline: none;
                border: 1px solid {Colors.BORDER};
            }}
        """)
        self._copy_btn.clicked.connect(self._copy_to_clipboard)
        lay.addWidget(self._copy_btn)

    # ── Public API ────────────────────────────────────
    def set_iv(self, iv_hex: str, label: str = "IV") -> None:
        self._iv_hex = iv_hex
        if not iv_hex:
            self.setVisible(False)
            return
        self.setVisible(True)
        self._iv_input.setText(self._format_hex(iv_hex))
        self._tag.setText(label)
        n = len(iv_hex) // 2
        self._size_lbl.setText(f"{n*8}b")

    def get_iv(self) -> str:
        return self._iv_input.text().replace(" ", "").strip()

    def clear(self) -> None:
        self._iv_hex = ""
        self._iv_input.clear()
        self.setVisible(False)

    def set_mode_visibility(self, mode: str) -> None:
        if mode == "ECB":
            self.setVisible(False)
        elif self._iv_hex:
            self.setVisible(True)
        if mode == "CTR":
            self._tag.setText("Nonce")
        else:
            self._tag.setText("IV")

    # ── Helpers ───────────────────────────────────────
    @staticmethod
    def _format_hex(h: str) -> str:
        c = h.replace(" ", "").lower()
        return " ".join(c[i:i+2] for i in range(0, len(c), 2))

    def _copy_to_clipboard(self) -> None:
        raw = self.get_iv()
        if not raw:
            return
        QApplication.clipboard().setText(raw)
        self._copy_btn.setText("Copied!")
        self._copy_btn.setStyleSheet(f"""
            QPushButton#iv_cp {{
                background: rgba(34, 211, 238, 0.1);
                color: {Colors.ACCENT_CYAN};
                border: 1px solid rgba(34, 211, 238, 0.25);
                border-radius: 4px;
                padding: 2px 10px;
            }}
        """)
        def _reset():
            self._copy_btn.setText("Copy")
            self._copy_btn.setStyleSheet(f"""
                QPushButton#iv_cp {{
                    background: transparent;
                    color: {Colors.TEXT_MUTED};
                    border: 1px solid {Colors.BORDER};
                    border-radius: 4px;
                    padding: 2px 10px;
                }}
                QPushButton#iv_cp:hover {{
                    background: rgba(34, 211, 238, 0.08);
                    border-color: rgba(34, 211, 238, 0.2);
                    color: {Colors.ACCENT_CYAN};
                }}
            """)
        QTimer.singleShot(1200, _reset)
