"""Regenerates the images in static/assets/img from the brand repo and the real app clips.

Usage:
    python tools/build_assets.py --brand ../good-habits-brand --clips ../good-habits-marketing/tools/ad-video/clips --ffmpeg <path to ffmpeg>
"""

import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "static" / "assets" / "img"
STATIC = ROOT / "static"

CREAM = (247, 243, 234)
INK = (32, 35, 31)
LEAF = (71, 122, 90)
MINT_LIGHT = (221, 238, 226)
APRICOT_LIGHT = (250, 222, 205)
LILAC_LIGHT = (232, 228, 238)

MASCOTS = ["pelime", "goti", "lunel", "solei", "nubi", "nopi"]

SCREENS = {
    "es": [
        ("home", "es_reminder.mp4", 1.0),
        ("notification", "es_reminder.mp4", 23.6),
        ("editor", "es_create.mp4", 4.0),
        ("done", "es_remscreen.mp4", 4.5),
    ],
    "en": [
        ("home", "en_create.mp4", 30.0),
        ("notification", "en_reminder.mp4", 21.5),
        ("editor", "en_create.mp4", 4.0),
    ],
}

TAGLINES = {
    "es": ("Pequeños pasos, cada día", "Recordatorios lindos que sí llegan"),
    "en": ("Small steps, every day", "Cute reminders that actually show up"),
}

FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
FONT_SEMIBOLD = "C:/Windows/Fonts/seguisb.ttf"


def trimmed(path: Path) -> Image.Image:
    image = Image.open(path).convert("RGBA")
    return image.crop(image.getbbox())


def fit(image: Image.Image, size: int) -> Image.Image:
    copy = image.copy()
    copy.thumbnail((size, size), Image.LANCZOS)
    return copy


def build_mascots(brand: Path) -> None:
    out = IMG / "mascots"
    out.mkdir(parents=True, exist_ok=True)
    for name in MASCOTS:
        fit(trimmed(brand / "assets" / "mascots" / f"{name}.png"), 400).save(out / f"{name}.webp", quality=90)


def build_icons(brand: Path) -> None:
    pelime = trimmed(brand / "assets" / "mascots" / "pelime.png")
    fit(pelime, 160).save(IMG / "pelime-mark.webp", quality=92)
    fit(pelime, 160).save(IMG / "pelime-mark.png")

    icon = Image.open(brand / "assets" / "logo" / "icon-512.png").convert("RGB")
    icon.resize((180, 180), Image.LANCZOS).save(STATIC / "apple-touch-icon.png")
    icon.resize((192, 192), Image.LANCZOS).save(IMG / "icon-192.png")
    icon.save(IMG / "icon-512.png")
    icon.save(STATIC / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

    favicon = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    mark = fit(pelime, 60)
    favicon.paste(mark, ((64 - mark.width) // 2, (64 - mark.height) // 2), mark)
    favicon.resize((32, 32), Image.LANCZOS).save(IMG / "favicon-32.png")


def build_screens(clips: Path, ffmpeg: str) -> None:
    out = IMG / "screens"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        for lang, shots in SCREENS.items():
            for name, clip, second in shots:
                frame = Path(temp) / f"{lang}-{name}.png"
                subprocess.run(
                    [ffmpeg, "-v", "error", "-ss", str(second), "-i", str(clips / clip), "-frames:v", "1", str(frame), "-y"],
                    check=True,
                )
                image = Image.open(frame).convert("RGB")
                image.thumbnail((540, 1200), Image.LANCZOS)
                image.save(out / f"{lang}-{name}.webp", quality=86)


def build_og(brand: Path) -> None:
    for lang, (tagline, promise) in TAGLINES.items():
        canvas = Image.new("RGB", (1200, 630), CREAM)
        draw = ImageDraw.Draw(canvas)
        draw.ellipse((820, -180, 1320, 320), fill=MINT_LIGHT)
        draw.ellipse((-140, 430, 220, 790), fill=APRICOT_LIGHT)
        draw.ellipse((960, 470, 1200, 710), fill=LILAC_LIGHT)

        pelime = fit(trimmed(brand / "assets" / "mascots" / "pelime.png"), 96)
        canvas.paste(pelime, (80, 72), pelime)
        draw.text((196, 96), "Good Habits", font=ImageFont.truetype(FONT_BOLD, 44), fill=LEAF)
        draw.text((80, 214), tagline, font=ImageFont.truetype(FONT_BOLD, 64), fill=INK)
        draw.text((80, 308), promise, font=ImageFont.truetype(FONT_SEMIBOLD, 34), fill=(80, 84, 78))

        x = 80
        for name in MASCOTS:
            mascot = fit(trimmed(brand / "assets" / "mascots" / f"{name}.png"), 150)
            canvas.paste(mascot, (x + (150 - mascot.width) // 2, 560 - mascot.height), mascot)
            x += 168
        canvas.save(IMG / f"og-{lang}.png", optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--brand", type=Path, required=True)
    parser.add_argument("--clips", type=Path, required=True)
    parser.add_argument("--ffmpeg", required=True)
    args = parser.parse_args()

    IMG.mkdir(parents=True, exist_ok=True)
    build_mascots(args.brand)
    build_icons(args.brand)
    build_screens(args.clips, args.ffmpeg)
    build_og(args.brand)


if __name__ == "__main__":
    main()
