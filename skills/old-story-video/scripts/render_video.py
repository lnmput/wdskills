#!/usr/bin/env python3
"""Render a 1080×1920 audiobook MP4 from timed stills and a local audio track."""

import argparse
import json
from math import ceil, isfinite
import os
from pathlib import Path
import subprocess
import tempfile


def duration(audio: Path) -> float:
    seconds = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(audio),
    ], text=True))
    if not isfinite(seconds) or seconds <= 0:
        raise ValueError("无法取得有效音频时长。")
    return seconds


def camera(values) -> tuple[float, float, float]:
    if not isinstance(values, list) or len(values) != 3:
        raise ValueError("from 和 to 必须是 [zoom, x, y] 三个数字。")
    zoom, x, y = map(float, values)
    if not 1 <= zoom <= 4 or not 0 <= x <= 1 or not 0 <= y <= 1:
        raise ValueError("zoom 取 1–4，x 和 y 取 0–1。")
    return zoom, x, y


def render_shot(image: Path, start: tuple, end: tuple, frames: int, fps: int, target: Path) -> None:
    easing = f"(0.5-0.5*cos(PI*on/{max(1, frames - 1)}))"
    zoom, x, y = (f"({a:.8f}+({b-a:.8f})*{easing})" for a, b in zip(start, end))
    filters = (
        "scale=2160:3840:force_original_aspect_ratio=increase,"
        "crop=2160:3840,setsar=1,"
        f"zoompan=z='{zoom}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':"
        f"d={frames}:s=1080x1920:fps={fps},setsar=1,format=yuv420p"
    )
    subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin", "-i", str(image), "-vf", filters,
        "-frames:v", str(frames), "-an", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "20", "-maxrate", "5M", "-bufsize", "10M", str(target),
    ], check=True)


def plan_shots(path: Path, seconds: float, fps: int) -> list[tuple]:
    shots = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(shots, list) or not shots:
        raise ValueError("shots.json 必须是非空镜头数组。")
    total_frames = ceil(seconds * fps)
    previous = 0
    plan = []
    for index, shot in enumerate(shots, start=1):
        is_last = index == len(shots)
        try:
            image = (path.parent / shot["image"]).resolve(strict=True)
            if not image.is_file():
                raise ValueError("image 必须是图片文件。")
            start, end = camera(shot["from"]), camera(shot["to"])
            timecode = shot.get("end")
            if is_last and timecode is not None:
                raise ValueError("最后一镜的 end 请省略或写 null，由音轨决定。")
            last = total_frames if is_last else round(float(timecode) * fps)
            if last <= previous or last > total_frames:
                raise ValueError("出点需要连续递增、每镜至少一帧，且处于音轨范围内。")
        except (KeyError, ValueError, TypeError, OverflowError, OSError) as error:
            raise ValueError(f"镜头 {index} 无效：{error}") from error
        plan.append((image, start, end, last - previous))
        previous = last
    return plan


def render(plan: list[tuple], audio: Path, output: Path, fps: int) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        work = Path(folder)
        files = []
        for index, (image, start, end, frames) in enumerate(plan, 1):
            filename = f"shot-{index:03d}.mp4"
            render_shot(image, start, end, frames, fps, work / filename)
            files.append(f"file '{filename}'")
            print(f"已渲染 {index}/{len(plan)}", flush=True)
        manifest = work / "shots.txt"
        manifest.write_text("\n".join(files) + "\n", encoding="utf-8")
        pending = work / "final.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-f", "concat", "-safe", "1",
            "-i", str(manifest), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "224k",
            "-shortest", "-movflags", "+faststart", str(pending),
        ], check=True)
        os.link(pending, output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shots", type=Path)
    parser.add_argument("audio", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fps", type=int, choices=(24, 30), default=24)
    parser.add_argument("--studio", action="store_true", help="使用完整原画与分层渲染")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sheet", action="store_true", help="仅输出起中止拼版，输出路径改用 .jpg")
    mode.add_argument("--faces", metavar="角色", help="按 acting 标注输出该角色的表情拼版 .jpg")
    mode.add_argument("--preview", action="store_true", help="生成 360×640 审片版")
    parser.add_argument("--srt", type=Path)
    parser.add_argument("--master", type=Path, help="同时导出无字幕母版 .mp4（需配合 --srt，单次渲染双出）")
    parser.add_argument("--font", type=Path)
    parser.add_argument("--mix", type=Path, help="附加音轨 JSON")
    args = parser.parse_args()
    suffix = ".jpg" if args.sheet or args.faces is not None else ".mp4"
    if args.output.exists() or args.output.suffix.lower() != suffix:
        parser.error(f"请指定一个新的 {suffix} 输出路径。")
    if args.master is not None:
        if not args.srt or args.sheet or args.faces is not None or args.preview:
            parser.error("--master 仅可在正式输出时配合 --srt 使用。")
        if args.master.resolve() == args.output.resolve():
            parser.error("母版与正式成片必须使用不同路径。")
        if args.master.exists() or args.master.suffix.lower() != ".mp4":
            parser.error("请为 --master 指定一个新的 .mp4 输出路径。")
    try:
        seconds = duration(args.audio)
        data = json.loads(args.shots.read_text(encoding="utf-8"))
        if not isinstance(data, list) or not data or not all(isinstance(s, dict) for s in data):
            raise ValueError("镜头表应为非空对象数组。")
        if args.studio or args.sheet or args.faces is not None or args.preview or args.srt or args.mix or any(
                s.keys() & {"camera", "layers", "transition", "effects"} for s in data):
            try:
                from studio import produce
            except ModuleNotFoundError as error:
                parser.error(f"{error} 高级渲染请安装 Pillow >= 10.1。")
            produce(args, data, seconds, camera)
            return
        plan = plan_shots(args.shots, seconds, args.fps)
        render(plan, args.audio, args.output, args.fps)
    except (OSError, ValueError, KeyError, TypeError, OverflowError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    print(args.output)


if __name__ == "__main__":
    main()
