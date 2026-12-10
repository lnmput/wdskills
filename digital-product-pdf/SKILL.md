---
name: digital-product-pdf
description: Create, typeset, and package a sellable A4 digital product PDF (printable planner, challenge workbook, tracker, worksheet, checklist bundle, or mini e-book) with 3:4 storefront preview images and listing copy.
---

# Digital Product PDF Generator

End-to-end production pipeline that turns a topic (e.g., "30天自律计划", "小学英语自然拼读打卡表") into a print-ready A4 PDF, 3:4 storefront showcase images, and ready-to-paste listing copy.

## Execution Workflow

### Step 1: Product Structuring
Determine the topic, target buyer, URL-safe output slug (`output/<slug>/`), and print palette (`#2563EB` cobalt or `#D97706` amber accent on `#FFFFFF` with `#111111` ink; use pure monochrome `#111111` when the user requests black-and-white printing).

Design a cohesive **8–16 page** outline tailored for home printing and pen/pencil writing:
- **Page 1 — Cover Page**: Bold minimalist title, concise subtitle, target-outcome badge, and a clean geometric/conceptual graphic.
- **Page 2 — Quick Start & Framework**: How to use the workbook, core rules, print settings, and a writable goal/commitment block.
- **Pages 3–N — Core Action & Utility Pages**:
  - **No filler repetition**: Never pad the PDF with 20–30 identical daily pages. For multi-day challenges (e.g., 30 days), combine phase overview sheets + 1 full-cycle visual tracker/curve page + 1 reusable printable daily template.
  - **Low-friction progression**: Start Day 1 with an achievable entry step (10–15 min) and include an explicit fallback/restart rule for busy or missed days.
  - **At least one high-value utility page**: Include a diagnostic baseline self-test, environment reset checklist, emergency/SOS protocol, or cut-out desk card.
- **Final Page — Reflection & Completion Certificate**: Before-vs-after comparison referencing Day 0/Day 1, review prompts, and a completion sign-off box.

*Completion Criterion*: Outline is 8–16 pages (unless the user explicitly requests otherwise), contains zero consecutive runs of 4+ identical template pages, includes a low-friction start and before/after loop, and assigns every page a bounded content scope that fits one A4 sheet.

### Step 2: HTML/CSS Editorial Rendering
Read [`references/html-template.md`](references/html-template.md) for the A4 `.page` geometry, writable ergonomics, print CSS rules, and reusable components.

Write a single self-contained HTML file at `output/<slug>/product.html`:
- Wrap every printed page in `<section class="page">...</section>` (`210mm × 297mm`, `padding: 18mm 16mm 24mm`, `@page { size: A4; margin: 0; }`).
- **Cover & chrome consistency**: Omit running headers and footer page numbers on Page 1 (`.page--cover`). Use one consistent system Chinese-safe sans-serif font stack across cover and interior pages. Never add a separate section numbering sequence in the header that disagrees with footer page numbers.
- **Writable ergonomics**: Handwritten table rows `>= 11mm` tall, handwritten note/reflection columns `>= 45mm` wide, reflection write-lines `>= 9mm` apart, and checkboxes `>= 4.2mm × 4.2mm`.
- **Footer safety zone**: Keep all body modules (including cut-out cards) well above `.page-footer` (minimum `24mm` bottom padding on `.page`).
- Use zero external CDN/font/image URLs so rendering is deterministic offline and prints crisply in grayscale.

*Completion Criterion*: `output/<slug>/product.html` exists, every page uses `.page`, Page 1 has no header/footer, zero external URLs are referenced, and all handwritten fields meet minimum sizing rules.

### Step 3: Compile PDF & Generate Storefront Previews
Check whether `playwright` is resolvable in the current workspace. If missing, install it (e.g., `npm i -D playwright`) before running the renderer.

Run the bundled script (resolve `<skill-dir>` to the directory containing this `SKILL.md`):
```bash
node <skill-dir>/scripts/render.mjs output/<slug>/product.html output/<slug>/
```

The script automatically outputs:
- `output/<slug>/product.pdf` — High-resolution A4 print-ready PDF.
- `output/<slug>/preview_cover.png` — 3:4 storefront cover mockup (1200×1600px).
- `output/<slug>/preview_spread.png` — 3:4 storefront inner-pages spread mockup (1200×1600px).
- `output/<slug>/preview_overview.png` — 3:4 multi-page flat-lay overview grid (1200×1600px) showcasing the full workbook depth.

If the script reports any `.page` overflow or `.page-footer` collision warning, adjust layout spacing or split content in `product.html` and re-run until zero warnings remain. Visually inspect all three generated PNG previews to verify typography, margins, alignment, and writable whitespace.

*Completion Criterion*: `product.pdf`, `preview_cover.png`, `preview_spread.png`, and `preview_overview.png` exist in `output/<slug>/`, the renderer exits with code `0` and zero overflow/footer-collision warnings, and all three preview images pass visual inspection.

### Step 4: Deliver Storefront Copy
Provide the user with:
1. Exact file paths for `product.pdf`, `preview_cover.png`, `preview_spread.png`, and `preview_overview.png`.
2. Ready-to-paste Xiaohongshu / Gumroad listing copy:
   - Catchy product title
   - 3 concise selling-point bullets
   - Pricing tier suggestion (e.g., ¥9.9 single / ¥29.9 bundle)

*Completion Criterion*: All four verified output paths and complete storefront copy are delivered to the user.
