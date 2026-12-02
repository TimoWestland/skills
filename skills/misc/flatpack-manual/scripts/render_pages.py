"""Render a PDF back to page images for review.

Usage: python render_pages.py <in.pdf> <outdir> [--sheet]
Writes page-01.png ... and, with --sheet, contact sheets of 8 pages (sheet-1.jpg ...).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pypdfium2
from PIL import Image


def render(pdf: Path, outdir: Path, width: int = 1000) -> list[Path]:
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    doc = pypdfium2.PdfDocument(str(pdf))
    paths = []
    for index, page in enumerate(doc, start=1):
        scale = width / page.get_width()
        path = outdir / f"page-{index:02d}.png"
        page.render(scale=scale).to_pil().save(path)
        paths.append(path)
    return paths


def contact_sheet(images: list[Path], out: Path, cols: int = 4) -> Path:
    tiles = [Image.open(p).convert("RGB") for p in images]
    cell_w = 500
    cell_h = max(round(t.height * cell_w / t.width) for t in tiles)
    rows = -(-len(tiles) // cols)
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (200, 200, 200))
    for i, tile in enumerate(tiles):
        tile = tile.resize((cell_w - 6, round(tile.height * (cell_w - 6) / tile.width)))
        sheet.paste(tile, ((i % cols) * cell_w + 3, (i // cols) * cell_h + 3))
    sheet.save(out, "JPEG", quality=80)
    return Path(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdf", type=Path)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--sheet", action="store_true")
    args = parser.parse_args()
    pages = render(args.pdf, args.outdir)
    print(f"{len(pages)} pages in {args.outdir}")
    if args.sheet:
        for n, start in enumerate(range(0, len(pages), 8), start=1):
            print(contact_sheet(pages[start:start + 8], args.outdir / f"sheet-{n}.jpg"))


if __name__ == "__main__":
    main()
