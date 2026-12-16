"""The WhatsApp share image for an advisory: a 1080x1350 PNG drawn with Pillow.

Our web fonts are split by script, so each line is drawn in runs: Devanagari and Gujarati
characters in their font, everything else in the Latin font. Pillow shapes each run with Raqm.
"""

import hashlib
import io
import re
from functools import lru_cache

from django.conf import settings
from django.utils.translation import gettext
from PIL import Image, ImageDraw, ImageFont

W, H, PAD = 1080, 1350, 72
NAVY, CREAM, MUSTARD, TEAL = "#071a3d", "#fff9ef", "#ffc83d", "#087f74"

# weight: (latin, devanagari, gujarati)
_FONTS = {
    "bold": (
        "hind-latin-600.woff2",
        "hind-devanagari-600.woff2",
        "hindvadodara-gujarati-600.woff2",
    ),
    "regular": (
        "hind-latin-400.woff2",
        "hind-devanagari-400.woff2",
        "hindvadodara-gujarati-400.woff2",
    ),
}
_RUNS = re.compile(r"[ऀ-ॿ‌‍]+|[઀-૿‌‍]+|[^ऀ-ॿ઀-૿]+")


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()[:24]


@lru_cache(maxsize=64)
def _font(name: str, size: int):
    return ImageFont.truetype(str(settings.BASE_DIR / "static" / "fonts" / name), size)


def _runs(text: str, weight: str, size: int):
    latin, devanagari, gujarati = _FONTS[weight]
    for run in _RUNS.findall(text):
        name = latin
        if "ऀ" <= run[0] <= "ॿ":
            name = devanagari
        elif "઀" <= run[0] <= "૿":
            name = gujarati
        yield run, _font(name, size)


def _width(text: str, weight: str, size: int) -> float:
    return sum(font.getlength(run) for run, font in _runs(text, weight, size))


def _wrap(text: str, weight: str, size: int, width: int) -> list[str]:
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and _width(candidate, weight, size) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    return [*lines, current] if current else lines


def _line(draw, x: float, baseline: float, text: str, weight: str, size: int, fill: str):
    for run, font in _runs(text, weight, size):
        draw.text((x, baseline), run, font=font, fill=fill, anchor="ls")
        x += font.getlength(run)


def _layout(title: str, summary: str, steps: list[str], scale: float):
    """Lines to draw as (x, baseline, text, weight, size, colour), and the last baseline."""
    out, y = [], 190
    title_size, body_size = int(58 * scale), int(35 * scale)
    for line in _wrap(title, "bold", title_size, W - 2 * PAD):
        y += int(title_size * 1.32)
        out.append((PAD, y, line, "bold", title_size, NAVY))
    y += 18
    for line in _wrap(summary, "regular", body_size, W - 2 * PAD):
        y += int(body_size * 1.5)
        out.append((PAD, y, line, "regular", body_size, "#4a5873"))
    y += 46 + int(body_size * 1.4)
    out.append((PAD, y, gettext("What to do"), "bold", body_size, TEAL))
    for number, step in enumerate(steps, 1):
        y += 16
        for i, line in enumerate(_wrap(step, "regular", body_size, W - 2 * PAD - 56)):
            y += int(body_size * 1.46)
            if i == 0:
                out.append((PAD, y, f"{number}.", "bold", body_size, TEAL))
            out.append((PAD + 56, y, line, "regular", body_size, NAVY))
    return out, y


def render_png(title: str, summary: str, steps: list[str]) -> bytes:
    footer_top = H - 190
    for scale in (1.0, 0.9, 0.8, 0.7):
        lines, bottom = _layout(title, summary, steps, scale)
        if bottom < footer_top - 30:
            break
    lines = [line for line in lines if line[1] < footer_top - 20]

    image = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 150), fill=NAVY)
    draw.rectangle((0, 150, W, 164), fill=MUSTARD)
    heading = f"{settings.PROGRAMME_SHORT} · {gettext('Cyber safety advisory')}"
    _line(draw, PAD, 98, heading, "bold", 40, "#ffffff")
    for x, baseline, text, weight, size, fill in lines:
        _line(draw, x, baseline, text, weight, size, fill)
    draw.rectangle((0, footer_top, W, H), fill=NAVY)
    _line(draw, PAD, footer_top + 82, "1930  ·  cybercrime.gov.in", "bold", 48, MUSTARD)
    _line(draw, PAD, footer_top + 142, settings.SITE_DOMAIN, "regular", 32, "#d3e1f7")

    buffer = io.BytesIO()
    image.save(buffer, "PNG", optimize=True)
    return buffer.getvalue()
