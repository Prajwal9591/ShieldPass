"""
Unit tests for the PasswordGenerator class.
"""

import sys
import os
import unittest

# Add parent directory to path so tests can run from anywhere
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from password_generator import PasswordGenerator
from utils import AMBIGUOUS_CHARS


class TestPasswordGenerator(unittest.TestCase):
    """Test suite verifying secure password and passphrase generation rules."""

    def setUp(self) -> None:
        self.generator = PasswordGenerator()

    def test_basic_generation_length(self) -> None:
        """Verifies that generated password matches the requested length."""
        lengths = [8, 16, 32, 64, 128]
        for length in lengths:
            password = self.generator.generate_password(
                length=length,
                include_uppercase=True,
                include_lowercase=True,
                include_numbers=True,
                include_symbols=True
            )
            self.assertEqual(len(password), length)

    def test_no_character_set_selected_raises_error(self) -> None:
        """Ensures that generating with zero categories raises a ValueError."""
        with self.assertRaises(ValueError):
            self.generator.generate_password(
                length=16,
                include_uppercase=False,
                include_lowercase=False,
                include_numbers=False,
                include_symbols=False
            )

    def test_invalid_length_limits(self) -> None:
        """Verifies boundary limits raise errors for out-of-range lengths."""
        with self.assertRaises(ValueError):
            self.generator.generate_password(length=3, include_uppercase=True, include_lowercase=True, include_numbers=True, include_symbols=True)
        with self.assertRaises(ValueError):
            self.generator.generate_password(length=129, include_uppercase=True, include_lowercase=True, include_numbers=True, include_symbols=True)

    def test_exclude_ambiguous(self) -> None:
        """Ensures that ambiguous characters (e.g. O, 0, l, 1) are never generated when excluded."""
        for _ in range(50):
            password = self.generator.generate_password(
                length=32,
                include_uppercase=True,
                include_lowercase=True,
                include_numbers=True,
                include_symbols=True,
                exclude_ambiguous=True
            )
            for char in password:
                self.assertNotIn(char, AMBIGUOUS_CHARS)

    def test_exclude_user_characters(self) -> None:
        """Ensures user-specified character exclusion list is strictly enforced."""
        exclude_list = "abcXYZ123!@#"
        for _ in range(50):
            password = self.generator.generate_password(
                length=32,
                include_uppercase=True,
                include_lowercase=True,
                include_numbers=True,
                include_symbols=True,
                exclude_chars=exclude_list
            )
            for char in password:
                self.assertNotIn(char, exclude_list)

    def test_require_all_groups(self) -> None:
        """Verifies that at least one character from each selected category is guaranteed."""
        for _ in range(50):
            password = self.generator.generate_password(
                length=8,
                include_uppercase=True,
                include_lowercase=True,
                include_numbers=True,
                include_symbols=True,
                require_all_groups=True
            )
            has_upper = any(c.isupper() for c in password)
            has_lower = any(c.islower() for c in password)
            has_digit = any(c.isdigit() for c in password)
            has_sym = any(c not in (LOWERCASE_LETTERS := "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") for c in password)
            self.assertTrue(has_upper and has_lower and has_digit and has_sym)

    def test_passphrase_word_count(self) -> None:
        """Verifies memorable passphrase word configurations."""
        word_counts = [3, 4, 5, 8]
        for count in word_counts:
            passphrase = self.generator.generate_passphrase(
                num_words=count,
                include_numbers=False,
                include_symbols=False,
                separator="-"
            )
            words = passphrase.split("-")
            self.assertEqual(len(words), count)

    def test_passphrase_separator(self) -> None:
        """Verifies custom word separators function correctly."""
        seps = ["-", "_", " ", "."]
        for sep in seps:
            passphrase = self.generator.generate_passphrase(
                num_words=4,
                include_numbers=False,
                include_symbols=False,
                separator=sep
            )
            self.assertIn(sep, passphrase)


if __name__ == "__main__":
    unittest.main()
