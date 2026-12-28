#!/usr/bin/env python3
"""
Create clean transparent PNG cutouts (duo + solo kid + solo doubao)
from clean solid-background 2K character reference sheets.

Uses border-seeded flood-fill + anti-aliased edge matting + background
color decontamination so white faces/eyes are 100% preserved and thin
black stick limbs have crisp, halo-free edges.
"""

import os
import sys
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

CHARS_DIR = Path("/Users/yangzie/www/wdskills/skills/doubao-kid-video/assets/characters")
OUT_DIR = CHARS_DIR / "transparent"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def sample_bg_color(arr: np.ndarray) -> tuple[np.ndarray, float]:
    h, w, _ = arr.shape
    p = 40
    patches = np.concatenate([
        arr[:p, :p].reshape(-1, 3),
        arr[:p, -p:].reshape(-1, 3),
        arr[-p:, :p].reshape(-1, 3),
        arr[-p:, -p:].reshape(-1, 3),
    ], axis=0)
    bg = np.median(patches, axis=0)
    dists = np.linalg.norm(patches - bg, axis=1)
    bg_noise = float(np.percentile(dists, 95))
    return bg, bg_noise


def flood_fill_exterior(dist: np.ndarray, threshold: float) -> np.ndarray:
    """Fast BFS flood fill from all 4 borders on pixels with dist <= threshold."""
    h, w = dist.shape
    passable = dist <= threshold
    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    # Seed all border pixels that are passable
    for x in range(w):
        if passable[0, x] and not visited[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if passable[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if passable[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if passable[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        y, x = q.popleft()
        if y > 0 and passable[y - 1, x] and not visited[y - 1, x]:
            visited[y - 1, x] = True
            q.append((y - 1, x))
        if y + 1 < h and passable[y + 1, x] and not visited[y + 1, x]:
            visited[y + 1, x] = True
            q.append((y + 1, x))
        if x > 0 and passable[y, x - 1] and not visited[y, x - 1]:
            visited[y, x - 1] = True
            q.append((y, x - 1))
        if x + 1 < w and passable[y, x + 1] and not visited[y, x + 1]:
            visited[y, x + 1] = True
            q.append((y, x + 1))

    return visited


def dilate_mask(mask: np.ndarray, radius: int = 2) -> np.ndarray:
    out = mask.copy()
    for _ in range(radius):
        padded = np.pad(out, 1, mode="edge")
        out = (
            padded[:-2, 1:-1] | padded[2:, 1:-1] |
            padded[1:-1, :-2] | padded[1:-1, 2:] |
            padded[:-2, :-2] | padded[:-2, 2:] |
            padded[2:, :-2] | padded[2:, 2:] |
            out
        )
    return out


def remove_background(img_path: Path, extra_tol: float = 0.0) -> Image.Image:
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    h, w, _ = arr.shape

    bg, bg_noise = sample_bg_color(arr)
    dist = np.linalg.norm(arr - bg, axis=2)

    # Tight adaptive threshold: Flow flat solid backgrounds have very low noise,
    # so keeping t_fill tight prevents leaking across thin anti-aliased ink strokes.
    t_fill = max(11.0, min(26.0, bg_noise * 2.0 + 7.0 + extra_tol))
    t_high = t_fill + 16.0

    # 1. Pure exterior flood-fill from all 4 image borders.
    # Also dilate strong ink edges (dist > 45) by 1px as a barrier so a 1px
    # micro-gap in a head outline can never leak flood-fill into the face.
    barrier = dilate_mask(dist > 45.0, radius=1)
    safe_dist = np.where(barrier, 999.0, dist)
    bg_mask = flood_fill_exterior(safe_dist, t_fill)
    # Reclaim the 1px outer margin of the barrier where dist <= t_fill
    outer_bg_trim = dilate_mask(bg_mask, radius=1) & (dist <= t_fill)
    bg_mask = bg_mask | outer_bg_trim

    # 3. Soft anti-aliased edge band around bg_mask (2px into foreground)
    edge_band = dilate_mask(bg_mask, radius=2) & (~bg_mask)

    alpha = np.where(bg_mask, 0.0, 1.0).astype(np.float32)
    edge_alpha = np.clip((dist - (t_fill * 0.75)) / (t_high - t_fill * 0.75), 0.0, 1.0)
    alpha = np.where(edge_band, edge_alpha, alpha)

    # 4. Color decontamination on semi-transparent edge pixels to eliminate halo
    rgb = arr.copy()
    semi = (alpha > 0.02) & (alpha < 0.98)
    for c in range(3):
        decon = (rgb[:, :, c] - (1.0 - alpha) * bg[c]) / np.maximum(alpha, 0.08)
        rgb[:, :, c] = np.where(semi, np.clip(decon, 0, 255), rgb[:, :, c])

    # Zero out fully transparent pixels for clean PNG compression
    rgb[alpha <= 0.01] = 0

    rgba = np.dstack([
        np.clip(rgb, 0, 255).astype(np.uint8),
        np.clip(alpha * 255.0, 0, 255).astype(np.uint8),
    ])
    return Image.fromarray(rgba, mode="RGBA")


def crop_tight(im: Image.Image, pad: int = 32) -> Image.Image:
    alpha = np.asarray(im)[:, :, 3]
    ys, xs = np.where(alpha > 15)
    if len(ys) == 0:
        return im
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(im.height, int(ys.max()) + pad + 1)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(im.width, int(xs.max()) + pad + 1)
    return im.crop((x0, y0, x1, y1))


def split_duo(im: Image.Image) -> tuple[Image.Image, Image.Image]:
    alpha = np.asarray(im)[:, :, 3]
    h, w = alpha.shape
    col_counts = (alpha > 20).sum(axis=0)
    lo, hi = int(w * 0.35), int(w * 0.65)
    window = col_counts[lo:hi]
    zero_cols = np.where(window == 0)[0]
    if len(zero_cols) > 0:
        split_x = lo + int(np.median(zero_cols))
    else:
        split_x = lo + int(np.argmin(window))

    left = crop_tight(im.crop((0, 0, split_x, h)))
    right = crop_tight(im.crop((split_x, 0, w, h)))
    return left, right


def make_checkerboard(w: int, h: int, cell: int = 24) -> Image.Image:
    ys = np.arange(h) // cell
    xs = np.arange(w) // cell
    grid = (ys[:, None] + xs[None, :]) % 2
    # Medium-dark checkerboard so both white faces and dark halos are instantly visible
    c1 = np.array([62, 74, 92], dtype=np.uint8)
    c2 = np.array([86, 100, 122], dtype=np.uint8)
    bg = np.where(grid[:, :, None] == 0, c1, c2)
    return Image.fromarray(bg, mode="RGB")


def main():
    styles = [
        ("a8-ghibli", 0.0),
        ("a4-cozy", 0.0),
        ("a5-historical", 0.0),
        ("a3-prehistoric", 4.0),
    ]
    previews = []
    for name, extra_tol in styles:
        src = CHARS_DIR / f"{name}.jpg"
        if not src.exists():
            print(f"SKIP missing: {src}")
            continue
        rgba = remove_background(src, extra_tol=extra_tol)
        duo = crop_tight(rgba, pad=40)
        kid, doubao = split_duo(rgba)

        duo_path = OUT_DIR / f"{name}.png"
        kid_path = OUT_DIR / f"{name}-kid.png"
        doubao_path = OUT_DIR / f"{name}-doubao.png"

        duo.save(duo_path, optimize=True)
        kid.save(kid_path, optimize=True)
        doubao.save(doubao_path, optimize=True)
        print(f"OK {name}: duo={duo.size}, kid={kid.size}, doubao={doubao.size}")
        previews.append((name, duo))

    # Build 2x2 checkerboard QA grid
    if len(previews) == 4:
        cw, ch = 960, 540
        canvas = make_checkerboard(cw * 2, ch * 2, cell=20)
        positions = [(0, 0), (cw, 0), (0, ch), (cw, ch)]
        for (name, duo), (px, py) in zip(previews, positions):
            thumb = duo.copy()
            thumb.thumbnail((cw - 60, ch - 60), Image.Resampling.LANCZOS)
            ox = px + (cw - thumb.width) // 2
            oy = py + (ch - thumb.height) // 2
            canvas.paste(thumb, (ox, oy), thumb)
        qa_path = OUT_DIR / "all-4-transparent-qa.png"
        canvas.save(qa_path, optimize=True)
        print(f"QA grid saved: {qa_path}")


if __name__ == "__main__":
    main()
