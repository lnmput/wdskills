---
name: retro-drama-director
description: >-
  Directs and renders 1970s–1980s Chinese black-and-white documentary audio
  dramas for WeChat Channels (微信视频号). Use when the user provides a 70s/80s
  era story idea, ordinary-people conflict outline, or historical drama prompt
  to produce a 2:30–3:00 single-pass Seed Audio 1.5 timeline script (strictly
  paced for seniors), scene-driven black-and-white archival storyboard prompts,
  and—once confirmed by the user—automatically generate all scene images, call
  the official Seed Audio 1.5 API, and export a clean 1080×1920 MP4 video plus
  standalone Jianying-ready SRT subtitles.
---

# Retro Drama Director · 七八十年代黑白纪实强冲突广播剧 Skill

面向微信视频号中老年受众，提供**两阶段全流程导演与出片能力**：
- **阶段一（规划与确认）**：一次性输出 5 模块方案（适老化包装文案 + 方案速览 + `02:30–03:00` 严控语速 Seed Audio 1.5 脚本 + **按场景变化动态拆分**的黑白纪实分镜表 + 剪映后期提示），并弹出**成片确认闸门**。
- **阶段二（确认后一键成片）**：一旦用户确认出片条件，自动按场景批量生成所有黑白老照片、通过官方 Seed Audio 1.5 API（内置语速体检拦截）生成音频与 `.srt`、运行 [`scripts/render_video.py`](scripts/render_video.py) 输出**纯净无字 `1080×1920` 成片 `.mp4` + 独立 `subtitles.srt` 字幕文件**（直接拖入剪映微调字幕与封面大字样式），并抽帧视觉 QA。

---

## 阶段一：方案规划与成片确认（默认入口）

按以下 5 步顺序执行；若用户首句已明确给出所有出片条件，可输出方案摘要后直接进入阶段二。

### Step 1：题材定调与版权/风格校准
- **双入口接收**：
  - 用户给故事梗概/正文：保留核心冲突，按 **`400–450` 纯汉字**（不含标点、角色名与说明）精编为单集 `02:35–03:00` 演播稿；若原文 > `750 字`，先给分集方案并直接制作第 1 集。
  - 用户只给一句话选题或标题（如“1977年被撕毁的准考证”）：基于七八十年代时代制度原型（工分、回城指标、招工顶替、公社账目、供销社、国营厂、1983 严打、家庭分家等）原创完整戏剧冲突。
- **内容边界铁律**：
  1. **聚焦小人物强冲突**：写普通人的委屈、不公与绝地反击，不写教科书式宏大伟人传记，不硬塞带货广告。
  2. **去口号化**：严禁出现“无私奉献”“伟大精神”“时代楷模”等空洞总结词，全部用具体年代器物与动作表达（蓝布工装毛边、算盘、窝窝头、煤油灯、粮票、搪瓷缸）。
  3. **零版权与安全边界**：人名、村名、厂名统一虚构化（如红星公社、向阳机械厂），不照搬受版权保护的现代小说，全篇严格使用**标准简体中文**。
- *Completion Criterion*：已确定虚构化人物与年代背景，规划纯口播汉字数严格落在 **`400–450` 字**，无宏大口号与简繁混用。

### Step 2：编写 4 段式强爽感广播剧剧本（02:35–03:00 单段直出 · 严控适老语速）
生成脚本前，读取 [`references/seed-audio-syntax.md`](references/seed-audio-syntax.md) 获取精确三段式模板、年代角色音色库、年代 Foley 音效库与语速硬公式。

严格按以下 **4 段式黄金节奏** 编排（总时长 **`02:35–03:00`**，Seed Audio 1.5 一次直出无需拼接）：
1. **`00:00–00:24`【高能冲突开局·瞬间惹怒】**：严禁平淡开头，直接切入最令人血压升高的不公现场或反派嚣张台词。
2. **`00:24–01:18`【压抑蓄力与时代细节】**：用生活化对白与年代细节刻画主角隐忍与反派贪婪；每 `35–45 秒` 必有角色对话交锋。
3. **`01:18–02:00`【暗中布局与转折伏笔】**：主角暗中留存物证或关键人物悄然逼近，制造暴风雨前的宁静。
4. **`02:00–02:55`【大庭广众当众打脸·大快人心】+ `02:55–03:00`【余韵收尾】**：高潮必须在公共场合揭穿真相，反派崩溃与群众喝彩形成多角色对撞；结尾旁白留一句接地气大实话。

