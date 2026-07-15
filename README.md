# 🌤️ Weather Dashboard Application

**Week 6 Project — Working with External Libraries**

A command-line weather application that fetches real-time weather data and
5-day forecasts from the OpenWeatherMap API, and displays them in a clean,
color-coded terminal dashboard.

---

## 1. Project Overview

This project's goal was to practice integrating a Python application with a
third-party REST API. It covers:

- Making authenticated HTTP requests with `requests`
- Parsing and reshaping JSON responses
- Managing secrets safely with environment variables (`python-dotenv`)
- Handling network/API failures gracefully instead of crashing
- Caching responses on disk to avoid unnecessary API calls
- Structuring a multi-module Python package with automated tests

The end result is a small but complete CLI application a user can run to
check the weather for any city in the world, view a 5-day forecast, save
favorite cities, switch between °C/°F, and export results to CSV.

---

## 2. Features

- ✅ Current weather for any city worldwide
- ✅ 5-day weather forecast, summarized into daily highs/lows
- ✅ Temperature display in Celsius or Fahrenheit (toggle at runtime)
- ✅ Weather condition icons and human-readable descriptions
- ✅ Wind speed/direction, humidity, pressure, visibility, sunrise/sunset
- ✅ Favorite cities list, saved to disk between sessions
- ✅ On-disk response caching (10 minutes by default) to reduce API calls
- ✅ Friendly, specific error handling (invalid key, city not found, rate
  limits, timeouts, connection errors)
- ✅ Export current weather + forecast to a CSV file
- ✅ Interactive command-line interface with a `help` menu

---

## 3. Project Structure

```
week6-weather-dashboard/
│── weather_app/
│   ├── __init__.py
│   ├── config.py          # env vars & app settings
│   ├── weather_api.py      # API client + caching + error handling
│   ├── weather_parser.py   # JSON -> dataclasses, unit conversion
│   ├── weather_display.py  # terminal formatting + CSV export
│   └── main.py              # interactive CLI entry point
│── data/
│   ├── cache/               # cached API responses (git-ignored)
│   ├── exports/             # CSV exports (git-ignored)
│   └── favorites.json       # saved favorite cities
│── tests/
│   ├── test_api.py          # WeatherAPI tests (mocked network)
│   ├── test_parser.py       # parsing & unit conversion tests
│   └── test_display.py      # CSV export tests
│── requirements.txt
│── .env.example
│── README.md
└── .gitignore
```

### Architecture / Data Flow

```
User input (main.py)
      │
      ▼
WeatherAPI (weather_api.py)  ──▶  OpenWeatherMap REST API
      │  (checks/saves cache)
      ▼
Raw JSON
      │
      ▼
weather_parser.py  ──▶  CurrentWeather / ForecastDay dataclasses
      │
      ▼
weather_display.py  ──▶  formatted terminal output / CSV file
```

Each module has a single responsibility, which makes the code easier to
test in isolation (see the `tests/` folder) and easier to extend later
(e.g. swapping in a different weather provider only requires changes to
`weather_api.py`).

---

## 4. Setup Instructions

