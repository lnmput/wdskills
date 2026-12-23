---
name: wechat-jiuan-editorial
description: Produce high-resonance WeChat Official Account articles, conflict-driven 2.35:1 covers, and one-click-copy inline-CSS HTML for the "杨子鳄鱼" (timely social/consumer hot-topic commentary driven by real comment-section insights) workflow. Use when pitching hot topics, analyzing WeChat article stats, researching netizen comment sections, drafting anti-AI-tone articles with shuorenhua, generating high-CTR 2.35:1 WeChat covers, or rendering Markdown into the branded WeChat HTML layout.
---

# 杨子鳄鱼 · 微信公众号全流程生产 Skill（v2.0 评论驱动版）

本 skill 沉淀了微信公众号 **「杨子鳄鱼」**（`gh_cafdc5061705`）从**实时热点筛选 → 评论区深挖 → 切口与包装确认 → `shuorenhua` 去 AI 味成稿 → 强冲突 2.35:1 封面 → 一键复制内联 HTML 排版**的完整标准流程。

---

## 固定输出目录约定（必须遵守）

除非用户当次明确指定其他路径，每次生成的全部内容必须直接保存到：

- **内容总目录**：`/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/`
- **单期目录（中文命名）**：`/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/`（如 `04-宝马5系跌到22万98/`、`05-小店唯一员工刚交社保就怀孕/`）
  - 若用户未指定期号 `<NN>`，先检查 `/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/` 下已有的最大两位编号并顺延 `+1`。
  - 该期全部产物统一使用中文文件名，放入单期目录：
    - `正文.md`（成稿 Markdown）
    - `公众号排版.html`（公众号一键复制内联 CSS 排版页）
    - `标题与摘要.md`（主标题、备选标题、公众号摘要 + **作者号评论区置顶引导语**）
    - `封面建议与提示词.md`（封面构图思路 + **2 套可直接复制到外部平台如即梦/豆包/MJ/GPT 生图的完整中文指令**）
    - `封面-235x1.jpg`（精确 `1344×572` 2.35:1 公众号封面图；多方案时加 `封面A-...` / `封面B-...`）

---

## 执行步骤

按以下顺序执行；用户仅要求其中某一步（例如「只找选题」「只看评论」「只改封面」「只做排版」）时，直接跳到对应步骤并完成其验收标准。

### Step 1: 实时热点筛选与事实核查
- 优先使用 `search_web` 抓取**近 48 小时正在刷屏的社会、消费、职场、民生争议热点**（避免脱离当下语境的泛鸡汤、泛自律或教科书式干货清单）。
- 给出 **3 个自带「评论区能吵起来 / 每个人都能晒经历」属性** 的候选选题（热点事实 + 评论爆发点 + 标题方向），待用户选定。
- 用户选定后，核实全部一手事实（时间、人物、价格/金额、官方回应、法律条文或关键节点），**严禁脑补未核实的细节或虚构人物**。
- **Completion Criterion**: 整理出可溯源的事实清单，文中出现的每个数字、身份、条款与事件节点均来自 `search_web` 核实结果。

### Step 2: 评论区深挖 + 包装共鸣门禁（写正文前必过！）
- **先看评论，再定大纲**：用 `search_web` 专门搜索该热点的真实网友评论、高赞回复、大V转发与正反两派争论，重点抓出三样东西：
  1. **最扎心的真实对话/反差**（例如网友劝 56 岁店主注销个体户、店主回“关了店全家吃什么”）；
  2. **意料之外的站队阵营**（例如看起来是劳资对立，其实评论区最急的是普通职场女生）；
  3. **评论区已经吵出来的具体方案/死结**（供文章结尾直接做 A/B 站队投票）。
- 向用户提交 **包装与共鸣提案**，等用户拍板后再写正文：
  - **一句话核心切口**：必须回答“一个跟这事没有直接关系的陌生人，为什么刷到也会心里咯噔一下、甚至想转给朋友/留条言？”
  - **3 个高点击标题候选**（自带具体细节与情绪冲突，禁用空洞标题党）
  - **从评论区撕开的正文大纲**（含明确结尾互动钩子）
  - **封面视觉构思**
- **Completion Criterion**: 用户明确选定标题与切口方向后，才进入 Step 3 起草正文。

### Step 3: 结合 `shuorenhua` 成稿 + 强留言钩子
- 读取 `~/.agents/skills/shuorenhua/SKILL.md` 及 [`references/shuorenhua-profile.md`](references/shuorenhua-profile.md)，严守去 AI 味红线。
- 写作纪律：
  - **字数与节奏**：1200～1600 字原创长文，手机竖屏短段排版（每段 1～3 句，读起来毫不费力）。
  - **开头 2 秒入戏**：直接甩评论区最扎心的现场、对话或数字反差，严禁“近年来”“值得注意的是”等社论/AI 起手式。
  - **拒绝温吞中立与教科书腔**：不写“一二三省钱攻略/4S店避坑指南”，不搬弄生僻外国哲学家典故，不各打五十大板，只用普通人看得懂的大实话把死结和痛点捅破。
  - **破「0 留言」强互动结尾**：严禁空泛的“你怎么看？”，必须给出 **A/B 具体站队选择题** 或 **低门槛晒经历问题**；同步在 `标题与摘要.md` 中写好一条**「作者号评论区置顶引导语」**（发完文章第一时间自抢沙发置顶）。
