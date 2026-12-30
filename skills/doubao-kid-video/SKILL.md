---
name: doubao-kid-video
description: 制作《小学生问豆包》系列 9:16 竖屏 AI 教育课程短视频（60–75 秒）：每期围绕一个具体的学习或生活痛点，教家长和孩子掌握一种不同的「用豆包解决教育问题的方法/提示词技巧/交互方式」（先实测真豆包验证有效，再拍成片）。内置 4 套官方锁定双人角色定妆图（A8 吉卜力水粉、A4 治愈故事、A5 历史卡通、A3 史前洞穴），采用“五幕通用骨架 + 第 4 幕多态展示区（step_board / card_flip / chat_sim / media_reveal / flow_video）+ 按学科动态分配 Google Flow 权重 + 结尾 prompt_card 抄作业卡”的通用架构。
---

# 小学生问豆包（`doubao-kid-video`）

把任意「教育痛点 + 对应的 AI 使用方法/提示词技巧」制作成 **60–75 秒、9:16 竖屏（1080×1920）** 的系列课程短视频。

**3 条通用铁律（不可违背）**：
1. **人设与站位锁死**：永远保持**「左孩子、右豆包」**双人站位（绑定 4 套官方 2K 定妆图与对应透明 PNG 抠图：`A8` 吉卜力水粉默认、`A4` 治愈故事、`A5` 历史卡通、`A3` 史前洞穴），全片中文双音色对话。豆包统一保留「偏分深棕齐肩波波头 + 鲜红围巾」标志特征，小学生搭配清爽天蓝领巾/书包。
2. **结构锁死五幕 + 结尾总结卡**：任何学科都走同一套五幕骨架（遇到痛点 → 普通问法不好用 → 换一句自然大白话重新跟豆包聊 → 第 4 幕核心讲解/效果展示 → 结尾复述 + **必须输出一张 `prompt_card` 简洁总结/抄作业卡**）。全片对话**全程自然大白话、绝不说教、不蹦生硬专业术语**，只在结尾给一个清晰可抄走的总结。坚持**一课一法**、**不剧透专业解法**、**先在真豆包实测验证有效**再写脚本。
3. **第 4 幕多态路由 + 学霸笔记视觉铁律**：
   - **偏逻辑/文字类（数学、作文提纲、记单词、语法、英语口语）**：Google Flow 专注负责**第 1、2、5 幕（及第 3 幕过渡）的双人互动与情绪表达**；**第 4 幕完全交给代码多态组件**（`step_board` / `card_flip` / `chat_sim` / `media_reveal`），保证算式、数量、中英文 100% 零乱码，同时省掉一半 Flow 积分。
   - **偏画面/意境类（古诗意境、绘本想象、科学奇观）**：第 4 幕路由至 `flow_video`，充分发挥 Google Flow 的水墨/手绘意境动画优势，代码只在上方叠干净诗句与板书。
   - **去框学霸笔记 + 严禁系统 Emoji**：代码组件禁止层层嵌套圆角盒子、禁止胶囊角标与人物脚下名字标签；文字直接裸写在格子纸上，重点数字/词用半透明荧光笔底纹标注；**严禁使用任何系统 Emoji（如 🐔🐰💡📋）**，图示一律用粗线条手绘风 SVG 简笔画（如圆圈当头、短竖线当脚、红线划掉抬脚），与火柴人画风 100% 统一。
   - **双色无前缀字幕 + 人物说话弹跳**：字幕去掉 `豆包：` / `小学生：` 前缀，改用**左蓝（孩子）/ 右红（豆包）**双色对齐区分说话人；底部双人放大紧贴底边，说话方放大 10% 并轻微上下弹跳。

**工程与交付硬规**：
- **Audio-First（先音频、后视频）**：先出双人中文配音（测试期 Edge TTS，后续可无缝切火山引擎 TTS）并留足 `0.5–0.9s` 思考停顿，用音频精确时长驱动每幕镜头与组件节奏。
- **默认开启测试模式（`draft`）**：除非用户明确要求“正式高清出片”，否则默认 Flow 用最低/Fast 档、本地合成用 `540×960 @ 24fps` 极速出片；审片通过后再一键 `--mode=prod` 导出 `1080×1920 @ 30fps` 正式版。
- **明亮高饱和日光配色 + 同舞台多机位铁律**：严禁土黄色、复古发暗滤镜与灰蒙蒙低饱和画面；4 套样式均已内置统一 ~20% 顶留白、四边完整居中的洁白主舞台场景图（`assets/scenes/*-whiteboard*.jpg`），同集 Flow 镜头默认与主舞台保持同一明亮时空，脑洞/户外镜头作为“想象小剧场”切入再切回主舞台。
- **零英文串音**：Flow Prompt 禁止人声，且合成脚本默认静音 Flow 原音（`keepFlowAudio: false`）。

---

## 执行流程

