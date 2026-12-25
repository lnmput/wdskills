"""Offline regression tests. No generation API, no writes to the channel."""
import json
from unittest.mock import patch
import episode
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from episode import delivery, voice, register

GOOD = """1
00:00:00,100 --> 00:00:03,500
旧时光档案局，第六份档案。

2
00:00:04,000 --> 00:00:06,500
小时候怎么包书皮

3
00:00:07,000 --> 00:00:10,000
开学第一天，先包书皮。
"""
FAST = """1
00:00:00,080 --> 00:00:02,600
旧时光档案局，第六份档案。

2
00:00:03,280 --> 00:00:07,320
第一次学骑大梁自行车，您是怎么从横梁底下掏过去的？

3
00:00:07,560 --> 00:00:11,800
左脚踩着脚蹬子，右脚在地上蹬两下，人就跟着车往前滑。
"""

class TestEpisode(unittest.TestCase):
    def test_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            index = Path(tmp)/'episodes.md'
            index.write_text('006 旧题')
            self.assertTrue(register('007 包书皮', index))
            self.assertFalse(register('007 包书皮', index))
            self.assertFalse(register('007 修改版', index))
            self.assertEqual(index.read_text(),'006 旧题\n007 包书皮\n')
            with self.assertRaises(ValueError):
                register('008 主题\n009 错误', index)

    def test_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name in ['配音','字幕']:
                (d/name).mkdir()
            with wave.open(str(d/'配音/旁白.wav'),'wb') as w:
                w.setparams((1,2,8000,0,'NONE','NONE'))
                w.writeframes(bytes(12*16000))
            srt = d/'字幕/完整字幕.srt'
            ledger = d/'预算.json'
            def budget(*args):
                return subprocess.run([sys.executable,str(Path(__file__).with_name('drawing_budget.py')),
                    str(ledger),*args],capture_output=True).returncode
            self.assertEqual(budget('init','60','2'),0)
            srt.write_text(FAST)
            self.assertNotEqual(budget('reserve','首图'),0)
            self.assertEqual(json.loads(ledger.read_text())['used'],0)
            srt.write_text(GOOD.replace('07,000','09,000').replace('10,000','12,000'))
            with self.assertRaises(ValueError):
                voice(d)
            srt.write_text(GOOD)
            self.assertEqual(budget('reserve','首图'),0)
            self.assertNotEqual(budget('reserve','跳过复核'),0)
            self.assertNotEqual(budget('review','pass','未指定图'),0)
            self.assertEqual(budget('review','pass','检查手脚和车架连接','--image',
                str(Path(__file__).resolve().parent.parent/'assets/title-001.png')) != 0, True)
            import shutil
            shutil.copy(Path(__file__).resolve().parent.parent/'assets/title-001.png',d/'test.png')
            self.assertEqual(budget('review','pass','手持照片，手腕与袖口连续','--image','test.png'),0)
            self.assertNotEqual(budget('reserve','多格','--count','2'),0)
            self.assertEqual(budget('reserve','下一张'),0)
            self.assertEqual(budget('review','fail','模拟多余鞋子','--image','test.png'),0)
            self.assertNotEqual(budget('review','pass','改判','--image','test.png'),0)
            self.assertEqual(budget('review','excluded','删除该镜头'),0)
            self.assertEqual(json.loads(ledger.read_text())['used'],2)
            self.assertNotEqual(budget('reserve','额外'),0)
            with self.assertRaisesRegex(ValueError,'交付目录'):
                delivery(d)

    def test_parallel_budget_and_voice_waiver(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)/'007 测试'
            d.mkdir()
            for name in ['配音','字幕']:
                (d/name).mkdir()
            with wave.open(str(d/'配音/旁白.wav'),'wb') as w:
                w.setparams((1,2,8000,0,'NONE','NONE'))
                w.writeframes(bytes(12*16000))
            srt = d/'字幕/完整字幕.srt'
            srt.write_text(FAST)
            # Without waiver, voice() fails on FAST
            with self.assertRaises(ValueError):
                voice(d)
            with patch.object(episode, 'ROOT', d.parent), patch.object(sys, 'argv', ['episode','waive-voice',d.name]):
                with self.assertRaises(ValueError):
                    episode.main()  # short pause remains invalid
                fast = FAST.replace('07,560','07,720')
                srt.write_text(fast)
                episode.main()
            self.assertAlmostEqual(voice(d), 12.0, places=2)
            srt.write_text(fast + ' ')
            with self.assertRaises(ValueError):
                voice(d)
            srt.write_text(fast)
            wav = d/'配音/旁白.wav'
            data = wav.read_bytes()
            wav.write_bytes(data[:-1] + bytes([1]))
            with self.assertRaises(ValueError):
                voice(d)
            wav.write_bytes(data)

            ledger = d/'预算.json'
            def budget(*args):
                return subprocess.run([sys.executable,str(Path(__file__).with_name('drawing_budget.py')),
                    str(ledger),*args],capture_output=True).returncode
            self.assertEqual(budget('init','60','4'),0)
            self.assertEqual(budget('reserve','并行01'),0)
            # Sequential reserve still blocked while pending
            self.assertNotEqual(budget('reserve','未带parallel'),0)
            self.assertNotEqual(budget('reserve','抢跑','--parallel'),0)
            (d/'anchor.png').write_bytes(b'anchor')
            self.assertEqual(budget('review','pass','锚点通过','--image','anchor.png'),0)
            self.assertEqual(budget('reserve','并行02','--parallel'),0)
            self.assertEqual(budget('reserve','并行03','--parallel'),0)
            import shutil
            shutil.copy(Path(__file__).resolve().parent.parent/'assets/title-001.png',d/'a.png')
            shutil.copy(Path(__file__).resolve().parent.parent/'assets/title-001.png',d/'b.png')
            # Review #2 first by index
            self.assertEqual(budget('review','pass','核对第二张','--image','b.png','--index','2'),0)
            # Reviewing already passed #2 must fail
            self.assertNotEqual(budget('review','pass','重复','--image','b.png','--index','2'),0)
            self.assertEqual(budget('review','fail','测试失败','--image','a.png','--index','3'),0)
            self.assertNotEqual(budget('reserve','失败后抢跑','--parallel'),0)
            self.assertEqual(budget('review','excluded','弃用第三张','--index','3'),0)
            self.assertEqual(json.loads(ledger.read_text())['used'],3)

    def test_build_episode_and_qc_sheet(self):
        from PIL import Image
        import argparse
        from build_episode import build_body_srt, build_shots_data, parse_srt
        from qc_sheet import make_qc_sheet, TILE_W, TILE_H
        from studio import subtitles

        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            # 1. Test long-cue splitting matches studio.subtitles() 2-row constraint
            full_srt = d / 'full.srt'
            body_srt = d / 'body.srt'
            full_srt.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\n旧时光档案局，第七份档案。\n\n"
                "2\n00:00:02,500 --> 00:00:04,500\n家里第一台电视机。\n\n"
                "3\n00:00:05,000 --> 00:00:12,000\n八十年代初，一台十二寸黑白电视要三四百块钱，普通职工一个月才挣三四十块呢。\n\n"
                "4\n00:00:12,500 --> 00:00:15,000\n光有钱不够，还得有电视票。\n",
                encoding='utf-8',
            )
            cues = build_body_srt(full_srt, body_srt)
            self.assertGreaterEqual(len(cues), 3)
            # Verify studio.subtitles accepts the generated SRT without raising
            subtitles(argparse.Namespace(srt=body_srt, font=None), 1080)

            # 2. Test auto shots.json generation
            img1 = d / '01.jpg'
            img2 = d / '02.jpg'
            Image.new('RGB', (756, 1344), (120, 90, 70)).save(img1)
            Image.new('RGB', (756, 1344), (70, 90, 120)).save(img2)
            shots = build_shots_data('../原画/00_title.png', [img1, img2], parse_srt(full_srt), 16.0)
            self.assertEqual(len(shots), 3)
            self.assertIs(shots[0]['captions'], False)
            self.assertEqual(shots[0]['camera']['type'], 'hold')
            self.assertEqual(shots[1]['transition'], 'dissolve')
            self.assertNotIn('end', shots[-1])

            # 3. Test qc_sheet.py contact sheet creation & dimensions
            qc_jpg = d / 'qc.jpg'
            make_qc_sheet(qc_jpg, [img1, img2], cols=2)
            self.assertTrue(qc_jpg.is_file())
            with Image.open(qc_jpg) as out:
                self.assertEqual(out.size, (2 * TILE_W, TILE_H))

if __name__ == '__main__':
    unittest.main()
