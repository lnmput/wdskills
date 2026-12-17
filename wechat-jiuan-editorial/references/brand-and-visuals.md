# 「旧案旁白」品牌与视觉规范

## 1. 账号基础设定

- **主推名称**：`旧案旁白`（备选：`荒诞档案室`、`人间离谱史`、`骗局标本`、`翻旧账的人`）
- **定位**：真实大骗局 / 历史荒诞奇案 + 克制冷静的纪录片讲故事感
- **简介模板**：
  - 冷静档案风：`专写历史上真实发生过的荒诞奇案与惊天骗局。有史料可查，不编造、不煽情，定期翻开几份旧档案。`
  - 极简版：`现实比编的离谱。只讲有据可查的真实骗局与历史奇案。`

## 2. 色彩与排版系统

| 用途 | 色值 | 说明 |
| --- | --- | --- |
| 品牌深底 | `#141A21` / `#121D1B` | 头像背景、封面暗部主调 |
| 暖纸米白 | `#EFE7D6` / `#F2EAD9` | 印章反白字、封面雾气与旧纸高光 |
| 印章朱砂红 | `#B23426` | 唯一强调色：头像印章、正文开头圆点、小标题左竖线、文末落款 |
| 正文炭灰 | `#2C2C2C` | 公众号正文文字色（`15px`，行距 `1.85`，字距 `0.6px`，段间距 `18px`） |
| 重点深黑 | `#1A1A1A` | 仅用于 `<h2>` 与全文 4～6 处关键加粗 |
| 辅助浅灰 | `#8A8A8A` | 档案编号、文末落款副文案 |

## 3. 头像制作规范（微信圆形/方形双兼容）

- **风格**：深墨绿/炭黑棉纸纹理底 + 居中复古金石朱砂方印，印内仅放 2 个暖米白隶书/印篆大字（如「旧案」）。
- **关键比例**：方印宽度占整张 1:1 画布宽度的 **62%～64%**（约 63% 最佳）。
  - 原因：正方形内接于圆形的理论极限为 `70.7%`；设为 `63%` 既保证微信聊天列表小图里印章足够大，又保留深墨外圈托底，避免方印四角被裁切或失去「印章感」。

## 4. 公众号 2.35:1 封面图提示词模板

调用 `image-generator` 时按以下结构填写（先出 16:9，再用 `scripts/crop_cover_235.py` 裁为精确 2.35:1）：

```text
Generate a wide cinematic 16:9 vintage editorial illustration for a WeChat Official Account cover about [具体历史奇案/年代/地点].

Visual style & mood:
- Moody mid-century documentary poster / refined vintage lithograph editorial illustration style (like The New Yorker or a prestige crime documentary title card). Calm, intriguing, sophisticated—NOT cartoonish, NOT sensationalist.
- Color palette matching the account brand: deep charcoal-navy sky (#141A21), warm aged parchment cream fog and paper grain (#EDE4D2), muted warm brass highlights, and a single subtle vintage vermilion-red accent (#B23426) on one small focal prop (e.g. a wax seal, red stamp, or document tab).
- Scene & composition: keep the core focal subject horizontally centered-balanced and vertically within the middle 75% band so both a 2.35:1 wide crop and a 1:1 center share crop work cleanly.
  - Background: [标志性历史建筑或时代场景].
  - Foreground/Midground: [关键人物背影/侧影与核心道具].
- STRICT requirements: NO text, NO letters, NO Chinese characters, NO numbers, NO watermarks anywhere in the image.
```
