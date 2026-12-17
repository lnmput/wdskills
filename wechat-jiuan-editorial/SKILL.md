---
name: wechat-jiuan-editorial
description: Produce WeChat Official Account articles, 2.35:1 archival covers, and one-click-copy inline-CSS HTML for the "旧案旁白" (true historical scams and absurd real-life mysteries) workflow. Use when pitching or drafting a new 旧案旁白 issue, polishing a case draft with shuorenhua, generating a matching 2.35:1 WeChat cover or seal avatar, or rendering Markdown into the branded WeChat HTML layout.
---

# 旧案旁白 · 微信公众号全流程生产 Skill

本 skill 沉淀了「旧案旁白」（真实大骗局 / 历史荒诞奇案 + 克制冷静叙事）从选题核实、去 AI 味成稿、标题摘要、2.35:1 封面出图到一键复制公众号 HTML 排版的完整标准流程。

---

## 固定输出目录约定（必须遵守）

除非用户当次明确指定其他路径，每次生成的全部内容必须直接保存到：

- **账号根目录**：`/Users/yangzie/Documents/xhs/旧案旁白/`（`.shuorenhua.md` 为 `shuorenhua` 固定配置名，放于此处；头像命名为 `头像.jpg`）
- **内容总目录**：`/Users/yangzie/Documents/xhs/旧案旁白/内容/`
- **单期目录（中文命名）**：`/Users/yangzie/Documents/xhs/旧案旁白/内容/<NN>-<中文短题>/`（如 `01-卖掉埃菲尔铁塔的男人/`、`02-科佩尼克上尉/`）
  - 若用户未指定期号 `<NN>`，先检查 `/Users/yangzie/Documents/xhs/旧案旁白/内容/` 下已有的最大两位编号并顺延 `+1`（从 `01` 起）。
  - 该期全部产物统一使用中文文件名，放入单期目录：
    - `正文.md`（成稿 Markdown）
    - `公众号排版.html`（公众号一键复制 HTML 排版页）
    - `封面-235x1.jpg`（精确 2.35:1 公众号封面图）
    - `标题与摘要.md`（3 个备选标题 + 公众号摘要）

---

## 执行步骤

按以下顺序执行；用户仅要求其中某一步（例如「只做排版」或「只出封面」）时，直接跳到对应步骤并完成其验收标准。

### Step 1: 选题与史实核查
- 若用户未指定选题，先按「真实发生 + 有公开史料 + 强反转/强荒诞感」给出 3 个候选选题（一句钩子 + 核心事实），待用户选定。
- 选定后，使用 `search_web` 核实关键史实：年份、地名、人名、机构名、金额与货币单位、结局及争议点。
- 严禁脑补未核实的细节（如虚构心理活动、未证实的对话、模糊传说当确凿事实）。若某个细节在史料中有夸大（例如「卖了两次」实为「卖成一次、第二次未遂」），正文必须如实交代。
- **Completion Criterion**: 整理出完整事实清单，文中将出现的每个年份、人名、数字与因果均能在搜索结果中找到依据。

### Step 2: 结合 `shuorenhua` 起草并去 AI 味
- 读取 `~/.agents/skills/shuorenhua/SKILL.md` 遵循起草与交付规则；同时读取 `/Users/yangzie/Documents/xhs/旧案旁白/.shuorenhua.md`（若不存在，按 [`references/shuorenhua-profile.md`](references/shuorenhua-profile.md) 初始化到该路径）。
- 叙事与结构要求：
  - 开头直接进具体时间与画面，禁用任何营销号起手式和悬念空话。
  - 全篇保持「克制冷静的纪录片旁白」口吻，用短段排版（每段 2～4 行，适合手机竖屏阅读），用 3～4 个平实小标题（`##`）切分叙事节奏。
  - 结尾干净收束在真实结局或冷峻反差上，严禁鸡汤升华。
- 将成稿保存为 `/Users/yangzie/Documents/xhs/旧案旁白/内容/<NN>-<中文短题>/正文.md`。
- **Completion Criterion**: 成稿文件已保存到目标单期目录，经逐段自检确认无 [`references/shuorenhua-profile.md`](references/shuorenhua-profile.md) 禁词、无未核实臆测细节、无结尾说教。

