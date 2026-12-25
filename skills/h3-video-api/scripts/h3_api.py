#!/usr/bin/env python3
"""
Zero-dependency Python 3 CLI for the 聚好帧 (H3) Video Platform API.
Uses only Python stdlib (urllib, json, uuid, mimetypes, subprocess).

Environment:
  H3_API_KEY   Required Bearer API key (h3_live_...)
  H3_API_BASE  API base URL (default: https://h3.zhongbiao.cloud/api)
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

DEFAULT_API_BASE = "https://h3.zhongbiao.cloud/api"
TERMINAL_STATUSES = {"succeeded", "failed", "cancelled", "timed_out", "expired"}


def get_base(arg_base: str | None = None) -> str:
    return (arg_base or os.environ.get("H3_API_BASE") or DEFAULT_API_BASE).rstrip("/")


def get_origin(api_base: str) -> str:
    parsed = urllib.parse.urlparse(api_base)
    return f"{parsed.scheme}://{parsed.netloc}"


def get_api_key(required: bool = True) -> str:
    key = (os.environ.get("H3_API_KEY") or "").strip()
    local = Path.home() / ".config/h3/api-key"
    if not key and local.is_file():
        if local.stat().st_mode & 0o077:
            sys.exit("Restrict ~/.config/h3/api-key to mode 600")
        key = local.read_text().strip()
    if required and not key:
        sys.exit("Error: H3_API_KEY environment variable is required (e.g. export H3_API_KEY='h3_live_...').")
    return key


def auth_headers(required: bool = True, extra: dict[str, str] | None = None) -> dict[str, str]:
    headers: dict[str, str] = {"Accept": "application/json"}
    key = get_api_key(required=required)
    if key:
        headers["Authorization"] = f"Bearer {key}"
    if extra:
        headers.update(extra)
    return headers


def open_request(req, timeout):
    if req.has_header("Authorization"):
        if not req.full_url.startswith(DEFAULT_API_BASE + "/"):
            sys.exit("Refusing to send H3 key outside official API")
        auth = req.get_header("Authorization")
        req.remove_header("Authorization")
        req.add_unredirected_header("Authorization", auth)
    return urllib.request.urlopen(req, timeout=timeout)


def request_json(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
    raw_body: bytes | None = None,
    timeout: int = 120,
) -> Any:
    req_headers = dict(headers or {})
    data = raw_body
    if json_body is not None:
        data = json.dumps(json_body).encode("utf-8")
        req_headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
    try:
        with open_request(req, timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return json.loads(body) if body.strip() else {}
    except urllib.error.HTTPError as exc:
        err_text = exc.read().decode("utf-8", errors="replace")
        try:
            err_json = json.loads(err_text)
        except Exception:
            err_json = {"raw": err_text}
        print(json.dumps({"httpStatus": exc.code, "url": url, "error": err_json}, ensure_ascii=False, indent=2), file=sys.stderr)
        sys.exit(1)


def download_file(url: str, out_path: Path, headers: dict[str, str] | None = None, timeout: int = 300) -> dict[str, Any]:
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    try:
        with open_request(req, timeout) as resp, open(out_path, "wb") as fp:
            while True:
                chunk = resp.read(1024 * 256)
                if not chunk:
                    break
                fp.write(chunk)
                total += len(chunk)
    except urllib.error.HTTPError as exc:
        err_text = exc.read().decode("utf-8", errors="replace")
        print(json.dumps({"httpStatus": exc.code, "url": url, "error": err_text}, ensure_ascii=False, indent=2), file=sys.stderr)
        sys.exit(1)
    return {"downloaded": str(out_path.resolve()), "bytes": total}


def encode_multipart(fields: list[tuple[str, str]], files: list[tuple[str, Path]]) -> tuple[bytes, str]:
    ext_mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".m4a": "audio/mp4",
    }
    boundary = f"----H3SkillBoundary{uuid.uuid4().hex}"
    chunks: list[bytes] = []
    for name, value in fields:
        chunks.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
            f"{value}\r\n".encode("utf-8")
        )
    for field_name, file_path in files:
        if not file_path.is_file():
            sys.exit(f"Error: file not found: {file_path}")
        mime = ext_mime.get(file_path.suffix.lower()) or mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        chunks.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{field_name}"; filename="{file_path.name}"\r\n'
            f"Content-Type: {mime}\r\n\r\n".encode("utf-8")
        )
        chunks.append(file_path.read_bytes())
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def probe_video_seconds(paths: list[Path]) -> float:
    total = 0.0
    for path in paths:
        try:
            out = subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    str(path),
                ],
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=15,
            ).strip()
            total += max(0.0, float(out))
        except Exception:
            pass
    return round(total, 2)


def emit(data: Any) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_capabilities(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    headers = auth_headers(required=False)
    caps = request_json("GET", f"{base}/videos/capabilities", headers=headers)
    policy = request_json("GET", f"{base}/videos/upload-policy", headers=headers)
    emit({"capabilities": caps, "uploadPolicy": policy})


def cmd_quote(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    payload: dict[str, Any] = {
        "outputResolution": args.resolution,
        "outputFps": args.fps,
        "duration": args.duration,
        "count": args.count,
        "referenceVideoSeconds": args.ref_video_seconds,
    }
    if args.quality:
        payload["qualityMode"] = args.quality
    res = request_json("POST", f"{base}/videos/quote", headers=auth_headers(required=False), json_body=payload)
    emit(res)


def poll_video(base: str, job_id: str, interval: float, timeout_sec: float) -> dict[str, Any]:
    deadline = time.monotonic() + timeout_sec
    while True:
        res = request_json("GET", f"{base}/videos/{urllib.parse.quote(job_id)}", headers=auth_headers(required=True))
        job = res.get("job", res)
        status = job.get("status")
        print(
            f"[h3] job={job_id} status={status} progress={job.get('progress', 0)}% source={job.get('statusSource', '-')}",
            file=sys.stderr,
        )
        if status in TERMINAL_STATUSES:
            return res
        if time.monotonic() >= deadline:
            sys.exit(f"Error: timed out waiting for job {job_id} (last status={status}).")
        time.sleep(interval)


def cmd_create(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    ref_videos = [Path(p) for p in (args.ref_video or [])]
    ref_images = [Path(p) for p in (args.ref_image or [])]
    ref_audios = [Path(p) for p in (args.ref_audio or [])]
    quality = args.quality
    if ref_videos and quality == "fast":
        sys.exit("Error: qualityMode=fast (Turbo) forbids reference videos. Use --quality high or ultra.")

    ref_seconds = args.ref_video_seconds
    if ref_seconds is None and ref_videos:
        ref_seconds = probe_video_seconds(ref_videos)

    quote_data: dict[str, Any] | None = None
    if args.no_quote:
        sys.exit("Skipping quotes is disabled.")
    else:
        quote_payload: dict[str, Any] = {
            "outputResolution": args.resolution,
            "outputFps": args.fps,
            "duration": args.duration,
            "count": args.count,
            "referenceVideoSeconds": ref_seconds or 0,
        }
        if quality:
            quote_payload["qualityMode"] = quality
        quote_res = request_json("POST", f"{base}/videos/quote", headers=auth_headers(required=True), json_body=quote_payload)
        quote_data = quote_res.get("quote")
        if not quote_data or not all(quote_data.get(k) for k in ("outputKey","qualitySettingsVersion","pricingKey","pricingVersionId")):
            sys.exit("Missing quote fields. No job submitted.")
        if args.dry_run:
            emit(quote_res)
            return

    fields: list[tuple[str, str]] = [
        ("prompt", args.prompt),
        ("mode", args.mode),
        ("outputResolution", args.resolution),
        ("outputFps", args.fps),
        ("duration", str(args.duration)),
        ("aspectRatio", args.aspect_ratio),
        ("count", str(args.count)),
    ]
    if quality:
        fields.append(("qualityMode", quality))
    if args.seed is not None:
        fields.append(("seed", str(args.seed)))
    if args.project_id:
        fields.append(("projectId", args.project_id))
    if quote_data:
        for src_key, dst_key in [
            ("outputKey", "outputKey"),
            ("qualitySettingsVersion", "qualitySettingsVersion"),
            ("pricingKey", "pricingKey"),
            ("pricingVersionId", "pricingVersionId"),
        ]:
            if quote_data.get(src_key):
                fields.append((dst_key, str(quote_data[src_key])))

    files: list[tuple[str, Path]] = []
    if args.start_frame:
        files.append(("startFrame", Path(args.start_frame)))
    if args.end_frame:
        files.append(("endFrame", Path(args.end_frame)))
    for p in ref_images:
        files.append(("referenceImages", p))
    for p in ref_videos:
        files.append(("referenceVideos", p))
    for p in ref_audios:
        files.append(("referenceAudios", p))

    body, content_type = encode_multipart(fields, files)
    idem = args.idempotency_key or str(uuid.uuid4())
    created = request_json(
        "POST",
        f"{base}/videos",
        headers=auth_headers(required=True, extra={"Content-Type": content_type, "Idempotency-Key": idem}),
        raw_body=body,
        timeout=300,
    )
    if not args.wait:
        emit({"idempotencyKey": idem, **created})
        return

    job_id = created["job"]["id"]
    final_res = poll_video(base, job_id, args.interval, args.timeout)
    final_job = final_res.get("job", final_res)
    download_info = None
    if args.out and final_job.get("status") == "succeeded":
        download_info = download_file(
            f"{base}/videos/{urllib.parse.quote(job_id)}/content",
            Path(args.out),
            headers=auth_headers(required=True),
        )
    emit({"idempotencyKey": idem, "job": final_job, **({"download": download_info} if download_info else {})})


def cmd_status(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    emit(request_json("GET", f"{base}/videos/{urllib.parse.quote(args.job_id)}", headers=auth_headers(required=True)))


def cmd_list(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    params = urllib.parse.urlencode(
        {k: v for k, v in {"page": args.page, "limit": args.limit, "status": args.status, "search": args.search}.items() if v}
    )
    emit(request_json("GET", f"{base}/videos?{params}", headers=auth_headers(required=True)))


def cmd_wait(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    final_res = poll_video(base, args.job_id, args.interval, args.timeout)
    final_job = final_res.get("job", final_res)
    download_info = None
    if args.out and final_job.get("status") == "succeeded":
        download_info = download_file(
            f"{base}/videos/{urllib.parse.quote(args.job_id)}/content",
            Path(args.out),
            headers=auth_headers(required=True),
        )
    emit({"job": final_job, **({"download": download_info} if download_info else {})})


def cmd_download(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    info = download_file(
        f"{base}/videos/{urllib.parse.quote(args.job_id)}/content",
        Path(args.out),
        headers=auth_headers(required=True),
    )
    emit(info)


def cmd_cancel(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    res = request_json("POST", f"{base}/videos/{urllib.parse.quote(args.job_id)}/cancel", headers=auth_headers(required=True))
    emit(res)


def cmd_enhance(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    enh_base = f"{base}/video-enhancements"
    selection: dict[str, Any] = {"resolution": args.resolution, "fps": args.fps}
    if args.file and args.dry_run:
        sys.exit("No upload in dry run. Quote an existing --source-job-id instead.")
    if args.file:
        body, content_type = encode_multipart([], [("video", Path(args.file))])
        up = request_json(
            "POST",
            f"{enh_base}/sources",
            headers=auth_headers(required=True, extra={"Content-Type": content_type}),
            raw_body=body,
            timeout=300,
        )
        selection["sourceKind"] = "upload"
        selection["sourceJobId"] = up["source"]["id"]
    elif args.source_job_id:
        selection["sourceJobId"] = args.source_job_id
    else:
        sys.exit("Error: provide either --file <input.mp4> or --source-job-id <gen_job_uuid>.")

    quote_res = request_json("POST", f"{enh_base}/quote", headers=auth_headers(required=True), json_body=selection)
    if args.dry_run:
        emit(quote_res)
        return

    idem = args.idempotency_key or str(uuid.uuid4())
    create_payload = {**selection, "quoteKey": quote_res["quote"]["key"], "idempotencyKey": idem}
    created = request_json("POST", enh_base, headers=auth_headers(required=True), json_body=create_payload)
    job = created["job"]
    if not args.wait:
        emit({"idempotencyKey": idem, "job": job})
        return

    query = "sourceKind=upload" if selection.get("sourceKind") == "upload" else f"sourceJobId={urllib.parse.quote(selection['sourceJobId'])}"
    deadline = time.monotonic() + args.timeout
    while True:
        listing = request_json("GET", f"{enh_base}?{query}", headers=auth_headers(required=True))
        match = next((item for item in listing.get("jobs", []) if item.get("id") == job["id"]), None)
        if match:
            job = match
            print(f"[h3-enhance] job={job['id']} status={job.get('status')} stage={job.get('stage')} progress={job.get('progress')}%", file=sys.stderr)
            if job.get("status") in TERMINAL_STATUSES:
                break
        if time.monotonic() >= deadline:
            sys.exit(f"Error: timed out waiting for enhancement job {job['id']}.")
        time.sleep(args.interval)

    download_info = None
    if args.out and job.get("status") == "succeeded":
        pb = request_json("GET", f"{enh_base}/{urllib.parse.quote(job['id'])}/playback", headers=auth_headers(required=True))
        media_url = pb["url"]
        if media_url.startswith("/"):
            media_url = f"{get_origin(base)}{media_url}"
        download_info = download_file(media_url, Path(args.out))
    emit({"idempotencyKey": idem, "job": job, **({"download": download_info} if download_info else {})})


def cmd_enhance_cancel(args: argparse.Namespace) -> None:
    base = get_base(args.base)
    emit(request_json("POST", f"{base}/video-enhancements/{urllib.parse.quote(args.job_id)}/cancel", headers=auth_headers(required=True)))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="聚好帧 (H3) Video Platform API CLI")
    p.add_argument("--base", help="Override H3_API_BASE URL")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("capabilities", help="Fetch live capabilities and upload policy").set_defaults(func=cmd_capabilities)

    pq = sub.add_parser("quote", help="Quote video generation credits")
    pq.add_argument("--resolution", default="768P", choices=["576P", "768P", "1080p", "2k"])
    pq.add_argument("--fps", default="original", choices=["original", "60"])
    pq.add_argument("--duration", type=int, default=5)
    pq.add_argument("--count", type=int, default=1)
    pq.add_argument("--quality", default="high", choices=["fast", "high", "ultra"])
    pq.add_argument("--ref-video-seconds", type=float, default=0.0)
    pq.set_defaults(func=cmd_quote)

    pc = sub.add_parser("create", help="Quote, submit, and optionally wait/download a video job")
    pc.add_argument("--prompt", required=True)
    pc.add_argument("--mode", default="auto", choices=["auto", "t2va", "fl2va", "ref2va"])
    pc.add_argument("--resolution", default="768P", choices=["576P", "768P", "1080p", "2k"])
    pc.add_argument("--fps", default="original", choices=["original", "60"])
    pc.add_argument("--duration", type=int, default=5)
    pc.add_argument("--aspect-ratio", default="16:9", choices=["auto", "16:9", "1:1", "9:16"])
    pc.add_argument("--count", type=int, default=1)
    pc.add_argument("--quality", default="high", choices=["fast", "high", "ultra"])
    pc.add_argument("--seed", type=int)
    pc.add_argument("--project-id")
    pc.add_argument("--start-frame")
    pc.add_argument("--end-frame")
    pc.add_argument("--ref-image", action="append")
    pc.add_argument("--ref-video", action="append")
    pc.add_argument("--ref-audio", action="append")
    pc.add_argument("--ref-video-seconds", type=float)
    pc.add_argument("--idempotency-key")
    pc.add_argument("--no-quote", action="store_true")
    pc.add_argument("--dry-run", action="store_true", help="Return quote only without submitting")
    pc.add_argument("--wait", action="store_true", help="Poll until completion")
    pc.add_argument("--interval", type=float, default=5.0)
    pc.add_argument("--timeout", type=float, default=900.0)
    pc.add_argument("--out", help="Output MP4 file path (used with --wait)")
    pc.set_defaults(func=cmd_create)

    ps = sub.add_parser("status", help="Get video job status")
    ps.add_argument("job_id")
    ps.set_defaults(func=cmd_status)

    pl = sub.add_parser("list", help="List video jobs")
    pl.add_argument("--page", type=int, default=1)
    pl.add_argument("--limit", type=int, default=20)
    pl.add_argument("--status", default="all")
    pl.add_argument("--search", default="")
    pl.set_defaults(func=cmd_list)

    pw = sub.add_parser("wait", help="Poll a video job until terminal status")
    pw.add_argument("job_id")
    pw.add_argument("--interval", type=float, default=5.0)
    pw.add_argument("--timeout", type=float, default=900.0)
    pw.add_argument("--out", help="Download MP4 here on success")
    pw.set_defaults(func=cmd_wait)

    pd = sub.add_parser("download", help="Download a succeeded video MP4")
    pd.add_argument("job_id")
    pd.add_argument("--out", required=True)
    pd.set_defaults(func=cmd_download)

    px = sub.add_parser("cancel", help="Cancel a queued video job")
    px.add_argument("job_id")
    px.set_defaults(func=cmd_cancel)

    pe = sub.add_parser("enhance", help="Upscale and/or interpolate an uploaded or generated video")
    pe.add_argument("--file", help="Local MP4/MOV file to upload")
    pe.add_argument("--source-job-id", help="Existing H3 generation job ID")
    pe.add_argument("--resolution", default="1080p", choices=["original", "1080p", "2k"])
    pe.add_argument("--fps", default="60", choices=["original", "60"])
    pe.add_argument("--idempotency-key")
    pe.add_argument("--dry-run", action="store_true")
    pe.add_argument("--wait", action="store_true")
    pe.add_argument("--interval", type=float, default=5.0)
    pe.add_argument("--timeout", type=float, default=900.0)
    pe.add_argument("--out", help="Output MP4 file path (used with --wait)")
    pe.set_defaults(func=cmd_enhance)

    pec = sub.add_parser("enhance-cancel", help="Cancel a queued enhancement job")
    pec.add_argument("job_id")
    pec.set_defaults(func=cmd_enhance_cancel)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
