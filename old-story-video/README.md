# 真人旧事有声连环画

`old-story-video` 把可溯源的人物往事做成约 3 分钟的中文竖屏有声连环画。适合视频号的完整故事，也能为公众号保留音频、史料出处和人物后续。制作流程沿用《林教头风雪山神庙》样片验证过的做法，选题改为真人旧事与口述经历。

## 在 Codex 中使用

在已发现该技能的 Codex 聊天里输入：

> 用 `$old-story-video` 把这份口述整理成一集 3 分钟的竖屏视频。保留可核实的经历，用火山方舟 Seed Audio 1.5 和「山神庙男声」配音。开场先听见车间响，镜头从厂门横移到工人手里的招工信。交付 MP4、WAV、SRT 和发布文案。

也可直接提供本目录的 `SKILL.md` 路径。只想先看片子怎么讲，可以把末句改成“仅出声音脚本和镜头表”。想调旧片时，附上现有音轨和图片，说明希望镜头从哪里移到哪里。

## 文件与产物

- [SKILL.md](SKILL.md) 给 Agent 使用，覆盖史实取材、配音、实际切点、构图和验收。
- [generate_audio.py](scripts/generate_audio.py) 接收声音脚本，通过方舟输出 WAV 和返回的 SRT。
- [render_video.py](scripts/render_video.py) 接收镜头表、静帧和音轨，渲染 1080 × 1920 的无字 MP4。字幕可与成片一起导入剪映，方便重新排版。 发布声明文案单独交付，视频内的自制标识按你的要求添加。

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

本栏目默认沿用这把用户已经试听确认的合成男声。预设取自此前生成的《林教头风雪山神庙》旁白，截取并轻降噪后的参考片段长 11 秒。启用时，脚本会把[内置参考音频](assets/mountain-temple-narrator.wav)发给 Seed Audio 1.5。声音稿依然要写清低沉微哑、从容平叙，并按实际语速核对句尾和留白。

- `--voice mountain-temple` 用内置男声作参考。参考音频有助于跨集保持近似的音色，换稿后仍可有细微差异。
- `--reference-audio /path/to/voice.wav` 改用有权使用的自备音频。方舟接受 2–30 秒的 WAV 或 MP3，每段最多 15 MB。
- 两个参数都省略时，命令行直接做文生音频，由模型按提示词分配声音。

## 制作命令

从仓库根目录运行。使用 Python 3.10+、FFmpeg（含 `libx264`）及 `ffprobe`。已有音轨可以直接运行第二条，渲染无需联网。配音会消耗方舟账户额度，使用提前配置在环境变量里的 `ARK_API_KEY`，也可以通过 `--model` 指定已开通的模型或接入点。请求状态不明时先查原任务和用量。

```bash
python3 old-story-video/scripts/generate_audio.py /path/to/episode/timeline.txt /path/to/episode/audio.wav --voice mountain-temple
python3 old-story-video/scripts/render_video.py /path/to/episode/shots.json /path/to/episode/audio.wav /path/to/episode/final.mp4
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
