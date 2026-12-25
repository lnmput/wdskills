"""Shared opening rules for the episode builder and delivery checks."""
import subprocess
from PIL import Image, ImageChops, ImageStat


def has_intro(text):
    return text.strip().startswith('旧时光档案局')


def check_opening(folder, shots, legacy=False):
    title = folder / '原画/00_title.png'
    if len(shots) < 2 or not title.is_file():
        raise ValueError('缺少题图或正文镜头')
    first, second = shots[:2]
    if (folder / '制作工程' / first['image']).resolve() != title.resolve():
        raise ValueError('首镜必须使用原画/00_title.png，不能用无字底图')
    if first.get('captions') is not False or first.get('camera', {}).get('type') != 'hold':
        raise ValueError('首镜需静止题图并关闭叠字')
    with Image.open(title) as im:
        if im.size != (1080, 1920):
            raise ValueError('片内题图必须为1080×1920')
    if not legacy:
        if not 2.5 <= float(first.get('end', 0)) <= 3.5:
            raise ValueError('题图应展示约3秒（2.5–3.5秒）')
        if second.get('transition') != 'dissolve' or not .2 <= second.get('transition_seconds', .4) <= .3:
            raise ValueError('正文首镜须以约0.25秒叠化进入')
    return title


def check_title_frames(video, title, end):
    # Check the encoded badge and lettering separately from the shared artwork.
    size = (270, 480)
    with Image.open(title) as im:
        ref = im.convert('RGB').resize(size)
    for t in (0, end - .1):
        data = subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),
             '-frames:v','1','-vf','scale=270:480','-pix_fmt','rgb24','-f','rawvideo','-'])
        frame = Image.frombytes('RGB', size, data)
        diff = ImageChops.difference(ref, frame)
        for box in [(0,0,270,480),(40,25,230,70),(12,340,258,445)]:
            if max(ImageStat.Stat(diff.crop(box)).mean) > 8:
                raise ValueError(f'{video.name} 第{t:.2f}秒与本期题图不符')