**单人旁白（1:1 锁定《水淹陈塘关》实测黄金结构）与防超速铁律**（详见 [`references/seed-audio-syntax.md`](references/seed-audio-syntax.md)）：
- **默认单人 `旁白` + 纯正向极简描述（严禁负向词与怪腔词）**：
  - `[Speakers]` 仅设 **`旁白`** 一人，一字不改锁定实测黄金音色：`45岁左右男性，醇厚微哑的男中低音，带古典评书演义的叙事质感，咬字清晰、语速从容稳重，情绪随局势层层递进。`
  - **禁止冒号直接引语与负向指令**：全篇采用第三人称转述体（避免 Seed Audio 1.5 遇到“XX说：……”自动变声模仿）；括号提示保持 4–8 字纯正向极简（`沉稳起调` / `语速稳健` / `低沉克制，悲悯深长` / `语速渐缓，余韵悠长`），严禁写“绝不大喊大叫”“不换音色”等负向词触发反向声学先验。
- **单声场防塌缩时间轴结构（保证 99% 精准时长对齐）**：
  - **全程 1 条贯穿 `[Background]`**：在同一条底噪里丰富描写年代空间环境元素（干涩北风、远处犬吠、木窗轻响等），严禁写多段重叠 `[Background]` 导致时间轴塌缩；
  - **强制开场 3 秒留白**：`00:00-00:03 [Pause]` 纯环境音定场；
  - **动作 Foley `[Sound Effect]`**：随关键剧情动作穿插 3–6 个细腻拟音；
  - **中段切入 1 条 `[Music]`**：在情绪转折点切入纯乐器铺底（`纯乐器无人声，low volume under voice，始终垫在人声下方`），避免开场配乐与人声打架。
- **纯汉字总量与防超速公式**：`02:35–03:00` 全片纯口播汉字（不含标点）严格控制在 **`400–450` 字**；每条时间码必须满足 `单段时长（秒） ≥ 该段纯汉字数 ÷ 3.0 + 1.0`，单段 `≤ 32` 字。
- **防误读声明**：`[整体要求]` 末尾必填 `只朗读台词，不朗读角色名、时间码和说明文字。`
- *Completion Criterion*：`[Speakers]` 仅含黄金音色 `旁白` 一人、单条贯穿 `[Background]` + `00:00-00:03 [Pause]` + 中段单条 `[Music]`、无冒号直接引语与负向词、每条时间戳实算语速 `≤ 3.3 字/秒`、含防误读声明且为纯简体中文。

### Step 3：按场景变化动态拆分黑白纪实分镜（不限固定张数）
编排分镜前，读取 [`references/visual-and-packaging.md`](references/visual-and-packaging.md) 获取锁定黑白胶片词缀、场景换图触发规则与防畸变 I2V 指令库。

**不局限于固定张数**（通常 `8–14` 张，完全由剧情场景决定），只要出现以下任一较大变化，**必须更换新图**：
1. **空间/地点切换**（如：车间 → 家里/土坯房 → 厂门口 → 办公室 → 晒谷场）；
2. **时间跨度切换**（如：“过了三天”“半年后”“当天夜里”）；
3. **关键人物或阵营变化**（如：新核心人物入场、外国专家摊手、省厅领导宣读调令、群众欢呼）；
4. **核心动作/情绪焦点转折**（如：踹翻工具箱 → 俯身听机床 → 拾工具离厂 → 擦拭铜锤 → 低头哀求 → 三锤敲击 → 递调令瘫坐）；
5. **单镜时长红线**：单个镜头原则上不超过 `18–22 秒`（高潮交锋段 `8–15 秒` 一切），避免画面与台词场景脱节。

