# 黑白纪实视觉引擎与微信视频号适老化包装规范

本文件供 `retro-drama-director` Skill 在生成 **6–8 张黑白纪实分镜提示词**、**防畸变 I2V 微动态指令**、**剪映 Ken Burns 兜底运镜** 及 **微信视频号适老化包装** 时参考。

---

## 1. 锁定底层画风词缀（彻底弃用水墨/插画）

所有分镜必须严格复用同一套 **1960–1980 年代中国黑白银盐纪实档案摄影** 风格，确保切镜零跳戏、信息流自带“尘封真实纪录片”停顿效应。

### 默认锁定前缀（9:16 竖屏 · 1970–1980s 县档案馆扫描老照片质感，彻底去现代精致感）
```text
A genuinely old worn 1975 Chinese county archive black-and-white photograph scan, taken on an old cheap Seagull 4A camera with low-res vintage optics and Shanghai GP3 film, visibly aged faded silver gelatin print paper with scattered tiny dust specks, faint vertical scratches, uneven darkroom exposure, heavy rough film grain, slightly out-of-focus soft edges, flat dull overcast natural light (NO cinematic lighting, NO rim light, NO movie still look, NO dramatic shadows), candid unposed awkward documentary snapshot of ordinary plain-looking weathered rural Chinese people in baggy rumpled worn period clothing, unglamorous raw 1970s historical newspaper photojournalism, strictly monochrome black and white, 9:16 vertical composition with 15%-20% framing margin around subjects
```

### 默认负向约束后缀（若工具支持 `--no` / Negative Prompt）
```text
--ar 9:16 --no color, sepia, modern digital sharpness, 8k HDR, cinematic movie lighting, rim light, handsome actor face, glossy skin, studio lighting, illustration, ink wash, watercolor, painting, anime, 3D render, modern objects, smartphones, posed smiling at camera, text, watermark
```

> **时代微调说明**：
> - 故事发生在 1980 年代（改革开放初期、个体户、绿皮火车、国营厂）：将前缀开头 `1970s` 替换为 `early 1980s`，服饰可补充 `vintage knit cardigan, faded green army overcoat, classic 80s shirt`。
> - 若用户明确指定横屏（B 站 / YouTube / 公众号横版视频）：将 `9:16 vertical composition` 与 `--ar 9:16` 改为 `16:9 widescreen composition` 与 `--ar 16:9`。

---

## 2. 按场景变化动态定镜数与构图铁律（不局限固定张数）

**禁止强行限定“只能做 4 张或 6–8 张”**，必须根据故事真实场景变化决定镜数（单集 `02:35–03:00` 通常为 **`8–14` 张**）。

### 强制换图触发条件（满足任一条即必须生成新图）
1. **地点/空间切换**：例如车间 → 家里土坯房 → 厂门口 → 办公室 → 晒谷场，绝不能用前一个地点的图硬撑新地点台词。
2. **时间跨度切换**：出现“当天夜里”“三天后”“半年后”等时间跳跃，必须换图体现光影/状态变化。
3. **关键人物或阵营大变化**：新核心人物登场（如德国专家摊手、省厅领导入场、群众欢呼鼓掌），必须切新图。
4. **动作/情绪焦点大转折**：例如“踹翻工具箱 → 俯身听机床 → 拾工具离厂 → 擦铜锤 → 厂长弯腰求救 → 三锤敲击 → 递调令瘫坐”。
5. **单镜时长红线**：单个静态镜头原则上不超过 **`18–22 秒`**，高潮当众打脸段加密至 **`8–15 秒`** 一切。

### 构图硬约束
1. **严禁看镜头摆拍**：人物必须处于低头算账、争执、侧身倾听、凝望远方、攥紧拳头等自然抓拍姿态。
2. **四周留白 `15%–20%`**：严禁人物大头贴顶天立地卡满画框，既保证竖屏上下留出封面大字和底部适老化字幕的安全区，也为缓慢推拉运镜留足裁切余量。
3. **避开底部 25% 核心主体**：微信视频号底部 20%–25% 区域要放超大号字幕，人物面部和核心道具尽量落在画面中上区域（黄金分割线附近）。

---

## 3. 防畸变 I2V 微动态指令库（前景克制，背景流动）

写实黑白人脸在图生视频（即梦 / 可灵 / Seedance / Runway 等）中极易因大幅动作产生五官畸变（恐怖谷效应）。必须严格遵守**“人物微动、环境生动、镜头缓推”**原则：

- **允许的人物动作（克制）**：
  - `subtle natural breathing, slight eye blink`（轻微呼吸、自然眨眼）
  - `very slow slight head turn, eyes glancing down solemnly`（极慢微侧头、目光凝重下垂）
  - `hand trembling slightly while gripping the paper`（握纸的手轻微颤抖）
  - `shoulders tensing slightly, restrained stern expression`（肩膀微绷、克制严肃）
- **严禁的人物动作**：
  - 禁止剧烈张嘴大吼大叫、快速奔跑、大幅度挥拳打斗（冲突爆发用**快速切镜 + 道具特写 + 广播剧声音张力**完成，不靠 AI 视频硬演打架）。
- **推荐的环境与光影动态（把视觉生命力放在背景）**：
  - `snowflakes drifting slowly through cold air`（雪花缓缓飘落）
  - `kerosene lamp flame flickering softly, warm-cold shadow shifting on wall`（煤油灯火苗微跳、墙面光影摇曳）
  - `faint steam rising from an enamel mug`（搪瓷缸升起淡淡热气）
  - `dust motes floating slowly in a shaft of window light`（窗光中的微尘缓缓漂浮）
  - `cold wind gently rustling cotton coat hem and dried tree branches`（寒风轻拂棉袄衣角与枯枝）
  - `crowd in the background shifting slightly, faint cigarette smoke curling upward`（背景人群轻微晃动、烟雾袅袅）
