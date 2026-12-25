---
name: wechat-jiuan-editorial
description: Produce high-resonance WeChat Official Account articles, conflict-driven 2.35:1 covers, and one-click-copy HTML / WeChat draft-box publishing for "杨子鳄鱼" (timely social/consumer hot-topic commentary driven by real comment-section insights via ego-browser, backed by wewrite CLI for hotspots, 11-check quality scoring, editing flywheel, draft-box push, stats review, and multi-platform rewrite).
---

# 杨子鳄鱼 · 微信公众号全流程生产 Skill（v3.0 评论驱动 + `wewrite` 工程依赖版）

本 skill 沉淀了微信公众号 **「杨子鳄鱼」**（`gh_cafdc5061705`）从**实时热点筛选 → `ego-browser` 真翻 7 大平台评论区 → 神评反推标题与切口 → `shuorenhua` 成稿 + `wewrite` 量化审稿门禁 → 正文定稿后再出 2.35:1 封面 → 一键复制 HTML / `wewrite publish` 直推微信草稿箱 → 编辑飞轮与数据复盘**的完整标准流程。

---

## 核心依赖清单（执行前确认）

1. **`wewrite` CLI（核心工程依赖，v4.x）**：
   - 安装/检查：`which wewrite || uv tool install wewrite`；状态自检：`wewrite diagnose --json`（状态目录 `~/.wewrite`）。
   - 负责确定性工程环节：多平台热点抓取（`wewrite hotspots`）、11 项写作质量量化评分（`wewrite score --verbose`）、编辑飞轮与范文库（`wewrite learn-edits` / `wewrite exemplar`）、微信兼容校验与直推草稿箱（`wewrite validate` / `wewrite publish`）、阅读数据回填（`wewrite stats`）、多平台改写查重（`wewrite similarity`）。
2. **`ego-browser`（评论区翻阅默认浏览器）**：
   - 使用前读取 `~/.gemini/config/skills/ego-browser/SKILL.md` 并运行 `ego-browser skill`，直接复用用户在 `ego-browser` 内登录好的各平台会话。
3. **`shuorenhua`（去 AI 味成稿规范）**：
   - 读取 `~/.agents/skills/shuorenhua/SKILL.md` 及 [`references/shuorenhua-profile.md`](references/shuorenhua-profile.md)。

---

## 固定输出目录与全局飞轮台账（必须遵守）

除非用户当次明确指定其他路径，每次生成的全部内容必须直接保存到：

- **内容总目录**：`/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/`
  - **全局编辑偏好与范文库**：`/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/编辑偏好与范文库.md`（写正文前必读，沉淀用户改稿偏好、红线写法与爆款范本）
  - **全局数据复盘台账**：`/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/数据复盘.md`（回填阅读/打开率/转发/留言与复盘结论）
- **单期目录（中文命名）**：`/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/`（如 `05-小店唯一员工刚交社保就怀孕/`、`06-41名员工替公司背债5000万/`）
  - 若用户未指定期号 `<NN>`，先检查 `/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/` 下已有的最大两位编号并顺延 `+1`。
  - 该期全部产物统一使用中文文件名，放入单期目录：
    - `素材与评论库.md`（一手核实事实时间线 + 来源 + `ego-browser` 抓回的 15～25 条带平台与点赞数的真实评论原话，防失真、方便改稿与二创）
    - `正文.md`（成稿 Markdown）
    - `标题与摘要.md`（主标题、备选标题、公众号摘要 + **作者号评论区置顶引导语**）
    - `封面建议与提示词.md`（封面构图思路 + **2 套可直接复制到外部平台如即梦/豆包/MJ/GPT 生图的完整中文指令**）
    - `封面-235x1.jpg`（精确 `1344×572` 2.35:1 公众号封面图；多方案时加 `封面A-...` / `封面B-...`）
    - `公众号排版.html`（深森绿一键复制内联 CSS 排版页）

---

## 执行步骤

按以下顺序执行；用户仅要求其中某一步（例如「只找选题」「只看评论」「只改封面」「推草稿箱」「做复盘」）时，直接跳到对应步骤并完成其验收标准。

### Step 1: 实时热点筛选与事实核查
- 双源抓取**近 24 小时内刚起势、正在发酵的社会、消费、职场、民生争议热点**（避免追已过最高峰的隔夜旧热搜，严禁脱离当下语境的泛鸡汤、泛自律或教科书清单）：先跑 `wewrite hotspots --limit 20`（若受限则补 `search_web`）。
- 给出 **3 个自带「评论区能吵起来 / 每个人都能晒经历」属性** 的候选选题（热点事实 + 评论爆发点 + 标题方向），待用户选定。
- 用户选定后，用 `search_web` 核实全部一手事实（时间、人物、价格/金额、官方回应、法律条文或关键节点），**严禁脑补未核实的细节或虚构人物**。
- **Completion Criterion**: 整理出可溯源的事实清单，文中出现的每个数字、身份、条款与事件节点均有核实来源。

