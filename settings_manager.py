"""
Configuration and settings manager.

Loads and saves user preferences to a local JSON configuration file safely.
"""

import json
import os
from typing import Any, Dict
from utils import logger


class SettingsManager:
    """Manages application settings and user preferences stored in a JSON file."""

    DEFAULT_SETTINGS: Dict[str, Any] = {
        "theme": "dark",
        "default_length": 16,
        "include_uppercase": True,
        "include_lowercase": True,
        "include_numbers": True,
        "include_symbols": True,
        "custom_symbols": "!@#$%^&*()_+-=[]{}|;':\",./<>?\\`~",
        "exclude_ambiguous": True,
        "exclude_characters": "",
        "prevent_repeats": False,
        "prevent_sequences": True,
        "require_all_groups": True,
        "clipboard_timeout": 30,  # in seconds (10, 30, 60)
        "passphrase_words": 4,
        "passphrase_include_numbers": False,
        "passphrase_include_symbols": False,
        "passphrase_separator": "-",
        "stats_total_generated": 0,
        "stats_average_entropy": 0.0,
    }

    def __init__(self) -> None:
        self.config_dir = os.path.join(
            os.path.expanduser("~"), ".advanced_password_generator"
        )
        self.config_file = os.path.join(self.config_dir, "settings.json")
        self.settings: Dict[str, Any] = self.DEFAULT_SETTINGS.copy()
        self.load_settings()

    def load_settings(self) -> None:
        """Loads settings from JSON. If the file does not exist, uses default settings."""
        if not os.path.exists(self.config_file):
            logger.info("Configuration file not found. Creating default settings.")
            self.save_settings()
            return

        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                # Merge defaults with loaded to ensure new fields are populated
                for key, val in self.DEFAULT_SETTINGS.items():
                    if key not in loaded:
                        loaded[key] = val
                self.settings = loaded
            logger.info(f"Settings loaded successfully from {self.config_file}")
        except Exception as e:
            logger.error(f"Error loading settings from {self.config_file}: {e}")
            self.settings = self.DEFAULT_SETTINGS.copy()

    def save_settings(self) -> None:
        """Saves current settings dict to JSON configuration file."""
        try:
            os.makedirs(self.config_dir, exist_ok=True)
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4)
            logger.debug("Settings saved successfully.")
        except Exception as e:
            logger.error(f"Error saving settings to {self.config_file}: {e}")

    def get(self, key: str) -> Any:
        """Retrieves a setting value, falling back to default if not found."""
        return self.settings.get(key, self.DEFAULT_SETTINGS.get(key))

    def set(self, key: str, value: Any) -> None:
        """Sets a setting value and saves the configuration."""
        if key in self.DEFAULT_SETTINGS or key.startswith("stats_"):
            self.settings[key] = value
            self.save_settings()
        else:
            logger.warning(f"Attempted to set unrecognized setting key: {key}")

    def reset_to_defaults(self) -> None:
        """Resets all settings back to default configurations."""
        self.settings = self.DEFAULT_SETTINGS.copy()
        self.save_settings()
        logger.info("Settings reset to defaults.")
