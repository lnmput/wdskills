#!/usr/bin/env node
/**
 * doubao-kid-video · 通用 9:16 竖屏教学成片合成脚本
 * 视觉原则：
 *   - 无框学霸笔记风：拆掉层层圆角盒子与胶囊标签，大字粗圆体直接裸写在格子纸上，重点用荧光笔底纹
 *   - 严禁系统 Emoji：图示一律使用极简粗线条手绘风 SVG 简笔画
 *   - 左孩子右豆包放大紧贴底边，说话方自动放大 10% + 轻微上下弹跳
 *   - 无前缀左蓝（孩子）/ 右红（豆包）双色字幕，对应人物站位
 *   - 默认 draft 测试模式（540x960 @ 24fps，可配置 360x640），--mode=prod 切 1080x1920 @ 30fps
 *
 * 用法: node assemble-episode.mjs <episode.json> [--mode=draft|prod]
 */
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)
const SKILL_ROOT = path.resolve(__dirname, '..')

function loadPlaywright() {
  const candidates = [
    process.env.PLAYWRIGHT_PATH,
    'playwright',
    '/Users/yangzie/node_modules/playwright/index.js',
    'playwright-core'
  ].filter(Boolean)
  for (const c of candidates) {
    try { return require(c) } catch {}
  }
  throw new Error('未找到 Playwright，请安装 playwright 或设置 PLAYWRIGHT_PATH')
}

const configPath = process.argv[2]
if (!configPath) {
  console.error('用法: node assemble-episode.mjs <episode.json> [--mode=draft|prod]')
  process.exit(2)
}

const modeArg = process.argv.find(a => a.startsWith('--mode='))
const absConfig = path.resolve(configPath)
const baseDir = path.dirname(absConfig)
const cfg = JSON.parse(fs.readFileSync(absConfig, 'utf8'))

const MODE = (modeArg ? modeArg.split('=')[1] : (cfg.mode || 'draft')).toLowerCase()
const IS_PROD = MODE === 'prod' || MODE === 'hd'
const W = cfg.width || (IS_PROD ? 1080 : 540)
const H = cfg.height || (IS_PROD ? 1920 : 960)
const FPS = cfg.fps || (IS_PROD ? 30 : 24)
const CRF = IS_PROD ? '18' : '24'
const PRESET = IS_PROD ? 'medium' : 'veryfast'
const SCALE = W / 1080
const BOARD_H = Math.round(680 * SCALE)
const SUB_H = Math.round(170 * SCALE)
const STYLE_KEY = cfg.style || 'a8-ghibli'
const FONT_STACK = `"Yuanti SC","STYuanti-SC-Bold","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif`

const resolvePath = rel => (path.isAbsolute(rel) ? rel : path.join(baseDir, rel))
console.log(`[doubao-kid-video] style=${STYLE_KEY} mode=${IS_PROD ? 'prod' : 'draft'} (${W}x${H} @ ${FPS}fps, crf=${CRF}, preset=${PRESET})`)

function run(cmd, args) {
  execFileSync(cmd, args, { stdio: 'inherit' })
}

function probeDur(file) {
  return parseFloat(execFileSync('ffprobe', [
    '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file
  ]).toString().trim())
}

function toDataUri(filePath) {
  if (!filePath || !fs.existsSync(filePath)) return ''
  const ext = path.extname(filePath).toLowerCase().replace('.', '')
  const mime = ext === 'png' ? 'image/png' : ext === 'webp' ? 'image/webp' : 'image/jpeg'
  return `data:${mime};base64,${fs.readFileSync(filePath).toString('base64')}`
}

