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

### Word-Count Budget for Listing Body
- **Total length**: **180–280 Chinese characters** (scannable in 10 seconds on one phone screen).
- **Never** write multi-sentence essays or long parenthetical explanations inside bullets.

### Exact Template (`xianyu_listing.txt`)

```text
=== 闲鱼搜索标题（30字内，直接复制） ===
<30字内搜索长尾词标题，例：大九九乘法口算打卡表60天A4打印PDF拆十法小学1-4年级电子资料>

=== 闲鱼商品正文（纯文本、无Emoji，直接复制粘贴） ===
<1句核心定位+适用人群，<= 40字，例：小学1-4年级《大九九·每天只玩一格》60天口算打卡表，共15页高清PDF，每天2分钟轻松练出数感。>

【核心亮点】
1. <亮点1：<= 22字，例：拆十法看懂算理，告别死记硬背>
2. <亮点2：<= 22字，例：自带虚线遮挡自测，孩子独立练、解放家长>
3. <亮点3：<= 22字，例：每天仅3-5题配涂星打卡，零抵触坚持60天>

【资料包含】
· 页数周期：<如：共15页，60天完整打卡>
· 文件格式：<如：高清无水印矢量PDF，A4黑白或彩打均清晰>
· 核心内容：<1行简述，如：11x11至19x19分阶拆解 + 涂星进度表 + 遮挡答案>

【发货与说明】
· 拍下后自动发网盘链接，手机和电脑随时下载打印
· 可自行A4打印，反复练习不限次数
· 电子资料具有可复制性，发货后不支持退换，介意慎拍

=== 多规格 SKU 定价建议 ===
1. 体验装（前X页试玩版）：2.9元
2. 完整版（全套XX页高清PDF）：9.9元
3. 全套合集（本套+同系列合集/全年更新）：19.9元

=== 自动发货回复话术（直接复制配置） ===
感谢下单！您购买的《<产品名>》高清无水印A4打印PDF已备好：

提取链接：【此处填网盘链接】
提取码：【此处填提取码】

打印建议：直接选A4纸“实际大小”或“适应页面”黑白/彩色打印均可。如链接失效或下载遇到问题，随时留言，看到立刻为您补发。
```

---

## 2. Xiaohongshu Post Copy (`output/<slug>/post_copy.md`)

**Platform & Anti-Throttle Rules (CRITICAL)**:
- **Zero Markdown**: Xiaohongshu does NOT render Markdown. Even though the filename ends in `.md`, the entire file MUST be **100% pure plain text** — **never** write `**加粗**`, `### 标题`, `- 列表`, `` `代码` ``, or `---`.
- **Zero Inducement / Lead-Gen Triggers in Post Body**: Xiaohongshu aggressively throttles accounts (especially new or low-traffic accounts) to `< 50` views if the post body contains `点赞+收藏`, `防走丢`, `评论区扣【xx】`, `扣1领`, `获取方式`, or `高清PDF领取`. **NEVER** put these inside the pasteable post body.
- **Authentic First-Person Voice**: Write like a real person sharing a paper method they personally use (avoid clickbait course-ad phrasing like `1小时抵8小时`). End with a genuine open-ended question to spark organic comments.
- **Emoji allowed**: Use light Emoji anchors (`📌`, `1️⃣`–`4️⃣`, `🖨️`, `👇`).
- **Sweet-spot length (240–360 Chinese chars)**: Enough hook + concrete value to earn organic saves, using **4 scannable bullets** (`<= 32` Chinese chars each).

### Wrong vs. Right (Xiaohongshu)
- WRONG: `觉得有用的姐妹记得点赞❤️+收藏⭐防走丢，想要6页高清PDF评论区扣【自律】获取！` (triggers marketing/inducement throttle)
- RIGHT: `拿家里随便一张 A4 纸照着图 4 画一条时间轴就能开始！你平时一天里哪个时段最容易分心？评论区聊聊～` (authentic, sparks real comments)

### Exact Template (`post_copy.md`)

```text
=== 备选标题（均 <= 20字，第一人称活人高点击风，直接复制） ===
1. <第一人称痛点/反差标题1>
2. <第一人称痛点/反差标题2>
3. <第一人称痛点/反差标题3>

=== 小红书笔记正文（240-360字，纯文本 + Emoji，零Markdown，零诱导词，直接复制粘贴） ===
<2-3句真实第一人称痛点场景+情绪共鸣，50-80字>

📌 <1句亲测有效的核心方法引入，<= 35字>
1️⃣ <核心实操亮点1，<= 32字>
2️⃣ <核心实操亮点2，<= 32字>
3️⃣ <核心实操亮点3，<= 32字>
4️⃣ <核心实操亮点4，<= 32字>

🖨️ <2句纸质打印/手写体验，为什么比手机App管用，40-60字>

<1句低门槛行动鼓励 + 开放式互动提问，零诱导词、零PDF口令>

#标签1 #标签2 #标签3 #标签4 #标签5 #标签6

=== 运营配合建议（不要复制进正文） ===
1. 发布时间：<结合赛道给出黄金发布时段，如晚 21:30-22:30 或早 07:45-08:30>
2. 实拍加分项：<建议打印核心页手写实拍替换图1/图2提升活人感>
3. 评论区自然承接：<当读者主动问“求电子版/求模板”时的温和自然回复话术>
```
