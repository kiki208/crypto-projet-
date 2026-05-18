"""Hacker-style terminal log panel — clean dark variant."""
from datetime import datetime

from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QPushButton,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor, QColor

from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.utils.logger import CryptoLogger


# Level → color mapping
LEVEL_COLORS = {
    "INFO":    Colors.ACCENT_BLUE,
    "SUCCESS": Colors.ACCENT_EMERALD,
    "WARNING": Colors.ACCENT_ORANGE,
    "ERROR":   Colors.ACCENT_RED,
    "DEBUG":   Colors.TEXT_MUTED,
    "CRYPTO":  Colors.ACCENT_PURPLE,
    "SYSTEM":  Colors.ACCENT_CYAN,
}


class Terminal(QFrame):
    """Log terminal with colored output."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            Terminal {{
                background-color: {Colors.BG_TERMINAL};
                border-top: 1px solid {Colors.BORDER};
            }}
        """)
        self.setMinimumHeight(100)
        self._build_ui()
        self._connect_logger()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Header bar ──────────────────────────
        header = QFrame()
        header.setFixedHeight(32)
        header.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_DEEP};
                border-bottom: 1px solid {Colors.BORDER};
            }}
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(14, 0, 10, 0)

        # Terminal icon + title
        title = QLabel("⌘  Terminal")
        title.setFont(Fonts.mono(10, bold=True))
        title.setStyleSheet(f"color: {Colors.ACCENT_CYAN}; letter-spacing: 1px;")
        h_layout.addWidget(title)

        # Status indicator dot
        dot = QLabel("●")
        dot.setFont(Fonts.mono(8))
        dot.setStyleSheet(f"color: {Colors.ACCENT_EMERALD}; padding-left: 8px;")
        h_layout.addWidget(dot)

        h_layout.addStretch()

        clear_btn = QPushButton("✕")
        clear_btn.setFixedSize(24, 24)
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        clear_btn.setToolTip("Clear Terminal")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: 1px solid {Colors.BORDER};
                border-radius: 6px;
                color: {Colors.TEXT_MUTED};
                font-size: 12px;
                font-weight: bold;
                padding: 0px;
                outline: none;
            }}
            QPushButton:hover {{
                background-color: {Colors.BG_HOVER};
                color: {Colors.ACCENT_RED};
                border-color: {Colors.ACCENT_RED};
            }}
            QPushButton:pressed, QPushButton:focus {{
                outline: none;
                border: 1px solid {Colors.BORDER};
            }}
        """)
        clear_btn.clicked.connect(self._clear)
        h_layout.addWidget(clear_btn)

        layout.addWidget(header)

        # ── Log output ──────────────────────────
        self._output = QTextEdit()
        self._output.setReadOnly(True)
        self._output.setFont(Fonts.terminal(12))
        self._output.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.BG_TERMINAL};
                color: {Colors.TEXT_TERMINAL};
                border: none;
                padding: 12px 16px;
                font-size: 13px;
            }}
        """)
        layout.addWidget(self._output)

        # Welcome message
        self._append("SYSTEM", "CryptVault Pro v1.0.0 initialized")
        self._append("SYSTEM", "Ready for operations…")

    def _connect_logger(self) -> None:
        """Subscribe to the app-wide logger."""
        CryptoLogger.get().add_listener(self._on_log)

    def _on_log(self, level: str, message: str) -> None:
        self._append(level, message)

    def _append(self, level: str, message: str) -> None:
        color = LEVEL_COLORS.get(level, Colors.TEXT_TERMINAL)
        timestamp = datetime.now().strftime("%H:%M:%S")

        line = (
            f'<span style="color: {Colors.TEXT_MUTED}; font-size: 12px;">[{timestamp}]</span> '
            f'<span style="color: {color}; font-weight: 700; font-size: 12px;">[{level}]</span> '
            f'<span style="color: {Colors.TEXT_PRIMARY}; font-size: 13px;">{message}</span>'
        )
        self._output.append(line)
        # Auto-scroll
        cursor = self._output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self._output.setTextCursor(cursor)

    def _clear(self) -> None:
        self._output.clear()
        self._append("SYSTEM", "Terminal cleared")

    def log(self, level: str, message: str) -> None:
        """Public method to append a log line."""
        self._append(level, message)
