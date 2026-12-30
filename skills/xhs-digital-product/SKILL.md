---
name: xhs-digital-product
description: Generate a sellable A4 printable PDF digital product with dual-platform promotional assets for Xiaohongshu (5-slide 3:4 carousel + post copy) and Xianyu (1:1 marketplace cover + SEO listing copy + SKU pricing + auto-delivery message) in one workflow. Supports Track A (self-discipline, deep work, book checklists) and Track B (elementary study sheets, phonics, math practice).
---

# Omnichannel Digital Product Studio (PDF + Xiaohongshu + Xianyu)

End-to-end production pipeline that turns a topic or a day from a content plan into three ready-to-publish deliverables in `output/<slug>/` with zero external image generation API dependencies:
1. **Commercial Product**: `<真实中文产品名>.pdf` (A4 print-ready, e.g., `一页纸日计划复盘.pdf`, NEVER generic `product.pdf`).
2. **Xiaohongshu Pack**: `xhs_slide_01.png`–`xhs_slide_05.png` (3:4 editorial carousel) + post copy.
3. **Xianyu Pack**: `xianyu_cover.png` (1:1 high-converting square cover; inner gallery reuses `xhs_slide_02.png`–`05.png`) + SEO listing copy, SKU pricing table, and auto-delivery script.

## Execution Workflow

### Step 1: Identify Track, Visual Themes & Output Slug
Classify the request into one track and choose a URL-safe output directory (`output/<slug>/`):
- **Track A (效率自律 / 超级个体 / 名著拆解)**:
  - **Xiaohongshu Theme (Fixed Walnut Brand Master + Warm Editorial Inner Slides)**:
    - **Slide 1 Cover**: Use the permanent fixed photorealistic deep-walnut desk master (`/Users/yangzie/Documents/xhs/一页纸行动实验室/assets/cover_desk_walnut.jpg`, relative path `../../assets/cover_desk_walnut.jpg` from `内容/dayN/`) with bold white + warm-gold (`#FDE047`) headline in the top wood zone, and overlay the actual high-res A4 sheet onto the exact blank paper region (`left: 242.5px; top: 485px; width: 594px; height: 839px; mix-blend-mode: multiply; opacity: 0.93;`) so lighting blends authentically and every post maintains 100% consistent brand grid aesthetics.
    - **Slides 2–5 Inner Pages**: Warm paper editorial (`#F7F4EE` dot-grid paper, `#1C140E` espresso ink, `#B45309` warm amber & `#1D4ED8` cobalt accents).
  - **Xianyu Cover Theme (De-templated High-CTR Desk Paper Close-Up)**: Rotate distinct tactile paper/desk palettes per issue (e.g., warm cream dot-grid + coral red, mint graph paper + forest green, cool slate-blue + cobalt/orange, warm oat paper + burgundy) so consecutive listings NEVER look like cloned batch templates. Use an oversized `>= 80px` 2-line utility headline, 1–2 zoomed-in realistic A4 sheets with handwritten/highlighter details legible in mobile 2-column feeds, and a single clean bottom badge (`bottom >= 64px`). **NEVER** use black/yellow ad top banners, 3-box micro-text footers, or throttle-trigger words (`24H自动秒发`, `拍下秒发网盘`).