### Step 2: 真翻评论区（`ego-browser` 强约束）+ 包装共鸣门禁（写正文前必过！）
- **严禁只靠 `search_web` 摘要写文章**：搜索引擎返回的是媒体过滤后的温和总结，直接照着写必然“水”、没有阅读欲。**动笔前必须用浏览器实际打开真实评论区，抓一手原话。**
- **固定使用浏览器**：默认且优先使用 **`ego-browser`**（先读取 `~/.gemini/config/skills/ego-browser/SKILL.md` 并运行 `ego-browser skill`），直接复用用户在 `ego-browser` 中预先登录好的各平台账号会话。
  - **遇登录门禁必须立刻暂停**：只要发现目标网站未登录、登录态失效、需要登录才能查看完整评论，或触发安全验证，**必须立刻停下来**，明确告知用户需要在 `ego-browser` 中登录哪些网站，**等用户登录完成并回复确认后再继续抓取**；严禁跳过未登录站点草草凑数，严禁编造评论或用媒体转述冒充网友原话。
- **固定巡检的 7 大评论区网站**（每次选题按题材至少实翻 **3～4 个平台**，采集 **15～25 条原汁原味的高赞原话、楼中楼吵架、内行人拆解与身边亲历故事**）：
  | 平台 | 入口 URL | 重点挖什么 |
  | --- | --- | --- |
  | **今日头条** | `https://so.toutiao.com` / `https://www.toutiao.com` | 社会/民生/职场争议评论最全、情绪最直白、正反楼中楼互怼 |
  | **微博** | `https://s.weibo.com` / `https://weibo.com` | 热搜一手现场、大V转发评论、最快发酵的站队阵营 |
  | **知乎** | `https://www.zhihu.com` | 从业者内幕揭秘、算账式拆解、反常识高赞长评 |
  | **B站** | `https://search.bilibili.com` / `https://www.bilibili.com` | 打工人金句与最高赞神评（**极易直接出爆款标题**） |
  | **小红书** | `https://www.xiaohongshu.com` | 消费/职场/生活亲历故事、踩坑实录与真实细节 |
  | **抖音网页版** | `https://www.douyin.com` | 最接地气的大众真实情绪与神反转热评 |
  | **网易跟贴** | `https://www.163.com` / `https://comment.tie.163.com` | 毒舌神评、冷幽默与一针见血的讽刺金句 |
- **重点抓出四样东西**：
  1. **能直接当标题或破题的封神金句**（如 B 站最高赞“问薪无愧就行了，任何共情老板的行为都是犯傻”）；
  2. **颠覆常识的内行拆解/反杀视角**（如“不是不审慎，恰恰是太审慎”“5000 万罚 45 万，千分之九，这是银行利息吗？”）；
  3. **意料之外的吵架阵营**（例如看起来一边倒，结果评论区吵起“合伙投资爆雷” vs “职场服从性测试”）；
  4. **普通人现身说法的真实身边经历**（供正文增强代入感 + 结尾直接做 A/B 站队投票）。
- **先落盘素材库、再交提案**：将 Step 1 核实的一手事实时间线与 Step 2 抓回的真实评论原话统一保存到当期目录的 `素材与评论库.md`（注明来源平台、链接/时间与点赞数），再向用户提交 **评论区精选原话 + 包装与共鸣提案**，等用户拍板后再写正文：
  - **精选真实评论原话（按维度分组，标明平台与点赞数）**
  - **一句话核心切口**：必须回答“一个跟这事没有直接关系的陌生人，为什么刷到也会心里咯噔一下、甚至想转给朋友/留条言？”
  - **3 个高点击标题候选（严格按「3 种点击心理模板」各给 1 个，并死守 2 条标题硬红线）**：
    - **红线 1（长度）**：严格控制在 **18～28 字**（超过 28 字手机推荐流会被折叠，绝不写 40 字超长标题）；
    - **红线 2（必带热搜核心词）**：必须原样包含 **1～2 个正在搜的事件关键词**（推荐公式：`[热搜事件/数字词]：[神评金句/痛点结论]`），确保算法能塞进热点流量池、陌生读者 0.3 秒看懂发生什么事，**严禁只写无事件词的纯金句/纯鸡汤标题**；
    1. **神评暴击型（情绪/转发欲）**：热搜事件词 + 最高赞神评金句（如《41名员工替公司背债5000万：问薪无愧就行了，共情老板都是犯傻》）；
    2. **荒诞反差型（猎奇/点击欲）**：热搜事件词 + 具体数字/结果对撞（如《41名员工替公司背债5000万，银行罚45万：千分之九是利息吗？》）；
    3. **身边代入型（焦虑/共鸣欲）**：热搜事件词 + 落回普通人切身利益（如《小店唯一员工刚交社保就怀孕：老实老板挨了刀，买单的是普通女生》）。
  - **从评论区撕开的正文大纲**（含明确结尾互动钩子）
