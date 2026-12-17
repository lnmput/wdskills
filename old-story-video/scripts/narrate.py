"""Offline preflight by default. Only --send invokes Ark."""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import shutil
from episode import ROOT
import generate_audio as ark


def run(name, send=False, root=ROOT):
    if not ark.ark_key():
        raise SystemExit("没有可用的方舟配置，请检查 ARK_API_KEY 或 ~/.config/volcengine/ark-key")
    ark.voice_reference(ark.MOUNTAIN_TEMPLE)
    for program in ('ffprobe', 'ffmpeg'):
        if not shutil.which(program):
            raise SystemExit("找不到 " + program)
    print(f"本地配置可读，{ark.MODEL}，山神庙参考音可读，未验证线上权限。", flush=True)
    if not name:
        if send:
            raise SystemExit("发送时必须指定期号和标题")
        return
    if not re.fullmatch(r'[0-9]{3} [^/\r\n]+', name):
        raise SystemExit("请填写三位期号、空格和标题")
    folder = root / name
    script = folder / "文案/声音脚本.txt"
    wav = folder / "配音/旁白.wav"
    raw = wav.with_suffix(".srt")
    full = folder / "字幕/完整字幕.srt"
    if any(f.exists() for f in (wav, raw, full)):
        raise SystemExit("已有音轨或字幕，先检查复用，禁止重复提交。")
    text = script.read_text(encoding='utf-8')
    if not all(tag in text for tag in ('[整体要求]', '[Speakers]', '[Timeline]', '旧时光档案局')):
        raise SystemExit("请检查已审声音脚本三段格式与栏目报幕")
    if not full.parent.is_dir() or not wav.parent.is_dir():
        raise SystemExit("请先初始化本期目录")
    if not send:
        print("脚本和路径预检通过，未联网。")
        return
    marker = wav.parent / "方舟请求登记.txt"
    with marker.open("x", encoding="utf-8") as f:
        f.write("已开始调用。若未取得结果，先核实任务状态与用量，禁止自动重发。")
    subprocess.run([sys.executable, str(Path(ark.__file__).resolve()), str(script),
                    str(wav), '--voice', 'mountain-temple'], check=True)
    if not raw.is_file():
        raise SystemExit("已生成 WAV，缺少 SRT，请本地校准，勿重发。")
    with full.open("xb") as f:
        f.write(raw.read_bytes())
    from episode import voice
    print("原速检查通过，仍需试听", voice(folder))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', nargs='?')
    parser.add_argument('--send', action='store_true')
    args = parser.parse_args()
    try:
        run(args.name, args.send)
    except FileExistsError:
        raise SystemExit("已有请求登记或文件，先核对原任务，未覆盖文件。")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"配音流程暂停，勿自动重发。{exc}")
