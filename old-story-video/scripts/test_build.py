import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

from PIL import Image
import build_episode as builder
from drawing_budget import digest


class BuildTests(unittest.TestCase):
    def test_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage = root/'stage'
            stage.mkdir()
            (root/'final').write_bytes(b'old')
            (stage/'final').write_bytes(b'new')
            with self.assertRaises(FileNotFoundError):
                builder.publish(stage, [root/'final', root/'missing'])
            self.assertEqual((root/'final').read_bytes(), b'old')

    def test_direct_opening(self):
        from opening import check_opening
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'原画').mkdir()
            (folder/'制作工程').mkdir()
            Image.new('RGB', (1080,1920)).save(folder/'原画/00_title.png')
            full = folder/'full.srt'
            full.write_text('1\n00:00:00,000 --> 00:00:03,450\n一九二九不出手\n\n'
                            '2\n00:00:03,690 --> 00:00:06,230\n你还记得吗\n')
            cues = builder.build_body_srt(full, folder/'body.srt')
            self.assertEqual(len(cues), 2)
            shots = builder.build_shots_data('../原画/00_title.png',[Path('01.jpg')],cues,7)
            self.assertEqual(shots[0]['end'],3.45)
            check_opening(folder, shots)
            for change in [dict(image='../原画/00_raw.jpg'),dict(end=.167),dict(captions=True)]:
                with self.assertRaises(ValueError):
                    check_opening(folder, [dict(shots[0], **change),shots[1]])

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/'007 测试'
            for sub in ['原画','配音','字幕']:
                (folder/sub).mkdir(parents=True)
            with wave.open(str(folder/'配音/旁白.wav'), 'wb') as wav:
                wav.setparams((1,2,8000,0,'NONE','NONE'))
                wav.writeframes(bytes(32000))
            (folder/'字幕/完整字幕.srt').write_text(
                '1\n00:00:00,000 --> 00:00:00,400\n旧时光档案局\n\n'
                '2\n00:00:00,400 --> 00:00:00,800\n题目\n\n'
                '3\n00:00:01,000 --> 00:00:02,000\n正文\n')
            img = folder/'原画/01.png'
            Image.new('RGB', (1080,1920), 'red').save(img)
            Image.new('RGB', (1080,1920), 'blue').save(folder/'原画/00_title.png')
            (folder/'原画/01_old.jpg').touch()
            row = dict(image='原画/01.png', state='pass', sha256=digest(img))
            ledger = folder/'预算.json'
            ledger.write_text(json.dumps(dict(requests=[row,row])))
            with self.assertRaisesRegex(ValueError,'重复'):
                builder.find_body_images(folder)
            ledger.write_text(json.dumps(dict(requests=[row])))
            self.assertEqual(builder.find_body_images(folder), [img.resolve()])
            final = folder/'007-正式成片.mp4'
            master = folder/'007-无字幕母版.mp4'
            with patch.object(builder,'ROOT',root), patch('sys.argv',['build',folder.name]):
                builder.main()
                self.assertNotEqual(digest(final), digest(master))
                previous = digest(final)
                body = folder/'字幕/正文字幕.srt'
                body.write_text(body.read_text().replace('正文','手改字幕'))
                master.unlink()
                builder.main()
                self.assertIn('手改字幕', body.read_text())
                self.assertTrue(master.stat().st_size)
                self.assertNotEqual(previous, digest(final))
