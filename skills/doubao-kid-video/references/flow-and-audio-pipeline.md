# `episode.json` 统一协议、Google Flow 验收与音频标准

## 0. 默认测试模式（`draft`）与正式高清模式（`prod`）

| 模式 | 触发方式 | Google Flow 档位 | 本地合成规格 | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **`draft`（默认测试模式）** | 缺省或 `--mode=draft` | 最低可选分辨率 / Fast 快速低耗档（如 360p/540p） | `540×960` @ `24fps`（`crf=24, veryfast`） | 省积分、几秒钟出片，专门验脚本节奏、停顿、组件排版与镜头衔接 |
| **`prod`（正式高清模式）** | 显式传 `--mode=prod` 或 `"mode": "prod"` | 720p / 1080p 高清档 | `1080×1920` @ `30fps`（`crf=18, medium`） | 测试版确认满意后，正式导出发布级成片 |

---

## 1. Audio-First 时长倒推与 Google Flow 9:16 生成验收标准

1. **先配音定秒数（Audio-First）**：脚本获用户确认后，**先生成全部中文双人配音 MP3 + 思考停顿（`pauseAfter`）**，精确算出每一幕的总时长。
2. **按学科权重决定 Flow 镜头数**：
   - 偏逻辑/文字类（数学、记单词、作文、英语口语）：只需为 Flow 互动幕（第 1、2、3、5 幕）生成约 **4–6 条**独立 6–8 秒镜头；第 4 幕由代码组件渲染，**不消耗 Flow 积分**。
   - 偏意境类（古诗、绘本）：第 4 幕额外生成 1–2 条 6–8 秒 `flow_video` 意境镜头。
3. **连接浏览器与挂载纯底角色图**：使用已配置 `--autoConnect --channel=dev` 的 `chrome-devtools-mcp` 连接用户的 Chrome Dev，打开 `https://flow.google.com/` 新建项目，选择 **9:16 Portrait（竖屏）**，挂载所选风格（`A8` / `A4` / `A5` / `A3`）的 2K 纯底角色定妆图（`assets/characters/<style>.jpg`）。
4. **站位与防循环铁律**：
   - 永远保持**左孩子、右豆包**；
   - 严禁把同一段 4 秒动作反复循环硬撑长讲解（微调慢放上限 `1.35×`，末尾自然停顿）。
5. **原片质检项（确认门②）**：下载原片至 `<项目目录>/clips/`，用 FFmpeg 拼出每镜中帧质检图 `clips_qa.jpg` 发用户过目：
   - **豆包老师（右）**：偏分深棕齐耳波波头 + 鲜红粗针织围巾（全场唯一红色视觉焦点）+ 纯白/浅象牙圆头（无腮红、无耳朵、无肉色）；
   - **小学生（左）**：对应风格圆头火柴人 + 天蓝领巾/书童服 + 姜黄书包/竹书篓；
   - 上方 35% 天空/墙面干净留白、无乱码文字、无多余断肢。

---

## 2. 双人中文配音标准（Edge TTS 测试 / 火山引擎无缝替换）

- **解耦设计**：合成脚本只读取 `lines[].audio` 指定的本地 MP3/WAV 文件并自动 `ffprobe` 测算真实时长。测试期用免费 `uvx edge-tts`，正式期切**火山引擎 TTS** 时只需将生成的音频放入 `audio/` 目录，零脚本改动。
- **推荐 Edge TTS 声线**：
  - 小学生（`kid`）：`zh-CN-YunxiaNeural` 或 `zh-CN-XiaoyiNeural`（语速 `+2%`～`+5%`）；
  - 豆包老师（`doubao`）：`zh-CN-XiaoxiaoNeural`（语速 `+0%`～`+4%`）。
- **防英文串音**：Flow 原片默认完全静音（`keepFlowAudio: false`）；BGM 优先复用 `/Users/yangzie/.agents/skills/directing-stickman-videos/assets/b-audio-library/audio/music/bgm-morning.mp3`（音量 `0.055–0.070`），组件/板书新行弹出时叠加清脆提示音（音量 `0.20`）。

---

## 3. `episode.json` 统一协议 Schema

`scripts/assemble-episode.mjs` 读取此单一协议，通吃所有学科：

```json
{
  "title": "鸡兔同笼 · 降维小游戏法",
  "style": "a8-ghibli",
  "mode": "draft",
  "output": "episode_draft.mp4",
  "bgm": "/Users/yangzie/.agents/skills/directing-stickman-videos/assets/b-audio-library/audio/music/bgm-morning.mp3",
  "bgmVolume": 0.06,
  "popSfx": "/Users/yangzie/.agents/skills/directing-stickman-videos/assets/b-audio-library/audio/owlish-home-202/Paper & Stationery/Stationery_05.wav",
  "shots": [
    {
      "id": "act1",
      "clip": "clips/shot01.mp4",
      "board": {
        "title": "经典难题",
        "items": [
          { "text": "头 8 个，脚 22 只，鸡兔各几只？", "tag": "题目", "color": "blue", "atLine": 1, "offset": 0.2 }
        ]
      }
    },
    {
      "id": "act4",
      "stage": {
        "type": "step_board",
        "title": "吹哨抬脚小游戏",
        "badge": "第 4 幕 · 核心推导",
        "visual": { "emoji": "🐔🐔🐔🐔🐔 🐰🐰🐰", "caption": "一共 8 只小动物，先全部抬起 2 只脚！" },
        "steps": [
          { "tag": "① 吹哨", "text": "每只抬起 2 只脚，共抬起 8 × 2 = 16 只脚", "color": "blue", "atLine": 6, "offset": 0.2 },
          { "tag": "② 剩下", "text": "地上还剩 22 - 16 = 6 只脚（全都是兔子的！）", "color": "orange", "atLine": 7, "offset": 0.2 },
          { "tag": "③ 答案", "text": "兔子 = 6 ÷ 2 = 3 只，鸡 = 8 - 3 = 5 只", "color": "green", "atLine": 8, "offset": 0.2 }
        ]
      }
    },
    {
      "id": "act5",
      "clip": "clips/shot05.mp4",
      "promptCard": {
        "atLine": 9,
        "offset": 0.2,
        "badge": "截图抄作业 · 本期豆包口诀",
        "method": "M01 认知降维 + 小游戏法",
        "template": "我是【小学三年级】学生，听不懂【鸡兔同笼】。请不要直接给公式，把它变成一个【动物园小游戏】，每次只问我一个小问题！",
        "tip": "把【】里的内容换成任意卡壳难题，直接发给豆包"
      }
    }
  ],
  "lines": [
    {
      "id": 1,
      "shotId": "act1",
      "speaker": "kid",
      "speakerLabel": "小学生",
      "audio": "audio/line01.mp3",
      "pauseAfter": 0.55,
      "text": "豆包！这道鸡兔同笼我完全听不懂，头 8 个脚 22 只，到底怎么算呀？"
    }
  ]
}
```

