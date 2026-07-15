"""
test_display.py
----------------
Tests for display/formatting helpers, including CSV export.
"""

import shutil
import tempfile
import unittest
from pathlib import Path

from weather_app.weather_parser import CurrentWeather, ForecastDay
from weather_app.weather_display import export_to_csv


class TestExportToCsv(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp())
        self.weather = CurrentWeather(
            city="London",
            country="GB",
            temperature=8.0,
            feels_like=5.0,
            condition_main="Rain",
            condition_desc="Light rain",
            humidity=87,
            wind_speed=22.0,
            wind_deg=220,
            pressure=1009,
            visibility_km=8.0,
            sunrise="07:45",
            sunset="16:30",
            updated_at="2024-01-25 10:15:00",
            units="metric",
            from_cache=False,
        )
        self.forecast = [
            ForecastDay(
                date="2024-01-25",
                day_label="Thu 25 Jan",
                temp_max=9.0,
                temp_min=6.0,
                condition_main="Rain",
                condition_desc="Light rain",
                humidity=85,
            )
        ]

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_export_creates_file(self):
        path = export_to_csv(self.weather, self.forecast, self.tmp_dir)
        self.assertTrue(path.exists())

    def test_export_contains_expected_rows(self):
        path = export_to_csv(self.weather, self.forecast, self.tmp_dir)
        content = path.read_text(encoding="utf-8")
        self.assertIn("Current", content)
        self.assertIn("Forecast", content)
        self.assertIn("London".split(",")[0], path.name)


if __name__ == "__main__":
    unittest.main()
