# Design Systems & HTML/CSS Templates

Use these tokens and skeletons when generating `output/<slug>/product.html`, `output/<slug>/slides.html`, and `output/<slug>/xianyu.html`. Keep every file 100% self-contained with zero external URLs.

## 1. Visual System Tokens

### Track A — Fixed Walnut Desk Master (Cover) & Warm Editorial Paper (Inner Slides / PDF)
For 效率自律 / 超级个体 / 名著拆解:

- **Fixed Brand Cover Master (Slide 1)**: `/Users/yangzie/Documents/xhs/一页纸行动实验室/assets/cover_desk_walnut.jpg` (use relative `../../assets/cover_desk_walnut.jpg` inside `内容/dayN/slides.html`).
- **Exact Blank A4 Paper Coordinates on `1080×1440` Canvas**:
  - `left: 242.5px; top: 485px; width: 594px; height: 839px;`
  - Always apply `mix-blend-mode: multiply; opacity: 0.93;` so the warm desk-lamp lighting and subtle shadows bleed naturally through the crisp printed grid and blue-ink (`#1E3A8A`, `"Kaiti SC"`) handwritten-style entries.
- **Top Headline Safe Zone**: `top: 76px; left: 72px; right: 72px; height: 370px;` — pure white `#FFFFFF` `80px` bold headline + `#FDE047` gold highlight on core phrase + soft dark-brown drop shadow (`0 6px 24px rgba(15, 8, 3, 0.72)`).

```css
:root {
  --bg-slide: #F7F4EE;       /* Warm editorial paper for Slides 2–5 */
  --bg-print: #FFFFFF;
  --surface: #FFFFFF;
  --surface-subtle: #EFEAE0;
  --ink: #1C140E;
  --ink-muted: #574C43;
  --border: #261C15;
  --border-soft: #D5CCC0;
  --accent: #1D4ED8;
  --accent-soft: #DBEAFE;
  --amber: #B45309;
  --amber-soft: #FEF3C7;
  --highlight: #FDE047;
  --radius: 14px;
  --font-sans: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Inter", sans-serif;
}
```

### Track B — 「豌豆爸爸」单点专项一页纸 (Xiaohongshu & PDF)
For 幼小衔接 + 小学低年级单点专项一页纸（看图列式 / 排队问题 / 凑十法 / 拼音识字 / 分解组合）:

```css
:root {
  --bg-slide: #FFFDF5;          /* Warm cream paper echoing Pea Dad avatar */
  --bg-print: #FFFFFF;          /* Pure white for B&W ink-saving home print */
  --surface: #FFFFFF;
  --surface-subtle: #FEF9E7;    /* Soft butter-cream highlight box */
  --ink: #1F2937;
  --ink-muted: #6B7280;
  --border: #D6D3D1;
  --border-soft: #E7E5E4;
  /* Signature Pea Dad palette: Pea Green + Coral Orange + Red-Pen Kaiti */
  --accent: #15803D;            /* Fresh Pea Green */
  --accent-soft: #DCFCE7;
  --coral: #EA580C;             /* Coral Orange emphasis */
  --red-pen: #DC2626;           /* Teacher/Dad red-pen annotation */
  --radius: 14px;
  --font-sans: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Inter", sans-serif;
  --font-hand: "Kaiti SC", "STKaiti", "KaiTi", serif;
}
```

#### Track B Signature Reusable Components (PDF Pages 1, 3–5)
0. **封面顶部页眉标签（PDF Page 1 & 小红书 Slide 1 保持一致）**：统一只保留极简的 `豌豆爸爸专项`（`<div class="cover-badge">豌豆爸爸专项</div>` / `<div class="kicker">豌豆爸爸专项</div>`），不堆砌年份、序号或学科长副标题，保持版面干净利落、全套视觉统一。
1. **家长 10 秒带学提示条** (compact 1-line tip inside header or section box):
   - e.g., `豌豆爸爸带学提示：做题前只问娃一句“问号在大括号上面还是下面？”，先圈问号再列式。`
2. **底部 3 颗小星星涂色闯关区** (placed right above `.sheet-footer` on every practice page):
   ```html
   <div class="star-bar">
     <span>⭐ 闯关涂星星：</span>
     <span>☆ 独立做完（涂1颗）</span>
     <span>☆ 全部做对（涂2颗）</span>
     <span>☆ 全程不发脾气（涂3颗）</span>
   </div>
   ```
   ```css
   .star-bar {
     display: flex;
     justify-content: space-between;
     align-items: center;
     border: 1.2px dashed #4B5563;
     border-radius: 2mm;
     padding: 2mm 4mm;
     margin-top: 2.5mm;
     font-size: 8.8pt;
     font-weight: 700;
     color: #1F2937;
   }
   ```

