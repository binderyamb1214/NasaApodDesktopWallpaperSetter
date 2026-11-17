# NASA APOD Wallpaper Setter

Automatically sets NASA's Astronomy Picture of the Day (APOD) as your Windows desktop wallpaper. Includes Tkinter GUI for browsing past pictures and choosing how the image is displayed, including a Span option for multi-monitor setups.
> **Windows only.** The wallpaper functions use Windows system calls and the registry.
This project is based on [ShikharSahu's NasaApodDesktopWallpaperSetter](https://github.com/ShikharSahu/NasaApodDesktopWallpaperSetter). The original code, README, and license are kept, with updates for the new NASA API and added features.
## Features

- Sets the daily APOD image as your desktop wallpaper, from the command line or a scheduled task.
- A GUI ('apod_gui.py') to load the latest picture or a recent date, preview it and read its title and explanation.
- Wallpaper styles: **Fill**, **Fit**, **Stretch**, **Center**, and **Span (all monitors)**.
- Span creates an image sized to your combined desktop, so one picture runs across all monitors.
- Saves downloaded images to 'Pictures\APOD' and skips files you already have.

## Requirements
- Windows 10 or 11
- Python 3.8 or newer, added to PATH during installation
- Internet access'
- A NASA API key (free, see below)

## Installation

1. Clone the repository:

   ```
   git clone https://github.com/binderyamb1214/NasaApodDesktopWallpaperSetter.git
   cd NasaApodDesktopWallpaperSetter
   ```
2. Install the required packages

   ```
   python -m pip install -r requirements.txt
   ```

   Or install them directly:

   ```
   python -m pip install requests pillow

## Get a NASA API key

The bundled 'DEMO_KEY' is limited to 30 requests per hour. For regular use, get your own free key:

1. Go to https://api.nasa.gov and enter your name and email.
2. Copy the key from the email.
3. Set it as an environment variable in cmd:
   ```
   setx NASA_API_KEY "your_key_here"
   ```
4. Close and reopen cmd so the change takes effect.

If 'NASA_API_KEY' isn't set, the script falls back to 'DEMO_KEY'.

## Usage

### GUI

```
python apod_gui.py
```

- The window opens with the latest picture.
- To view an older picture, type a date as 'YYYY-MM-DD'and click "Load". Only the most recent 100 entries can be searched by date.
- Choose a style from the dropdown, then click  **Set as wallpaper**.

### Command line

```
python apod_wallpaper_setter.py
```

This downloads today's picture and sets it as your wallpaper.

### Automatic updates with Task Scheduler

1. Open **Task Scheduler** and click **Create Basic Talk**.
2. Give it a name, such as "NASA APOD Wallpaper", and choose **Daily**.
3. Pick a time when your PC is usually on and unlocked.
4. For **Program/script**, enter the full path to your Python, for example, `C:\Users\YOUR_NAME\anaconda3\python.exe`
5. For **Add arguments**, enter `apod_wallpaper_setter.py`.
6. For **Start in**, enter the project folder, for example `C:\Users\YOUR_NAME\NasaApodDesktopWallpaperSetter`.
7. Finish, then right-click the task and choose **Run** to test it.

## Project files

| File | Purpose |
| --- | --- |
| `apod_gui.py` | Tkinter GUI |
| `wallpaper.py` | Wallpaper styles, registry settings, and Span image creation |
| `apod_wallpaper_setter.py` | Command-line script for the daily wallpaper |
| `requirements.txt` | Python packages |

Saved images are stored in `C:\Users\YOUR_NAME\Pictures\APOD`.

## Notes
- Span uses the combined size of all monitors. If your screens have different resolutions or scaling, the crop may not line up perfectly. Setting the same scale in Windows Display settings helps.
- IF the wallpaper doesn't change, try selecting a different style and setting it again.
- NASA is moving APOD to a new API endpoint, and the legacy API will be archived on December 1, 2026. This project uses the new endpoint.

## Screenshots
<img width="1917" height="1078" alt="image" src="https://github.com/user-attachments/assets/67fdbb5c-b038-4b05-8a50-60bb76ef151c" />
<img width="1917" height="1075" alt="image" src="https://github.com/user-attachments/assets/23eec0dc-3dbb-46ba-8819-48734a11edea" />



## Credits

- Original project: [ShikharSahu](https://github.com/ShikharSahu/NasaApodDesktopWallpaperSetter)
- Images and data: [NASA APOD](https://apod.nasa.gov/apod/)

## License

Copyright 2021 Shikhar Sahu

Licensed under the Apache License, Version 2.0. See the [LICENSE](LICENSE) file for details.
