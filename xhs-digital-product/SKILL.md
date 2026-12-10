---
name: xhs-digital-product
description: Generate a sellable A4 printable PDF digital product and a matching 5-slide 3:4 Xiaohongshu carousel with post copy in one workflow. Supports Track A (self-discipline, deep work, book action checklists) and Track B (elementary study sheets, phonics, math practice).
---

# Xiaohongshu Digital Product & Carousel Studio (All-in-One)

End-to-end production pipeline that turns a topic or a day from a Xiaohongshu content plan into BOTH a commercial A4 printable PDF (`product.pdf`) and a 5-slide 3:4 Xiaohongshu image carousel (`slide_01.png`–`slide_05.png`) plus publish-ready copy, with zero external image generation API dependencies.

## Execution Workflow

### Step 1: Identify Track, Visual System & Output Slug
Classify the request into one track and choose a URL-safe slug (`output/<slug>/`):
- **Track A (效率自律 / 超级个体 / 名著拆解)**:
  - **Visual System**: Swiss International / Editorial Minimalist — high-contrast `#111111` ink on `#FAFAF8` warm paper (`#FFFFFF` for print), single accent `#2563EB` IKB Blue or `#D97706` Safety Amber, crisp `1px` hairline borders, strong typographic hierarchy.
- **Track B (小学一页纸启蒙 / 科学鸡娃)**:
  - **Visual System**: Study-Notes / Warm Educational Grid — soft cream `#FFFDF7` paper, rounded cards, clear Pinyin/four-line grids or inline SVG math/geometry diagrams, warm accent `#059669` Forest Green or `#EA580C` Coral Orange, generous handwriting space.

Read [`references/design-systems.md`](references/design-systems.md) for the exact CSS tokens, A4 `.page` geometry, and 5-slide `1080×1440` layout templates before writing HTML.

*Completion Criterion*: Track (A or B), accent color, URL-safe `output/<slug>/` path, and page outline (Cover + Core Pages + Final Answer/Reflection Page) are determined.

### Step 2: Generate Commercial A4 Printable PDF (`output/<slug>/product.html`)
Write a single self-contained HTML file at `output/<slug>/product.html` designed strictly for A4 printing (`210mm × 297mm`) with zero external CDN, font, or image URLs:
- Enforce `@page { size: A4; margin: 0; }` and fixed A4 `.page` containers (`width: 210mm; height: 297mm; padding: 16mm 15mm; page-break-after: always; overflow: hidden;` with `.page:last-child { page-break-after: auto; }`).
- Use the Chinese-safe font stack: `"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Inter", sans-serif`.
- Build three required sections:
  1. **Cover Page (Page 1)**: Editorial title, target-outcome badge, concise usage instructions, and clean grid summary.
  2. **Core Action / Practice Pages**: Structured checklists (`☐`), daily trackers, or structured exercises with ample whitespace for pen/pencil handwriting and B&W print legibility.
  3. **Answer Key / Reflection Page (Final Page)**: Separated spoiler-free answer key (Track B) or 30-day review & completion sign-off sheet (Track A).

*Completion Criterion*: `output/<slug>/product.html` exists, uses `.page` containers for every A4 sheet, references zero external URLs, and includes all three required sections.

### Step 3: Generate 5-Slide 3:4 Xiaohongshu Carousel (`output/<slug>/slides.html`)
Write a second self-contained HTML file at `output/<slug>/slides.html` containing **exact 5** `.slide` containers, each sized strictly to `width: 1080px; height: 1440px; overflow: hidden;` with safe padding (`72px`), minimum body font size `28px` for mobile readability, and matching Track A or Track B visual tokens:
- **Slide 1 (Cover — Sparse Layout)**: High-impact pain-point headline (max 14 Chinese characters), subtitle badge, and a clean visual preview card of the A4 sheet.
- **Slide 2 (Pain Point vs. Solution — Comparison Layout)**: 2-column contrast of "Before (混乱/无效努力)" vs. "After (一页纸清晰执行)".
- **Slide 3 (Core Framework / Method — Balanced 3–4 Points Layout)**: Break down the core methodology or structure inside the PDF.
- **Slide 4 (Detail Zoom-In — Dense Preview Layout)**: Concrete examples, daily checkboxes, or sample exercises that motivate readers to zoom in and bookmark.
- **Slide 5 (Summary & CTA — Flow/Checklist Layout)**: 3-step usage guide + soft call-to-action prompting readers to save/comment a keyword (compliant with Xiaohongshu anti-external-link rules).

*Completion Criterion*: `output/<slug>/slides.html` exists, contains exactly 5 `.slide` containers (`1080px × 1440px`), uses body text `>= 28px` with `>= 72px` safe padding, and references zero external URLs.

### Step 4: Render PDF & 5 Retina PNG Slides
Ensure `playwright` is resolvable in the workspace (install via `npm i -D playwright` if missing), then run the bundled renderer (resolve `<skill-dir>` to the directory containing this `SKILL.md`):
```bash
node <skill-dir>/scripts/build.mjs output/<slug>
```

The script compiles `product.html` into `product.pdf` and captures all 5 `.slide` elements in `slides.html` into `slide_01.png` through `slide_05.png` at 2x Retina resolution (`2160×2880`).

If the script reports any `.page` or `.slide` overflow warning, tighten spacing or rebalance content in `product.html` / `slides.html` and re-run until zero warnings remain. Visually inspect the generated `slide_01.png`–`slide_05.png` to verify typography, margins, and alignment.

*Completion Criterion*: `product.pdf` and `slide_01.png`–`slide_05.png` exist in `output/<slug>/`, `build.mjs` exits with code `0` and zero overflow warnings, and all 5 PNG slides pass visual inspection.

### Step 5: Deliver Ready-to-Publish Xiaohongshu Copy
Present the final delivery package to the user:
1. Exact file paths for `product.pdf` (for Mianbaoduo / Xiaobaotong upload) and `slide_01.png`–`slide_05.png`.
2. **3 Viral Xiaohongshu Title Options** (each under 20 Chinese characters, high click-through).
3. **Complete Post Body Copy**: Pain-point hook, scannable bullet points, 5–7 relevant hashtags, and a compliant comment/DM auto-reply keyword trigger.

*Completion Criterion*: All 6 output file paths, 3 title options (each `<= 20` chars), and complete post copy with hashtags and keyword trigger are delivered to the user.
