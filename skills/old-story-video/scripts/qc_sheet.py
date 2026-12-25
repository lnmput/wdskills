"""Offline thumbnail triage and targeted native-resolution inspection."""
import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

from drawing_budget import digest

TILE_W, TILE_H = 224, 400
PANEL = (216, 384)
BG = (28, 30, 27)


def pending(images, ledger):
    passed, blocked = {}, set()
    if ledger:
        root = ledger.resolve().parent
        for row in json.loads(ledger.read_text(encoding="utf-8"))["requests"]:
            if row.get("state") == "pass":
                passed[(root / row["image"]).resolve()] = row["sha256"]
            elif row.get("state") in ("excluded", "fail"):
                blocked.add(row.get("sha256"))
    seen, result = {}, []
    for path in images:
        key = digest(path)
        if key in blocked:
            continue
        if path.resolve() in passed:
            if key != passed[path.resolve()]:
                raise ValueError(f"已审文件被替换，请核对预算记录：{path.name}")
            continue
        if key in seen:
            print(f"重复图 {path.name} = {seen[key]}，仅展示一次", file=sys.stderr)
            continue
        seen[key] = path.name
        result.append(path)
    return result


def read_image(path):
    with Image.open(path) as raw:
        return ImageOps.exif_transpose(raw).convert("RGB")


def inspect(path, im):
    w, h = im.size
    gray = ImageOps.contain(im.convert("L"), PANEL)
    low, high = gray.getextrema()
    if high <= 5 or low >= 250:
        raise ValueError(f"接近全黑或全白，请检查 {path.name}")
    flags = []
    if w < 216 or h < 384:
        flags.append("分辨率低")
    if abs(w / h - 9 / 16) > .03:
        flags.append("非9:16")
    if min(gray.size) > 2:
        edges = gray.filter(ImageFilter.FIND_EDGES)
        if ImageStat.Stat(edges.crop((1, 1, gray.width-1, gray.height-1))).mean[0] < 2:
            flags.append("细节少，检查模糊")
    if flags:
        print(f"{path.name} {'、'.join(flags)}", file=sys.stderr)


def detail_crop(im, x, y):
    if not (0 <= x <= 1 and 0 <= y <= 1):
        raise ValueError("坐标须在 0 到 1 之间")
    left, top = [max(0, min(n - 384, round(n * t) - 192))
                 for n, t in zip(im.size, (x, y))]
    return im.crop((left, top, min(im.width, left+384), min(im.height, top+384)))


def make_qc_sheet(output: Path, images: list[Path], cols=None, *, ledger=None, detail=None):
    if not images or output.suffix.lower() not in ('.jpg', '.jpeg'):
        raise ValueError("请提供原画及 JPEG 输出路径")
    if any(output.resolve() == path.resolve() or (output.exists() and output.samefile(path))
           for path in images):
        raise ValueError("不可覆盖原画")
    if detail is not None:
        if len(images) != 1:
            raise ValueError("局部复核一次只指定一张原画")
        board = detail_crop(read_image(images[0]), *detail)
    else:
        paths = pending(images, ledger)
        if not paths:
            return None
        if len(paths) > 8:
            raise ValueError("每批最多 8 张待审图，请分批指定")
        cols = min(len(paths), cols or (2 if len(paths) == 4 else 4))
        board = Image.new("RGB", (cols*TILE_W, math.ceil(len(paths)/cols)*TILE_H), BG)
        draw = ImageDraw.Draw(board)
        font = ImageFont.load_default(size=13)
        for i, path in enumerate(paths):
            im = read_image(path)
            inspect(path, im)
            thumb = ImageOps.contain(im, PANEL, method=Image.Resampling.LANCZOS)
            x, y = (i % cols)*TILE_W, (i // cols)*TILE_H
            board.paste(thumb, (x+(TILE_W-thumb.width)//2, y+(384-thumb.height)//2))
            draw.text((x+4, y+384), f"#{i+1}", font=font, fill="white")
            print(f"#{i+1} {path.name}")
    output.parent.mkdir(parents=True, exist_ok=True)
    board.save(output, "JPEG", quality=90)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("images", nargs="+", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--ledger", type=Path, help="按本期预算跳过已通过和废弃图")
    mode.add_argument("--detail", nargs=2, type=float, metavar=("X", "Y"),
                      help="按原图相对坐标裁切最多 384×384 像素")
    parser.add_argument("--cols", type=int, choices=range(1, 5))
    args = parser.parse_args()
    try:
        out = make_qc_sheet(args.output, args.images, args.cols,
                            ledger=args.ledger, detail=args.detail)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(out or "SKIP 无待审图，不读取旧拼版")


if __name__ == "__main__":
    main()
