import os
import re
import html
import requests

APOD_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"
SAVE_DIR = os.path.join(os.path.expanduser("~"), "Pictures", "APOD")

def fetch_entry(date_str=None):
    """Latest entry, or the entry for date_str (YYYY-MM-DD) from the newest 100."""
    if date_str is None:
        r = requests.get(APOD_URL, params={"per_page": 1}, timeout=20)
        r.raise_for_status()
        items = r.json()
        if not items:
            raise RuntimeError("NASA returned no entries.")
        return items[0]

    r = requests.get(APOD_URL, params={"per_page": 100}, timeout=20)
    r.raise_for_status()
    for item in r.json():
        if item.get("date") == date_str:
            return item
    raise RuntimeError(f"No entry for {date_str} in the newest 100 entries.")

def find_image_url(item):
    """Return the first link in the entry that ends in an image extension."""
    found = []

    def walk(value):
        if isinstance(value, dict):
            for v in value.values():
                walk(v)
        elif isinstance(value, list):
            for v in value:
                walk(v)
        elif isinstance(value, str):
            if value.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png")):
                found.append(value)

    walk(item)
    if not found:
        raise RuntimeError("No image link found in this entry.")
    return found[0]


def download_image(url, date):
    os.makedirs(SAVE_DIR, exist_ok=True)
    ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
    path = os.path.join(SAVE_DIR, f"apod_{date}{ext}")
    if not os.path.exists(path):
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        with open(path, "wb") as f:
            f.write(r.content)
    return path


def clean_text(raw):
    """Strip HTML tags and entities from NASA text."""
    text = re.sub(r"<[^>]+>", "", raw or "")
    return html.unescape(text).strip()