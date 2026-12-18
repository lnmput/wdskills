#!/usr/bin/env python3
"""Combine multiple raw illustrations + 100% detail crops into a single QC JPEG."""
import argparse
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


TILE_W = 656  # 320 left + 8 gap + 320 right + 8 margins
TILE_H = 604  # 568 image + 36 label
PANEL_W = 320
PANEL_H = 568


def build_tile(path: Path, font: ImageFont.ImageFont) -> Image.Image:
    with Image.open(path) as raw:
        im = ImageOps.exif_transpose(raw).convert("RGB")
    w, h = im.size

    # Left panel: full image scaled to fit 320x568
    left = ImageOps.contain(im, (PANEL_W, PANEL_H), method=Image.Resampling.LANCZOS)
    left_box = Image.new("RGB", (PANEL_W, PANEL_H), (36, 38, 35))
    left_box.paste(left, ((PANEL_W - left.width) // 2, (PANEL_H - left.height) // 2))

    # Right panel: 100% native-resolution detail crop centered at (50%, 45%)
    cw = min(PANEL_W, w)
    ch = min(PANEL_H, h)
    cx = w // 2
    cy = int(h * 0.45)
    x0 = max(0, min(w - cw, cx - cw // 2))
    y0 = max(0, min(h - ch, cy - ch // 2))
    crop = im.crop((x0, y0, x0 + cw, y0 + ch))
    right_box = Image.new("RGB", (PANEL_W, PANEL_H), (36, 38, 35))
    right_box.paste(crop, ((PANEL_W - cw) // 2, (PANEL_H - ch) // 2))

    tile = Image.new("RGB", (TILE_W, TILE_H), (36, 38, 35))
    tile.paste(left_box, (4, 4))
    tile.paste(right_box, (4 + PANEL_W + 8, 4))
    draw = ImageDraw.Draw(tile)
    draw.text((8, PANEL_H + 10), f"{path.name}  {w}x{h}  (full | 100% center)", font=font, fill=(239, 229, 206))
    return tile


def make_qc_sheet(output: Path, images: list[Path], cols: int = 2) -> Path:
    if not images:
        raise ValueError("至少需要一张图片。")
    cols = max(1, min(cols, len(images)))
    rows = math.ceil(len(images) / cols)
    font = ImageFont.load_default(size=15)
    board = Image.new("RGB", (cols * TILE_W, rows * TILE_H), (28, 30, 27))
    for i, path in enumerate(images):
        tile = build_tile(path, font)
        board.paste(tile, ((i % cols) * TILE_W, (i // cols) * TILE_H))
    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output, "JPEG", quality=90)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("images", nargs="+", type=Path)
    parser.add_argument("--cols", type=int, default=2)
    args = parser.parse_args()
    out = make_qc_sheet(args.output, args.images, args.cols)
    print(out)


if __name__ == "__main__":
    main()
