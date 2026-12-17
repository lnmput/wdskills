"""Check a sentence-level SRT with separate series and title cues."""
import re
import sys
from pathlib import Path

def seconds(value):
    h, m, s = value.replace(',', '.').split(':')
    return int(h)*3600 + int(m)*60 + float(s)

def check(path):
    rows = []
    for block in re.split(r'\n\s*\n', Path(path).read_text(encoding='utf-8-sig').strip()):
        _, times, *lines = block.splitlines()
        start, end = map(seconds, times.split('-->'))
        if end <= start:
            raise ValueError(times)
        rows.append((start, end, ''.join(lines)))
    if len(rows) < 3 or not rows[0][2].startswith('旧时光档案局'):
        raise ValueError('请用栏目、标题各占一条，之后为正文的句级字幕')
    for label, group in [('栏目', rows[:1]), ('标题', rows[1:2]), ('正文', rows[2:])]:
        count = sum(len(re.findall(r'[一-龥]', r[2])) for r in group)
        rate = count / sum(b-a for a,b,_ in group)
        print(f'{label} {count}字 {rate:.2f}字/秒', '偏快，复听' if rate > 3.4 else '')
    print(f'标题后间隔 {rows[2][0]-rows[1][1]:.2f}秒')

if __name__ == '__main__':
    check(sys.argv[1])
