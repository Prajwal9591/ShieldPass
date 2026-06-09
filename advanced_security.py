# advanced_security.py
"""Advanced cybersecurity utilities for ShieldPass.

This module provides placeholder implementations for a suite of security
features requested by the user. Each class is deliberately lightweight – the
focus is on a clean API that the UI can call into. Real‑world production
implementations would replace the stubs with proper network calls, cryptographic
analysis, and data visualisation.
"""

import json
import hashlib
import threading
import time
from typing import List, Dict, Any

from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QPushButton,
    QProgressBar,
)
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush
from PyQt6.QtCore import Qt, QTimer, QRectF

# ---------------------------------------------------------------------------
# 1. Password Breach Checker (stub – uses local hash lookup)
# ---------------------------------------------------------------------------
class PasswordBreachChecker:
    """Check whether a password appears in a known breach list.

    In a production environment this would query the HaveIBeenPwned API using
    k‑anonymity. Here we simulate the check with a tiny static set.
    """

    _known_breaches = {
        "5f4dcc3b5aa765d61d8327deb882cf99",  # "password"
        "d8578edf8458ce06fbc5bb76a58c5ca4",  # "qwerty"
    }

    @classmethod
    def is_breached(cls, password: str) -> bool:
        h = hashlib.md5(password.encode("utf-8")).hexdigest()
        return h in cls._known_breaches

# ---------------------------------------------------------------------------
# 2. Entropy Heatmap Widget
# ---------------------------------------------------------------------------
class EntropyHeatmapWidget(QWidget):
    """Visual heat‑map of password entropy over time.

    The widget expects a list of (timestamp, entropy) tuples. It draws a colour
    gradient where higher entropy appears greener and lower entropy redder.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.data: List[tuple] = []  # (timestamp, entropy)
        self.setMinimumHeight(120)

    def set_data(self, data: List[tuple]):
        self.data = data
        self.update()

    def paintEvent(self, event):
        if not self.data:
            return super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        h = self.height()
        max_entropy = max(e for _, e in self.data) or 1
        for i, (_, ent) in enumerate(self.data):
            x = int(w * i / len(self.data))
            ratio = ent / max_entropy
            # Interpolate red->green
            r = int(255 * (1 - ratio))
            g = int(255 * ratio)
            color = QColor(r, g, 0)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(color))
            painter.drawRect(x, 0, max(1, int(w / len(self.data))), h)

# ---------------------------------------------------------------------------
# 3. Password Composition Visualizer
# ---------------------------------------------------------------------------
class CompositionVisualizerWidget(QWidget):
    """Bar chart showing the proportion of character groups in a password.

    The widget receives a dictionary with keys: upper, lower, digits, symbols.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.dist: Dict[str, float] = {"upper": 0, "lower": 0, "digits": 0, "symbols": 0}
        self.setMinimumHeight(80)

    def set_distribution(self, dist: Dict[str, float]):
        self.dist = dist
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        h = self.height()
        colors = {
            "upper": QColor("#3b82f6"),
            "lower": QColor("#10b981"),
            "digits": QColor("#f59e0b"),
            "symbols": QColor("#ec4899"),
        }
        start = 0
        for group, fraction in self.dist.items():
            width = int(w * fraction)
            rect = QRectF(start, 0, width, h)
            painter.setBrush(QBrush(colors.get(group, QColor("#777"))))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(rect, 4, 4)
            start += width

# ---------------------------------------------------------------------------
# 4. Security Policy Templates (static JSON strings)
# ---------------------------------------------------------------------------
class SecurityPolicyTemplates:
    """Collection of reusable policy snippets.

    In a real product these would be loaded from external files; here we keep a
    small in‑code dictionary for simplicity.
    """

    TEMPLATES = {
        "generic": "Passwords must be at least 12 characters, include upper, lower, digits and symbols.",
        "pci": "PCI‑DSS requires a minimum of 8 characters, mixed case, numeric and special characters, and must be changed every 90 days.",
        "hipaa": "HIPAA recommends a minimum of 10 characters with at least three of the four character classes and annual rotation.",
    }

    @classmethod
    def get(cls, name: str) -> str:
        return cls.TEMPLATES.get(name, "")