function escHtml(s = '') {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

// 半透明荧光笔底纹解析：支持 ==重点== 与 【填空】
const HI_RGBA = {
  blue:   'rgba(147, 197, 253, 0.52)',
  orange: 'rgba(253, 224, 71, 0.62)',
  green:  'rgba(134, 239, 172, 0.56)',
  red:    'rgba(252, 165, 165, 0.52)',
  ink:    'rgba(253, 224, 71, 0.58)'
}

function renderHighlighter(text = '', colorKey = 'orange') {
  const rgba = HI_RGBA[colorKey] || HI_RGBA.orange
  const style = `background:linear-gradient(180deg,transparent 34%,${rgba} 34%,${rgba} 92%,transparent 92%);padding:0 10px;border-radius:6px`
  return escHtml(text)
    .replace(/==(.+?)==/g, `<span style="${style}">$1</span>`)
    .replace(/【([^】]+)】/g, `<span style="${style}">【$1】</span>`)
}

function highlightKeywords(text = '', keywords = [], colorKey = 'orange') {
  const rgba = HI_RGBA[colorKey] || HI_RGBA.orange
  const style = `background:linear-gradient(180deg,transparent 34%,${rgba} 34%,${rgba} 92%,transparent 92%);padding:0 8px;border-radius:6px`
  let html = renderHighlighter(text, colorKey)
  for (const kw of keywords || []) {
    if (!kw) continue
    const safe = escHtml(kw)
    if (html.includes(`【${safe}】`) || html.includes(`>${safe}<`)) continue
    html = html.split(safe).join(`<span style="${style}">${safe}</span>`)
  }
  return html
}

// 加载当前风格的透明 PNG 双人角色（左孩子、右豆包）
const kidPngPath = path.join(SKILL_ROOT, 'assets', 'characters', 'transparent', `${STYLE_KEY}-kid.png`)
const doubaoPngPath = path.join(SKILL_ROOT, 'assets', 'characters', 'transparent', `${STYLE_KEY}-doubao.png`)
const KID_DATA_URI = toDataUri(kidPngPath)
const DOUBAO_DATA_URI = toDataUri(doubaoPngPath)

const INK_MAP = {
  blue:   '#1d4ed8',
  orange: '#c2410c',
  green:  '#047857',
  red:    '#dc2626',
  ink:    '#1e293b'
}

// 1. 计算精确音频时间轴（Audio-First）
let cursor = cfg.leadIn ?? 0.20
const lineMap = new Map()
for (const ln of cfg.lines) {
  const audioFile = resolvePath(ln.audio)
  if (!fs.existsSync(audioFile)) throw new Error(`找不到配音文件: ${audioFile}`)
  ln.audioAbs = audioFile
  ln.dur = probeDur(audioFile)
  ln.start = cursor
  ln.end = cursor + ln.dur
  ln.pauseAfter = ln.pauseAfter ?? 0.30
  cursor = ln.end + ln.pauseAfter
  lineMap.set(ln.id, ln)
}
const TOTAL_DUR = cursor

function getActiveSpeakerAt(t) {
  for (const ln of cfg.lines) {
    if (t >= ln.start - 0.02 && t <= ln.end - 0.02) return ln.speaker
  }
  return null
}

// 2. 按镜头分组计算精确时间窗
let shotCursor = 0
for (let i = 0; i < cfg.shots.length; i++) {
  const s = cfg.shots[i]
  const sLines = cfg.lines.filter(l => l.shotId === s.id)
  s.start = shotCursor
  if (i === cfg.shots.length - 1) {
    s.end = TOTAL_DUR
  } else if (sLines.length > 0) {
    const last = sLines[sLines.length - 1]
    s.end = last.end + last.pauseAfter
  } else {
    s.end = shotCursor + (s.duration || 4.0)
  }
  s.dur = Math.max(0.5, s.end - s.start)
  shotCursor = s.end
}

const workDir = path.join(baseDir, '.build')
fs.mkdirSync(workDir, { recursive: true })

// ============================================================================
// HTML 渲染模板（无框学霸笔记风 · 零系统 Emoji · 大角色说话弹跳）
// ============================================================================

// 顶部轻板书：支持 style="floating"（透明无框手写大字，直接浮在治愈天空上）或默认纸条笔记风
const FLOAT_COLOR_MAP = {
  white:  '#ffffff',
  orange: '#fde047',
  yellow: '#fde047',
  blue:   '#7dd3fc',
  green:  '#86efac',
  red:    '#fca5a5',
  ink:    '#ffffff'
}

function buildBoardHtml(title, visibleItems, style = 'sheet') {
  if (style === 'floating') {
    const rows = visibleItems.map(it => {
      const col = FLOAT_COLOR_MAP[it.color] || '#ffffff'
      const struck = it._struck
      const labelHtml = it.label ? `<span class="lbl">${escHtml(it.label)}</span>` : ''
      return `<div class="frow ${struck ? 'struck' : ''}">
        ${labelHtml}<span class="ftxt" style="color:${col}">${escHtml(it.text)}</span>
      </div>`
    }).join('')
    return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    *{margin:0;padding:0;box-sizing:border-box}
    html{zoom:${SCALE}}
    body{width:1080px;height:680px;background:transparent;font-family:${FONT_STACK};padding:90px 56px 0;display:flex;flex-direction:column;align-items:center;gap:22px}
    .ftitle{
      font-size:48px;font-weight:900;color:#fde047;letter-spacing:3px;text-align:center;
      -webkit-text-stroke:10px rgba(15,23,42,0.88);paint-order:stroke fill;
      text-shadow:0 6px 18px rgba(0,0,0,0.45);
    }
    .flist{width:100%;display:flex;flex-direction:column;align-items:center;gap:20px}
    .frow{display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:14px;text-align:center;max-width:98%}
    .lbl{
      font-size:32px;font-weight:900;color:#0f172a;background:rgba(253,224,71,0.94);
      padding:4px 16px;border-radius:8px;box-shadow:0 4px 12px rgba(0,0,0,0.28);
    }
    .ftxt{
      font-size:46px;font-weight:900;line-height:1.38;letter-spacing:1px;
      -webkit-text-stroke:10px rgba(15,23,42,0.90);paint-order:stroke fill;
      text-shadow:0 6px 18px rgba(0,0,0,0.50);
    }
    .frow.struck .ftxt{
      text-decoration:line-through;text-decoration-thickness:8px;text-decoration-color:#ef4444;opacity:0.86;
    }
    </style></head><body>
    ${title ? `<div class="ftitle">${escHtml(title)}</div>` : ''}
    <div class="flist">${rows}</div>
    </body></html>`
  }

  const rows = visibleItems.map(it => {
    const ink = INK_MAP[it.color] || INK_MAP.ink
    const struck = it._struck
    return `<div class="row ${struck ? 'struck' : ''}">
      <span class="txt" style="color:${ink}">${renderHighlighter(it.text, it.color || 'orange')}</span>
      ${struck ? `<span class="x">✕</span>` : ''}
    </div>`
  }).join('')
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
  *{margin:0;padding:0;box-sizing:border-box}
  html{zoom:${SCALE}}
  body{width:1080px;height:680px;background:transparent;font-family:${FONT_STACK};padding:64px 64px 0;display:flex;flex-direction:column;align-items:center}
  .sheet{width:100%;background:rgba(253,249,238,0.92);border-bottom:5px solid #cbd5e1;border-radius:16px;padding:28px 36px 32px;box-shadow:0 12px 32px rgba(15,23,42,0.14)}
  .title{font-size:44px;font-weight:900;color:#0f172a;margin-bottom:18px;letter-spacing:1px}
  .list{display:flex;flex-direction:column;gap:14px}
  .row{display:flex;align-items:center;gap:14px}
  .txt{font-size:42px;font-weight:900;line-height:1.35}
  .row.struck .txt{text-decoration:line-through;text-decoration-thickness:6px;text-decoration-color:#dc2626;opacity:0.65}
  .x{margin-left:auto;color:#dc2626;font-size:44px;font-weight:900}
  </style></head><body>
  <div class="sheet">
    ${title ? `<div class="title">${escHtml(title)}</div>` : ''}
    <div class="list">${rows}</div>
  </div>
  </body></html>`
}

// 第 5 幕通用抄作业卡（极简手写笔记纸感，零 Emoji）
function buildPromptCardHtml(card) {
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
  *{margin:0;padding:0;box-sizing:border-box}
  html{zoom:${SCALE}}
  body{width:1080px;height:680px;background:transparent;font-family:${FONT_STACK};padding:52px 54px 0;display:flex;flex-direction:column;align-items:center}
  .sheet{width:100%;background:rgba(255,252,243,0.95);border-left:10px solid #dc2626;border-radius:12px;padding:30px 38px 32px;box-shadow:0 18px 42px rgba(15,23,42,0.20)}
  .hdr{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:18px}
  .badge{font-size:34px;font-weight:900;color:#dc2626;letter-spacing:1px}
  .method{font-size:26px;font-weight:800;color:#64748b}
  .tpl{font-size:40px;font-weight:900;color:#0f172a;line-height:1.55;margin-bottom:18px}
  .tip{font-size:27px;font-weight:800;color:#047857}
  </style></head><body>
  <div class="sheet">
    <div class="hdr">
      <div class="badge">${escHtml(card.badge || '截图抄作业 · 豆包通用口诀')}</div>
      ${card.method ? `<div class="method">${escHtml(card.method)}</div>` : ''}
    </div>
    <div class="tpl">${renderHighlighter(card.template || '', 'orange')}</div>
    ${card.tip ? `<div class="tip">${escHtml(card.tip)}</div>` : ''}
  </div>
  </body></html>`
}

// 第 4 幕通用全屏格子纸外壳（拆掉所有框和多余文字，放大双人紧贴底边 + 说话放大10%弹跳）
function buildStageShell(innerHtml, { title, activeSpeaker, bounce = false }) {
  const kidTransform = activeSpeaker === 'kid'
    ? (bounce ? 'scale(1.10) translateY(-16px)' : 'scale(1.10) translateY(0px)')
    : 'scale(0.96) translateY(8px)'
  const dbTransform = activeSpeaker === 'doubao'
    ? (bounce ? 'scale(1.10) translateY(-16px)' : 'scale(1.10) translateY(0px)')
    : 'scale(0.96) translateY(8px)'
  const kidOp = activeSpeaker === 'doubao' ? '0.78' : '1'
  const dbOp = activeSpeaker === 'kid' ? '0.78' : '1'

  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
  *{margin:0;padding:0;box-sizing:border-box}
  html{zoom:${SCALE}}
  body{
    width:1080px;height:1920px;position:relative;overflow:hidden;
    background-color:#fdfaf0;
    background-image:
      linear-gradient(rgba(148,163,184,0.20) 2px, transparent 2px),
      linear-gradient(90deg, rgba(148,163,184,0.20) 2px, transparent 2px);
    background-size:48px 48px;
    font-family:${FONT_STACK};
    padding:195px 56px 0;
  }
  .page-title{
    text-align:center;
    font-size:68px;
    font-weight:900;
    color:#0f172a;
    letter-spacing:2px;
    line-height:1.25;
    margin-bottom:44px;
  }
  .page-title span{
    background:linear-gradient(180deg,transparent 56%,rgba(253,224,71,0.65) 56%,rgba(253,224,71,0.65) 95%,transparent 95%);
    padding:0 16px;
  }
  .stage-body{
    width:100%;
    display:flex;
    flex-direction:column;
    gap:46px;
  }
  .cast{
    position:absolute;
    left:4px;
    right:4px;
    bottom:-55px;
    height:550px;
    display:flex;
    align-items:flex-end;
    justify-content:space-between;
    pointer-events:none;
  }
  .char{
    display:flex;
    align-items:flex-end;
    transform-origin:bottom center;
  }
  .char img{
    height:530px;
    width:auto;
    object-fit:contain;
    filter:drop-shadow(0 14px 20px rgba(15,23,42,0.14));
  }
  </style></head><body>
  ${title ? `<div class="page-title"><span>${escHtml(title)}</span></div>` : ''}
  <div class="stage-body">${innerHtml}</div>
  <div class="cast">
    <div class="char" style="opacity:${kidOp};transform:${kidTransform}">
      ${KID_DATA_URI ? `<img src="${KID_DATA_URI}" />` : ''}
    </div>
    <div class="char" style="opacity:${dbOp};transform:${dbTransform}">
      ${DOUBAO_DATA_URI ? `<img src="${DOUBAO_DATA_URI}" />` : ''}
    </div>
  </div>
  </body></html>`
}

// 黑板粉笔字色板（高明度高饱和，通透清晰不发灰）
const CHALK_MAP = {
  blue:   '#38bdf8',
  orange: '#fde047',
  green:  '#4ade80',
  red:    '#fb7185',
  ink:    '#ffffff'
}

function renderChalkText(text = '', colorKey = 'orange') {
  const hiColor = CHALK_MAP[colorKey] || '#fde047'
  const style = `color:${hiColor};border-bottom:4px solid ${hiColor};padding:0 4px 2px`
  return escHtml(text)
    .replace(/==(.+?)==/g, `<span style="${style}">$1</span>`)
    .replace(/【([^】]+)】/g, `<span style="${style}">【$1】</span>`)
}

// 场景黑板底片模式：把粉笔字与手绘粉笔简笔画直接写进 Flow 手绘场景的黑板安全区
// transparentOnly=true 时仅输出透明粉笔图层，用于叠在动态黑板视频（sceneVideo）之上
function buildChalkboardScene(stage, visibleSteps, transparentOnly = false) {
  let bgCss = 'background:transparent;'
  if (!transparentOnly) {
    const sceneRel = stage.scene === 'chalkboard'
      ? path.join(SKILL_ROOT, 'assets', 'scenes', `${STYLE_KEY}-chalkboard.jpg`)
      : resolvePath(stage.scene)
    const bgUri = toDataUri(sceneRel)
    bgCss = `background:#1e3a2f url("${bgUri}") center/cover no-repeat;`
  }
  const box = stage.canvasBox || { left: 136, top: 292, width: 808, height: 550 }

  let vis = stage.visual || null
  for (const st of visibleSteps) {
    if (st.visual) vis = st.visual
  }

  const visHtml = vis ? `<div class="chalk-vis">
    ${vis.svg ? `<div class="chalk-svg">${vis.svg}</div>` : ''}
    ${vis.caption ? `<div class="chalk-cap">${renderChalkText(vis.caption, 'orange')}</div>` : ''}
  </div>` : ''

  const rowsHtml = visibleSteps.map((st, idx) => {
    const col = CHALK_MAP[st.color] || CHALK_MAP.ink
    const isLast = idx === visibleSteps.length - 1
    const struck = st._struck
    const labelText = st.tag ? `${st.tag} ${st.text}` : st.text
    return `<div class="chalk-row ${struck ? 'struck' : ''}" style="color:${col};opacity:${isLast ? '1' : '0.88'}">
      <span>${renderChalkText(labelText, st.color || 'orange')}</span>
      ${struck ? `<span class="x">✕</span>` : ''}
    </div>`
  }).join('')

  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
  *{margin:0;padding:0;box-sizing:border-box}
  html{zoom:${SCALE}}
  body{
    width:1080px;height:1920px;position:relative;overflow:hidden;
    ${bgCss}
    font-family:${FONT_STACK};
  }
  .board-zone{
    position:absolute;
    left:${box.left}px;
    top:${box.top}px;
    width:${box.width}px;
    height:${box.height}px;
    display:flex;
    flex-direction:column;
    justify-content:flex-start;
    gap:20px;
    padding:12px 18px;
  }
  .chalk-title{
    text-align:center;
    font-size:50px;
    font-weight:900;
    color:#ffffff;
    letter-spacing:2px;
    text-shadow:0 2px 6px rgba(0,0,0,0.35);
    padding-bottom:10px;
    border-bottom:3px dashed rgba(255,255,255,0.42);
  }
  .chalk-vis{
    display:flex;
    flex-direction:column;
    align-items:center;
    gap:8px;
  }
  .chalk-svg{width:100%;display:flex;justify-content:center;align-items:center}
  .chalk-cap{
    font-size:30px;
    font-weight:900;
    color:#ffffff;
    text-align:center;
    text-shadow:0 2px 4px rgba(0,0,0,0.35);
  }
  .chalk-steps{
    display:flex;
    flex-direction:column;
    gap:16px;
    margin-top:6px;
  }
  .chalk-row{
    display:flex;
    align-items:baseline;
    font-size:42px;
    font-weight:900;
    line-height:1.35;
    letter-spacing:0.5px;
    text-shadow:0 2px 6px rgba(0,0,0,0.38);
  }
  .chalk-row.struck span:first-child{
    text-decoration:line-through;
    text-decoration-thickness:5px;
    text-decoration-color:#fca5a5;
    opacity:0.7;
  }
  .x{margin-left:auto;color:#fca5a5;font-size:42px}
  </style></head><body>
  <svg width="0" height="0" style="position:absolute">
    <defs>
      <filter id="chalkFilter" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="2" result="noise"/>
        <feDisplacementMap in="SourceGraphic" in2="noise" scale="2.2" xChannelSelector="R" yChannelSelector="G"/>
      </filter>
    </defs>
  </svg>
  <div class="board-zone">
    ${stage.title ? `<div class="chalk-title">${escHtml(stage.title)}</div>` : ''}
    ${visHtml}
    <div class="chalk-steps">${rowsHtml}</div>
  </div>
  </body></html>`
}

// 组件 1: step_board（支持动态黑板视频 sceneVideo / 静态黑板 scene / 无框格子纸模式）
function renderStepBoard(stage, visibleSteps, activeSpeaker, bounce) {
  if (stage.sceneVideo) {
    return buildChalkboardScene(stage, visibleSteps, true)
  }
  if (stage.scene) {
    return buildChalkboardScene(stage, visibleSteps, false)
  }
  let vis = stage.visual || null
  for (const st of visibleSteps) {
    if (st.visual) vis = st.visual
  }
  const visHtml = vis ? `<div style="width:100%;display:flex;flex-direction:column;align-items:center;gap:14px;padding:6px 0 10px">
    ${vis.svg ? `<div style="width:100%;display:flex;justify-content:center;align-items:center">${vis.svg}</div>` : ''}
    ${vis.caption ? `<div style="font-size:36px;font-weight:900;color:#475569;text-align:center;line-height:1.35">${renderHighlighter(vis.caption, 'orange')}</div>` : ''}
  </div>` : ''

  const rowsHtml = visibleSteps.map((st, idx) => {
    const ink = INK_MAP[st.color] || INK_MAP.ink
    const isLast = idx === visibleSteps.length - 1
    const struck = st._struck
    const labelText = st.tag ? `${st.tag}  ${st.text}` : st.text
    return `<div style="display:flex;align-items:baseline;gap:16px;padding:4px 8px;opacity:${isLast ? '1' : '0.88'}">
      <div style="font-size:58px;font-weight:900;color:${ink};line-height:1.45;letter-spacing:0.5px;${struck ? 'text-decoration:line-through;text-decoration-thickness:7px;text-decoration-color:#dc2626;opacity:0.65;' : ''}">
        ${renderHighlighter(labelText, st.color || 'orange')}
      </div>
      ${struck ? `<span style="margin-left:auto;color:#dc2626;font-size:54px;font-weight:900">✕</span>` : ''}
    </div>`
  }).join('')

  return buildStageShell(`${visHtml}<div style="display:flex;flex-direction:column;gap:28px;margin-top:8px">${rowsHtml}</div>`, {
    title: stage.title,
    activeSpeaker,
    bounce
  })
}

// 组件 2: card_flip（无框手写知识笔记页，零 Emoji）
function renderCardFlip(stage, activeCard, cardIdx, totalCards, activeSpeaker, bounce) {
  const c = activeCard || {}
  const inner = `<div style="display:flex;flex-direction:column;align-items:center;text-align:center;gap:28px;padding-top:30px">
    <div style="font-size:88px;font-weight:900;color:#0f172a;letter-spacing:2px;line-height:1.15">${escHtml(c.front || '')}</div>
    ${c.phonetic ? `<div style="font-size:44px;font-weight:800;color:#1d4ed8">${escHtml(c.phonetic)}</div>` : ''}
    ${c.meaning ? `<div style="font-size:54px;font-weight:900;color:#c2410c">${renderHighlighter(c.meaning, 'orange')}</div>` : ''}
    <div style="width:76%;height:4px;background:repeating-linear-gradient(90deg,#94a3b8 0 18px,transparent 18px 32px);margin:8px 0"></div>
    ${c.breakdown ? `<div style="font-size:46px;font-weight:900;color:#1e293b;line-height:1.5;max-width:96%">${renderHighlighter(c.breakdown, 'orange')}</div>` : ''}
    ${c.example ? `<div style="font-size:40px;font-weight:800;color:#047857;line-height:1.45;max-width:96%">${renderHighlighter(c.example, 'green')}</div>` : ''}
  </div>`

  return buildStageShell(inner, {
    title: stage.title,
    activeSpeaker,
    bounce
  })
}

// 组件 3: chat_sim（极简裸排双语对话流，左红豆包外教 / 右蓝孩子，零冗余框）
function renderChatSim(stage, visibleMsgs, activeSpeaker, bounce) {
  const bubbles = visibleMsgs.map(m => {
    const isKid = m.role === 'kid'
    const align = isKid ? 'flex-start' : 'flex-end'
    const textAlign = isKid ? 'left' : 'right'
    const accent = isKid ? '#0284c7' : '#dc2626'
    const corr = m.correction ? `<div style="margin-top:14px;font-size:34px;font-weight:900;line-height:1.45">
      <span style="color:#dc2626;text-decoration:line-through;text-decoration-thickness:4px">${escHtml(m.correction.wrong || '')}</span>
      <span style="color:#475569"> → </span>
      <span style="background:linear-gradient(180deg,transparent 34%,rgba(134,239,172,0.65) 34%,rgba(134,239,172,0.65) 92%,transparent 92%);color:#047857;padding:0 8px">${escHtml(m.correction.right || '')}</span>
      ${m.correction.note ? `<div style="margin-top:6px;color:#c2410c;font-size:30px">${escHtml(m.correction.note)}</div>` : ''}
    </div>` : ''
    return `<div style="display:flex;flex-direction:column;align-items:${align};text-align:${textAlign};padding:8px 10px;border-${isKid ? 'left' : 'right'}:8px solid ${accent};padding-${isKid ? 'left' : 'right'}:24px">
      ${m.en ? `<div style="font-size:48px;font-weight:900;color:${accent};line-height:1.3">${escHtml(m.en)}</div>` : ''}
      ${m.zh ? `<div style="margin-top:6px;font-size:34px;font-weight:800;color:#475569;line-height:1.35">${escHtml(m.zh)}</div>` : ''}
      ${corr}
    </div>`
  }).join('')

  return buildStageShell(`<div style="display:flex;flex-direction:column;gap:34px;padding-top:16px">${bubbles}</div>`, {
    title: stage.title,
    activeSpeaker,
    bounce
  })
}

// 组件 4: media_reveal（提示词荧光笔高亮 + 成图裸展，零 Emoji）
function renderMediaReveal(stage, activeItem, activeSpeaker, bounce) {
  const imgUri = activeItem && activeItem.image ? toDataUri(resolvePath(activeItem.image)) : ''
  const inner = `
    <div style="font-size:42px;font-weight:900;color:#0f172a;line-height:1.5;padding:0 8px">
      ${highlightKeywords(stage.prompt || '', stage.highlights, 'orange')}
    </div>
    <div style="width:100%;display:flex;flex-direction:column;align-items:center;gap:16px;margin-top:8px">
      ${activeItem && activeItem.label ? `<div style="font-size:34px;font-weight:900;color:#c2410c">${escHtml(activeItem.label)}</div>` : ''}
      ${imgUri
        ? `<img src="${imgUri}" style="max-width:100%;max-height:660px;object-fit:contain;border-radius:14px;box-shadow:0 16px 36px rgba(15,23,42,0.16)" />`
        : `<div style="font-size:40px;font-weight:900;color:#64748b;padding:120px 20px">正在按关键词绘制中...</div>`}
    </div>`

  return buildStageShell(inner, {
    title: stage.title,
    activeSpeaker,
    bounce
  })
}

// ============================================================================
// 3. 启动 Playwright，渲染板书 / 抄作业卡 / 第 4 幕多态组件 / 双色无前缀字幕
// ============================================================================
const { chromium } = loadPlaywright()
const browser = await chromium.launch({ headless: true })

const overlayEvents = []
const popTimes = []
const stagePartMap = new Map()

// 3a. 渲染顶部板书 & 第 5 幕 promptCard
const topPage = await browser.newPage({ viewport: { width: W, height: BOARD_H } })
let topIdx = 0

for (const s of cfg.shots) {
  if (s.board && s.board.items && s.board.items.length > 0) {
    const milestones = new Set()
    const items = s.board.items.map(it => {
      const ln = it.atLine ? lineMap.get(it.atLine) : null
      const showAt = ln ? ln.start + (it.offset || 0) : s.start + (it.offset || 0)
      const strikeLn = it.strikeAtLine ? lineMap.get(it.strikeAtLine) : null
      const strikeAt = strikeLn ? strikeLn.start + (it.strikeOffset || 0) : null
      milestones.add(Number(showAt.toFixed(3)))
      if (strikeAt !== null) milestones.add(Number(strikeAt.toFixed(3)))
      return { ...it, showAt, strikeAt }
    })
    const sortedTimes = [...milestones].filter(t => t < s.end - 0.05).sort((a, b) => a - b)
    for (let i = 0; i < sortedTimes.length; i++) {
      const t0 = sortedTimes[i]
      const t1 = i + 1 < sortedTimes.length ? sortedTimes[i + 1] : s.end
      const visible = items
        .filter(it => it.showAt <= t0 + 0.01)
        .map(it => ({ ...it, _struck: it.strikeAt !== null && it.strikeAt <= t0 + 0.01 }))
      if (visible.length === 0) continue
      const outPng = path.join(workDir, `board_${topIdx++}.png`)
      await topPage.setContent(buildBoardHtml(s.board.title, visible, s.board.style || 'sheet'), { waitUntil: 'load' })
      await topPage.screenshot({ path: outPng, omitBackground: true })
      overlayEvents.push({ start: t0, end: t1, png: outPng, y: Math.round(20 * SCALE) })
      popTimes.push(t0)
    }
  }

  if (s.promptCard) {
    const ln = s.promptCard.atLine ? lineMap.get(s.promptCard.atLine) : null
    const showAt = ln ? ln.start + (s.promptCard.offset || 0) : s.start + (s.promptCard.offset || 0)
    const outPng = path.join(workDir, `prompt_card_${topIdx++}.png`)
    await topPage.setContent(buildPromptCardHtml(s.promptCard), { waitUntil: 'load' })
    await topPage.screenshot({ path: outPng, omitBackground: true })
    overlayEvents.push({ start: showAt, end: s.end, png: outPng, y: Math.round(20 * SCALE) })
    popTimes.push(showAt)
  }
}
await topPage.close()

// 3b. 渲染第 4 幕多态组件（含说话方放大 10% + 上下弹跳节拍）
const stagePage = await browser.newPage({ viewport: { width: W, height: H } })
let stageFrameIdx = 0

for (const s of cfg.shots) {
  if (!s.stage || s.clip) continue
  const st = s.stage
  const milestones = new Set([Number(s.start.toFixed(3))])

  const resolveTime = (obj, field = 'atLine', offField = 'offset') => {
    const ln = obj[field] ? lineMap.get(obj[field]) : null
    return ln ? ln.start + (obj[offField] || 0) : s.start + (obj[offField] || 0)
  }

  let resolvedList = []
  if (st.type === 'step_board') {
    resolvedList = (st.steps || []).map(it => {
      const showAt = resolveTime(it)
      const strikeAt = it.strikeAtLine ? resolveTime(it, 'strikeAtLine', 'strikeOffset') : null
      milestones.add(Number(showAt.toFixed(3)))
      if (strikeAt !== null) milestones.add(Number(strikeAt.toFixed(3)))
      return { ...it, showAt, strikeAt }
    })
  } else if (st.type === 'card_flip') {
    resolvedList = (st.cards || []).map(it => {
      const showAt = resolveTime(it)
      milestones.add(Number(showAt.toFixed(3)))
      return { ...it, showAt }
    })
  } else if (st.type === 'chat_sim') {
    resolvedList = (st.messages || []).map(it => {
      const showAt = resolveTime(it)
      milestones.add(Number(showAt.toFixed(3)))
      return { ...it, showAt }
    })
  } else if (st.type === 'media_reveal') {
    resolvedList = (st.stages || []).map(it => {
      const showAt = resolveTime(it)
      milestones.add(Number(showAt.toFixed(3)))
      return { ...it, showAt }
    })
  } else {
    throw new Error(`未知的 stage.type: ${st.type}`)
  }

  // 在每句台词开始和结束（进入思考停顿）时都切分状态，确保停顿期间角色安静落地不弹跳
  for (const ln of cfg.lines.filter(l => l.shotId === s.id)) {
    milestones.add(Number(ln.start.toFixed(3)))
    milestones.add(Number(ln.end.toFixed(3)))
  }

  const sortedTimes = [...milestones].filter(t => t >= s.start - 0.01 && t < s.end - 0.04).sort((a, b) => a - b)
  const frames = []

  const buildHtmlForState = (t0, activeSpeaker, bounce) => {
    if (st.type === 'step_board') {
      const visible = resolvedList
        .filter(it => it.showAt <= t0 + 0.01)
        .map(it => ({ ...it, _struck: it.strikeAt !== null && it.strikeAt <= t0 + 0.01 }))
      return renderStepBoard(st, visible, activeSpeaker, bounce)
    } else if (st.type === 'card_flip') {
      const eligible = resolvedList.filter(it => it.showAt <= t0 + 0.01)
      const idx = Math.max(0, eligible.length - 1)
      return renderCardFlip(st, resolvedList[idx] || {}, idx, Math.max(1, resolvedList.length), activeSpeaker, bounce)
    } else if (st.type === 'chat_sim') {
      const visible = resolvedList.filter(it => it.showAt <= t0 + 0.01)
      return renderChatSim(st, visible, activeSpeaker, bounce)
    } else {
      const eligible = resolvedList.filter(it => it.showAt <= t0 + 0.01)
      const activeItem = eligible.length > 0 ? eligible[eligible.length - 1] : resolvedList[0]
      return renderMediaReveal(st, activeItem, activeSpeaker, bounce)
    }
  }

  for (let i = 0; i < sortedTimes.length; i++) {
    const t0 = sortedTimes[i]
    const t1 = i + 1 < sortedTimes.length ? sortedTimes[i + 1] : s.end
    const segDur = Math.max(0.05, t1 - t0)
    const activeSpeaker = getActiveSpeakerAt(t0 + Math.min(0.05, segDur * 0.5))

    if (resolvedList.some(it => Math.abs(it.showAt - t0) < 0.02)) popTimes.push(t0)

    // 渲染静息态帧（若为 sceneVideo 动态底片模式，则输出透明粉笔 PNG 叠到视频上）
    const pngBase = path.join(workDir, `stage_${s.id}_${stageFrameIdx++}.png`)
    await stagePage.setContent(buildHtmlForState(t0, activeSpeaker, false), { waitUntil: 'load' })
    if (st.sceneVideo) {
      await stagePage.screenshot({ path: pngBase, omitBackground: true })
      overlayEvents.push({ start: t0, end: t1, png: pngBase, y: 0 })
    } else {
      await stagePage.screenshot({ path: pngBase })
    }

    if (st.sceneVideo) {
      // 动态底片模式由下方 FFmpeg 生成视频轨，这里不再塞静态帧
    } else if (activeSpeaker && segDur >= 0.30 && !st.scene) {
      // 无实景底片时，说话期间多渲染 1 张轻弹跳帧交替复用；实景手绘场景保持画面安静稳定
      const pngUp = path.join(workDir, `stage_${s.id}_${stageFrameIdx++}.png`)
      await stagePage.setContent(buildHtmlForState(t0, activeSpeaker, true), { waitUntil: 'load' })
      await stagePage.screenshot({ path: pngUp })

      let rem = segDur
      let isUp = true
      const beat = 0.22
      while (rem > 0.04) {
        const d = Math.min(beat, rem)
        frames.push({ dur: d, png: isUp ? pngUp : pngBase })
        rem -= d
        isUp = !isUp
      }
    } else {
      frames.push({ dur: segDur, png: pngBase })
    }
  }
  if (!st.sceneVideo) {
    stagePartMap.set(s.id, frames)
  }
}
await stagePage.close()

// 3c. 渲染底部无前缀双色字幕（左蓝孩子 / 右红豆包）
const subCues = []
for (const ln of cfg.lines) {
  const phrases = ln.text.split(/[，。！？：；、…]+/).map(x => x.trim()).filter(Boolean)
  const chars = phrases.reduce((a, b) => a + b.length, 0)
  let t = ln.start
  for (let i = 0; i < phrases.length; i++) {
    const ph = phrases[i]
    const d = (ph.length / chars) * ln.dur
    subCues.push({ start: t, end: t + d, text: ph, speaker: ln.speaker })
    t += d
  }
}

const subPage = await browser.newPage({ viewport: { width: W, height: SUB_H } })
await subPage.setContent(`<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html{zoom:${SCALE}}
body{width:1080px;height:170px;background:transparent;display:flex;align-items:center;justify-content:center;padding:0 54px;font-family:${FONT_STACK}}
.wrap{width:100%;display:flex;justify-content:center}
.txt{
  max-width:94%;
  font-size:50px;font-weight:900;line-height:1.3;letter-spacing:1px;text-align:center;
  -webkit-text-stroke:10px rgba(15,23,42,0.92);
  paint-order:stroke fill;
  text-shadow:0 4px 14px rgba(0,0,0,0.45);
}
.kid .txt{color:#38bdf8}
.doubao .txt{color:#fde047}
</style></head><body><div class="wrap" id="w"><div class="txt" id="t"></div></div></body></html>`)

for (let i = 0; i < subCues.length; i++) {
  await subPage.evaluate(({ txt, sp }) => {
    const w = document.getElementById('w')
    const el = document.getElementById('t')
    el.textContent = txt
    w.className = 'wrap ' + (sp === 'kid' ? 'kid' : 'doubao')
  }, { txt: subCues[i].text, sp: subCues[i].speaker })
  const outPng = path.join(workDir, `sub_${i}.png`)
  await subPage.screenshot({ path: outPng, omitBackground: true })
  subCues[i].png = outPng
}
await browser.close()

// ============================================================================
// 4. 将每个 shot 统一转为相同规格的 part_i.mp4（Flow 视频 或 第 4 幕组件视频）
// ============================================================================
const partFiles = []
for (let i = 0; i < cfg.shots.length; i++) {
  const s = cfg.shots[i]
  const outPart = path.join(workDir, `part_${i}.mp4`)

  if (s.clip || (s.stage && s.stage.sceneVideo)) {
    const rawClip = s.clip || (s.stage.sceneVideo === 'chalkboard'
      ? path.join(SKILL_ROOT, 'assets', 'scenes', `${STYLE_KEY}-chalkboard.mp4`)
      : s.stage.sceneVideo)
    const clipAbs = resolvePath(rawClip)
    if (!fs.existsSync(clipAbs)) throw new Error(`找不到镜头原片: ${clipAbs}`)
    const srcDur = probeDur(clipAbs)
    const ambVol = s.keepFlowAudio ? (s.ambVolume ?? 0.14) : 0

    // 通透鲜艳调色滤镜（消除 Flow 低饱和灰蒙蒙感 + 轻度锐化）
    const VIVID_GRADE = `eq=contrast=1.10:brightness=0.02:saturation=1.28:gamma=0.98,unsharp=5:5:0.45:5:5:0.0`

    if (s.stage && s.stage.sceneVideo && s.dur > srcDur * 1.25) {
      // 动态黑板底片长讲解：采用无缝正放+倒放（ping-pong）平缓循环，人物全程自然呼吸互动零跳帧
      const ppFile = path.join(workDir, `pingpong_${i}.mp4`)
      run('ffmpeg', [
        '-y', '-i', clipAbs,
        '-filter_complex', `[0:v]scale=${W}:${H}:force_original_aspect_ratio=increase:flags=lanczos,crop=${W}:${H},${VIVID_GRADE},fps=${FPS},split=2[f][r];[r]reverse[rev];[f][rev]concat=n=2:v=1:a=0,format=yuv420p[v]`,
        '-map', '[v]', '-an',
        '-c:v', 'libx264', '-crf', CRF, '-preset', PRESET,
        ppFile
      ])
      run('ffmpeg', [
        '-y', '-stream_loop', '-1', '-i', ppFile,
        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
        '-t', s.dur.toFixed(3),
        '-c:v', 'libx264', '-crf', CRF, '-preset', PRESET, '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', IS_PROD ? '192k' : '128k',
        '-shortest',
        outPart
      ])
    } else {
      const slow = Math.min(1.35, Math.max(1.0, s.dur / Math.max(0.5, srcDur)))
      const stretchedDur = srcDur * slow
      const holdPad = Math.max(0, s.dur - stretchedDur + 0.1)

      const vf =
        `scale=${W}:${H}:force_original_aspect_ratio=increase:flags=lanczos,crop=${W}:${H},` +
        `${VIVID_GRADE},setpts=${slow.toFixed(4)}*PTS,fps=${FPS},` +
        (holdPad > 0.02 ? `tpad=stop_mode=clone:stop_duration=${holdPad.toFixed(3)},` : '') +
        `trim=0:${s.dur.toFixed(3)},setpts=PTS-STARTPTS,format=yuv420p`

      const atempo = (1 / slow).toFixed(4)
      const af =
        `atempo=${atempo},volume=${ambVol},aresample=48000,aformat=channel_layouts=stereo,` +
        `apad=whole_dur=${s.dur.toFixed(3)},atrim=0:${s.dur.toFixed(3)},asetpts=PTS-STARTPTS`

      run('ffmpeg', [
        '-y', '-i', clipAbs,
        '-vf', vf, '-af', af,
        '-c:v', 'libx264', '-crf', CRF, '-preset', PRESET,
        '-c:a', 'aac', '-b:a', IS_PROD ? '192k' : '128k',
        outPart
      ])
    }
  } else if (stagePartMap.has(s.id)) {
    const frames = stagePartMap.get(s.id)
    const listFile = path.join(workDir, `stage_${i}_list.txt`)
    const linesTxt = []
    for (const f of frames) {
      linesTxt.push(`file '${f.png}'`)
      linesTxt.push(`duration ${f.dur.toFixed(3)}`)
    }
    linesTxt.push(`file '${frames[frames.length - 1].png}'`)
    fs.writeFileSync(listFile, linesTxt.join('\n'))

    run('ffmpeg', [
      '-y',
      '-f', 'concat', '-safe', '0', '-i', listFile,
      '-f', 'lavfi', '-i', `anullsrc=r=48000:cl=stereo`,
      '-vf', `fps=${FPS},scale=${W}:${H},format=yuv420p`,
      '-t', s.dur.toFixed(3),
      '-c:v', 'libx264', '-crf', CRF, '-preset', PRESET,
      '-c:a', 'aac', '-b:a', IS_PROD ? '192k' : '128k',
      '-shortest',
      outPart
    ])
  } else {
    throw new Error(`shot ${s.id} 既没有 clip 也没有 stage，无法渲染`)
  }
  partFiles.push(outPart)
}

const concatTxt = path.join(workDir, 'concat.txt')
fs.writeFileSync(concatTxt, partFiles.map(f => `file '${f}'`).join('\n'))
const mergedBase = path.join(workDir, 'merged_base.mp4')
run('ffmpeg', ['-y', '-f', 'concat', '-safe', '0', '-i', concatTxt, '-c', 'copy', mergedBase])

// ============================================================================
// 5. 混音主音轨（双人中文配音 + 轻柔 BGM + 弹出提示音）
// ============================================================================
const aInputs = ['-i', mergedBase]
const aFilters = [`[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:${TOTAL_DUR.toFixed(3)}[amb]`]
let aIdx = 1
const mixTags = ['[amb]']

for (const ln of cfg.lines) {
  aInputs.push('-i', ln.audioAbs)
  const ms = Math.round(ln.start * 1000)
  aFilters.push(`[${aIdx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.22,adelay=${ms}|${ms}[v${aIdx}]`)
  mixTags.push(`[v${aIdx}]`)
  aIdx++
}

if (cfg.bgm && fs.existsSync(cfg.bgm)) {
  aInputs.push('-stream_loop', '-1', '-i', cfg.bgm)
  const vol = cfg.bgmVolume ?? 0.06
  aFilters.push(`[${aIdx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=${vol},atrim=0:${TOTAL_DUR.toFixed(3)},afade=t=in:st=0:d=0.6,afade=t=out:st=${Math.max(0, TOTAL_DUR - 0.8).toFixed(3)}:d=0.8[bgm]`)
  mixTags.push('[bgm]')
  aIdx++
}

const uniquePops = [...new Set(popTimes.map(t => Number(t.toFixed(2))))]
if (cfg.popSfx && fs.existsSync(cfg.popSfx)) {
  for (const pt of uniquePops) {
    aInputs.push('-i', cfg.popSfx)
    const ms = Math.max(0, Math.round(pt * 1000))
    aFilters.push(`[${aIdx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.20,adelay=${ms}|${ms}[p${aIdx}]`)
    mixTags.push(`[p${aIdx}]`)
    aIdx++
  }
}

aFilters.push(`${mixTags.join('')}amix=inputs=${mixTags.length}:duration=longest:normalize=0,atrim=0:${TOTAL_DUR.toFixed(3)}[aout]`)
const masterAudio = path.join(workDir, 'master_audio.wav')
run('ffmpeg', ['-y', ...aInputs, '-filter_complex', aFilters.join(';'), '-map', '[aout]', '-c:a', 'pcm_s16le', masterAudio])

// ============================================================================
// 6. 叠加透明板书、第 5 幕抄作业卡与双色无前缀字幕（y=1310 位于笔记下方、人物上方）
// ============================================================================
const finalInputs = ['-y', '-i', mergedBase, '-i', masterAudio]
const ovSpecs = [
  ...overlayEvents,
  ...subCues.map(c => ({ ...c, y: Math.round(1540 * SCALE) }))
]
for (const ov of ovSpecs) finalInputs.push('-i', ov.png)

let ovFilter = ''
let prev = '0:v'
for (let i = 0; i < ovSpecs.length; i++) {
  const ov = ovSpecs[i]
  const outLabel = i === ovSpecs.length - 1 ? 'vout' : `ov${i}`
  ovFilter += `[${prev}][${i + 2}:v]overlay=0:${ov.y}:enable='between(t,${ov.start.toFixed(2)},${ov.end.toFixed(2)})'[${outLabel}];`
  prev = outLabel
}
ovFilter = ovFilter.slice(0, -1)

const defaultOut = IS_PROD ? 'episode_final.mp4' : 'episode_draft.mp4'
const finalOut = resolvePath(cfg.output || defaultOut)
run('ffmpeg', [
  ...finalInputs,
  ...(ovFilter ? ['-filter_complex', ovFilter, '-map', '[vout]'] : ['-map', '0:v']),
  '-map', '1:a',
  '-c:v', 'libx264', '-crf', CRF, '-preset', PRESET, '-pix_fmt', 'yuv420p',
  '-c:a', 'aac', '-b:a', IS_PROD ? '192k' : '128k', '-shortest', '-movflags', '+faststart',
  finalOut
])

const qaSheet = path.join(baseDir, 'preview_qa.jpg')
run('ffmpeg', [
  '-y', '-i', finalOut,
  '-vf', `fps=1/${Math.max(0.5, TOTAL_DUR / 6).toFixed(2)},scale=360:640,tile=3x2`,
  '-frames:v', '1',
  qaSheet
])

console.log('EPISODE_DONE:', finalOut, 'DURATION:', probeDur(finalOut).toFixed(2) + 's')
console.log('QA_SHEET:', qaSheet)