### 第 4 幕 4 种 `stage` 组件 JSON 协议速查

当某镜头不提供 `clip`（纯代码组件幕）时，脚本自动渲染 **9:16 温暖纸纹全屏画布 + 顶部/中部多态组件 + 底部透明双人角色陪讲（自动根据 `style` 加载 `assets/characters/transparent/<style>-kid.png` 和 `<style>-doubao.png`，严格左孩子、右豆包）**；若同时提供 `clip`，则作为透明叠层盖在 Flow 视频上。

1. **`step_board`（动态教室黑板课 / 无框学霸笔记分步推导）**：适用数学题、作文提纲、语法规则。**优先使用内置可复用的 Google Flow 动态黑板底片 `"sceneVideo": "chalkboard"`**（如 `assets/scenes/a8-ghibli-chalkboard.mp4`，人物在画面中自然眨眼/点头/挥粉笔，代码只把透明粉笔字与带粉笔滤镜的手绘 SVG 简笔画精准叠进黑板安全区 `canvasBox`，100% 零乱码且画风完全统一！）：
   ```json
   {
     "type": "step_board",
     "sceneVideo": "chalkboard",
     "canvasBox": { "left": 134, "top": 292, "width": 812, "height": 556 },
     "title": "鸡兔同笼：8 头 22 脚",
     "visual": { "svg": "<svg ...>（手绘粉笔简笔画）</svg>", "caption": "一句话粉笔注解（可选）" },
     "steps": [
       {
         "text": "① 每只抬起 2 只脚：==8 × 2 = 16== 只",
         "color": "blue|orange|green|red|ink",
         "atLine": 6,
         "offset": 0.2,
         "strikeAtLine": 7,
         "visual": { "svg": "<svg ...>（讲到该步自动替换上方粉笔简笔画）</svg>", "caption": "该步注解" }
       }
     ]
   }
   ```

2. **`card_flip`（知识卡片组）**：适用记单词、背古诗、百科常识（随 `atLine` 自动切换卡片或逐项展开）
   ```json
   {
     "type": "card_flip",
     "title": "豆包联想单词卡",
     "cards": [
       {
         "atLine": 6,
         "offset": 0.1,
         "tag": "拆词记忆",
         "front": "ambulance",
         "phonetic": "/ˈæmbjələns/",
         "meaning": "n. 救护车",
         "breakdown": "谐音联想：俺不能死 → 赶紧叫救护车！",
         "example": "Call an ambulance!（快叫救护车！）"
       }
     ]
   }
   ```

3. **`chat_sim`（沉浸对话流）**：适用英语口语、模拟面试、角色扮演（随 `atLine` 逐条弹出气泡）
   ```json
   {
     "type": "chat_sim",
     "title": "豆包外教情景演练 · 点餐",
     "messages": [
       { "role": "doubao", "atLine": 6, "offset": 0.1, "en": "What would you like to order?", "zh": "请问你想点什么？" },
       {
         "role": "kid",
         "atLine": 7,
         "offset": 0.1,
         "en": "I want a burger.",
         "zh": "我想要一个汉堡。",
         "correction": { "wrong": "I want...", "right": "I'd like a burger, please.", "note": "用 I'd like 更地道礼貌！" }
       }
     ]
   }
   ```

4. **`media_reveal`（提示词→成图对比）**：适用学画画、做手抄报、绘本创作
   ```json
   {
     "type": "media_reveal",
     "title": "一句话变出手抄报线稿",
     "prompt": "画一张【太空主题】小学生手抄报，【3个分区】留白写字，【粗线条简笔画】方便临摹",
     "highlights": ["太空主题", "3个分区", "粗线条简笔画"],
     "stages": [
       { "atLine": 6, "offset": 0.2, "label": "① 提取关键词", "image": "" },
       { "atLine": 7, "offset": 0.2, "label": "② 豆包生成线稿", "image": "assets/doubao_sketch.jpg" }
     ]
   }
   ```

5. **`promptCard`（第 5 幕通用抄作业模板卡）**：可挂载在任意 Flow 镜头（通常是第 5 幕）上方安全区，支持自动高亮 `【...】` 填空词：
   ```json
   "promptCard": {
     "atLine": 9,
     "offset": 0.2,
     "badge": "截图抄作业",
     "method": "本期 AI 方法名",
     "template": "把【这里】换成你的问题...",
     "tip": "一句话使用提示"
   }
   ```