## 2. A4 Printable PDF Skeleton (`product.html`)

```css
@page {
  size: A4;
  margin: 0;
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: var(--font-sans);
  color: var(--ink);
  background: #E5E7EB;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

.page {
  width: 210mm;
  height: 297mm;
  padding: 16mm 15mm 18mm;
  background: var(--bg-print);
  position: relative;
  overflow: hidden;
  page-break-after: always;
  display: flex;
  flex-direction: column;
}

.page:last-child {
  page-break-after: auto;
}

/* Writable ergonomics for pen/pencil */
.checkbox {
  display: inline-block;
  width: 4.5mm;
  height: 4.5mm;
  border: 1.2px solid var(--ink);
  border-radius: 1px;
  flex-shrink: 0;
}

.write-line {
  height: 10mm;
  border-bottom: 1px dashed var(--border-soft);
}

/* Track B: English four-line grid (四线三格) */
.four-line-grid {
  height: 14mm;
  background:
    linear-gradient(to bottom,
      #9CA3AF 0, #9CA3AF 1px, transparent 1px,
      transparent 4.5mm, #FCA5A5 4.5mm, #FCA5A5 calc(4.5mm + 1px), transparent calc(4.5mm + 1px),
      transparent 9.5mm, #FCA5A5 9.5mm, #FCA5A5 calc(9.5mm + 1px), transparent calc(9.5mm + 1px),
      transparent 13.5mm, #9CA3AF 13.5mm, #9CA3AF 14mm);
}
```

### Print-Friendly Rules
- Keep page backgrounds pure `#FFFFFF`; for Track B («豌豆爸爸»), use a **light-color print-safe palette** (fresh Pea Green `#15803D`, Coral Orange `#EA580C`, Soft Red `#DC2626` for high-contrast borders/accents/question marks + ultra-light tints `#FEF9E7` / `#DCFCE7` / `#FFEDD5` + light SVG fills `#86EFAC` / `#FEF08A` with dark strokes) so it looks bright and kid-friendly on mobile/iPad/color print AND stays 100% crisp and ink-saving on home B&W printers.
- **Circular / Square Number Badges Optical Vertical Centering & Horizontal Row Alignment (圆圈题号居中与图文对齐规范)**:
  1. **Digit Vertical Centering Inside Badge**: On macOS Chromium/Playwright, `PingFang SC` pushes ASCII digits (`0–9`) upward inside circles. ALWAYS style pure-digit badges (`.q-num`, `.sb-num`, `.step-num`) with `font-family: "Helvetica Neue", Arial, sans-serif; line-height: 1; font-variant-numeric: tabular-nums; flex-shrink: 0;`.
  2. **Horizontal Alignment with Right-Side Text/Equations**: NEVER rely on inline `vertical-align` hacks to align `.q-num` with text or equations. Always use Flex layout:
     - Single-line equations (`.calc-expr`): `display: flex; align-items: center; gap: 1.8mm;` (perfect horizontal centerline alignment).
     - Multi-line question prompts (`.q-text`): `display: flex; align-items: flex-start; gap: 1.8mm;` with the text wrapped in `<span>...</span>` and `.q-num { width: 4.8mm; height: 4.8mm; margin-top: 0.1mm; }` so line 1 aligns cleanly with the badge and line 2+ hangs neatly under the text.
  3. **Flush-Left Card Grid Alignment (题卡图文左顶格对齐)**: Inside printable worksheet cards (`.pic-card`, `.l1-pic-card`), align the question text, inline SVG diagram (`preserveAspectRatio="xMinYMid meet"` + `display: block;`), and answer line to the **exact same left edge** (textbook workbook standard — never let an SVG auto-center with an awkward left gap).
  4. **Summary Info Boxes Never Right-Aligned (顶部说明框严禁右对齐)**: Compact multi-line scope/summary boxes (`.p1-scope`) MUST use `text-align: center;` (or `text-align: left;` with bullets), NEVER `text-align: right;`.