- **Completion Criterion**: 已通过 `ego-browser` 实翻至少 3 个目标平台评论区并将事实与一手原话落盘至 `素材与评论库.md`；用户明确选定标题与切口方向后，才进入 Step 3 起草正文。

### Step 3: `shuorenhua` 成稿 + 独立毒舌审稿门禁（职责分离！）
- **写前必读**：读取当期 `素材与评论库.md`、`~/.agents/skills/shuorenhua/SKILL.md`、[`references/shuorenhua-profile.md`](references/shuorenhua-profile.md) 以及 `/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/编辑偏好与范文库.md`（若 `wewrite` 已积累经验，同时跑 `wewrite learn-edits --summarize`）。
- **写作纪律**：
  - **字数与节奏**：1200～1800 字原创长文，手机竖屏短段排版（每段 1～3 句，读起来毫不费力）。
  - **开头 2 秒入戏**：直接甩评论区最高赞神评、最扎心的现场对话或荒诞数字反差，严禁“202X年X月某公司……”编年史平铺或“近年来/值得注意的是”等 AI 起手式。
  - **拒绝温吞中立与新闻综述水文**：不写“一二三避坑指南”，不搬弄生僻外国哲学家典故，不各打五十大板，只用普通人看得懂的大实话和真实神评把死结捅破。
  - **破「0 留言」强互动结尾**：严禁空泛的“你怎么看？”，必须给出 **A/B 具体站队选择题** 或 **低门槛晒经历问题**；同步在 `标题与摘要.md` 中写好一条**「作者号评论区置顶引导语」**。
- **双道审稿门禁（交稿前必须自跑！）**：
  1. **量化评分**：运行 `wewrite score --verbose 正文.md`，目标 **≥ 80 分**；若低于 80 分或命中 AI 腔/结构告警，必须先修到过线再交付。
  2. **独立毒舌五维审稿**：逐项检查「事实溯源 / 观点锋利度 / 评论区原话密度 / 去 AI 味 / 手机节奏」——只要文章读起来像新闻综述、下一段一眼能猜到，立刻打回重写，绝不拿水文交差。
- **职责分离门禁**：除非用户明确要求“一口气把封面和排版也做了”，**本步只交付 `正文.md` 与 `标题与摘要.md`**，等用户审阅确认“想读下去、定稿了”，再进入 Step 4 生图与 Step 5 排版，避免正文大改造成返工浪费。
- **Completion Criterion**: `正文.md` 与 `标题与摘要.md` 已保存，`wewrite score` ≥ 80 分且通过毒舌审稿与用户定稿确认。

### Step 4: 视觉配图（默认只配 2.35:1 封面；按需触发「完整配图 + 带图副本」）
- **职责分离（借鉴 `wewrite-visual`）**：
  - **模式 A（默认 · 只配封面）**：只生成 `封面建议与提示词.md` + `封面-235x1.jpg`，**不修改原始 `正文.md`**。
  - **模式 B（按需 · 「给这篇完整配图」）**：除封面外，额外在文章 2～3 个核心转折段生成 **16:9 纪实插画 / 视觉隐喻图**（保存为 `配图-01.jpg`、`配图-02.jpg`…，**无文字、无水印**），并输出独立的 **`正文-带图版.md`**（用 `![简短图注](配图-01.jpg)` 插入对应段落）与 **`公众号排版-带图版.html`**，原始纯文字 `正文.md` 保持不动。
- 读取 [`references/brand-and-visuals.md`](references/brand-and-visuals.md) 中的封面规范与外平台提示词模板。
- **必做前置产出**：先在目标单期目录生成 `封面建议与提示词.md`，包含：
  1. **封面视觉策略建议**（冲突核心、人物/道具选择、1:1 居中安全区要点）；
  2. **2 套可直接复制交给外部生图平台（即梦 / 豆包 / Midjourney / GPT Image 等）的完整中文生图指令**（方案 1 为「左右冲突对峙 + 居中大字提问」海报风，方案 2 为「强隐喻静物 / 强情绪特写」杂志风）；
  3. **出图自检 2 条标准**（文字零错字、1:1 居中裁切不切字不切脸）。
