"""
weather_display.py
-------------------
Everything related to *presenting* weather data in the terminal:
banners, tables, colour-coding, and CSV export.
"""

import csv
from pathlib import Path
from typing import List

from .weather_parser import CurrentWeather, ForecastDay

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    _HAS_COLOR = True
except ImportError:
    _HAS_COLOR = False

    class _NoColor:
        def __getattr__(self, _):
            return ""

    Fore = Style = _NoColor()


UNIT_SYMBOL = {"metric": "°C", "imperial": "°F"}
WIND_SYMBOL = {"metric": "km/h", "imperial": "mph"}


def _temp_color(temp_c_equivalent: float) -> str:
    """Pick a colour based on how hot/cold it feels (rough banding)."""
    if not _HAS_COLOR:
        return ""
    if temp_c_equivalent <= 0:
        return Fore.CYAN
    if temp_c_equivalent <= 10:
        return Fore.BLUE
    if temp_c_equivalent <= 20:
        return Fore.GREEN
    if temp_c_equivalent <= 30:
        return Fore.YELLOW
    return Fore.RED


def print_header(city: str, country: str):
    print()
    print("🌤️   WEATHER DASHBOARD")
    print("=" * 40)
    print(f"📍 Location: {city}, {country}")


def print_current_weather(weather: CurrentWeather):
    unit = UNIT_SYMBOL[weather.units]
    wind_unit = WIND_SYMBOL[weather.units]
    color = _temp_color(weather.temperature if weather.units == "metric"
                         else (weather.temperature - 32) * 5 / 9)
    reset = Style.RESET_ALL if _HAS_COLOR else ""

    cache_note = " (cached)" if weather.from_cache else ""
    print(f"🕐 Updated: {weather.updated_at}{cache_note}")
    print()
    print("Current Weather:")
    print("-" * 40)
    print(f"Temperature:  {color}{weather.temperature}{unit}{reset} "
          f"(Feels like: {weather.feels_like}{unit})")
    print(f"Conditions:   {weather.condition_desc} {weather.icon}")
    print(f"Humidity:     {weather.humidity}%")
    print(f"Wind:         {weather.wind_speed} {wind_unit} from {weather.wind_direction}")
    print(f"Pressure:     {weather.pressure} hPa")
    print(f"Visibility:   {weather.visibility_km} km")
    print(f"Sunrise:      {weather.sunrise}")
    print(f"Sunset:       {weather.sunset}")
    print()


def print_forecast(days: List[ForecastDay], units: str):
    unit = UNIT_SYMBOL[units]
    print("5-Day Forecast:")
    print("-" * 40)
    for day in days:
        print(
            f"{day.day_label:>10}:  {day.icon}  "
            f"{day.temp_max}{unit} / {day.temp_min}{unit}  "
            f"(Humidity: {day.humidity}%)  - {day.condition_desc}"
        )
    print()


def print_menu_prompt():
    print("Commands: [city name] search | 'forecast' | 'units' | 'favorites' |")
    print("          'add-favorite' | 'export' | 'refresh' | 'help' | 'quit'")


def print_help():
    print()
    print("HELP - Available Commands")
    print("-" * 40)
    print("  <city name>     Look up weather for a city, e.g. 'Tokyo'")
    print("  forecast        Show the 5-day forecast for the last city")
    print("  units           Toggle between Celsius and Fahrenheit")
    print("  favorites       List your saved favorite cities")
    print("  add-favorite    Save the last searched city as a favorite")
    print("  export          Export the last weather data to CSV")
    print("  refresh         Re-fetch data, bypassing the cache")
    print("  help            Show this help message")
    print("  quit            Exit the application")
    print()


def export_to_csv(
    weather: CurrentWeather, forecast: List[ForecastDay], export_dir: Path
) -> Path:
    """Write current weather + forecast to a CSV file, return its path."""
    export_dir.mkdir(parents=True, exist_ok=True)
    filename = export_dir / f"{weather.city}_{weather.updated_at.replace(':', '-').replace(' ', '_')}.csv"

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Type", "Date/Label", "Temp", "Temp Min/Max", "Condition", "Humidity"])
        writer.writerow([
            "Current", weather.updated_at, weather.temperature, "-",
            weather.condition_desc, weather.humidity,
        ])
        for day in forecast:
            writer.writerow([
                "Forecast", day.day_label, "-",
                f"{day.temp_max}/{day.temp_min}", day.condition_desc, day.humidity,
            ])

    return filename
