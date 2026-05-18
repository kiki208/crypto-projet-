"""Premium action button with neon gradient and glow effects."""
from PySide6.QtWidgets import QPushButton, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QCursor

from app.theme.colors import Colors
from app.theme.fonts import Fonts


class ActionButton(QPushButton):
    """Styled action button with neon variant support.

    Variants:
        'primary'  — Indigo → Purple gradient
        'success'  — Emerald → Cyan gradient
        'danger'   — Orange → Rose gradient
        'ghost'    — Transparent with subtle border
    """

    # Variant → (bg, bg_hover, border, glow_color)
    VARIANTS = {
        "primary": (
            Colors.GRAD_BLUE_PURPLE,
            Colors.GRAD_PURPLE_PINK,
            "rgba(99, 102, 241, 0.5)",
            Colors.ACCENT_BLUE,
        ),
        "success": (
            Colors.GRAD_GREEN_CYAN,
            Colors.GRAD_CYAN_BLUE,
            "rgba(16, 185, 129, 0.5)",
            Colors.ACCENT_EMERALD,
        ),
        "danger": (
            Colors.GRAD_ORANGE_PINK,
            Colors.ACCENT_RED,
            "rgba(244, 63, 94, 0.5)",
            Colors.ACCENT_PINK,
        ),
        "ghost": (
            "transparent",
            "rgba(99, 102, 241, 0.08)",
            "rgba(99, 102, 241, 0.25)",
            None,
        ),
    }

    def __init__(self, text: str = "", variant: str = "primary",
                 icon: str = "", parent=None):
        super().__init__(parent)
        self.variant = variant
        self._base_text = text
        self._icon = icon

        display = f"{icon}  {text}" if icon else text
        self.setText(display)

        self.setFont(Fonts.sans(12, bold=True))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setMinimumHeight(42)

        bg, bg_hover, border, glow = self.VARIANTS.get(
            variant, self.VARIANTS["primary"]
        )

        self.setStyleSheet(f"""
            QPushButton {{
                background: {bg};
                color: {"#f0f0ff" if variant != "ghost" else Colors.TEXT_SECONDARY};
                border: 1px solid {border};
                border-radius: 12px;
                padding: 10px 28px;
                font-weight: 700;
                font-size: 13px;
                font-family: 'Segoe UI Emoji', 'Segoe UI', sans-serif;
                outline: none;
            }}
            QPushButton:hover {{
                background: {bg_hover};
                border-color: {border};
            }}
            QPushButton:pressed {{
                padding-top: 12px;
            }}
            QPushButton:focus {{
                outline: none;
                border: 1px solid {border};
            }}
            QPushButton:disabled {{
                background: rgba(30, 33, 60, 0.5);
                color: {Colors.TEXT_MUTED};
                border-color: rgba(60, 65, 110, 0.2);
            }}
        """)

        # Glow shadow
        if variant != "ghost" and glow is not None:
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(18)
            shadow.setColor(QColor(0, 0, 0, 0))
            shadow.setOffset(0, 2)
            self._shadow = shadow
            # Store glow as QColor with alpha
            gc = QColor(glow)
            gc.setAlpha(120)
            self._glow_qcolor = gc
            self.setGraphicsEffect(shadow)

    def enterEvent(self, event):
        if hasattr(self, "_shadow") and hasattr(self, "_glow_qcolor"):
            self._shadow.setColor(self._glow_qcolor)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if hasattr(self, "_shadow"):
            self._shadow.setColor(QColor(0, 0, 0, 0))
        super().leaveEvent(event)
