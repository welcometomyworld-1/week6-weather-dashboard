"""
config.py
---------
Centralised configuration for the Weather Dashboard.

Loads sensitive values (like the API key) from environment variables
using python-dotenv, so secrets never get hard-coded or committed to
version control.
"""

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()  # reads a local .env file, if present
except ImportError:
    # python-dotenv is optional at import time -- the app still works
    # if the API key is exported directly in the shell environment.
    pass


class Config:
    """Holds all configuration values used across the app."""

    # --- API settings -----------------------------------------------
    API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
    BASE_URL = os.getenv(
        "OPENWEATHER_BASE_URL", "https://api.openweathermap.org/data/2.5"
    )
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "10"))

    # --- Caching -------------------------------------------------------
    CACHE_DIR = Path(os.getenv("CACHE_DIR", "data/cache"))
    CACHE_DURATION_SECONDS = int(os.getenv("CACHE_DURATION", "600"))  # 10 min

    # --- Display defaults -----------------------------------------------
    DEFAULT_UNITS = os.getenv("DEFAULT_UNITS", "metric")  # metric | imperial
    FAVORITES_FILE = Path(os.getenv("FAVORITES_FILE", "data/favorites.json"))
    EXPORT_DIR = Path(os.getenv("EXPORT_DIR", "data/exports"))

    @classmethod
    def ensure_directories(cls):
        """Create all directories the app depends on."""
        cls.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cls.FAVORITES_FILE.parent.mkdir(parents=True, exist_ok=True)
        cls.EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def has_valid_api_key(cls) -> bool:
        return bool(cls.API_KEY) and cls.API_KEY != "your_api_key_here"
