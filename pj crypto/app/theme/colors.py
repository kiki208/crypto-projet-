"""Color palette for CryptVault Pro — Clean Dark Premium theme.

A cohesive, restrained palette. Primary accent = indigo-blue (#6366f1).
Secondary accent = soft purple (#a78bfa). All backgrounds use solid
colors for consistent rendering across all Qt platforms.
"""


class Colors:
    """Centralized color constants — premium dark palette."""

    # ── Backgrounds (solid for consistency) ──────────
    BG_DEEP      = "#0a0a14"         # App background — near-black
    BG_CARD      = "#11111f"         # Card surfaces
    BG_SIDEBAR   = "#0d0d1a"         # Sidebar
    BG_INPUT     = "#12122a"         # Input fields
    BG_HOVER     = "#1a1a34"         # Hover states
    BG_SELECTED  = "#22224a"         # Active/selected
    BG_TERMINAL  = "#06060e"         # Terminal — pitch dark
    BG_TOOLTIP   = "#161630"         # Tooltips
    BG_HEADER    = "#0e0e1c"         # Header bar

    # ── Borders ─────────────────────────────────────
    BORDER       = "#1e1e3a"         # Main border — very subtle
    BORDER_LIGHT = "#2a2a50"         # Slightly more visible
    BORDER_FOCUS = "#6366f1"         # Indigo focus ring
    BORDER_GLOW  = "#3d3f8f"         # Indigo glow, muted

    # ── Text ────────────────────────────────────────
    TEXT_PRIMARY   = "#e8e8f0"       # Off-white with slight blue tint
    TEXT_SECONDARY = "#8b8fa8"       # Muted lavender-gray
    TEXT_MUTED     = "#4a4d68"       # Deep muted
    TEXT_TERMINAL  = "#00e89a"       # Terminal green

    # ── Accents (restrained — one primary, one secondary) ──
    ACCENT_BLUE    = "#6366f1"       # ★ Primary: Indigo
    ACCENT_PURPLE  = "#a78bfa"       # ★ Secondary: Soft purple
    ACCENT_CYAN    = "#22d3ee"       # Highlight accent
    ACCENT_GREEN   = "#22d3ee"       # Alias for cyan
    ACCENT_RED     = "#f43f5e"       # Danger / Rose
    ACCENT_ORANGE  = "#fb923c"       # Warning / Orange
    ACCENT_PINK    = "#e879f9"       # Soft pink
    ACCENT_LIME    = "#84cc16"       # Lime green
    ACCENT_TEAL    = "#2dd4bf"       # Teal
    ACCENT_YELLOW  = "#fbbf24"       # Warm yellow
    ACCENT_EMERALD = "#34d399"       # Emerald green

    # ── Gradients (QSS-compatible, using solid stop colors) ──
    GRAD_BLUE_PURPLE = (
        "qlineargradient(x1:0,y1:0,x2:1,y2:1,"
        " stop:0 #6366f1, stop:1 #a78bfa)"
    )
    GRAD_CYAN_BLUE = (
        "qlineargradient(x1:0,y1:0,x2:1,y2:1,"
        " stop:0 #22d3ee, stop:1 #6366f1)"
    )
    GRAD_PURPLE_PINK = (
        "qlineargradient(x1:0,y1:0,x2:1,y2:1,"
        " stop:0 #a78bfa, stop:1 #e879f9)"
    )
    GRAD_GREEN_CYAN = (
        "qlineargradient(x1:0,y1:0,x2:1,y2:1,"
        " stop:0 #34d399, stop:1 #22d3ee)"
    )
    GRAD_ORANGE_PINK = (
        "qlineargradient(x1:0,y1:0,x2:1,y2:1,"
        " stop:0 #fb923c, stop:1 #f43f5e)"
    )

    # ── Status aliases ──────────────────────────────
    SUCCESS = ACCENT_EMERALD
    ERROR   = ACCENT_RED
    WARNING = ACCENT_ORANGE
    INFO    = ACCENT_BLUE
