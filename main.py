import os
import json
import ctypes
import logging
import datetime

from nasa_api import fetch_entry, find_image_url, download_image, SAVE_DIR
from daily_info import get_weather, get_affirmation, on_this_day
from compose import compose_wallpaper
from wallpaper import set_wallpaper, enable_dpi_awareness
from daily_info import get_weather, get_affirmation, on_this_day, detect_location

BASE = os.path.dirname(os.path.abspath(__file__))
DEFAULTS = {
    "city": "Seoul",
    "lat": 37.57,
    "lon": 126.98,
    "font": r"C:\Windows\Fonts\malgun.ttf",
    "history_count": 3,
    "style": "Fill",
}


def load_config():
    cfg = dict(DEFAULTS)
    path = os.path.join(BASE, "config.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            cfg.update(json.load(f))
    return cfg


def screen_size():
    u = ctypes.windll.user32
    return u.GetSystemMetrics(0), u.GetSystemMetrics(1)

def cleanup_old_wallpapers(days=7):
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days)
    for name in os.listdir(SAVE_DIR):
        if not (name.startswith("wallpaper_") and name.endswith(".jpg")):
            continue
        path = os.path.join(SAVE_DIR, name)
        modified = datetime.datetime.fromtimestamp(os.path.getmtime(path))
        if modified < cutoff:
            try:
                os.remove(path)
                logging.getLogger("main").info("Deleted old wallpaper: %s", name)
            except OSError:
                logging.getLogger("main").exception("Could not delete %s", name)

def main():
    logging.basicConfig(
        filename=os.path.join(BASE, "apod.log"),
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    log = logging.getLogger("main")
    enable_dpi_awareness()
    cfg = load_config()

    today = datetime.date.today()
    date_str = today.isoformat()

    try:
        item = fetch_entry()
        photo = download_image(find_image_url(item), item["date"])
        log.info("Picture: %s", item.get("title"))

        loc = detect_location() if cfg.get("auto_location", True) else None
        if loc:
            city, lat, lon = loc
        else:
            city, lat, lon = cfg["city"], cfg["lat"], cfg["lon"]
        weather = f"{city}: {get_weather(lat, lon)}"
        affirmation = get_affirmation(date_str)
        history = on_this_day(cfg["history_count"])

        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out = os.path.join(SAVE_DIR, f"wallpaper_{stamp}.jpg")
        compose_wallpaper(
            photo, out, screen_size(),
            date_str=f"{date_str} ({today:%a})",
            weather=weather,
            affirmation=affirmation,
            history=history,
            font_path=cfg["font"],
        )

        # The image is already full-screen, so use Fill (not Span)
        set_wallpaper(out, "Fill")
        cleanup_old_wallpapers()
        log.info("Wallpaper set: %s", out)
        print("Wallpaper updated.")
    except Exception:
        log.exception("Wallpaper update failed")
        print("Failed. See apod.log.")


if __name__ == "__main__":
    main()