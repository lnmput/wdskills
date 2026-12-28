# Google Flow 9:16 生成验收、`episode.json` Schema 与音频标准

## 0. 默认测试模式（`draft`）与正式高清模式（`prod`）

| 模式 | 触发方式 | Google Flow 档位 | 本地合成规格 | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| **`draft`（默认测试模式）** | 缺省或 `--mode=draft` | 最低可选分辨率 / Fast 快速低耗档（如 360p/540p） | `540×960` @ `24fps`（`crf=24, veryfast`） | 省积分、几秒钟出片，专门验脚本节奏、停顿、板书与镜头衔接 |
| **`prod`（正式高清模式）** | 显式传 `--mode=prod` 或 `"mode": "prod"` | 720p / 1080p 高清档 | `1080×1920` @ `30fps`（`crf=18, medium`） | 测试版确认满意后，正式导出发布级成片 |

---

## 1. Audio-First 时长倒推与 Google Flow 9:16 生成验收标准

1. **先配音定秒数（Audio-First）**：脚本获用户确认后，**先生成全部中文双人配音 MP3 + 思考停顿（`pauseAfter`）**，精确算出每一幕的总时长，再按每幕秒数规划 Google Flow 的独立镜头数量（通常 60–70 秒成片对应 **8–10 条独立 6–8 秒镜头**）。
2. **连接浏览器与挂载纯底角色图**：使用已配置 `--autoConnect --channel=dev` 的 `chrome-devtools-mcp` 连接用户的 Chrome Dev，打开 `https://flow.google.com/` 新建项目，在 Flow 中选择 **9:16 Portrait（竖屏）**，并挂载所选风格（`A8` / `A4` / `A5` / `A3`）对应的 2K 纯底角色定妆图（`assets/characters/<style>.jpg`）。
3. **镜头长度、续拍与防循环**：
   - 严禁把同一段 4 秒动作反复循环硬撑长讲解（微调速度不超过 `1.25×` 慢放）。
   - 同场景连续动作优先用**上一段合格尾帧 → 下一段首帧**续拍保持连贯；换新场景则挂载该风格的 2K 纯底角色定妆图新拍。
4. **原片质检项（确认门②）**：下载 720p/1080p 原片至 `<项目目录>/clips/`，用 FFmpeg 拼出每镜中帧质检图 `clips_qa.jpg` 发用户过目：
   - **豆包老师**：偏分深棕齐耳波波头 + 鲜红色粗针织围巾（全场唯一红色视觉焦点）+ 纯白/浅象牙圆头（无腮红、无耳朵、无肉色）；
   - **小学生**：头顶翘发/书童双髻/史前炸毛 + 天蓝领巾/书童服 + 姜黄书包/竹书篓 + 对应风格火柴人骨架；
   - 上方 35% 天空/墙面干净留白、无乱码文字、无多余断肢或手机。

---

## 2. 双人中文配音标准（免费本地 Edge TTS）

- **小学生声线（`kid`）**：推荐 `zh-CN-YunxiaNeural`（清脆活泼童声/少年声）或 `zh-CN-XiaoyiNeural`（活泼元气），语速 `+2%`～`+5%`。
- **豆包老师声线（`doubao`）**：推荐 `zh-CN-XiaoxiaoNeural`（温暖清晰、辨识度极高的亲切女声），语速 `+0%`～`+4%`。
- **BGM 与音效（彻底杜绝 Flow 英文人声底噪）**：
  - **Flow 原片默认完全静音**（`keepFlowAudio` 默认 `false`），因为 Google Flow 偶尔会自动生成英文对白或人声杂音；成片只使用干净的中文双人配音轨 + 本地无版权 BGM + 本地精准动作音效，100% 保证零英文串音。
  - 仅在人工试听确认某段 Flow 原片完全无人声、只有纯粹物理音效（如口哨/风声）时，才可在该镜头显式配置 `"keepFlowAudio": true, "ambVolume": 0.16`。
  - 优先复用本地已安装的 `directing-stickman-videos` 轻快配乐（如 `bgm-morning.mp3` 或 `bgm-easy-lemon.mp3`），混音音量固定在 `0.055–0.070`，绝不盖过人声；
  - 每次板书新行弹出时，叠加一声轻柔的纸张/粉笔提示音（音量 `0.20`）。

---

## 3. `episode.json` 规范 Schema

`scripts/assemble-episode.mjs` 读取此文件一键完成合成：

```json
{
  "title": "鸡兔同笼 · 小学生问豆包",
  "output": "成片-小学生问豆包-鸡兔同笼.mp4",
  "width": 1080,
  "height": 1920,
  "fps": 30,
  "bgm": "/Users/yangzie/.agents/skills/directing-stickman-videos/assets/b-audio-library/audio/music/bgm-morning.mp3",
  "bgmVolume": 0.06,
  "popSfx": "/Users/yangzie/.agents/skills/directing-stickman-videos/assets/b-audio-library/audio/owlish-home-202/Paper & Stationery/Stationery_05.wav",
  "shots": [
    {
      "id": "s1",
      "clip": "clips/shot01.mp4",
      "ambVolume": 0.14,
      "board": {
        "title": "经典难题",
        "items": [
          { "text": "鸡兔同笼：头 8 个，脚 22 只", "tag": "题目", "color": "blue", "atLine": 1, "offset": 0.3 }
        ]
      }
    }
  ],
  "lines": [
    {
      "id": 1,
      "shotId": "s1",
      "speaker": "kid",
      "speakerLabel": "小学生",
      "audio": "audio/line01.mp3",
      "pauseAfter": 0.55,
      "text": "豆包！老师留了道鸡兔同笼：头 8 个，脚 22 只，鸡兔各几只啊？"
    }
  ]
}
```

### 字段说明
- `shots[]`：按时间顺序排列的独立 Flow 镜头，每个镜头自动匹配属于它的 `lines[]` 总时长（若原片略短，轻微平缓调速 `<= 1.35x` 覆盖，不循环跳切；超过则自动按自然尾帧平滑停顿留白）。
- `shots[].board.items[]`：逐行板书条目。每条通过 `atLine`（对应 `lines[].id`）+ `offset`（该句开始后第几秒弹出）精确锚定，讲到哪句才亮哪行！支持 `strikeAtLine`（在指定台词响起时给该行画红叉 `✗`，适合第 2 幕反差划掉方程！）。
- `lines[].pauseAfter`：该句读完后的思考停顿秒数（提问后建议 `0.8–1.0`，普通换气 `0.25–0.35`）。
