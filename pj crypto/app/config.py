"""Application-wide configuration constants."""
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    """Immutable application configuration."""

    APP_NAME: str = "CryptVault Pro"
    APP_VERSION: str = "1.0.0"
    APP_SUBTITLE: str = "Premium Cryptography Suite"

    # Window dimensions
    WINDOW_MIN_WIDTH: int = 900
    WINDOW_MIN_HEIGHT: int = 600
    WINDOW_DEFAULT_WIDTH: int = 1440
    WINDOW_DEFAULT_HEIGHT: int = 900

    # Sidebar
    SIDEBAR_EXPANDED_WIDTH: int = 240
    SIDEBAR_COLLAPSED_WIDTH: int = 64
    SIDEBAR_ANIMATION_DURATION: int = 300

    # Terminal
    TERMINAL_MIN_HEIGHT: int = 120
    TERMINAL_DEFAULT_HEIGHT: int = 200

    # Animation durations (ms)
    ANIM_FAST: int = 150
    ANIM_NORMAL: int = 300
    ANIM_SLOW: int = 500

    # Toast notifications
    TOAST_DURATION: int = 3000
    TOAST_WIDTH: int = 360
    TOAST_HEIGHT: int = 60


CONFIG = AppConfig()
