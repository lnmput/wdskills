"""Full-source portrait camera, layered illustration, proof sheets and audio cues."""
from concurrent.futures import ThreadPoolExecutor
import errno
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import tempfile
from functools import lru_cache

from caption_style import subtitle_font, clean, overlay_renderer
from PIL import Image, ImageDraw, ImageFont, ImageOps

CURVES = {
    "linear": lambda t: t,
    "ease_in": lambda t: t*t,
    "ease_out": lambda t: 1-(1-t)**2,
    "ease_in_out": lambda t: (1-math.cos(math.pi*t))/2,
}


def number(x, low, high):
    x = float(x)
    if not low <= x <= high:
        raise ValueError(f"{x} 超出范围 {low}–{high}")
    return x


def path_keys(shot, span, fps, camera):
    cfg = shot.get("camera", shot)
    if not isinstance(cfg, dict):
        raise ValueError("camera 需要对象")
    curve = cfg.get("easing", "ease_in_out")
    if cfg.get("type") not in (None, "hold", "push_in", "pull_out", "pan", "tilt"):
        raise ValueError("未知 camera.type，运动方向由起止构图决定")
    if "keyframes" in cfg:
        keys = [(min(span, number(k["at"], 0, span+0.51/fps)), camera(k["view"]),
                 k.get("easing", curve)) for k in cfg["keyframes"]]
        if not keys or keys[0][0] != 0 or any(a[0] >= b[0] for a, b in zip(keys, keys[1:])):
            raise ValueError("关键帧从 0 开始，时间严格递增")
    else:
        start = camera(cfg["from"])
        if cfg.get("type") == "hold" or curve == "hold":
            return [(0, start, "linear")]
        end = camera(cfg["to"])
        lead = number(cfg.get("hold_start", 0), 0, span)
        tail = number(cfg.get("hold_end", 0), 0, span)
        length = number(cfg.get("duration", span-lead-tail), 0, span+0.51/fps)
        if length <= 0 or lead+length+tail > span+0.51/fps:
            raise ValueError("停顿与运动超出镜头时长")
        keys = [(lead, start, curve), (min(span, lead+length), end, curve)]
    for _, _, name in keys:
        if name not in CURVES:
            raise ValueError(f"未知缓动 {name}")
    return keys


def view_at(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, start, _), (b, end, curve) in zip(keys, keys[1:]):
        if t < b:
            u = CURVES[curve]((t-a)/(b-a))
            return tuple(x+(y-x)*u for x, y in zip(start, end))
    return keys[-1][1]


@lru_cache(maxsize=6)
def source(path, alpha=False):
    with Image.open(path) as im:
        out = ImageOps.exif_transpose(im).convert("RGBA" if alpha else "RGB")
        out.load()
        return out


def crop(im, view, size, depth=1, centered=False):
    z, x, y = view
    w = min(im.width, im.height*9/16)/z
    h = w*16/9
    # Keep the layers registered at centre. Transparent foreground may leave the canvas.
    if centered:
        # Legacy zoompan first discards both sides of the source.
        x = .5 if im.width == w else .5+(x-.5)*(w*z-w)/(im.width-w)
        y = .5 if im.height == h else .5+(y-.5)*(h*z-h)/(im.height-h)
    left = (im.width-w)*(.5+(x-.5)*depth)
    top = (im.height-h)*(.5+(y-.5)*depth)
    return im.transform(size, Image.Transform.AFFINE,
                        (w/size[0], 0, left, 0, h/size[1], top), Image.Resampling.BICUBIC)


