"""Logging setup for CryptVault Pro."""
import logging
from datetime import datetime
from typing import Optional


class CryptoLogger:
    """Application-wide logger with formatted output."""

    _instance: Optional["CryptoLogger"] = None

    def __init__(self) -> None:
        self.logger = logging.getLogger("CryptVault")
        self.logger.setLevel(logging.DEBUG)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            fmt = logging.Formatter(
                "[%(asctime)s] %(levelname)-8s %(message)s",
                datefmt="%H:%M:%S",
            )
            handler.setFormatter(fmt)
            self.logger.addHandler(handler)

        # Callbacks for the UI terminal widget
        self._listeners: list = []

    @classmethod
    def get(cls) -> "CryptoLogger":
        """Singleton accessor."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def add_listener(self, callback) -> None:
        """Register a UI callback: callback(level: str, message: str)."""
        self._listeners.append(callback)

    def _notify(self, level: str, message: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        for cb in self._listeners:
            try:
                cb(level, f"[{timestamp}] {message}")
            except Exception:
                pass

    def info(self, msg: str) -> None:
        self.logger.info(msg)
        self._notify("INFO", msg)

    def success(self, msg: str) -> None:
        self.logger.info(f"✓ {msg}")
        self._notify("SUCCESS", msg)

    def warning(self, msg: str) -> None:
        self.logger.warning(msg)
        self._notify("WARNING", msg)

    def error(self, msg: str) -> None:
        self.logger.error(msg)
        self._notify("ERROR", msg)

    def debug(self, msg: str) -> None:
        self.logger.debug(msg)
        self._notify("DEBUG", msg)

    def crypto(self, msg: str) -> None:
        """Special log level for crypto operations."""
        self.logger.info(f"🔐 {msg}")
        self._notify("CRYPTO", msg)


# Convenience alias
log = CryptoLogger.get()
