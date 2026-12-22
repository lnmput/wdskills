#!/usr/bin/env python3
"""One-shot episode builder: auto-split SRT, typeset title/cover, auto-generate shots.json, dual-render, and 3-up spot check."""
import argparse
import json
import os
from drawing_budget import digest
from opening import has_intro, check_opening
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/Users/yangzie/Documents/xhs/旧时光档案局/内容")
SCRIPTS_DIR = Path(__file__).resolve().parent
FONT_DEFAULT = "/System/Library/Fonts/STHeiti Medium.ttc"
PUNCT = set("，。！？；：、")


def parse_stamp(code: str) -> float:
    h, m, s = code.strip().replace(",", ".").split(":")
    return 3600 * int(h) + 60 * int(m) + float(s)


def fmt_stamp(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def parse_srt(path: Path) -> list[tuple[float, float, str]]:
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        return []
    cues = []
    for block in re.split(r"\n\s*\n", text):
        lines = block.splitlines()
        if lines and lines[0].strip().isdigit():
            lines.pop(0)
        if len(lines) < 2 or "-->" not in lines[0]:
            raise ValueError(f"无法解析 SRT 块：{block[:40]}")
        start, end = map(parse_stamp, lines[0].split("-->"))
        body = "".join(line.strip() for line in lines[1:] if line.strip())
        if body:
            cues.append((start, end, body))
    return cues


def wrap_rows(text: str, font: ImageFont.ImageFont, width: int = 1080) -> list[str]:
    rows = []
    for line in text.splitlines():
        row = ""
        for ch in line.strip():
            if font.getlength(row + ch) > width * 0.82:
                rows.append(row)
                row = ""
            row += ch
        rows.append(row)
    return rows


def load_sub_font(width: int = 1080) -> ImageFont.ImageFont:
    size = round(width * 0.056)
    if Path(FONT_DEFAULT).is_file():
        return ImageFont.truetype(FONT_DEFAULT, size)
    return ImageFont.load_default(size=size)


def split_long_cue(
    start: float, end: float, text: str, font: ImageFont.ImageFont, width: int = 1080
) -> list[tuple[float, float, str]]:
    clean = "".join(line.strip() for line in text.splitlines() if line.strip())
    if len(wrap_rows(clean, font, width)) <= 2 or len(clean) < 4 or end - start < 0.25:
        return [(start, end, clean)]
    mid_idx = len(clean) / 2
    candidates = [i + 1 for i, ch in enumerate(clean[:-2]) if ch in PUNCT and i + 1 >= 2]
    if candidates:
        split_at = min(candidates, key=lambda idx: abs(idx - mid_idx))
    else:
        split_at = len(clean) // 2
    left = clean[:split_at].strip()
    right = clean[split_at:].strip()
    if not left or not right:
        return [(start, end, clean)]
    mid_t = start + (end - start) * (len(left) / len(clean))
    mid_t = max(start + 0.05, min(end - 0.05, mid_t))
    return (
        split_long_cue(start, mid_t, left, font, width)
        + split_long_cue(mid_t, end, right, font, width)
    )


def build_body_srt(full_srt: Path, out_srt: Path, width: int = 1080) -> list[tuple[float, float, str]]:
    all_cues = parse_srt(full_srt)
    if not all_cues or (has_intro(all_cues[0][2]) and len(all_cues) <= 2):
        raise ValueError("完整字幕少于 3 条，无法拆出正文。")
    body_raw = all_cues[2:] if has_intro(all_cues[0][2]) else all_cues
    font = load_sub_font(width)
    out_cues: list[tuple[float, float, str]] = []
    for s, e, txt in body_raw:
        out_cues.extend(split_long_cue(s, e, txt, font, width))
    lines = []
    for idx, (s, e, txt) in enumerate(out_cues, 1):
        lines.append(f"{idx}\n{fmt_stamp(s)} --> {fmt_stamp(e)}\n{txt}")
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n\n".join(lines) + "\n", encoding="utf-8")
    return out_cues


def find_raw_title(folder: Path) -> Path | None:
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        cand = folder / f"原画/00_raw{ext}"
        if cand.is_file():
            return cand
    return None


def find_body_images(folder: Path) -> list[Path]:
    requests = json.loads((folder / "预算.json").read_text())["requests"]
    images = {}
    blocked = {r.get("sha256") for r in requests if r.get("state") == "excluded"}
    for row in requests:
        if row.get("state") != "pass":
            continue
        path = (folder / row["image"]).resolve()
        if path.parent != (folder / "原画").resolve() or not re.match(r"^[0-9]{2}", path.stem):
            continue
        number = path.stem[:2]
        if number == "00":
            continue
        if digest(path) != row["sha256"] or row["sha256"] in blocked:
            raise ValueError(f"原画已替换或弃用：{path}")
        if number in images:
            raise ValueError(f"正文图编号重复：{number}，请手动指定 shots.json")
        images[number] = path
    return [images[k] for k in sorted(images)]


def make_camera(idx: int, span: float) -> dict:
    if span < 0.8:
        return {"type": "hold", "from": [1.05, 0.5, 0.5]}
    lead = 0.25 if span > 1.5 else 0.0
    tail = 0.35 if span > 1.5 else 0.0
    mode = idx % 5
    if mode == 0:
        return {"from": [1.0, 0.5, 0.48], "to": [1.14, 0.5, 0.52], "hold_start": lead, "hold_end": tail, "easing": "ease_in_out"}
    if mode == 1:
        return {"from": [1.14, 0.5, 0.52], "to": [1.0, 0.5, 0.5], "hold_start": lead, "hold_end": tail, "easing": "ease_out"}
    if mode == 2:
        return {"from": [1.12, 0.25, 0.5], "to": [1.12, 0.75, 0.5], "hold_start": lead, "hold_end": tail, "easing": "ease_in_out"}
    if mode == 3:
        return {"from": [1.10, 0.5, 0.80], "to": [1.10, 0.5, 0.25], "hold_start": lead, "hold_end": tail, "easing": "ease_in_out"}
    return {"type": "hold", "from": [1.05, 0.5, 0.5]}


def build_shots_data(
    title_rel: str, body_images: list[Path], full_cues: list[tuple[float, float, str]], duration: float
) -> list[dict]:
    if not body_images:
        raise ValueError("原画目录中未找到编号正文图（如 01.jpg）。")
    legacy = bool(full_cues and has_intro(full_cues[0][2]))
    if not legacy:
        shot1_end = min(3.0, duration * .45)
        if full_cues and 2.5 <= full_cues[0][1] <= 3.5 and duration >= 6:
            shot1_end = full_cues[0][1]
    elif len(full_cues) >= 3:
        gap_mid = (full_cues[1][1] + full_cues[2][0]) / 2
        if full_cues[2][0] - full_cues[1][1] >= 0.45:
            shot1_end = round(max(full_cues[1][1] + 0.35, min(full_cues[2][0] - 0.1, gap_mid)), 2)
        else:
            shot1_end = round(gap_mid, 2)
    elif len(full_cues) == 2:
        shot1_end = round(min(duration - 1.0, full_cues[1][1] + 0.4), 2)
    else:
        shot1_end = round(min(duration * 0.2, 5.0), 2)

    body_cues = [cue for cue in full_cues if cue[0] >= shot1_end]
    n = len(body_images)
    cuts: list[float] = []
    if len(body_cues) >= n and n > 1:
        q, r = divmod(len(body_cues), n)
        cursor = 0
        for k in range(n - 1):
            size = q + (1 if k < r else 0)
            cursor += size
            prev_end = body_cues[cursor - 1][1]
            next_start = body_cues[cursor][0]
            cuts.append(round((prev_end + next_start) / 2, 2))
    elif n > 1:
        step = (duration - shot1_end) / n
        cuts = [round(shot1_end + step * (k + 1), 2) for k in range(n - 1)]

    shots: list[dict] = [{
        "image": title_rel,
        "end": shot1_end,
        "captions": False,
        "intent": "片头静止题图，原声同步开始",
        "camera": {"type": "hold", "from": [1, 0.5, 0.5]},
        "acting": {},
    }]
    prev_t = shot1_end
    for idx, img in enumerate(body_images):
        is_last = idx == n - 1
        end_t = duration if is_last else cuts[idx]
        span = max(0.2, end_t - prev_t)
        entry: dict = {
            "image": f"../原画/{img.name}",
            "intent": f"正文镜头 {idx + 1}",
            "camera": make_camera(idx, span),
            "acting": {},
        }
        if not is_last:
            entry["end"] = end_t
        if idx == 0 and span > 0.35:
            entry["transition"] = "dissolve"
            entry["transition_seconds"] = 0.25
        shots.append(entry)
        prev_t = end_t
    return shots


def audio_duration(wav: Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(wav),
    ], text=True))


