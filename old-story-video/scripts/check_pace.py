"""Check a sentence-level SRT with separate series and title cues."""
import re
import sys
from pathlib import Path

def seconds(value):
    h, m, s = value.replace(',', '.').split(':')
    return int(h)*3600 + int(m)*60 + float(s)

def check(path, duration=None, *, waive_rate=False):
    issues = []
    rows = []
    for block in re.split(r'\n\s*\n', Path(path).read_text(encoding='utf-8-sig').strip()):
        _, times, *lines = block.splitlines()
        start, end = map(seconds, times.split('-->'))
        if not 0 <= start < end or (rows and start < rows[-1][1] - .001):
            raise ValueError(times)
        rows.append((start, end, ''.join(lines)))
    if len(rows) < 3 or not rows[0][2].startswith('旧时光档案局'):
        raise ValueError('请用栏目、标题各占一条，之后为正文的句级字幕')
    if rows[0][0] > 1:
        issues.append('报幕前空白超过 1 秒')
    for i, (a, b, text) in enumerate(rows, 1):
        if not re.search('[一-龥]', text) or re.search('[0-9A-Za-z０-９]', text):
            issues.append(f'第{i}句请用实际中文读音转写数字或外文后复核')
        if i > 1:
            gap = a - rows[i-2][1]
            if gap > 2 or (i == 3 and gap < .3):
                issues.append(f'第{i}句前间隔 {gap:.2f} 秒异常')
        n = len(re.findall('[一-龥]', text))
        if not waive_rate and n >= 8 and n/(b-a) > 4:
            issues.append(f'第{i}句局部过快')
    if duration is not None and not -.1 <= duration-rows[-1][1] <= 3:
        issues.append('字幕末尾与音轨时长不符')
    for label, group in [('栏目', rows[:1]), ('标题', rows[1:2]), ('正文', rows[2:])]:
        count = sum(len(re.findall(r'[一-龥]', r[2])) for r in group)
        rate = count / sum(b-a for a,b,_ in group)
        if not waive_rate and not 3.0 <= rate <= 3.4:
            issues.append(f'{label}超出 3.0–3.4 字/秒')
        print(f'{label} {count}字 {rate:.2f}字/秒', '偏快，复听' if rate > 3.4 else '')
    print(f'标题后间隔 {rows[2][0]-rows[1][1]:.2f}秒')

    for issue in issues:
        print("未通过", issue)
    return not issues

if __name__ == '__main__':
    raise SystemExit(0 if check(sys.argv[1]) else 1)
