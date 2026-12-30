# Dual-Platform Copywriting Templates (Zero-Markdown Plain Text)

Both **Xianyu (闲鱼)** and **Xiaohongshu (小红书)** render listing/post bodies as **pure plain text**. Any Markdown syntax (`#`, `##`, `###`, `**`, `*`, `` ` ``, `---`, `>`, `- `) appears as raw broken symbols on mobile and desktop.

## Hard Formatting Rules (Apply to All Pasteable Copy)
1. **Zero Markdown symbols** inside any text block meant to be copied into Xianyu or Xiaohongshu (`#`, `**`, `*`, `` ` ``, `---`, `>`, `- `).
2. **Zero Emoji in Xianyu**: Xianyu product descriptions do NOT allow emojis (no `✅`, `▪️`, `🔥`, `✨`, etc.). Use clean Chinese/ASCII plain-text anchors only: `【...】`, `1.` `2.` `3.`, and `·`. (Xiaohongshu allows light emoji use.)
3. **Short lines for mobile readability**: Keep every bullet point to **1 short sentence (`<= 25` Chinese chars)** so it does not wrap into a dense paragraph on phone screens.
4. **Spacing**: Exactly 1 blank line between sections; no horizontal rules (`---`).

---

## 1. Xianyu Listing File (`output/<slug>/xianyu_listing.txt`)

Save Xianyu copy as a **`.txt` file** (not `.md`) so users can copy directly into Xianyu without accidentally grabbing Markdown syntax. **Strictly zero Markdown AND zero Emoji.**

### Xianyu Search & Conversion Rules (CRITICAL)
1. **Line 1 of Description = Listing Title**: Xianyu has NO separate title field — it displays the first 22–30 characters of the description as the card title and weights search keywords from Line 1. **ALWAYS** place the `<= 30`-char SEO keyword title directly on Line 1 of the pasteable description.
   - **Ban zero-search prefixes & symbols**: NEVER start with `上班族、考研党专用的…`, `小学1-4年级《自创书名》…`, `《》`, or `、`.
   - **Front-load buyer search terms**: Start immediately with high-volume nouns + format tags (e.g., `每日计划表pdf电子版可打印 A4自律复盘模板考研学习日程打卡表`, `大九九乘法口诀表19x19口算练习题pdf电子版 小学1-4年级速算可打印`).
2. **Human Sharing Tone (Anti-Ad)**: Start Paragraph 2 as an authentic creator sharing a sheet they made (`自己整理排版的……黑白打印很省墨`), NOT a stiff corporate sales pitch.
3. **Avoid Virtual-Automation Triggers**: Do NOT write `24H自动秒发` or `拍下秒发网盘` in the public description; write `电子资料不发快递，拍下后发下载链接，手机电脑随时保存打印`.
4. **Competitive Pricing & Free Shipping**: Always remind the user to enable **包邮** and use a **¥1.99 low-price trial SKU** (1–2 core pages) so the search card shows `¥1.99`, paired with **¥3.99–¥4.99** full single set and **¥9.90–¥14.90** multi-pack bundle.

### Exact Template (`xianyu_listing.txt`)

```text
=== 闲鱼宝贝描述（直接全选复制粘贴，第一行即为闲鱼搜索标题） ===
<30字内高搜索词标题，无书名号无废话前缀，例：每日计划表pdf电子版可打印 A4自律复盘模板考研学习日程打卡表>

自己整理排版的<产品简名>，一共<X>页高清A4电子版PDF，极简线框设计，家用黑白打印机打出来非常清晰省墨，也支持导入iPad手写。

<2句口语化痛点与使用场景说明，不用营销腔，说明为什么好用、适合谁>

【<X>页完整目录】
P1 <页名>：<1句简短说明>
P2 <页名>（可反复多印）：<1句简短说明>
P3 <页名>：<1句简短说明>
...

【格式与发货说明】
格式：标准A4高清无水印矢量PDF，支持黑白打印、彩打及iPad GoodNotes/Notability导入
发货：电子资料不发快递，拍下后发下载链接，手机电脑随时保存打印
售后：电子资料可复制，发出后不支持无理由退换，介意请勿拍

=== 备选标题行（可按测试效果替换第一行，均30字内） ===
<备选30字内高搜索词标题>

=== 多规格 SKU 定价建议（必须勾选包邮，用低价规格拉高搜索点击率） ===
1. 尝鲜单页/双页（核心执行页+示范页）：1.99元
2. 完整实战版（全套X页高清无水印A4 PDF）：3.99元
3. 系列合集包（本套+同系列全套共XX页）：9.90元

=== 发货自动回复话术（直接复制配置） ===
感谢支持，您拍下的《<产品名>》A4高清无水印PDF已备好：

下载链接：【此处填链接】
提取码：【此处填提取码】

使用建议：直接选A4纸“实际大小”黑白或彩色打印均可，推荐把核心执行页单独多印15到30张放桌面使用。如果链接失效或打不开，随时留言我第一时间补发。
```

---

## 2. Xiaohongshu Post Copy (`output/<slug>/post_copy.md`)

**Platform, Anti-Throttle & Anti-AI-Tone Rules (CRITICAL)**:
- **Zero Markdown**: Xiaohongshu does NOT render Markdown. Even though the filename ends in `.md`, the entire file MUST be **100% pure plain text** — **never** write `**加粗**`, `### 标题`, `- 列表`, `` `代码` ``, or `---`.
- **Zero Inducement / Lead-Gen Triggers in Post Body**: Xiaohongshu throttles accounts if the post body contains `点赞+收藏`, `防走丢`, `评论区扣【xx】`, `扣1领`, `获取方式`, or `高清PDF领取`. **NEVER** put these inside the pasteable post body.
- **Zero AI-Tone / Anti-Report-Style Writing (aligned with `lieflat-less-ai-tone`)**:
  - **NO numbered report lists**: Avoid `📌` + `1️⃣2️⃣3️⃣4️⃣` + `小标题：说明` bullet walls; write in **4–5 short, natural conversational paragraphs** as if chatting with a friend at your desk.
  - **NO AI buzzwords or abstract jargon**: Ban `闭环`, `赋能`, `抓手`, `伪需求`, `物理隔离`, `最大干扰源`, `情绪自责`, `底层逻辑`, `颗粒度`. Replace with concrete daily details (`把效率App卸了`, `手机塞抽屉里`, `想起要拿快递`).
  - **NO symmetric AI aphorisms or cliché closings**: Ban `不是……而是……`, `等于把同一天重复活了365遍`, and generic `你平时……最难坚持的原因是什么？评论区聊聊～`. End with a casual, specific everyday question (`大家平时用纸质计划多一点，还是习惯用手机记？`).
- **Sweet-spot length**:
  - Track A: **240–360 Chinese chars** (short breathable paragraphs).
  - Track B（「豌豆爸爸」专项一页纸）: **100–180 Chinese chars** (3 ultra-crisp short paragraphs: 1-sentence real homework pain point → 1-sentence what's inside the 6 pages → 1-sentence note that the 2-page sample PDF is attached below + casual question). Because all teaching value is already on the 5 visual slides and native PDF, short captions read much more naturally and avoid AI fluff.
- **Mandatory Dual Anti-AI-Tone Pass (`shuorenhua` + `lieflat-less-ai-tone`)**:
  1. First check [`references/shuorenhua.md`](shuorenhua.md) (symlinked at `/Users/yangzie/Documents/xhs/.shuorenhua.md`) (`## 不动` / `## 必改` / `## 语感样本`) and apply `shuorenhua` rules: cut empty warmups, outdated year tags (`2024新教材`), exaggeration (`干货满满`/`全网最全`/`省妈省爸`), artificial human-like fillers (`说白了`/`老实说`), repetitive `陪娃……后来……` openings, and unnaturally formal punctuation (inline parentheses/curly quotes).
  2. Then run `python3 /Users/yangzie/.agents/skills/lieflat-less-ai-tone/scripts/detect.py <post_copy.md>` automatically, fix any flagged A/B-level hits, and re-verify before delivering.

### Wrong vs. Right (Xiaohongshu)
- WRONG (AI Report + Inducement): `📌 一页纸的4个核心闭环：1️⃣ 砍掉80%伪需求 2️⃣ 物理隔离干扰源... 想要高清PDF评论区扣【复盘】！`
- RIGHT (Natural Human Voice): `以前早上总喜欢在备忘录写十几条待办，晚上看着没划完的一长串，心烦得直接躺床上刷手机。后来干脆把效率 App 全卸了，每晚睡前拿一张 A4 纸……大家平时用纸质计划多一点，还是习惯用手机记？`

### Exact Template (`post_copy.md`)

```text
=== 备选标题（均 <= 20字，覆盖 3 种点击打法，直接复制） ===
1. 【搜索精准型】<前置年级/核心搜索词 + 痛点或方法>
2. 【反差降门槛型】<身份反差词（零基础/第一次）+ 极简动作（1句话/照着念/10分钟）+ 成果>
3. 【抄作业结果型】<直接可拿走的具体动作或避坑结果>

=== 小红书笔记正文（去AI味真人口语版，零Markdown，零诱导词，直接复制粘贴） ===
<第1段：2句真实生活痛点场景，不用抽象词，50-70字>

<第2段：1-2句自然切入具体做法或一页纸带来的改变，40-60字>

<第3段：用大白话聊最顺手的实操细节，不用1️⃣2️⃣3️⃣汇报体，Track B 控制总字数在 100-200 字内>

<尾句：1句带出整套页数（Track B 明确写含独立参考答案或打卡表）+ 1句随口问的日常小问题，零诱导词>

#标签1 #标签2 #标签3 #标签4 #标签5

=== 评论区置顶文案（发完笔记立刻置顶，零违规拉互动与涨粉预期） ===
<2-3句真人感置顶：① 说明完整4页包含哪些内容（如独立参考答案/打卡表）；② 给出明确的持续更新预期（如这周持续更新小学1-3年级期末易错一页纸和AI辅导指令）；③ 顺手征集下一期选题（评论区留年级和最头疼的题型，优先整理）。绝不写扣1领、私信领或站外引流词>

=== 运营配合建议（不要复制进正文） ===
1. 发布时间：<结合赛道给出黄金发布时段，如 Track B 家长陪学高峰：下午 15:30-16:30 或 晚 19:30-20:30>
2. 原生文件附件（Track B 必做）：发笔记时直接点击小红书「添加文件」，上传同目录下的 `<真实中文产品名>_试看版.pdf`（2页免费试看），用真实下载量拉升自然推荐权重，无需在正文写任何引导领取词
3. 评论区防截流与自然承接：及时删除评论区跟评发外部口令的第三方广告机器人；发完立刻贴上上面的置顶文案，滚起评论区互动与涨粉预期
```

### Track B（「豌豆爸爸」专项一页纸）Title & Voice Benchmark
- **3-Angle CTR Title Formula (`吸引力 = 成果感 ÷ 获得门槛`, 14–20 Chinese chars)**:
  - **搜索精准型**: `一年级看图列式专项练习｜带画图示范` / `二年级数学厘米和米｜期末易错一页纸`
  - **反差降门槛型**: `理科零基础家长，用豆包1句话把错题讲透了` / `第一次用AI辅导作业，居然10分钟不吼娃`
  - **抄作业结果型**: `别再手抄错题本了！AI直接抄这4句就够` / `期末别瞎刷卷子！这4页把易错点全理清了`
- **Voice**: Warm, calm, practical dad (`豌豆爸爸`) sharing a concrete study-desk moment with his kid — zero lecturing, zero anxiety selling, zero AI report bullets.
