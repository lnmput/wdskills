# Design Systems & HTML/CSS Templates

Use these tokens and skeletons when generating `output/<slug>/product.html` and `output/<slug>/slides.html`. Keep every file 100% self-contained with zero external URLs.

## 1. Visual System Tokens

### Track A — Swiss International / Editorial Minimalist
For 效率自律 / 超级个体 / 名著拆解:

```css
:root {
  --bg-slide: #FAFAF8;
  --bg-print: #FFFFFF;
  --surface: #FFFFFF;
  --surface-subtle: #F3F3EF;
  --ink: #111111;
  --ink-muted: #52525B;
  --border: #111111;
  --border-soft: #D4D4D8;
  /* Pick ONE accent: IKB Blue (#2563EB) or Safety Amber (#D97706) */
  --accent: #2563EB;
  --accent-soft: #EFF6FF;
  --radius: 2px;
  --font-sans: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Inter", sans-serif;
}
```

### Track B — Study-Notes / Warm Educational Grid
For 小学一页纸启蒙 / 科学鸡娃:

```css
:root {
  --bg-slide: #FFFDF7;
  --bg-print: #FFFFFF;
  --surface: #FFFFFF;
  --surface-subtle: #FEF9EC;
  --ink: #1F2937;
  --ink-muted: #6B7280;
  --border: #D6D3D1;
  --border-soft: #E7E5E4;
  /* Pick ONE accent: Forest Green (#059669) or Coral Orange (#EA580C) */
  --accent: #059669;
  --accent-soft: #ECFDF5;
  --radius: 14px;
  --font-sans: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Inter", sans-serif;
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
- Keep backgrounds light (`#FFFFFF` or subtle tints) so home B&W laser/inkjet printers render cleanly without wasting toner.
- Separate the Answer Key (Track B) or 30-Day Review & Sign-Off (Track A) onto the final `.page` so learners cannot accidentally see answers while practicing.
- Leave `>= 10mm` row height for handwritten tables and `>= 18mm` bottom margin so page footers never collide with content.

## 3. 5-Slide 3:4 Carousel Skeleton (`slides.html`)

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
  padding: 72px;
  background: var(--bg-slide);
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.slide-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 26px;
  font-weight: 600;
  color: var(--ink-muted);
}

.slide-title {
  font-size: 64px;
  line-height: 1.22;
  font-weight: 800;
  letter-spacing: -0.02em;
}

.slide-body {
  font-size: 30px;
  line-height: 1.55;
}
```

### 5-Slide Density Matrix
| Slide | Role | Layout Density | Key Components |
| --- | --- | --- | --- |
| `slide_01` | Cover | Sparse | Pain-point headline (`<= 14` Chinese chars), subtitle pill badge, clean miniature preview card of the A4 sheet |
| `slide_02` | Before vs. After | 2-Column Comparison | Left: "Before (混乱/无效努力)" muted card; Right: "After (一页纸清晰执行)" accented card |
| `slide_03` | Core Framework | Balanced (3–4 Points) | Numbered 3–4 module breakdown showing how the PDF system works |
| `slide_04` | Detail Zoom-In | Dense Preview | Concrete sample checklist / exercises / worksheet excerpt worth zooming in & bookmarking |
| `slide_05` | Summary & CTA | Flow / Checklist | 3-step usage guide + soft save/comment keyword CTA (no external links or QR codes) |
