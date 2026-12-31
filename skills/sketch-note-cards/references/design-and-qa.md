# Sketch Note Cards — Design, Schema & QA Reference

This reference captures the complete methodology, `cards.json` schema, and troubleshooting playbook derived from the "书刊手记风" (editorial book-note) code-drawn card system.

---

## 1. Why Code-Drawn SVG Feels Hand-Drawn (4 Core Principles)

1. **Layout First, Measure Second, Stroke Last**
   - All text, tables, code snippets, and margin notes are standard HTML/CSS laid out by the browser.
   - Wait for `document.fonts.ready`, then read each element's real `offsetLeft / offsetTop / offsetWidth / offsetHeight` (or `getBoundingClientRect()` relative to the card container).
   - Draw SVG strokes on an underlying `<svg>` layer (`z-index: 0`, content at `z-index: 1`). Editing text never requires recalculating coordinates.
2. **Double-Pass Strokes**
   - Every ink line is drawn twice:
     - Pass 1: thicker & darker (`stroke-width: 2.4–2.6`, `opacity: 0.92–0.95`, tiny jitter `0.7px`) to establish the skeleton.
     - Pass 2: thinner & lighter (`stroke-width: 1.4–1.6`, `opacity: 0.45–0.5`, wider jitter `2.2–2.4px`) to create natural pen re-stroke texture.
3. **Overshoot & Subtle Bow**
   - Line endpoints extend past corners by `over + rand() * 4` px (default `over = 4`, configurable from `1` restrained to `12` loose).
   - Midpoints bow slightly via a quadratic Bezier curve (`Q`), scaled by `Math.min(9, len * 0.03)` so straight lines lose their machine-cut stiffness.
4. **Deterministic Fixed Seed (PRNG)**
   - Reset `seed` before every `draw()` using a Park-Miller LCG (`seed = seed * 16807 % 2147483647`).
   - Same JSON renders pixel-identically every run; editing text later on the page does not jitter earlier boxes; automated visual/DOM checks remain stable.

---

## 2. Replicating a Reference Style (`拆 · 比 · 换 · 守`)

When adapting a new visual style into this factory:
- **拆 (Deconstruct)**: List concrete visual atoms (e.g., Songti/Serif body, Kaiti margin notes, warm paper `#FAF8F3`, ink `#1D1D1B`, yellow highlighter `#FFE985`, right-column margin rail).
- **比 (Compare)**: Render 2–3 pages using the same test content and view side-by-side against the reference to spot spacing, weight, and rhythm gaps immediately.
- **换 (Replace)**: Swap in your own content, palette accents, and original margin icons/characters; add practical variants like mobile large-font mode.
- **守 (Respect Boundaries)**: Layouts and typography systems can be studied and rebuilt in code, but never copy someone else's illustrations, characters, or copy; always credit inspiration sources.

---

## 3. `cards.json` Schema

Top-level object:

```json
{
  "title": "Deck Title",
  "subtitle": "Short deck subtitle",
  "author": "@handle",
  "seed": 2026,
  "theme": {
    "paper": "#FAF8F3",
    "ink": "#1D1D1B",
    "muted": "#5C5852",
    "accent": "#C84B31",
    "highlight": "#FFE985",
    "highlightAlt": "#FFDC55",
    "loose": false
  },
  "pages": [ ... ]
}
```

### Page Types

#### A. Cover Page (`"kind": "cover"`)
```json
{
  "kind": "cover",
  "kicker": "技术实测 · 书刊手记",
  "title": "主标题（控制在 18–26 字以内）",
  "lead": "一句话点出核心矛盾或结论。",
  "diagram": { ... },
  "toc": [
    "01 为什么传统方案容易失控",
    "02 五种图型的选择对照表",
    "03 自动化自检与踩坑排查"
  ],
  "footerNote": "共 5 页 · 可直接改字重绘"
}
```

#### B. Content Page (`"kind": "content"`)
```json
{
  "kind": "content",
  "sectionTag": "01 / 核心原理",
  "title": "页面小标题",
  "blocks": [
    { "type": "paragraph", "text": "正文段落，支持 ==荧光笔高亮== 语法。", "mascot": "laptop", "pointToHighlight": true, "marginNote": "可选的右侧楷体边注" },
    { "type": "callout", "lead": "核心提示。", "text": "黄色竖条高亮提示语。" },
    { "type": "diagram", "diagram": { ... }, "marginNote": "针对这张图的重点提醒", "callout": "重点！" },
    { "type": "bullets", "items": ["要点一", "要点二"], "marginNote": "" },
    { "type": "code", "code": "const seed = 2026;", "caption": "固定种子示例" }
  ]
}
```

### Built-in Mascot Library (`assets/mascots/`, Transparent RGBA PNGs)

Use `"mascot": "<name>"` and `"pointToHighlight": true` sparingly (at most 30%–50% of content pages, avoiding back-to-back pages):

| Name | Pose | Best Used For |
| --- | --- | --- |
| `laptop` | Holding laptop | Technical demos, code walkthroughs, hands-on benchmarks |
| `point` | Pointing left | Highlighting a core thesis or critical takeaway |
| `think` | Hand on chin | Counter-intuitive questions, skepticism, myth-busting |
| `coffee` | Holding coffee mug | Warm closing reflections, calm perspective |
| `warn` | Holding blank yellow card | Pitfalls, "do not do this" warnings, risk alerts |
| `shrug` | Shrugging palms up | Satire, calling out hype/nonsense, ironic twists |
| `eureka` | Index finger up + lightbulb | Key insight, breakthrough method, "aha" moment |
| `note` | Writing in pocket notebook | Summaries, checklists, study/reading recaps |