def plan(data, base, seconds, fps, camera):
    previous = 0
    total = math.ceil(seconds*fps)
    for i, shot in enumerate(data, 1):
        try:
            if i == len(data) and shot.get("end") is not None:
                raise ValueError("最后一镜省略 end")
            stop = total if i == len(data) else round(float(shot["end"])*fps)
            if not previous < stop <= total:
                raise ValueError("出点不递增或超出音轨")
            count = stop-previous
            keys = path_keys(shot, count/fps, fps, camera)
            image = base/shot["image"]
            with Image.open(image) as im:
                w, h = im.size
                if im.getexif().get(274, 1) in (5, 6, 7, 8):
                    w, h = h, w
            pixels = round(min(w, h*9/16)/max(k[1][0] for k in keys))
            if pixels < 1080:
                print(f"镜头 {i} 最窄取景约 {pixels}px，导出需放大")
            layers = []
            for layer in shot.get("layers", []):
                path = base/layer["image"]
                with Image.open(path) as im:
                    if im.size != (w, h) or ("A" not in im.getbands() and "transparency" not in im.info):
                        raise ValueError("图层需要同尺寸透明原画")
                blur = layer.get("blur", [0, 0])
                if len(blur) != 2:
                    raise ValueError("blur 需要起止两个值")
                layers.append((path, number(layer.get("depth", 1), 0, 3),
                               [number(b, 0, 30) for b in blur]))
            effects = set(shot.get("effects", []))
            if effects - {"dust", "snow", "rain", "light"}:
                raise ValueError(f"未知环境效果 {effects}")
            transition = shot.get("transition", "cut")
            if transition not in ("cut", "dissolve", "fade_black"):
                raise ValueError("未知入镜转场")
            fade = 0 if transition == "cut" else round(number(
                shot.get("transition_seconds", .4), 0, count/fps)*fps)
            if transition != "cut" and (fade < 2 or (i == 1 and transition == "dissolve")):
                raise ValueError("转场至少两帧，首镜不能叠化")
            captions = shot.get("captions", True)
            if not isinstance(captions, bool):
                raise ValueError("captions 必须是 true 或 false")
            yield dict(image=image, captions=captions, keys=keys, start=previous, count=count, pixels=pixels,
                       layers=layers, effects=effects, transition=transition, fade=fade)
            previous = stop
        except (OSError, ValueError, TypeError, KeyError, OverflowError) as err:
            raise ValueError(f"镜头 {i} 无效，{err}") from err


def weather(frame, effects, t):
    w, h = frame.size
    unit = w/1080
    draw = ImageDraw.Draw(frame, "RGBA")
    if "light" in effects:
        draw.rectangle((0, 0, w, h), (255, 208, 110, round(9+5*math.sin(t*2.2)+2*math.sin(t*5))))
    rng = random.Random(73)
    for kind in sorted(effects-{"light"}):
        for _ in range({"rain": 210, "snow": 105, "dust": 36}[kind]):
            x, y, d = rng.random(), rng.random(), rng.uniform(.4, 1)
            if kind == "rain":
                x, y = ((x-t*.17*d)%1)*w, ((y+t*.84*d)%1)*h
                draw.line((x, y, x-4*unit, y+35*unit), (224, 234, 243, int(85*d)))
            else:
                speed = .09 if kind == "snow" else -.014
                x = ((x+.022*math.sin(t*d+6*y))%1)*w
                y = ((y+speed*t*d)%1)*h
                r = (4 if kind == "snow" else 2.5)*unit*d
                draw.ellipse((x-r, y-r, x+r, y+r), (255, 250, 230, int(165*d)))


def paint(s, j, size, fps):
    from PIL import ImageFilter
    u = j/max(1, s["count"]-1)
    view = view_at(s["keys"], u*s["count"]/fps)
    frame = crop(source(s["image"]), view, size, centered=s["centered"])
    for path, depth, (a, b) in s["layers"]:
        layer = crop(source(path, True), view, size, depth)
        radius = (a+(b-a)*u)*size[0]/1080
        if radius:
            layer = layer.convert("RGBa").filter(ImageFilter.GaussianBlur(radius)).convert("RGBA")
        frame.paste(layer, mask=layer.getchannel("A"))
    if s["effects"]:
        weather(frame, s["effects"], (s["start"]+j)/fps)
    return frame


def subtitles(args, width):
    if not args.srt:
        return lambda frame, t: None
    font = subtitle_font(width, args.font)
    sidecar = Path(args.srt).with_name('字幕重点词.json')
    words = json.loads(sidecar.read_text(encoding='utf8')) if sidecar.exists() else []
    if not isinstance(words, list) or any(not isinstance(w, str) or not w for w in words):
        raise ValueError('字幕重点词.json 应为非空词语组成的数组')
    paint = overlay_renderer(width, font, words)
    def stamp(code):
        h, m, s = code.replace(",", ".").split(":")
        return 3600*int(h)+60*int(m)+float(s)
    cues = []
    for block in re.split(r"\n\s*\n", args.srt.read_text(encoding="utf-8-sig").strip()):
        lines = block.splitlines()
        if lines and lines[0].isdigit():
            lines.pop(0)
        if len(lines) < 2 or "-->" not in lines[0]:
            raise ValueError("无法解析 SRT")
        start, end = map(stamp, lines[0].split("-->"))
        if end <= start or (cues and cues[-1][1] > start):
            raise ValueError("字幕时间重叠或无效")
        rows = []
        for line in lines[1:]:
            text = clean(line)
            if not text:
                continue
            def fits(part):
                return len(part) <= 12 and font.getlength(part) <= width*.92
            if fits(text):
                rows.append(text)
                continue
            breaks = [i for i in range(1,len(text))
                      if fits(text[:i]) and fits(text[i:]) and text[i] not in "！？!?"]
            if not breaks:
                raise ValueError(f"请拆分 {start}s 处字幕，超过两行")
            at = min(breaks, key=lambda i:abs(2*i-len(text)))
            rows.extend([text[:at],text[at:]])
        if len(rows) > 2:
            raise ValueError(f"请拆分 {start}s 处字幕，超过两行")
        cues.append((start, end, rows))

    def draw(frame, t):
        for a, b, rows in cues:
            if a <= t < b:
                paint(frame, rows)
                return
        paint(frame, ())
    return draw


