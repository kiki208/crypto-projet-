"""Crypto algorithm selector card widget — clean variant."""
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QLabel, QGraphicsDropShadowEffect,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont

from app.theme.colors import Colors
from app.theme.fonts import Fonts


class CryptoCard(QFrame):
    """Clickable card for selecting an algorithm."""

    selected = Signal(str)

    def __init__(self, key: str, title: str, description: str = "",
                 icon: str = "🔒", accent: str = Colors.ACCENT_BLUE,
                 parent=None):
        super().__init__(parent)
        self.key = key
        self.accent = accent
        self._active = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(88)
        self.setMinimumWidth(150)

        self._update_style()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(4)

        # Icon + title row
        title_lbl = QLabel(f"{icon}  {title}")
        title_lbl.setFont(Fonts.sans(13, bold=True))
        title_lbl.setStyleSheet(
            f"color: {Colors.TEXT_PRIMARY}; background: transparent; border: none;"
        )
        self._title_label = title_lbl
        layout.addWidget(title_lbl)

        # Description
        desc_lbl = QLabel(description)
        desc_lbl.setFont(Fonts.sans(11))
        desc_lbl.setStyleSheet(
            f"color: {Colors.TEXT_SECONDARY}; background: transparent; border: none;"
        )
        self._desc_label = desc_lbl
        layout.addWidget(desc_lbl)

        self._title_text = title
        self._desc_text = description
        self._icon_text = icon

    def _update_style(self) -> None:
        if self._active:
            self.setStyleSheet(f"""
                CryptoCard {{
                    background-color: {Colors.BG_SELECTED};
                    border: 2px solid {self.accent};
                    border-radius: 12px;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                CryptoCard {{
                    background-color: {Colors.BG_CARD};
                    border: 1px solid {Colors.BORDER};
                    border-radius: 12px;
                }}
                CryptoCard:hover {{
                    border-color: {Colors.BORDER_LIGHT};
                    background-color: {Colors.BG_HOVER};
                }}
            """)

    def set_active(self, active: bool) -> None:
        self._active = active
        self._update_style()
        if active:
            self._title_label.setStyleSheet(
                f"color: {self.accent}; background: transparent; border: none;"
            )
            self._desc_label.setStyleSheet(
                f"color: {Colors.TEXT_PRIMARY}; background: transparent; border: none;"
            )
        else:
            self._title_label.setStyleSheet(
                f"color: {Colors.TEXT_PRIMARY}; background: transparent; border: none;"
            )
            self._desc_label.setStyleSheet(
                f"color: {Colors.TEXT_SECONDARY}; background: transparent; border: none;"
            )

    def mousePressEvent(self, event) -> None:
        self.selected.emit(self.key)
        super().mousePressEvent(event)
