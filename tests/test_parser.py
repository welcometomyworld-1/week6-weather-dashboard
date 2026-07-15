"""
test_parser.py
---------------
Tests for JSON parsing and unit-conversion helpers.
"""

import unittest

from weather_app.weather_parser import (
    celsius_to_fahrenheit,
    fahrenheit_to_celsius,
    convert_temp,
    get_icon,
    parse_current_weather,
    parse_forecast,
)


FAKE_CURRENT_RESPONSE = {
    "name": "London",
    "sys": {"country": "GB", "sunrise": 1700000000, "sunset": 1700030000},
    "main": {"temp": 8.0, "feels_like": 5.0, "humidity": 87, "pressure": 1009},
    "weather": [{"main": "Rain", "description": "light rain"}],
    "wind": {"speed": 6.1, "deg": 220},
    "visibility": 8000,
    "timezone": 0,
    "_units": "metric",
    "_from_cache": False,
}

FAKE_FORECAST_RESPONSE = {
    "list": [
        {
            "dt_txt": "2024-01-25 09:00:00",
            "main": {"temp": 9.0, "humidity": 80},
            "weather": [{"main": "Clouds", "description": "few clouds"}],
        },
        {
            "dt_txt": "2024-01-25 15:00:00",
            "main": {"temp": 11.0, "humidity": 70},
            "weather": [{"main": "Clouds", "description": "scattered clouds"}],
        },
        {
            "dt_txt": "2024-01-26 09:00:00",
            "main": {"temp": 5.0, "humidity": 90},
            "weather": [{"main": "Rain", "description": "light rain"}],
        },
    ]
}


class TestUnitConversion(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        self.assertAlmostEqual(celsius_to_fahrenheit(0), 32)
        self.assertAlmostEqual(celsius_to_fahrenheit(100), 212)

    def test_fahrenheit_to_celsius(self):
        self.assertAlmostEqual(fahrenheit_to_celsius(32), 0)
        self.assertAlmostEqual(fahrenheit_to_celsius(212), 100)

    def test_convert_temp_same_unit(self):
        self.assertEqual(convert_temp(20, "metric", "metric"), 20)

    def test_convert_temp_round_trip(self):
        original = 23.4
        converted = convert_temp(original, "metric", "imperial")
        back = convert_temp(converted, "imperial", "metric")
        self.assertAlmostEqual(original, back, places=5)


class TestIcons(unittest.TestCase):
    def test_known_condition(self):
        self.assertEqual(get_icon("Rain"), "🌧️")

    def test_unknown_condition_has_fallback(self):
        self.assertEqual(get_icon("Unknown"), "🌡️")


class TestParsing(unittest.TestCase):
    def test_parse_current_weather(self):
        weather = parse_current_weather(FAKE_CURRENT_RESPONSE)
        self.assertEqual(weather.city, "London")
        self.assertEqual(weather.country, "GB")
        self.assertEqual(weather.temperature, 8.0)
        self.assertEqual(weather.condition_main, "Rain")
        self.assertEqual(weather.condition_desc, "Light rain")
        self.assertEqual(weather.humidity, 87)

    def test_wind_direction_property(self):
        weather = parse_current_weather(FAKE_CURRENT_RESPONSE)
        self.assertIn(weather.wind_direction, [
            "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
            "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
        ])

    def test_parse_forecast_groups_by_day(self):
        forecast = parse_forecast(FAKE_FORECAST_RESPONSE)
        self.assertEqual(len(forecast), 2)  # two distinct dates
        day1 = forecast[0]
        self.assertEqual(day1.date, "2024-01-25")
        self.assertEqual(day1.temp_max, 11.0)
        self.assertEqual(day1.temp_min, 9.0)


if __name__ == "__main__":
    unittest.main()