- **Uniform Rounded Borders Only**: NEVER mix a thick single-side border (`border-top` / `border-left`) with thin borders on a `border-radius` card (it causes ugly tapered half-round corner caps); always use uniform 4-side borders (`1.4px–1.6px`) on rounded cards.
- **Zero Orphan-Wrapping in Page Headers (页眉严格单行防孤字)**: Keep every `.sheet-title` concise (`<= 17` Chinese chars, `font-size: 14.5pt`, `white-space: nowrap;`) and move parenthetical details like `共 6 题` / `建议贴书桌` into `.sheet-sub`. Give `.meta-line` and each `.meta-item` `flex-shrink: 0; white-space: nowrap;` with compact `.meta-blank { width: 11mm; }` so neither the title nor `用时：___分` / `答对：___/6` ever wraps onto 2 lines.
- **Inline Fill-Blank & Punctuation Box Baseline Alignment (填空线与标点框严禁错位)**: Never use large fixed `height` + `vertical-align: bottom` on `.blank-ul` alongside `.punct-sq` (causes punctuation boxes to float upward and collide with the line above). Always align both to the text baseline with generous line spacing:
  ```css
  .l2-sentences { font-size: 10pt; line-height: 2.35; }
  .blank-ul { display: inline-block; border-bottom: 1.3px solid #1F2937; min-width: 19mm; height: 1.05em; vertical-align: -0.15em; margin: 0 0.8mm; }
  .punct-sq { display: inline-block; width: 4.8mm; height: 4.8mm; border: 1.2px dashed #DC2626; border-radius: 1mm; vertical-align: -1.1mm; margin: 0 0.6mm; background: #FEF2F2; }
  ```
- **Clean Tianzige Practice Grids (田字格净空规范)**: Always set `.tz-row { display: flex; width: fit-content; }` so the top border never overhangs past the last cell. In printable PDF practice grids (and demo grids), **do NOT print placeholder text like `空` `空` inside the first two cells** — keep them clean empty Tianzige cells and state `开头空两格，第 2 行起顶格写` in the grid note above.
- **Batch 3×3 Grid Illustration Cropping (多图专项统一绘本风)**: For Track B scenes with people/animals, generate ONE 3×3 white-gutter grid via `image-generator` (warm colored-pencil + soft watercolor textbook style, zero text), auto-crop all 9 panels via Pillow non-white projection (`pad = 2px`), and embed synchronously in both `product.html` and `slides.html` with container heights matching the ~4:3 crop ratio so key subjects are never clipped.
- Separate the Answer Key (Track B) or 30-Day Review & Sign-Off (Track A) onto the final `.page` so learners cannot accidentally see answers while practicing.
- Leave `>= 10mm` row height for handwritten tables and `>= 18mm` bottom margin so page footers never collide with content.

## 3. Xiaohongshu 5-Slide 3:4 Carousel Skeleton (`slides.html`)

### Anti-Throttle & High-CTR Visual Rules
- **No matrix/ad/PDF headers**: Never render top bars with `TRACK A`, `TRACK B`, `01 / 05`, or commercial/inducement triggers (`PDF`, `可打印`, `电子版`, `免费领`, `评论区扣xx`, `私信领`).
- **Track B Locked Day 1/Day 2 Original Template (严禁跑偏换皮肤 · 封面大字精简)**: Live analytics proved the clean light-top Day 1/Day 2 editorial template (`#FFFDF5` `36px` fine-grid canvas + single pale-green top-left `豌豆爸爸专项`/`豌豆爸爸特别版` pill + left-aligned `74px` black/green title with `#FDE047` yellow highlighter underline + `#FEF9E7` orange-bordered `34px` rule strip + crisp 2×2 white `.s1-card` grid + slim `#15803D` bottom bar) wins decisively and keeps the profile grid cohesive. Inside Slide 1's `.s1-eq-box`, keep ONLY **1 oversized bold core line (`32–38px`) + 1 crisp `↓` action line (`24–26px`)** (NEVER stuff 5–6 lines of tiny paragraph text onto Slide 1 — move full scripts/steps to Slides 2–4). Keep ALL 5 Track B slides (`xhs_slide_01`–`05`) in this exact `#FFFDF5` fine-grid editorial system (zero dark header blocks, zero orange corner pills, zero fake chat windows, zero unrelated 3D/doodle/magazine style drift).
- **Fixed Brand Desk Master (Track A Cover)**: Always composite the real A4 sheet onto `../../assets/cover_desk_walnut.jpg` using exact coordinates (`left: 242.5px; top: 485px; width: 594px; height: 839px; mix-blend-mode: multiply;`) so every post shares identical high-contrast dark-walnut lamp lighting and 100% crisp Chinese typography.

```css
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: var(--font-sans);
  color: var(--ink);
  background: #18181B;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 32px;
  padding: 32px 0;
}

.slide {
  width: 1080px;
  height: 1440px;
  padding: 72px 72px 68px;
  background: var(--bg-slide);
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.slide-title {
  font-size: 62px;
  line-height: 1.2;
  font-weight: 900;
  letter-spacing: -0.02em;
}

.slide-body {
  font-size: 29px;
  line-height: 1.5;
}
```

