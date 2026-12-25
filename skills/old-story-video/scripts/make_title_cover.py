#!/usr/bin/env python3
"""Locally typeset 9:16 title card (1080x1920 PNG) and 3:4 WeChat cover (1080x1440 JPG) from one raw image."""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


SERIF_CANDIDATES = [
    "/Users/yangzie/Library/Fonts/华文中宋.ttf",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
]

CALLI_CANDIDATES = [
    "/Users/yangzie/Library/Fonts/华文行楷.ttf",
    "/Users/yangzie/Library/Fonts/杨任东竹石体-Regular (1).ttf",
    "/Users/yangzie/Library/Fonts/华文楷体.ttf",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
]


def pick_font(candidates: list[str], extra: str | None = None) -> str:
    if extra and Path(extra).is_file():
        return extra
    for path in candidates:
        if Path(path).is_file():
            return path
    raise FileNotFoundError("未找到可用的中文字体文件。")


def apply_bottom_gradient(
    img: Image.Image, start_y_ratio: float, end_y_ratio: float,
    color: tuple[int, int, int] = (51, 25, 20), max_alpha: int = 230
) -> Image.Image:
    w, h = img.size
    strip = Image.new("RGBA", (1, h), (0, 0, 0, 0))
    px = strip.load()
    y0 = int(h * start_y_ratio)
    y1 = int(h * end_y_ratio)
    for y in range(y0, h):
        if y >= y1:
            alpha = max_alpha
        else:
            t = (y - y0) / max(1, y1 - y0)
            t = t * t * (3 - 2 * t)
            alpha = int(max_alpha * t)
        px[0, y] = (*color, alpha)
    grad = strip.resize((w, h), Image.Resampling.NEAREST)
    return Image.alpha_composite(img.convert("RGBA"), grad)


