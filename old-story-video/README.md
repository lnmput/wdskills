# 真人旧事有声连环画

**绘图预算**　按 [Skill](SKILL.md) 随文案审批。每次生图前用 [预算脚本](scripts/drawing_budget.py) 登记，超额停止。正文图兼定妆，题图兼封面，改版累计。脚本只控制登记，无法直接拦截外部绘图工具或计量 token。

`old-story-video` 把有出处的年代生活与人物往事做成 3 分钟以内的中文竖屏有声连环画。《旧时光档案局》默认一期只讲一个生活问题，讲到这个问题回答完为止。

## 轻量启动

`$old-story-video 开始下一期` 默认只读入口和 [已用选题](episodes.md)。下一编号由清单最大编号加一得出。verify 成功后按期号去重登记，重复验收不追加。已用期号改题时人工核对后更新对应行。其他程序制作的内容须单独补记，清单不代表发布状态。

## 栏目操作

《旧时光档案局》默认 60–75 秒，上限 90 秒。以下从 Skill 根目录运行，按阶段逐步执行。仅用于已审定的新集，替换示例集名和预算。每次新会话重新设置 EP。已有工程不要再次 init。

```sh
NAME='007 包书皮'
EP="/Users/yangzie/Documents/xhs/旧时光档案局/内容/$NAME"
python3 scripts/episode.py init "$NAME"
python3 scripts/drawing_budget.py "$EP/预算.json" init 65 8
```

保留原始音轨和服务返回字幕。将本期原速 WAV 存为 `配音/旁白.wav`，完整句级字幕存为 `字幕/完整字幕.srt`。直接从正文开始，按中文读音展开数字，正文按原始句界，另存 `字幕/正文字幕.srt` 保持原时间码供叠加。先运行 `python3 scripts/episode.py voice "$NAME"`。正文按句内时长估算，范围 3.0–3.4 字/秒。超过 2 秒的句间空白、长句局部过快等会返回失败。实听山神庙参考声和本期片头、正文、尾句，确认没有变速、抢读、断音或人为拖长。不得改字幕时间掩盖音频问题。

每次画图前执行 `python3 scripts/drawing_budget.py "$EP/预算.json" reserve "正文01 关键动作"`，会再次检查账本同级的音轨及字幕。失败不出图。目录内保留原画，镜头表路径相对于制作工程，示例为 `../原画/01.png`。历史工程先核对版本和已用预算，保留旧文件后再整理。

交付检查 `python3 scripts/episode.py verify "$NAME"`。除上述文件外需有 `文案/旁白稿.txt`、`制作工程/shots.json`、`验收报告.md`、`史料与声明.md`、视频号发布三项、根目录的 `007-正式成片.mp4`、`007-无字幕母版.mp4`。脚本核查文件、音画规格、时长、素材引用和解码。画风、动作、字幕可读性、口播音色与审稿状态需另外人工核验。仅给出选题、改稿和无图修改时不要调用绘图工具。

## 逐图登记

每次 reserve 只允许一张。复杂动作在该次命令后追加 `--reference "实拍来源和观察到的连接关系"`。生成后由制作方放大核验，用以下命令记录实际结果。每次仅执行适用的一行，示例内容不能照抄。

```sh
python3 scripts/drawing_budget.py "$EP/预算.json" status
python3 scripts/drawing_budget.py "$EP/预算.json" review pass "原尺寸核对两手握把，双脚分别接触正确脚蹬，空鞍座可见" --image 原画/01.png
python3 scripts/drawing_budget.py "$EP/预算.json" review fail "车架三角区出现第三只鞋" --image 原画/01.png
python3 scripts/drawing_budget.py "$EP/预算.json" review excluded "废图隔离，删去重复镜头，沿用已审侧面图"
```

待检或失败会阻止下一次登记和交付。失败图只能弃用。调用无返回时用 excluded 说明无图原因，不退预算。旧账本有历史请求时按 status 显示顺序复核原图，不重新出图。文件路径相对本期目录。脚本检查登记状态和图像文件指纹，不能识别解剖、机械错误，改尺寸、重排的衍生图和复用素材需另做目视复核。

## 定稿前的人工审核

新片先交待审稿。你会看到版本号、标题、年代地域、内容范围和终点、预计时长、完整旁白、分段画面提纲和出处。比如相亲专题讲到双方如何回话就收尾。

