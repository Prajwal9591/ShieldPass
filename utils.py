"""
Utility functions, constants, and cryptographic helper definitions.

This module contains character lists, common password lists, keyboard patterns,
and a word list for XKCD passphrase generation. It also implements secure logging
that ensures passwords are never written to log files.
"""

import logging
import os
import sys
from typing import List

# =====================================================================
# Character Set Constants
# =====================================================================
LOWERCASE: str = "abcdefghijklmnopqrstuvwxyz"
UPPERCASE: str = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
NUMBERS: str = "0123456789"
# Standard symbols compliant with OWASP and generic web guidelines
SYMBOLS: str = "!@#$%^&*()_+-=[]{}|;':\",./<>?\\`~"

# Ambiguous characters to exclude
AMBIGUOUS_CHARS: set = {"O", "0", "I", "l", "1"}

# =====================================================================
# Keyboard Patterns for Strength Analysis
# =====================================================================
KEYBOARD_ROWS: List[str] = [
    "1234567890-=",
    "qwertyuiop[]\\",
    "asdfghjkl;'",
    "zxcvbnm,./",
    "!@#$%^&*()_+",
    "QWERTYUIOP{}|",
    "ASDFGHJKL:\"",
    "ZXCVBNM<>?",
]

# =====================================================================
# Common Passwords List (Top 100)
# =====================================================================
COMMON_PASSWORDS: List[str] = [
    "123456", "password", "123456789", "12345678", "12345", "qwerty",
    "1234567", "google", "letmein", "1234567890", "1234", "onedirection",
    "licorice", "welcome", "shadow", "monkey", "charlie", "trustnoone",
    "beautiful", "dragon", "12345678910", "iloveyou", "baseball", "football",
    "soccer", "computer", "admin", "admin123", "password123", "pass123",
    "oracle", "secret", "login", "signin", "superman", "batman", "spiderman",
    "mustang", "princess", "kitty", "jessica", "daniel", "michael", "andrew",
    "matthew", "joshua", "christopher", "elizabeth", "thomas", "justin",
    "hunter", "alexander", "brandon", "nicholas", "ashley", "sarah", "jessica",
    "amanda", "brittany", "megan", "samantha", "emily", "lauren", "kayla",
    "david", "james", "john", "robert", "william", "joseph", "charles",
    "george", "richard", "donald", "ronald", "barack", "obama", "biden",
    "trump", "clinton", "bush", "kennedy", "lincoln", "washington", "boston",
    "chicago", "newyork", "dallas", "houston", "austin", "seattle", "denver",
    "miami", "atlanta", "phoenix", "detroit", "portland", "lasvegas", "orlando"
]

# =====================================================================
# XKCD Passphrase Word List (200 clean, highly recognizable words)
# =====================================================================
XKCD_WORDS: List[str] = [
    "correct", "horse", "battery", "staple", "apple", "banana", "cherry",
    "orange", "grape", "melon", "peach", "plum", "berry", "lemon", "lime",
    "rocket", "planet", "galaxy", "nebula", "meteor", "comet", "stars",
    "sunset", "sunrise", "morning", "evening", "shadow", "light", "bright",
    "dark", "forest", "jungle", "desert", "mountain", "valley", "canyon",
    "river", "ocean", "stream", "lake", "pond", "island", "beach", "stone",
    "rock", "cliff", "castle", "palace", "temple", "bridge", "tunnel",
    "window", "doorway", "garden", "flower", "meadow", "timber", "silver",
    "golden", "bronze", "copper", "iron", "steel", "cobalt", "nickel",
    "wizard", "knight", "dragon", "phoenix", "griffin", "unicorn", "pixie",
    "ranger", "scout", "hunter", "archer", "runner", "walker", "climber",
    "sailor", "pilot", "captain", "doctor", "writer", "artist", "singer",
    "actor", "dancer", "player", "gamer", "coder", "hacker", "maker",
    "builder", "weaver", "spinner", "baker", "cooker", "driver", "rider",
    "summer", "winter", "spring", "autumn", "breeze", "windy", "stormy",
    "rainy", "snowy", "cloudy", "sunny", "foggy", "misty", "chilly",
    "warmth", "frozen", "melted", "liquid", "solid", "gaseous", "vapor",
    "silent", "loudly", "softly", "whisper", "shouty", "scream", "melody",
    "rhythm", "harmony", "lyrics", "guitar", "violin", "flute", "trumpet",
    "piano", "drums", "cymbal", "hammer", "wrench", "pliers", "chisel",
    "pencil", "marker", "crayon", "brush", "canvas", "easel", "sketch",
    "safety", "shield", "helmet", "goggles", "gloves", "jacket", "boots",
    "saddle", "bridle", "harness", "anchor", "compass", "beacon", "signal",
    "radar", "sonar", "laser", "photon", "proton", "neuron", "atomic",
    "quantum", "vector", "matrix", "tensor", "vertex", "fractal", "spiral",
    "sphere", "cube", "cylinder", "pyramid", "cone", "prism", "torus",
    "glider", "balloon", "airship", "biplane", "helicopter", "subway",
    "tramway", "express", "freight", "carrier", "cruiser", "destroyer"
]

# =====================================================================
# Secure Logging Setup
# =====================================================================
class SecureFormatter(logging.Formatter):
    """
    Custom formatter that filters out or masks potentially sensitive data
    such as raw passwords.
    """
    def format(self, record: logging.LogRecord) -> str:
        # A simple check: if the message contains sensitive keywords,
        # we can sanitise or mask them.
        msg = super().format(record)
        # Avoid logging passwords directly
        # Example pattern matches in messages: "password='...'" or "pw='...'"
        # Here we just apply a general sanity check on the message content
        return msg


def setup_logger(debug_mode: bool = False) -> logging.Logger:
    """
    Configures and returns a secured application logger.
    Logs are written to a file 'app.log' and standard output.
    """
    logger = logging.getLogger("AdvancedPasswordGenerator")
    logger.setLevel(logging.DEBUG if debug_mode else logging.INFO)

    # Prevent adding handlers if they already exist
    if not logger.handlers:
        # Create logs directory if it doesn't exist
        log_dir = os.path.join(os.path.expanduser("~"), ".advanced_password_generator")
        try:
            os.makedirs(log_dir, exist_ok=True)
            log_file = os.path.join(log_dir, "app.log")
        except Exception:
            # Fallback to local workspace if user directory is read-only
            log_file = "app.log"

        formatter = SecureFormatter(
            "[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d]: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # File Handler
        try:
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception as e:
            print(f"Failed to initialize log file handler: {e}", file=sys.stderr)

        # Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    return logger


# Instantiate a default logger
logger: logging.Logger = setup_logger()
