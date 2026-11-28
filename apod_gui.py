import os
import re
import html
import ctypes
import datetime
import threading
import requests
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from wallpaper import set_wallpaper, STYLES, enable_dpi_awareness

APOD_URL = "https://science.nasa.gov/wp-json/wp/v2/apod-basic"
SAVE_DIR = os.path.join(os.path.expanduser("~"), "Pictures", "APOD")
os.makedirs(SAVE_DIR, exist_ok=True)


# ---------- NASA data ----------

def fetch_entry(date_str=None):
    """Return the latest entry, or the one matching date_str (YYYY-MM-DD)."""
    if date_str is None:
        r = requests.get(APOD_URL, params={"per_page": 1}, timeout=20)
        r.raise_for_status()
        items = r.json()
        if not items:
            raise RuntimeError("NASA returned no entries.")
        return items[0]

    # Only the newest 100 entries are searched; older dates may not be found.
    r = requests.get(APOD_URL, params={"per_page": 100}, timeout=20)
    r.raise_for_status()
    for item in r.json():
        if item.get("date") == date_str:
            return item
    raise RuntimeError(f"No entry for {date_str} in the most recent 100 entries.")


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


def clean_text(raw):
    """Remove HTML tags from the explanation text."""
    text = re.sub(r"<[^>]+>", "", raw or "")
    return html.unescape(text).strip()


def download_image(url, date):
    ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
    path = os.path.join(SAVE_DIR, f"apod_{date}{ext}")
    if not os.path.exists(path):  # skip the download if we already have it
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        with open(path, "wb") as f:
            f.write(r.content)
    return path

# ---------- GUI ----------

class ApodApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NASA APOD Wallpaper Setter")
        self.root.geometry("680x720")
        self.current_path = None
        self.preview = None  # keep a reference so the image isn't garbage-collected

        # Date row
        top = tk.Frame(root, padx=10, pady=10)
        top.pack(fill="x")
        tk.Label(top, text="Date (YYYY-MM-DD, blank = latest):").pack(side="left")
        self.date_entry = tk.Entry(top, width=14)
        self.date_entry.pack(side="left", padx=6)
        self.load_button = tk.Button(top, text="Load", command=self.load)
        self.load_button.pack(side="left")
        self.latest_button = tk.Button(top, text="Latest", command=self.load_latest)
        self.latest_button.pack(side="left", padx=6)

        # Preview
        self.image_label = tk.Label(root, text="No picture loaded", bg="#111", fg="#ccc",
                                    width=80, height=20)
        self.image_label.pack(padx=10, pady=5)

        # Title and explanation
        self.title_label = tk.Label(root, text="", font=("Segoe UI", 13, "bold"),
                                    wraplength=640, justify="left")
        self.title_label.pack(padx=10, anchor="w")

        self.text = tk.Text(root, height=10, wrap="word", font=("Segoe UI", 10))
        self.text.pack(fill="both", expand=True, padx=10, pady=5)
        self.text.config(state="disabled")

        # Bottom row
        bottom = tk.Frame(root, padx=10, pady=10)
        bottom.pack(fill="x")
        self.set_button = tk.Button(bottom, text="Set as wallpaper",
                                    command=self.set_wallpaper_clicked, state="disabled")
        self.style_var = tk.StringVar(value="Fill")
        tk.OptionMenu(bottom, self.style_var, *STYLES.keys()).pack(side="left", padx=6)
        self.set_button.pack(side="left")
        self.status = tk.Label(bottom, text="Ready", anchor="w")
        self.status.pack(side="left", padx=10)

        self.load_latest()

    def set_status(self, msg):
        self.status.config(text=msg)
        self.root.update_idletasks()

    def load_latest(self):
        self.date_entry.delete(0, "end")
        self.load()

    def load(self):
        date_str = self.date_entry.get().strip() or None
        if date_str:
            try:
                datetime.datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Invalid date", "Please use the format YYYY-MM-DD.")
                return

        self.set_busy(True)
        self.set_status("Loading from NASA...")
        threading.Thread(target=self._load_worker, args=(date_str,), daemon=True).start()

    def _load_worker(self, date_str):
        """Runs in a background thread. Never touch widgets here; use root.after."""
        try:
            item = fetch_entry(date_str)
            path = None
            if item.get("media_type") == "image":
                url = find_image_url(item)
                self.root.after(0, self.set_status, "Downloading image...")
                path = download_image(url, item["date"])
            self.root.after(0, self._load_done, item, path)
        except Exception as e:
            self.root.after(0, self._load_failed, e)

    def _load_done(self, item, path):
        self.set_busy(False)
        self.show_info(item)
        if path is None:
            self.image_label.config(image="", text="This entry is a video. No image to set.")
            self.preview = None
            self.current_path = None
            self.set_status("Video entry, nothing to set")
            return
        try:
            self.show_preview(path)
        except Exception as e:
            self._load_failed(e)
            return
        self.current_path = path
        self.set_button.config(state="normal")
        self.set_status(f"Loaded {item['date']}")

    def _load_failed(self, e):
        self.set_busy(False)
        self.set_status("Error")
        messagebox.showerror("Error", str(e))

    def set_busy(self, busy):
        """Disable the controls while a load is in progress so loads can't overlap."""
        state = "disabled" if busy else "normal"
        self.load_button.config(state=state)
        self.latest_button.config(state=state)
        if busy:
            self.set_button.config(state="disabled")

    def show_preview(self, path):
        img = Image.open(path)
        img.thumbnail((640, 360))
        self.preview = ImageTk.PhotoImage(img)
        self.image_label.config(image=self.preview, text="", width=0, height=0)

    def show_info(self, item):
        self.title_label.config(text=item.get("title", ""))
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", clean_text(item.get("explanation", "")))
        self.text.config(state="disabled")

    def set_wallpaper_clicked(self):
        if not self.current_path:
            return
        try:
            set_wallpaper(self.current_path, self.style_var.get())
            self.set_status(f"Wallpaper updated ({self.style_var.get()})")
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    enable_dpi_awareness()
    root = tk.Tk()
    ApodApp(root)
    root.mainloop()