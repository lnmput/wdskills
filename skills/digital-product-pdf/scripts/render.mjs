#!/usr/bin/env node

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const A4_WIDTH_PX = 794;   // 210mm @ 96 DPI
const A4_HEIGHT_PX = 1123; // 297mm @ 96 DPI
const PREVIEW_W = 600;     // 3:4 CSS canvas -> 1200x1600 at 2x DPR
const PREVIEW_H = 800;

function usage() {
  console.error('Usage: node render.mjs <input.html> <output-dir>');
  process.exit(1);
}

async function loadPlaywright() {
  const cwdRequire = createRequire(path.join(process.cwd(), 'package.json'));
  for (const pkg of ['playwright', 'playwright-core']) {
    try {
      return cwdRequire(pkg);
    } catch {}
  }
  for (const pkg of ['playwright', 'playwright-core']) {
    try {
      return await import(pkg);
    } catch {}
  }
  console.error(
    '❌ Could not resolve "playwright". Install it in your workspace with:\n   npm i -D playwright'
  );
  process.exit(1);
}

async function launchBrowser(chromium) {
  try {
    return await chromium.launch();
  } catch (err) {
    try {
      return await chromium.launch({ channel: 'chrome' });
    } catch {
      throw err;
    }
  }
}

async function renderMockup(browser, htmlMarkup, outPath) {
  const mockupPage = await browser.newPage({
    viewport: { width: PREVIEW_W, height: PREVIEW_H },
    deviceScaleFactor: 2
  });
  await mockupPage.setContent(htmlMarkup, { waitUntil: 'load' });
  await mockupPage.screenshot({ path: outPath });
  await mockupPage.close();
}

function buildCoverMockupHtml(coverDataUrl) {
  return `<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: ${PREVIEW_W}px;
    height: ${PREVIEW_H}px;
    background: linear-gradient(160deg, #F4F4F5 0%, #E4E4E7 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
  }
  .sheet {
    width: 486px;
    height: 687px;
    background: #FFFFFF;
    border-radius: 6px;
    overflow: hidden;
    box-shadow:
      0 22px 48px rgba(17, 17, 17, 0.16),
      0 4px 12px rgba(17, 17, 17, 0.08),
      0 0 0 1px rgba(17, 17, 17, 0.06);
  }
  .sheet img {
    width: 100%;
    height: 100%;
    display: block;
    object-fit: cover;
  }
</style>
</head>
<body>
  <div class="sheet"><img src="${coverDataUrl}" alt="Cover" /></div>
</body>
</html>`;
}

function buildSpreadMockupHtml(leftDataUrl, rightDataUrl) {
  if (!rightDataUrl) {
    return buildCoverMockupHtml(leftDataUrl);
  }
  return `<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: ${PREVIEW_W}px;
    height: ${PREVIEW_H}px;
    background: linear-gradient(155deg, #F4F4F5 0%, #E4E4E7 100%);
    position: relative;
    overflow: hidden;
  }
  .sheet {
    position: absolute;
    width: 344px;
    height: 486px;
    background: #FFFFFF;
    border-radius: 5px;
    overflow: hidden;
    box-shadow:
      0 20px 44px rgba(17, 17, 17, 0.16),
      0 4px 10px rgba(17, 17, 17, 0.08),
      0 0 0 1px rgba(17, 17, 17, 0.06);
  }
  .sheet img {
    width: 100%;
    height: 100%;
    display: block;
    object-fit: cover;
  }
  .back {
    top: 64px;
    left: 42px;
    transform: rotate(-2.2deg);
    z-index: 1;
  }
  .front {
    bottom: 62px;
    right: 40px;
    transform: rotate(1.6deg);
    z-index: 2;
  }
</style>
</head>
<body>
  <div class="sheet back"><img src="${leftDataUrl}" alt="Page 2" /></div>
  <div class="sheet front"><img src="${rightDataUrl}" alt="Page 3" /></div>
</body>
</html>`;
}

