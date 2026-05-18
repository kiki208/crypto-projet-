"""Font configuration for CryptVault Pro."""
from PySide6.QtGui import QFont, QFontDatabase


class Fonts:
    """Centralized font definitions."""

    SANS_FONT = "'Inter', 'Segoe UI', 'Roboto', 'Arial', sans-serif"
    MONO_FONT = "'JetBrains Mono', 'Cascadia Code', 'Fira Code', 'Consolas', 'Courier New', monospace"

    @staticmethod
    def mono(size: int = 13, bold: bool = False) -> QFont:
        """Monospace font (code / crypto output)."""
        for family in ("JetBrains Mono", "Cascadia Code", "Fira Code", "Consolas"):
            if QFontDatabase.hasFamily(family):
                f = QFont(family, size)
                f.setBold(bold)
                return f
        f = QFont("Courier New", size)
        f.setBold(bold)
        return f

    @staticmethod
    def sans(size: int = 13, bold: bool = False) -> QFont:
        """Sans-serif font (UI labels)."""
        for family in ("Inter", "Segoe UI", "Roboto"):
            if QFontDatabase.hasFamily(family):
                f = QFont(family, size)
                f.setBold(bold)
                return f
        f = QFont("Arial", size)
        f.setBold(bold)
        return f

    @staticmethod
    def terminal(size: int = 11) -> QFont:
        """Terminal / console font."""
        for family in ("Cascadia Code", "JetBrains Mono", "Fira Code", "Consolas"):
            if QFontDatabase.hasFamily(family):
                return QFont(family, size)
        return QFont("Courier New", size)
