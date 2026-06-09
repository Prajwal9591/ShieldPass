"""
Secure clipboard manager.

Handles copying passwords to the system clipboard and clearing them
automatically after a configured duration (10, 30, or 60 seconds)
to prevent security leaks.
"""

from PyQt6.QtCore import QObject, QTimer
from PyQt6.QtGui import QClipboard
from utils import logger


class ClipboardManager(QObject):
    """Manages clipboard interactions, enforcing auto-clear security policies."""

    def __init__(self, clipboard: QClipboard) -> None:
        super().__init__()
        self.clipboard = clipboard
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._clear_clipboard)
        self.last_copied_password = ""

    def copy_password(self, password: str, clear_timeout_sec: int) -> bool:
        """
        Copies a password to the system clipboard and schedules an auto-clear.
        :param password: The password string to copy.
        :param clear_timeout_sec: Timeout in seconds (e.g. 10, 30, 60). If <= 0, no auto-clear.
        """
        if not password:
            return False

        try:
            # Stop any pending clear timer
            self.timer.stop()

            # Set text in clipboard
            self.clipboard.setText(password)
            self.last_copied_password = password
            logger.info("Password successfully copied to clipboard.")

            # Start timer if timeout is valid
            if clear_timeout_sec > 0:
                self.timer.start(clear_timeout_sec * 1000)
                logger.debug(f"Auto-clear clipboard timer started for {clear_timeout_sec}s")
            return True
        except Exception as e:
            logger.error(f"Failed to copy password to clipboard: {e}")
            return False

    def _clear_clipboard(self) -> None:
        """
        Clears clipboard content. Safe mechanism: only clears the clipboard
        if the current content matches the last copied password.
        """
        try:
            current_text = self.clipboard.text()
            if current_text == self.last_copied_password:
                self.clipboard.clear()
                self.last_copied_password = ""
                logger.info("Clipboard cleared automatically for security.")
            else:
                logger.debug(
                    "Clipboard auto-clear skipped because content changed "
                    "or was cleared by user."
                )
        except Exception as e:
            logger.error(f"Error during clipboard auto-clear: {e}")

    def force_clear(self) -> None:
        """Immediately clears clipboard if the last copied password is still present."""
        self.timer.stop()
        self._clear_clipboard()
