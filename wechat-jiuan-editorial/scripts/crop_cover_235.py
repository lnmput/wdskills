#!/usr/bin/env python3
"""Crop a landscape cover image to exact WeChat Official Account 2.35:1 aspect ratio."""

import argparse
from pathlib import Path
from PIL import Image


def crop_to_235(src: Path, dst: Path, bias: float = 0.55, quality: int = 95) -> tuple[int, int]:
    im = Image.open(src).convert("RGB")
    w, h = im.size
    target_h = int(round(w / 2.35))
    if target_h >= h:
        cropped = im
    else:
        max_top = h - target_h
        clamped_bias = max(0.0, min(1.0, bias))
        top = int(round(max_top * clamped_bias))
        cropped = im.crop((0, top, w, top + target_h))
    dst.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(dst, quality=quality)
    return cropped.size


def main() -> None:
    parser = argparse.ArgumentParser(description="Crop an image to 2.35:1 for WeChat Official Account cover.")
    parser.add_argument("src", type=Path, help="Input image path")
    parser.add_argument("dst", type=Path, help="Output 2.35:1 JPEG path")
    parser.add_argument(
        "--bias",
        type=float,
        default=0.55,
        help="Vertical crop bias from 0.0 (top) to 1.0 (bottom); default 0.55 preserves lower foreground props",
    )
    parser.add_argument("--quality", type=int, default=95, help="JPEG quality (default 95)")
    args = parser.parse_args()
    out_w, out_h = crop_to_235(args.src, args.dst, bias=args.bias, quality=args.quality)
    print(f"Saved {args.dst} ({out_w}x{out_h}, ratio={out_w / out_h:.2f}:1)")


if __name__ == "__main__":
    main()
