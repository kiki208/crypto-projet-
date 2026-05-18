"""Main application window — sidebar + stacked pages + terminal."""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QSplitter, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QPoint

from app.config import CONFIG
from app.theme.colors import Colors
from app.ui.sidebar import Sidebar
from app.ui.dashboard import Dashboard
from app.ui.terminal import Terminal
from app.ui.pages.classical_page import ClassicalPage
from app.ui.pages.symmetric_page import SymmetricPage
from app.ui.pages.asymmetric_page import AsymmetricPage
from app.ui.pages.hashing_page import HashingPage
from app.ui.pages.signature_page import SignaturePage
from app.ui.pages.tools_page import ToolsPage
from app.ui.pages.secure_comm_page import SecureCommPage
from app.ui.widgets.title_bar import TitleBar
from app.ui.widgets.fade_stack import FadeStackedWidget


class MainWindow(QMainWindow):
    """Top-level window: sidebar | content | terminal."""

    def __init__(self) -> None:
        super().__init__()
        self._setup_window()
        self._build_ui()

    def _setup_window(self) -> None:
        self.setWindowTitle(f"{CONFIG.APP_NAME}  —  {CONFIG.APP_SUBTITLE}")
        self.setMinimumSize(CONFIG.WINDOW_MIN_WIDTH, CONFIG.WINDOW_MIN_HEIGHT)

        # Make the window frameless and translucent
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Auto-scale to screen: use 85% of the available screen if defaults are too big
        from PySide6.QtGui import QGuiApplication
        screen = QGuiApplication.primaryScreen()
        if screen:
            avail = screen.availableGeometry()
            # Use the smaller of: configured default  OR  85% of screen
            w = min(CONFIG.WINDOW_DEFAULT_WIDTH, int(avail.width() * 0.85))
            h = min(CONFIG.WINDOW_DEFAULT_HEIGHT, int(avail.height() * 0.85))
            self.resize(w, h)

            # Center the window on screen
            center_point = avail.center()
            frame_geo = self.frameGeometry()
            frame_geo.moveCenter(center_point)
            self.move(frame_geo.topLeft())
        else:
            self.resize(CONFIG.WINDOW_DEFAULT_WIDTH, CONFIG.WINDOW_DEFAULT_HEIGHT)

    def _build_ui(self) -> None:
        # Central widget (the container for our frameless window)
        central = QWidget()
        self.setCentralWidget(central)
        
        # Add margins to the main layout to allow space for the drop shadow
        root = QHBoxLayout(central)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(0)
        
        # This inner widget holds our entire application UI
        app_container = QWidget()
        app_container.setObjectName("app_container")
        app_container.setStyleSheet(f"""
            QWidget#app_container {{
                background-color: {Colors.BG_DEEP};
                border: 1px solid {Colors.BORDER_LIGHT};
                border-radius: 12px;
            }}
        """)
        
        # Apply futuristic glowing drop shadow
        from PySide6.QtGui import QColor
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        # Deep cyan/blue glow
        glow_color = QColor(Colors.ACCENT_BLUE)
        glow_color.setAlpha(100)  # semi-transparent glow
        shadow.setColor(glow_color)
        shadow.setOffset(0, 0)
        app_container.setGraphicsEffect(shadow)
        
        root.addWidget(app_container)

        # Main vertical layout (Title bar + Content) inside app_container
        main_layout = QVBoxLayout(app_container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Add custom title bar
        title_text = f"{CONFIG.APP_NAME}  —  {CONFIG.APP_SUBTITLE}"
        self.title_bar = TitleBar(self, title_text)
        main_layout.addWidget(self.title_bar)
        
        # Content area (Sidebar + Right panel)
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        main_layout.addWidget(content_widget)

        # ── Sidebar ─────────────────────────────
        self.sidebar = Sidebar()
        self.sidebar.navigation_changed.connect(self._navigate)
        content_layout.addWidget(self.sidebar)

        # ── Right panel (content + terminal) ────
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Splitter: content above, terminal below
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background: {Colors.BORDER};
                height: 2px;
            }}
            QSplitter::handle:hover {{
                background: {Colors.ACCENT_BLUE};
            }}
        """)

        # ── Stacked pages ───────────────────────
        self.stack = FadeStackedWidget()
        self.stack.setStyleSheet(f"background-color: {Colors.BG_DEEP};")

        # Build all pages
        self.dashboard = Dashboard()
        self._pages: dict[str, QWidget] = {
            "dashboard":  self.dashboard,
            "classical":  ClassicalPage(),
            "symmetric":  SymmetricPage(),
            "asymmetric": AsymmetricPage(),
            "hashing":    HashingPage(),
            "signatures": SignaturePage(),
            "tools":      ToolsPage(),
            "securecomm": SecureCommPage(),
        }
        for page in self._pages.values():
            self.stack.addWidget(page)

        splitter.addWidget(self.stack)

        # ── Terminal ────────────────────────────
        self.terminal = Terminal()
        splitter.addWidget(self.terminal)

        # Set initial splitter sizes (content 75%, terminal 25%)
        splitter.setSizes([600, 200])
        splitter.setCollapsible(0, False)
        splitter.setCollapsible(1, True)

        right_layout.addWidget(splitter)
        content_layout.addWidget(right, 1)

    def _navigate(self, key: str) -> None:
        """Switch the stacked widget to the requested page."""
        if key in self._pages:
            self.stack.setCurrentWidget(self._pages[key])

    def replace_page(self, key: str, widget: QWidget) -> None:
        """Replace a placeholder page with a real implementation."""
        if key in self._pages:
            old = self._pages[key]
            idx = self.stack.indexOf(old)
            self.stack.removeWidget(old)
            old.deleteLater()
        self.stack.addWidget(widget)
        self._pages[key] = widget