- **推荐的镜头运动**：
  - `very slow subtle camera push-in` / `slow gentle camera pull-back` / `minimal slow horizontal pan`

---

## 4. 电影感 Ken Burns 动态运镜规范（默认启用，杜绝静态感）

为避免静态老照片显得呆板，[`scripts/render_video.py`](../scripts/render_video.py) 内置 `2×` 超采样丝滑运镜，**相邻镜头必须交替使用不同方向**（例如 `zoom_in` → `pan_right` → `zoom_out` → `pan_left` → `zoom_in`），确保每一镜都有清晰可见的纪录片推拉摇移质感：

| 运镜参数 | 视觉效果与幅度 | 适用场景 |
|----------|----------------|----------|
| `zoom_in` | **由远及近缓推**：`100% → 122%` | 开场定场、情绪逼近、高潮聚焦人物神情或物证 |
| `zoom_out` | **由近及远缓拉**：`122% → 100%` | 揭晓全景环境、情绪释怀、余韵收尾 |
| `pan_right` | **向左到右平滑横移**：`118%` 放大，`18%` 水平行程 | 扫过人物对峙、粮仓/车间/礼堂群体画面 |
| `pan_left` | **向右到左平滑横移**：`118%` 放大，`18%` 水平行程 | 与前一镜反向交替，打破单调感 |
| `tilt_up` / `tilt_down` | **缓慢上摇 / 下摇**：`118%` 放大，`18%` 垂直行程 | 仰视人物尊严感或俯视时代荒凉环境 |
| 镜间转场 | 默认 `0.5s` 叠化（`fade`），高潮爆发节点用硬切（`cut`）配合音效 | |

---

## 5. 微信视频号“适老化”包装规范

中老年受众普遍习惯“看字听声”，且信息流前 3 秒决定留存率。每次输出必须附带以下 3 项：

1. **封面与前 3 秒大字视觉罩**：
   - **主标题**：`≤ 10` 个简体字，直接甩出极度不公/憋屈冲突（例：`考上大学被会计撕了通知书`）。
   - **副标题**：`≤ 10` 个简体字，甩出大快人心反转预期（例：`半年后吉普车开进村算账`）。
   - **视觉样式**：黑底/深灰半透明底框 + 高对比度亮黄字（`#FFD700`）与警示红强调词，前 3–4 秒停留在画面上方 20% 区域，随后淡出。
2. **全程适老化内嵌字幕**：
   - 统一**标准简体中文**（发布前核查无繁体混用）。
   - 字号加大至**占屏宽约 75%–80%**（每行 `8–12` 字，避免折成三行）。
   - 配色：**亮黄字（`#FFD700`）+ 粗黑描边**，或**白字 + 深黑半透明底框**。
   - 位置：画面中下方 **`20%–25%`** 安全区（避开视频号底部账号名与文案遮挡）。
3. **评论区置顶互动钩子（不带货、纯共鸣）**：
   - 发布后 10 分钟内用小号评论并置顶。
   - 句式模板：`你在七八十年代，有没有听说过或亲眼见过类似顶替/欺负老实人的事？当年最后怎么收场的？评论区聊聊。`

---

## 6. 一键渲染清单 `project.json` 规范（供 `scripts/render_video.py` 使用）

阶段二自动出片时，在输出目录生成如下 `project.json`：

```json
{
  "width": 1080,
  "height": 1920,
  "fps": 30,
  "fade_duration": 0.5,
  "audio": "audio.wav",
  "output": "final_video.mp4",
  "srt_file": "audio.srt",
  "timeline_script": "timeline_script.txt",
  "burn_subtitles": false,
  "burn_cover": false,
  "cover": {
    "main_title": "新厂长踹翻老钳工饭碗",
    "sub_title": "三锤修机床甩出调令",
    "duration": 3.5
  },
  "shots": [
    { "file": "shots/shot_01.png", "start": "00:00", "end": "00:25", "motion": "zoom_in",  "transition": "fade" },
    { "file": "shots/shot_02.png", "start": "00:25", "end": "00:49", "motion": "zoom_in",  "transition": "fade" },
    { "file": "shots/shot_03.png", "start": "00:49", "end": "01:14", "motion": "pan_right","transition": "fade" },
    { "file": "shots/shot_04.png", "start": "01:14", "end": "01:41", "motion": "zoom_in",  "transition": "fade" },
    { "file": "shots/shot_05.png", "start": "01:41", "end": "02:05", "motion": "zoom_in",  "transition": "cut"  },
    { "file": "shots/shot_06.png", "start": "02:05", "end": "02:37", "motion": "zoom_in",  "transition": "cut"  },
    { "file": "shots/shot_07.png", "start": "02:37", "end": "02:50", "motion": "zoom_out", "transition": "fade" }
  ]
}
```

- `shots[].file` 既可指向 `.png`/`.jpg` 静态分镜图（自动应用 `motion` 指定的 Ken Burns 缓慢推拉/平移），也可直接指向 `.mp4` I2V 微动态视频片段（自动裁切/循环对齐时长）。
- `burn_subtitles` 与 `burn_cover` **默认均为 `false`**：输出画面纯净无字的 `final_video.mp4` + 剪映即用 `subtitles.srt`，方便直接导入剪映自由调整花字字幕与前 3.5s 封面大字样式；仅当显式设为 `true`（或加命令行参数 `--burn-subtitles` / `--burn-cover`）时才直接烧录进视频画面。