你可以直接指出要改的段落，收到新版全文后再确认。回复“这版通过，开始制作”等明确意见后，已委托的成片才进入配音、出图和渲染。只确认选题或同意使用付费配音，不算通过文稿。已审定的文稿无需重复确认，实质改稿需再审。

审稿由 Codex 按 [技能流程](references/draft.md#2-交人工审稿等用户确认)执行。下方命令用于审定后的制作，单独运行脚本不会检查审稿状态。

## 《旧时光档案局》栏目样式

以 [001 期开场样片](assets/opening-001.mp4) 和 [9:16 题图](assets/title-001.png) 为固定参考。仅参考美术。两版第一帧均展示本期带铭牌、编号和标题的 `原画/00_title.png`，静止约 3 秒（2.5–3.5 秒，优先对齐首句句尾），关闭普通字幕。旁白从正文开始，不报栏目、期号和标题。约 0.25 秒叠化进入正文画面，原声与字幕时间轴不平移。片内题图与 3:4 发布封面共用花边纸签、朱红编号章、手绘主画面和两行米白书法标题。

在高级镜头表中给题图单独设置 `"captions": false`，仅关闭该镜头在拼版、预览和成片中的叠加字幕，不修改 SRT。其余镜头默认显示字幕。以本期配音决定切点。

## 在 Codex 中使用

在已发现该技能的 Codex 聊天里输入：

> 用 `$old-story-video` 把这份口述整理成一集 3 分钟的竖屏视频。保留可核实的经历，用火山方舟 Seed Audio 1.5 和「山神庙男声」配音。正文首镜先听见车间响，镜头从厂门横移到工人手里的招工信。交付 MP4、WAV、SRT 和发布文案。

也可直接提供本目录的 `SKILL.md` 路径。只想先看片子怎么讲，可以把末句改成“仅出声音脚本和镜头表”。想调旧片时，附上现有音轨和图片，说明希望镜头从哪里移到哪里。

## 文件与产物

- [SKILL.md](SKILL.md) 给 Agent 使用，覆盖史实取材、配音、实际切点、构图和验收。
- [generate_audio.py](scripts/generate_audio.py) 接收声音脚本，通过方舟输出 WAV 和返回的 SRT。
- [render_video.py](scripts/render_video.py) 接收镜头表、静帧和音轨，默认渲染 1080 × 1920 的无字 MP4，支持另出烧录字幕版。字幕也可与成片一起导入剪映，方便重新排版。发布声明文案单独交付，视频内的自制标识按你的要求添加。

每期视频号成片另附 `视频号发布/` 目录。封面构想、描述和短标题随文稿一起审核，确认后才制作封面。

| 发布页字段 | 交付文件 | 用途 |
| --- | --- | --- |
| 封面预览 | `封面_3比4.jpg` | 个人主页和分享卡片，默认 1080×1440，独立于 9:16 视频 |
| 视频描述 | `视频描述.txt` | 可直接粘贴的简介和 #话题 |
| 短标题 | `短标题.txt` | 可直接粘贴的单行标题 |

推荐把当集的脚本、来源笔记、图像、`shots.json`、`audio.wav`、`audio.srt` 和 `final.mp4` 放在同一个制作目录。程序会保留已有输出文件，返工时请指定新文件名。

## 声音脚本示例

下面只演示格式。正式项目按完整故事写时间轴，使用有来源的文字，不把虚构对白当成史实。

```text
[整体要求]
普通话叙事，目标 15 秒。旁白从容清晰，环境声轻垫。
只朗读台词，不朗读角色名、时间码和说明文字。

[Speakers]
旁白：中年男中音，微哑，平稳，句尾有气口。

[Timeline]
00:00-00:15 [Background] 秋风穿过厂房外的空地。
00:00-00:02 [Pause] 两秒秋风。
00:02-00:09 旁白：“通知单折了两折。她攥着那张纸，在厂门口站了好一会儿。”
00:09-00:10 [Sound Effect] 纸张在手里擦响。
00:10-00:14 旁白：“这是她第一天到厂里报到。”
00:14-00:15 [Ending] 风声渐弱。
```

## 栏目旁白「山神庙男声」

本栏目默认沿用这把用户已经试听确认的合成男声。预设取自此前生成的《林教头风雪山神庙》旁白，截取并轻降噪后的参考片段长 11 秒。启用时，脚本会把[内置参考音频](assets/mountain-temple-narrator.wav)发给 Seed Audio 1.5。声音稿依然要写清低沉微哑、从容平叙，并按实际语速核对句尾和留白。用 `python3 scripts/check_pace.py 完整句级字幕.srt` 检查正文。旧版首句为栏目报幕时才单独处理栏目和标题。工具按汉字数和各条字幕时长估算，忽略条间空白，数字、外文和句内停顿需要人工复听。

- `--voice mountain-temple` 用内置男声作参考。参考音频有助于跨集保持近似的音色，换稿后仍可有细微差异。
- `--reference-audio /path/to/voice.wav` 改用有权使用的自备音频。方舟接受 2–30 秒的 WAV 或 MP3，每段最多 15 MB。
- 两个参数都省略时，命令行直接做文生音频，由模型按提示词分配声音。

## 制作命令

从 Skill 根目录运行。栏目优先按[配音固定入口](references/voice.md)执行 `python3 scripts/narrate.py` 离线预检。以下为通用底层示例，勿对同一期重复执行。使用 Python 3.10+、FFmpeg（含 `libx264`）及 `ffprobe`。已有音轨可以直接运行第二条，渲染无需联网。配音会消耗方舟账户额度，优先读取环境变量 `ARK_API_KEY`，其次读取 `~/.config/volcengine/ark-key`，也可以通过 `--model` 指定已开通的模型或接入点。请求状态不明时先查原任务和用量。

```bash
python3 scripts/generate_audio.py /path/to/episode/timeline.txt /path/to/episode/audio.wav --voice mountain-temple
python3 scripts/render_video.py /path/to/episode/shots.json /path/to/episode/audio.wav /path/to/episode/final.mp4
```

镜头表中的 `end` 是该镜头的**绝对出点秒数**。首镜从 0 开始，后一镜接前镜出点，最后一镜由音轨实长自动补齐。`image` 是相对于镜头表的图片路径。`from` 和 `to` 都是 `[缩放, 横向位置, 纵向位置]`。位置是沿剩余可裁切空间的 0 到 1，`[0, 0]` 靠左上，`[1, 1]` 靠右下。缩放恰好为 1 时画面填满，可裁切的移动范围为零。用竖幅原图，并先检查原图中心裁成 9:16 后是否仍能覆盖起框与落框。

```json
[
  {"image":"shots/factory.png","end":7.2,"from":[1.55,0.5,0.1],"to":[1.55,0.5,0.85]},
  {"image":"shots/factory.png","end":11.5,"from":[1.55,0.5,0.85],"to":[1.95,0.68,0.8]},
  {"image":"shots/letter.png","from":[1.45,0.2,0.55],"to":[1.45,0.75,0.55]}
]
```

这个例子先从上往下摇，接着用**同一张图**推近，最后横移到信件。拍人物离开时，可反过来用较大的缩放开场，逐步拉回全景。实际项目按生成的 SRT 和声音落点替换示例出点。

[火山方舟音频生成 API](https://console.volcengine.com/ark/region%3Acn-beijing/docs/generate-audio-api)

## 高级渲染

旧镜头表继续走 FFmpeg 快速模式，保留居中裁切。新片推荐使用 `camera`。任一镜有 `camera`、`layers`、`effects` 或 `transition`，整集自动切换到完整原画取景。也可用 `--studio` 强制切换。高级渲染和拼版另需 Pillow 10.1+（`python3 -m pip install 'Pillow>=10.1'`）。脚本读取本地图片，不自动生成定妆、原画或透明分层。

在当集目录运行，替换脚本路径。先看[美术与分镜指南](references/direction.md)，确定构图与图层。

```bash
render="$HOME/.codex/skills/old-story-video/scripts/render_video.py"
python3 "$render" shots.json audio.wav board.jpg --sheet
python3 "$render" shots.json audio.wav proof.mp4 --preview --srt audio.srt --mix mix.json
python3 "$render" shots.json audio.wav master.mp4 --mix mix.json
python3 "$render" shots.json audio.wav captioned.mp4 --srt audio.srt --mix mix.json
```

没有分轨或字幕时去掉对应参数。拼版每组三格是单镜头的首、中、末帧，显示序号、入点、时长和最窄取景的有效宽度。橙色表示低于 1080px。拼版可带字幕，不显示入镜转场。审片版为 360×640，正片为 1080×1920，统一用 `--fps 24` 或 `--fps 30`。旧表使用拼版、审片、字幕或分轨时由 Pillow 模拟原居中裁切，采样和像素取整与 FFmpeg 可能略有差异。

### 镜头表示例

下面按 15 秒音轨设计，前两镜共用同一张宽幅原画。前景门框需要单独的透明 PNG。

```json
[
  {
    "image": "yard.png", "end": 3,
    "intent": "先听风，让观众看清院门",
    "camera": {"type": "hold", "from": [1, 0, 0.5]}
  },
  {
    "image": "yard.png", "end": 9,
    "intent": "顺着门边的光移到人物，停住听纸响",
    "camera": {
      "from": [1, 0, 0.5], "to": [1, 0.9, 0.5],
      "hold_start": 0.5, "duration": 4, "hold_end": 1.5,
      "easing": "ease_out"
    }
  },
  {
    "image": "room.png",
    "intent": "透过门框看见桌上的信",
    "camera": {"keyframes": [
      {"at": 0, "view": [1, 0.35, 0.5]},
      {"at": 3, "view": [1.2, 0.6, 0.65], "easing": "ease_in_out"},
      {"at": 5, "view": [1.4, 0.65, 0.72], "easing": "ease_out"}
    ]},
    "layers": [{"image": "door.png", "depth": 1.2, "blur": [0, 7]}],
    "effects": ["dust"],
    "transition": "dissolve", "transition_seconds": 0.4
  }
]
```

- 全图取景时 `[zoom,x,y]` 以原画内最大的 9:16 框为 1 倍，沿剩余宽高定位。宽图在 1 倍也能左右移动，长图同理。保持同一倍率可纯横移。旧表改用高级模式后要重新审查所有起落框。
- `end` 为全片绝对秒。镜内停顿、运动时长和关键帧 `at` 用本镜相对秒。`duration` 省略时用扣除两端停顿后的时长，剩余时间保持落幅。关键帧从 0 严格递增，最后一帧后保持。目标帧可指定进入它的曲线 `linear`、`ease_in`、`ease_out`、`ease_in_out`（默认）。复杂运动用多个关键帧，固定镜头用 `type: hold`。
- 底图铺满，透明层按从远到近叠加。画布与底图同尺寸、同原点。横纵移动相对画面中心按 `depth` 放大（0–3，1 表示贴合底图），缩放同步。贴身道具用 1，独立近景可试 1.1–1.3，检查两侧露边。`blur` 是前后两个虚化半径，按 1080 宽像素计，范围 0–30。可用两张透明层反向变化模拟焦点转移。
- `effects` 可选 `rain`、`snow`、`dust`、`light`（轻微暖光波动）。效果覆盖全画面，室内隔窗等需要遮罩的场景另行合成。
- `transition` 为入镜方式。默认 `cut`，`dissolve` 从上一镜末帧叠入，`fade_black` 从黑色淡入。时长计在新镜内，不移动声音切点。
- `--srt` 接收 UTF-8 纯文字 SRT，每条最多两行，超长先按语义拆分。**C 版字幕**　正文默认使用简体粗楷体 Kaiti SC Bold，1080 宽时 80 px，米白字配暖金重点词、深棕描边、柔和阴影和底部渐变。按原声气口分句，优先单行，每行最多 12 字，必要时按语义换行，最多两行。去掉多余逗号、句号，保留问号、叹号。完整字幕保留原文和时间码。为每期撰写 `字幕/字幕重点词.json`，内容为本期词语的 JSON 数组，例如 `["冬至","九九消寒图","春天"]`。每行只突出一个短词，普通句可全用米白。检查浅色、深色和长句画面，以及题图与无字幕母版均无正文叠字。 其他系统可通过渲染器的 `--font` 指定粗楷字体。

### 声音分轨

主音轨决定总时长。`--mix mix.json` 可额外叠加任意条本地音频，路径相对混音表，`at` 为全片绝对秒，`db` 为相对原文件增益，默认 -15 dB。片尾自动截断，混音带限幅。先剪好音效长度和淡入淡出。原音轨已带拟音时避免重复。

```json
[
  {"file": "paper.wav", "at": 8.7, "db": -12},
  {"file": "wind.wav", "at": 0, "db": -22}
]
```

这里纸响在第三镜前 0.3 秒进入，风声可延续到室内。以实际听感调整响度和时间，保留原文件供返工。