每镜必须同时给出：
1. 时间区间、场景变化点与景别
2. 英文生图 Prompt（拼接锁定黑白胶片前缀与负向后缀，默认 `--ar 9:16`，禁看镜头摆拍，四周留白 `15%–20%`）
3. 防畸变 I2V 微动态英文 Prompt（前景人物仅呼吸/眨眼/微侧头，动态交给背景与缓推）
4. 渲染脚本运镜参数（`zoom_in` / `zoom_out` / `pan_right` / `pan_left`）及转场（`fade` 或高潮 `cut`）
- *Completion Criterion*：所有空间/时间/人物/动作大变化节点均已配独立分镜，无单镜超 `22s` 或场景错配，每镜均含黑白胶片词缀、防畸变 I2V 与运镜/转场标注。

### Step 4：输出标准 5 模块（含剪映后期文案包）
按 [`references/visual-and-packaging.md`](references/visual-and-packaging.md) 输出 5 个标准模块：
1. **【视频号剪映包装文案】**（供剪映手动排版的封面主副大字各 `≤ 10 字` + 适老化字幕样式建议 + 评论区置顶互动钩子）
2. **【方案速览】**（年代背景、虚构人物、精确纯汉字数与平均语速、场景分镜总张数）
3. **【Seed Audio 1.5 时间轴脚本】**（完整代码块，复制即用）
4. **【按场景动态拆分的黑白纪实分镜表】**
5. **【剪映 2 分钟精修成片提示】**（导入纯净成片 `final_video.mp4` + 拖入 `subtitles.srt` 一键换花字样式 + 顶部加前 3.5s 封面大字）

### Step 5：成片确认闸门（触发阶段二）
在 5 模块末尾，明确询问用户确认以下 4 项条件后即可直接进入自动出片（若用户已在指令中确认则跳过询问）：
1. **剧本与动态分镜**：是否按当前版本与分镜张数直接生成？
2. **音频来源**：直接调用官方 **Seed Audio 1.5 API**（读取已配置的 `ARK_API_KEY` 自动生成音频与 `.srt`），或使用本地已有音频文件？
3. **画面动态模式**：**静态黑白老照片 + Ken Burns 运镜（纯净无字视频 + 独立 `.srt`）** 还是 **I2V 微动态片段**？
4. **成片输出目录**：默认保存到当前工作区 `output/<剧名>/`（可自定义）。
- *Completion Criterion*：已向用户清晰呈现 5 模块与确认项，未在未经用户确认条件前擅自消耗外部额度生成素材。

---

## 阶段二：用户确认后全自动出片流水线

用户确认条件后，按以下 4 步自动交付**纯净无字 `final_video.mp4` + 剪映即用 `subtitles.srt`**。

### Step 6：按场景批量生成全部黑白纪实分镜图
- **默认使用内置 Nano Banana（`image-generator` 子代理）**按 Step 3 确定的全部场景分镜并行生成 `9:16`（或指定画幅）纯黑白银盐老照片，依次保存为 `<输出目录>/shots/shot_01.jpg` ... `shot_NN.jpg`。
- **火山方舟兜底 / 按需切换**：当 Nano Banana 触发额度上限（`HTTP 429`）或用户明确指定“用火山引擎/Seedream 生图”时，调用 [`scripts/generate_images.py`](scripts/generate_images.py)（复用 `ARK_API_KEY`，默认 `doubao-seedream-5-5-261028`，支持 `--model doubao-seedream-5-0-flash-260915`）：
  ```bash
  python3 /Users/yangzie/www/wdskills/retro-drama-director/scripts/generate_images.py \
    --prompts-json "<输出目录>/prompts.json" --size 1440x2560
  ```
- 若某张图出现色彩、插画感、人脸崩坏或现代穿帮物品，单独重生成该镜。
- *Completion Criterion*：全部场景分镜图落盘齐全，文件名与分镜编号一一对应，抽检无彩色/插画/穿帮。

