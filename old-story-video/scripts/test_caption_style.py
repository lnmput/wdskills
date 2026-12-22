import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from PIL import Image
from caption_style import clean
from studio import subtitles


class CaptionTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(clean("冬至，春天。记得吗？好！"),"冬至春天记得吗？好！")
        self.assertEqual(clean("3.14"), "3.14")

    def test_colors_and_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'正文字幕.srt'
            args = SimpleNamespace(srt=path,font=None)
            path.with_name('字幕重点词.json').write_text(json.dumps(['春天']))
            prefix='1\\n00:00:00,000 --> 00:00:02,000\\n'.replace('\\n','\n')
            path.write_text(prefix+'春天来了。')
            frame=Image.new('RGB',(1080,1920),'white')
            subtitles(args,1080)(frame,1)
            self.assertIsNotNone(frame.getcolors(1000000))
            colors = {c for _,c in frame.getcolors(1000000)}
            self.assertIn((255,218,132),colors)
            self.assertIn((255,249,236),colors)
            self.assertEqual(frame.getpixel((0,0)),(255,255,255))
            self.assertLess(frame.getpixel((0,1919))[0],220)
            path.write_text(prefix+'春'*25)
            with self.assertRaises(ValueError):
                subtitles(args,1080)
