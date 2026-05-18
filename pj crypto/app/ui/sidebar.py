"""Animated collapsible sidebar with clean navigation items."""
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QWidget, QSpacerItem, QSizePolicy,
    QGraphicsDropShadowEffect,
)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor

from app.theme.colors import Colors
from app.theme.fonts import Fonts
from app.config import CONFIG


class SidebarItem(QFrame):
    """Single clickable sidebar navigation item."""

    clicked = Signal(str)

    def __init__(self, key: str, icon: str, label: str, accent: str, parent=None):
        super().__init__(parent)
        self.key = key
        self._active = False
        self._accent = accent
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(44)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 14, 0)
        layout.setSpacing(14)

        # Icon
        self.icon_label = QLabel(icon)
        self.icon_label.setFont(QFont("Segoe UI Emoji", 15))
        self.icon_label.setFixedWidth(24)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.icon_label)

        # Text
        self.text_label = QLabel(label)
        self.text_label.setFont(Fonts.sans(12))
        self.text_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        layout.addWidget(self.text_label, 1)

        # Active indicator dot
        self._dot = QLabel()
        self._dot.setFixedSize(5, 5)
        self._dot.setVisible(False)
        layout.addWidget(self._dot)

        self._apply_style(False)

    def _apply_style(self, active: bool) -> None:
        if active:
            self.setStyleSheet(f"""
                SidebarItem {{
                    background-color: {Colors.BG_SELECTED};
                    border-left: 3px solid {self._accent};
                    border-radius: 0;
                }}
            """)
            self.text_label.setStyleSheet(
                f"color: {Colors.TEXT_PRIMARY}; font-weight: 600;"
            )
            self.icon_label.setStyleSheet(
                f"color: {self._accent};"
            )
            self._dot.setStyleSheet(f"""
                background-color: {self._accent};
                border-radius: 2px;
            """)
            self._dot.setVisible(True)
        else:
            self.setStyleSheet(f"""
                SidebarItem {{
                    background-color: transparent;
                    border-left: 3px solid transparent;
                }}
                SidebarItem:hover {{
                    background-color: {Colors.BG_HOVER};
                }}
            """)
            self.text_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
            self.icon_label.setStyleSheet("color: inherit;")
            self._dot.setVisible(False)

    def set_active(self, active: bool) -> None:
        self._active = active
        self._apply_style(active)

    def set_collapsed(self, collapsed: bool) -> None:
        self.text_label.setVisible(not collapsed)
        self._dot.setVisible(not collapsed and self._active)

    def mousePressEvent(self, event) -> None:
        self.clicked.emit(self.key)
        super().mousePressEvent(event)


