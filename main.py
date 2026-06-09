"""
Main entry point for ShieldPass.

Configures PyQt6 window settings, initiates logger, and runs the desktop application.
"""

import sys
from PyQt6.QtWidgets import QApplication
from ui import PasswordGeneratorApp
from utils import setup_logger, logger


def main() -> None:
    """Configures high DPI scaling, initializes logger, and starts the PyQt event loop."""
    # Setup debug mode if requested via flags
    debug_mode = "--debug" in sys.argv or "-d" in sys.argv
    setup_logger(debug_mode=debug_mode)
    logger.info("Initializing ShieldPass application environment...")

    # Enable High DPI scaling for modern displays
    try:
        # High DPI attributes are enabled automatically in PyQt6,
        # but setting default font sizes and sizes helps prevent visual glitches.
        pass
    except Exception as e:
        logger.warning(f"Could not configure High DPI settings: {e}")

    app = QApplication(sys.argv)
    app.setApplicationName("ShieldPass")
    app.setApplicationDisplayName("ShieldPass - Secure Password Studio")

    try:
        window = PasswordGeneratorApp()
        window.show()
        logger.info("ShieldPass application window displayed successfully.")
        sys.exit(app.exec())
    except Exception as ex:
        logger.critical(f"Unhandled critical crash in main execution thread: {ex}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
