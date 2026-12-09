import { readFile, writeFile } from 'node:fs/promises';
import { dirname, extname, resolve } from 'node:path';

const fields = ['word', 'phonics', 'ipa', 'meaning', 'illustration'];
const weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'];
const imageTypes = new Map([['.svg', 'image/svg+xml'], ['.png', 'image/png']]);
const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, character => entities[character]);
}

function validate(data) {
  if (!Array.isArray(data?.cards) || data.cards.length !== 7) {
    throw new Error('cards 必须包含 7 个单词。');
  }
  const week = String(data.week ?? '').trim();
  if (week && !/^(?:[1-9][0-9]*|[一二三四五六七八九十百]+)$/.test(week)) {
    throw new Error('week 请填正整数或中文周次数字，也可留空。');
  }

  const words = new Set();
  data.cards.forEach((card, index) => {
    for (const field of fields) {
      if (typeof card?.[field] !== 'string' || !card[field].trim()) {
        throw new Error(`第 ${index + 1} 项缺少 ${field}。`);
      }
    }
    const word = card.word.trim().toLowerCase();
    if (words.has(word)) throw new Error(`单词重复：${card.word}`);
    words.add(word);
  });
  return week || '___';
}

async function renderCard(card, sourceDirectory) {
  const file = resolve(sourceDirectory, card.illustration);
  const imageType = imageTypes.get(extname(file).toLowerCase());
  if (!imageType) throw new Error(`${card.word} 的插图需要使用 SVG 或 PNG。`);
  const illustration = (await readFile(file)).toString('base64');
  const wordSize = card.word.length <= 8 ? 34 : Math.max(17, 34 * 8 / card.word.length);

  return `<section class="card">
    <div class="card-text">
      <h2 lang="en" style="font-size:${wordSize}pt">${escapeHtml(card.word)}</h2>
      <p class="phonics">${escapeHtml(card.phonics)}</p>
      <p class="ipa">${escapeHtml(card.ipa)}</p>
      <p class="meaning">${escapeHtml(card.meaning)}</p>
    </div>
    <img src="data:${imageType};base64,${illustration}" alt="">
    <div class="handwriting" aria-label="四线三格"><i></i><i></i><i></i><i></i></div>
  </section>`;
}

function renderTracker() {
  const star = `<svg viewBox="0 0 32 32" aria-hidden="true">
    <path d="M16 2 20 11 30 12 23 19 25 29 16 24 7 29 9 19 2 12 12 11Z" />
  </svg>`;
  return `<section class="tracker">
    <h2>我会写啦！</h2>
    <ul>${weekdays.map(day => `<li>${star}<span>${day}</span></li>`).join('')}</ul>
  </section>`;
}

const stylesheet = `
  @page { size: A4 portrait; margin: 0; }
  * { box-sizing: border-box; }
  body {
    margin: 0; color: #000; background: #fff;
    font-family: "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
  }
  main {
    width: 210mm; min-height: 297mm; margin: auto; padding: 15mm;
  }
  h1, h2, p { margin: 0; }
  h1 {
    height: 14mm; text-align: center; font-size: 19pt; line-height: 9mm;
    font-weight: 600;
  }
  .grid {
    display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
    grid-template-rows: repeat(4, 63mm);
    border-top: .25mm solid; border-left: .25mm solid;
  }
  .card, .tracker {
    border-right: .25mm solid; border-bottom: .25mm solid;
    padding: 4mm 5mm; break-inside: avoid;
  }
  .card {
    display: grid; grid-template-columns: minmax(0, 1fr) 19mm;
    grid-template-rows: minmax(0, 1fr) 13.5mm;
    column-gap: 2mm; row-gap: 2mm;
  }
  .card-text { overflow-wrap: anywhere; }
  .card h2, .phonics {
    font-family: Futura, "Century Gothic", "URW Gothic", sans-serif;
  }
  .card h2 { line-height: 1.05; font-weight: 500; margin-bottom: 1.5mm; }
  .card p { line-height: 1.24; }
  .phonics { font-size: 13pt; }
  .ipa { font: 12pt/1.24 "Arial", "DejaVu Sans", sans-serif; }
  .meaning { font-size: 12pt; }
  .card img { width: 100%; height: 21mm; object-fit: contain; }
  .handwriting {
    grid-column: 1 / -1; display: flex; flex-direction: column;
    justify-content: space-between;
  }
  .handwriting i { border-top: .22mm solid; }
  .tracker { display: grid; align-content: center; gap: 5mm; text-align: center; }
  .tracker h2 { font-size: 17pt; }
  .tracker ul {
    display: grid; grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 1mm; margin: 0; padding: 0; list-style-type: none;
  }
  .tracker li { display: grid; justify-items: center; gap: 2mm; font-size: 9pt; }
  .tracker svg {
    width: 8mm; height: 8mm; fill: none; stroke: #000;
    stroke-width: 1.15; stroke-linejoin: round;
  }
`;

async function main() {
  const [input, output] = process.argv.slice(2);
  if (!input || !output) throw new Error('用法：node render.mjs week.json worksheet.html');
  if (extname(output).toLowerCase() !== '.html') throw new Error('输出路径需以 .html 结尾。');

  const data = JSON.parse(await readFile(input, 'utf8'));
  const week = validate(data);
  const cards = await Promise.all(data.cards.map(card => renderCard(card, dirname(input))));
  await writeFile(output, `<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<title>第${week}周 单词</title>
<style>${stylesheet}</style>
<main>
  <h1>第${week}周 单词</h1>
  <div class="grid">
    ${cards.join('\n    ')}
    ${renderTracker()}
  </div>
</main>
</html>
`);
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
