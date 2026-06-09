"""
Real-time password strength analyzer and entropy calculator.

Evaluates security strength, estimates crack times, identifies pattern
vulnerabilities, and suggests specific security recommendations.
"""

import math
from typing import Dict, List, Any, Tuple
from utils import LOWERCASE, UPPERCASE, NUMBERS, SYMBOLS, KEYBOARD_ROWS, COMMON_PASSWORDS


class PasswordStrengthChecker:
    """Analyzes passwords for entropy, crack time, patterns, and recommends improvements."""

    def __init__(self) -> None:
        pass

    @staticmethod
    def calculate_entropy(password: str) -> float:
        """
        Calculates Shannon entropy: E = L * log2(R)
        where L is length and R is size of the character pool.
        """
        if not password:
            return 0.0

        length = len(password)
        pool_size = 0

        # Determine which character classes are actually present
        has_lower = any(c in LOWERCASE for c in password)
        has_upper = any(c in UPPERCASE for c in password)
        has_number = any(c in NUMBERS for c in password)
        # Any character not in lower, upper, or numbers is treated as a symbol
        has_symbol = any(c not in (LOWERCASE + UPPERCASE + NUMBERS) for c in password)

        if has_lower:
            pool_size += 26
        if has_upper:
            pool_size += 26
        if has_number:
            pool_size += 10
        if has_symbol:
            # Dynamically count unique symbols present, or default to standard pool size
            pool_size += len(SYMBOLS)

        if pool_size == 0:
            pool_size = 1

        return length * math.log2(pool_size)

    def analyze(self, password: str) -> Dict[str, Any]:
        """
        Performs a full security analysis on the password.
        Returns:
            - entropy (float)
            - score (int 0-100)
            - strength (str: Weak, Medium, Strong, Very Strong)
            - crack_time (str)
            - patterns_detected (List[str])
            - recommendations (List[str])
        """
        if not password:
            return {
                "entropy": 0.0,
                "score": 0,
                "strength": "Weak",
                "crack_time": "Instant",
                "patterns_detected": [],
                "recommendations": ["Enter or generate a password to analyze."],
            }

        entropy = self.calculate_entropy(password)
        length = len(password)

        patterns = []
        recommendations = []
        deductions = 0

        # 1. Check Common Passwords
        is_common, matched_common = self._check_common_passwords(password)
        if is_common:
            patterns.append(f"Contains common password sequence: '{matched_common}'")
            deductions += 80

        # 2. Check Repeated Characters
        has_repeats, repeat_details = self._check_repeats(password)
        if has_repeats:
            patterns.append(f"Consecutive repeated characters: '{repeat_details}'")
            deductions += 15
            recommendations.append("Avoid consecutive repeated characters.")

        # 3. Check Sequential Characters (abc, 123, etc.)
        has_sequences, sequence_details = self._check_sequences(password)
        if has_sequences:
            patterns.append(f"Sequential character sequence: '{sequence_details}'")
            deductions += 20
            recommendations.append("Avoid alphabetical and numerical sequences.")

        # 4. Check Keyboard Patterns (qwe, asd, etc.)
        has_kb, kb_details = self._check_keyboard_patterns(password)
        if has_kb:
            patterns.append(f"Keyboard pattern detected: '{kb_details}'")
            deductions += 20
            recommendations.append("Avoid standard keyboard layouts (e.g. 'qwerty').")

        # Base score calculation based on entropy
        # 80 bits is generally considered strong; 120 bits is very strong.
        base_score = min(100.0, (entropy / 100.0) * 100.0)
        final_score = max(0, int(base_score - deductions))

        # Adjust score limits based on length constraints
        if length < 8:
            final_score = min(final_score, 25)
            recommendations.append("Increase password length to at least 8 characters (16+ recommended).")
        elif length < 12:
            final_score = min(final_score, 50)
            recommendations.append("Increase password length to 12 or more characters.")
        elif length < 16:
            recommendations.append("Consider making the password 16+ characters for future-proof security.")

        # Group variety checks
        has_lower = any(c in LOWERCASE for c in password)
        has_upper = any(c in UPPERCASE for c in password)
        has_num = any(c in NUMBERS for c in password)
        has_sym = any(c not in (LOWERCASE + UPPERCASE + NUMBERS) for c in password)
        group_count = sum([has_lower, has_upper, has_num, has_sym])

        if group_count < 3:
            final_score = min(final_score, 60)
            if not has_upper:
                recommendations.append("Add uppercase letters.")
            if not has_lower:
                recommendations.append("Add lowercase letters.")
            if not has_num:
                recommendations.append("Add numeric digits.")
            if not has_sym:
                recommendations.append("Add special symbols.")

        # Determine strength label
        if final_score < 40:
            strength = "Weak"
        elif final_score < 60:
            strength = "Medium"
        elif final_score < 80:
            strength = "Strong"
        else:
            strength = "Very Strong"

        # Calculate crack time
        crack_time = self._estimate_crack_time(entropy)

        # General recommendation if score is not perfect
        if final_score < 80 and not recommendations:
            recommendations.append("Increase length or add more varied characters.")

        # Unique recommendations list
        unique_recs = []
        for rec in recommendations:
            if rec not in unique_recs:
                unique_recs.append(rec)

        return {
            "entropy": round(entropy, 2),
            "score": final_score,
            "strength": strength,
            "crack_time": crack_time,
            "patterns_detected": patterns,
            "recommendations": unique_recs if unique_recs else ["Your password complies with advanced security practices."],
        }

    def _check_common_passwords(self, password: str) -> Tuple[bool, str]:
        """Checks if the password is or contains a top common password."""
        pw_lower = password.lower()
        for common in COMMON_PASSWORDS:
            if common in pw_lower and len(common) >= 4:
                return True, common
        return False, ""

    def _check_repeats(self, password: str) -> Tuple[bool, str]:
        """Checks for repeated identical characters like 'aaa' or '111'."""
        for i in range(len(password) - 2):
            if password[i] == password[i+1] == password[i+2]:
                return True, password[i] * 3
        return False, ""

    def _check_sequences(self, password: str) -> Tuple[bool, str]:
        """Checks for alphabetic/numeric sequences like 'abc', '321', etc."""
        for i in range(len(password) - 2):
            c1, c2, c3 = password[i], password[i+1], password[i+2]
            # Verify they are all numbers or all letters
            if c1.isalnum() and c2.isalnum() and c3.isalnum():
                o1, o2, o3 = ord(c1), ord(c2), ord(c3)
                # Ascending sequence
                if o2 == o1 + 1 and o3 == o2 + 1:
                    return True, c1 + c2 + c3
                # Descending sequence
                if o2 == o1 - 1 and o3 == o2 - 1:
                    return True, c1 + c2 + c3
        return False, ""

    def _check_keyboard_patterns(self, password: str) -> Tuple[bool, str]:
        """Checks if password contains keyboard sequences like 'qwe', 'asd'."""
        pw_lower = password.lower()
        for i in range(len(pw_lower) - 2):
            triplet = pw_lower[i:i+3]
            for row in KEYBOARD_ROWS:
                if triplet in row or triplet[::-1] in row:
                    return True, triplet
        return False, ""

    def _estimate_crack_time(self, entropy: float) -> str:
        """
        Estimates the time required to crack the password.
        Assumes an offline cracking speed of 10 billion (10^10) guesses/second.
        """
        if entropy <= 0:
            return "Instant"

        guesses = 2 ** entropy
        crack_speed = 1e10  # 10 billion guesses per second
        seconds = guesses / crack_speed

        if seconds < 1:
            return "Instant"

        # Conversion thresholds
        minute = 60
        hour = 3600
        day = 86400
        year = 31536000
        century = year * 100

        if seconds < minute:
            return f"{math.ceil(seconds)} seconds"
        elif seconds < hour:
            return f"{math.ceil(seconds / minute)} minutes"
        elif seconds < day:
            return f"{math.ceil(seconds / hour)} hours"
        elif seconds < year:
            return f"{math.ceil(seconds / day)} days"
        elif seconds < century:
            return f"{math.ceil(seconds / year)} years"
        elif seconds < century * 1000:
            return f"{math.ceil(seconds / century)} centuries"
        else:
            # Large numbers
            years = seconds / year
            exponent = int(math.log10(years))
            if exponent >= 9:
                # Billions or more
                billions = years / 1e9
                if billions > 1e3:
                    return "Trillions of years"
                return f"{round(billions, 1)} billion years"
            elif exponent >= 6:
                # Millions
                millions = years / 1e6
                return f"{round(millions, 1)} million years"
            else:
                return f"{math.ceil(years):,} years"
