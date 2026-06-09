"""
In-memory temporary password history manager.

Maintains a history of generated passwords and their strength evaluations during
the current session. Never writes passwords to permanent storage.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List
from utils import logger

@dataclass
class HistoryEntry:
    """Model representing a single password history record.
    Attributes:
        password: The generated password (plain text).
        timestamp: Creation time as a formatted string.
        length: Length of the password.
        entropy: Calculated entropy (bits).
        score: Strength score (numeric).
        strength: Human‑readable strength label.
    """
    password: str
    timestamp: str
    length: int
    entropy: float
    score: int
    strength: str

    def __getitem__(self, key):
        return getattr(self, key)
        return getattr(self, key)


class HistoryManager:
    """Manages temporary in‑memory history of generated passwords."""

    def __init__(self, max_size: int = 50) -> None:
        self.max_size = max_size
        self.history: List[HistoryEntry] = []

    def add_entry(self, password: str, entropy: float, score: int, strength_label: str) -> None:
        """Add a new entry; prune if the list exceeds max_size.
        Duplicate consecutive passwords are ignored.
        """
        if not password:
            return
        entry = HistoryEntry(
            password=password,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            length=len(password),
            entropy=round(entropy, 2),
            score=score,
            strength=strength_label,
        )
        # Avoid duplicate consecutive entries
        if self.history and self.history[0].password == password:
            return
        self.history.insert(0, entry)
        logger.debug(f"Added password entry to history (length: {len(password)})")
        # Prune excess entries
        if len(self.history) > self.max_size:
            self.history.pop()

    def get_history(self) -> List[HistoryEntry]:
        """Return the list of history entries (most recent first)."""
        return self.history

    def remove_entry(self, index: int) -> bool:
        """Remove a specific entry by its index.
        Returns True if removal succeeded.
        """
        if 0 <= index < len(self.history):
            self.history.pop(index)
            logger.debug(f"Removed history entry at index {index}")
            return True
        return False

    def clear_history(self) -> None:
        """Clear all history entries from memory."""
        self.history.clear()
        logger.info("Password history cleared from memory.")
