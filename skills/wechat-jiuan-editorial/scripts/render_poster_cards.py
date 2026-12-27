#!/usr/bin/env python3
"""Render zero-typo 3:4 (1080x1440) WeChat Xiaolvshu / Tie-tu poster cards.

Supports two proven high-CTR styles for 杨子鳄鱼:
  1. "highlight": Clean off-white card + ultra-bold black text + fluorescent yellow highlight bars (mark phrases with ==text==).
  2. "stroke": Background photo (auto center-cropped to 3:4) + 3-4 lines of huge bold white text with thick blue/orange/black stroke outline.

Usage:
  python3 render_poster_cards.py --spec cards.json --out-dir ./小绿书配图

JSON spec format:
{
  "cards": [
    {
      "filename": "card_01.jpg",
      "style": "stroke",
      "bg_image": "/abs/path/to/bg.jpg",
      "stroke_color": "#1A4D8F",
      "lines": ["钱不好挣", "年底了", "这6件事", "千万别做"],
      "subline": "40岁以后越早明白越省心"
    },
    {
      "filename": "card_02.jpg",
      "style": "highlight",
      "badge": "年底避坑 · 01",
      "lines": ["别为了面子", "盲目==提前透支==", "手里留足", "==一年救命钱=="],
      "footer": "杨子鳄鱼 · 替普通人把账算明白"
    }
  ]
}
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1080, 1440

FONT_CANDIDATES = [
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1),  # W6 Bold
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),  # W3
    ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
    ("/System/Library/Fonts/PingFang.ttc", 0),
    ("/Library/Fonts/Arial Unicode.ttf", 0),
]


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for path, idx in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size, index=idx)
            except Exception:
                continue
    return ImageFont.load_default()


def parse_highlight_segments(line: str) -> List[Tuple[str, bool]]:
    """Split a line into [(text, is_highlighted), ...] using ==...== markers."""
    parts: List[Tuple[str, bool]] = []
    pos = 0
    for m in re.finditer(r"==(.+?)==", line):
        if m.start() > pos:
            parts.append((line[pos : m.start()], False))
        parts.append((m.group(1), True))
        pos = m.end()
    if pos < len(line):
        parts.append((line[pos:], False))
    return parts or [(line, False)]


def fit_font_for_lines(lines: List[str], max_width: int, start_size: int, min_size: int = 56) -> ImageFont.FreeTypeFont:
    plain_lines = [re.sub(r"==(.+?)==", r"\1", ln) for ln in lines]
    size = start_size
    dummy = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    while size >= min_size:
        font = load_font(size)
        widest = max((dummy.textbbox((0, 0), ln, font=font)[2] for ln in plain_lines), default=0)
        if widest <= max_width:
            return font
        size -= 4
    return load_font(min_size)


def render_highlight_card(card: dict, out_path: Path) -> None:
    bg_color = card.get("bg_color", "#FFFDF7")
    accent_bar = card.get("accent_color", "#FFE838")
    text_color = card.get("text_color", "#1A1D1B")
    badge = card.get("badge", "")
    footer = card.get("footer", "杨子鳄鱼 · 普通人的现实账本")
    lines: List[str] = card.get("lines", [])

    img = Image.new("RGB", (W, H), bg_color)
    draw = ImageDraw.Draw(img)

    # Subtle outer frame border
    border_pad = 44
    draw.rounded_rectangle(
        [border_pad, border_pad, W - border_pad, H - border_pad],
        radius=36,
        outline="#E8E2D5",
        width=4,
    )

    # Top accent pill badge
    if badge:
        badge_font = load_font(38)
        bbox = draw.textbbox((0, 0), badge, font=badge_font)
        bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        px, py = 36, 18
        bx1 = 104
        by1 = 128
        draw.rounded_rectangle(
            [bx1, by1, bx1 + bw + px * 2, by1 + bh + py * 2],
            radius=28,
            fill="#3D6B59",
        )
        draw.text((bx1 + px, by1 + py - 4), badge, font=badge_font, fill="#FFFFFF")

    # Main bold lines with ==highlight== support
    max_text_w = W - 208
    font = fit_font_for_lines(lines, max_width=max_text_w, start_size=108, min_size=64)
    line_height = int(font.size * 1.48)
    total_h = line_height * len(lines)
    start_y = max(280, (H - total_h) // 2 - 20)

    for idx, raw_line in enumerate(lines):
        y = start_y + idx * line_height
        segments = parse_highlight_segments(raw_line)
        x = 104
        # First pass: yellow highlighter bars
        cur_x = x
        for seg_text, is_hl in segments:
            seg_w = draw.textbbox((0, 0), seg_text, font=font)[2]
            if is_hl:
                bar_top = y + int(font.size * 0.42)
                bar_bottom = y + int(font.size * 1.06)
                draw.rounded_rectangle(
                    [cur_x - 8, bar_top, cur_x + seg_w + 8, bar_bottom],
                    radius=12,
                    fill=accent_bar,
                )
            cur_x += seg_w
        # Second pass: bold dark text (slight stroke for extra punch)
        cur_x = x
        for seg_text, _ in segments:
            draw.text(
                (cur_x, y),
                seg_text,
                font=font,
                fill=text_color,
                stroke_width=2,
                stroke_fill=text_color,
            )
            cur_x += draw.textbbox((0, 0), seg_text, font=font)[2]

    # Bottom footer divider + signature
    if footer:
        draw.line([(104, H - 178), (W - 104, H - 178)], fill="#E2DDD2", width=3)
        f_font = load_font(34)
        draw.text((104, H - 144), footer, font=f_font, fill="#6A736E")

    img.save(out_path, quality=94)


def render_stroke_card(card: dict, out_path: Path) -> None:
    bg_path = card.get("bg_image")
    if bg_path and os.path.exists(bg_path):
        src = Image.open(bg_path).convert("RGB")
        img = ImageOps.fit(src, (W, H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    else:
        # Clean warm daylight gradient fallback
        img = Image.new("RGB", (W, H), card.get("bg_color", "#D9E4EC"))

    # Smooth vertical gradient scrim (no hard box edges) so faces at top stay clear
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    max_alpha = int(card.get("scrim_alpha", 95))
    grad_start = int(H * 0.38)
    for gy in range(grad_start, H):
        ratio = (gy - grad_start) / max(1, H - grad_start)
        alpha = int(max_alpha * (ratio ** 1.35))
        odraw.line([(0, gy), (W, gy)], fill=(12, 18, 24, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(img)
    lines: List[str] = card.get("lines", [])
    stroke_color = card.get("stroke_color", "#174A8B")  # classic high-contrast blue or orange (#D95B16)
    fill_color = card.get("fill_color", "#FFFFFF")
    highlight_color = card.get("highlight_color", "#FFE838")

    max_text_w = W - 140
    font = fit_font_for_lines(lines, max_width=max_text_w, start_size=128, min_size=76)
    stroke_w = max(12, int(font.size * 0.13))
    line_height = int(font.size * 1.36)
    total_h = line_height * len(lines)
    # Place text in lower-middle zone so faces in upper half remain clearly visible
    start_y = int(H * 0.50) - int(total_h * 0.12)

    for idx, raw_line in enumerate(lines):
        y = start_y + idx * line_height
        segments = parse_highlight_segments(raw_line)
        plain = "".join(s for s, _ in segments)
        total_w = draw.textbbox((0, 0), plain, font=font)[2]
        cur_x = (W - total_w) // 2
        for seg_text, is_hl in segments:
            color = highlight_color if is_hl else fill_color
            draw.text(
                (cur_x, y),
                seg_text,
                font=font,
                fill=color,
                stroke_width=stroke_w,
                stroke_fill=stroke_color,
            )
            cur_x += draw.textbbox((0, 0), seg_text, font=font)[2]

    subline = card.get("subline", "")
    if subline:
        s_font = load_font(46)
        bbox = draw.textbbox((0, 0), subline, font=s_font)
        sw, sh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        px, py = 36, 18
        sx = (W - sw - px * 2) // 2
        sy = start_y + total_h + 44
        draw.rounded_rectangle([sx, sy, sx + sw + px * 2, sy + sh + py * 2], radius=24, fill="#174A8B")
        draw.text((sx + px, sy + py - 4), subline, font=s_font, fill="#FFFFFF")

    img.save(out_path, quality=94)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 3:4 WeChat Xiaolvshu poster cards.")
    parser.add_argument("--spec", required=True, help="Path to JSON card spec.")
    parser.add_argument("--out-dir", required=True, help="Directory to save rendered cards.")
    args = parser.parse_args()

    spec_path = Path(args.spec)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    for idx, card in enumerate(spec.get("cards", []), start=1):
        filename = card.get("filename") or f"card_{idx:02d}.jpg"
        out_path = out_dir / filename
        style = card.get("style", "highlight")
        if style == "stroke":
            render_stroke_card(card, out_path)
        else:
            render_highlight_card(card, out_path)
        print(f"Rendered [{style}] -> {out_path}")


if __name__ == "__main__":
    main()
