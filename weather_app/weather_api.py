"""
weather_api.py
--------------
Handles all communication with the OpenWeatherMap API, including:

* Building requests for current weather / 5-day forecast / city search
* Local disk caching so repeated lookups don't burn API quota
* Friendly, specific error handling for common failure modes
"""

import json
import time
from pathlib import Path
from typing import Any, Dict, Optional

import requests

from .config import Config


class WeatherAPIError(Exception):
    """Raised for errors that the caller may want to react to directly."""


class WeatherAPI:
    """Thin, well-behaved client around the OpenWeatherMap REST API."""

    def __init__(
        self,
        api_key: str = None,
        base_url: str = None,
        cache_dir: Path = None,
        cache_duration: int = None,
        units: str = None,
    ):
        self.api_key = api_key or Config.API_KEY
        self.base_url = base_url or Config.BASE_URL
        self.cache_dir = Path(cache_dir or Config.CACHE_DIR)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_duration = cache_duration or Config.CACHE_DURATION_SECONDS
        self.units = units or Config.DEFAULT_UNITS

    # ------------------------------------------------------------------
    # Caching helpers
    # ------------------------------------------------------------------
    def _cache_path(self, cache_key: str) -> Path:
        safe_key = cache_key.lower().replace(" ", "_").replace(",", "_")
        return self.cache_dir / f"{safe_key}.json"

    def _get_cached(self, cache_key: str) -> Optional[Dict[str, Any]]:
        cache_file = self._cache_path(cache_key)
        if not cache_file.exists():
            return None

        age = time.time() - cache_file.stat().st_mtime
        if age >= self.cache_duration:
            return None

        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                data["_cache_age_seconds"] = int(age)
                return data
        except (json.JSONDecodeError, OSError):
            return None

    def _save_cache(self, cache_key: str, data: Dict[str, Any]) -> None:
        cache_file = self._cache_path(cache_key)
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except OSError:
            pass  # caching is a nice-to-have, never fatal

    def clear_cache(self) -> int:
        """Delete all cached responses. Returns number of files removed."""
        count = 0
        for f in self.cache_dir.glob("*.json"):
            f.unlink(missing_ok=True)
            count += 1
        return count

    # ------------------------------------------------------------------
    # Low-level request handling
    # ------------------------------------------------------------------
    def _request(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if not self.api_key:
            raise WeatherAPIError(
                "No API key configured. Set OPENWEATHER_API_KEY in your .env file."
            )

        params = {**params, "appid": self.api_key, "units": self.units}

        try:
            response = requests.get(
                f"{self.base_url}/{endpoint}",
                params=params,
                timeout=Config.REQUEST_TIMEOUT,
            )
        except requests.exceptions.Timeout as exc:
            raise WeatherAPIError("Request timed out. Please try again.") from exc
        except requests.exceptions.ConnectionError as exc:
            raise WeatherAPIError(
                "Network connection error. Check your internet connection."
            ) from exc
        except requests.exceptions.RequestException as exc:
            raise WeatherAPIError(f"Request failed: {exc}") from exc

        if response.status_code == 200:
            return response.json()
        if response.status_code == 401:
            raise WeatherAPIError("Invalid API key. Check your .env configuration.")
        if response.status_code == 404:
            raise WeatherAPIError("City not found. Check the spelling and try again.")
        if response.status_code == 429:
            raise WeatherAPIError("API rate limit exceeded. Please wait and retry.")

        raise WeatherAPIError(
            f"API request failed with status {response.status_code}: {response.text[:200]}"
        )

    # ------------------------------------------------------------------
    # Public endpoints
    # ------------------------------------------------------------------
    def get_current_weather(
        self, city: str, country_code: str = None, use_cache: bool = True
    ) -> Dict[str, Any]:
        """Fetch current weather conditions for a city."""
        query = f"{city},{country_code}" if country_code else city
        cache_key = f"current_{query}_{self.units}"

        if use_cache:
            cached = self._get_cached(cache_key)
            if cached is not None:
                cached["_from_cache"] = True
                return cached

        data = self._request("weather", {"q": query})
        data["_from_cache"] = False
        self._save_cache(cache_key, data)
        return data

    def get_forecast(
        self, city: str, country_code: str = None, use_cache: bool = True
    ) -> Dict[str, Any]:
        """Fetch the 5-day / 3-hour forecast for a city."""
        query = f"{city},{country_code}" if country_code else city
        cache_key = f"forecast_{query}_{self.units}"

        if use_cache:
            cached = self._get_cached(cache_key)
            if cached is not None:
                cached["_from_cache"] = True
                return cached

        data = self._request("forecast", {"q": query})
        data["_from_cache"] = False
        self._save_cache(cache_key, data)
        return data

    def search_city(self, query: str, limit: int = 5) -> list:
        """
        Use OpenWeatherMap's geocoding endpoint to suggest matching
        cities for autocomplete-style search.
        """
        if not self.api_key:
            raise WeatherAPIError("No API key configured.")

        try:
            response = requests.get(
                "https://api.openweathermap.org/geo/1.0/direct",
                params={"q": query, "limit": limit, "appid": self.api_key},
                timeout=Config.REQUEST_TIMEOUT,
            )
        except requests.exceptions.RequestException as exc:
            raise WeatherAPIError(f"City search failed: {exc}") from exc

        if response.status_code != 200:
            raise WeatherAPIError(f"City search failed with status {response.status_code}")

        return response.json()
