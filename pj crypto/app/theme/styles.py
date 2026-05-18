"""Master QSS stylesheet — Clean Dark Premium.

Uses ONLY solid colors and simple QSS properties that Qt renders correctly.
No rgba() floats, no background-clip, no opacity. 100% Qt-compatible.
"""
from app.theme.colors import Colors as C


class StyleSheet:
    """Build the complete application stylesheet."""

    @staticmethod
    def build() -> str:
        return f"""

        /* ═══════════════════════════════════════════ */
        /*  CRYPTVAULT PRO — CLEAN DARK PREMIUM       */
        /* ═══════════════════════════════════════════ */

        QMainWindow {{ background-color: {C.BG_DEEP}; }}
        QWidget {{
            background: transparent;
            color: {C.TEXT_PRIMARY};
            font-size: 14px;
            font-family: 'Segoe UI', 'Inter', sans-serif;
        }}

        /* ── Labels ──────────────────────────────── */
        QLabel {{
            color: {C.TEXT_PRIMARY};
            background: transparent;
            border: none;
        }}

        /* ── Buttons ─────────────────────────────── */
        QPushButton {{
            background-color: {C.BG_CARD};
            color: {C.TEXT_PRIMARY};
            border: 1px solid {C.BORDER_LIGHT};
            border-radius: 10px;
            padding: 10px 22px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background-color: {C.BG_HOVER};
            border-color: {C.ACCENT_BLUE};
        }}
        QPushButton:pressed {{
            background-color: {C.BG_SELECTED};
        }}
        QPushButton:disabled {{
            background-color: {C.BG_DEEP};
            color: {C.TEXT_MUTED};
            border-color: {C.BORDER};
        }}

        /* ── Inputs ──────────────────────────────── */
        QLineEdit {{
            background-color: {C.BG_INPUT};
            color: {C.TEXT_PRIMARY};
            border: 1px solid {C.BORDER};
            border-radius: 8px;
            padding: 9px 14px;
            selection-background-color: {C.ACCENT_BLUE};
        }}
        QLineEdit:focus {{
            border-color: {C.ACCENT_BLUE};
        }}
        QLineEdit:hover {{
            border-color: {C.BORDER_LIGHT};
        }}

        QTextEdit, QPlainTextEdit {{
            background-color: {C.BG_INPUT};
            color: {C.TEXT_PRIMARY};
            border: 1px solid {C.BORDER};
            border-radius: 10px;
            padding: 14px;
            font-family: "JetBrains Mono", "Cascadia Code", "Consolas", monospace;
            font-size: 13px;
        }}
        QTextEdit:focus, QPlainTextEdit:focus {{
            border-color: {C.ACCENT_BLUE};
        }}

        /* ── ComboBox ────────────────────────────── */
        QComboBox {{
            background-color: {C.BG_INPUT};
            color: {C.TEXT_PRIMARY};
            border: 1px solid {C.BORDER};
            border-radius: 8px;
            padding: 8px 14px;
        }}
        QComboBox:hover {{
            border-color: {C.ACCENT_BLUE};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 28px;
        }}
        QComboBox::down-arrow {{
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 6px solid {C.TEXT_SECONDARY};
            margin-right: 10px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {C.BG_CARD};
            color: {C.TEXT_PRIMARY};
            border: 1px solid {C.BORDER_LIGHT};
            border-radius: 6px;
            selection-background-color: {C.BG_SELECTED};
            selection-color: {C.TEXT_PRIMARY};
            padding: 4px;
        }}

        /* ── SpinBox ─────────────────────────────── */
        QSpinBox {{
            background-color: {C.BG_INPUT};
            color: {C.TEXT_PRIMARY};
            border: 1px solid {C.BORDER};
            border-radius: 8px;
            padding: 8px 12px;
        }}
        QSpinBox:focus {{ border-color: {C.ACCENT_BLUE}; }}

        /* ── ScrollBars — minimal ────────────────── */
        QScrollBar:vertical {{
            background: transparent;
            width: 6px;
            margin: 4px 0;
        }}
        QScrollBar::handle:vertical {{
            background: {C.BORDER_LIGHT};
            border-radius: 3px;
            min-height: 40px;
        }}
        QScrollBar::handle:vertical:hover {{ background: {C.ACCENT_BLUE}; }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
        QScrollBar:horizontal {{
            background: transparent;
            height: 6px;
        }}
        QScrollBar::handle:horizontal {{
            background: {C.BORDER_LIGHT};
            border-radius: 3px;
            min-width: 40px;
        }}
        QScrollBar::handle:horizontal:hover {{ background: {C.ACCENT_BLUE}; }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
        QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{ background: transparent; }}

        /* ── Tabs ─────────────────────────────────── */
        QTabWidget::pane {{
            background-color: {C.BG_CARD};
            border: 1px solid {C.BORDER};
            border-radius: 8px;
            border-top-left-radius: 0;
            padding: 10px;
        }}
        QTabBar::tab {{
            background-color: {C.BG_DEEP};
            color: {C.TEXT_SECONDARY};
            border: 1px solid {C.BORDER};
            border-bottom: none;
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
            padding: 9px 20px;
            margin-right: 2px;
            font-weight: 600;
        }}
        QTabBar::tab:selected {{
            background-color: {C.BG_CARD};
            color: {C.ACCENT_BLUE};
        }}
        QTabBar::tab:hover:!selected {{
            background-color: {C.BG_HOVER};
            color: {C.TEXT_PRIMARY};
        }}

        /* ── Splitter ────────────────────────────── */
        QSplitter::handle {{
            background: {C.BORDER};
            height: 2px;
        }}
        QSplitter::handle:hover {{ background: {C.ACCENT_BLUE}; }}

        /* ── ToolTip ─────────────────────────────── */
        QToolTip {{
            background-color: {C.BG_TOOLTIP};
            color: {C.TEXT_PRIMARY};
            border: 1px solid {C.BORDER_LIGHT};
            border-radius: 6px;
            padding: 6px 10px;
            font-size: 12px;
        }}

        /* ── GroupBox ────────────────────────────── */
        QGroupBox {{
            border: none;
            border-top: 1px solid {C.BORDER};
            margin-top: 20px;
            padding: 20px;
            padding-top: 28px;
        }}
        QGroupBox::title {{
            color: {C.ACCENT_PURPLE};
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 14px;
            padding: 4px 12px;
            font-weight: bold;
        }}

        /* ── ProgressBar ─────────────────────────── */
        QProgressBar {{
            background-color: {C.BG_INPUT};
            border: 1px solid {C.BORDER};
            border-radius: 5px;
            height: 8px;
            text-align: center;
            color: transparent;
        }}
        QProgressBar::chunk {{
            background: {C.GRAD_BLUE_PURPLE};
            border-radius: 4px;
        }}
        """
