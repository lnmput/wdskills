#!/usr/bin/env python3
"""
Retro Drama Director · One-Click Video Renderer
Renders 9:16 (or 16:9) WeChat Channels retro documentary audio drama videos:
- Supports static archival stills (smooth Ken Burns zoom/pan) AND I2V video clips
- Supports 0.5s crossfades and climax hard cuts
- Renders top 3.5s senior-friendly high-contrast cover banner (Pillow RGBA)
- Renders large senior-friendly yellow-with-black-stroke Simplified Chinese subtitles (Pillow RGBA)
- Exports H.264/AAC MP4 aligned to Seed Audio 1.5 audio + 3 QA inspection frames

Zero libass / drawtext dependency: works on any FFmpeg build with scale/crop/zoompan/xfade/overlay.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]


def find_font(custom_font: str | None = None) -> str:
    if custom_font and Path(custom_font).exists():
        return custom_font
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return path
    raise FileNotFoundError(
        "No Chinese font found. Pass --font /path/to/font.ttc or install a CJK font."
    )


def parse_timestamp(val: str | int | float) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    text = str(val).strip()
    if ":" not in text:
        return float(text)
    parts = [float(p) for p in text.split(":")]
    if len(parts) == 2:
        return parts[0] * 60.0 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600.0 + parts[1] * 60.0 + parts[2]
    raise ValueError(f"Unsupported timestamp format: {val}")


def probe_duration(media_path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    out = subprocess.check_output(cmd, text=True).strip()
    return float(out)


def run_cmd(cmd: list[str], desc: str) -> None:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"{desc} failed (code {proc.returncode}):\nCMD: {' '.join(cmd)}\nSTDERR:\n{proc.stderr[-2500:]}"
        )


def split_chinese_clauses(text: str, max_chars_per_chunk: int = 18) -> list[str]:
    """Split a spoken line into senior-friendly subtitle chunks (<= 2 lines of ~9 chars)."""
    cleaned = re.sub(r"<[^>]+>", "", text)  # strip paralinguistic tags like <cold scoff>
    cleaned = cleaned.replace("“", "").replace("”", "").replace('"', "").strip()
    if not cleaned:
        return []
    raw_parts = [p.strip() for p in re.split(r"(?<=[。！？；，、……—])", cleaned) if p.strip()]
    chunks: list[str] = []
    buf = ""
    for part in raw_parts:
        if len(buf) + len(part) <= max_chars_per_chunk:
            buf += part
        else:
            if buf:
                chunks.append(buf)
            if len(part) <= max_chars_per_chunk:
                buf = part
            else:
                for i in range(0, len(part), max_chars_per_chunk):
                    chunks.append(part[i : i + max_chars_per_chunk])
                buf = ""
    if buf:
        chunks.append(buf)
    return [c.rstrip("，、；") for c in chunks if c.rstrip("，、；")]


def parse_srt_timestamp(ts: str) -> float:
    ts = ts.strip().replace(",", ".")
    parts = [float(p) for p in ts.split(":")]
    return parts[0] * 3600.0 + parts[1] * 60.0 + parts[2]


def parse_srt_file(srt_path: Path) -> list[dict[str, Any]]:
    """Parse standard SRT subtitles into senior-friendly timed chunks."""
    content = srt_path.read_text(encoding="utf-8-sig")
    blocks = re.split(r"\r?\n\s*\r?\n", content.strip())
    subtitles: list[dict[str, Any]] = []
    time_re = re.compile(
        r"(\d{2}:\d{2}:\d{2}[,\.]\d{1,3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,\.]\d{1,3})"
    )
    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        m = time_re.search(lines[0]) or (time_re.search(lines[1]) if len(lines) > 1 else None)
        if not m:
            continue
        text_start_idx = 1 if time_re.search(lines[0]) else 2
        text = " ".join(lines[text_start_idx:]).strip()
        if not text:
            continue
        start = parse_srt_timestamp(m.group(1))
        end = parse_srt_timestamp(m.group(2))
        if end <= start:
            continue
        chunks = split_chinese_clauses(text, max_chars_per_chunk=18)
        if not chunks:
            continue
        total_chars = sum(max(1, len(c)) for c in chunks)
        cursor = start
        duration = end - start
        for idx, chunk in enumerate(chunks):
            weight = max(1, len(chunk)) / total_chars
            seg_end = end if idx == len(chunks) - 1 else cursor + duration * weight
            subtitles.append({"start": round(cursor, 3), "end": round(seg_end, 3), "text": chunk})
            cursor = seg_end
    return subtitles


def parse_seed_audio_timeline(script_path: Path) -> list[dict[str, Any]]:
    """Extract timed dialogue/narration lines from a Seed Audio 1.5 [Timeline] script."""
    content = script_path.read_text(encoding="utf-8")
    in_timeline = False
    subtitles: list[dict[str, Any]] = []
    line_re = re.compile(
        r"^(\d{2}:\d{2}(?:\.\d+)?)\s*-\s*(\d{2}:\d{2}(?:\.\d+)?)\s+(.+)$"
    )
    for raw in content.splitlines():
        line = raw.strip()
        if line == "[Timeline]":
            in_timeline = True
            continue
        if not in_timeline or not line:
            continue
        m = line_re.match(line)
        if not m:
            continue
        start = parse_timestamp(m.group(1))
        end = parse_timestamp(m.group(2))
        rest = m.group(3).strip()
        if rest.startswith("["):  # [Background], [Pause], [Sound Effect], [Music], [Ending]
            continue
        # Extract quoted dialogue after colon
        quote_match = re.search(r"[“\"](.+)[”\"]", rest)
        spoken = quote_match.group(1) if quote_match else rest.split("：", 1)[-1]
        chunks = split_chinese_clauses(spoken, max_chars_per_chunk=18)
        if not chunks or end <= start:
            continue
        total_chars = sum(max(1, len(c)) for c in chunks)
        cursor = start
        duration = end - start
        for idx, chunk in enumerate(chunks):
            weight = max(1, len(chunk)) / total_chars
            seg_end = end if idx == len(chunks) - 1 else cursor + duration * weight
            subtitles.append({"start": round(cursor, 3), "end": round(seg_end, 3), "text": chunk})
            cursor = seg_end
    return subtitles


def wrap_subtitle_lines(text: str, max_chars_per_line: int = 10) -> list[str]:
    text = text.strip()
    if len(text) <= max_chars_per_line:
        return [text]
    mid = math.ceil(len(text) / 2)
    # Prefer splitting near natural punctuation if present near middle
    for offset in range(0, 4):
        for pos in (mid + offset, mid - offset):
            if 2 < pos < len(text) - 1 and text[pos - 1] in "，、；：！？。—":
                return [text[:pos].rstrip("，、"), text[pos:].lstrip()]
    return [text[:mid], text[mid:]]


def render_cover_overlay(
    main_title: str,
    sub_title: str,
    width: int,
    height: int,
    font_path: str,
    out_png: Path,
) -> None:
    """Render top 20% high-contrast senior-friendly cover title overlay (RGBA PNG)."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    top_y = int(height * 0.08)
    main_size = int(width * 0.082)  # ~88px on 1080w
    sub_size = int(width * 0.068)   # ~73px on 1080w

    font_main = ImageFont.truetype(font_path, main_size)
    font_sub = ImageFont.truetype(font_path, sub_size)

    # Measure text bounds
    bbox_m = draw.textbbox((0, 0), main_title, font=font_main, stroke_width=6)
    mw, mh = bbox_m[2] - bbox_m[0], bbox_m[3] - bbox_m[1]
    bbox_s = draw.textbbox((0, 0), sub_title, font=font_sub, stroke_width=5) if sub_title else (0, 0, 0, 0)
    sw, sh = bbox_s[2] - bbox_s[0], bbox_s[3] - bbox_s[1]

    pad_x = int(width * 0.05)
    pad_y = int(height * 0.018)
    gap = int(height * 0.016) if sub_title else 0
    box_h = mh + (sh + gap if sub_title else 0) + pad_y * 2
    box_w = min(width - int(width * 0.06), max(mw, sw) + pad_x * 2)
    box_x0 = (width - box_w) // 2
    box_y0 = top_y

    # Translucent dark backdrop strip
    draw.rounded_rectangle(
        [box_x0, box_y0, box_x0 + box_w, box_y0 + box_h],
        radius=18,
        fill=(12, 12, 12, 205),
        outline=(255, 215, 0, 220),
        width=3,
    )

    # Main title: bright yellow (#FFD700) + thick black stroke
    mx = (width - mw) // 2 - bbox_m[0]
    my = box_y0 + pad_y - bbox_m[1]
    draw.text(
        (mx, my),
        main_title,
        font=font_main,
        fill=(255, 215, 0, 255),
        stroke_width=6,
        stroke_fill=(0, 0, 0, 255),
    )

    # Subtitle: crisp white on red accent pill
    if sub_title:
        pill_pad_x = 24
        pill_pad_y = 8
        sx = (width - sw) // 2 - bbox_s[0]
        sy = box_y0 + pad_y + mh + gap - bbox_s[1]
        draw.rounded_rectangle(
            [
                (width - sw) // 2 - pill_pad_x,
                box_y0 + pad_y + mh + gap - pill_pad_y,
                (width + sw) // 2 + pill_pad_x,
                box_y0 + pad_y + mh + gap + sh + pill_pad_y,
            ],
            radius=10,
            fill=(196, 30, 30, 235),
        )
        draw.text(
            (sx, sy),
            sub_title,
            font=font_sub,
            fill=(255, 255, 255, 255),
            stroke_width=4,
            stroke_fill=(0, 0, 0, 255),
        )

    img.save(out_png)


