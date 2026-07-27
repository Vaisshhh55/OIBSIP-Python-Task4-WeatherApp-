# Professional Weather App

A polished Python weather application built with Tkinter and the OpenWeatherMap API. It provides a clean, modern interface for checking current weather conditions, recent searches, temperature conversion, and quick copy-to-clipboard summaries.

## Features

- Modern Tkinter-based graphical interface
- City-based weather lookup
- Current temperature, feels-like temperature, humidity, wind, pressure, visibility, sunset/sunrise, and country
- Weather icon display
- Search history and recent cities
- Temperature toggle between Celsius and Fahrenheit
- Copy weather summary to clipboard
- Dark mode and light mode
- Press Enter to search
- Live clock and date display
- Friendly, user-friendly error handling

## Installation

1. Clone or download the project folder.
2. Open a terminal in the project directory.
3. Install the required packages:

```bash
pip install -r requirements.txt
```

## API Setup

This project uses the OpenWeatherMap API. The API key is already configured in the project as:

```python
API_KEY = "8051bb7b9f378dcef44f7cc800f49dbc"
```

If you wish to use your own key, update the value in [weather_app/config.py](weather_app/config.py).

## Folder Structure

```text
weather_app/
├── app.py
├── weather_api.py
├── utils.py
├── config.py
├── requirements.txt
├── README.md
└── assets/
```

## Usage

Run the application with:

```bash
python app.py
```

## Screenshots

Add screenshots of the app here once you run it locally.

## Future Enhancements

- Add hourly and daily forecasts
- Add location-based weather using GPS
- Store search history in a local JSON file
- Improve animations and icons

## Bonus Features

- Weather alerts
- Multi-language support
- Background weather themes based on conditions
