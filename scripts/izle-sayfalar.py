"""Contact sheets for the blind watch (npm run izle): frames in order, each under its time.

  uv run --no-sync python scripts/izle-sayfalar.py <frames dir> <out dir> <seconds between frames> <cols> <rows> [<start>]

Pillow comes from the project's environment (pyproject.toml; `uv sync` once). Frame n (from 0) of the sorted PNGs is at
<start> + n × <seconds between frames> (start 0 unless given: a stretch cut from the middle of a video). The project's
ffmpeg has no drawtext (no freetype), so the stamps are drawn here. Prints the number of frames and of sheets.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LABEL = 46
PAD = 8


def stamp(seconds: float) -> str:
    minutes, rest = divmod(round(seconds, 1), 60)
    return f"{int(minutes):02d}:{rest:04.1f}"


def main() -> None:
    frames_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    interval, cols, rows = float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    start = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
    frames = sorted(frames_dir.glob("*.png"))
    if not frames:
        sys.exit(f"{frames_dir}: no frames")
    width, height = Image.open(frames[0]).size
    font = ImageFont.load_default(size=36)
    per_sheet = cols * rows
    out_dir.mkdir(parents=True, exist_ok=True)
    sheets = 0
    for first in range(0, len(frames), per_sheet):
        sheet = Image.new("RGB", (PAD + cols * (width + PAD), PAD + rows * (LABEL + height + PAD)), "black")
        draw = ImageDraw.Draw(sheet)
        for i, frame in enumerate(frames[first : first + per_sheet]):
            x = PAD + (i % cols) * (width + PAD)
            y = PAD + (i // cols) * (LABEL + height + PAD)
            draw.text((x + 6, y + 4), stamp(start + (first + i) * interval), fill="white", font=font)
            with Image.open(frame) as image:
                sheet.paste(image.convert("RGB"), (x, y + LABEL))
        sheets += 1
        sheet.save(out_dir / f"sayfa-{sheets:02d}.png")
    print(len(frames), sheets)


if __name__ == "__main__":
    main()
