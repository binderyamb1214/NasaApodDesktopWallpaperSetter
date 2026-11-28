import logging
import random
import datetime
import requests

log = logging.getLogger(__name__)
HEADERS = {"User-Agent": "NasaApodWallpaperSetter/1.0 (learning project)"}

WEATHER_CODES = {
    0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Fog", 51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain", 71: "Light snow",
    73: "Snow", 75: "Heavy snow", 80: "Showers", 95: "Thunderstorm",
}

AFFIRMATIONS = [
    "Small steps still move you forward.",
    "You are allowed to take your time.",
    "Today, you only need to do your best.",
    "Progress counts, even when it is slow.",
    "Rest is part of the work.",
    "You have handled hard days before.",
    "Curiosity is a strength. Use it today.",
    "Be patient with yourself.",
    "Each night, the stars remind us the sky is large.",
    "You are closer than you were yesterday.",
]


def get_weather(lat, lon):
    try:
        r = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,weather_code",
                "timezone": "auto",
            },
            timeout=10,
        )
        r.raise_for_status()
        cur = r.json()["current"]
        desc = WEATHER_CODES.get(cur["weather_code"], "Unknown")
        return f"{round(cur['temperature_2m'])}°C, {desc}"
    except Exception:
        log.exception("Weather lookup failed")
        return "Weather unavailable"


def get_affirmation(date_str):
    """Same affirmation all day, because the date is the random seed."""
    return random.Random(date_str).choice(AFFIRMATIONS)


def on_this_day(count=3):
    today = datetime.date.today()
    url = (
        "https://en.wikipedia.org/api/rest_v1/feed/onthisday/events/"
        f"{today.month:02d}/{today.day:02d}"
    )
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        r.raise_for_status()
        events = r.json()["events"][:count]
        return [f"{e['year']}: {e['text']}" for e in events]
    except Exception:
        log.exception("On this day lookup failed")
        return []

def detect_location():
    """Return (city, lat, lon) based on the internet connection, or None."""
    try:
        r = requests.get("https://ipapi.co/json/", headers=HEADERS, timeout=10)
        r.raise_for_status()
        d = r.json()
        return d["city"], d["latitude"], d["longitude"]
    except Exception:
        log.exception("Location lookup failed")
        return None