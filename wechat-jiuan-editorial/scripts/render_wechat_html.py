#!/usr/bin/env python3
"""Render a Markdown article into a WeChat Official Account one-click-copy HTML page (旧案旁白 visual system)."""

import argparse
import html
import re
from pathlib import Path


STRONG_RE = re.compile(r"\*\*(.+?)\*\*")


def format_inline(text: str) -> str:
    escaped = html.escape(text.strip())
    return STRONG_RE.sub(r'<strong style="color: #1A1A1A;">\1</strong>', escaped)


def markdown_to_wechat_blocks(md_text: str) -> tuple[str, list[str]]:
    title = "旧案旁白"
    blocks: list[str] = []
    lines = md_text.splitlines()
    para_buf: list[str] = []

    def flush_para() -> None:
        if not para_buf:
            return
        joined = "".join(line.strip() for line in para_buf)
        blocks.append(f'      <p style="margin: 0 0 18px 0;">{format_inline(joined)}</p>')
        para_buf.clear()

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            flush_para()
            continue
        if line == "---":
            flush_para()
            continue
        if line.startswith("# "):
            flush_para()
            title = line[2:].strip()
            continue
        if line.startswith("## ") or line.startswith("### "):
            flush_para()
            heading = line.lstrip("#").strip()
            blocks.append(
                '      <h2 style="margin: 34px 0 16px 0; padding-left: 11px; border-left: 3px solid #B23426; '
                'font-size: 17px; font-weight: 700; color: #1A1A1A; line-height: 1.4; letter-spacing: 0.5px;">'
                f"{format_inline(heading)}</h2>"
            )
            continue
        para_buf.append(line)

    flush_para()
    return title, blocks


def build_html(
    title: str,
    blocks: list[str],
    issue_no: str,
    brand_name: str,
    brand_tagline: str,
) -> str:
    body_html = "\n\n".join(blocks)
    safe_title = html.escape(title)
    safe_brand = html.escape(brand_name)
    safe_tagline = html.escape(brand_tagline)
    safe_issue = html.escape(issue_no)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{safe_brand} · 公众号排版预览（No.{safe_issue}）</title>
  <style>
    body {{
      margin: 0;
      padding: 32px 16px 64px;
      background: #F4F3EF;
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    }}
    .toolbar {{
      max-width: 640px;
      margin: 0 auto 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: #14171A;
      color: #EFE7D6;
      padding: 12px 18px;
      border-radius: 8px;
      font-size: 14px;
    }}
    .toolbar button {{
      background: #B23426;
      color: #FFF;
      border: none;
      padding: 8px 16px;
      border-radius: 6px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
    }}
    .toolbar button:hover {{
      background: #9B2C1F;
    }}
    .paper {{
      max-width: 640px;
      margin: 0 auto;
      background: #FFFFFF;
      padding: 36px 28px;
      border-radius: 8px;
      box-shadow: 0 2px 14px rgba(0, 0, 0, 0.06);
    }}
    .meta-title {{
      max-width: 640px;
      margin: 0 auto 12px;
      color: #666;
      font-size: 13px;
    }}
  </style>
</head>
<body>
  <div class="toolbar">
    <span>点击右侧按钮，直接去公众号后台 <strong>Cmd+V</strong> 粘贴</span>
    <button id="copyBtn" onclick="copyWechat()">一键复制排版</button>
  </div>
  <div class="meta-title">参考标题：{safe_title}</div>

  <div class="paper">
    <section id="wechat-content" style="font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif; font-size: 15px; line-height: 1.85; letter-spacing: 0.6px; color: #2C2C2C; text-align: justify;">

      <p style="margin: 0 0 24px 0; font-size: 13px; color: #8A8A8A; letter-spacing: 1px;">
        <span style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background-color: #B23426; margin-right: 6px; vertical-align: middle;"></span>{safe_brand} · 档案 No.{safe_issue}
      </p>

{body_html}

      <section style="margin: 32px 0 8px 0; padding-top: 18px; border-top: 1px solid #E8E5DF; text-align: center; font-size: 13px; color: #8A8A8A; line-height: 1.8;">
        <p style="margin: 0 0 4px 0; color: #B23426; font-weight: 600; letter-spacing: 2px;">{safe_brand}</p>
        <p style="margin: 0;">{safe_tagline}</p>
      </section>

    </section>
  </div>

  <script>
    function copyWechat() {{
      const el = document.getElementById('wechat-content');
      const range = document.createRange();
      range.selectNodeContents(el);
      const sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      document.execCommand('copy');
      sel.removeAllRanges();
      const btn = document.getElementById('copyBtn');
      btn.textContent = '已复制，去后台粘贴吧';
      setTimeout(() => {{ btn.textContent = '一键复制排版'; }}, 2500);
    }}
  </script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Markdown to WeChat one-click-copy HTML.")
    parser.add_argument("src", type=Path, help="Input Markdown file")
    parser.add_argument("dst", type=Path, help="Output HTML file")
    parser.add_argument("--issue-no", default="01", help="Archive issue number (e.g. 01, 02)")
    parser.add_argument("--brand", default="旧案旁白", help="Account brand name")
    parser.add_argument("--tagline", default="只讲有史料可查的真实骗局与荒诞奇案", help="Footer tagline")
    args = parser.parse_args()

    md_text = args.src.read_text(encoding="utf-8")
    title, blocks = markdown_to_wechat_blocks(md_text)
    html_out = build_html(title, blocks, args.issue_no, args.brand, args.tagline)
    args.dst.parent.mkdir(parents=True, exist_ok=True)
    args.dst.write_text(html_out, encoding="utf-8")
    print(f"Saved {args.dst} ({len(blocks)} blocks)")


if __name__ == "__main__":
    main()