- 保存 `正文.md` 和 `标题与摘要.md` 到目标单期目录。
- **Completion Criterion**: `正文.md` 经逐段自检确认无禁词、无未核实事实、无鸡汤说教，且结尾带有明确可回复的互动钩子。

### Step 4: 输出封面建议与外部生图指令 + 生成 2.35:1 封面图（双尺寸安全区）
- 读取 [`references/brand-and-visuals.md`](references/brand-and-visuals.md) 中的封面规范与外平台提示词模板。
- **必做前置产出**：先在目标单期目录生成 [`封面建议与提示词.md`](references/brand-and-visuals.md)，包含：
  1. **封面视觉策略建议**（冲突核心、人物/道具选择、1:1 居中安全区要点）；
  2. **2 套可直接复制交给外部生图平台（即梦 / 豆包 / Midjourney / GPT Image 等）的完整中文生图指令**（方案 1 为「左右冲突对峙 + 居中大字提问」海报风，方案 2 为「强隐喻静物 / 强情绪特写」杂志风），方便用户随时切换外部工具出图；
  3. **出图自检 2 条标准**（文字零错字、1:1 居中裁切不切字不切脸）。
- **核心避坑（血泪教训）**：
  - **严禁默认使用复古撕纸拼贴风**（信息流审美疲劳，冷启动点击极差）；
  - **严禁生成空荡荡、无冲突的空镜图**（如没有人物与故事张力的空店铺/空桌子，像免费图库，读者看都不想看）。
- **两大高点击封面范式**（优先范式一）：
  1. **「左右冲突对峙 + 居中大字提问」电影海报风（主推）**：左/右分别放置故事冲突双方的人物或强符号道具（自带真实情绪与细节），中间 **36%～42% 安全宽度内** 用高对比粗黑体（白+黄等）写 **6～10 字核心大字提问**（如 `生育成本 / 谁来买单？`）。既保证 2.35:1 大图故事拉满，又保证 1:1 分享小图居中刚好框住清晰大字。
  2. **「强视觉隐喻 / 强情绪特写」无字风**：如《经济学人》式失衡天平概念静物，或高辨识度单品/人物强情绪抓拍。
- 除非用户明确说“只要提示词不用你画”，否则同步调用 `image-generator` 生成 16:9 原图，并用 [`scripts/crop_cover_235.py`](scripts/crop_cover_235.py) 裁为精确 **2.35:1（1344×572）**：
  ```bash
  python3 /Users/yangzie/www/wdskills/wechat-jiuan-editorial/scripts/crop_cover_235.py <原图路径> /Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/封面-235x1.jpg --bias 0.55
  ```
- 使用 `read_file` **目视检查原图与裁切图**，确认文字无错字、人物头部/核心道具未被切边、中间 1:1 安全区清晰有冲击力。
- **Completion Criterion**: `封面建议与提示词.md` 与 `封面-235x1.jpg`（若需生图）均已保存至目标单期目录并通过目视验收。

### Step 5: 渲染公众号一键复制内联 HTML
- 运行 [`scripts/render_wechat_html.py`](scripts/render_wechat_html.py)，将 `正文.md` 自动渲染为「杨子鳄鱼」深森绿视觉体系的一键复制 `公众号排版.html`（支持段落、小标题、`>` 强调引文卡、`- ` 暖灰要点/评论卡、`**重点加粗**`、`▽` 结尾互动框）：
  ```bash
  python3 /Users/yangzie/www/wdskills/wechat-jiuan-editorial/scripts/render_wechat_html.py /Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/正文.md /Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/公众号排版.html --issue-no <NN>
  ```
- **发布节奏提醒**：成长期坚持**单日单发原创长文**，不要同日连发同题图文互抢推荐窗口；发完第一时间用作者号在留言区发置顶引导。
- **Completion Criterion**: `公众号排版.html` 已生成，浏览器打开点击顶部按钮即可直接 `Cmd+V` 粘贴到微信公众号后台。

---

## 按需查阅的参考文件

- 去 AI 味规则与 `.shuorenhua.md` 模板：[`references/shuorenhua-profile.md`](references/shuorenhua-profile.md)
- 账号设定、配色与高点击封面提示词规范：[`references/brand-and-visuals.md`](references/brand-and-visuals.md)
- 2.35:1 封面裁切脚本：[`scripts/crop_cover_235.py`](scripts/crop_cover_235.py)
- Markdown → 公众号内联 HTML 渲染脚本：[`scripts/render_wechat_html.py`](scripts/render_wechat_html.py)
