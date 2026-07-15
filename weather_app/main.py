"""
main.py
-------
Interactive command-line interface for the Weather Dashboard.
Run with:  python -m weather_app.main
"""

import json
import sys
from pathlib import Path

from .config import Config
from .weather_api import WeatherAPI, WeatherAPIError
from .weather_parser import parse_current_weather, parse_forecast, convert_temp
from .weather_display import (
    print_header,
    print_current_weather,
    print_forecast,
    print_menu_prompt,
    print_help,
    export_to_csv,
)


class FavoritesManager:
    """Loads/saves a small JSON list of favorite cities."""

    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def load(self):
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

    def add(self, city: str):
        favorites = self.load()
        if city.lower() not in [c.lower() for c in favorites]:
            favorites.append(city)
            self.path.write_text(json.dumps(favorites, indent=2), encoding="utf-8")
            return True
        return False


class WeatherDashboardApp:
    """Owns application state for one interactive session."""

    def __init__(self):
        Config.ensure_directories()
        self.api = WeatherAPI()
        self.favorites = FavoritesManager(Config.FAVORITES_FILE)
        self.units = Config.DEFAULT_UNITS
        self.last_city = None
        self.last_weather = None
        self.last_forecast = None

    # ------------------------------------------------------------------
    def lookup_city(self, city: str, use_cache: bool = True):
        try:
            raw_current = self.api.get_current_weather(city, use_cache=use_cache)
            raw_current["_units"] = self.units
            weather = parse_current_weather(raw_current)

            raw_forecast = self.api.get_forecast(city, use_cache=use_cache)
            forecast = parse_forecast(raw_forecast)

            self.last_city = city
            self.last_weather = weather
            self.last_forecast = forecast

            print_header(weather.city, weather.country)
            print_current_weather(weather)
            print_forecast(forecast, self.units)

        except WeatherAPIError as exc:
            print(f"⚠️  {exc}")

    def toggle_units(self):
        new_units = "imperial" if self.units == "metric" else "metric"
        print(f"Switched units: {self.units} -> {new_units}")
        self.units = new_units
        self.api.units = new_units
        if self.last_city:
            self.lookup_city(self.last_city, use_cache=False)

    def show_favorites(self):
        favorites = self.favorites.load()
        if not favorites:
            print("No favorite cities saved yet. Use 'add-favorite' after a search.")
            return
        print("⭐ Favorite Cities:")
        for city in favorites:
            print(f"   - {city}")

    def add_favorite(self):
        if not self.last_city:
            print("Search for a city first, then use 'add-favorite'.")
            return
        added = self.favorites.add(self.last_city)
        if added:
            print(f"Added '{self.last_city}' to favorites.")
        else:
            print(f"'{self.last_city}' is already in your favorites.")

    def export_last(self):
        if not self.last_weather or not self.last_forecast:
            print("No data to export yet. Search for a city first.")
            return
        path = export_to_csv(self.last_weather, self.last_forecast, Config.EXPORT_DIR)
        print(f"Exported to {path}")

    # ------------------------------------------------------------------
    def run(self):
        print("Welcome to the Weather Dashboard! Type 'help' for commands.")
        if not Config.has_valid_api_key():
            print(
                "\n⚠️  No API key found. Copy .env.example to .env and add your "
                "OpenWeatherMap API key before searching for cities.\n"
            )

        print_menu_prompt()

        while True:
            try:
                command = input("\n> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break

            if not command:
                continue

            lowered = command.lower()

            if lowered in ("quit", "exit", "q"):
                print("Goodbye!")
                break
            elif lowered == "help":
                print_help()
            elif lowered == "forecast":
                if self.last_forecast:
                    print_forecast(self.last_forecast, self.units)
                else:
                    print("Search for a city first.")
            elif lowered == "units":
                self.toggle_units()
            elif lowered == "favorites":
                self.show_favorites()
            elif lowered == "add-favorite":
                self.add_favorite()
            elif lowered == "export":
                self.export_last()
            elif lowered == "refresh":
                if self.last_city:
                    self.lookup_city(self.last_city, use_cache=False)
                else:
                    print("Search for a city first.")
            else:
                self.lookup_city(command)


def main():
    app = WeatherDashboardApp()
    app.run()


if __name__ == "__main__":
    sys.exit(main() or 0)