class Sidebar(QFrame):
    """Collapsible sidebar with clean dark aesthetics."""

    navigation_changed = Signal(str)

    NAV_ITEMS = [
        ("dashboard",  "📊", "Dashboard",          Colors.ACCENT_BLUE),
        ("classical",  "📜", "Classical Ciphers",   Colors.ACCENT_CYAN),
        ("symmetric",  "🔐", "Symmetric Crypto",    Colors.ACCENT_PURPLE),
        ("asymmetric", "🔑", "Asymmetric Crypto",   Colors.ACCENT_PINK),
        ("hashing",    "🏷️", "Hashing",             Colors.ACCENT_ORANGE),
        ("signatures", "✍️", "Digital Signatures",  Colors.ACCENT_TEAL),
        ("tools",      "🛠️", "Advanced Tools",      Colors.ACCENT_RED),
        ("securecomm", "📡", "Secure Comm",          Colors.ACCENT_EMERALD),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._collapsed = False
        self._items: dict[str, SidebarItem] = {}
        self._current_key = "dashboard"

        self.setFixedWidth(CONFIG.SIDEBAR_EXPANDED_WIDTH)
        self.setStyleSheet(f"""
            Sidebar {{
                background-color: {Colors.BG_SIDEBAR};
                border-right: 1px solid {Colors.BORDER};
            }}
        """)

        self._build_ui()
        self._set_active("dashboard")

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ── Logo header ─────────────────────────
        header = QFrame()
        header.setFixedHeight(65)
        header.setStyleSheet(f"""
            QFrame {{
                border-bottom: 1px solid {Colors.BORDER};
                background-color: transparent;
            }}
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(20, 0, 14, 0)
        h_layout.setSpacing(12)

        # Logo icon
        logo = QLabel("🛡️")
        logo.setFont(QFont("Segoe UI Emoji", 20))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        h_layout.addWidget(logo)

        # Title
        self._title = QLabel("CryptVault")
        self._title.setFont(Fonts.sans(16, bold=True))
        self._title.setStyleSheet(f"color: {Colors.ACCENT_BLUE};")
        h_layout.addWidget(self._title)
        h_layout.addStretch()

        layout.addWidget(header)

        # ── Nav section label ───────────────────
        nav_label = QLabel("  NAVIGATION")
        nav_label.setFont(Fonts.sans(9))
        nav_label.setStyleSheet(
            f"color: {Colors.TEXT_MUTED}; padding: 16px 0 6px 20px; "
            f"letter-spacing: 2px; font-weight: 700;"
        )
        self._nav_label = nav_label
        layout.addWidget(nav_label)

        # ── Nav items ───────────────────────────
        for key, icon, label, accent in self.NAV_ITEMS:
            item = SidebarItem(key, icon, label, accent)
            item.clicked.connect(self._on_item_clicked)
            self._items[key] = item
            layout.addWidget(item)

        layout.addStretch()

        # ── Collapse toggle ─────────────────────
        toggle = QPushButton("‹")
        toggle.setFixedSize(28, 28)
        toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        toggle.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        toggle.setStyleSheet(f"""
            QPushButton {{
                background-color: {Colors.BG_HOVER};
                border: 1px solid {Colors.BORDER_LIGHT};
                border-radius: 8px;
                color: {Colors.TEXT_SECONDARY};
                font-size: 16px;
                font-weight: bold;
                padding: 0px;
                outline: none;
            }}
            QPushButton:hover {{
                background-color: {Colors.BG_SELECTED};
                color: {Colors.ACCENT_BLUE};
                border-color: {Colors.ACCENT_BLUE};
            }}
            QPushButton:pressed {{
                background-color: {Colors.BG_SELECTED};
                border-color: {Colors.ACCENT_BLUE};
                outline: none;
            }}
            QPushButton:focus {{
                outline: none;
                border: 1px solid {Colors.BORDER_LIGHT};
            }}
        """)
        toggle.clicked.connect(self.toggle_collapse)
        self._toggle_btn = toggle

        bottom = QHBoxLayout()
        bottom.setContentsMargins(12, 6, 12, 14)
        bottom.addStretch()
        bottom.addWidget(toggle)
        layout.addLayout(bottom)

    def _on_item_clicked(self, key: str) -> None:
        if key == self._current_key:
            return
        self._set_active(key)
        self.navigation_changed.emit(key)

    def _set_active(self, key: str) -> None:
        if self._current_key in self._items:
            self._items[self._current_key].set_active(False)
        self._current_key = key
        if key in self._items:
            self._items[key].set_active(True)

    def toggle_collapse(self) -> None:
        self._collapsed = not self._collapsed
        target_w = (CONFIG.SIDEBAR_COLLAPSED_WIDTH if self._collapsed
                    else CONFIG.SIDEBAR_EXPANDED_WIDTH)

        self._anim_min = QPropertyAnimation(self, b"minimumWidth")
        self._anim_min.setDuration(CONFIG.SIDEBAR_ANIMATION_DURATION)
        self._anim_min.setEndValue(target_w)
        self._anim_min.setEasingCurve(QEasingCurve.Type.InOutCubic)

        self._anim_max = QPropertyAnimation(self, b"maximumWidth")
        self._anim_max.setDuration(CONFIG.SIDEBAR_ANIMATION_DURATION)
        self._anim_max.setEndValue(target_w)
        self._anim_max.setEasingCurve(QEasingCurve.Type.InOutCubic)

        self._anim_min.start()
        self._anim_max.start()

        self._title.setVisible(not self._collapsed)
        self._nav_label.setVisible(not self._collapsed)
        for item in self._items.values():
            item.set_collapsed(self._collapsed)

        self._toggle_btn.setText("›" if self._collapsed else "‹")

    def set_page(self, key: str) -> None:
        """Programmatically select a page."""
        self._set_active(key)
