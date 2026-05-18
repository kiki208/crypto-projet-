"""CryptVault Pro application setup — QApplication, theme, splash."""
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPalette, QIcon
import os

from app.config import CONFIG
from app.theme.styles import StyleSheet
from app.theme.colors import Colors
from app.ui.main_window import MainWindow
from app.utils.logger import log


class CryptVaultApp:
    """Application controller — initializes Qt, theme, and main window."""

    def __init__(self, argv: list[str]) -> None:
        self.app = QApplication(argv)
        
        # Set the application icon if it exists
        icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo.png")
        if os.path.exists(icon_path):
            self.app.setWindowIcon(QIcon(icon_path))
            
        self._setup_palette()
        self._apply_theme()
        self.window = MainWindow()

    def _setup_palette(self) -> None:
        """Set a dark base palette."""
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(Colors.BG_DEEP))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(Colors.TEXT_PRIMARY))
        palette.setColor(QPalette.ColorRole.Base, QColor(Colors.BG_INPUT))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(Colors.BG_CARD))
        palette.setColor(QPalette.ColorRole.Text, QColor(Colors.TEXT_PRIMARY))
        palette.setColor(QPalette.ColorRole.Button, QColor(Colors.BG_CARD))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(Colors.TEXT_PRIMARY))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(Colors.ACCENT_BLUE))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor("white"))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(Colors.BG_TOOLTIP))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(Colors.TEXT_PRIMARY))
        self.app.setPalette(palette)

    def _apply_theme(self) -> None:
        """Load the master QSS stylesheet."""
        self.app.setStyleSheet(StyleSheet.build())

    def run(self) -> int:
        """Show the main window and start the event loop."""
        log.info("CryptVault Pro starting…")
        self.window.show()
        log.success("Application ready")
        return self.app.exec()