1. **Get an API key**
   Sign up for a free account at
   [openweathermap.org/api](https://openweathermap.org/api) and copy your
   API key. (New keys can take up to a couple of hours to activate.)

2. **Clone/download this project**, then move into its folder:
   ```bash
   cd week6-weather-dashboard
   ```

3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate      # on Windows: venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure your API key**:
   ```bash
   cp .env.example .env
   ```
   Then open `.env` and replace `your_api_key_here` with your real key.

6. **Run the app**:
   ```bash
   python -m weather_app.main
   ```

---

## 5. Usage

Once running, type a city name to look up its weather, or use one of these
commands:

| Command         | What it does                                          |
|-----------------|--------------------------------------------------------|
| `<city name>`   | Look up current weather + forecast for a city          |
| `forecast`      | Re-show the 5-day forecast for the last searched city   |
| `units`         | Toggle between Celsius and Fahrenheit                   |
| `favorites`     | List saved favorite cities                              |
| `add-favorite`  | Save the last searched city as a favorite                |
| `export`        | Export the last weather + forecast to a CSV file        |
| `refresh`       | Re-fetch data for the last city, bypassing the cache     |
| `help`          | Show the help menu                                      |
| `quit`          | Exit the application                                    |

### Sample Output

```
🌤️   WEATHER DASHBOARD
========================================
📍 Location: London, GB
🕐 Updated: 2024-01-25 10:15:00

Current Weather:
----------------------------------------
Temperature:  8.0°C (Feels like: 5.0°C)
Conditions:   Light rain 🌧️
Humidity:     87%
Wind:         22.0 km/h from SW
Pressure:     1009 hPa
Visibility:   8.0 km
Sunrise:      07:45
Sunset:       16:30

5-Day Forecast:
----------------------------------------
Thu 25 Jan:  🌧️  9.0°C / 6.0°C  (Humidity: 85%)  - Light rain
Fri 26 Jan:  ☁️   8.0°C / 4.0°C  (Humidity: 78%)  - Overcast clouds
Sat 27 Jan:  ⛅  7.0°C / 3.0°C  (Humidity: 75%)  - Scattered clouds
Sun 28 Jan:  ☀️   9.0°C / 4.0°C  (Humidity: 70%)  - Clear sky
Mon 29 Jan:  ☀️  10.0°C / 5.0°C  (Humidity: 68%)  - Clear sky
```

---

## 6. Technical Details

- **Caching**: responses are written as JSON files under `data/cache/`,
  keyed by city + unit system. A file is considered valid for
  `CACHE_DURATION` seconds (default 600 = 10 minutes); after that, the app
  fetches fresh data automatically.
- **Error handling**: `weather_api.py` maps HTTP status codes and
  `requests` exceptions to a single `WeatherAPIError`, so the rest of the
  app only needs to catch one exception type.
- **Unit conversion**: wind speed is converted from OpenWeatherMap's m/s to
  km/h (metric) for readability; temperature conversion helpers
  (`celsius_to_fahrenheit` / `fahrenheit_to_celsius`) support switching
  units without a new API call for the *current* fetch, and a `refresh`
  is triggered automatically when toggling units so forecasts reflect the
  new unit correctly.
- **Data modeling**: parsed weather data is represented with `dataclasses`
  (`CurrentWeather`, `ForecastDay`) rather than raw dictionaries, so typos
  in field names are caught early and the display layer stays simple.

---

## 7. Testing

The `tests/` folder uses Python's built-in `unittest`, with the network
layer mocked out (via `unittest.mock`) so the suite runs **without any API
key or internet access**.

Run all tests:
```bash
python -m unittest discover tests
```

Test coverage includes:
- `test_api.py` — successful fetch, cache hit/miss, 401/404 error mapping,
  missing API key, cache clearing
- `test_parser.py` — °C/°F conversion round-trips, icon lookup/fallback,
  JSON → dataclass parsing, forecast day-grouping
- `test_display.py` — CSV export creates a file with expected rows

---

## 8. What I Learned

- How to design a client module (`WeatherAPI`) that isolates all network
  and error-handling logic from the rest of the app
- Why caching matters for APIs with rate limits, and how to implement a
  simple time-based file cache
- How to keep secrets out of source control using `.env` + `.gitignore`
- How to convert nested, real-world JSON into clean Python objects
- How to write tests for code that depends on an external API, using
  mocking instead of real network calls

---

## 9. Required Libraries

| Library         | Purpose                                    |
|-----------------|---------------------------------------------|
| `requests`      | HTTP requests to the OpenWeatherMap API       |
| `python-dotenv` | Loads the API key from a local `.env` file    |
| `colorama`      | Optional colored terminal output (temperature)|

Install everything with `pip install -r requirements.txt`.
