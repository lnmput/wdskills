---
name: sketch-note-cards
description: Generate editable hand-drawn book-note knowledge cards ("书刊手记风" 手绘信息卡) from long-form articles, notes, or JSON using deterministic HTML+SVG rendering and automated layout QA. Use when turning articles into series of hand-drawn cards, building repeatable code-drawn infographic/diagram cards (node graph, box diagram, sequence, bar chart, table), or replicating an editorial hand-drawn card layout. Do not use for one-off manual whiteboard sketches or AI-generated photographic/illustrative posters.
---

# Sketch Note Cards（代码驱动「书刊手记风」手绘卡片）

Turn long-form articles or structured notes into a consistent, editable set of **hand-drawn book-note cards** rendered via HTML typography + deterministic SVG hand-drawn strokes + automated Playwright QA.

**Core Principle**: Never hardcode pixel coordinates and never rely on AI image-generation gacha. Let the browser lay out real HTML text first, measure bounding boxes after fonts load, then draw seeded hand-drawn SVG strokes underneath.

## When NOT to Use

- Only 1–2 quick one-off diagrams where manual dragging is faster → suggest Excalidraw or Manus instead.
- Photographic covers, anime/illustration posters, or non-text visual art → use an image-generation skill instead.
- Best fit: recurring weekly card series, long-form article breakdowns (4–12 pages), or decks where editing one word must deterministically re-render the exact same style.

## Workflow

Execute these steps in order. Do not skip QA or deliver unverified images.

### Step 1: Confirm Target Format & Output Path

Determine three parameters (infer sensible defaults if the user already stated them; ask only if ambiguous):
- **Canvas size**: Default **A4 portrait** (`794×1123` CSS px / `210mm × 297mm`, exported as 2× high-DPI PNGs + native **`cards.pdf`**). Also supports `3:4` (`810×1080`) or custom `WxH`, plus `--large-font` for mobile-first large text.
- **Output formats**: Always generates standalone editable `cards.html`, per-page PNGs (`card_01.png`…), and a print-ready multi-page **`cards.pdf`** (unless `--no-pdf` or `--html-only` is set).
- **Output directory**: Default to `./output/sketch-cards/<slug>/` unless the user or a global workspace rule specifies another path (e.g. XHS dual-account rules).

*Completion Criterion*: Canvas size, reading mode (standard vs. large-font), and output directory are fixed before drafting content.

### Step 2: Decompose Content into Paginated `cards.json`

Compress and restructure the source article into a paginated JSON deck (`cards.json`). Do not dump raw paragraphs verbatim.

1. **Pacing**: Aim for 2–3 short prose paragraphs + 1 diagram or table per inner page. Split overflowing pages; merge or enrich underfilled pages.
2. **Pick diagram type strictly by relationship** (never pick by visual whim):

| Content Relationship | Diagram Type (`type`) |
| --- | --- |
| Process, pipeline, state transition | `node-graph` |
| Architecture comparison, layers, timeline | `box-diagram` |
| Multi-actor back-and-forth calls | `sequence` |
| Numeric comparison / magnitude | `bar-chart` |
| Multi-option side-by-side comparison | `table` |

3. **Margin notes & mascot restraint**: Put secondary explanations in the right margin (`marginNote`). **Do NOT put a mascot on every page** — judge each page individually and include a mascot on at most **30%–50% of content pages** (typically 1–2 in a 5-page deck, avoiding back-to-back pages):
   - **Add a mascot** only when a paragraph has a sharp counter-intuitive twist, critical warning, or closing emotional punch worth making the reader pause.
   - **Omit the mascot** when the page is already diagram-heavy or purely explanatory — a quiet Kaiti `marginNote` or clean whitespace reads better than forced repetition.
4. **Single-page vs. multi-page numbering**: When the deck has only **1 page**, automatically omit chapter numbers (no leading `1` before the title) and page fractions (`1 / 1`), and use `图 1` / `图 2` instead of `图 1.1` / `图 1.2`.
5. **Schema & style details**: Read [`references/design-and-qa.md`](references/design-and-qa.md) for the exact `cards.json` schema, style replication rules (`拆/比/换/守`), and genre-specific tips (technical postmortem, opinion essay, English long-form).

*Completion Criterion*: `cards.json` is written to the output directory, every page has a clear role (cover/TOC or 1 core point + matched diagram), and zero raw pixel coordinates appear in the JSON.

### Step 3: Generate HTML & Render PNGs with Built-in QA

Run the bundled renderer script against `cards.json`:

```bash
node skills/sketch-note-cards/scripts/render.mjs \
  --input <output-dir>/cards.json \
  --out <output-dir> \
  --size A4
```

Useful flags:
- `--size A4` (default `794×1123`, exports 2× PNGs + A4 `cards.pdf`) or `--size 3:4` / `--size 1080x1440`.
- `--paper white|warm|#HEX`: Paper background preset. Defaults to `white` (`#FFFFFF`, clean for both screen and A4 printing); pass `--paper warm` for classic cream book paper (`#FCFBF8`). Also configurable via `theme.paper` in `cards.json`.
- `--no-pdf`: Skip `cards.pdf` generation if only PNGs are needed.
- `--large-font`: Scales logical canvas down (~0.82×) and raises `deviceScaleFactor` proportionally so fonts/strokes look larger without touching stroke math.
- `--html-only`: Generates the standalone editable `cards.html` without requiring Playwright (user can double-click in any browser, edit text live via `contenteditable`, print to A4 PDF via browser, and strokes redraw automatically).
- `--mutate-test`: Runs synthetic bad-data mutation tests to verify that every QA check genuinely fails when given broken input.

*Completion Criterion*: `cards.html` is generated; `card_01.png`…`card_NN.png` and `cards.pdf` are exported, and the QA report exits with `0` errors.

### Step 4: Resolve QA Failures & Visually Verify

If the renderer flags any QA error, fix the root cause rather than silencing the check (see [`references/design-and-qa.md`](references/design-and-qa.md#troubleshooting--qa-playbook) for the 4 diagnostic rules):
1. **Overflow / Underfill**: Re-paginate `cards.json` (split dense pages, enrich sparse pages) rather than shrinking fonts arbitrarily.
2. **Connector Crossing / Overlap**: Reorder nodes in `cards.json` so nodes targeting the same destination sit adjacent, or split one tangled graph into two simpler graphs.
3. **Punctuation Overlap (`），` or `：「`)**: Check Playwright/Chromium version first before adding CSS hacks.
4. **Suspected Silent QA Bug**: After any template/CSS edit, run `--mutate-test` to confirm every check still turns red on bad data.

Visually inspect the rendered cover and at least one diagram-heavy inner page via `read_file` to verify legibility, margin balance, and stroke clarity.

*Completion Criterion*: Zero QA errors remain, rendered PNGs (or `cards.html` in `--html-only` mode) are visually verified, and clickable file links are reported to the user.

## Customizing or Extending the Template

When the user wants to replicate a **new** reference layout or extend the engine (e.g. new card style, custom mascot/character, or new diagram type), follow the `拆 / 比 / 换 / 守` methodology and the AI expansion checklist in [`references/design-and-qa.md`](references/design-and-qa.md). Always preserve:
- Layout-first HTML measurement (`document.fonts.ready` → measure → draw SVG)
- Deterministic seeded PRNG (`seed` reset per page/draw)
- Automated QA + mutation testing after every layout change
