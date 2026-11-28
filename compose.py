import textwrap
from PIL import Image, ImageDraw, ImageFont

def load_font(path, size):
    for candidate in (path, "arial.ttf"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)  # Pillow 10.1+


def cover_crop(img, width, height):
    """Scale and center-crop so the image fills the screen without distortion."""
    scale = max(width / img.width, height / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (img.width - width) // 2
    top = (img.height - height) // 2
    return img.crop((left, top, left + width, top + height))


def compose_wallpaper(src_path, out_path, size, date_str, weather,affirmation, history, font_path):
    W, H = size
    with Image.open(src_path) as src:
        base = cover_crop(src.convert("RGBA"), W, H)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    f_big = load_font(font_path, 40)
    f_med = load_font(font_path, 26)
    f_small = load_font(font_path, 22)
    pad = 40

    # Top band: date on the left, weather on the right
    top_h = 110
    draw.rectangle((0, 0, W, top_h), fill=(0, 0, 0, 150))
    draw.text((pad, 20), date_str, font=f_big, fill="white")
    w = draw.textlength(weather, font=f_med)
    draw.text((W - pad - w, 40), weather, font=f_med, fill="white")

    # Bottom band: affirmation, then "On this day"
    items = [(line, f_med, "white") for line in textwrap.wrap(affirmation, 60)]
    if history:
        items.append(("On this day", f_small, "#bbbbbb"))
        for event in history:
            for line in textwrap.wrap(event, 85):
                items.append((line, f_small, "white"))

    line_h = lambda font: font.size + 10
    band_h = 30 + sum(line_h(font) for _, font, _ in items)
    band_top = H - band_h
    draw.rectangle((0, band_top, W, H), fill=(0, 0, 0, 150))

    y = band_top + 15
    for text, font, color in items:
        draw.text((pad, y), text, font=font, fill=color)
        y += line_h(font)

    Image.alpha_composite(base, overlay).convert("RGB").save(out_path, "JPEG", quality=95)
    return out_path