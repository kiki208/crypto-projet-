"""Reusable input/output text areas with accent styling."""
from PySide6.QtWidgets import QTextEdit, QVBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent

from app.theme.colors import Colors
from app.theme.fonts import Fonts


class CryptoTextArea(QFrame):
    """Styled text area with accent label, used for I/O."""

    text_changed = Signal(str)

    def __init__(self, label: str = "Input", placeholder: str = "",
                 read_only: bool = False, accent: str = Colors.ACCENT_BLUE,
                 parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            CryptoTextArea {
                background-color: transparent;
                border: none;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 8)
        layout.setSpacing(8)

        # Label with accent color
        lbl = QLabel(label)
        lbl.setFont(Fonts.sans(12, bold=True))
        lbl.setStyleSheet(f"""
            color: {accent};
            letter-spacing: 0.5px;
            padding-left: 4px;
        """)
        layout.addWidget(lbl)

        # Text editor
        self._editor = QTextEdit()
        self._editor.setFont(Fonts.mono(13))
        self._editor.setPlaceholderText(placeholder)
        self._editor.setReadOnly(read_only)
        self._editor.setAcceptDrops(True)
        self._editor.setMinimumHeight(180)

        self._editor.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Colors.BG_INPUT};
                color: {Colors.TEXT_PRIMARY};
                border: 1px solid {Colors.BORDER};
                border-radius: 10px;
                padding: 16px;
                font-size: 14px;
            }}
            QTextEdit:focus {{
                border-color: {accent};
            }}
            QTextEdit:hover {{
                border-color: {Colors.BORDER_LIGHT};
            }}
        """)

        if not read_only:
            self._editor.textChanged.connect(
                lambda: self.text_changed.emit(self._editor.toPlainText())
            )

        layout.addWidget(self._editor)

    def get_text(self) -> str:
        return self._editor.toPlainText()

    def set_text(self, text: str) -> None:
        self._editor.setPlainText(text)

    def clear(self) -> None:
        self._editor.clear()

    def set_read_only(self, ro: bool) -> None:
        self._editor.setReadOnly(ro)
