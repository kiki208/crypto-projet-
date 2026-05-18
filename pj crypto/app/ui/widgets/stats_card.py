"""Dashboard statistics card widget — clean dark variant."""
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel,
    QGraphicsDropShadowEffect,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor

from app.theme.colors import Colors
from app.theme.fonts import Fonts


class StatsCard(QFrame):
    """A clean stat card with accent border stripe."""

    def __init__(self, title: str, value: str, subtitle: str = "",
                 icon: str = "📊", accent: str = Colors.ACCENT_BLUE,
                 parent=None):
        super().__init__(parent)
        self.accent = accent
        self._setup_style()
        self._build_ui(title, value, subtitle, icon)

    def _setup_style(self) -> None:
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setStyleSheet(f"""
            StatsCard {{
                background-color: {Colors.BG_CARD};
                border: 1px solid {Colors.BORDER};
                border-left: 3px solid {self.accent};
                border-radius: 12px;
                padding: 0;
            }}
            StatsCard:hover {{
                border-color: {Colors.BORDER_LIGHT};
                background-color: {Colors.BG_HOVER};
            }}
        """)
        self.setMinimumSize(180, 115)
        self.setMaximumHeight(150)

    def _build_ui(self, title: str, value: str, subtitle: str,
                  icon: str) -> None:
        self._title = title
        self._icon = icon
        self._subtitle = subtitle

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)

        # Top row — icon + title
        top = QHBoxLayout()
        top.setSpacing(8)

        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont("Segoe UI Emoji", 17))
        icon_lbl.setFixedWidth(24)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("background: transparent; border: none;")
        top.addWidget(icon_lbl)

        title_lbl = QLabel(title.upper())
        title_lbl.setFont(Fonts.sans(10, bold=True))
        title_lbl.setStyleSheet(
            f"color: {self.accent}; letter-spacing: 2px; "
            f"background: transparent; border: none;"
        )
        top.addWidget(title_lbl, 1)
        layout.addLayout(top)

        # Value
        val_lbl = QLabel(value)
        val_lbl.setFont(Fonts.sans(30, bold=True))
        val_lbl.setStyleSheet(
            f"color: {Colors.TEXT_PRIMARY}; background: transparent; "
            f"border: none; letter-spacing: -0.5px;"
        )
        self._value_label = val_lbl
        layout.addWidget(val_lbl)

        # Subtitle
        sub_lbl = QLabel(subtitle)
        sub_lbl.setFont(Fonts.sans(11))
        sub_lbl.setStyleSheet(
            f"color: {Colors.TEXT_SECONDARY}; background: transparent; border: none;"
        )
        layout.addWidget(sub_lbl)

    def update_value(self, value: str) -> None:
        """Update the displayed value."""
        self._value_label.setText(value)