- **Track B（「豌豆爸爸」· 幼小衔接 & 小学低年级 1–3 年级单点专项一页纸）**:
  - **Workspace Path**: `/Users/yangzie/Documents/xhs/豌豆爸爸/内容/dayN/`.
  - **Grade Scope, Single-Topic Specialization & Calendar Timing Rule (面向小学低年级 1–3 年级 + 幼小衔接 · 单点专项 + 时间节点借势)**: Do **NOT** limit topics only to Grade 1 — cover the full lower-elementary range (**幼小衔接 + 一年级 / 二年级 / 三年级**), rotating high-search exam pain points across grades (e.g., 一年级 `看图列式`/`比多少`/`最大最小`, 二年级 `乘法口诀易错`/`表内除法`/`长度单位换算`/`认识时间`/`有余数除法`, 三年级 `长方形正方形周长面积`/`经过时间计算`/`和差倍画线段图`, plus 语文低年级 `看图写话`/`扩句缩句`/`拼音识字`). Still NEVER bundle broad all-in-one exam reviews: every single issue focuses deeply on **ONE** specific grade + **ONE** high-pain-point topic so search terms stay razor-sharp. **Calendar Timing Check**: before locking a topic, check the current date and align with parents' most urgent window (late Dec–mid Jan = 期末易错冲刺 / 考前自测; late Jan–Feb = 寒假每天1页不费妈; Mar/Sep = 开学同步预习; Apr/Nov = 期中查漏补缺), and apply the **Altruism Check** (`吸引力 = 成果感 ÷ 获得门槛`): ensure Slides 1–4 deliver an immediately usable method/script even without downloading, while native PDF attachment + pinned comment convert print-ready demand and follows.
  - **Mandatory Latest Curriculum Verification (内部核对，对外只写「最新版教材」)**: Before writing ANY elementary school questions (`一年级`–`六年级`), MUST verify the current latest 人教版/部编版新课标教材目录 via web search (e.g., Grade 1 Sem 1 人教版 math removed 《认识钟表》 and excludes 20以内退位减法/破十法). In all user-facing PDFs, slides, covers, and copy, **NEVER write outdated year numbers like `2024新教材`** — always write **`最新版教材`** or **`新版教材同步`**.
  - **Signature Brand Differentiators (豌豆爸爸标志 · 精简 4 页零废页)**:
    - Standard **4-page** layout (双面打印刚好 2 张纸，零打印负担，手机预览第一眼就是干货):
      - **Page 1**: 贴墙一页纸口诀图解卡（兼封面，顶部页眉标签统一只保留极简的 `豌豆爸爸专项`，不堆砌多余年份、编号或长副标题）
      - **Page 2**: 第一关 · 基础母题练（带内置 `画图区`/步骤支架）
      - **Page 3**: 第二关 · 易错变式与压轴练
      - **Page 4**: 独立分离参考答案与 4 大错因速查（家长抽走保存，无下期预告）
    - Every practice page includes **visual scaffolding** (built-in `画图区` or Step-1 demo), a 1-line **「家长 10 秒带学提示」** (`家长只需问：...`), and a uniform bottom **「3 颗小星星涂色闯关区」** (做完涂1颗 / 全对涂2颗 / 不发脾气涂3颗).
    - **Light-Color Print-Safe PDF Palette (清爽轻彩版)**: Keep page background pure white (`#FFFFFF`), use fresh Pea Green (`#15803D`) + Coral Orange (`#EA580C`) + Soft Red (`#DC2626`) for high-contrast headers, borders, question marks, and slashes, paired with ultra-light pastel tints (`#FEF9E7` / `#DCFCE7` / `#FFEDD5`) and light colored SVG shapes (`#86EFAC` / `#FEF08A` with dark strokes). Looks bright and inviting in Xiaohongshu phone preview / color print, while remaining 100% crisp and ink-saving on B&W printers.
    - **Batch Storybook Illustration Rule (3×3 九宫格一次生图 + 精准裁图)**: Whenever a Track B topic needs multiple everyday scenes with people/animals (e.g., 看图写话, 识字连线, 生活应用题), **NEVER** draw crude geometric stick-figure SVGs for people/animals (reserve inline SVG strictly for math structures like 数轴、大括号、田字格、几何图形、排队圆圈图) and **NEVER** invoke `image-generator` one-by-one per scene. Instead, call `image-generator` **once** to generate a strictly aligned **3×3 grid** (or 2×2 grid) on a pure `#FFFFFF` background with wide white gutters in uniform warm colored-pencil + soft watercolor children's textbook style (zero text/numbers/borders), then crop all panels cleanly with a short Python Pillow non-white-projection script (`pad = 2px`) and embed the cropped JPEGs synchronously across **both** `product.html` (all relevant pages) and `slides.html` (matching container aspect ratio so key objects like kites/clocks are never clipped).
    - Always declare `<meta name="sample-pages" content="1-2">` in `product.html` so `build.mjs` automatically outputs `<真实中文产品名>_试看版.pdf` (2-page free sample: Page 1 cheat sheet + Page 2 Level 1).
  - **Xiaohongshu Theme (Locked Proven Day 2 Original Template · 禁止乱改版式)**: Warm cream fine-grid paper (`#FFFDF5`, `36px` `rgba(21,128,61,0.055)` grid), rounded white cards with clean 4-side Pea Green (`#15803D`) / Coral Orange (`#EA580C`) borders, and `Kaiti SC` red-pen tips (`#DC2626`).
    - **Track B Locked Slide 1 & Inner-Slide Rule (严禁跑偏换皮肤 · 永久锁定 Day 1/Day 2 原版体系)**: Live analytics proved Day 1 (10.8% CTR, 621 views) and Day 2 (12.0% CTR, 904 views, 55.5s avg view time) are the strongest visual system, while style-hopping into dark headers, red-pen plain white, cartoon stickers, fake chat boxes, or 3D/marker posters breaks profile grid cohesion and hurts CTR. Therefore **permanently lock ALL 5 Track B slides (`xhs_slide_01`–`05`) to the exact Day 1/Day 2 `#FFFDF5` fine-grid template**:
      1. **Clean Open Light Top**: ONLY a single pale-green top-left pill `豌豆爸爸专项` (or `豌豆爸爸特别版` for special editions; `#DCFCE7` bg, `#15803D` text, `2px solid #86EFAC`) — **NEVER** add a dark-green header block, bright orange top-right corner pill, fake chat window, or unrelated AI art style, and **NEVER** print `PDF` / `可打印` / `电子版` on Xiaohongshu slides.
      2. **Left-Aligned Big Editorial Headline**: 2 lines (`74px`, `font-weight: 900`, `#111827` + `#15803D` accent on Line 1, `#FDE047` yellow highlighter underline on Line 2).
      3. **Compact Formula Strip**: 1 butter-cream box (`#FEF9E7`, `3px solid #EA580C`, `border-radius: 22px`) with a 2-line punchy rule (`34px`).
      4. **2×2 Crisp 4-Card Overview Grid (大字精简 · 严禁塞长段落)**: 4 white cards (`#FFFFFF`, alternating `#15803D` / `#EA580C` `2.6px` borders, solid green/orange `.s1-pill` tag). Inside each dashed `.s1-eq-box`, keep ONLY **1 oversized bold core line (`32–38px`) + 1 crisp `↓` arrow line (`24–26px`)** (NEVER cram 5–6 lines of small paragraph text into Slide 1 cards!) + `#FEF3C7` bottom highlight pill — instantly legible at mobile 2-column thumbnail size.
      5. **Slim Bottom Pea-Green Strip**: 1 single-line `#15803D` bar (`padding: 20px 28px`, `border-radius: 18px`) with 1-line benefit on the left + `#FDE047` `.hl-tag` (`右滑看拆解` / `右滑抄原句`) on the right.
    - **Slides 2–5 Inner Pages (Exact Day 2 Rhythm)**: Keep the exact same `#FFFDF5` `36px` fine-grid canvas, top-left pale-green/coral `.kicker` pill, left-aligned `56px` `.slide-title`, `.compare-wrap` (Slide 2 two-column contrast + `.dad-banner`), `.stack-wrap` (Slides 3–4 stacked `.detail-card`s with detailed steps or full copy-paste prompts), and Slide 5 `.step-list` (3 `.step-card`s with `62×62` `.step-num` badges) + `#DCFCE7` `.end-box` explicitly highlighting **「附独立参考答案」** or core print-pack deliverables (NO `下期预告`).
  - **Xianyu Cover Theme (De-templated Parent-Friendly Close-Up)**: Rotate bright warm study-desk palettes per issue (warm cream + pea green, soft sky-blue + coral orange, pale butter yellow + navy) with `>= 80px` searchable headline, zoomed-in actual worksheet excerpt (with penciled answers/checkmarks), and clean `电子版PDF · A4可打印 · 含分离答案` pill. **NEVER** use ad banners or `秒发网盘` triggers.

