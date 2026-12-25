"""Local checks for 旧时光档案局. Never call external generation services."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import subprocess
from check_pace import check
from opening import check_opening, check_title_frames, has_intro
from drawing_budget import outstanding, digest

ROOT = Path('/Users/yangzie/Documents/xhs/旧时光档案局/内容')
DIRS = ['文案','配音','字幕','原画','制作工程','视频号发布']

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def info(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
        '-show_format','-of','json',str(path)]))

def voice(folder):
    wav = folder/'配音/旁白.wav'
    meta = info(wav)
    require(any(s['codec_type']=='audio' for s in meta['streams']), '缺音轨')
    seconds = float(meta['format']['duration'])
    waiver_file = folder/'配音/语速放行.json'
    srt = folder/'字幕/完整字幕.srt'
    waived = False
    if waiver_file.is_file():
        waiver = json.loads(waiver_file.read_text(encoding='utf-8'))
        waived = (bool(waiver.get('reason', '').strip()) and
                  waiver.get('wav') == digest(wav) and waiver.get('srt') == digest(srt))
        print('沿用本次语速放行' if waived else '放行记录不匹配，重新检查语速')
    require(check(srt, seconds, waive_rate=waived), '语速或停顿未通过，停止出图和交付')
    require(0 < seconds <= 90.05, '超过栏目默认 90 秒，先精简并审稿')
    return seconds

def delivery(folder, root=ROOT):
    require(folder.resolve().parent == root.resolve(), '交付目录不符')
    episode = folder.name[:3]
    duration = voice(folder)
    for name in ['文案/旁白稿.txt','字幕/正文字幕.srt','制作工程/shots.json','验收报告.md',
                 '视频号发布/视频描述.txt','视频号发布/短标题.txt','史料与声明.md','预算.json']:
        require((folder/name).read_text().strip(), '空文件 '+name)
    budget = json.loads((folder/'预算.json').read_text())
    require(0 <= budget['used'] <= budget['plan'], '绘图超预算')
    require(not outstanding(budget), '存在待检或未处理的不合格图片')
    blocked = {r.get('sha256') for r in budget['requests'] if r.get('state')=='excluded'}
    passed = {r['image']:r['sha256'] for r in budget['requests'] if r.get('state')=='pass'}
    shots = json.loads((folder/'制作工程/shots.json').read_text())
    first_line = (folder/'字幕/完整字幕.srt').read_text(encoding='utf-8-sig').strip().splitlines()[2]
    title = check_opening(folder, shots, has_intro(first_line))
    if digest(title) in passed.values():
        raise ValueError('题图与已登记的无字原画完全相同')
    for index, shot in enumerate(shots):
        image = (folder/'制作工程'/shot['image']).resolve()
        require(folder.resolve() in image.parents and image.is_file(), '素材不在交付目录 '+str(image))
        key = str(image.relative_to(folder.resolve()))
        content = digest(image)
        require(content not in blocked, '镜头使用已弃用图片 '+key)
        require(index == 0 or key in passed, '正文图缺少通过记录 '+key)
        require(key not in passed or passed[key]==content, '已审原图被替换 '+key)
    cover = info(folder/'视频号发布/封面_3比4.jpg')['streams'][0]
    require((cover['width'],cover['height'])==(1080,1440),'封面尺寸错误')
    for kind in ['正式成片','无字幕母版']:
        path = folder/f'{episode}-{kind}.mp4'
        check_title_frames(path, title, shots[0]["end"])
        meta = info(path)
        streams = {s['codec_type']:s for s in meta['streams']}
        video, audio = streams['video'], streams['audio']
        require((video['width'], video['height'],video['codec_name'],audio['codec_name'])==
                (1080,1920,'h264','aac'), '成片规格错误')
        for stream in (video,audio):
            require(abs(float(stream['duration'])-duration)<.12, '成片和原声时长不符')
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],check=True)
    print('交付检查通过',folder)

INDEX = Path(__file__).resolve().parents[1] / "episodes.md"

def register(name, index=INDEX):
    if not re.fullmatch(r'[0-9]{3} [^/\r\n]+', name) or not name[4:].strip():
        raise ValueError("无效期号或标题")
    with index.open("r+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        text = f.read()
        for line in text.splitlines():
            if line.startswith(name[:3] + " "):
                if line != name:
                    print("该期已登记，保留原选题，请核对标题", line)
                return False
        f.seek(0, 2)
        f.write(("\n" if text and not text.endswith("\n") else "") + name + "\n")
        f.flush()
        return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['init','voice','verify','waive-voice'])
    parser.add_argument('name', help='三位期号 空格 标题')
    parser.add_argument('--reason', default='用户确认保留当前原速配音', help='waive-voice 时的放行说明')
    args = parser.parse_args()
    if not re.fullmatch(r'[0-9]{3} [^/\n]+',args.name):
        parser.error('请填写如 007 包书皮')
    folder = ROOT/args.name
    if args.action=='init':
        existing = [p for p in ROOT.iterdir() if p.name.startswith(args.name[:3])]
        require(not existing, f'已有同一期，先核对并复用原账本 {existing}')
        folder.mkdir()
        for d in DIRS:
            (folder/d).mkdir()
        print(folder)
    elif args.action=='voice':
        print('原声检查通过',voice(folder))
    elif args.action=='waive-voice':
        require(folder.is_dir() and (folder/'配音').is_dir(), '请先初始化本期目录')
        reason = args.reason.strip()
        require(bool(reason), '请提供放行原因')
        waiver_file = folder/'配音/语速放行.json'
        wav, srt = folder/'配音/旁白.wav', folder/'字幕/完整字幕.srt'
        seconds = float(info(wav)['format']['duration'])
        require(check(srt, seconds, waive_rate=True), '请先修正字幕或停顿')
        record = {'reason': reason, 'wav': digest(wav), 'srt': digest(srt)}
        waiver_file.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf-8')
        print('已记录语速放行', waiver_file)
    else:
        delivery(folder)
        if register(args.name):
            print("已登记", args.name)

if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,IndexError,subprocess.CalledProcessError) as exc:
        raise SystemExit(f'未通过：{exc}')