function buildOverviewMockupHtml(dataUrls) {
  const count = dataUrls.length;
  const cols = count <= 4 ? 2 : 3;
  const cardWidth = cols === 2 ? 236 : 162;
  const cardHeight = Math.round(cardWidth * (A4_HEIGHT_PX / A4_WIDTH_PX));
  const gap = cols === 2 ? 24 : 18;
  const tiles = dataUrls
    .map(
      (url, i) =>
        `<div class="tile"><img src="${url}" alt="Page ${i + 1}" /></div>`
    )
    .join('\n    ');

  return `<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: ${PREVIEW_W}px;
    height: ${PREVIEW_H}px;
    background: linear-gradient(160deg, #F4F4F5 0%, #E4E4E7 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
  }
  .grid {
    display: grid;
    grid-template-columns: repeat(${cols}, ${cardWidth}px);
    gap: ${gap}px;
    align-content: center;
    justify-content: center;
  }
  .tile {
    width: ${cardWidth}px;
    height: ${cardHeight}px;
    background: #FFFFFF;
    border-radius: 4px;
    overflow: hidden;
    box-shadow:
      0 10px 24px rgba(17, 17, 17, 0.13),
      0 2px 6px rgba(17, 17, 17, 0.07),
      0 0 0 1px rgba(17, 17, 17, 0.06);
  }
  .tile img {
    width: 100%;
    height: 100%;
    display: block;
    object-fit: cover;
  }
</style>
</head>
<body>
  <div class="grid">
    ${tiles}
  </div>
</body>
</html>`;
}

function selectOverviewIndices(totalPages, maxTiles = 9) {
  if (totalPages <= maxTiles) {
    return Array.from({ length: totalPages }, (_, i) => i);
  }
  const indices = new Set([0, totalPages - 1]);
  const step = (totalPages - 1) / (maxTiles - 1);
  for (let i = 1; i < maxTiles - 1; i++) {
    indices.add(Math.round(i * step));
  }
  return Array.from(indices).sort((a, b) => a - b).slice(0, maxTiles);
}