Read [`references/design-systems.md`](references/design-systems.md) for the exact CSS tokens, A4 `.page` geometry, 5-slide `1080×1440` templates, and Xianyu `1080×1080` cover skeleton before writing HTML.

*Completion Criterion*: Track (A or B), dual-platform color tokens, `output/<slug>/` path, and PDF page outline (Cover + Core Pages + Final Answer/Reflection Page) are determined.

### Step 2: Generate Commercial A4 Printable PDF (`output/<slug>/99_源码与素材/product.html`)
Always organize every `dayN/` output directory into 4 clean purpose-based subfolders (NEVER dump 20+ files flat in `dayN/`):
- `01_成品PDF/` — `<真实中文产品名>.pdf` + `<真实中文产品名>_试看版.pdf` (auto-output by `build.mjs`)
- `02_小红书发布/` — `xhs_slide_01.png`–`05.png` (auto-output by `build.mjs`) + `post_copy.md`
- `03_闲鱼上架/` — `xianyu_cover.png` (auto-output by `build.mjs`) + `xianyu_listing.txt`
- `99_源码与素材/` — `product.html`, `slides.html`, `xianyu.html`, and `assets/` (all cropped illustrations referenced as `assets/<name>.jpg`)

Write a single self-contained HTML file at `output/<slug>/99_源码与素材/product.html` designed strictly for A4 printing (`210mm × 297mm`) with zero external CDN, font, or image URLs:
- Always declare `<meta name="pdf-filename" content="<简洁真实中文产品名>">` inside `<head>` of `product.html` (e.g., `一年级数学看图列式专项一页纸`), so `build.mjs` automatically outputs `<真实中文产品名>.pdf` instead of generic `product.pdf`. For Track B, also include `<meta name="sample-pages" content="2-3">` so `build.mjs` automatically outputs `<真实中文产品名>_试看版.pdf` for Xiaohongshu's native `文件` PDF attachment.
- Enforce `@page { size: A4; margin: 0; }` and fixed A4 `.page` containers (`width: 210mm; height: 297mm; padding: 16mm 15mm 18mm; page-break-after: always; overflow: hidden;` with `.page:last-child { page-break-after: auto; }`).
- Use the Chinese-safe font stack: `"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Inter", sans-serif`.
- Build three required sections:
  1. **Cover Page (Page 1)**: Editorial title, target-outcome badge, concise usage instructions, and clean grid summary.
  2. **Core Action / Practice Pages**: Structured checklists (`☐`), daily trackers, or exercises with generous whitespace for pen/pencil handwriting and crisp B&W print legibility.
  3. **Answer Key / Reflection Page (Final Page)**: Separated spoiler-free answer key (Track B) or 30-day review & completion sign-off sheet (Track A).

