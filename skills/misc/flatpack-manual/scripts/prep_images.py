"""Prepare generated illustrations for the page: pure-white paper, cropped border, JPEG.

Usage: python prep_images.py <src.png>... --out <dir>
Never changes the drawing itself: only whitening, crop, resize and format conversion.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageChops


def prep(src: Path, dst: Path, width: int = 1600, pad: int = 24, white: int = 245) -> Path:
    img = Image.open(src)
    if img.mode in ("RGBA", "LA", "P"):  # transparent background becomes white paper
        img = img.convert("RGBA")
        base = Image.new("RGBA", img.size, (255, 255, 255, 255))
        img = Image.alpha_composite(base, img)
    img = img.convert("RGB")
    # paper tone (bright, any tint) becomes pure white; the drawing stays as drawn
    paper = img.convert("L").point(lambda v: 255 if v >= white - 7 else 0)
    img.paste((255, 255, 255), mask=paper)
    bbox = ImageChops.invert(img.convert("L")).getbbox()
    if bbox:
        drawing = img.crop(bbox)
        img = Image.new("RGB", (drawing.width + 2 * pad, drawing.height + 2 * pad), (255, 255, 255))
        img.paste(drawing, (pad, pad))
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst, "JPEG", quality=85)
    return dst


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("src", nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    for src in args.src:
        print(prep(src, args.out / f"{src.stem}.jpg"))


if __name__ == "__main__":
    main()
