"""C 版楷体字幕。保留普通 SRT，金色重点词由同目录 JSON 提供。"""
from functools import lru_cache
from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def subtitle_font(width, custom=None):
    size = round(width * 80 / 1080)
    if custom:
        return ImageFont.truetype(str(custom), size)
    candidates = [Path('/System/Library/Fonts/Supplemental/Kaiti.ttc')]
    candidates.extend(Path('/System/Library/AssetsV2').glob('*Font*/*/AssetData/Kaiti.ttc'))
    for path in candidates:
        if path.is_file():
            return ImageFont.truetype(str(path), size, index=3)
    raise FileNotFoundError('缺少楷体 Kaiti SC Bold，请安装字体或使用 --font')


def clean(text):
    return re.sub('[，。,.](?![0-9])', '', text.strip())


def overlay_renderer(width, font, words):
    scale = width/1080
    stroke = max(1, round(4*scale))

    @lru_cache(maxsize=2)
    def gradient(height):
        top = round(height*.59)
        shade = Image.new('RGBA', (width, height-top))
        pen = ImageDraw.Draw(shade)
        for y in range(shade.height):
            alpha = round(86*min(1, y/(height*.18)))
            pen.line((0,y,width,y), fill=(26,17,12,alpha))
        return shade

    @lru_cache(maxsize=4)
    def overlay(height, rows):
        bg = gradient(height).copy()
        ink = Image.new('RGBA', bg.size)
        draw = ImageDraw.Draw(ink)
        for i,row in enumerate(reversed(rows)):
            x = (width-font.getlength(row))/2
            y = bg.height-round(height*.197)-round(i*106*scale)
            hits = [(row.index(w),w) for w in words if w in row]
            start, word = min(hits, key=lambda h:(h[0],-len(h[1])), default=(0,''))
            for part,color in [(row[:start],'#fff9ec'),(word,'#ffda84'),(row[start+len(word):],'#fff9ec')]:
                if part:
                    draw.text((x,y),part,font=font,anchor='lm',fill=color,
                              stroke_width=stroke,stroke_fill='#211915')
                    x += font.getlength(part)
        shadow = Image.new('RGBA',bg.size,(12,6,1))
        shadow.putalpha(ink.getchannel('A').filter(ImageFilter.GaussianBlur(8*scale)))
        bg.alpha_composite(shadow,(0,round(6*scale)))
        bg.alpha_composite(ink)
        return bg

    def draw(frame, rows):
        layer = overlay(frame.height, tuple(rows)) if rows else gradient(frame.height)
        frame.paste(layer,(0,frame.height-layer.height),layer)
    return draw
