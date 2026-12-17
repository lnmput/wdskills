"""Offline regression tests. No generation API, no writes to the channel."""
import json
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

if __name__ == '__main__':
    unittest.main()
