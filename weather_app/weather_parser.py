"""
weather_parser.py
------------------
Converts raw OpenWeatherMap JSON into clean, easy-to-use Python objects,
and provides unit conversion / date formatting helpers.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from typing import Dict, List


# Maps OpenWeatherMap's "main" condition group to a simple emoji icon.
CONDITION_ICONS = {
    "Clear": "☀️",
    "Clouds": "☁️",
    "Rain": "🌧️",
    "Drizzle": "🌦️",
    "Thunderstorm": "⛈️",
    "Snow": "❄️",
    "Mist": "🌫️",
    "Fog": "🌫️",
    "Haze": "🌫️",
    "Smoke": "🌫️",
    "Dust": "🌪️",
    "Sand": "🌪️",
    "Ash": "🌋",
    "Squall": "💨",
    "Tornado": "🌪️",
}


def get_icon(condition_main: str) -> str:
    return CONDITION_ICONS.get(condition_main, "🌡️")


def celsius_to_fahrenheit(celsius: float) -> float:
    return (celsius * 9 / 5) + 32


def fahrenheit_to_celsius(fahrenheit: float) -> float:
    return (fahrenheit - 32) * 5 / 9


def convert_temp(value: float, from_unit: str, to_unit: str) -> float:
    """Convert a temperature between 'metric' (C) and 'imperial' (F)."""
    if from_unit == to_unit:
        return value
    if from_unit == "metric" and to_unit == "imperial":
        return celsius_to_fahrenheit(value)
    if from_unit == "imperial" and to_unit == "metric":
        return fahrenheit_to_celsius(value)
    raise ValueError(f"Unknown unit conversion: {from_unit} -> {to_unit}")


def format_timestamp(unix_ts: int, tz_offset_seconds: int = 0, fmt: str = "%H:%M") -> str:
    """Format a UTC unix timestamp using a location's timezone offset."""
    dt = datetime.fromtimestamp(unix_ts + tz_offset_seconds, tz=timezone.utc)
    return dt.strftime(fmt)


@dataclass
class CurrentWeather:
    city: str
    country: str
    temperature: float
    feels_like: float
    condition_main: str
    condition_desc: str
    humidity: int
    wind_speed: float
    wind_deg: int
    pressure: int
    visibility_km: float
    sunrise: str
    sunset: str
    updated_at: str
    units: str
    from_cache: bool = False

    @property
    def icon(self) -> str:
        return get_icon(self.condition_main)

    @property
    def wind_direction(self) -> str:
        dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
        idx = round(self.wind_deg / 22.5) % 16
        return dirs[idx]


@dataclass
class ForecastDay:
    date: str
    day_label: str
    temp_max: float
    temp_min: float
    condition_main: str
    condition_desc: str
    humidity: int

    @property
    def icon(self) -> str:
        return get_icon(self.condition_main)


def parse_current_weather(data: Dict) -> CurrentWeather:
    """Turn a raw /weather API response into a CurrentWeather object."""
    units = "imperial" if data.get("_units") == "imperial" else "metric"
    wind_speed = data["wind"]["speed"]
    # OpenWeatherMap returns m/s for metric; convert to km/h for readability
    if units == "metric":
        wind_speed = round(wind_speed * 3.6, 1)

    tz_offset = data.get("timezone", 0)

    return CurrentWeather(
        city=data["name"],
        country=data["sys"].get("country", ""),
        temperature=round(data["main"]["temp"], 1),
        feels_like=round(data["main"]["feels_like"], 1),
        condition_main=data["weather"][0]["main"],
        condition_desc=data["weather"][0]["description"].capitalize(),
        humidity=data["main"]["humidity"],
        wind_speed=wind_speed,
        wind_deg=data["wind"].get("deg", 0),
        pressure=data["main"]["pressure"],
        visibility_km=round(data.get("visibility", 0) / 1000, 1),
        sunrise=format_timestamp(data["sys"]["sunrise"], tz_offset),
        sunset=format_timestamp(data["sys"]["sunset"], tz_offset),
        updated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        units=units,
        from_cache=data.get("_from_cache", False),
    )


def parse_forecast(data: Dict) -> List[ForecastDay]:
    """
    Collapse OpenWeatherMap's 3-hour forecast entries into one
    summary row per calendar day (min/max temp, most common condition).
    """
    daily: Dict[str, Dict] = {}

    for entry in data.get("list", []):
        date_str = entry["dt_txt"].split(" ")[0]
        temp = entry["main"]["temp"]
        condition = entry["weather"][0]["main"]
        desc = entry["weather"][0]["description"].capitalize()
        humidity = entry["main"]["humidity"]

        if date_str not in daily:
            daily[date_str] = {
                "temps": [],
                "conditions": [],
                "descs": [],
                "humidities": [],
            }
        daily[date_str]["temps"].append(temp)
        daily[date_str]["conditions"].append(condition)
        daily[date_str]["descs"].append(desc)
        daily[date_str]["humidities"].append(humidity)

    results = []
    for date_str, values in sorted(daily.items())[:5]:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        most_common_condition = max(set(values["conditions"]), key=values["conditions"].count)
        most_common_desc = max(set(values["descs"]), key=values["descs"].count)

        results.append(
            ForecastDay(
                date=date_str,
                day_label=dt.strftime("%a %d %b"),
                temp_max=round(max(values["temps"]), 1),
                temp_min=round(min(values["temps"]), 1),
                condition_main=most_common_condition,
                condition_desc=most_common_desc,
                humidity=round(sum(values["humidities"]) / len(values["humidities"])),
            )
        )

    return results
