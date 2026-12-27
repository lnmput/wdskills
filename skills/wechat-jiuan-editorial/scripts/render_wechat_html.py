#!/usr/bin/env python3
"""Render a Markdown article into a WeChat Official Account one-click-copy HTML page (杨子鳄鱼 v2.0 visual system)."""

import argparse
import html
import re
from pathlib import Path


STRONG_RE = re.compile(r"\*\*(.+?)\*\*")
IMAGE_RE = re.compile(r"^!\[(.*?)\]\((.+?)\)$")


def format_inline(text: str, accent: bool = False) -> str:
    escaped = html.escape(text.strip())
    color = "#3D6B59" if accent else "#1E2220"
    return STRONG_RE.sub(rf'<strong style="color: {color};">\1</strong>', escaped)


def markdown_to_wechat_blocks(md_text: str) -> tuple[str, list[str]]:
    title = "杨子鳄鱼"
    blocks: list[str] = []
    lines = md_text.splitlines()

    para_buf: list[str] = []
    quote_buf: list[str] = []
    list_buf: list[str] = []
    in_footer_interact = False
    footer_buf: list[str] = []

    def flush_para() -> None:
        if not para_buf:
            return
        joined = "".join(line.strip() for line in para_buf)
        if in_footer_interact:
            footer_buf.append(joined)
        else:
            blocks.append(f'      <p style="margin: 0 0 18px 0;">{format_inline(joined)}</p>')
        para_buf.clear()

    def flush_quote() -> None:
        if not quote_buf:
            return
        paras: list[list[str]] = []
        cur: list[str] = []
        for qline in quote_buf:
            if not qline:
                if cur:
                    paras.append(cur)
                    cur = []
            else:
                cur.append(qline)
        if cur:
            paras.append(cur)
        if not paras:
            quote_buf.clear()
            return
        p_html = []
        for idx, p_lines in enumerate(paras):
            mb = "0" if idx == len(paras) - 1 else "10px"
            inner = "<br>".join(format_inline(x) for x in p_lines)
            p_html.append(f'        <p style="margin: 0 0 {mb} 0;">{inner}</p>')
        blocks.append(
            '      <section style="margin: 0 0 22px 0; padding: 14px 18px; background: #F5F7F6; '
            'border-left: 4px solid #3D6B59; color: #1E2220; font-size: 16px; font-weight: 700; line-height: 1.75;">\n'
            + "\n".join(p_html)
            + "\n      </section>"
        )
        quote_buf.clear()

    def flush_list() -> None:
        if not list_buf:
            return
        if in_footer_interact:
            footer_buf.extend(list_buf)
            list_buf.clear()
            return
        items_html = []
        for idx, item in enumerate(list_buf):
            mb = "0" if idx == len(list_buf) - 1 else "8px"
            items_html.append(f'        <p style="margin: 0 0 {mb} 0;">{format_inline(item)}</p>')
        blocks.append(
            '      <section style="margin: 0 0 22px 0; padding: 16px 18px; background: #FAF9F6; '
            'border: 1px solid #EAE6DE; border-radius: 6px; font-size: 15px; line-height: 1.85; color: #363B38;">\n'
            + "\n".join(items_html)
            + "\n      </section>"
        )
        list_buf.clear()

    def flush_all() -> None:
        flush_para()
        flush_quote()
        flush_list()

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            flush_all()
            continue
        if line == "---":
            flush_all()
            continue
        if line == "▽":
            flush_all()
            blocks.append(
                '      <p style="margin: 10px 0 20px 0; text-align: center; color: #3D6B59; '
                'font-size: 14px; letter-spacing: 0.4em;">▽</p>'
            )
            in_footer_interact = True
            continue
        if line.startswith("# "):
            flush_all()
            title = line[2:].strip()
            continue
        img_match = IMAGE_RE.match(line)
        if img_match:
            flush_all()
            alt_text, img_src = img_match.group(1).strip(), img_match.group(2).strip()
            safe_src = html.escape(img_src, quote=True)
            safe_alt = html.escape(alt_text, quote=True)
            caption_html = (
                f'\n        <p style="margin: 8px 0 0 0; font-size: 13px; color: #7A827E; '
                f'text-align: center; line-height: 1.5;">{safe_alt}</p>'
                if alt_text
                else ""
            )
            blocks.append(
                '      <section style="margin: 22px 0 24px 0; text-align: center;">\n'
                f'        <img src="{safe_src}" alt="{safe_alt}" '
                'style="display: block; width: 100%; max-width: 100%; height: auto; '
                'border-radius: 6px; margin: 0 auto;">'
                f"{caption_html}\n"
                "      </section>"
            )
            continue
        if line.startswith("## ") or line.startswith("### "):
            flush_all()
            heading = line.lstrip("#").strip()
            blocks.append(
                '      <section style="margin: 30px 0 18px 0; display: flex; align-items: center;">\n'
                '        <span style="display: inline-block; width: 4px; height: 20px; background: #3D6B59; '
                'margin-right: 10px; border-radius: 2px;"></span>\n'
                '        <span style="font-size: 18px; font-weight: 700; color: #1E2220; letter-spacing: 0.04em;">'
                f"{format_inline(heading)}</span>\n"
                "      </section>"
            )
            continue
        if line.startswith(">"):
            flush_para()
            flush_list()
            quote_buf.append(line[1:].strip())
            continue
        if line.startswith("- ") or line.startswith("* "):
            flush_para()
            flush_quote()
            list_buf.append(line[2:].strip())
            continue
        flush_quote()
        flush_list()
        para_buf.append(line)

    flush_all()

    if footer_buf:
        footer_items = []
        for idx, item in enumerate(footer_buf):
            mb = "0" if idx == len(footer_buf) - 1 else "8px"
            footer_items.append(f'        <p style="margin: 0 0 {mb} 0;">{format_inline(item)}</p>')
        blocks.append(
            '      <section style="margin: 0; padding: 16px 18px; background: #FAF9F6; border-radius: 6px; '
            'font-size: 15px; line-height: 1.85; color: #363B38;">\n'
            + "\n".join(footer_items)
            + "\n      </section>"
        )

    return title, blocks