### Step 0：定选题（痛点 × AI 用法）→ 真豆包实测闭环
- 明确本期两个输入：**① 具体教育痛点/例题**（数学/语文/作文/古诗/英语/单词/画画/手抄报/生活），**② 本期要教的 1 种豆包使用方式/提示词技巧**（参见 [pedagogy-and-pacing.md](references/pedagogy-and-pacing.md)），并预判**第 4 幕路由组件**（`step_board` / `card_flip` / `chat_sim` / `media_reveal` / `flow_video`）。
- **真豆包实测**：给用户提供 2 句可直接复制的实测话术——①「普通小白直问」（暴露痛点），②「本期教的大白话正确问法」（不剧透专业学科解法名称）。用户实测后将**录屏、截图或回复文字**（若为画画/手抄报类可附成图）发回；首轮不够惊艳则现场微调追问词重测。
- **完成标准**：拿到真实豆包验证过的有效问答过程，提取核心比喻、互动步骤与关键转折句。

### Step 1：从实测提炼 5 幕脚本、第 4 幕组件数据与停顿表（确认门①）
- 读取 [pedagogy-and-pacing.md](references/pedagogy-and-pacing.md)，基于 Step 0 真实回复写出：
  - 5 幕中文双人台词（左孩子、右豆包）与每句 `pauseAfter` 停顿秒数；
  - **第 4 幕路由组件选型及完整内容结构**（4 选 1 代码组件，或意境类 `flow_video`）；
  - **第 5 幕 `prompt_card` 通用抄作业模板**；
  - 标注哪些幕需要 Flow 镜头、哪些幕由代码组件渲染。
- 发给用户确认；**未获确认前不消耗 Google Flow 积分**。
- **完成标准**：5 幕脚本、第 4 幕组件方案与停顿表获用户明确确认。

### Step 2：Audio-First · 先出双人中文配音与思考停顿，锁定精确时间轴
- 按 [flow-and-audio-pipeline.md](references/flow-and-audio-pipeline.md) 编写 `episode.json` 的台词与停顿，生成每句独立 MP3，精确测算出每一幕的总时长。
- **按学科权重倒推 Flow 镜头数**：只需为标记为 Flow 的幕次（偏逻辑类通常仅第 1、2、3、5 幕，约 4–6 条 6–8 秒独立镜头）规划镜头；代码组件幕（第 4 幕）无需 Flow 抽卡，彻底杜绝乱码与循环。
- **完成标准**：所有配音 MP3 非空、关键思考点含 `0.5–0.9s` 停顿，每幕时长与 Flow 镜头清单已锁定。

### Step 3：在 Google Flow 挂纯底角色图生成 9:16 互动原片并质检（确认门②）
- 读取 [ip-and-a8-prompts.md](references/ip-and-a8-prompts.md) 和 [flow-and-audio-pipeline.md](references/flow-and-audio-pipeline.md)，根据本期风格（`A8` / `A4` / `A5` / `A3`）挂载对应 2K 纯底角色定妆图（`assets/characters/<style>.jpg`）。
- 仅针对需要 Flow 的幕次，在 Chrome Dev 的 Google Flow 按 Step 2 规划生成 9:16 镜头（保持**左孩子、右豆包**站位与 `AUDIO.` 禁人声锁）。
- 下载到 `<项目目录>/clips/`，用 FFmpeg 拼出原片质检图给用户过目；不合格镜头局部重拍。
- **完成标准**：所有计划 Flow 镜头已下载至 `clips/`，原片质检图目检通过。

### Step 4：本地一键合成（Flow 镜头 + 第 4 幕多态组件 + 结尾抄作业卡）与终检
- 补全 `episode.json` 的 `stage` 组件数据、`board` 板书与第 5 幕 `promptCard`，运行通用合成脚本：
  ```bash
  # 默认测试模式（540x960 @ 24fps，极速预览）
  node /Users/yangzie/www/wdskills/skills/doubao-kid-video/scripts/assemble-episode.mjs <项目目录>/episode.json
  # 确认无误后切正式高清模式（1080x1920 @ 30fps）
  node /Users/yangzie/www/wdskills/skills/doubao-kid-video/scripts/assemble-episode.mjs <项目目录>/episode.json --mode=prod
  ```
- 脚本自动完成：Flow 镜头静音标准化 + 第 4 幕代码组件逐帧渲染（底部自动叠加透明角色陪讲）+ 第 5 幕 `prompt_card` 定格卡 + 双人配音/BGM/音效混音 + 底部安全区字幕 + 6 帧总览质检图 `preview_qa.jpg`。
- **完成标准**：`preview_qa.jpg` 排版零乱码、总时长 60–75 秒、交付测试版或正式版 MP4 与工程路径。

---

## 参考文档索引
- 固定双人 IP、4 套官方风格定妆图与禁人声 Flow Prompt 模板：[references/ip-and-a8-prompts.md](references/ip-and-a8-prompts.md)
- 课程方法库、5 幕通用骨架、第 4 幕多态路由与 Flow 权重规则：[references/pedagogy-and-pacing.md](references/pedagogy-and-pacing.md)
- `episode.json` 统一协议（含 4 种组件 + `promptCard` Schema）与音频标准：[references/flow-and-audio-pipeline.md](references/flow-and-audio-pipeline.md)
- 通用 9:16 成片一键合成脚本：[scripts/assemble-episode.mjs](scripts/assemble-episode.mjs)
