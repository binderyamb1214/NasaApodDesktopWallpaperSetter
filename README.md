# NASA APOD Daily Wallpaper

Turns NASA's Astronomy Picture of the Day into a daily Windows wallpaper. The picture is combined with the date, your local weather, a daily affirmation, and "On this day" events from history.

> **Windows only.** Wallpaper setting and Task Scheduler use Windows-specific features.

Based on [ShikharSahu's NasaApodDesktopWallpaperSetter](https://github.com/ShikharSahu/NasaApodDesktopWallpaperSetter). See the License section for details.

## Features

- Downloads the latest NASA APOD picture (new API endpoint)
- Shows the date and current weather in the top-right corner
- Shows an affirmation and "On this day" events in one panel
- Detects your city automatically from your internet connection
- Sets the wallpaper with a fit style (Fill, Fit, Stretch, Center, or Span)
- Runs automatically at login or on a daily schedule with Task Scheduler
- Deletes generated wallpapers older than 7 days
- Includes a GUI (`apod_gui.py`) for browsing past dates

## Requirements

- Windows 10 or 11
- Python 3.8 or newer, added to PATH during installation
- Internet access
- A NASA API key (free, see below)

## Installation

1. Clone the repository:

   ```
   git clone https://github.com/YOUR_USERNAME/NasaApodDesktopWallpaperSetter.git
   cd NasaApodDesktopWallpaperSetter
   ```

2. Install the required packages:

   ```
   python -m pip install -r requirements.txt
   ```

## Get a NASA API key

The bundled `DEMO_KEY` allows only 30 requests per hour. For regular use, get your own free key:

1. Go to https://api.nasa.gov and enter your name and email.
2. Copy the key from the email.
3. Set it as an environment variable in cmd:

   ```
   setx NASA_API_KEY "your_key_here"
   ```

4. Close and reopen cmd so the change takes effect.

If `NASA_API_KEY` isn't set, the script falls back to `DEMO_KEY`.

## Configuration

Settings live in `config.json`:

```json
{
  "city": "Seoul",
  "lat": 37.57,
  "lon": 126.98,
  "font": "C:\\Windows\\Fonts\\malgun.ttf",
  "history_count": 3,
  "style": "Fill",
  "auto_location": true
}
```

| Setting | Meaning |
| --- | --- |
| `city`, `lat`, `lon` | Fallback location, used if automatic detection fails or is turned off |
| `font` | Font file for the text. Malgun Gothic supports Korean and English. |
| `history_count` | Number of "On this day" events to show |
| `style` | Wallpaper style used by the GUI (`Fill`, `Fit`, `Stretch`, `Center`, `Span (all monitors)`) |
| `auto_location` | `true` to detect your city from your IP address, `false` to use the fallback |

## Usage

### Daily wallpaper

```
python main.py
```

This runs the whole pipeline once and sets the result as your wallpaper. Details are written to `apod.log`.

### Double-click shortcut

Use `run_apod.bat` (create it as shown below) and right-click it to send a shortcut to your desktop.

```bat
@echo off
cd /d "C:\Users\YOUR_NAME\NasaApodDesktopWallpaperSetter"
"C:\Users\YOUR_NAME\anaconda3\python.exe" main.py
```

### GUI

```
python apod_gui.py
```

- The window opens with the latest picture.
- Type a date as `YYYY-MM-DD` and click **Load** to view a past picture. Only the newest 100 entries can be searched by date.
- Choose a style and click **Set as wallpaper**.

### Run automatically with Task Scheduler

1. Open **Task Scheduler** and click **Create Task**.
2. **General:** name it "NASA APOD auto Wallpaper."
3. **Triggers:** click **New**, choose **At log on** (and optionally **Daily** for a fixed time too).
4. **Actions:** click **New** and set:
   - **Program/script:** the full path to your `python.exe`
   - **Add arguments:** `main.py`
   - **Start in:** `C:\Users\YOUR_NAME\NasaApodDesktopWallpaperSetter`
5. Optional: on the **Triggers** tab, set **Delay task for** to 30 seconds so your internet connection is ready.

If the task fails, open the **History** tab for the error. You can enable history from the **Action** menu with **Enable All Tasks History**.

## Project files

| File | Purpose |
| --- | --- |
| `main.py` | Runs the full pipeline (used by Task Scheduler) |
| `nasa_api.py` | Gets the NASA picture and downloads it |
| `daily_info.py` | Weather, location detection, affirmation, and "On this day" events |
| `compose.py` | Draws the text panel onto the picture with Pillow |
| `wallpaper.py` | Sets the wallpaper and its style through Windows |
| `apod_gui.py` | Tkinter GUI for browsing and setting past pictures |
| `config.json` | Settings |
| `requirements.txt` | Python packages |

Saved files are stored in `C:\Users\YOUR_NAME\Pictures\APOD`.

## Troubleshooting

- **Wallpaper doesn't change:** check `apod.log`. Also make sure Windows is set to **Picture** (not **Slideshow**) under Settings > Personalization > Background.
- **Task Scheduler error 203 or "directory name is invalid":** set **Start in** to the project folder with no quotes or trailing backslash, or use `run_apod.bat` as the action.
- **Wrong city:** set `"auto_location": false` and change `city`, `lat`, and `lon`.
- **Weather unavailable:** check your internet connection. The rest of the wallpaper still works.

## Credits

- Original project: [ShikharSahu](https://github.com/ShikharSahu/NasaApodDesktopWallpaperSetter)
- Images and data: [NASA APOD](https://apod.nasa.gov/apod/)
- Weather: [Open-Meteo](https://open-meteo.com/)
- Location: [ipapi.co](https://ipapi.co/)
- "On this day" events: [Wikipedia](https://en.wikipedia.org/)

## License

Copyright 2021 Shikhar Sahu

Licensed under the Apache License, Version 2.0. See the [LICENSE](LICENSE) file for details.
