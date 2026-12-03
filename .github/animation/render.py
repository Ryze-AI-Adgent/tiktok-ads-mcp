"""Render the README terminal demo from the bundled synthetic CSV command."""
from pathlib import Path
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
COMMAND = ['examples/quickstart.py', 'examples/data/tiktok-events-manager-purchase.csv', 'examples/data/shop-orders-daily.csv', '--split', '2026-11-10']
WIDTH, HEIGHT = 1000, 620
PADDING = 28
COLORS = {"bg": "#121c30", "panel": "#182943", "text": "#dfeaf6", "accent": "#8aecca"}


def font(size):
    for name in ("consola.ttf", "DejaVuSansMono.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def frame(command, output):
    image = Image.new("RGB", (WIDTH, HEIGHT), COLORS["bg"])
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((14, 14, WIDTH - 14, HEIGHT - 14), radius=20, fill=COLORS["panel"])
    draw.text((PADDING, 29), "Local terminal  /  Synthetic CSV", font=font(22), fill=COLORS["accent"])
    draw.line((PADDING, 64, WIDTH - PADDING, 64), fill="#435b7c", width=2)
    y = 81
    for line in textwrap.wrap("$ python " + " ".join(command), width=94):
        draw.text((PADDING, y), line, font=font(16), fill=COLORS["accent"])
        y += 24
    y += 18
    lines = [line for item in output for line in textwrap.wrap(item, width=94)]
    for line in lines:
        draw.text((PADDING, y), line, font=font(16), fill=COLORS["text"])
        y += 22
    if y > HEIGHT - PADDING:
        raise ValueError("Selected output does not fit the preview")
    return image


def render():
    output = subprocess.run(
        [sys.executable, "-B", *COMMAND], cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout.splitlines()
    if len(output) > 16:
        output = [*output[:15], "... Remaining output in the terminal"]
    frames = [frame(COMMAND, []), frame(COMMAND, output[:1]), frame(COMMAND, output)]
    target = ROOT / "assets/features/csv-quickstart.gif"
    frames[0].save(target, save_all=True, append_images=frames[1:], duration=[1000, 550, 5400], loop=0)
    with Image.open(target) as saved:
        assert saved.n_frames == len(frames)
        saved.seek(saved.n_frames - 1)
        saved.load()


if __name__ == "__main__":
    render()