def extract_spot_check(video: Path, duration: float, out_jpg: Path) -> Path:
    timestamps = [
        round(min(2.0, duration * 0.15), 2),
        round(duration * 0.5, 2),
        round(max(duration - 4.0, duration * 0.8), 2),
    ]
    font = ImageFont.load_default(size=16)
    tile_w, tile_h = 360, 640
    board = Image.new("RGB", (len(timestamps) * (tile_w + 8) + 8, tile_h + 40), (28, 30, 27))
    draw = ImageDraw.Draw(board)
    with tempfile.TemporaryDirectory() as tmp:
        for i, ts in enumerate(timestamps):
            frame_p = Path(tmp) / f"f{i}.jpg"
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-ss", str(ts),
                "-i", str(video), "-frames:v", "1", str(frame_p),
            ], check=True)
            with Image.open(frame_p) as im:
                thumb = im.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            x = 8 + i * (tile_w + 8)
            board.paste(thumb, (x, 8))
            draw.text((x + 6, tile_h + 14), f"t={ts:.2f}s", font=font, fill=(239, 229, 206))
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    board.save(out_jpg, "JPEG", quality=90)
    return out_jpg


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="期号与标题，如 '007 那时候家里第一台电视机'")
    parser.add_argument("--line1", help="题图/封面标题第一行")
    parser.add_argument("--line2", help="题图/封面标题第二行")
    parser.add_argument("--crop-y", type=int, default=260, help="3:4 封面裁切纵坐标")
    parser.add_argument("--fps", type=int, choices=(24, 30), default=24)
    parser.add_argument("--overwrite-shots", action="store_true")
    parser.add_argument("--overwrite-srt", action="store_true", help="重新拆分并覆盖正文字幕")
    parser.add_argument("--sheet-only", action="store_true", help="生成拼版后停下审片")
    parser.add_argument("--force", action="store_true", help="兼容旧命令，默认已重新渲染")
    parser.add_argument("--skip-render", action="store_true", help="只准备字幕、题图和 shots.json，不渲染视频")
    args = parser.parse_args()

    if not re.fullmatch(r"[0-9]{3} [^/\n]+", args.name):
        parser.error("请填写如 007 包书皮")
    folder = ROOT / args.name
    if not folder.is_dir():
        raise SystemExit(f"目录不存在：{folder}")
    ep_num = args.name[:3]

    # 1. Auto-split body SRT
    full_srt = folder / "字幕/完整字幕.srt"
    if not full_srt.is_file():
        raw_srt = folder / "配音/旁白.srt"
        if not raw_srt.is_file():
            raise SystemExit("缺少 字幕/完整字幕.srt 与 配音/旁白.srt")
        full_srt.parent.mkdir(parents=True, exist_ok=True)
        full_srt.write_text(raw_srt.read_text(encoding="utf-8"), encoding="utf-8")
    body_srt = folder / "字幕/正文字幕.srt"
    if args.overwrite_srt or not body_srt.exists():
        body_cues = build_body_srt(full_srt, body_srt)
        print(f"正文字幕已生成：{body_srt}（{len(body_cues)} 条）")
    else:
        print("保留已有正文字幕，需要重新拆分时加 --overwrite-srt")

    # 2. Typeset title card & 3:4 cover if raw image & lines provided
    raw_title = find_raw_title(folder)
    title_png = folder / "原画/00_title.png"
    cover_jpg = folder / "视频号发布/封面_3比4.jpg"
    if raw_title and args.line1 and args.line2:
        subprocess.run([
            sys.executable, str(SCRIPTS_DIR / "make_title_cover.py"),
            str(raw_title), str(title_png), str(cover_jpg),
            "--num", ep_num, "--line1", args.line1, "--line2", args.line2,
            "--crop-y", str(args.crop_y),
        ], check=True)

    # 3. Auto-generate shots.json if missing or --overwrite-shots
    wav = folder / "配音/旁白.wav"
    duration = audio_duration(wav)
    shots_path = folder / "制作工程/shots.json"
    if args.overwrite_shots or not shots_path.is_file():
        if not title_png.is_file():
            raise SystemExit("缺少 原画/00_title.png，请先传入 --line1/--line2 生成题图。")
        full_cues = parse_srt(full_srt)
        body_imgs = find_body_images(folder)
        shots_data = build_shots_data("../原画/00_title.png", body_imgs, full_cues, duration)
        shots_path.parent.mkdir(parents=True, exist_ok=True)
        shots_path.write_text(json.dumps(shots_data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"镜头表已生成：{shots_path}（{len(shots_data)} 镜）")

    cues = parse_srt(full_srt)
    check_opening(folder, json.loads(shots_path.read_text()), has_intro(cues[0][2]))
    if args.skip_render:
        return

    sheet_jpg = folder / "制作工程/分镜拼版.jpg"
    final_mp4 = folder / f"{ep_num}-正式成片.mp4"
    master_mp4 = folder / f"{ep_num}-无字幕母版.mp4"
    spot_jpg = folder / "制作工程/抽帧质检.jpg"
    render = [sys.executable, str(SCRIPTS_DIR / "render_video.py"), str(shots_path), str(wav)]
    options = ["--srt", str(body_srt), "--fps", str(args.fps)]
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        subprocess.run([*render, str(stage / sheet_jpg.name), "--sheet", *options], check=True)
        if args.sheet_only:
            (stage / sheet_jpg.name).replace(sheet_jpg)
            print(sheet_jpg)
            return
        subprocess.run([*render, str(stage / final_mp4.name), *options,
                        "--master", str(stage / master_mp4.name)], check=True)
        extract_spot_check(stage / final_mp4.name, duration, stage / spot_jpg.name)
        publish(stage, [sheet_jpg, final_mp4, master_mp4, spot_jpg])
    print(f"完成：{final_mp4} | {master_mp4} | {spot_jpg}")


def publish(stage, targets):
    # Keep the previous files linked until every replacement succeeds.
    committed = []
    try:
        for target in targets:
            backup = stage / ("old-" + target.name)
            if target.exists():
                os.link(target, backup)
            (stage / target.name).replace(target)
            committed.append((target, backup))
    except BaseException:
        for target, backup in reversed(committed):
            if backup.exists():
                backup.replace(target)
            else:
                target.unlink()
        raise


if __name__ == "__main__":
    main()
