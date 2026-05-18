"""Custom frameless title bar with macOS-style traffic-light window controls."""
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, QPoint, QSize
from PySide6.QtGui import QMouseEvent

from app.theme.colors import Colors
from app.theme.fonts import Fonts


class _CircleButton(QPushButton):
    """Circular window-control button (macOS traffic-light style)."""

    def __init__(self, color: str, hover_color: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(14, 14)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border: none;
                border-radius: 7px;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
        """)


class TitleBar(QWidget):
    """Custom title bar with traffic-light controls + drag support."""

    def __init__(self, parent: QWidget, title: str):
        super().__init__(parent)
        self.parent_window = parent
        self.setFixedHeight(42)

        self.setStyleSheet(f"""
            TitleBar {{
                background-color: {Colors.BG_HEADER};
                border-bottom: 1px solid {Colors.BORDER};
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 0, 18, 0)
        layout.setSpacing(0)

        # ── Traffic-light buttons (left) ──
        btn_box = QHBoxLayout()
        btn_box.setSpacing(9)

        self.btn_close = _CircleButton("#ff5f57", "#ff3b30")
        self.btn_min = _CircleButton("#febc2e", "#f0a500")
        self.btn_max = _CircleButton("#28c840", "#00c853")

        self.btn_close.clicked.connect(self.parent_window.close)
        self.btn_min.clicked.connect(self.parent_window.showMinimized)
        self.btn_max.clicked.connect(self._toggle_maximize)

        btn_box.addWidget(self.btn_close)
        btn_box.addWidget(self.btn_min)
        btn_box.addWidget(self.btn_max)
        layout.addLayout(btn_box)

        layout.addStretch()

        # ── Title (center) ──
        self.title_label = QLabel(title)
        self.title_label.setFont(Fonts.sans(11, bold=True))
        self.title_label.setStyleSheet(
            f"color: {Colors.TEXT_MUTED}; border: none; "
            f"letter-spacing: 0.5px;"
        )
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_label)

        layout.addStretch()

        # Right spacer to balance
        spacer = QWidget()
        spacer.setFixedWidth(70)
        spacer.setStyleSheet("border: none; background: transparent;")
        layout.addWidget(spacer)

        # Drag state
        self._is_dragging = False
        self._drag_start_pos = QPoint()
        self._window_start_pos = QPoint()

    def _toggle_maximize(self):
        if self.parent_window.isMaximized():
            self.parent_window.showNormal()
        else:
            self.parent_window.showMaximized()

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._is_dragging = True
            self._drag_start_pos = event.globalPosition().toPoint()
            self._window_start_pos = self.parent_window.pos()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self._is_dragging:
            delta = event.globalPosition().toPoint() - self._drag_start_pos
            self.parent_window.move(self._window_start_pos + delta)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self._is_dragging = False
        event.accept()

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self._toggle_maximize()
            event.accept()
