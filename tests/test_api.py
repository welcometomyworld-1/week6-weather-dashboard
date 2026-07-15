"""
test_api.py
-----------
Tests for the WeatherAPI client. Uses unittest.mock so no real network
calls or API key are required to run the test suite.
"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from weather_app.weather_api import WeatherAPI, WeatherAPIError


FAKE_CURRENT_RESPONSE = {
    "name": "London",
    "sys": {"country": "GB", "sunrise": 1700000000, "sunset": 1700030000},
    "main": {"temp": 8.0, "feels_like": 5.0, "humidity": 87, "pressure": 1009},
    "weather": [{"main": "Rain", "description": "light rain"}],
    "wind": {"speed": 6.1, "deg": 220},
    "visibility": 8000,
    "timezone": 0,
}


class TestWeatherAPI(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp())
        self.api = WeatherAPI(
            api_key="fake_key",
            base_url="https://example-api.test",
            cache_dir=self.tmp_dir,
            cache_duration=600,
        )

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    @patch("weather_app.weather_api.requests.get")
    def test_get_current_weather_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = FAKE_CURRENT_RESPONSE
        mock_get.return_value = mock_response

        data = self.api.get_current_weather("London")
        self.assertEqual(data["name"], "London")
        self.assertFalse(data["_from_cache"])
        mock_get.assert_called_once()

    @patch("weather_app.weather_api.requests.get")
    def test_get_current_weather_uses_cache(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = FAKE_CURRENT_RESPONSE
        mock_get.return_value = mock_response

        self.api.get_current_weather("London")   # populates cache
        data = self.api.get_current_weather("London")  # should hit cache

        self.assertTrue(data["_from_cache"])
        mock_get.assert_called_once()  # only the first call hit the network

    @patch("weather_app.weather_api.requests.get")
    def test_invalid_api_key_raises(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_get.return_value = mock_response

        with self.assertRaises(WeatherAPIError):
            self.api.get_current_weather("London")

    @patch("weather_app.weather_api.requests.get")
    def test_city_not_found_raises(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        with self.assertRaises(WeatherAPIError):
            self.api.get_current_weather("Nowhereville")

    def test_missing_api_key_raises_before_request(self):
        api = WeatherAPI(api_key="", cache_dir=self.tmp_dir)
        with self.assertRaises(WeatherAPIError):
            api.get_current_weather("London")

    def test_clear_cache(self):
        cache_file = self.tmp_dir / "current_london_metric.json"
        cache_file.write_text(json.dumps(FAKE_CURRENT_RESPONSE))
        removed = self.api.clear_cache()
        self.assertEqual(removed, 1)
        self.assertFalse(cache_file.exists())


if __name__ == "__main__":
    unittest.main()