def build_html(title: str, blocks: list[str], issue_no: str, brand_name: str) -> str:
    body_html = "\n\n".join(blocks)
    safe_title = html.escape(title)
    safe_brand = html.escape(brand_name)
    safe_issue = html.escape(issue_no)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title}</title>
<style>
  body {{ margin: 0; padding: 28px 16px 80px; background: #f3f4f6; font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif; }}
  .toolbar {{ max-width: 680px; margin: 0 auto 18px; display: flex; justify-content: space-between; align-items: center; background: #13161A; color: #fff; padding: 14px 20px; border-radius: 10px; box-shadow: 0 4px 14px rgba(0,0,0,0.08); }}
  .toolbar span {{ font-size: 14px; color: #d0d4d9; }}
  .copy-btn {{ background: #3D6B59; color: #fff; border: none; padding: 9px 18px; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; }}
  .copy-btn:hover {{ background: #2f5647; }}
  .paper {{ max-width: 680px; margin: 0 auto; background: #ffffff; padding: 36px 28px; border-radius: 10px; box-shadow: 0 2px 12px rgba(0,0,0,0.05); }}
</style>
</head>
<body>
  <div class="toolbar">
    <span>{safe_brand} · 微信公众号一键复制排版（第{safe_issue}期）</span>
    <button class="copy-btn" onclick="copyWechat()">一键复制到公众号</button>
  </div>

  <div class="paper">
    <section id="wechat-article" style="font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif; font-size: 16px; line-height: 1.85; color: #262928; letter-spacing: 0.03em; text-align: justify;">

{body_html}

    </section>
  </div>

<script>
function copyWechat() {{
  const el = document.getElementById('wechat-article');
  const range = document.createRange();
  range.selectNodeContents(el);
  const sel = window.getSelection();
  sel.removeAllRanges();
  sel.addRange(range);
  try {{
    document.execCommand('copy');
    const btn = document.querySelector('.copy-btn');
    btn.textContent = '已复制，去公众号粘贴 ✓';
    setTimeout(() => btn.textContent = '一键复制到公众号', 2500);
  }} catch (e) {{
    alert('复制失败，请手动全选正文复制');
  }}
  sel.removeAllRanges();
}}
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Markdown to WeChat one-click-copy HTML (杨子鳄鱼 v2.0).")
    parser.add_argument("src", type=Path, help="Input Markdown file")
    parser.add_argument("dst", type=Path, help="Output HTML file")
    parser.add_argument("--issue-no", default="01", help="Issue number (e.g. 05)")
    parser.add_argument("--brand", default="杨子鳄鱼", help="Account brand name")
    args = parser.parse_args()

    md_text = args.src.read_text(encoding="utf-8")
    title, blocks = markdown_to_wechat_blocks(md_text)
    html_out = build_html(title, blocks, args.issue_no, args.brand)
    args.dst.parent.mkdir(parents=True, exist_ok=True)
    args.dst.write_text(html_out, encoding="utf-8")
    print(f"Saved {args.dst} ({len(blocks)} blocks)")


if __name__ == "__main__":
    main()