async function main() {
  const inputArg = process.argv[2];
  const outDirArg = process.argv[3];
  if (!inputArg || !outDirArg) usage();

  const htmlPath = path.resolve(inputArg);
  const outDir = path.resolve(outDirArg);

  if (!fs.existsSync(htmlPath)) {
    console.error(`❌ Input HTML not found: ${htmlPath}`);
    process.exit(1);
  }
  fs.mkdirSync(outDir, { recursive: true });

  const { chromium } = await loadPlaywright();
  const browser = await launchBrowser(chromium);

  try {
    const page = await browser.newPage({
      viewport: { width: A4_WIDTH_PX, height: A4_HEIGHT_PX },
      deviceScaleFactor: 2
    });

    await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'networkidle' });

    // Inspect .page containers for content overflow and footer safety collisions.
    const pageDiagnostics = await page.evaluate(() => {
      const nodes = Array.from(document.querySelectorAll('.page'));
      return nodes.map((el, idx) => {
        const overflowPx = Math.max(0, Math.round(el.scrollHeight - el.clientHeight));
        let footerCollisionPx = 0;
        const footer = el.querySelector('.page-footer');
        if (footer) {
          const footerTop = footer.getBoundingClientRect().top;
          const minGapPx = 8;
          for (const child of Array.from(el.children)) {
            if (child === footer || child.contains(footer)) continue;
            const rect = child.getBoundingClientRect();
            if (rect.height === 0 && rect.width === 0) continue;
            const intrusion = Math.round(rect.bottom - (footerTop - minGapPx));
            if (intrusion > footerCollisionPx) {
              footerCollisionPx = intrusion;
            }
          }
        }
        return {
          index: idx + 1,
          clientHeight: Math.round(el.clientHeight),
          scrollHeight: Math.round(el.scrollHeight),
          overflowPx,
          footerCollisionPx
        };
      });
    });

    const pageCount = pageDiagnostics.length;
    const overflows = pageDiagnostics.filter(p => p.overflowPx > 2);
    const footerCollisions = pageDiagnostics.filter(p => p.footerCollisionPx > 0);

    // 1. Export print-ready A4 PDF.
    const pdfPath = path.join(outDir, 'product.pdf');
    await page.pdf({
      path: pdfPath,
      format: 'A4',
      printBackground: true,
      preferCSSPageSize: true,
      margin: { top: '0mm', right: '0mm', bottom: '0mm', left: '0mm' }
    });

    // 2. Capture individual pages for crisp 3:4 storefront mockups.
    const coverPath = path.join(outDir, 'preview_cover.png');
    const spreadPath = path.join(outDir, 'preview_spread.png');
    const overviewPath = path.join(outDir, 'preview_overview.png');

    if (pageCount > 0) {
      const pageLocators = page.locator('.page');
      const cache = new Map();
      const capturePage = async idx => {
        if (!cache.has(idx)) {
          const buf = await pageLocators.nth(idx).screenshot();
          cache.set(idx, `data:image/png;base64,${buf.toString('base64')}`);
        }
        return cache.get(idx);
      };

      const coverDataUrl = await capturePage(0);
      await renderMockup(browser, buildCoverMockupHtml(coverDataUrl), coverPath);

      if (pageCount >= 3) {
        const p2Url = await capturePage(1);
        const p3Url = await capturePage(2);
        await renderMockup(browser, buildSpreadMockupHtml(p2Url, p3Url), spreadPath);
      } else if (pageCount === 2) {
        const p2Url = await capturePage(1);
        await renderMockup(browser, buildSpreadMockupHtml(p2Url, null), spreadPath);
      } else {
        await renderMockup(browser, buildCoverMockupHtml(coverDataUrl), spreadPath);
      }

      const overviewIndices = selectOverviewIndices(pageCount, 9);
      const overviewUrls = [];
      for (const idx of overviewIndices) {
        overviewUrls.push(await capturePage(idx));
      }
      await renderMockup(browser, buildOverviewMockupHtml(overviewUrls), overviewPath);
    } else {
      await page.screenshot({
        path: coverPath,
        clip: { x: 0, y: 0, width: A4_WIDTH_PX, height: 1058 }
      });
      await page.evaluate(h => window.scrollTo(0, h), A4_HEIGHT_PX);
      await page.waitForTimeout(200);
      await page.screenshot({
        path: spreadPath,
        clip: { x: 0, y: 0, width: A4_WIDTH_PX, height: 1058 }
      });
      fs.copyFileSync(coverPath, overviewPath);
    }

    console.log(`✅ Generated digital product assets in: ${outDir}`);
    console.log(`   - PDF:      ${pdfPath}${pageCount ? ` (${pageCount} pages)` : ''}`);
    console.log(`   - Cover:    ${coverPath}`);
    console.log(`   - Spread:   ${spreadPath}`);
    console.log(`   - Overview: ${overviewPath}`);

    if (overflows.length > 0) {
      console.warn('⚠️  Page overflow detected (content may clip in print):');
      for (const item of overflows) {
        console.warn(
          `   - Page ${item.index}: overflow +${item.overflowPx}px (scrollHeight ${item.scrollHeight} > clientHeight ${item.clientHeight})`
        );
      }
    }

    if (footerCollisions.length > 0) {
      console.warn('⚠️  Footer safety-zone collision detected:');
      for (const item of footerCollisions) {
        console.warn(
          `   - Page ${item.index}: body content intrudes +${item.footerCollisionPx}px into the footer clearance zone`
        );
      }
    }
  } finally {
    await browser.close();
  }
}

main().catch(err => {
  console.error(`❌ Render failed: ${err.message}`);
  process.exit(1);
});
