---
name: old-story-video
description: >-
  《旧时光档案局》微信视频号选题、文案、审核、配音、年代插画、短视频制作与修改。也适用于真人旧事、口述回忆有声连环画。
---

# 旧时光档案局

只读取当前阶段所需文件，进入下一阶段才读下一份。所有命令从 Skill 根目录执行。默认不扫历史目录、不翻旧会话、不打开往期视频、文案、图片或工程。用户点名复盘、对比或修改时只取相关文件。不要预读整个 README、脚本源码或输出冗长日志。

## 选题

“开始下一期”默认先推荐 10 个选题。只读 [选题清单](episodes.md)，最高编号加一，用户指定期号优先。按经历和场景去重，面向中老年人，一题一个具体记忆点，附一句能引出亲历分享的细节。等用户选定，不建目录、不调用生成服务。已指定主题直接写稿，缺期号才查清单。选题与草稿均不登记。

## 按需制作

**视觉片头**　两版第一帧均展示本期带铭牌、编号和标题的 `原画/00_title.png`，静止约 3 秒（2.5–3.5 秒，优先对齐首句句尾），关闭普通字幕。旁白从正文开始，不报栏目、期号和标题。约 0.25 秒叠化进入正文画面，原声与字幕时间轴不平移。

**C 版字幕**　正文默认使用简体粗楷体 Kaiti SC Bold，1080 宽时 80 px，米白字配暖金重点词、深棕描边、柔和阴影和底部渐变。按原声气口分句，优先单行，每行最多 12 字，必要时按语义换行，最多两行。去掉多余逗号、句号，保留问号、叹号。完整字幕保留原文和时间码。为每期撰写 `字幕/字幕重点词.json`，内容为本期词语的 JSON 数组，例如 `["冬至","九九消寒图","春天"]`。每行只突出一个短词，普通句可全用米白。检查浅色、深色和长句画面，以及题图与无字幕母版均无正文叠字。

- **写稿**只读[文案与审稿](references/draft.md)。常规 60–75 秒，最长 90 秒。新片和实质改稿必须先交完整文案、分镜及绘图预算，等明确通过后才可制作。仅选题、仅写稿到所需阶段即止。
- **审定后或单独配音**用火山方舟 Seed Audio 1.5 + 山神庙男声。先运行 `python3 scripts/narrate.py` 离线预检，生成命令见[项目与声音](references/voice.md)。固定根目录 `/Users/yangzie/Documents/xhs/旧时光档案局/内容`。续做只查本期验收报告、预算和必要文件，不重置额度。禁止变速或补静音凑时长。若用户明确接受当前原速配音，用 `python3 scripts/episode.py waive-voice "$NAME" --reason "..."` 登记放行。
- **原声检查与试听通过后**才读[绘图](references/art.md)。先画并验收首张定妆/最难动作锚点图，再按预算用 `--parallel` 分批登记独立场景（每批 3–4 张，画图与看图优先委派 `flash` 子代理）；用 `qc_sheet.py --ledger` 只看待审缩略图，锚点、复杂动作和疑点用 `--detail X Y` 局部复核。同批只审一次，子代理回传简短文字结论，**原画和放大图不直接读入主对话**。题图与封面用 `scripts/make_title_cover.py` 本地排版。禁止批量抽卡、自动重画或擅自超预算。
- **合成和交付**读[成片验收](references/finish.md)。先用 `scripts/build_episode.py --sheet-only` 生成拼版，审片通过后去掉此参数输出。脚本自动拆分缺失的正文字幕、生成默认 `shots.json`（常规 `acting: {}`）、排版题图封面、单次双出正式成片与无字幕母版，并输出 `抽帧质检.jpg`。`--preview` 与 `--faces` 仅按需使用。只改字幕、声音或剪辑时复用原图，无需重审未改稿件。verify 通过自动登记选题，绝不自动发布。
- 需要命令示例时优先看下方速查表，不再预读 README 或脚本源码。验收失败停止相关后续步骤，说明原因。每期建议新开对话或先 `/compact`。

## 省 Token 速查表（常规制作 5 步）

```sh
python3 scripts/episode.py init "$NAME" && python3 scripts/drawing_budget.py "$EP/预算.json" init 75 8
python3 scripts/narrate.py "$NAME" --send   # 若用户确认保留超速原声：python3 scripts/episode.py waive-voice "$NAME"
python3 scripts/drawing_budget.py "$EP/预算.json" reserve "01 最难动作锚点"
# 生成并放大复核后，按实际路径和结论登记
python3 scripts/drawing_budget.py "$EP/预算.json" review pass "$NOTE" --index 1 --image 原画/01.jpg
python3 scripts/drawing_budget.py "$EP/预算.json" reserve "02 镜头描述" --parallel
# 各图登记后生成，拼版复核后逐张按实际编号登记
python3 scripts/qc_sheet.py "$EP/制作工程/qc_batch.jpg" "$EP/原画/02.jpg" --ledger "$EP/预算.json"
# 仅锚点、复杂动作或疑点执行，按实际接触点换坐标
python3 scripts/qc_sheet.py "$EP/制作工程/qc_02_detail.jpg" "$EP/原画/02.jpg" --detail 0.65 0.72
# --index 使用预算记录号，不能照抄拼版序号
python3 scripts/drawing_budget.py "$EP/预算.json" review pass "$NOTE2" --index 2 --image 原画/02.jpg
python3 scripts/build_episode.py "$NAME" --line1 "第一行" --line2 "第二行" --sheet-only
# 拼版审片通过后
python3 scripts/build_episode.py "$NAME"
python3 scripts/episode.py verify "$NAME"
```

其他栏目按用户要求使用通用创作规则，不写入本栏目目录和清单。
