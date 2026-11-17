import os
import ctypes
import requests

APOD_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"
SAVE_DIR = os.path.join(os.path.expanduser("~"), "Pictures", "APOD")
os.makedirs(SAVE_DIR, exist_ok=True)


def get_latest_apod():
    r = requests.get(APOD_URL, params={"per_page": 1}, timeout=20)
    r.raise_for_status()
    items = r.json()
    if not items:
        raise RuntimeError("NASA returned an empty list.")
    return items[0]


def find_image_url(item):
    """Search the entry for a link ending in an image extension."""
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
    # Prefer the first match, which is usually the main image
    return found[0]


def set_wallpaper(path):
    SPI_SETDESKWALLPAPER = 20
    SPIF_UPDATEINIFILE = 0x01
    SPIF_SENDCHANGE = 0x02
    ok = ctypes.windll.user32.SystemParametersInfoW(
        SPI_SETDESKWALLPAPER, 0, path, SPIF_UPDATEINIFILE | SPIF_SENDCHANGE
    )
    if not ok:
        raise OSError("Could not set wallpaper")


def main():
    item = get_latest_apod()
    print("Title:", item.get("title"))

    url = find_image_url(item)
    print("Image URL:", url)

    img = requests.get(url, timeout=60)
    img.raise_for_status()

    ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
    path = os.path.join(SAVE_DIR, f"apod_{item.get('date', 'latest')}{ext}")
    with open(path, "wb") as f:
        f.write(img.content)

    set_wallpaper(path)
    print("Wallpaper set.")


if __name__ == "__main__":
    main()