- **核心避坑**：严禁复古撕纸拼贴风、严禁无冲突空镜图、严禁文字贴边（1:1 居中安全区严格控制在中央 36%～40% 宽度）。
- 除非用户明确说“只要提示词不用你画”，否则同步调用 `image-generator` 生成 16:9 原图（也可按需用 `wewrite image-gen` 备选），并用 [`scripts/crop_cover_235.py`](scripts/crop_cover_235.py) 裁为精确 **2.35:1（1344×572）**：
  ```bash
  python3 /Users/yangzie/.agents/skills/wechat-jiuan-editorial/scripts/crop_cover_235.py <原图路径> /Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/封面-235x1.jpg --bias 0.65
  ```
- 使用 `read_file` **目视检查全部图片（封面原图、2.35:1 裁切图及所有内文配图）**，确认文字无错字、人物头部/核心道具未被切边、内文配图无乱码杂字。
- **Completion Criterion**: `封面建议与提示词.md` 与 `封面-235x1.jpg`（完整配图模式另含 `配图-0N.jpg` 与 `正文-带图版.md`）均已保存并通过目视验收。

### Step 5: 排版交付与微信草稿箱推送（双通道）
- **通道 A（默认 · 「杨子鳄鱼」深森绿专属一键复制 HTML）**：
  优先使用自研 [`scripts/render_wechat_html.py`](scripts/render_wechat_html.py) 生成 `公众号排版.html`——专为本号定制的**深森绿左竖条小标题 + 浅绿金句引文卡 + 暖灰圆角边框评论区卡片 + `▽` 文末互动暖灰卡**，层次最丰富、无引用框偏上问题，浏览器打开点顶部按钮直接 `Cmd+V` 粘贴到公众号后台：
  ```bash
  python3 /Users/yangzie/.agents/skills/wechat-jiuan-editorial/scripts/render_wechat_html.py /Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/正文.md /Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/公众号排版.html --issue-no <NN>
  ```
  - 如需尝试其他通用风格主题，可按需运行 `wewrite preview -t <theme> --no-open`（18 套主题见 `wewrite themes`）。
- **通道 B（按需 · `wewrite publish` 一键直推微信草稿箱）**：
  仅在用户明确要求“推到草稿箱”且已配置 `~/.wewrite/config.yaml`（微信 `appid` / `secret`）时执行，绝不私自推送：
  ```bash
  wewrite publish /Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/正文.md \
    --cover /Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/<NN>-<中文短题>/封面-235x1.jpg \
    --title "<主标题>" --author "杨子鳄鱼" --digest "<公众号摘要>"
  ```
- **发布节奏红线（血泪教训）**：成长期坚决**单日只发 1 篇原创长文**，**严禁同日重发同题图文/小绿书**（系统会判同号重复给 0 推荐，还会打断原创长文的冷启动观察窗口）；发完第一时间用作者号在留言区发置顶引导。
- **Completion Criterion**: `公众号排版.html` 已生成（若授权推草稿箱，则已返回微信草稿箱成功状态）。

### Step 6: 编辑飞轮沉淀、数据复盘与多平台改写（按需执行）
- **编辑飞轮（越写越像用户）**：
  - 用户对初稿做过修改或指正后，把规律写入 `/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/编辑偏好与范文库.md`，并可执行 `wewrite learn-edits --draft <初稿.md> --final <定稿.md>` 沉淀 diff 经验；
  - 跑出高打开率/高留言的成稿入范文库：`wewrite exemplar 正文.md --category hot-take --source 杨子鳄鱼 --user-authored`。
- **数据回填与复盘**：
  - 配置微信凭据后可跑 `wewrite stats --days 7` 自动拉取，或手动回填至 `/Users/yangzie/Documents/xhs/公众号-杨子鳄鱼/数据复盘.md`，每 3～5 期复盘一次高点击标题与互动钩子。
- **多平台一稿多用**：
  - 若用户需要把当期公众号长文改写为小红书图文或抖音口播脚本，改写后用 `wewrite similarity` 做原创度防同质化校验。

---

## 按需查阅的参考文件

- 去 AI 味规则与 `.shuorenhua.md` 模板：[`references/shuorenhua-profile.md`](references/shuorenhua-profile.md)
- 账号设定、配色与高点击封面提示词规范：[`references/brand-and-visuals.md`](references/brand-and-visuals.md)
- 2.35:1 封面裁切脚本：[`scripts/crop_cover_235.py`](scripts/crop_cover_235.py)
- Markdown → 公众号内联 HTML 渲染脚本：[`scripts/render_wechat_html.py`](scripts/render_wechat_html.py)