# ---------------------------------------------------------------------------
# 5. Corporate Password Policies (placeholder loader)
# ---------------------------------------------------------------------------
class CorporatePolicies:
    """Loads corporate‑specific policies from a JSON file.

    The file path is ``policies.json`` inside the project directory. If the
    file is missing, a default dictionary is returned.
    """

    DEFAULT = {
        "AcmeCorp": {
            "min_length": 14,
            "require_upper": True,
            "require_lower": True,
            "require_digits": True,
            "require_symbols": True,
            "max_age_days": 60,
        }
    }

    @classmethod
    def load(cls) -> Dict[str, Any]:
        try:
            with open("policies.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return cls.DEFAULT

# ---------------------------------------------------------------------------
# 6. Password Aging Simulation (simple timer based UI)
# ---------------------------------------------------------------------------
class PasswordAgingSimulator(QWidget):
    """Simulate password ageing and display remaining days.

    The widget shows a progress bar representing time left before the password
    expires according to a policy's ``max_age_days`` attribute.
    """

    def __init__(self, max_age_days: int = 90, parent=None):
        super().__init__(parent)
        self.max_age = max_age_days
        self.elapsed = 0
        self.bar = QProgressBar()
        self.bar.setMaximum(self.max_age)
        self.bar.setValue(self.elapsed)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Password age simulation (max {self.max_age} days)"))
        layout.addWidget(self.bar)
        # Simulate a day passing every second for demo purposes.
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(1000)

    def _tick(self):
        if self.elapsed < self.max_age:
            self.elapsed += 1
            self.bar.setValue(self.elapsed)
        else:
            self.timer.stop()

# ---------------------------------------------------------------------------
# 7. Attack Simulator (brute‑force time estimator)
# ---------------------------------------------------------------------------
class AttackSimulator:
    """Estimate time to crack a password with a simple brute‑force model.

    ``guesses_per_second`` can be tuned to represent attacker capabilities.
    """

    def __init__(self, guesses_per_second: int = 1_000_000_000):
        self.gps = guesses_per_second

    def estimate_seconds(self, entropy_bits: float) -> float:
        # Worst‑case attempts = 2**entropy
        attempts = 2 ** entropy_bits
        return attempts / self.gps

# ---------------------------------------------------------------------------
# 8. Dictionary Attack Resistance Analyzer
# ---------------------------------------------------------------------------
class DictionaryAttackResistanceAnalyzer:
    """Very lightweight dictionary resistance – checks against a tiny built‑in list.
    """

    COMMON_WORDS = {"password", "123456", "qwerty", "letmein", "admin"}

    @classmethod
    def is_resistant(cls, password: str) -> bool:
        lowered = password.lower()
        return not any(word in lowered for word in cls.COMMON_WORDS)

# ---------------------------------------------------------------------------
# 9. NIST Password Compliance Checker
# ---------------------------------------------------------------------------
class NISTComplianceChecker:
    """Validate a password against core NIST SP‑800‑63B recommendations.
    """

    @staticmethod
    def check(password: str) -> List[str]:
        issues = []
        if len(password) < 8:
            issues.append("Password must be at least 8 characters.")
        # NIST advises against checks for character classes; we only flag
        # common passwords.
        if PasswordBreachChecker.is_breached(password):
            issues.append("Password appears in known breach list.")
        if not DictionaryAttackResistanceAnalyzer.is_resistant(password):
            issues.append("Password contains a common dictionary word.")
        return issues

# ---------------------------------------------------------------------------
# 10. OWASP Compliance Report (summary placeholder)
# ---------------------------------------------------------------------------
class OWASPComplianceReport:
    """Generate a simple textual report summarising OWASP password guidance.
    """

    @staticmethod
    def generate(password: str) -> str:
        lines = []
        lines.append("OWASP Password Policy Compliance Report")
        lines.append("-------------------------------------")
        # Length
        lines.append(f"Length: {len(password)} characters")
        # Character variety
        categories = {
            "upper": any(c.isupper() for c in password),
            "lower": any(c.islower() for c in password),
            "digits": any(c.isdigit() for c in password),
            "symbols": any(not c.isalnum() for c in password),
        }
        lines.append("Character classes present: " + ", ".join(k for k, v in categories.items() if v))
        # Breach
        if PasswordBreachChecker.is_breached(password):
            lines.append("⚠️ Password found in breach database.")
        else:
            lines.append("✅ Not found in breach database.")
        # Dictionary
        if not DictionaryAttackResistanceAnalyzer.is_resistant(password):
            lines.append("⚠️ Contains common dictionary word.")
        else:
            lines.append("✅ No common dictionary words detected.")
        return "\n".join(lines)

# End of advanced_security.py