def render_subtitle_overlay(
    text: str,
    width: int,
    height: int,
    font_path: str,
    out_png: Path,
) -> None:
    """Render senior-friendly large yellow-with-black-stroke subtitle (bottom 22% safe area)."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    max_chars = 10 if height >= width else 18
    lines = wrap_subtitle_lines(text, max_chars_per_line=max_chars)
    base_size = int(width * (0.072 if height >= width else 0.044))  # ~78px on 1080w
    font = ImageFont.truetype(font_path, base_size)

    # Shrink slightly if any line exceeds 86% screen width
    target_w = int(width * 0.86)
    while base_size > 36:
        max_lw = max(
            draw.textbbox((0, 0), ln, font=font, stroke_width=6)[2]
            for ln in lines
        )
        if max_lw <= target_w:
            break
        base_size -= 4
        font = ImageFont.truetype(font_path, base_size)

    line_gap = int(base_size * 0.28)
    metrics = [draw.textbbox((0, 0), ln, font=font, stroke_width=6) for ln in lines]
    heights = [b[3] - b[1] for b in metrics]
    total_h = sum(heights) + line_gap * (len(lines) - 1)

    # Center vertically around bottom 22% (y = 0.78 * height)
    center_y = int(height * 0.78)
    cur_y = center_y - total_h // 2

    for ln, bbox, lh in zip(lines, metrics, heights):
        lw = bbox[2] - bbox[0]
        x = (width - lw) // 2 - bbox[0]
        y = cur_y - bbox[1]
        draw.text(
            (x, y),
            ln,
            font=font,
            fill=(255, 215, 0, 255),  # #FFD700
            stroke_width=6,
            stroke_fill=(0, 0, 0, 255),
        )
        cur_y += lh + line_gap

    img.save(out_png)


def render_shot_clip(
    shot: dict[str, Any],
    duration: float,
    width: int,
    height: int,
    fps: int,
    out_mp4: Path,
    monochrome: bool = True,
    vintage_film: bool = True,
) -> None:
    """Render a single shot (static image with Ken Burns OR I2V video clip) to standardized MP4."""
    src = Path(shot["file"]).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"Shot file not found: {src}")

    ext = src.suffix.lower()
    is_video = ext in {".mp4", ".mov", ".mkv", ".webm"}
    motion = shot.get("motion", "zoom_in")
    mono_filter = ",hue=s=0" if monochrome else ""
    # Authentic 1970s archival film print pass:
    # 1) vintage optical resolution softness (downscale -> upscale like scanned 1970s 35mm print)
    # 2) faded matte silver-gelatin paper curve (lifted grey blacks, muted highlights)
    # 3) heavy organic animated 35mm film grain + classic old-lens vignette
    vintage_post = (
        f",scale={int(width * 0.58)}:-2:flags=bilinear"
        f",scale={width}:{height}:flags=bicubic"
        ",curves=m='0/0.11 0.30/0.29 0.70/0.71 1/0.86'"
        ",noise=alls=22:allf=t+u"
        ",vignette=PI/4"
        if vintage_film
        else ""
    )

    if is_video:
        # Loop gently if I2V clip is shorter than target duration, trim if longer, standardize 9:16
        vf = (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height}{mono_filter}{vintage_post},fps={fps},format=yuv420p"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-stream_loop",
            "-1",
            "-i",
            str(src),
            "-t",
            f"{duration:.3f}",
            "-an",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(out_mp4),
        ]
        run_cmd(cmd, f"Standardize video shot {src.name}")
        return

    # Static image -> upscale 2x first for silky-smooth subpixel Ken Burns zoompan
    frames = max(1, int(round(duration * fps)))
    up_w = int(width * 2)
    up_h = int(height * 2)

    if motion == "zoom_out":
        # 由近及远：122% -> 100%
        z_expr = f"max(1.0,1.22-0.22*on/{frames})"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif motion == "pan_right":
        # 向右缓慢平移（18% 行程）
        z_expr = "1.18"
        x_expr = f"(iw-iw/zoom)*on/{frames}"
        y_expr = "ih/2-(ih/zoom/2)"
    elif motion == "pan_left":
        # 向左缓慢平移（18% 行程）
        z_expr = "1.18"
        x_expr = f"(iw-iw/zoom)*(1-on/{frames})"
        y_expr = "ih/2-(ih/zoom/2)"
    elif motion == "tilt_up":
        # 由下往上缓慢摇镜
        z_expr = "1.18"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = f"(ih-ih/zoom)*(1-on/{frames})"
    elif motion == "tilt_down":
        # 由上往下缓慢摇镜
        z_expr = "1.18"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = f"(ih-ih/zoom)*on/{frames}"
    elif motion == "none":
        z_expr = "1.0"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    else:  # default zoom_in (由远及近：100% -> 122%)
        z_expr = f"min(1.22,1.0+0.22*on/{frames})"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"

    vf = (
        f"scale={up_w}:{up_h}:force_original_aspect_ratio=increase,"
        f"crop={up_w}:{up_h}{mono_filter},"
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={width}x{height}:fps={fps}"
        f"{vintage_post},format=yuv420p"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(src),
        "-t",
        f"{duration:.3f}",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        str(out_mp4),
    ]
    run_cmd(cmd, f"Render Ken Burns shot {src.name}")


def concat_shots_with_transitions(
    shot_files: list[Path],
    shot_durations: list[float],
    transitions: list[str],
    fade_dur: float,
    out_mp4: Path,
) -> None:
    """Stitch standardized shot MP4s using xfade (0.5s dissolve) or hard cut."""
    if len(shot_files) == 1:
        shutil.copy2(shot_files[0], out_mp4)
        return

    inputs: list[str] = []
    for sf in shot_files:
        inputs.extend(["-i", str(sf)])

    filter_parts: list[str] = []
    prev_label = "[0:v]"
    running_dur = shot_durations[0]

    for i in range(1, len(shot_files)):
        trans = transitions[i - 1]
        cur_label = f"[{i}:v]"
        out_label = f"[v{i}]"
        if trans == "fade":
            offset = max(0.0, running_dur - fade_dur)
            filter_parts.append(
                f"{prev_label}{cur_label}xfade=transition=fade:duration={fade_dur:.3f}:offset={offset:.3f}{out_label}"
            )
            running_dur = running_dur + shot_durations[i] - fade_dur
        else:
            filter_parts.append(f"{prev_label}{cur_label}concat=n=2:v=1:a=0{out_label}")
            running_dur = running_dur + shot_durations[i]
        prev_label = out_label

    filter_script = ";\n".join(filter_parts)
    with tempfile.NamedTemporaryFile("w", suffix=".ffscript", delete=False, encoding="utf-8") as tf:
        tf.write(filter_script)
        script_path = Path(tf.name)

    try:
        cmd = [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex_script",
            str(script_path),
            "-map",
            prev_label,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(out_mp4),
        ]
        run_cmd(cmd, "Stitch shots with transitions")
    finally:
        script_path.unlink(missing_ok=True)


def composite_overlays_and_audio(
    base_video: Path,
    audio_path: Path,
    overlays: list[tuple[Path, float, float]],
    total_duration: float,
    out_mp4: Path,
) -> None:
    """Overlay cover banner + timed subtitles and mux Seed Audio 1.5 track."""
    inputs = ["-i", str(base_video), "-i", str(audio_path)]
    filter_parts: list[str] = []
    prev_label = "[0:v]"

    for idx, (png_path, start, end) in enumerate(overlays):
        inputs.extend(["-i", str(png_path)])
        in_idx = idx + 2
        out_label = f"[ov{idx}]"
        filter_parts.append(
            f"{prev_label}[{in_idx}:v]overlay=0:0:enable='between(t,{start:.3f},{end:.3f})'{out_label}"
        )
        prev_label = out_label

    cmd = ["ffmpeg", "-y", *inputs]
    script_path: Path | None = None
    if filter_parts:
        with tempfile.NamedTemporaryFile("w", suffix=".ffscript", delete=False, encoding="utf-8") as tf:
            tf.write(";\n".join(filter_parts))
            script_path = Path(tf.name)
        cmd.extend(["-filter_complex_script", str(script_path), "-map", prev_label, "-map", "1:a"])
    else:
        cmd.extend(["-map", "0:v", "-map", "1:a"])

    cmd.extend(
        [
            "-t",
            f"{total_duration:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ]
    )
    try:
        run_cmd(cmd, "Composite overlays and mux audio")
    finally:
        if script_path:
            script_path.unlink(missing_ok=True)


def extract_qa_frames(video_path: Path, total_duration: float, qa_dir: Path) -> list[Path]:
    qa_dir.mkdir(parents=True, exist_ok=True)
    timestamps = [
        ("qa_01_cover.png", min(1.5, max(0.2, total_duration * 0.05))),
        ("qa_02_mid.png", total_duration * 0.50),
        ("qa_03_climax.png", total_duration * 0.85),
    ]
    out_files: list[Path] = []
    for fname, ts in timestamps:
        out_img = qa_dir / fname
        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            f"{ts:.3f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            str(out_img),
        ]
        run_cmd(cmd, f"Extract QA frame {fname}")
        out_files.append(out_img)
    return out_files


def export_clean_srt(subtitles: list[dict[str, Any]], out_srt: Path) -> None:
    """Export clean Simplified Chinese SRT file ready for direct import into Jianying/CapCut."""
    def fmt_ts(sec: float) -> str:
        ms = int(round(max(0.0, sec) * 1000))
        h = ms // 3600000
        ms %= 3600000
        m = ms // 60000
        ms %= 60000
        s = ms // 1000
        ms %= 1000
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines: list[str] = []
    idx = 1
    for sub in subtitles:
        txt = re.sub(r"<[^>]+>", "", str(sub.get("text", ""))).strip()
        if not txt:
            continue
        s_t = parse_timestamp(sub["start"])
        e_t = parse_timestamp(sub["end"])
        if e_t <= s_t:
            continue
        lines.append(f"{idx}\n{fmt_ts(s_t)} --> {fmt_ts(e_t)}\n{txt}\n")
        idx += 1
    out_srt.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render retro-drama-director MP4 video.")
    parser.add_argument("--project", required=True, help="Path to project.json")
    parser.add_argument("--output", help="Override output MP4 path")
    parser.add_argument("--font", help="Override Chinese font path")
    parser.add_argument("--burn-subtitles", action="store_true", help="Burn subtitles into video (default: off, export SRT for Jianying)")
    parser.add_argument("--burn-cover", action="store_true", help="Burn 3.5s cover banner into video (default: off, edit in Jianying)")
    args = parser.parse_args()

    project_path = Path(args.project).expanduser().resolve()
    cfg = json.loads(project_path.read_text(encoding="utf-8"))
    base_dir = project_path.parent

    width = int(cfg.get("width", 1080))
    height = int(cfg.get("height", 1920))
    fps = int(cfg.get("fps", 30))
    fade_dur = float(cfg.get("fade_duration", 0.5))
    font_path = find_font(args.font or cfg.get("font"))

    audio_path = Path(cfg["audio"]).expanduser()
    if not audio_path.is_absolute():
        audio_path = (base_dir / audio_path).resolve()
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    audio_dur = probe_duration(audio_path)

    out_mp4 = Path(args.output).expanduser().resolve() if args.output else (base_dir / cfg.get("output", "final_video.mp4")).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    shots = cfg.get("shots", [])
    if not shots:
        raise ValueError("project.json must define at least one shot in 'shots'.")

    # Compute per-shot durations, adjusting last shot to match exact audio duration
    transitions: list[str] = []
    raw_durations: list[float] = []
    for i, s in enumerate(shots):
        start_s = parse_timestamp(s["start"])
        end_s = parse_timestamp(s["end"])
        dur = max(1.0, end_s - start_s)
        raw_durations.append(dur)
        if i < len(shots) - 1:
            transitions.append(s.get("transition", "fade"))

    # Add fade_dur compensation for xfade overlaps so total stitched duration >= audio_dur
    shot_durations: list[float] = []
    for i, d in enumerate(raw_durations):
        extra = fade_dur if (i < len(shots) - 1 and transitions[i] == "fade") else 0.0
        shot_durations.append(d + extra)

    stitched_est = sum(shot_durations) - sum(fade_dur for t in transitions if t == "fade")
    if stitched_est < audio_dur:
        shot_durations[-1] += (audio_dur - stitched_est) + 0.2

    # Resolve subtitles (priority: srt_file > inline subtitles > timeline_script)
    subtitles = cfg.get("subtitles", [])
    if cfg.get("srt_file"):
        srt_path = Path(cfg["srt_file"]).expanduser()
        if not srt_path.is_absolute():
            srt_path = (base_dir / srt_path).resolve()
        if srt_path.exists():
            subtitles = parse_srt_file(srt_path)
    if not subtitles and cfg.get("timeline_script"):
        ts_path = Path(cfg["timeline_script"]).expanduser()
        if not ts_path.is_absolute():
            ts_path = (base_dir / ts_path).resolve()
        subtitles = parse_seed_audio_timeline(ts_path)

    burn_subtitles = bool(args.burn_subtitles or cfg.get("burn_subtitles", False))
    burn_cover = bool(args.burn_cover or cfg.get("burn_cover", False))
    monochrome = bool(cfg.get("monochrome", True))
    vintage_film = bool(cfg.get("vintage_film", True))

    # Always export clean Jianying-ready subtitles.srt alongside final video
    out_srt = out_mp4.parent / "subtitles.srt"
    if cfg.get("srt_file"):
        srt_src = Path(cfg["srt_file"]).expanduser()
        if not srt_src.is_absolute():
            srt_src = (base_dir / srt_src).resolve()
        if srt_src.exists() and srt_src.resolve() != out_srt.resolve():
            shutil.copy2(srt_src, out_srt)
    elif subtitles:
        export_clean_srt(subtitles, out_srt)

    work_dir = Path(tempfile.mkdtemp(prefix="retro_drama_render_"))
    try:
        shot_clips: list[Path] = []
        for idx, (shot, dur) in enumerate(zip(shots, shot_durations)):
            s_copy = dict(shot)
            p = Path(s_copy["file"]).expanduser()
            if not p.is_absolute():
                p = (base_dir / p).resolve()
            s_copy["file"] = str(p)
            clip_path = work_dir / f"shot_{idx+1:02d}.mp4"
            print(f"[render] Shot {idx+1}/{len(shots)} ({dur:.2f}s, {s_copy.get('motion', 'zoom_in')})...")
            render_shot_clip(
                s_copy, dur, width, height, fps, clip_path,
                monochrome=monochrome, vintage_film=vintage_film,
            )
            shot_clips.append(clip_path)

        stitched_mp4 = work_dir / "stitched.mp4"
        print("[render] Stitching shots with transitions...")
        concat_shots_with_transitions(shot_clips, shot_durations, transitions, fade_dur, stitched_mp4)

        overlays: list[tuple[Path, float, float]] = []
        cover = cfg.get("cover")
        if burn_cover and cover and cover.get("main_title"):
            cover_png = work_dir / "cover_overlay.png"
            render_cover_overlay(
                cover["main_title"],
                cover.get("sub_title", ""),
                width,
                height,
                font_path,
                cover_png,
            )
            overlays.append((cover_png, 0.0, float(cover.get("duration", 3.5))))

        if burn_subtitles:
            for idx, sub in enumerate(subtitles):
                txt = str(sub.get("text", "")).strip()
                if not txt:
                    continue
                s_t = parse_timestamp(sub["start"])
                e_t = parse_timestamp(sub["end"])
                if e_t <= s_t:
                    continue
                sub_png = work_dir / f"sub_{idx+1:03d}.png"
                render_subtitle_overlay(txt, width, height, font_path, sub_png)
                overlays.append((sub_png, s_t, e_t))

        print(f"[render] Compositing {len(overlays)} overlays + muxing audio ({audio_dur:.2f}s)...")
        composite_overlays_and_audio(stitched_mp4, audio_path, overlays, audio_dur, out_mp4)

        qa_dir = out_mp4.parent / "qa_frames"
        qa_files = extract_qa_frames(out_mp4, audio_dur, qa_dir)
        print(f"[done] Rendered video: {out_mp4}")
        if out_srt.exists():
            print(f"[done] Jianying SRT: {out_srt}")
        print(f"[done] QA frames: {', '.join(str(f) for f in qa_files)}")
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
