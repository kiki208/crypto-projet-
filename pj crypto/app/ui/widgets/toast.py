"""Floating toast notification widget."""
from PySide6.QtWidgets import (
    QWidget, QLabel, QHBoxLayout, QGraphicsDropShadowEffect,
    QGraphicsOpacityEffect,
)
from PySide6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve,
)
from PySide6.QtGui import QColor

from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.config import CONFIG


class Toast(QWidget):
    """Floating toast notification with slide-in animation."""

    STYLES = {
        "success": (Colors.ACCENT_EMERALD, "✓"),
        "error":   (Colors.ACCENT_RED,     "✗"),
        "warning": (Colors.ACCENT_ORANGE,  "⚠"),
        "info":    (Colors.ACCENT_BLUE,    "ℹ"),
        "crypto":  (Colors.ACCENT_PURPLE,  "🔐"),
    }

    def __init__(self, message: str, level: str = "info", parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint
                            | Qt.WindowType.WindowStaysOnTopHint
                            | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(CONFIG.TOAST_WIDTH, CONFIG.TOAST_HEIGHT)

        accent, icon = self.STYLES.get(level, self.STYLES["info"])

        container = QWidget(self)
        container.setGeometry(0, 0, CONFIG.TOAST_WIDTH, CONFIG.TOAST_HEIGHT)
        container.setStyleSheet(f"""
            background-color: {Colors.BG_CARD};
            border: 1px solid {Colors.BORDER_LIGHT};
            border-left: 4px solid {accent};
            border-radius: 10px;
        """)

        layout = QHBoxLayout(container)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(12)

        icon_lbl = QLabel(icon)
        icon_lbl.setFont(Fonts.sans(16))
        icon_lbl.setStyleSheet(f"color: {accent}; border: none;")
        icon_lbl.setFixedSize(28, 28)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_lbl)

        msg = QLabel(message)
        msg.setFont(Fonts.sans(12))
        msg.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; border: none;")
        msg.setWordWrap(True)
        layout.addWidget(msg, 1)

        self._opacity = QGraphicsOpacityEffect(self)
        self._opacity.setOpacity(0.0)
        self.setGraphicsEffect(self._opacity)

        self._show_animation()
        QTimer.singleShot(CONFIG.TOAST_DURATION, self._dismiss_animation)

    def _show_animation(self) -> None:
        self._anim = QPropertyAnimation(self._opacity, b"opacity")
        self._anim.setDuration(250)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.start()

    def _dismiss_animation(self) -> None:
        self._fade = QPropertyAnimation(self._opacity, b"opacity")
        self._fade.setDuration(400)
        self._fade.setStartValue(1.0)
        self._fade.setEndValue(0.0)
        self._fade.setEasingCurve(QEasingCurve.Type.InCubic)
        self._fade.finished.connect(self.close)
        self._fade.start()