def sheet(args, shots):
    cols = 2 if len(shots) == 4 else min(len(shots), 3)
    board = Image.new("RGB", (cols*456, math.ceil(len(shots)/cols)*312), "#242623")
    pen = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=15)
    caption = subtitles(args, 144)
    for i, s in enumerate(shots):
        x, y = i%cols*456+6, i//cols*312+8
        for k, j in enumerate((0, s["count"]//2, s["count"]-1)):
            im = paint(s, j, (144, 256), args.fps)
            if s["captions"]:
                caption(im, (s["start"]+j)/args.fps)
            board.paste(im, (x+k*150, y))
        label = f'#{i+1:02}    {s["start"]/args.fps:.2f}s    +{s["count"]/args.fps:.2f}s    {s["pixels"]}px'
        pen.text((x, y+268), label, font=font,
                 fill="#ffa977" if s["pixels"] < 1080 else "#efe5ce")
    with args.output.open("xb") as out:
        board.save(out, "JPEG", quality=94)


def face_sheet(args, data, shots):
    """Pair each marked face with its context, in edit order, without captions."""
    entries = []
    for i, (raw, shot) in enumerate(zip(data, shots), 1):
        cast = raw.get("acting")
        if not isinstance(cast, dict):
            raise ValueError(f"镜头 {i} 缺少 acting 对象，空镜请填 {{}}")
        if args.faces not in cast:
            continue
        role = cast[args.faces]
        if not isinstance(role, dict) or "face" not in role:
            raise ValueError(f"镜头 {i} 的 {args.faces} 缺少 face，脸不可见时填 null")
        face = role["face"]
        if face is None:
            continue
        if (not isinstance(face, list) or len(face) != 3 or
                not all(type(v) in (float, int) and 0 <= v <= 1 for v in face) or face[2] <= 0):
            raise ValueError(f"镜头 {i} 的 face 应为 [中心横坐标, 中心纵坐标, 正方形边长占画宽比例]")
        entries.append((i, shot, face))
    if not entries:
        raise ValueError(f"没有标注可见脸部的角色：{args.faces}")
    cols = min(4, len(entries))
    board = Image.new("RGB", (cols*322, math.ceil(len(entries)/cols)*234), "#242623")
    pen = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=16)
    for n, (i, shot, (cx, cy, width)) in enumerate(entries):
        j = shot["count"] // 2
        frame = paint(shot, j, (540, 960), args.fps)
        side = max(1, round(width*frame.width))
        left = min(frame.width-side, max(0, round(cx*frame.width-side/2)))
        top = min(frame.height-side, max(0, round(cy*frame.height-side/2)))
        detail = frame.crop((left, top, left+side, top+side))
        x, y = n%cols*322+6, n//cols*234+6
        board.paste(frame.resize((108, 192)), (x, y))
        board.paste(detail.resize((192, 192)), (x+114, y))
        pen.text((x, y+197), f'#{i:02}    {(shot["start"]+j)/args.fps:.2f}s',
                 font=font, fill="#efe5ce")
    with args.output.open("xb") as out:
        board.save(out, "JPEG", quality=94)


def soundtrack(args, seconds):
    cmd = ["-i", str(args.audio)]
    if not args.mix:
        return cmd+["-map", "0:v", "-map", "1:a:0"]
    cues = json.loads(args.mix.read_text(encoding="utf-8"))
    if not isinstance(cues, list) or not cues:
        raise ValueError("mix 需要非空数组")
    filters = []
    for i, cue in enumerate(cues, 2):
        cmd += ["-i", str(args.mix.parent/cue["file"])]
        at = round(number(cue["at"], 0, seconds)*1000)
        gain = number(cue.get("db", -15), -90, 12)
        filters.append(f"[{i}:a:0]asetpts=PTS-STARTPTS,volume={gain}dB,adelay={at}:all=1[a{i}]")
    tracks = "".join(f"[a{i}]" for i in range(2, len(cues)+2))
    filters.append(f"[1:a:0]{tracks}amix=inputs={len(cues)+1}:duration=first:normalize=0,"
                   "alimiter=limit=0.94:level=false:latency=true[mix]")
    return cmd+["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[mix]"]


def produce(args, data, seconds, camera):
    shots = list(plan(data, args.shots.parent, seconds, args.fps, camera))
    legacy = not args.studio and not any(
        shot.keys() & {"camera", "layers", "effects", "transition"} for shot in data)
    for shot in shots:
        shot["centered"] = legacy
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.sheet or args.faces is not None:
        if args.sheet:
            sheet(args, shots)
        else:
            face_sheet(args, data, shots)
        print(args.output)
        return
    size = (360, 640) if args.preview else (1080, 1920)
    caption = subtitles(args, size[0])
    master = getattr(args, "master", None)
    audio_args = soundtrack(args, seconds)
    def open_encoder(target):
        cmd = ["ffmpeg", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{size[0]}x{size[1]}", "-r", str(args.fps), "-i", "pipe:0",
               *audio_args, "-c:v", "libx264", "-preset", "veryfast",
               "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "224k",
               "-movflags", "+faststart", str(target)]
        return cmd, subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def commit(src, dst):
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(src, dst)
        except OSError as err:
            if err.errno == errno.EXDEV:
                shutil.move(str(src), str(dst))
            else:
                raise

    with tempfile.TemporaryDirectory(dir=args.output.parent) as folder:
        output = Path(folder)/"render.mp4"
        master_tmp = Path(folder)/"master.mp4" if master else None
        cmd, proc = open_encoder(output)
        m_cmd, master_proc = open_encoder(master_tmp) if master_tmp else (None, None)
        workers = min(os.cpu_count() or 4, 8)
        chunk_size = workers
        with proc, ThreadPoolExecutor(max_workers=workers) as pool:
            try:
                previous = None
                for i, s in enumerate(shots, 1):
                    if s["transition"] == "fade_black":
                        previous = Image.new("RGB", size)
                    fixed = (len({k[1] for k in s["keys"]}) == 1 and not s["effects"]
                             and all(a == b for _, _, (a, b) in s["layers"]))
                    still = paint(s, 0, size, args.fps) if fixed else None
                    still_bytes = still.tobytes() if still is not None else None
                    # Warm source cache before spawning parallel paint tasks
                    if not fixed:
                        source(s["image"])
                        for lpath, _, _ in s["layers"]:
                            source(lpath, True)
                    for start_j in range(0, s["count"], chunk_size):
                        end_j = min(s["count"], start_j+chunk_size)
                        if fixed:
                            batch = [None]*(end_j-start_j)
                        else:
                            batch = list(pool.map(lambda j, sh=s: paint(sh, j, size, args.fps),
                                                  range(start_j, end_j)))
                        for offset, j in enumerate(range(start_j, end_j)):
                            need_fade = j < s["fade"]
                            need_prev = j == s["count"]-1
                            if fixed and not need_fade and not s["captions"]:
                                if need_prev:
                                    previous = still.copy()
                                if master_proc:
                                    master_proc.stdin.write(still_bytes)
                                proc.stdin.write(still_bytes)
                                continue
                            frame = still.copy() if fixed else batch[offset]
                            if need_fade:
                                frame = Image.blend(previous, frame, (j+1)/s["fade"])
                            if need_prev:
                                previous = frame.copy()
                            if master_proc:
                                master_proc.stdin.write(frame.tobytes())
                            if s["captions"]:
                                caption(frame, (s["start"]+j)/args.fps)
                            proc.stdin.write(frame.tobytes())
                    print(f"已渲染 {i}/{len(shots)}", flush=True)
                proc.stdin.close()
                if master_proc:
                    master_proc.stdin.close()
                if proc.wait():
                    raise subprocess.CalledProcessError(proc.returncode, cmd)
                if master_proc and master_proc.wait():
                    raise subprocess.CalledProcessError(master_proc.returncode, m_cmd)
            except BaseException:
                if master_proc:
                    master_proc.kill()
                    master_proc.wait()
                raise
        commit(output, args.output)
        if master_tmp:
            commit(master_tmp, master)
    print(args.output)
    if master:
        print(master)
