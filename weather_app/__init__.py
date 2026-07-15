"""
Weather Dashboard Application
==============================

A command-line weather application that fetches real-time weather data
and forecasts from the OpenWeatherMap API.

Modules:
    config          -- application configuration & environment loading
    weather_api     -- API client with caching and error handling
    weather_parser  -- turns raw JSON into clean, usable data
    weather_display -- formats and prints data to the terminal
    main            -- interactive CLI entry point
"""

__version__ = "1.0.0"
__author__ = "Week 6 Student Project"
