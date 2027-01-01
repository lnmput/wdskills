#!/usr/bin/env node
/**
 * Sketch Note Cards — Editorial A4 Book-Note HTML, PNG & PDF Renderer with Built-in QA
 *
 * Usage:
 *   node render.mjs --input cards.json --out ./out [--size A4|1080x1440] [--large-font] [--pdf] [--html-only]
 *   node render.mjs --demo --out ./out
 *   node render.mjs --mutate-test [--out ./out]
 */

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const SKILL_ROOT = path.resolve(__dirname, '..');

// A4 at 96 DPI: 794 x 1123 CSS px (210mm x 297mm)
const PRESET_SIZES = {
  a4: [794, 1123],
  '3:4': [810, 1080],
};

const PAPER_PRESETS = {
  white: '#FFFFFF',
  warm: '#FCFBF8',
};

function parseArgs(argv) {
  const opts = {
    input: null,
    out: null,
    size: 'A4',
    paper: null,
    largeFont: false,
    pdf: true,
    htmlOnly: false,
    demo: false,
    mutateTest: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--input') opts.input = argv[++i];
    else if (a === '--out') opts.out = argv[++i];
    else if (a === '--size') opts.size = argv[++i];
    else if (a === '--paper') opts.paper = argv[++i];
    else if (a === '--large-font') opts.largeFont = true;
    else if (a === '--no-pdf') opts.pdf = false;
    else if (a === '--pdf') opts.pdf = true;
    else if (a === '--html-only') opts.htmlOnly = true;
    else if (a === '--demo') opts.demo = true;
    else if (a === '--mutate-test') opts.mutateTest = true;
    else if (a === '-h' || a === '--help') {
      console.log(`Usage:
  node render.mjs --input <cards.json> --out <dir> [--size A4|794x1123|1080x1440] [--paper white|warm|#HEX] [--large-font] [--no-pdf] [--html-only]
  node render.mjs --demo --out <dir> [--html-only]
  node render.mjs --mutate-test [--out <dir>]`);
      process.exit(0);
    }
  }
  return opts;
}

function resolvePaper(cliPaper, deckTheme) {
  const raw = cliPaper || (deckTheme && (deckTheme.paper || deckTheme.paperPreset)) || 'white';
  const key = String(raw).toLowerCase();
  return PAPER_PRESETS[key] || raw;
}

function resolveSize(sizeStr) {
  const key = String(sizeStr || 'A4').toLowerCase();
  if (PRESET_SIZES[key]) return PRESET_SIZES[key];
  const [w, h] = key.split('x').map(Number);
  if (!w || !h) {
    throw new Error(`Invalid --size "${sizeStr}". Use A4, 3:4, or WxH (e.g. 794x1123).`);
  }
  return [w, h];
}

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatRichText(str) {
  return escapeHtml(str).replace(/==(.+?)==/g, '<mark class="hl">$1</mark>');
}

function computeNodeColumns(nodes, edges) {
  const ids = nodes.map((n) => n.id);
  const inDeg = new Map(ids.map((id) => [id, 0]));
  const adj = new Map(ids.map((id) => [id, []]));
  for (const e of edges || []) {
    if (e.dashed) continue; // feedback loops don't push target columns forward
    if (adj.has(e.from) && inDeg.has(e.to)) {
      adj.get(e.from).push(e.to);
      inDeg.set(e.to, inDeg.get(e.to) + 1);
    }
  }
  const col = new Map();
  const queue = ids.filter((id) => inDeg.get(id) === 0);
  if (queue.length === 0 && ids.length > 0) queue.push(ids[0]);
  queue.forEach((id) => col.set(id, 0));

  let head = 0;
  while (head < queue.length) {
    const u = queue[head++];
    const c = col.get(u) || 0;
    for (const v of adj.get(u) || []) {
      const nextCol = Math.max(col.get(v) || 0, c + 1);
      if (!col.has(v) || nextCol > col.get(v)) {
        col.set(v, Math.min(nextCol, 4));
        queue.push(v);
      }
    }
  }
  ids.forEach((id) => {
    if (!col.has(id)) col.set(id, 0);
  });

  const maxCol = Math.max(0, ...col.values());
  const columns = Array.from({ length: maxCol + 1 }, () => []);
  nodes.forEach((n) => {
    columns[col.get(n.id)].push(n);
  });
  return columns;
}

function renderFigureCaption(diagram) {
  if (!diagram.caption && !diagram.figNum) return '';
  const numHtml = diagram.figNum ? `<strong class="fig-num">${escapeHtml(diagram.figNum)}</strong> ` : '';
  return `<figcaption class="fig-caption" contenteditable="true">${numHtml}${formatRichText(diagram.caption || '')}</figcaption>`;
}

