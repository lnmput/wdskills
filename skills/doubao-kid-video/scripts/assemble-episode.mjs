#!/usr/bin/env node
/**
 * doubao-kid-video · 通用 9:16 竖屏教学成片合成脚本
 * 用法: node assemble-episode.mjs <episode.json>
 */
import fs from 'node:fs'
import path from 'node:path'
import { execFileSync } from 'node:child_process'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)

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

// 默认使用测试模式 (draft: 540x960 24fps 快速预览，省积分省时间)；传 --mode=prod 或 cfg.mode="prod" 才输出 1080x1920 高清正式版
const MODE = (modeArg ? modeArg.split('=')[1] : (cfg.mode || 'draft')).toLowerCase()
const IS_PROD = MODE === 'prod' || MODE === 'hd'
const W = cfg.width || (IS_PROD ? 1080 : 540)
const H = cfg.height || (IS_PROD ? 1920 : 960)
const FPS = cfg.fps || (IS_PROD ? 30 : 24)
const CRF = IS_PROD ? '18' : '24'
const PRESET = IS_PROD ? 'medium' : 'veryfast'
const SCALE = W / 1080
const BOARD_H = Math.round(620 * SCALE)
const SUB_H = Math.round(150 * SCALE)
const resolvePath = rel => (path.isAbsolute(rel) ? rel : path.join(baseDir, rel))
console.log(`[doubao-kid-video] mode=${IS_PROD ? 'prod' : 'draft'} (${W}x${H} @ ${FPS}fps, crf=${CRF}, preset=${PRESET})`)

function run(cmd, args) {
  execFileSync(cmd, args, { stdio: 'inherit' })
}

function probeDur(file) {
  return parseFloat(execFileSync('ffprobe', [
    '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file
  ]).toString().trim())
}

// 1. Compute exact dialogue timeline with explicit thinking pauses
let cursor = cfg.leadIn ?? 0.25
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

// 2. Group lines by shot & compute exact shot windows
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

// 3. Build progressive blackboard overlay states (top 35% sky safe zone) + subtitle PNGs
const { chromium } = loadPlaywright()
const browser = await chromium.launch({ headless: true })

const boardEvents = [] // { start, end, png, isNewLine }
const popTimes = []

const COLOR_MAP = {
  blue:   { bg: '#eff6ff', bd: '#2563eb', fg: '#1d4ed8' },
  orange: { bg: '#fff7ed', bd: '#ea580c', fg: '#c2410c' },
  green:  { bg: '#ecfdf5', bd: '#10b981', fg: '#047857' },
  red:    { bg: '#fef2f2', bd: '#dc2626', fg: '#b91c1c' },
  ink:    { bg: '#f8fafc', bd: '#334155', fg: '#0f172a' }
}

