"""
CryptVault Pro — Premium Cryptography Desktop Application
Entry point for the application.
"""
import sys
import os

# Ensure project root is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.app import CryptVaultApp


def main() -> None:
    """Launch the CryptVault Pro application."""
    app = CryptVaultApp(sys.argv)
    sys.exit(app.run())


if __name__ == "__main__":
    main()