function renderDiagram(diagram) {
  if (!diagram || !diagram.type) return '';
  const titleHtml = diagram.title
    ? `<div class="diagram-title" contenteditable="true">${escapeHtml(diagram.title)}</div>`
    : '';
  const capHtml = renderFigureCaption(diagram);

  if (diagram.type === 'node-graph') {
    const columns = computeNodeColumns(diagram.nodes || [], diagram.edges || []);
    const hasLoop = (diagram.edges || []).some((e) => e.dashed);
    const colsHtml = columns
      .map(
        (colNodes) => `
        <div class="ng-col">
          ${colNodes
            .map((n) => {
              const shape = n.shape === 'rect' ? 'rect' : n.shape || 'round-rect';
              const mappedShape = shape === 'rounded' ? 'round-rect' : shape;
              const hi = n.highlight ? ' data-highlight' : '';
              const dashed = n.dashed ? ' data-dashed' : '';
              const shapeCls = mappedShape === 'diamond' ? ' node-diamond' : '';
              const subHtml = n.sub ? `<span class="node-sub">${escapeHtml(n.sub)}</span>` : '';
              return `<div class="node-box${shapeCls}" data-node-id="${escapeHtml(n.id)}" data-sketch="${escapeHtml(mappedShape)}"${hi}${dashed} contenteditable="true"><span class="node-main">${escapeHtml(n.label)}</span>${subHtml}</div>`;
            })
            .join('')}
        </div>`
      )
      .join('');
    return `
      <figure class="diagram-wrap">
        ${titleHtml}
        <div class="node-graph${hasLoop ? ' has-loop' : ''}" data-diagram="node-graph" data-edges="${escapeHtml(JSON.stringify(diagram.edges || []))}">
          ${colsHtml}
        </div>
        ${capHtml}
      </figure>`;
  }

  if (diagram.type === 'box-diagram') {
    const colsHtml = (diagram.columns || [])
      .map((col) => {
        const hi = col.highlight ? ' data-highlight' : '';
        const dashed = col.dashed ? ' data-dashed' : '';
        return `
          <div class="box-col" data-sketch="round-rect"${hi}${dashed}>
            <div class="box-col-head" contenteditable="true">${escapeHtml(col.heading)}</div>
            <ul class="box-col-list">
              ${(col.items || []).map((it) => `<li contenteditable="true">${formatRichText(it)}</li>`).join('')}
            </ul>
          </div>`;
      })
      .join('');
    return `
      <figure class="diagram-wrap">
        ${titleHtml}
        <div class="box-diagram" style="grid-template-columns: repeat(${Math.max(1, (diagram.columns || []).length)}, minmax(0, 1fr));">
          ${colsHtml}
        </div>
        ${capHtml}
      </figure>`;
  }

  if (diagram.type === 'sequence') {
    const actors = diagram.actors || [];
    const steps = diagram.steps || [];
    return `
      <figure class="diagram-wrap">
        ${titleHtml}
        <div class="seq-diagram" data-diagram="sequence" data-steps="${escapeHtml(JSON.stringify(steps))}">
          <div class="seq-actors" style="grid-template-columns: repeat(${Math.max(1, actors.length)}, 1fr);">
            ${actors
              .map(
                (a, idx) =>
                  `<div class="seq-actor" data-actor-idx="${idx}" data-sketch="round-rect" contenteditable="true">${escapeHtml(a)}</div>`
              )
              .join('')}
          </div>
          <div class="seq-steps">
            ${steps
              .map(
                (st, idx) =>
                  `<div class="seq-step" data-seq-step="${idx}"><span class="seq-label" contenteditable="true">${idx + 1}. ${escapeHtml(st.label)}</span></div>`
              )
              .join('')}
          </div>
        </div>
        ${capHtml}
      </figure>`;
  }

  if (diagram.type === 'bar-chart') {
    // Support either flat items or grouped bar sections (like the reference image!)
    const groups = diagram.groups || [{ label: '', items: diagram.items || [] }];
    const allItems = groups.flatMap((g) => g.items || []);
    const maxVal = Number(diagram.max) || Math.max(1, ...allItems.map((it) => Number(it.value) || 0));
    const unit = diagram.unit || '';

    const groupsHtml = groups
      .map(
        (g) => `
        <div class="bar-group">
          ${g.label ? `<div class="bar-group-title" contenteditable="true">${escapeHtml(g.label)}</div>` : ''}
          ${(g.items || [])
            .map((it) => {
              const pct = Math.max(8, Math.min(100, Math.round(((Number(it.value) || 0) / maxVal) * 100)));
              const hi = it.highlight ? ' data-highlight' : '';
              return `
                <div class="bar-row">
                  <div class="bar-label" contenteditable="true">${escapeHtml(it.label)}</div>
                  <div class="bar-track-wrap">
                    <div class="bar-fill" data-sketch="bar"${hi} style="width:${pct}%"></div>
                  </div>
                  <div class="bar-val" contenteditable="true">${escapeHtml(it.value)}${escapeHtml(unit)}</div>
                </div>`;
            })
            .join('')}
        </div>`
      )
      .join('');

    return `
      <figure class="diagram-wrap">
        ${titleHtml}
        <div class="bar-chart">${groupsHtml}</div>
        ${capHtml}
      </figure>`;
  }

  if (diagram.type === 'table') {
    const headers = diagram.headers || [];
    const rows = diagram.rows || [];
    const hlRows = new Set(diagram.highlightRows || []);
    return `
      <figure class="diagram-wrap">
        ${titleHtml}
        <table class="sketch-table" data-sketch="table-box">
          <thead>
            <tr>${headers.map((h) => `<th contenteditable="true">${escapeHtml(h)}</th>`).join('')}</tr>
          </thead>
          <tbody>
            ${rows
              .map(
                (row, rIdx) => `
              <tr${hlRows.has(rIdx) ? ' data-highlight-row' : ''}>
                ${row.map((cell) => `<td contenteditable="true">${formatRichText(cell)}</td>`).join('')}
              </tr>`
              )
              .join('')}
          </tbody>
        </table>
        ${capHtml}
      </figure>`;
  }

  return '';
}

