# Print-Safe A4 HTML/CSS Reference

Use this boilerplate when generating `output/<slug>/product.html`. Keeping `@page { size: A4; margin: 0; }` while placing `18mm 16mm 24mm` padding on `.page` guarantees identical geometry between `product.pdf` and the 3:4 PNG storefront previews, reserves a clean footer safety zone, and prevents awkward mid-card page splits.

## Core Layout & Ergonomics Rules

- **Page container**: Every page MUST be a `<section class="page">` with `width: 210mm; height: 297mm; padding: 18mm 16mm 24mm; box-sizing: border-box; overflow: hidden; position: relative;`.
- **Cover page**: Add class `page--cover` to Page 1 and omit `.page-header` and `.page-footer` so the cover stays clean.
- **No mismatched numbering**: If you include a `.page-header`, show the workbook title and section label (e.g., `PHASE 01 · DAYS 01–07`) without a separate `01 / 02 / 03` counter that conflicts with `PAGE 02 / 12`.
- **Single font family**: Use the same system Chinese-safe sans-serif stack on both cover and interior pages. Never load Google Fonts, CDNs, or remote images.
- **Monochrome-first contrast**: Primary ink `#111111`, secondary text `#52525B`, hairlines `#D4D4D8`, subtle fills `#F4F4F5`, paper `#FFFFFF`. Limit color to one restrained accent (`--accent: #2563EB` or `#D97706`, or `#111111` for pure B&W) that prints crisply in grayscale.
- **Writable spacing**:
  - Reflection write-lines: `.write-line { height: 9.5mm; }` (minimum `9mm`).
  - Handwritten table cells: `min-height: 11mm` / generous vertical padding (`3.2mm 3mm`), and handwritten note columns at least `45mm` wide.
  - Printable checkboxes: `>= 4.2mm × 4.2mm`.
  - Cut-out cards: Keep at least `6mm` gap above `.page-footer` (or place inside the `24mm` bottom safe boundary).

## Minimalist Boilerplate

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <title>Product Title</title>
  <style>
    :root {
      --ink: #111111;
      --muted: #52525B;
      --line: #D4D4D8;
      --line-strong: #18181B;
      --surface: #F4F4F5;
      --paper: #FFFFFF;
      --accent: #111111; /* Use #2563EB or #D97706 for single-accent editions */
    }

    @page {
      size: A4;
      margin: 0;
    }

    * {
      box-sizing: border-box;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }

    html, body {
      margin: 0;
      padding: 0;
      background: #E4E4E7;
      color: var(--ink);
      font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
      font-size: 9.8pt;
      line-height: 1.55;
    }

    .page {
      width: 210mm;
      height: 297mm;
      padding: 18mm 16mm 24mm;
      margin: 0 auto;
      background: var(--paper);
      position: relative;
      overflow: hidden;
      page-break-after: always;
      break-after: page;
    }

    .page:last-child {
      page-break-after: auto;
      break-after: auto;
    }

    .page--cover {
      padding: 22mm 18mm 20mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }

    @media print {
      html, body {
        background: var(--paper);
      }
      .page {
        margin: 0;
      }
    }

    /* Running Chrome (Interior Pages Only) */
    .page-header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      font-size: 8pt;
      color: var(--muted);
      border-bottom: 0.75pt solid var(--line-strong);
      padding-bottom: 2.2mm;
      margin-bottom: 6mm;
      letter-spacing: 0.04em;
    }

    .page-footer {
      position: absolute;
      left: 16mm;
      right: 16mm;
      bottom: 10mm;
      display: flex;
      justify-content: space-between;
      font-size: 8pt;
      color: var(--muted);
      border-top: 0.5pt solid var(--line);
      padding-top: 2mm;
    }

    /* Typography */
    .kicker {
      font-size: 8.2pt;
      font-weight: 700;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 3mm;
    }

    h1 {
      font-size: 30pt;
      line-height: 1.18;
      font-weight: 800;
      margin: 0 0 5mm;
      letter-spacing: -0.02em;
    }

    h2 {
      font-size: 15pt;
      line-height: 1.3;
      font-weight: 700;
      margin: 0 0 3mm;
      padding-bottom: 2.5mm;
      border-bottom: 1.5pt solid var(--line-strong);
    }

    h3 {
      font-size: 10.5pt;
      font-weight: 700;
      margin: 0 0 2.5mm;
    }

    .subtitle {
      font-size: 11pt;
      color: var(--muted);
      margin: 0;
    }

    /* Reusable Printable Components */
    .badge {
      display: inline-block;
      padding: 1.5mm 3.5mm;
      border: 1pt solid var(--accent);
      color: var(--accent);
      font-size: 8.2pt;
      font-weight: 600;
      border-radius: 1.5mm;
      letter-spacing: 0.06em;
    }

    .card {
      border: 0.8pt solid var(--line);
      border-radius: 2mm;
      padding: 4.5mm 5mm;
      margin-bottom: 4.5mm;
      background: var(--paper);
    }

    .card-muted {
      background: var(--surface);
      border-color: transparent;
    }

    .cut-card {
      border: 1pt dashed var(--line-strong);
      border-radius: 2mm;
      padding: 4.5mm 5.5mm;
      margin-top: 5mm;
      background: var(--paper);
    }

    .write-line {
      border-bottom: 0.75pt solid var(--line);
      height: 9.5mm;
      width: 100%;
    }

    .cb {
      display: inline-block;
      width: 4.4mm;
      height: 4.4mm;
      border: 1pt solid var(--line-strong);
      border-radius: 0.8mm;
      vertical-align: middle;
      margin-right: 2mm;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 3mm;
      font-size: 9pt;
    }

    th, td {
      border: 0.7pt solid var(--line);
      padding: 3.2mm 3mm;
      text-align: left;
      vertical-align: middle;
    }

    .write-table td {
      height: 12mm;
    }

    th {
      background: var(--surface);
      font-weight: 700;
    }
  </style>
</head>
<body>
  <section class="page page--cover">
    <!-- Page 1: Cover (no running header or footer) -->
  </section>
  <section class="page">
    <header class="page-header">
      <span>产品名称</span>
      <span>QUICK START</span>
    </header>
    <!-- Interior content -->
    <footer class="page-footer">
      <span>WORKBOOK EDITION</span>
      <span>PAGE 02 / 12</span>
    </footer>
  </section>
</body>
</html>
```