### 5-Slide Density Matrix
| Output File | Role | Layout Density | Key Components |
| --- | --- | --- | --- |
| `xhs_slide_01.png` | High-CTR Cover | Sparse | Conversational kicker pill, oversized pain-point headline (`<= 14` Chinese chars, `>= 80px`, highlighter accent), tilted realistic paper preview with checked items (zero PDF/ad badges) |
| `xhs_slide_02.png` | Before vs. After | 2-Column Comparison | Left: "以前 (混乱/假性勤奋)" muted card; Right: "现在 (一页纸清晰执行)" accented card + bottom insight bar |
| `xhs_slide_03.png` | Zero-Barrier Method | Balanced (3 Steps) | Numbered 3-step actionable breakdown anyone can draw on a plain A4 sheet |
| `xhs_slide_04.png` | Filled Walkthrough | Dense Preview | Concrete filled-out example / schedule / worksheet excerpt worth zooming in & bookmarking |
| `xhs_slide_05.png` | Pitfalls & Natural Ending | Checklist + Open Question | 3 common beginner pitfalls + (Track B: explicitly state「附独立参考答案，打印后可单独抽走给家长对照」— NO 下期预告) + warm zero-inducement open question inviting comment discussion (NO like/save/keyword CTA) |

## 4. Xianyu 1:1 Marketplace Cover Skeleton (`xianyu.html`)

### Anti-Homogenization & High-CTR Mobile Rules (CRITICAL)
- **NO Cloned Ad Banners**: NEVER use black/yellow top promo banners (`高清无水印PDF / 24H自动秒发`) or 3-box micro-text spec footers — they become unreadable ant-text in Xianyu's mobile 2-column feed and trigger batch-template throttling.
- **Rotate Palette & Composition Per Issue**: Never let two consecutive listings share the same color scheme or layout:
  - **Track A Palette Rotation**:
    1. Warm cream dot-grid (`#F5EFE6`) + Coral Red (`#DC2626`) + Charcoal (`#18181B`)
    2. Mint graph paper (`#EDF4EF`) + Forest Green (`#14532D`) + Highlighter Yellow (`#FDE047`)
    3. Cool slate-blue desk (`#EBF1FA`→`#DCE6F5`) + Cobalt (`#1D4ED8`) + Warm Orange (`#EA580C`)
    4. Warm oat paper (`#FBF6EE`→`#EFE4D4`) + Burgundy (`#9F1239`) + Deep Espresso (`#292524`)
  - **Track B Palette Rotation**:
    1. Warm butter cream (`#FFFBEB`) + Emerald (`#059669`) + Ink (`#1F2937`)
    2. Soft sky grid (`#EFF6FF`) + Coral Orange (`#EA580C`) + Navy (`#1E3A8A`)
    3. Pale sage (`#F0FDF4`) + Amber (`#D97706`) + Forest (`#14532D`)
- **0.5-Second Mobile Legibility**:
  - Headline: `>= 80px`, `font-weight: 900`, `<= 14` Chinese chars (1–2 lines).
  - Zoomed-in A4 mockup (`width: 600px–790px`) with `>= 22px` readable inner text, simulated highlighter strokes, checkmarks, or handwritten demo entries.
  - Bottom trust pill positioned at `bottom >= 64px` so neither headless rendering nor card border-radius clips it.
  - **Ban throttle words**: Never print `24H自动秒发` or `拍下秒发网盘` on the cover; use `电子版 PDF · 黑白直打省墨` or `电子版可打印`.

### 1080×1080 De-templated Square Layout CSS
```css
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1080px;
  height: 1080px;
  overflow: hidden;
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
}

.xianyu-cover {
  width: 1080px;
  height: 1080px;
  position: relative;
  overflow: hidden;
  padding: 54px 54px 0;
  background: var(--xy-canvas-bg);
}

.xy-kicker {
  display: inline-flex;
  align-items: center;
  background: var(--xy-accent);
  color: #FFFFFF;
  font-size: 28px;
  font-weight: 800;
  padding: 10px 24px;
  border-radius: 10px;
  margin-bottom: 18px;
}

.xy-headline {
  font-size: 84px;
  line-height: 1.08;
  font-weight: 900;
  color: #18181B;
  letter-spacing: -0.03em;
}

.xy-stage {
  position: relative;
  margin-top: 34px;
  height: 670px;
}

.xy-sheet-front {
  position: absolute;
  width: 640px;
  height: 670px;
  left: 0;
  top: 0;
  transform: rotate(-1.8deg);
  background: #FFFFFF;
  border: 2.5px solid #18181B;
  border-radius: 12px;
  box-shadow: 0 28px 56px rgba(15, 23, 42, 0.22);
  padding: 30px 34px;
}

.xy-bottom-badge {
  position: absolute;
  left: 54px;
  bottom: 68px; /* Always >= 64px safe margin */
  z-index: 10;
  background: #18181B;
  color: #FFFFFF;
  font-size: 30px;
  font-weight: 900;
  padding: 17px 32px;
  border-radius: 16px;
  box-shadow: 0 14px 30px rgba(0, 0, 0, 0.24);
}
```
