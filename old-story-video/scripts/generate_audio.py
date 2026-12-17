#!/usr/bin/env python3
"""Generate one WAV and an optional timed SRT through Volcengine Ark."""

import argparse
import base64
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ENDPOINT = "https://ark.cn-beijing.volces.com/api/v3/contents/generations"
MODEL = "doubao-seed-audio-1-5-261128"
MOUNTAIN_TEMPLE = Path(__file__).resolve().parents[1] / "assets" / "mountain-temple-narrator.wav"


def ark_key():
    key = os.environ.get("ARK_API_KEY", "").strip()
    if key:
        return key
    path = Path.home() / ".config/volcengine/ark-key"
    if not path.is_file():
        return ""
    stat = path.stat()
    if stat.st_uid != os.getuid() or stat.st_mode & 0o077:
        raise SystemExit("本机 ark-key 文件应仅当前用户可读，未发送请求。")
    key = path.read_text(encoding="utf-8").strip()
    if any(c.isspace() for c in key):
        raise SystemExit("ark-key 应为单行密钥，未发送请求。")
    return key


def voice_reference(path: Path) -> dict:
    suffix = path.suffix.lower().lstrip(".")
    if suffix not in {"wav", "mp3"}:
        raise ValueError("参考音频必须是 WAV 或 MP3。")
    if not 0 < path.stat().st_size <= 15_000_000:
        raise ValueError("参考音频不能为空，且不能超过 15 MB。")
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return {
        "type": "audio_url",
        "role": "reference_audio",
        "audio_url": {"url": f"data:audio/{suffix};base64,{encoded}"},
    }


def generate(prompt: str, key: str, model: str, reference: dict | None = None) -> dict:
    content = [{"type": "text", "text": prompt}]
    if reference is not None:
        content.append(reference)
    payload = {
        "model": model,
        "content": content,
        "output_format": "wav",
        "audio_config": {"sample_rate": 44100},
        "include": ["subtitles.srt"],
    }
    request = Request(
        ENDPOINT, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=540) as response:
            return json.load(response)["content"]
    except HTTPError as error:
        code = ""
        try:
            code = json.load(error).get("error", {}).get("code", "")
        except (ValueError, AttributeError):
            pass
        label = code if isinstance(code, str) and re.fullmatch(r"[\w.:-]{1,100}", code) else ""
        raise SystemExit(f"方舟请求失败（HTTP {error.code} {label}）。请先检查请求或账户权限。") from None
    except (URLError, TimeoutError, ValueError, KeyError):
        raise SystemExit("未收到可用的方舟生成结果。请求状态可能不明，请先核对方舟用量再重试。") from None


def download(url: str, destination: Path) -> None:
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        pending = Path(folder) / "download"
        try:
            with urlopen(url, timeout=90) as response, pending.open("wb") as file:
                shutil.copyfileobj(response, file)
        except (URLError, TimeoutError):
            raise SystemExit("方舟已返回生成结果，但有文件下载失败。请先核对原任务，避免重复提交。") from None
        if not pending.stat().st_size:
            raise SystemExit("方舟产物为空。请先核对原任务。")
        if destination.suffix.lower() == ".wav":
            with pending.open("rb") as file:
                header = file.read(12)
            if header[:4] not in (b"RIFF", b"RF64") or header[8:12] != b"WAVE":
                raise SystemExit("收到的产物不是可识别的 WAV。请核对原任务。")
        os.link(pending, destination)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path, help="新的 .wav 路径；同名 .srt 保存到旁边")
    parser.add_argument("--model", default=MODEL)
    voices = parser.add_mutually_exclusive_group()
    voices.add_argument("--voice", choices=("mountain-temple",), help="用山神庙的合成男旁白作音色参考")
    voices.add_argument("--reference-audio", type=Path, help="使用有权使用的 2–30 秒 WAV 或 MP3")
    args = parser.parse_args()
    subtitles = args.output.with_suffix(".srt")
    if args.output.suffix.lower() != ".wav" or args.output.exists() or subtitles.exists():
        parser.error("请指定新的 .wav 输出路径，旁边也不能有同名 SRT。")
    prompt = args.script.read_text(encoding="utf-8").strip()
    if not prompt:
        parser.error("声音脚本为空。")
    key = ark_key()
    if not key:
        parser.error("缺少 ARK_API_KEY 或本机 ~/.config/volcengine/ark-key，未发送请求。")

    reference_path = MOUNTAIN_TEMPLE if args.voice == "mountain-temple" else args.reference_audio
    try:
        reference = voice_reference(reference_path) if reference_path else None
    except (OSError, ValueError) as error:
        parser.error(str(error))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    content = generate(prompt, key, args.model, reference)
    audios = content.get("audios") or []
    if not audios or not audios[0].get("url"):
        raise SystemExit("方舟未返回音频文件地址。请核对原任务。")
    download(audios[0]["url"], args.output)
    print(args.output, flush=True)
    subtitle_url = next(
        (item["url"] for item in (content.get("subtitles") or [])
         if item.get("format") == "srt" and item.get("url")),
        None,
    )
    if subtitle_url:
        download(subtitle_url, subtitles)
        print(subtitles)
    else:
        print("方舟未返回 SRT，可用试听或转写校准时间。")


if __name__ == "__main__":
    main()
