#!/usr/bin/env node

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

function usage() {
  console.error('Usage: node build.mjs <output-dir>');
  process.exit(1);
}

const rawOutDir = process.argv[2];
if (!rawOutDir) usage();

const outDir = path.resolve(rawOutDir);
const srcDir = path.join(outDir, '99_源码与素材');
const pdfOutDir = path.join(outDir, '01_成品PDF');
const xhsOutDir = path.join(outDir, '02_小红书发布');
const xianyuOutDir = path.join(outDir, '03_闲鱼上架');

function resolveHtml(fileName) {
  const inSrc = path.join(srcDir, fileName);
  if (fs.existsSync(inSrc)) return inSrc;
  const inRoot = path.join(outDir, fileName);
  if (fs.existsSync(inRoot)) return inRoot;
  return null;
}

const productHtml = resolveHtml('product.html');
const slidesHtml = resolveHtml('slides.html');
const xianyuHtml = resolveHtml('xianyu.html');

const hasProduct = Boolean(productHtml);
const hasSlides = Boolean(slidesHtml);
const hasXianyu = Boolean(xianyuHtml);

if (!hasProduct && !hasSlides && !hasXianyu) {
  console.error(
    `❌ Missing product.html, slides.html, and xianyu.html in: ${outDir} (or ${srcDir})`
  );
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

async function detectOverflow(page, selector, label) {
  return page.evaluate(
    ({ sel, lbl }) => {
      const nodes = Array.from(document.querySelectorAll(sel));
      const warnings = [];
      nodes.forEach((el, idx) => {
        const overflowY = Math.ceil(el.scrollHeight - el.clientHeight);
        const overflowX = Math.ceil(el.scrollWidth - el.clientWidth);
        if (overflowY > 2 || overflowX > 2) {
          warnings.push(
            `${lbl} #${idx + 1} overflows container (x: +${Math.max(0, overflowX)}px, y: +${Math.max(0, overflowY)}px)`
          );
        }
      });
      return { count: nodes.length, warnings };
    },
    { sel: selector, lbl: label }
  );
}

const { chromium } = await loadPlaywright();
const browser = await launchBrowser(chromium);

const allWarnings = [];
const summaryParts = [];

try {
  // 1. 渲染 A4 打印版商品 PDF（自动读取 <meta name="pdf-filename"> 或命令行第2参数作为真实中文文件名）
  if (hasProduct) {
    const pdfPage = await browser.newPage({
      viewport: { width: 794, height: 1123 },
      deviceScaleFactor: 2
    });
    await pdfPage.goto(pathToFileURL(productHtml).href, { waitUntil: 'networkidle' });
    const pdfCheck = await detectOverflow(pdfPage, '.page', 'PDF .page');
    allWarnings.push(...pdfCheck.warnings);
    const metaInfo = await pdfPage.evaluate(() => {
      const nameMeta = document.querySelector('meta[name="pdf-filename"]');
      const sampleMeta = document.querySelector('meta[name="sample-pages"]');
      const title = (document.title || '').trim();
      const fallbackName = title ? title.split(/[·|｜—\-]/)[0].trim() : '';
      return {
        pdfName: (nameMeta && nameMeta.content && nameMeta.content.trim()) || fallbackName,
        samplePages: (sampleMeta && sampleMeta.content && sampleMeta.content.trim()) || ''
      };
    });
    const rawPdfName = (process.argv[3] || metaInfo.pdfName || 'product')
      .replace(/\.pdf$/i, '')
      .replace(/[\\/:*?"<>|]/g, '')
      .trim() || 'product';
    const pdfFilename = `${rawPdfName}.pdf`;
    fs.mkdirSync(pdfOutDir, { recursive: true });
    await pdfPage.pdf({
      path: path.join(pdfOutDir, pdfFilename),
      format: 'A4',
      printBackground: true,
      preferCSSPageSize: true,
      margin: { top: '0mm', right: '0mm', bottom: '0mm', left: '0mm' }
    });
    summaryParts.push(`01_成品PDF/${pdfFilename} (${pdfCheck.count} 页)`);

    // 若声明了 <meta name="sample-pages" content="2-3">，自动额外生成小红书原生「文件」免费试看版 PDF
    if (metaInfo.samplePages) {
      const sampleFilename = `${rawPdfName}_试看版.pdf`;
      await pdfPage.pdf({
        path: path.join(pdfOutDir, sampleFilename),
        format: 'A4',
        printBackground: true,
        preferCSSPageSize: true,
        pageRanges: metaInfo.samplePages,
        margin: { top: '0mm', right: '0mm', bottom: '0mm', left: '0mm' }
      });
      summaryParts.push(`01_成品PDF/${sampleFilename} (试看页 ${metaInfo.samplePages})`);
    }
    await pdfPage.close();
  }

  // 2. 渲染小红书 5 张 3:4 (1080x1440) 组图
  if (hasSlides) {
    const slidePage = await browser.newPage({
      viewport: { width: 1080, height: 1440 },
      deviceScaleFactor: 2 // 输出 2160x2880 超清视网膜大图
    });
    await slidePage.goto(pathToFileURL(slidesHtml).href, { waitUntil: 'networkidle' });
    const slideCheck = await detectOverflow(slidePage, '.slide', 'Carousel .slide');
    allWarnings.push(...slideCheck.warnings);

    const slides = await slidePage.locator('.slide').all();
    if (slides.length === 0) {
      throw new Error('No .slide elements found in slides.html');
    }
    if (slides.length !== 5) {
      allWarnings.push(`Expected 5 .slide elements in slides.html, found ${slides.length}`);
    }
    fs.mkdirSync(xhsOutDir, { recursive: true });
    for (let i = 0; i < slides.length; i++) {
      const fileName = `xhs_slide_${String(i + 1).padStart(2, '0')}.png`;
      await slides[i].screenshot({
        path: path.join(xhsOutDir, fileName)
      });
    }
    await slidePage.close();
    summaryParts.push(`02_小红书发布/xhs_slide_01–${String(slides.length).padStart(2, '0')}.png`);
  }

  // 3. 渲染闲鱼 1:1 (1080x1080) 电商大字主图
  if (hasXianyu) {
    const xyPage = await browser.newPage({
      viewport: { width: 1080, height: 1080 },
      deviceScaleFactor: 2 // 输出 2160x2160 超清方图
    });
    await xyPage.goto(pathToFileURL(xianyuHtml).href, { waitUntil: 'networkidle' });
    const xyCheck = await detectOverflow(xyPage, '.xianyu-cover', 'Xianyu .xianyu-cover');
    allWarnings.push(...xyCheck.warnings);

    const cover = xyPage.locator('.xianyu-cover').first();
    if ((await cover.count()) === 0) {
      throw new Error('No .xianyu-cover element found in xianyu.html');
    }
    fs.mkdirSync(xianyuOutDir, { recursive: true });
    await cover.screenshot({
      path: path.join(xianyuOutDir, 'xianyu_cover.png')
    });
    await xyPage.close();
    summaryParts.push('03_闲鱼上架/xianyu_cover.png');
  }

  for (const w of allWarnings) {
    console.warn(`⚠️  ${w}`);
  }

  console.log(`✅ 全渠道资产生成完毕：${summaryParts.join(' + ')} -> ${outDir}`);
} finally {
  await browser.close();
}