const mascotCache = new Map();
function loadMascotDataUri(name) {
  if (!name) return null;
  if (mascotCache.has(name)) return mascotCache.get(name);
  const candidates = [
    path.join(SKILL_ROOT, 'assets', 'mascots', `${name}.png`),
    path.isAbsolute(name) ? name : path.resolve(process.cwd(), name),
  ];
  for (const p of candidates) {
    if (fs.existsSync(p)) {
      const b64 = fs.readFileSync(p).toString('base64');
      const ext = path.extname(p).toLowerCase() === '.jpg' ? 'jpeg' : 'png';
      const uri = `data:image/${ext};base64,${b64}`;
      mascotCache.set(name, uri);
      return uri;
    }
  }
  return null;
}

function renderBlock(block) {
  const hasNote = Boolean(block.marginNote && String(block.marginNote).trim());
  const mascotUri = loadMascotDataUri(block.mascot);
  const hasMargin = hasNote || Boolean(mascotUri);
  const pointAttr =
    mascotUri && block.pointToHighlight !== false ? ' data-point-hl="true"' : '';
  const mascotHtml = mascotUri
    ? `<img class="mascot-img" src="${mascotUri}" alt="${escapeHtml(block.mascot)}" />`
    : '';
  const noteHtml = hasNote
    ? `<div class="margin-note" contenteditable="true">${formatRichText(block.marginNote)}</div>`
    : '<div class="margin-note"></div>';
  const marginHtml = hasMargin
    ? `<aside class="margin-col${mascotUri ? ' has-mascot' : ''}"${pointAttr}>${mascotHtml}${noteHtml}</aside>`
    : `<aside class="margin-col is-empty"><div class="margin-note"></div></aside>`;

  let mainHtml = '';
  if (block.type === 'paragraph') {
    mainHtml = `<p class="prose" contenteditable="true">${formatRichText(block.text)}</p>`;
  } else if (block.type === 'callout') {
    const lead = block.lead ? `<strong class="callout-lead">${escapeHtml(block.lead)}</strong>` : '';
    mainHtml = `<div class="callout-strip"><span class="callout-bar"></span><p class="callout-text" contenteditable="true">${lead}${formatRichText(block.text)}</p></div>`;
  } else if (block.type === 'bullets') {
    mainHtml = `<ul class="bullet-list">${(block.items || [])
      .map((it) => `<li contenteditable="true">${formatRichText(it)}</li>`)
      .join('')}</ul>`;
  } else if (block.type === 'code') {
    const cap = block.caption ? `<div class="code-cap">${escapeHtml(block.caption)}</div>` : '';
    mainHtml = `<div class="code-wrap" data-sketch="rect">${cap}<pre><code>${escapeHtml(block.code)}</code></pre></div>`;
  } else if (block.type === 'diagram') {
    mainHtml = renderDiagram(block.diagram);
  }

  const mascotOnly = Boolean(mascotUri) && !hasNote;
  const gridCls = !hasMargin
    ? ' no-margin'
    : mascotOnly
    ? ' mascot-only'
    : '';
  return `
    <section class="row-grid${gridCls}">
      <div class="main-col">${mainHtml}</div>
      ${marginHtml}
    </section>`;
}

