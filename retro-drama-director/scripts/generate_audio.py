#!/usr/bin/env python3
"""
Retro Drama Director · Seed Audio 1.5 Official API Client (Volcengine Ark)
Calls POST https://ark.cn-beijing.volces.com/api/v3/contents/generations
using ARK_API_KEY from environment or ~/.config/retro-drama-director/.env.

Zero third-party dependencies (stdlib only).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
DEFAULT_MODEL = "doubao-seed-audio-1-5-261128"


def audit_script_pacing(script_text: str, max_rate: float = 3.5) -> tuple[int, float, list[str]]:
    """Audit pure Chinese char speaking rate per [Timeline] cue before spending API credits."""
    in_timeline = False
    line_re = re.compile(r"^(\d{2}:\d{2}(?:\.\d+)?)\s*-\s*(\d{2}:\d{2}(?:\.\d+)?)\s+(.+)$")

    def to_sec(ts: str) -> float:
        m, s = ts.split(":")
        return float(m) * 60.0 + float(s)

    total_cn = 0
    total_speech_s = 0.0
    violations: list[str] = []

    for raw in script_text.splitlines():
        line = raw.strip()
        if line == "[Timeline]":
            in_timeline = True
            continue
        if not in_timeline or not line:
            continue
        m = line_re.match(line)
        if not m:
            continue
        dur = to_sec(m.group(2)) - to_sec(m.group(1))
        rest = m.group(3).strip()
        if rest.startswith("[") or dur <= 0:
            continue
        q = re.search(r"[“\"](.+)[”\"]", rest)
        spoken = q.group(1) if q else rest.split("：", 1)[-1]
        spoken = re.sub(r"<[^>]+>", "", spoken)
        cn = len(re.findall(r"[\u4e00-\u9fff]", spoken))
        if cn == 0:
            continue
        total_cn += cn
        total_speech_s += dur
        rate = cn / dur
        if rate > max_rate:
            violations.append(
                f"  {m.group(1)}-{m.group(2)} ({dur:.1f}s): {cn}字 -> {rate:.2f}字/秒 (上限 {max_rate}) | {spoken[:20]}..."
            )
    avg_rate = (total_cn / total_speech_s) if total_speech_s > 0 else 0.0
    return total_cn, avg_rate, violations


def load_dotenv_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k:
            values[k] = v
    return values


def resolve_config(env_file: str | None = None) -> dict[str, str]:
    """Load config with precedence: process env > --env-file > ./.env > ~/.config/retro-drama-director/.env."""
    merged: dict[str, str] = {}
    candidates = [
        Path.home() / ".config" / "retro-drama-director" / ".env",
        Path.cwd() / ".env",
    ]
    if env_file:
        candidates.append(Path(env_file).expanduser())

    for cand in candidates:
        merged.update(load_dotenv_file(cand))

    for key in ("ARK_API_KEY", "SEED_AUDIO_BASE_URL", "SEED_AUDIO_MODEL"):
        if os.getenv(key):
            merged[key] = os.environ[key].strip()

    return {
        "api_key": merged.get("ARK_API_KEY", ""),
        "base_url": merged.get("SEED_AUDIO_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
        "model": merged.get("SEED_AUDIO_MODEL", DEFAULT_MODEL),
    }


def http_json(
    url: str,
    api_key: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 360,
) -> dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from {url}:\n{err_body}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error calling {url}: {e}") from e


def download_file(url: str, dest: Path, timeout: int = 180) -> None:
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dest.write_bytes(resp.read())


def extract_audio_and_srt(result: dict[str, Any]) -> tuple[str | None, str | None, str | None]:
    """
    Returns (audio_url, audio_base64, srt_url_or_text).
    Supports Volcengine Ark /contents/generations response shapes.
    """
    content = result.get("content") or result.get("data") or result

    audio_url: str | None = None
    audio_b64: str | None = None
    srt_val: str | None = None

    if isinstance(content, dict):
        audios = content.get("audios") or content.get("audio")
        if isinstance(audios, list) and audios:
            first = audios[0]
            if isinstance(first, dict):
                audio_url = first.get("url") or first.get("audio_url")
                audio_b64 = first.get("b64_json") or first.get("base64") or first.get("data")
            elif isinstance(first, str):
                audio_url = first
        elif isinstance(audios, dict):
            audio_url = audios.get("url") or audios.get("audio_url")
            audio_b64 = audios.get("b64_json") or audios.get("base64") or audios.get("data")
        elif isinstance(audios, str):
            audio_url = audios

        # Check subtitle fields
        subs = content.get("subtitles") or result.get("subtitles")
        if isinstance(subs, dict):
            srt_val = subs.get("srt") or subs.get("url") or subs.get("text")
        elif isinstance(subs, list) and subs:
            first_s = subs[0]
            if isinstance(first_s, dict):
                srt_val = first_s.get("url") or first_s.get("text") or first_s.get("content")
            elif isinstance(first_s, str):
                srt_val = first_s
        elif isinstance(subs, str):
            srt_val = subs

        if not srt_val and isinstance(content.get("subtitles.srt"), str):
            srt_val = content["subtitles.srt"]

    return audio_url, audio_b64, srt_val


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate audio via Volcengine Ark Seed Audio 1.5 API.")
    parser.add_argument("--script", required=True, help="Path to Seed Audio 1.5 timeline_script.txt")
    parser.add_argument("--output", required=True, help="Output audio path (e.g. output/day2/audio.wav)")
    parser.add_argument("--srt-output", help="Optional path to save returned SRT subtitles")
    parser.add_argument("--format", default="wav", choices=["wav", "mp3"], help="Audio format (default: wav)")
    parser.add_argument("--model", help="Override SEED_AUDIO_MODEL")
    parser.add_argument("--base-url", help="Override SEED_AUDIO_BASE_URL")
    parser.add_argument("--env-file", help="Optional .env file path")
    parser.add_argument("--no-srt", action="store_true", help="Do not request include=['subtitles.srt']")
    parser.add_argument("--max-rate", type=float, default=3.5, help="Max allowed Chinese chars/sec per cue (default: 3.5)")
    parser.add_argument("--allow-fast", action="store_true", help="Allow calling API even if pacing audit flags fast cues")
    parser.add_argument("--check-only", action="store_true", help="Only run pacing audit without calling the API")
    parser.add_argument("--timeout", type=int, default=360, help="HTTP timeout in seconds (default: 360)")
    args = parser.parse_args()

    script_text = Path(args.script).expanduser().resolve().read_text(encoding="utf-8").strip()
    if not script_text:
        raise ValueError("Script file is empty.")

    total_cn, avg_rate, violations = audit_script_pacing(script_text, max_rate=args.max_rate)
    print(f"[pacing-audit] Spoken Chinese chars: {total_cn}, avg active rate: {avg_rate:.2f} chars/sec")
    if violations:
        print("[pacing-audit] WARNING: Found cues exceeding senior-friendly pacing cap:", file=sys.stderr)
        for v in violations:
            print(v, file=sys.stderr)
        if not args.allow_fast and not args.check_only:
            print(
                "[pacing-audit] Blocked API call to prevent rushed audio. "
                "Trim text or widen timestamps (formula: seconds >= chars/3.0 + 1.0), or pass --allow-fast.",
                file=sys.stderr,
            )
            sys.exit(3)
    if args.check_only:
        sys.exit(1 if violations else 0)

    cfg = resolve_config(args.env_file)
    api_key = cfg["api_key"]
    if not api_key:
        print(
            "ERROR: ARK_API_KEY not found.\n"
            "Configure it in ~/.config/retro-drama-director/.env as:\n"
            '  ARK_API_KEY="your_volcengine_ark_api_key"\n'
            '  SEED_AUDIO_MODEL="doubao-seed-audio-1-5-261128"\n'
            "Or export ARK_API_KEY in your shell.",
            file=sys.stderr,
        )
        sys.exit(2)

    base_url = (args.base_url or cfg["base_url"]).rstrip("/")
    model = args.model or cfg["model"]

    endpoint = f"{base_url}/contents/generations"
    payload: dict[str, Any] = {
        "model": model,
        "content": [{"type": "text", "text": script_text}],
        "output_format": args.format,
    }
    if not args.no_srt:
        payload["include"] = ["subtitles.srt"]

    print(f"[seed-audio] Calling {endpoint} (model={model}, format={args.format})...")
    try:
        result = http_json(endpoint, api_key, payload, timeout=args.timeout)
    except RuntimeError as e:
        if not args.no_srt and "include" in str(e).lower():
            print("[seed-audio] Endpoint rejected 'include'; retrying without subtitles.srt...")
            payload.pop("include", None)
            result = http_json(endpoint, api_key, payload, timeout=args.timeout)
        else:
            raise

    # Handle async task response if returned
    task_id = result.get("id")
    status = str(result.get("status", "")).lower()
    if task_id and status in {"queued", "running", "pending", "processing"}:
        poll_url = f"{base_url}/contents/generations/tasks/{task_id}"
        print(f"[seed-audio] Async task created ({task_id}), polling...")
        deadline = time.time() + args.timeout
        while time.time() < deadline:
            time.sleep(5)
            result = http_json(poll_url, api_key, payload=None, timeout=60)
            status = str(result.get("status", "")).lower()
            print(f"[seed-audio] Status: {status}")
            if status in {"succeeded", "completed", "done"}:
                break
            if status in {"failed", "cancelled", "error"}:
                raise RuntimeError(f"Seed Audio task failed: {json.dumps(result, ensure_ascii=False)}")

    out_audio = Path(args.output).expanduser().resolve()
    out_audio.parent.mkdir(parents=True, exist_ok=True)
    # Save raw API response metadata (without secrets) for debugging
    (out_audio.parent / "seed_audio_response.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    audio_url, audio_b64, srt_val = extract_audio_and_srt(result)
    if audio_url:
        print(f"[seed-audio] Downloading audio to {out_audio}...")
        download_file(audio_url, out_audio)
    elif audio_b64:
        print(f"[seed-audio] Decoding base64 audio to {out_audio}...")
        out_audio.write_bytes(base64.b64decode(audio_b64))
    else:
        raise RuntimeError(
            f"Could not locate audio URL/data in API response. Check {out_audio.parent / 'seed_audio_response.json'}."
        )

    if srt_val:
        srt_dest = (
            Path(args.srt_output).expanduser().resolve()
            if args.srt_output
            else out_audio.with_suffix(".srt")
        )
        if srt_val.startswith("http://") or srt_val.startswith("https://"):
            print(f"[seed-audio] Downloading SRT subtitles to {srt_dest}...")
            download_file(srt_val, srt_dest)
        else:
            srt_dest.write_text(srt_val, encoding="utf-8")
        print(f"[done] SRT saved: {srt_dest}")

    print(f"[done] Audio saved: {out_audio} ({out_audio.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