### Step 7：语速体检 + 调用 Seed Audio 1.5 官方 API 生成音频与 `.srt`
- 先将 Step 2 的脚本写入 `<输出目录>/timeline_script.txt`，然后执行 [`scripts/generate_audio.py`](scripts/generate_audio.py)：
  ```bash
  python3 /Users/yangzie/www/wdskills/retro-drama-director/scripts/generate_audio.py \
    --script "<输出目录>/timeline_script.txt" \
    --output "<输出目录>/audio.wav" \
    --format wav
  ```
  - **自动语速体检拦截**：脚本在发起 API 请求前会自动统计纯汉字数与逐条语速；若存在超过 `3.5 字/秒` 的段落会自动拦截报错，必须精简字数或拉宽时间戳后再重试，杜绝超速翻车。
  - **凭证读取优先级**：`Shell 环境变量 ARK_API_KEY` > `当前目录 .env` > `~/.config/retro-drama-director/.env`（可选覆盖 `SEED_AUDIO_MODEL`，默认 `doubao-seed-audio-1-5-261128`）。
  - 官方 API 返回的毫秒级对齐字幕会自动保存为 `<输出目录>/audio.srt`。
- *Completion Criterion*：语速体检通过、`audio.wav` 与 `audio.srt` 落盘且 `ffprobe` 可读取有效时长。

### Step 8：按真实 `audio.srt` 校准场景切点并写入 `project.json`
- 读取 `<输出目录>/audio.srt` 的真实起止时间，把每个场景分镜的 `start` / `end` 精确卡在对应的场景切换台词节点上，写入 `<输出目录>/project.json`。
- **默认不烧录字幕与封面文字**（`burn_subtitles: false`, `burn_cover: false`），保留干净画面交给剪映精调；仅在用户明确要求“直接把字幕烧进视频里”时才设为 `true`。
- *Completion Criterion*：合法 `project.json` 已写入，分镜切点与 `audio.srt` 场景严格一致。

### Step 9：一键渲染纯净成片 + 导出 `subtitles.srt` + 视觉 QA
执行内置渲染脚本：
```bash
python3 /Users/yangzie/www/wdskills/retro-drama-director/scripts/render_video.py \
  --project "<输出目录>/project.json"
```
脚本自动产出：
- `final_video.mp4`（**纯净无字** `1080×1920`、`30fps`、`H.264 + AAC 192k`、`+faststart`，总时长与音频精确对齐）
- `subtitles.srt`（标准简体中文、已清理副语言标签，**直接拖入剪映/CapCut 即可自动识别字幕轨并任选花字样式**）
- `qa_frames/qa_01_cover.png`、`qa_02_mid.png`、`qa_03_climax.png`

用 `read_file` 检查 3 张 QA 帧确认黑白胶片风格统一、画面无黑边变形、无意外杂字，再向用户交付 `final_video.mp4` + `subtitles.srt` + 封面主副标题文案。
- *Completion Criterion*：`final_video.mp4` 与 `subtitles.srt` 均已就位且通过 `ffprobe` 与 3 帧视觉 QA。

---

## 智能默认配置（允许用户一句话覆盖）

| 维度 | 默认值 | 常见覆盖指令 |
|------|--------|--------------|
| **题材时代** | 1970–1980s 中国城乡小人物强冲突 | `改成 1960 年代知青` / `改成 1990 年代下岗创业` |
| **配音与声场模式** | **单人 `旁白`（1:1 锁定《水淹陈塘关》黄金声线与单声场防塌缩结构）** | `改成多角色分饰配音` |
| **画风与年代做旧** | **1970–1980s 海鸥胶片老档案风**（微柔焦 + 粗颗粒 + 哑光发灰暗部 + `vintage_film` 自动叠加逐帧胶片颗粒与暗角） | `关闭做旧滤镜` |
| **生图引擎与动态运镜** | **默认 Nano Banana**（额度满或指定时切火山 Seedream-5.5）；相邻镜头强制交替 `zoom_in` / `zoom_out` / `pan_right` / `pan_left`（`22%` 推拉 / `18%` 平移） | `改用火山 Seedream 生图` |
| **字幕与封面处理** | **默认输出纯净无字成片 + 独立 `subtitles.srt`（进剪映调样式）** | `直接把字幕和封面烧进视频里` |
| **画幅** | `9:16` 竖屏 `1080×1920`（微信视频号） | `改 16:9 横屏 1920×1080` |
