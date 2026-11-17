import os
import ctypes
import winreg
from PIL import Image

# name: (WallpaperStyle, TileWallpaper)
STYLES = {
    "Fill": (10, 0),
    "Fit": (6, 0),
    "Stretch": (2, 0),
    "Center": (0, 0),
    "Span (all monitors)": (22, 0),
}

SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79


def enable_dpi_awareness():
    """Make Windows report real pixel sizes, so the Span crop is exact."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def virtual_screen_size():
    """Width and height of all monitors combined."""
    u = ctypes.windll.user32
    return u.GetSystemMetrics(SM_CXVIRTUALSCREEN), u.GetSystemMetrics(SM_CYVIRTUALSCREEN)


def cover_crop(img, width, height):
    """Scale and center-crop so the image fills width x height with no distortion."""
    scale = max(width / img.width, height / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (img.width - width) // 2
    top = (img.height - height) // 2
    return img.crop((left, top, left + width, top + height))


def make_span_image(src_path):
    """Create a copy of the picture sized to the whole desktop, across all monitors."""
    width, height = virtual_screen_size()
    base, _ = os.path.splitext(src_path)
    out_path = f"{base}_span.jpg"
    with Image.open(src_path) as img:
        cover_crop(img.convert("RGB"), width, height).save(out_path, "JPEG", quality=95)
    return out_path


def write_registry_style(style, tile):
    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Desktop",
        0, winreg.KEY_SET_VALUE)
    winreg.SetValueEx(key, "WallpaperStyle", 0, winreg.REG_SZ, str(style))
    winreg.SetValueEx(key, "TileWallpaper", 0, winreg.REG_SZ, str(tile))
    winreg.CloseKey(key)


def set_wallpaper(path, style_name="Fill"):
    style, tile = STYLES[style_name]
    if style_name.startswith("Span"):
        path = make_span_image(path)  # Windows places this across all monitors
    write_registry_style(style, tile)

    SPI_SETDESKWALLPAPER = 20
    SPIF_UPDATEINIFILE = 0x01
    SPIF_SENDCHANGE = 0x02
    ok = ctypes.windll.user32.SystemParametersInfoW(
        SPI_SETDESKWALLPAPER, 0, path, SPIF_UPDATEINIFILE | SPIF_SENDCHANGE
    )
    if not ok:
        raise OSError("Could not set wallpaper.")