function renderTakeaway(takeaway) {
  if (!takeaway || (!takeaway.title && !takeaway.text)) return '';
  return `
    <div class="takeaway-box">
      <div class="takeaway-title" contenteditable="true">${escapeHtml(takeaway.title || '小结')}</div>
      <div class="takeaway-text" contenteditable="true">${formatRichText(takeaway.text || '')}</div>
    </div>`;
}

function renderPage(page, idx, total, deck) {
  const isSinglePage = total === 1;
  const pageFrac = isSinglePage ? '' : `${idx + 1} / ${total}`;
  const headerLeft = page.runningHead || deck.title || '';
  const footerLeft = deck.author || deck.subtitle || '';

  if (page.kind === 'cover') {
    const storyHtml = page.story
      ? `<div class="callout-strip"><span class="callout-bar"></span><p class="callout-text" contenteditable="true">${formatRichText(page.story)}</p></div>`
      : '';
    const tocHtml = (page.toc || []).length
      ? `<div class="toc-box" data-sketch="round-rect">
           <div class="toc-heading">目录</div>
           <ol class="toc-list">${page.toc
             .map((t, i) => `<li contenteditable="true"><span class="toc-idx">${i + 1}</span><span>${escapeHtml(t.replace(/^\d+\s*/, ''))}</span></li>`)
             .join('')}</ol>
         </div>`
      : '';
    return `
      <article class="card card-cover" data-kind="cover" data-page="${idx + 1}">
        <svg class="sketch-layer" aria-hidden="true"></svg>
        <header class="card-header">
          <span class="running-head" contenteditable="true">${escapeHtml(page.kicker || deck.subtitle || headerLeft)}</span>
          ${pageFrac ? `<span class="page-num">${pageFrac}</span>` : ''}
        </header>
        <div class="card-body cover-body">
          <div class="cover-head-group">
            <h1 class="cover-title" contenteditable="true">${escapeHtml(page.title || deck.title)}</h1>
            ${page.lead ? `<p class="cover-lead" contenteditable="true">${formatRichText(page.lead)}</p>` : ''}
          </div>
          ${storyHtml}
          ${page.diagram ? renderDiagram(page.diagram) : ''}
          ${tocHtml}
        </div>
        ${renderTakeaway(page.takeaway)}
        <footer class="card-footer">
          <span>${escapeHtml(footerLeft)}</span>
          ${pageFrac ? `<span>${pageFrac}</span>` : ''}
        </footer>
      </article>`;
  }

  const showChapterNum = !isSinglePage && page.number !== null && page.number !== '';
  const chapterNum = page.number !== undefined ? String(page.number) : String(idx);
  return `
    <article class="card card-content" data-kind="content" data-page="${idx + 1}">
      <svg class="sketch-layer" aria-hidden="true"></svg>
      <header class="card-header">
        <span class="running-head" contenteditable="true">${escapeHtml(headerLeft)}</span>
        ${pageFrac ? `<span class="page-num">${pageFrac}</span>` : ''}
      </header>
      <div class="card-body">
        ${
          page.title
            ? `<h2 class="chapter-title" contenteditable="true">${
                showChapterNum ? `<span class="chapter-num">${escapeHtml(chapterNum)}</span>` : ''
              }<span class="chapter-text">${escapeHtml(page.title)}</span></h2>`
            : ''
        }
        ${(page.blocks || []).map(renderBlock).join('')}
      </div>
      ${renderTakeaway(page.takeaway)}
      <footer class="card-footer">
        <span>${escapeHtml(footerLeft)}</span>
        ${pageFrac ? `<span>${pageFrac}</span>` : ''}
      </footer>
    </article>`;
}

