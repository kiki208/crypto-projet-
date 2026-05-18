"""Standard result model for all crypto operations."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class CryptoResult:
    """Uniform result object returned by every crypto service method."""

    algorithm: str
    operation: str  # "encrypt", "decrypt", "hash", "sign", "verify", "keygen"
    input_text: str
    output_text: str
    key_info: str = ""
    success: bool = True
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    duration_ms: float = 0.0
    details: dict = field(default_factory=dict)

    @property
    def summary(self) -> str:
        """One-line summary for logs / history."""
        status = "✓" if self.success else "✗"
        return (
            f"{status} {self.algorithm} {self.operation} "
            f"({self.duration_ms:.1f}ms)"
        )
