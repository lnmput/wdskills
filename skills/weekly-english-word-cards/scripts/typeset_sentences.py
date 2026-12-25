"""Typeset seven verified sentences on a generated worksheet. Requires Pillow."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCALE = 4


def write_band(page, region, font):
    left, right, top, middle, baseline, bottom = region["lines"]
    if not (0 <= left < right < page.width and 0 <= top < middle < baseline < bottom < page.height):
        raise ValueError(f"书写区坐标超出范围: {region}")
    sentence = region["sentence"].strip()
    if not sentence or not sentence.isascii() or not sentence.isprintable():
        raise ValueError("请使用确认的单行英文例句和英文标点")
    height = (bottom - top + 1) * SCALE
    xheight = baseline - middle
    ratio = SCALE * xheight / (-font.getbbox("x", anchor="ls")[1])
    advance = sum(font.getlength(c) for c in sentence) * ratio
    strip = Image.new("L", (int(advance) + 2 * SCALE, height), 0)
    x = SCALE
    for c in sentence:
        l, t, r, b = font.getbbox(c, anchor="ls")
        if r > l and b > t and c != " ":
            glyph = Image.new("L", (r-l, b-t))
            ImageDraw.Draw(glyph).text((-l, -t), c, font=font, anchor="ls", fill=255)
            ascends = c.isupper() or c.isdigit() or c in "bdfhkltij"
            above = (baseline - top if ascends else xheight) * SCALE
            if not c.isalnum():
                above = max(1, round(-t * ratio))
            below = (bottom-baseline)*SCALE if c in "gjpqyQ" else max(0, round(b*ratio))
            width = max(1, round((r-l)*ratio))
            # Align the two halves separately so a descender cannot move the letter body.
            for a, z, dest, size in [(0, min(-t,b-t), (baseline-top)*SCALE-above, above),
                                     (max(0,-t), b-t, (baseline-top)*SCALE, below)]:
                if z > a and size > 0:
                    piece = glyph.crop((0,a,r-l,z)).resize((width,size), Image.Resampling.LANCZOS)
                    strip.paste(piece, (round(x+l*ratio), dest), piece)
        x += font.getlength(c)*ratio
    ink_width = min(right-left-4, round(strip.width/SCALE))
    if ink_width < strip.width/SCALE * .78:
        raise ValueError(f"例句过长，请扩大书写区或在确认阶段缩短例句: {sentence}")
    mask = strip.resize((ink_width, bottom-top+1), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(page)
    pad = max(2, round(xheight*.32))
    draw.rectangle((left-1,top-pad,right+1,bottom+pad),fill="white")
    for y in (top,middle,baseline,bottom):
        draw.line((left,y,right,y),fill="black",width=max(1,round(xheight*.07)))
    page.paste("black",(left + 2,top,left + 2+ink_width,bottom+1),mask)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet")
    parser.add_argument("regions")
    parser.add_argument("output")
    parser.add_argument("--font", default="/System/Library/Fonts/Supplemental/Futura.ttc")
    args = parser.parse_args()
    page = Image.open(args.sheet).convert("RGB")
    regions = json.loads(Path(args.regions).read_text(encoding="utf-8"))
    if len(regions) != 7:
        parser.error("需要七个书写区")
    font = ImageFont.truetype(args.font, 160)
    for region in regions:
        write_band(page, region, font)
    page.save(args.output, format="PNG")
