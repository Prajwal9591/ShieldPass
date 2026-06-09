"""
Unit tests for the HistoryManager class.
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from history_manager import HistoryManager


class TestHistoryManager(unittest.TestCase):
    """Test suite verifying temporary session history storage and limits."""

    def setUp(self) -> None:
        self.history_mgr = HistoryManager(max_size=5)

    def test_add_entry(self) -> None:
        """Verifies adding password entries saves correct metadata."""
        self.history_mgr.add_entry("pwd12345", 42.5, 60, "Strong")
        history = self.history_mgr.get_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["password"], "pwd12345")
        self.assertEqual(history[0]["length"], 8)
        self.assertEqual(history[0]["entropy"], 42.5)
        self.assertEqual(history[0]["score"], 60)
        self.assertEqual(history[0]["strength"], "Strong")
        self.assertIsNotNone(history[0]["timestamp"])

    def test_max_size_pruning(self) -> None:
        """Verifies oldest entries are dropped when history limit is breached."""
        for i in range(7):
            self.history_mgr.add_entry(f"pwd_{i}", 30.0, 50, "Medium")

        history = self.history_mgr.get_history()
        self.assertEqual(len(history), 5)
        # Latest entries should be kept (descending order)
        self.assertEqual(history[0]["password"], "pwd_6")
        self.assertEqual(history[-1]["password"], "pwd_2")

    def test_remove_entry(self) -> None:
        """Verifies removing a single entry by index."""
        self.history_mgr.add_entry("pwd_A", 10.0, 10, "Weak")
        self.history_mgr.add_entry("pwd_B", 20.0, 20, "Weak")

        self.history_mgr.remove_entry(1)  # removes pwd_A (which is at index 1 since pwd_B is inserted at index 0)
        history = self.history_mgr.get_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["password"], "pwd_B")

    def test_clear_history(self) -> None:
        """Verifies total clear sweeps the memory array."""
        self.history_mgr.add_entry("pwd_A", 10.0, 10, "Weak")
        self.history_mgr.add_entry("pwd_B", 20.0, 20, "Weak")
        self.history_mgr.clear_history()
        self.assertEqual(len(self.history_mgr.get_history()), 0)


if __name__ == "__main__":
    unittest.main()