function buildHtml(deck, width, height, isA4, paperOverride) {
  const engineCode = fs.readFileSync(path.join(__dirname, 'sketch-engine.js'), 'utf8');
  const theme = Object.assign(
    {
      paper: '#FFFFFF',
      ink: '#1E1D1B',
      muted: '#6E6A63',
      faint: '#9A958E',
      accent: '#C84B31',
      highlight: '#FFE97D',
      highlightAlt: '#F8D856',
    },
    deck.theme || {}
  );
  theme.paper = resolvePaper(paperOverride, deck.theme);
  const pages = deck.pages || [];
  const cardsHtml = pages.map((p, i) => renderPage(p, i, pages.length, deck)).join('\n');

  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>${escapeHtml(deck.title || 'Sketch Note Cards')}</title>
<style>
  @page {
    size: ${isA4 ? 'A4 portrait' : `${width}px ${height}px`};
    margin: 0;
  }
  :root {
    --card-w: ${width}px;
    --card-h: ${height}px;
    --paper: ${theme.paper};
    --ink: ${theme.ink};
    --muted: ${theme.muted};
    --faint: ${theme.faint};
    --accent: ${theme.accent};
    --hl: ${theme.highlight};
    --serif: "Times New Roman", "Songti SC", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", SimSun, serif;
    --kaiti: "Kaiti SC", "STKaiti", KaiTi, "BiauKai", cursive, serif;
    --sans: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, sans-serif;
    --mono: "JetBrains Mono", "SF Mono", Menlo, Consolas, monospace;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 28px;
    background: #EAE6DD;
    color: var(--ink);
    font-family: var(--serif);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 28px;
    -webkit-font-smoothing: antialiased;
  }
  .card {
    position: relative;
    width: var(--card-w);
    height: var(--card-h);
    background: var(--paper);
    padding: 44px 54px 36px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 10px 28px rgba(30, 29, 27, 0.12);
    page-break-after: always;
    break-after: page;
  }
  .card:last-of-type {
    page-break-after: auto;
    break-after: auto;
  }
  @media print {
    body {
      padding: 0;
      margin: 0;
      gap: 0;
      background: var(--paper);
    }
    .card {
      box-shadow: none;
      margin: 0;
    }
  }
  svg.sketch-layer {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 0;
    pointer-events: none;
    overflow: visible;
  }
  .edge-label-layer {
    position: absolute;
    inset: 0;
    z-index: 2;
    pointer-events: none;
  }
  .edge-label {
    position: absolute;
    transform: translate(-50%, -100%);
    font-family: var(--kaiti);
    font-size: 13.5px;
    background: var(--paper);
    padding: 0 5px;
    color: var(--muted);
    white-space: nowrap;
  }
  .card-header, .card-body, .takeaway-box, .card-footer {
    position: relative;
    z-index: 1;
  }
  /* Subtle book running header */
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-family: var(--sans);
    font-size: 13px;
    color: var(--faint);
    letter-spacing: 0.01em;
    margin-bottom: 18px;
    flex-shrink: 0;
  }
  .card-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 18px;
    min-height: 0;
  }
  .cover-body {
    justify-content: space-between;
    gap: 18px;
  }
  .cover-head-group {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .cover-title {
    margin: 0;
    font-size: 37px;
    line-height: 1.26;
    font-weight: 800;
    letter-spacing: -0.01em;
  }
  .cover-lead {
    margin: 0;
    font-size: 20px;
    line-height: 1.76;
    color: #2E2C28;
  }
  /* Editorial numbered chapter title (no red underline) */
  .chapter-title {
    margin: 0;
    display: flex;
    align-items: baseline;
    gap: 14px;
    line-height: 1.2;
  }
  .chapter-num {
    font-family: var(--sans);
    font-size: 44px;
    font-weight: 500;
    color: var(--ink);
    line-height: 1;
  }
  .chapter-text {
    font-family: var(--serif);
    font-size: 34px;
    font-weight: 800;
    color: var(--ink);
  }
  /* Two-column editorial grid with slim right margin note rail */
  .row-grid {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 172px;
    gap: 22px;
    align-items: start;
  }
  .row-grid.mascot-only {
    grid-template-columns: minmax(0, 1fr) 114px;
    gap: 18px;
  }
  .row-grid.no-margin {
    grid-template-columns: minmax(0, 1fr);
  }
  .margin-col.is-empty, .margin-col.is-empty .margin-note {
    display: none;
  }
  .margin-col.has-mascot {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
  }
  .margin-col.has-mascot .margin-note:empty {
    display: none;
  }
  .mascot-img {
    height: 118px;
    width: auto;
    display: block;
    user-select: none;
    pointer-events: none;
  }
  .margin-note {
    font-family: var(--kaiti);
    font-size: 15.5px;
    line-height: 1.65;
    color: var(--muted);
    padding-top: 2px;
  }
  /* Prose & yellow highlighter */
  .prose {
    margin: 0;
    font-size: 19.5px;
    line-height: 1.78;
    color: #23221F;
  }
  mark.hl {
    background: var(--hl);
    color: inherit;
    padding: 1px 4px;
    border-radius: 2px;
    box-decoration-break: clone;
    -webkit-box-decoration-break: clone;
  }
  /* Reference-style yellow vertical bar callout strip */
  .callout-strip {
    display: flex;
    align-items: stretch;
    gap: 12px;
    padding: 3px 0;
  }
  .callout-bar {
    width: 4px;
    border-radius: 2px;
    background: #F4CE46;
    flex-shrink: 0;
  }
  .callout-text {
    margin: 0;
    font-size: 16.5px;
    line-height: 1.72;
    color: #2D2B27;
  }
  .callout-lead {
    font-weight: 700;
    color: var(--ink);
    margin-right: 4px;
  }
  .bullet-list {
    margin: 0;
    padding-left: 22px;
    font-size: 18.5px;
    line-height: 1.76;
  }
  .bullet-list li + li { margin-top: 10px; }
  /* TOC box on cover */
  .toc-box {
    padding: 20px 26px;
  }
  .toc-heading {
    font-family: var(--sans);
    font-size: 14px;
    font-weight: 700;
    color: var(--muted);
    letter-spacing: 0.06em;
    margin-bottom: 12px;
  }
  .toc-list {
    margin: 0;
    padding: 0;
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 10px;
    font-size: 17.5px;
    line-height: 1.6;
  }
  .toc-list li {
    display: flex;
    align-items: baseline;
    gap: 12px;
  }
  .toc-idx {
    font-family: var(--sans);
    font-size: 14px;
    font-weight: 700;
    color: var(--muted);
    min-width: 16px;
  }
  /* Code block */
  .code-wrap {
    padding: 12px 16px;
  }
  .code-cap {
    font-family: var(--sans);
    font-size: 13px;
    color: var(--muted);
    margin-bottom: 4px;
  }
  .code-wrap pre {
    margin: 0;
    font-family: var(--mono);
    font-size: 13.5px;
    line-height: 1.5;
    white-space: pre-wrap;
    word-break: break-word;
  }
  /* Diagrams & figure captions */
  .diagram-wrap {
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .diagram-title {
    font-family: var(--serif);
    font-size: 15.5px;
    font-weight: 700;
    color: var(--ink);
  }
  .fig-caption {
    font-family: var(--serif);
    font-size: 13.5px;
    line-height: 1.55;
    color: var(--muted);
    text-align: center;
    margin-top: 4px;
    font-variant-numeric: lining-nums tabular-nums;
  }
  .fig-num {
    font-family: inherit;
    font-size: inherit;
    color: inherit;
    font-weight: 400;
    margin-right: 4px;
  }
  /* Node Graph */
  .node-graph {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 38px;
    padding: 10px 4px;
  }
  .node-graph.has-loop {
    padding-bottom: 44px;
  }
  .ng-col {
    display: flex;
    flex-direction: column;
    gap: 18px;
    flex: 1;
    align-items: center;
  }
  .node-box {
    padding: 11px 16px;
    font-family: var(--kaiti);
    font-size: 16px;
    line-height: 1.35;
    text-align: center;
    min-width: 96px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
  }
  .node-sub {
    font-family: var(--sans);
    font-size: 12.5px;
    color: var(--muted);
  }
  .node-diamond {
    padding: 18px 22px;
  }
  /* Box Diagram */
  .box-diagram {
    display: grid;
    gap: 18px;
  }
  .box-col {
    padding: 14px 18px;
  }
  .box-col-head {
    font-family: var(--kaiti);
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 8px;
  }
  .box-col-list {
    margin: 0;
    padding-left: 18px;
    font-size: 15.5px;
    line-height: 1.6;
  }
  /* Sequence */
  .seq-diagram {
    padding: 4px 0 8px;
  }
  .seq-actors {
    display: grid;
    gap: 14px;
    margin-bottom: 18px;
  }
  .seq-actor {
    padding: 8px 6px;
    text-align: center;
    font-family: var(--kaiti);
    font-size: 15.5px;
    font-weight: 700;
  }
  .seq-steps {
    display: flex;
    flex-direction: column;
    gap: 24px;
    padding: 4px 0 12px;
  }
  .seq-step {
    text-align: center;
    padding-bottom: 8px;
  }
  .seq-label {
    font-family: var(--kaiti);
    font-size: 14.5px;
    background: var(--paper);
    padding: 1px 8px;
  }
  /* Bar Chart (reference-style right-aligned values + grouped sections) */
  .bar-chart {
    display: flex;
    flex-direction: column;
    gap: 16px;
    padding: 2px 0;
  }
  .bar-group {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .bar-group-title {
    font-family: var(--serif);
    font-size: 14.5px;
    font-weight: 700;
    color: var(--ink);
    margin-bottom: 2px;
  }
  .bar-row {
    display: grid;
    grid-template-columns: 128px minmax(0, 1fr) 68px;
    gap: 12px;
    align-items: center;
  }
  .bar-label {
    font-family: var(--kaiti);
    font-size: 15px;
    text-align: right;
    color: #2D2B27;
  }
  .bar-track-wrap {
    width: 100%;
    display: flex;
    align-items: center;
  }
  .bar-fill {
    height: 25px;
  }
  .bar-val {
    font-family: var(--sans);
    font-size: 15px;
    color: var(--muted);
    text-align: right;
    font-variant-numeric: tabular-nums;
  }
  /* Table */
  .sketch-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 16.5px;
    line-height: 1.55;
  }
  .sketch-table th, .sketch-table td {
    padding: 11px 13px;
    text-align: left;
    vertical-align: top;
  }
  .sketch-table th {
    font-family: var(--kaiti);
    font-weight: 700;
    font-size: 17px;
  }
  /* Bottom Takeaway Action Strip (exact reference pattern) */
  .takeaway-box {
    margin-top: 24px;
    padding-top: 15px;
    border-top: 1.5px solid #2A2926;
    display: grid;
    grid-template-columns: 118px minmax(0, 1fr);
    gap: 16px;
    align-items: baseline;
    flex-shrink: 0;
  }
  .takeaway-title {
    font-family: var(--serif);
    font-size: 16px;
    font-weight: 800;
    color: var(--ink);
  }
  .takeaway-text {
    font-family: var(--serif);
    font-size: 15.5px;
    line-height: 1.68;
    color: #2D2B27;
  }
  /* Subtle editorial footer (no extra top line) */
  .card-footer {
    margin-top: 16px;
    display: flex;
    justify-content: space-between;
    font-family: var(--sans);
    font-size: 12.5px;
    color: var(--faint);
    flex-shrink: 0;
  }
  [contenteditable="true"]:focus {
    outline: 2px dashed var(--accent);
    outline-offset: 2px;
  }
</style>
</head>
<body>
${cardsHtml}
<script>
window.__SKETCH_CONFIG__ = ${JSON.stringify({ seed: deck.seed || 2026, theme })};
</script>
<script>
${engineCode}
</script>
</body>
</html>`;
}

async function loadPlaywright() {
  const searchBases = [process.cwd(), SKILL_ROOT, path.resolve(SKILL_ROOT, '../..')];
  for (const base of searchBases) {
    try {
      const req = createRequire(path.join(base, 'package.json'));
      for (const pkg of ['playwright', 'playwright-core']) {
        try {
          return req(pkg);
        } catch {}
      }
    } catch {}
  }
  for (const pkg of ['playwright', 'playwright-core']) {
    try {
      return await import(pkg);
    } catch {}
  }
  return null;
}

async function launchBrowser(chromium) {
  try {
    return await chromium.launch();
  } catch (err) {
    return await chromium.launch({ channel: 'chrome' });
  }
}

async function runPlaywrightRender(htmlPath, outDir, { width, height, scaleFactor, exportPng = true, exportPdf = true, isA4 = true }) {
  const pw = await loadPlaywright();
  if (!pw) {
    console.warn('⚠️  Playwright not found. Saved editable HTML only. Install with: npm i -D playwright');
    return { skipped: true, qa: null };
  }
  const browser = await launchBrowser(pw.chromium);
  try {
    const page = await browser.newPage({
      viewport: { width: Math.ceil(width + 120), height: Math.ceil(height + 120) },
      deviceScaleFactor: scaleFactor,
    });
    await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(() => window.SketchEngine.renderAllCards());
    await page.waitForTimeout(120);

    const qa = await page.evaluate(() => window.SketchEngine.runSketchQA());

    if (exportPng) {
      const cards = await page.locator('.card').all();
      for (let i = 0; i < cards.length; i++) {
        const pngPath = path.join(outDir, `card_${String(i + 1).padStart(2, '0')}.png`);
        await cards[i].screenshot({ path: pngPath });
      }
    }

    if (exportPdf) {
      const pdfPath = path.join(outDir, 'cards.pdf');
      await page.pdf({
        path: pdfPath,
        ...(isA4 ? { format: 'A4' } : { width: `${width}px`, height: `${height}px` }),
        printBackground: true,
        margin: { top: '0', right: '0', bottom: '0', left: '0' },
      });
      console.log(`📄 Exported PDF: ${pdfPath}`);
    }

    return { skipped: false, qa };
  } finally {
    await browser.close();
  }
}

async function runMutationTests(outDir) {
  fs.mkdirSync(outDir, { recursive: true });
  const badDeck = {
    title: 'Mutation Test Deck',
    seed: 2026,
    pages: [
      {
        kind: 'content',
        number: 1,
        title: '',
        blocks: [{ type: 'paragraph', text: '' }],
      },
      {
        kind: 'content',
        number: 2,
        title: '超长溢出测试',
        blocks: Array.from({ length: 14 }, (_, i) => ({
          type: 'paragraph',
          text: `第 ${i + 1} 段超长占位文本，用来验证当内容明显超出 A4 页面高度时，自动自检一定会捕获垂直溢出错误并直接变红报错。`,
        })),
      },
      {
        kind: 'content',
        number: 3,
        title: '节点穿框测试',
        blocks: [
          {
            type: 'diagram',
            diagram: {
              type: 'node-graph',
              nodes: [
                { id: 'a', label: '起点A' },
                { id: 'b', label: '中间阻挡节点B' },
                { id: 'c', label: '终点C' },
              ],
              edges: [
                { from: 'a', to: 'b' },
                { from: 'b', to: 'c' },
                { from: 'a', to: 'c' },
              ],
            },
          },
          {
            type: 'paragraph',
            text: '说明段落用于撑开页面，避免和太空检测混淆。',
          },
        ],
      },
    ],
  };

  const htmlPath = path.join(outDir, 'mutation-test.html');
  fs.writeFileSync(htmlPath, buildHtml(badDeck, 794, 1123, true), 'utf8');
  const res = await runPlaywrightRender(htmlPath, outDir, {
    width: 794,
    height: 1123,
    scaleFactor: 2,
    exportPng: false,
    exportPdf: false,
    isA4: true,
  });

  if (res.skipped) {
    console.log('Mutation test HTML generated (Playwright unavailable to execute browser assertions):', htmlPath);
    return;
  }

  const [p1, p2, p3] = res.qa.pages;
  const assertions = [
    ['Empty page caught', p1.errors.some((e) => e.includes('almost no content'))],
    ['Vertical overflow caught', p2.errors.some((e) => e.includes('overflows vertically'))],
    ['Connector crossing caught', p3.errors.some((e) => e.includes('crosses node'))],
  ];

  let allRed = true;
  console.log('\n=== Mutation Test Results (Every Bad Case Must Trigger QA Failure) ===');
  for (const [name, caught] of assertions) {
    console.log(`${caught ? '✅ PASS' : '❌ FAIL'} ${name}`);
    if (!caught) allRed = false;
  }
  if (!allRed) {
    console.error('\n❌ Some QA checks failed to turn red on mutated bad data!');
    process.exit(1);
  }
  console.log('\n✅ All mutation tests turned red as expected.');
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const outDir = path.resolve(opts.out || path.join(process.cwd(), 'output', 'sketch-cards-demo'));
  fs.mkdirSync(outDir, { recursive: true });

  if (opts.mutateTest) {
    await runMutationTests(outDir);
    return;
  }

  const inputPath = opts.demo
    ? path.join(SKILL_ROOT, 'assets', 'example-cards.json')
    : opts.input;
  if (!inputPath) {
    console.error('❌ Provide --input <cards.json> or --demo');
    process.exit(1);
  }

  const deck = JSON.parse(fs.readFileSync(path.resolve(inputPath), 'utf8'));
  const [rawW, rawH] = resolveSize(opts.size);
  const isA4 = String(opts.size).toLowerCase() === 'a4' || (rawW === 794 && rawH === 1123);

  const logicalScale = opts.largeFont ? 0.82 : 1.0;
  const logicalW = Math.round(rawW * logicalScale);
  const logicalH = Math.round(rawH * logicalScale);
  const scaleFactor = Number((2 / logicalScale).toFixed(3));

  const htmlPath = path.join(outDir, 'cards.html');
  const resolvedPaper = resolvePaper(opts.paper, deck.theme);
  fs.writeFileSync(htmlPath, buildHtml(deck, logicalW, logicalH, isA4, opts.paper), 'utf8');
  console.log(`✅ Generated editable HTML: ${htmlPath} (${logicalW}x${logicalH}, A4=${isA4}, paper=${resolvedPaper}, scaleFactor=${scaleFactor})`);

  if (opts.htmlOnly) return;

  const { skipped, qa } = await runPlaywrightRender(htmlPath, outDir, {
    width: logicalW,
    height: logicalH,
    scaleFactor,
    exportPng: true,
    exportPdf: opts.pdf,
    isA4,
  });

  if (skipped) return;

  const reportPath = path.join(outDir, 'qa-report.json');
  fs.writeFileSync(reportPath, JSON.stringify(qa, null, 2), 'utf8');
  console.log(`📋 QA report written: ${reportPath}`);
  console.log(`   Punctuation probe: ），=${qa.punctuationProbe.commaRatio}em, ：「=${qa.punctuationProbe.colonRatio}em`);
  for (const w of qa.globalWarnings) console.warn(`⚠️  ${w}`);

  let totalErrors = 0;
  for (const p of qa.pages) {
    if (p.errors.length === 0) {
      console.log(`   ✅ Card #${p.page} (${p.kind}): PASS`);
    } else {
      totalErrors += p.errors.length;
      console.error(`   ❌ Card #${p.page} (${p.kind}):`);
      p.errors.forEach((e) => console.error(`      - ${e}`));
    }
  }

  if (totalErrors > 0) {
    console.error(`\n❌ QA failed with ${totalErrors} error(s). Fix cards.json or layout and re-run.`);
    process.exit(1);
  }
  console.log(`\n🎉 Exported ${qa.pages.length} card PNG(s)${opts.pdf ? ' + cards.pdf' : ''} with 0 QA errors.`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