def draw_plaque(
    canvas: Image.Image, center_y: int, w_plaque: int, h_plaque: int,
    series: str, archive_num: str, font_serif: str
) -> None:
    W, _ = canvas.size
    x0 = (W - w_plaque) // 2
    y0 = center_y - h_plaque // 2
    x1 = x0 + w_plaque
    y1 = y0 + h_plaque

    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([x0 + 4, y0 + 6, x1 + 4, y1 + 6], radius=18, fill=(25, 12, 8, 130))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    canvas.alpha_composite(shadow)

    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(
        [x0, y0, x1, y1], radius=18,
        fill=(243, 226, 198, 248), outline=(138, 59, 43, 255), width=4,
    )
    pad = 8
    draw.rounded_rectangle(
        [x0 + pad, y0 + pad, x1 - pad, y1 - pad], radius=12,
        outline=(201, 157, 114, 230), width=2,
    )
    for cx, cy in [(x0 + 18, y0 + 18), (x1 - 18, y0 + 18), (x0 + 18, y1 - 18), (x1 - 18, y1 - 18)]:
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(168, 40, 32, 220))

    f_serif = ImageFont.truetype(font_serif, int(h_plaque * 0.50))
    bbox = draw.textbbox((0, 0), series, font=f_serif)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    f_num = ImageFont.truetype(font_serif, int(h_plaque * 0.42))
    nbbox = draw.textbbox((0, 0), archive_num, font=f_num)
    nw, nh = nbbox[2] - nbbox[0], nbbox[3] - nbbox[1]

    stamp_w = nw + 28
    stamp_h = int(h_plaque * 0.56)
    gap = 18
    total_w = tw + gap + stamp_w
    start_x = (W - total_w) // 2

    orn_col = (138, 59, 43, 210)
    for side_x in [start_x - 32, start_x + total_w + 32]:
        draw.polygon(
            [(side_x, center_y - 6), (side_x + 7, center_y), (side_x, center_y + 6), (side_x - 7, center_y)],
            fill=orn_col,
        )
        draw.line([(side_x - 16, center_y), (side_x - 10, center_y)], fill=orn_col, width=2)
        draw.line([(side_x + 10, center_y), (side_x + 16, center_y)], fill=orn_col, width=2)

    draw.text((start_x - bbox[0], center_y - th // 2 - bbox[1]), series, font=f_serif, fill=(123, 31, 25, 255))

    sx0 = start_x + tw + gap
    sy0 = center_y - stamp_h // 2
    sx1 = sx0 + stamp_w
    sy1 = sy0 + stamp_h
    draw.rounded_rectangle([sx0, sy0, sx1, sy1], radius=5, fill=(168, 40, 32, 255), outline=(123, 25, 20, 255), width=2)
    draw.rounded_rectangle([sx0 + 3, sy0 + 3, sx1 - 3, sy1 - 3], radius=3, outline=(243, 226, 198, 170), width=1)
    draw.text(
        (sx0 + (stamp_w - nw) // 2 - nbbox[0], center_y - nh // 2 - nbbox[1]),
        archive_num, font=f_num, fill=(247, 236, 216, 255),
    )


def draw_title_lines(
    canvas: Image.Image, line1: str, line2: str,
    y_top_ratio: float, font_size1: int, font_size2: int, line_gap: int, font_calli: str
) -> None:
    W, H = canvas.size
    f1 = ImageFont.truetype(font_calli, font_size1)
    f2 = ImageFont.truetype(font_calli, font_size2)

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    draw = ImageDraw.Draw(canvas)

    b1 = draw.textbbox((0, 0), line1, font=f1)
    w1, h1 = b1[2] - b1[0], b1[3] - b1[1]
    b2 = draw.textbbox((0, 0), line2, font=f2)
    w2, h2 = b2[2] - b2[0], b2[3] - b2[1]

    y1 = int(H * y_top_ratio)
    x1 = (W - w1) // 2 - b1[0]
    y1_draw = y1 - b1[1]

    y2 = y1 + h1 + line_gap
    x2 = (W - w2) // 2 - b2[0]
    y2_draw = y2 - b2[1]

    for dx, dy in [(5, 7), (3, 4), (-2, -2), (2, -2), (-2, 2)]:
        sdraw.text((x1 + dx, y1_draw + dy), line1, font=f1, fill=(30, 12, 8, 210))
        sdraw.text((x2 + dx, y2_draw + dy), line2, font=f2, fill=(30, 12, 8, 210))
    shadow = shadow.filter(ImageFilter.GaussianBlur(3))
    canvas.alpha_composite(shadow)

    draw = ImageDraw.Draw(canvas)
    fill_cream = (245, 231, 200, 255)
    draw.text((x1, y1_draw), line1, font=f1, fill=fill_cream)
    draw.text((x2, y2_draw), line2, font=f2, fill=fill_cream)


def fit_size(raw: Image.Image, target_w: int, target_h: int) -> Image.Image:
    return ImageOps.fit(raw, (target_w, target_h), method=Image.Resampling.LANCZOS)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_image", type=Path)
    parser.add_argument("title_png", type=Path)
    parser.add_argument("cover_jpg", type=Path)
    parser.add_argument("--num", required=True, help="三位档案编号，如 007")
    parser.add_argument("--line1", required=True, help="标题第一行")
    parser.add_argument("--line2", required=True, help="标题第二行")
    parser.add_argument("--series", default="旧时光档案局")
    parser.add_argument("--crop-y", type=int, default=260, help="3:4 封面从 1080x1920 裁切的起始纵坐标")
    parser.add_argument("--serif-font", default=None)
    parser.add_argument("--calli-font", default=None)
    args = parser.parse_args()

    font_serif = pick_font(SERIF_CANDIDATES, args.serif_font)
    font_calli = pick_font(CALLI_CANDIDATES, args.calli_font)

    with Image.open(args.raw_image) as im:
        raw = ImageOps.exif_transpose(im).convert("RGB")

    # 1. 9:16 Title card (1080x1920 PNG)
    base_916 = fit_size(raw, 1080, 1920)
    t_rgba = apply_bottom_gradient(base_916, 0.68, 0.88, color=(51, 25, 20), max_alpha=225)
    draw_plaque(t_rgba, int(1920 * 0.098), 620, 102, args.series, args.num, font_serif)
    draw_title_lines(t_rgba, args.line1, args.line2, 0.745, 122, 116, 28, font_calli)
    args.title_png.parent.mkdir(parents=True, exist_ok=True)
    t_rgba.convert("RGB").save(args.title_png, "PNG")

    # 2. 3:4 Cover (1080x1440 JPG)
    cy = max(0, min(1920 - 1440, args.crop_y))
    c_img = base_916.crop((0, cy, 1080, cy + 1440))
    c_rgba = apply_bottom_gradient(c_img, 0.66, 0.88, color=(51, 25, 20), max_alpha=235)
    draw_plaque(c_rgba, int(1440 * 0.090), 620, 96, args.series, args.num, font_serif)
    draw_title_lines(c_rgba, args.line1, args.line2, 0.725, 114, 110, 24, font_calli)
    args.cover_jpg.parent.mkdir(parents=True, exist_ok=True)
    c_rgba.convert("RGB").save(args.cover_jpg, "JPEG", quality=95)
    print(args.title_png)
    print(args.cover_jpg)


if __name__ == "__main__":
    main()
