"""
Unit tests for the PasswordStrengthChecker class.
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from strength_checker import PasswordStrengthChecker


class TestPasswordStrengthChecker(unittest.TestCase):
    """Test suite verifying password strength auditor rules, scores, and crack times."""

    def setUp(self) -> None:
        self.checker = PasswordStrengthChecker()

    def test_empty_password(self) -> None:
        """Verifies empty password outputs are reset safely."""
        res = self.checker.analyze("")
        self.assertEqual(res["entropy"], 0.0)
        self.assertEqual(res["score"], 0)
        self.assertEqual(res["strength"], "Weak")
        self.assertEqual(res["crack_time"], "Instant")

    def test_entropy_scale(self) -> None:
        """Verifies entropy increases logically with length and character diversity."""
        entropy_short = self.checker.calculate_entropy("abc")
        entropy_long = self.checker.calculate_entropy("abcdefgh")
        self.assertGreater(entropy_long, entropy_short)

        entropy_single = self.checker.calculate_entropy("aaaa")
        # "a1?!" has lowercase, number, symbol
        entropy_diverse = self.checker.calculate_entropy("a1?!")
        self.assertGreater(entropy_diverse, entropy_single)

    def test_common_passwords(self) -> None:
        """Ensures common passwords or passwords containing common words are flagged as Weak."""
        common_samples = ["123456", "password", "iloveyou", "admin123"]
        for pwd in common_samples:
            res = self.checker.analyze(pwd)
            self.assertEqual(res["strength"], "Weak")
            self.assertLessEqual(res["score"], 25)
            self.assertTrue(any("common password" in p.lower() for p in res["patterns_detected"]))

    def test_repeating_characters(self) -> None:
        """Verifies that consecutive repeating characters trigger warnings and score deductions."""
        res = self.checker.analyze("aaaaaaa")
        self.assertTrue(any("repeated" in p.lower() for p in res["patterns_detected"]))

    def test_sequences_detected(self) -> None:
        """Verifies that numerical/alphabetical sequences are caught."""
        res = self.checker.analyze("abcd1234")
        self.assertTrue(any("sequence" in p.lower() for p in res["patterns_detected"]))

    def test_keyboard_patterns(self) -> None:
        """Verifies keyboard pattern detection."""
        res = self.checker.analyze("qwertyasd")
        self.assertTrue(any("keyboard" in p.lower() for p in res["patterns_detected"]))

    def test_high_entropy_strong_password(self) -> None:
        """Verifies complex high-entropy passwords register as Very Strong."""
        # 24 chars, highly randomized
        strong_pw = "K&j8#m9!Px1$q2@Wz3*Lp5%v"
        res = self.checker.analyze(strong_pw)
        self.assertEqual(res["strength"], "Very Strong")
        self.assertGreaterEqual(res["score"], 80)
        self.assertTrue(any(w in res["crack_time"].lower() for w in ["centuries", "trillions", "million", "billion", "years"]))


if __name__ == "__main__":
    unittest.main()
