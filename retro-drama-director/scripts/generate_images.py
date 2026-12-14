#!/usr/bin/env python3
"""
Retro Drama Director · Volcengine Ark Image Generator (Doubao-Seedream-5.5 / 5.0-flash)
Calls POST https://ark.cn-beijing.volces.com/api/v3/images/generations
using the same ARK_API_KEY configured in ~/.config/retro-drama-director/.env.

Zero third-party dependencies (stdlib only).
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
DEFAULT_IMAGE_MODEL = "doubao-seedream-5-5-261028"
FALLBACK_IMAGE_MODEL = "doubao-seedream-5-0-flash-260915"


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
    merged: dict[str, str] = {}
    candidates = [
        Path.home() / ".config" / "retro-drama-director" / ".env",
        Path.cwd() / ".env",
    ]
    if env_file:
        candidates.append(Path(env_file).expanduser())
    for cand in candidates:
        merged.update(load_dotenv_file(cand))
    for key in ("ARK_API_KEY", "SEED_AUDIO_BASE_URL", "SEEDREAM_MODEL"):
        if os.getenv(key):
            merged[key] = os.environ[key].strip()
    return {
        "api_key": merged.get("ARK_API_KEY", ""),
        "base_url": merged.get("SEED_AUDIO_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
        "model": merged.get("SEEDREAM_MODEL", DEFAULT_IMAGE_MODEL),
    }


def generate_one(
    endpoint: str,
    api_key: str,
    model: str,
    prompt: str,
    size: str,
    out_path: Path,
    watermark: bool = False,
    timeout: int = 180,
) -> Path:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "response_format": "url",
        "watermark": watermark,
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(endpoint, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from {endpoint} (model={model}):\n{err_body}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Network error calling {endpoint}: {e}") from e

    items = result.get("data") or []
    if not items:
        raise RuntimeError(f"No image returned in response: {json.dumps(result, ensure_ascii=False)[:600]}")

    first = items[0]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if first.get("url"):
        with urllib.request.urlopen(urllib.request.Request(first["url"]), timeout=120) as r:
            out_path.write_bytes(r.read())
    elif first.get("b64_json"):
        out_path.write_bytes(base64.b64decode(first["b64_json"]))
    else:
        raise RuntimeError(f"Unexpected image payload: {first}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate storyboard images via Volcengine Ark Seedream API.")
    parser.add_argument("--prompts-json", help="JSON file containing list of {file, prompt} items")
    parser.add_argument("--prompt", help="Single prompt string (requires --output)")
    parser.add_argument("--output", help="Output path for single prompt mode")
    parser.add_argument("--size", default="1440x2560", help="Image size (default: 1440x2560 for 9:16 2K)")
    parser.add_argument("--model", help="Override SEEDREAM_MODEL (default: doubao-seedream-5-5-261028)")
    parser.add_argument("--workers", type=int, default=3, help="Max parallel requests (default: 3)")
    parser.add_argument("--env-file", help="Optional .env path")
    args = parser.parse_args()

    cfg = resolve_config(args.env_file)
    if not cfg["api_key"]:
        print("ERROR: ARK_API_KEY not found in env or ~/.config/retro-drama-director/.env", file=sys.stderr)
        sys.exit(2)

    endpoint = f"{cfg['base_url']}/images/generations"
    model = args.model or cfg["model"]

    tasks: list[tuple[str, Path]] = []
    if args.prompts_json:
        pjson = Path(args.prompts_json).expanduser().resolve()
        items = json.loads(pjson.read_text(encoding="utf-8"))
        for item in items:
            out_p = Path(item["file"]).expanduser()
            if not out_p.is_absolute():
                out_p = (pjson.parent / out_p).resolve()
            tasks.append((item["prompt"], out_p))
    elif args.prompt and args.output:
        tasks.append((args.prompt, Path(args.output).expanduser().resolve()))
    else:
        parser.error("Provide either --prompts-json or both --prompt and --output.")

    print(f"[seedream] Generating {len(tasks)} image(s) via {model} (size={args.size})...")
    errors: list[str] = []

    def _run(pair: tuple[str, Path]) -> str:
        pr, dest = pair
        generate_one(endpoint, cfg["api_key"], model, pr, args.size, dest)
        return f"[done] {dest} ({dest.stat().st_size} bytes)"

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futs = {pool.submit(_run, t): t[1] for t in tasks}
        for fut in concurrent.futures.as_completed(futs):
            dest = futs[fut]
            try:
                print(fut.result())
            except Exception as exc:
                errors.append(f"{dest.name}: {exc}")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