*Completion Criterion*: `output/<slug>/product.html` exists, wraps every sheet in `.page`, references zero external URLs, and includes all three required sections.

### Step 3: Generate Xiaohongshu 3:4 Carousel (`output/<slug>/99_源码与素材/slides.html`)
Write a self-contained HTML file at `output/<slug>/99_源码与素材/slides.html` containing **exact 5** `.slide` containers (`width: 1080px; height: 1440px; overflow: hidden;`, safe padding `>= 72px`, body font size `>= 28px`, zero external URLs).

**Anti-Throttle & De-commercialization Rules (CRITICAL for Xiaohongshu)**:
- **NEVER** include internal matrix labels (`TRACK A`, `TRACK B`, `01 / 05` slide counters) or commercial/inducement OCR triggers (`PDF`, `可打印`, `电子版`, `免费领`, `评论区扣xx`, `私信领`, `拍下秒发`) on any Xiaohongshu slide. Keep e-commerce/PDF badges strictly inside `xianyu.html`. For Track B `xhs_slide_01`, use ONLY the clean top-left pale-green pill **`豌豆爸爸专项`** (NO top-right orange pill, NO dark header banner block).
- Design slides to feel like an **authentic human sharing a real paper method they personally use**, not a template vendor selling files.

Slide structure:
- `xhs_slide_01` **(Fixed Brand Desk Master Cover — Sparse High-Contrast Layout)**: For Track A, mount the fixed walnut desk master (`../../assets/cover_desk_walnut.jpg`) as the `1080×1440` background, place a subtle warm-gold kicker pill + 2-line `80px` white/gold pain-point headline (`<= 14` Chinese chars) in the top safe zone (`top: 76px; height: 370px;`), and blend the crisp real A4 sheet content (with `Kaiti SC` blue-ink handwritten-style entries & highlighter strokes) onto the exact blank paper coordinates (`left: 242.5px; top: 485px; width: 594px; height: 839px; mix-blend-mode: multiply;`). Zero PDF/ad/matrix badges.
- `xhs_slide_02` **(Pain Point vs. Solution — Comparison Layout)**: 2-column contrast of "Before (混乱/假性勤奋)" vs. "After (一页纸清晰执行)".
- `xhs_slide_03` **(Core Method — Balanced 3 Steps)**: Zero-barrier 3-step actionable breakdown anyone can draw on a blank A4 sheet today.
- `xhs_slide_04` **(Real Walkthrough / Detail Zoom-In — Dense Save-Worthy Preview)**: Concrete filled-out example or worksheet excerpt that encourages zooming in and bookmarking.
- `xhs_slide_05` **(Pitfalls & Natural Ending — Checklist + Open Question)**: 3 common beginner pitfalls + a warm, zero-inducement closing. For Track B, **NEVER** include a "下期预告" (next-episode teaser) on Slide 5 or PDF Page 6; instead, explicitly state **「附独立参考答案，打印后可单独抽走给家长对照」** (directly answering parents' #1 question in the comments) followed by an open-ended discussion question (NO "like/save", NO "comment keyword to get PDF", NO external links or QR codes). Also mention「含独立参考答案」explicitly in `post_copy.md`.

*Completion Criterion*: `output/<slug>/slides.html` exists with exactly 5 `.slide` containers (`1080px × 1440px`), `>= 28px` body text, `>= 72px` padding, zero external URLs, and zero matrix/ad/inducement labels.

### Step 4: Generate Xianyu 1:1 Marketplace Cover (`output/<slug>/99_源码与素材/xianyu.html`)
Write a self-contained HTML file at `output/<slug>/99_源码与素材/xianyu.html` with a single `1080px × 1080px` `.xianyu-cover` container (`overflow: hidden;`, zero external URLs) optimized for **0.5-second readability in Xianyu's mobile 2-column search feed** and **anti-homogenization**:
- **Differentiated Palette & Composition**: Rotate background texture and accent color across consecutive issues so listings in the same shop never look like identical cloned templates.
- **Top Zone**: 1 clean kicker pill (`电子版 PDF · 黑白直打省墨` or `6页 A4 高清 PDF`) + 1 oversized utility headline (`>= 80px`, `font-weight: 900`, `<= 14` Chinese chars, 1–2 lines) + optional compact page-count stamp (`6页 A4全套`). **NEVER** use black/yellow promo top banners.
- **Zoomed-In Paper Stage**: 1–2 large, tilted realistic A4 sheets (`width: 600px–790px`) showing enlarged, readable core sections (`>= 22px` inside the mockup) with simulated highlighter strokes, checkmarks, or handwritten demo entries so buyers immediately see what the printed sheet looks like.
- **Safe Bottom Badge**: At most 1 crisp bottom trust pill positioned at `bottom >= 64px` (avoiding headless-render or card-radius cropping). **NEVER** render 3-column micro-text spec footers or virtual-automation trigger words (`24H自动秒发`, `拍下秒发网盘`).

*Completion Criterion*: `output/<slug>/xianyu.html` exists as a `1080px × 1080px` self-contained cover with a distinct non-cloned palette, `>= 80px` headline, zoomed-in readable A4 preview, `bottom >= 64px` safe zone, zero ad banners / `秒发网盘` triggers, and zero external URLs.

### Step 5: Render All Omnichannel Assets
Ensure `playwright` is resolvable in the workspace (install via `npm i -D playwright` if missing), then run the bundled renderer (resolve `<skill-dir>` to the directory containing this `SKILL.md`):
```bash
node <skill-dir>/scripts/build.mjs output/<slug>
```

The script reads HTML from `99_源码与素材/` (falling back to root) and automatically outputs into `output/<slug>/`:
- `01_成品PDF/<真实中文产品名>.pdf` (A4 print-ready PDF, auto-named from `<meta name="pdf-filename">` or `<title>`)
- `01_成品PDF/<真实中文产品名>_试看版.pdf` (auto-generated when `<meta name="sample-pages" content="2-3">` is set — for Xiaohongshu native `文件` attachment)
- `02_小红书发布/xhs_slide_01.png`–`xhs_slide_05.png` (2x Retina `2160×2880`)
- `03_闲鱼上架/xianyu_cover.png` (2x Retina `2160×2160`)

If `build.mjs` reports any `.page`, `.slide`, or `.xianyu-cover` overflow warning, adjust spacing or rebalance content and re-run until zero warnings remain. Visually inspect `xhs_slide_01.png`–`05.png` and `xianyu_cover.png` to verify alignment, readability, and crop safety.

*Completion Criterion*: `product.pdf`, `xhs_slide_01.png`–`xhs_slide_05.png`, and `xianyu_cover.png` exist in `output/<slug>/`, `build.mjs` exits with code `0` and zero overflow warnings, and all rendered PNGs pass visual inspection.

### Step 6: Deliver Dual-Platform Copywriting (Zero-Markdown Plain Text)
Read [`references/copy-templates.md`](references/copy-templates.md) before writing copy. Neither Xiaohongshu nor Xianyu renders Markdown — **never** use `#`, `**`, `*`, `` ` ``, `---`, `>`, or `- ` inside any pasteable copy block (even inside `post_copy.md`):
- **小红书 (`post_copy.md`)**: Pure plain text **+ Emoji** (`📌`, `✅`, `1️⃣`–`6️⃣`, `🖨️`, `👇`) for visual hierarchy; **zero Markdown**.
- **闲鱼 (`xianyu_listing.txt`)**: Pure plain text **+ zero Emoji**; use only clean Chinese/ASCII anchors (`【...】`, `1.` `2.` `3.`, `·`) and short mobile-friendly lines (`<= 25` Chinese chars per bullet).

Save and present two clearly separated, ready-to-paste publishing packages:
1. **Asset Paths**: Exact file paths for `product.pdf`, `xhs_slide_01.png`–`05.png`, and `xianyu_cover.png` (noting that Xianyu gallery slots 2–5 reuse `xhs_slide_02.png`–`05.png`).
2. **小红书发布包 (`output/<slug>/02_小红书发布/post_copy.md`)**:
   - 3 natural first-person high-CTR title options (each `<= 20` Chinese chars; avoid clickbait course-ad phrasing), explicitly covering 3 distinct CTR angles using the `吸引力 = 成果感 ÷ 获得门槛` formula:
     1. **搜索精准型** (grade/subject + pain-point keyword front-loaded for search traffic)
     2. **身份反差 + 降门槛型** (identity contrast like `零基础家长`/`第一次` + low-barrier phrase like `1句话`/`照着念`/`10分钟`, boosting feed CTR)
     3. **直接抄作业结果型** (concrete takeaway or anti-pain outcome)
   - **240–360 Chinese chars** (Track B: **100–200 Chinese chars**) zero-Markdown, **anti-AI-tone conversational plain-text body** (3–5 short natural paragraphs with concrete everyday details; **NO** `1️⃣2️⃣3️⃣4️⃣` report-style bullet lists, **NO** AI buzzwords like `闭环/伪需求/干扰源/物理隔离`, **NO** symmetric `不是…而是…` aphorisms, **NO** inducement triggers like `点赞+收藏/评论区扣【xx】/高清PDF领取`, and end with a casual everyday question + 5–6 hashtags).
   - **评论区置顶文案 (`=== 评论区置顶文案（发完笔记立刻置顶，零违规拉互动） ===`)**: Provide 1 ready-to-paste, zero-violation pinned comment that (1) states clearly what the full 4-page pack includes (e.g., 独立参考答案 / 打卡表), and (2) gives a concrete **follow expectation + topic request** (e.g., ongoing series updates for Grade 1–3 parents + asking parents to leave their kid's grade & toughest question type in comments) without any `扣1领` / `私信领` / external lead-gen triggers.
   - **Mandatory Dual Anti-AI-Tone Pass (`shuorenhua` + `lieflat-less-ai-tone`)**:
     1. **Pass 1 (`shuorenhua` + `references/shuorenhua.md`)**: Read [`references/shuorenhua.md`](references/shuorenhua.md) (symlinked at `/Users/yangzie/Documents/xhs/.shuorenhua.md`) and apply `shuorenhua` rules to strip empty intros, outdated year tags (`2024新教材`), salesy hype (`省妈省爸`/`干货满满`), fake engagement fluff, forced filler phrases (`说白了`/`老实说`), repetitive `陪娃……后来……` openings, and unnaturally formal punctuation (inline parentheses/curly quotes), while preserving exact brand/subject terms in `## 不动`.
     2. **Pass 2 (`lieflat-less-ai-tone` Mode A)**: Run `python3 /Users/yangzie/.agents/skills/lieflat-less-ai-tone/scripts/detect.py <path-to-post_copy.md>` automatically (without pausing to ask the user), fix any flagged A/B-level hits, re-run `detect.py` to confirm clean pass, and deliver the polished final copy in one turn.
   - Append a separate `=== 运营配合建议（不要复制进正文） ===` block with optimal posting windows, native file attachment guidance, account hygiene reminders, and natural comment-reply wording when readers organically ask for the template.
3. **闲鱼上架包 (`output/<slug>/03_闲鱼上架/xianyu_listing.txt`)**: Save as `.txt` pure plain text with **zero Markdown and zero Emoji**, structured strictly for Xianyu's real publishing mechanics:
   - **闲鱼宝贝描述（第一行 = 搜索标题，直接全选复制粘贴）**: Because Xianyu has NO separate title input and displays **Line 1 of the description as the listing title**, Line 1 MUST be the `<= 30`-char high-search-volume keyword string (NO `《》` book marks, NO filler prefixes like `上班族专用的`, NO invented zero-search names; front-load buyer search terms like `每日计划表pdf电子版可打印 A4自律复盘模板考研学习日程打卡表`). Leave 1 blank line, then open in a natural human-sharing tone (`自己整理排版的……`) followed by `【X页完整目录】` and `【格式与发货说明】` (avoiding `24H自动秒发` / `网盘秒发` triggers; include compliant non-refundable disclaimer).
   - **备选标题行**: 1 alternative `<= 30`-char keyword line for A/B testing.
   - **多规格 SKU 定价建议（必须勾选包邮）**: High-CTR low-price hook (`1.99元` single/2-page trial) + core full edition (`3.99元–4.99元`) + multi-pack series bundle (`9.90元–14.90元`).
   - **发货自动回复话术**: Concise post-payment download & A4 print guide.

*Completion Criterion*: `post_copy.md` and `xianyu_listing.txt` exist in `output/<slug>/`, both files are verified to contain zero Markdown syntax (`**`, `###`, `` ` ``, `---`, `- `) in pasteable copy, `xianyu_listing.txt` contains zero emojis, puts the `<= 30`-char SEO search title on **Line 1 of the pasteable description** (zero `《》` or filler prefixes), uses competitive `1.99 / 3.99 / 9.90` SKU pricing with `包邮` reminder, avoids `24H自动秒发`/`网盘秒发` triggers, and all 7 asset paths + both publishing packs are delivered to the user.