### Supported Diagram Types (`diagram.type`)

1. **`node-graph`** — Flows, pipelines, state transitions (auto-columned, no manual coordinates):
```json
{
  "type": "node-graph",
  "title": "渲染管线",
  "nodes": [
    { "id": "a", "label": "先排字", "shape": "rect" },
    { "id": "b", "label": "量位置", "shape": "rounded" },
    { "id": "c", "label": "是否通过?", "shape": "diamond" },
    { "id": "d", "label": "再描线", "shape": "rect", "highlight": true }
  ],
  "edges": [
    { "from": "a", "to": "b" },
    { "from": "b", "to": "c" },
    { "from": "c", "to": "d", "label": "通过" }
  ]
}
```
Supported shapes: `rect`, `rounded`, `diamond`, `cylinder`.

2. **`box-diagram`** — Side-by-side comparisons, layers, timelines:
```json
{
  "type": "box-diagram",
  "title": "新旧方案对比",
  "columns": [
    { "heading": "传统方案", "items": ["AI 生图抽卡", "改一字整张重画"], "dashed": true },
    { "heading": "代码手绘工厂", "items": ["先排字再描线", "固定种子可自检"], "highlight": true }
  ]
}
```

3. **`sequence`** — Multi-actor interactions:
```json
{
  "type": "sequence",
  "title": "渲染与自检时序",
  "actors": ["JSON", "浏览器排版", "SVG画笔", "QA自检"],
  "steps": [
    { "from": 0, "to": 1, "label": "注入内容并等字体加载" },
    { "from": 1, "to": 2, "label": "读取真实宽高坐标" },
    { "from": 2, "to": 3, "label": "检查溢出/叠线/标点" }
  ]
}
```

4. **`bar-chart`** — Numeric comparison with hand-drawn hachure fill:
```json
{
  "type": "bar-chart",
  "title": "方案体积与可控性对比",
  "unit": "行",
  "items": [
    { "label": "演示版画笔", "value": 56 },
    { "label": "完整版画笔", "value": 104, "highlight": true }
  ]
}
```

5. **`table`** — Multi-option side-by-side comparison with optional row/cell highlight:
```json
{
  "type": "table",
  "title": "内容与图型对照",
  "headers": ["内容关系", "推荐图型", "说明"],
  "rows": [
    ["流程 / 状态变化", "节点图", "只写节点与连线"],
    ["数字比大小", "横条图", "带手绘排线填充"]
  ],
  "highlightRows": [1]
}
```

---

## 4. Genre-Specific Decomposition Tips

- **Technical Postmortem / Engineering Deep-Dive**: Data and architectures are already explicit; risk is sparse/underfilled pages. Add concrete metrics, before/after contrasts, or short code snippets to balance visual density.
- **Pure Opinion / Essay**: No ready-made tables or architectures; risk is over-interpreting or making diagrams claim more certainty than the original prose. Keep diagrams strictly faithful to the author's argument structure.
- **English Long-Form**: Words wrap wider than Chinese characters; leave extra horizontal padding and expect 20–30% more pages or shorter labels inside diagram boxes.

---

## 5. Troubleshooting & QA Playbook (4 Diagnostic Rules)

### Rule 1: Overlapping Chinese Punctuation (`），` / `：「`) → Check Browser Version First
- **Symptom**: Full-width comma overlaps the closing parenthesis in Kaiti/Songti, while DOM overflow checks still pass.
- **Cause**: Older Chromium/Playwright versions apply double punctuation kerning.
- **Fix**: Upgrade Playwright/Chromium to match the locked version instead of adding fragile CSS kerning hacks; keep the automated punctuation-width check in QA (verifying `），` and `：「` occupy ~1.4–1.6 em width).

### Rule 2: Worried Text Looks Too Small on Mobile → Separate Cover vs. Inner Pages
- **Rule of thumb**: `renderedPx = fontSize * 390 / canvasWidth`.
- **Cover / Feed card**: Enforce readability strictly (must be legible without tapping).
- **Inner swipeable pages**: Test on an actual phone before over-reacting.
- **Large-Font Mode Trick**: Never manually edit dozens of font sizes and stroke widths. Shrink the logical canvas proportionally (e.g. `0.75×`) and raise Playwright's `deviceScaleFactor` by `1 / 0.75`, then re-paginate. Stroke code stays untouched.

### Rule 3: Tangled or Overlapping Connector Lines → Reorder or Split
- **Symptom**: Two unrelated edges in a `node-graph` overlap in the gutter between columns.
- **Cause**: Not every graph topology can be saved by routing heuristics; lowering strictness silently passes broken graphs.
- **Fix**: Let QA hard-fail on overlapping edges, then either reorder nodes in `cards.json` so nodes sharing a target sit together, or split one dense graph into two smaller graphs.

### Rule 4: All Checks Green, But Image Looks Wrong → Mutation Test (`故意改坏验证`)
- **Symptom**: Empty margin notes still leave extra vertical gap, or `display: contents` causes container-width overflow checks to measure `0`.
- **Fix**:
  - Set empty margin-note containers to `display: none`.
  - Measure actual text nodes / Range rects for overflow, not just wrapper widths.
  - After every layout or CSS refactor, run `--mutate-test` (injecting empty pages, overflowing code, and crossing edges) to prove every QA rule genuinely turns red.
