---
name: doubao-kid-video
description: 制作《小学生问豆包》系列 9:16 竖屏 AI 教育课程短视频（60–75 秒）：每期围绕一个具体的学习或生活痛点，教家长和孩子掌握一种不同的「用豆包解决教育问题的方法/提示词技巧/交互方式」（先实测真豆包验证有效，再拍成片）。内置 4 套官方锁定双人角色定妆图的视觉风格（A8 吉卜力水粉、A4 治愈故事、A5 历史卡通、A3 史前洞穴），豆包形象忠实还原官方偏分深棕波波头 + 鲜红围巾特征，通过纯对话、Google Flow 9:16 动画、逐行手写板书与思考停顿留白完成演示。
---

# 小学生问豆包（`doubao-kid-video`）

把任意「教育痛点 + 对应的 AI 使用方法/提示词技巧」制作成 **60–75 秒、9:16 竖屏（1080×1920）** 的系列课程短视频。

**核心铁律（不可违背）**：
- **一课一法（每期独立 AI 教育主题）**：每期视频不仅解决一个例题，核心是教会用户**一种可迁移的豆包使用方式或提示词技巧**（如：认知降维法、苏格拉底反问法、费曼反向教 AI、采访式写作、错题变式巩固、角色扮演互动等），严禁每期机械重复同一套三句话术。
- **不剧透专业解法 + 实测真豆包为准**：普通用户不懂专业学科解法名称，小学生只说普通人脱口而出的提词；所有演示的提词或交互方式，**先在真实豆包中实测验证有效**（或由用户提供已验证的豆包实测对话），再据此写脚本，不凭空杜撰豆包回复。
- **零手机、零聊天框 UI**：豆包具化为有性格的火柴人老师，全程通过「小学生 × 豆包」面对面纯对话推进。
- **4 套默认风格自由切换（每套自带 2K 官方双人定妆图）**：支持 **`A8` 吉卜力水粉风（默认）**、**`A4` 治愈故事风**、**`A5` 历史卡通风**、**`A3` 史前洞穴搞笑风**；豆包统一保留标志性「偏分深棕齐肩波波头 + 鲜红围巾 + 深色上衣」高辨识度特征，小学生搭配清爽天蓝领巾/书包。
- **Google Flow 9:16 生成且默认静音原音**：所有人物与场景由 Google Flow 9:16 生成（挂载对应风格的官方角色定妆图作参考），Prompt 强制禁止生成人声，合成脚本默认静音 Flow 原音，100% 杜绝英文杂音串台。
- **不原地循环 + 逐行板书 + 思考留白**：长讲解拆新镜头不循环；板书放在上方 35% 天空区，讲一句亮一行；提问与关键结论后强制留出 `0.5–0.9 秒` 思考停顿。

---

## 执行流程

### Step 0：锁定本期「AI 教育方法主题」并实测真豆包
- 明确本期两个核心输入：**① 切入的教育痛点/例题**（如鸡兔同笼、作文没话写、错题总忘），**② 本期要教的 AI 使用方式/提示词技巧**（可从 [pedagogy-and-pacing.md](references/pedagogy-and-pacing.md) 的课程方法库中选取，或按用户指定）。
- 若尚未实测：在真实豆包中分别测试「普通小白问法」与「本期教学的正确用法/提词」，确认真豆包能稳定给出理想效果；若回复不理想，现场迭代提词直至实测跑通。
- **完成标准**：已确定本期唯一的「AI 方法主题」与例题，并拿到真实豆包验证过的有效问答逻辑。

### Step 1：编写 5 幕教学脚本与分镜表（确认门）
- 读取 [pedagogy-and-pacing.md](references/pedagogy-and-pacing.md)，基于 Step 0 的实测结果，按 **5 幕教学结构**（小白直问 → 踩坑反差 + 亮出本期 AI 用法 → 豆包按新用法展开场景动画 → 逐行板书推理 + 思考留白 → 迁移复述与方法口诀）写出中文双人台词、每句思考停顿秒数、顶部逐行板书清单与 9:16 分镜表。
- 将脚本发给用户确认；未获确认前不调用 Google Flow 消耗积分。
- **完成标准**：输出完整 5 幕分镜、停顿与板书表，并获得用户明确确认。

### Step 2：在 Google Flow 生成 9:16 原片并质检
- 读取 [ip-and-a8-prompts.md](references/ip-and-a8-prompts.md) 和 [flow-and-audio-pipeline.md](references/flow-and-audio-pipeline.md)，根据本期选题选定 4 套默认风格之一（`A8` / `A4` / `A5` / `A3`），并挂载对应的 2K 角色定妆图（`assets/characters/<style>.jpg`）。
- 逐字复用该风格的固定双人 IP、9:16 上方 35% 纯留白构图锁与 `AUDIO.` 禁人声锁，在 Chrome Dev 的 Google Flow 逐镜生成独立镜头（严禁 4 秒循环硬撑）。
- 下载到 `<项目目录>/clips/`，用 FFmpeg 拼出原片质检图目检（脸型、细线连接、人物服饰一致、无乱码文字）；不合格镜头局部重拍。
- **完成标准**：所有计划镜头均已下载至 `clips/`，且原片质检图目检通过。

### Step 3：编写 `episode.json` 并生成双人配音与思考停顿音轨
- 按 [flow-and-audio-pipeline.md](references/flow-and-audio-pipeline.md) 创建 `episode.json`，配置每句台词、角色（`kid` / `doubao`）、句后思考停顿秒数（`pauseAfter`）、镜头切片及按台词锚定的逐行板书（`board.items`）。
- 用 `uvx edge-tts` 为每句生成独立 MP3（小学生与豆包使用不同声线）。
- **完成标准**：`episode.json` 校验完整、所有 MP3 非空、关键思考点均含 `0.5–0.9s` 停顿与逐行板书触发点。

### Step 4：运行合成脚本并做视听与排版终检
- 运行通用合成脚本：
  ```bash
  node /Users/yangzie/www/wdskills/skills/doubao-kid-video/scripts/assemble-episode.mjs <项目目录>/episode.json
  ```
- 查看生成的 `preview_qa.jpg` 确认：上区板书不压人物头脸、下区字幕位于安全区、无英文底噪串音、算式与文字 100% 准确、总时长落在 60–75 秒。
- **完成标准**：1080×1920 成片 MP4 与 `preview_qa.jpg` 均通过验收，交付成片与工程路径。

---

## 参考文档索引
- 固定双人 IP、A8 9:16 画风锁与禁人声 Flow Prompt 模板：[references/ip-and-a8-prompts.md](references/ip-and-a8-prompts.md)
- 课程方法库（一课一法）、5 幕教学骨架与思考停顿规范：[references/pedagogy-and-pacing.md](references/pedagogy-and-pacing.md)
- Flow 9:16 验收、`episode.json` Schema 与防英文串音音频标准：[references/flow-and-audio-pipeline.md](references/flow-and-audio-pipeline.md)
- 通用 9:16 成片一键合成脚本：[scripts/assemble-episode.mjs](scripts/assemble-episode.mjs)
