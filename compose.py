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

    f_date = load_font(font_path, 40)
    f_weather = load_font(font_path, 28)
    f_text = load_font(font_path, 26)
    f_small = load_font(font_path, 22)
    pad = 30

    # Build every line of the panel in order: date, weather, affirmation, history
    lines = [
        (date_str, f_date, "white", 52),
        (weather, f_weather, "#ffd966", 40),
        ("", f_small, "white", 14),  # spacer
    ]
    for line in textwrap.wrap(affirmation, 60):
        lines.append((line, f_text, "white", 36))
    if history:
        lines.append(("", f_small, "white", 14))
        lines.append(("On this day", f_small, "#bbbbbb", 30))
        for event in history:
            for line in textwrap.wrap(event, 85):
                lines.append((line, f_small, "white", 30))

    # Size the panel to fit the widest line and the total height
    text_w = max(draw.textlength(t, font=f) for t, f, _, _ in lines if t)
    panel_w = int(text_w + pad * 2)
    panel_h = sum(h for _, _, _, h in lines) + pad * 2

    # Anchor the panel to the top-right corner
    x0, y0 = W - panel_w - 40, 40
    draw.rounded_rectangle((x0, y0, x0 + panel_w, y0 + panel_h),radius=18, fill=(0, 0, 0, 160))

    y = y0 + pad
    for text, font, color, h in lines:
        if text:
            draw.text((x0 + pad, y), text, font=font, fill=color)
        y += h

    Image.alpha_composite(base, overlay).convert("RGB").save(out_path, "JPEG", quality=95)
    return out_path