function buildBoardHtml(title, visibleItems, activeIdx) {
  const rows = visibleItems.map((it, idx) => {
    const col = COLOR_MAP[it.color] || COLOR_MAP.ink
    const isActive = idx === activeIdx
    const struck = it._struck
    return `<div class="row ${isActive ? 'active' : ''} ${struck ? 'struck' : ''}" style="background:${col.bg};border-color:${isActive ? col.bd : '#cbd5e1'}">
      ${it.tag ? `<span class="tag" style="background:${col.bd}">${it.tag}</span>` : ''}
      <span class="txt" style="color:${col.fg}">${it.text}</span>
      ${struck ? `<span class="x">✗</span>` : ''}
    </div>`
  }).join('')
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
  *{margin:0;padding:0;box-sizing:border-box}
  html{zoom:${SCALE}}
  body{width:1080px;height:620px;background:transparent;font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;padding:56px 52px 0;display:flex;flex-direction:column;align-items:center}
  .board{width:100%;background:rgba(255,253,246,0.93);border:4px solid #1e293b;border-radius:30px;padding:24px 30px 28px;box-shadow:0 18px 42px rgba(15,23,42,0.22)}
  .hdr{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px;padding-bottom:12px;border-bottom:2.5px dashed #cbd5e1}
  .title{font-size:32px;font-weight:900;color:#0f172a;letter-spacing:1px}
  .dots{display:flex;gap:10px}.dot{width:14px;height:14px;border-radius:50%}
  .list{display:flex;flex-direction:column;gap:14px}
  .row{position:relative;display:flex;align-items:center;gap:16px;padding:16px 22px;border-radius:18px;border:3px solid #cbd5e1}
  .row.active{box-shadow:0 8px 22px rgba(15,23,42,0.12);transform:scale(1.01)}
  .tag{color:#fff;font-size:22px;font-weight:800;padding:5px 14px;border-radius:999px;flex-shrink:0}
  .txt{font-size:34px;font-weight:900;line-height:1.25}
  .row.struck .txt{text-decoration:line-through;text-decoration-thickness:5px;text-decoration-color:#dc2626;opacity:0.75}
  .x{margin-left:auto;color:#dc2626;font-size:38px;font-weight:900}
  </style></head><body>
  <div class="board">
    <div class="hdr">
      <div class="title">${title || '豆包板书'}</div>
      <div class="dots"><span class="dot" style="background:#ef4444"></span><span class="dot" style="background:#f59e0b"></span><span class="dot" style="background:#10b981"></span></div>
    </div>
    <div class="list">${rows}</div>
  </div>
  </body></html>`
}

const boardPage = await browser.newPage({ viewport: { width: W, height: BOARD_H } })
let boardImgIdx = 0

for (const s of cfg.shots) {
  if (!s.board || !s.board.items || s.board.items.length === 0) continue
  // Resolve exact timestamps for each item & strike event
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
    const outPng = path.join(workDir, `board_${boardImgIdx++}.png`)
    await boardPage.setContent(buildBoardHtml(s.board.title, visible, visible.length - 1), { waitUntil: 'load' })
    await boardPage.screenshot({ path: outPng, omitBackground: true })
    boardEvents.push({ start: t0, end: t1, png: outPng })
    popTimes.push(t0)
  }
}
await boardPage.close()

// Phrase-level subtitles in bottom safe zone (y = 1520..1680)
const subCues = []
for (const ln of cfg.lines) {
  const prefix = ln.speakerLabel ? `${ln.speakerLabel}：` : ''
  const phrases = ln.text.split(/[，。！？：；、…]+/).map(x => x.trim()).filter(Boolean)
  const chars = phrases.reduce((a, b) => a + b.length, 0)
  let t = ln.start
  for (let i = 0; i < phrases.length; i++) {
    const ph = phrases[i]
    const d = (ph.length / chars) * ln.dur
    subCues.push({ start: t, end: t + d, text: (i === 0 ? prefix : '') + ph, speaker: ln.speaker })
    t += d
  }
}

const subPage = await browser.newPage({ viewport: { width: W, height: SUB_H } })
await subPage.setContent(`<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html{zoom:${SCALE}}
body{width:1080px;height:150px;background:transparent;display:flex;align-items:center;justify-content:center;padding:0 54px;font-family:"PingFang SC","Hiragino Sans GB",sans-serif}
.txt{
  font-size:46px;font-weight:900;text-align:center;line-height:1.3;letter-spacing:1px;
  -webkit-text-stroke:9px rgba(15,23,42,0.88);
  paint-order:stroke fill;
  text-shadow:0 4px 16px rgba(0,0,0,0.55);
}
.kid{color:#fef08a}
.doubao{color:#ffffff}
</style></head><body><div class="txt" id="t"></div></body></html>`)

for (let i = 0; i < subCues.length; i++) {
  await subPage.evaluate(({ txt, sp }) => {
    const el = document.getElementById('t')
    el.textContent = txt
    el.className = 'txt ' + (sp === 'kid' ? 'kid' : 'doubao')
  }, { txt: subCues[i].text, sp: subCues[i].speaker })
  const outPng = path.join(workDir, `sub_${i}.png`)
  await subPage.screenshot({ path: outPng, omitBackground: true })
  subCues[i].png = outPng
}
await browser.close()

// 4. Normalize each Flow shot to 1080x1920 30fps WITHOUT jarring loops!
// Uses gentle slow-mo up to 1.35x; any remaining thinking-pause tail smoothly holds the settled final frame.
const partFiles = []
for (let i = 0; i < cfg.shots.length; i++) {
  const s = cfg.shots[i]
  const clipAbs = resolvePath(s.clip)
  if (!fs.existsSync(clipAbs)) throw new Error(`找不到镜头原片: ${clipAbs}`)
  const srcDur = probeDur(clipAbs)
  const slow = Math.min(1.35, Math.max(1.0, s.dur / Math.max(0.5, srcDur)))
  const stretchedDur = srcDur * slow
  const holdPad = Math.max(0, s.dur - stretchedDur + 0.1)
  const outPart = path.join(workDir, `part_${i}.mp4`)

  const vf =
    `scale=${W}:${H}:force_original_aspect_ratio=increase:flags=lanczos,crop=${W}:${H},` +
    `setpts=${slow.toFixed(4)}*PTS,fps=${FPS},` +
    (holdPad > 0.02 ? `tpad=stop_mode=clone:stop_duration=${holdPad.toFixed(3)},` : '') +
    `trim=0:${s.dur.toFixed(3)},setpts=PTS-STARTPTS,format=yuv420p`

  const atempo = (1 / slow).toFixed(4)
  // Default to MUTING Flow native audio (prevents English AI chatter bleed!); opt-in via keepFlowAudio: true
  const ambVol = s.keepFlowAudio ? (s.ambVolume ?? 0.14) : 0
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
  partFiles.push(outPart)
}

// Concat base video
const concatTxt = path.join(workDir, 'concat.txt')
fs.writeFileSync(concatTxt, partFiles.map(f => `file '${f}'`).join('\n'))
const mergedBase = path.join(workDir, 'merged_base.mp4')
run('ffmpeg', ['-y', '-f', 'concat', '-safe', '0', '-i', concatTxt, '-c', 'copy', mergedBase])

// 5. Mix master audio: Flow ambience + dialogue lines + gentle BGM + blackboard pop SFX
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
  aFilters.push(`[${aIdx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=${vol},atrim=0:${TOTAL_DUR.toFixed(3)},afade=t=in:st=0:d=0.6,afade=t=out:st=${(TOTAL_DUR - 0.8).toFixed(3)}:d=0.8[bgm]`)
  mixTags.push('[bgm]')
  aIdx++
}

if (cfg.popSfx && fs.existsSync(cfg.popSfx)) {
  for (const pt of popTimes) {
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

// 6. Overlay progressive blackboard + bottom safe-zone subtitles onto final 9:16 MP4
const finalInputs = ['-y', '-i', mergedBase, '-i', masterAudio]
const ovSpecs = [
  ...boardEvents.map(b => ({ ...b, y: Math.round(20 * SCALE) })),
  ...subCues.map(c => ({ ...c, y: Math.round(1520 * SCALE) }))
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

// 7. Export 6-frame 9:16 visual QA contact sheet
const qaSheet = path.join(baseDir, 'preview_qa.jpg')
run('ffmpeg', [
  '-y', '-i', finalOut,
  '-vf', `fps=1/${(TOTAL_DUR / 6).toFixed(2)},scale=360:640,tile=3x2`,
  '-frames:v', '1',
  qaSheet
])

console.log('EPISODE_DONE:', finalOut, 'DURATION:', probeDur(finalOut).toFixed(2) + 's')
console.log('QA_SHEET:', qaSheet)
