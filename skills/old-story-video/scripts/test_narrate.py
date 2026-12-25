import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import narrate
from test_episode import GOOD

class TestNarrate(unittest.TestCase):
    @patch('narrate.ark.ark_key',return_value='offline-test')
    @patch('narrate.subprocess.run')
    def test_local(self, run, key):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            name = '007 测试'
            d = root / name
            for sub in ('配音','字幕','文案'):
                (d/sub).mkdir(parents=True)
            (d/'文案/声音脚本.txt').write_text('[整体要求] [Speakers] [Timeline] 旧时光档案局')
            narrate.run(name, root=root)
            run.assert_not_called()
            def fake(cmd, check):
                self.assertEqual(cmd[-2:], ['--voice','mountain-temple'])
                Path(cmd[3]).touch()
                Path(cmd[3]).with_suffix('.srt').write_text(GOOD)
            run.side_effect = fake
            with patch('episode.voice',return_value=11):
                narrate.run(name, True, root)
            self.assertEqual((d/'字幕/完整字幕.srt').read_text(), GOOD)
            with self.assertRaises(SystemExit):
                narrate.run(name, True, root)
            run.assert_called_once()

if __name__ == '__main__':
    unittest.main()