### Step 3: 生成 3 个备选标题与 1 句摘要
- 基于成稿事实给出 3 个不同切入角度的公众号标题（禁用「震惊」「细思极恐」等廉价标题党）：
  1. **悬念反转向（主推）**：突出核心荒诞反差，适合推荐流点击。
  2. **反常识心理向**：点出骗局或事件中最反直觉的细节，适合引发转发讨论。
  3. **克制档案向**：贴合「旧案旁白」纪实调性。
- 附 1 句 35～55 字的公众号后台「摘要」，交代核心画面与悬念，不剧透结局。
- 同步保存到 `/Users/yangzie/Documents/xhs/旧案旁白/内容/<NN>-<中文短题>/标题与摘要.md`。
- **Completion Criterion**: 输出并保存 3 个差异化标题 + 1 句摘要，且全部与正文史实一致。

### Step 4: 生成并裁切 2.35:1 公众号封面图
- 读取 [`references/brand-and-visuals.md`](references/brand-and-visuals.md) 中的封面提示词规范与品牌色板（深墨蓝/炭黑 `#141A21` + 暖米纸色 `#EFE7D6` + 朱砂红 `#B23426` 点缀，复古石版画/纪录片海报质感，严禁出现任何文字与水印）。
- 调用 `image-generator` 生成 16:9 原图，主体构图偏中且兼顾 1:1 分享图居中裁切。
- 运行 [`scripts/crop_cover_235.py`](scripts/crop_cover_235.py) 将原图裁切为精确 **2.35:1** 比例并保存为 `/Users/yangzie/Documents/xhs/旧案旁白/内容/<NN>-<中文短题>/封面-235x1.jpg`：
  ```bash
  python3 /Users/yangzie/www/wdskills/wechat-jiuan-editorial/scripts/crop_cover_235.py <原图路径> /Users/yangzie/Documents/xhs/旧案旁白/内容/<NN>-<中文短题>/封面-235x1.jpg --bias 0.55
  ```
- 使用 `read_file` 目视检查裁切成品，确认人物头部与关键前景道具（如信封、证件、建筑）均未被误切。
- **Completion Criterion**: 目标单期目录下的 `封面-235x1.jpg` 已生成并通过视觉检查，比例为 2.35:1，无文字无水印。

### Step 5: 渲染公众号一键复制排版 HTML
- 运行 [`scripts/render_wechat_html.py`](scripts/render_wechat_html.py)，将成稿 Markdown 渲染为自带全部内联 CSS 和「一键复制排版」按钮的 `/Users/yangzie/Documents/xhs/旧案旁白/内容/<NN>-<中文短题>/公众号排版.html`：
  ```bash
  python3 /Users/yangzie/www/wdskills/wechat-jiuan-editorial/scripts/render_wechat_html.py /Users/yangzie/Documents/xhs/旧案旁白/内容/<NN>-<中文短题>/正文.md /Users/yangzie/Documents/xhs/旧案旁白/内容/<NN>-<中文短题>/公众号排版.html --issue-no <NN>
  ```
- 若用户需要调整重点加粗，在 `正文.md` 中用 `**...**` 标注 4～6 处关键人名、数字或核心转折句后重新运行脚本。
- **Completion Criterion**: 目标单期目录下的 `公众号排版.html` 已生成，正文全部样式均内联在 `#wechat-content` 节点内，浏览器打开点击顶部按钮即可直接 `Cmd+V` 粘贴到微信公众号后台。

---

## 按需查阅的参考文件

- 风格禁词与 `.shuorenhua.md` 模板：[`references/shuorenhua-profile.md`](references/shuorenhua-profile.md)
- 品牌名称、简介、头像比例与封面视觉规范：[`references/brand-and-visuals.md`](references/brand-and-visuals.md)
- 2.35:1 封面裁切脚本：[`scripts/crop_cover_235.py`](scripts/crop_cover_235.py)
- Markdown → 公众号内联 HTML 渲染脚本：[`scripts/render_wechat_html.py`](scripts/render_wechat_html.py)
