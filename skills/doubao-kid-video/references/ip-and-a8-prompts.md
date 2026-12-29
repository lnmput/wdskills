# 4 大默认风格、固定双人 IP 定妆图与 9:16 竖屏 Flow Prompt 模板

## 1. 固定双人 IP 视觉锚点（忠实还原官方豆包形象）

- **豆包老师（具化为人物 · 参考官方头像 `assets/characters/doubao-avatar-source.png`）**：
  - **全场唯一高辨识度红色视觉焦点**：标志性**偏分齐肩深棕色波波头短发**（一侧顺垂齐下巴、另一侧别在耳后）+ **鲜红色针织围巾** + **深灰/黑色上衣**。无论切到哪一种画风，观众 0.1 秒就能认出“这就是豆包”！
- **小学生（小豆丁）**：
  - 略矮一点的活泼火柴人，头顶两根翘呆毛，搭配**天蓝色小领巾 + 姜黄色小书包**（古风版为浅蓝书童服 + 竹书篓，史前版为豹纹兽皮 + 蓝布领结 + 草编小包），与豆包的红围巾形成清爽色彩对比。

---

## 2. 4 套默认风格、2K 官方角色定妆图与透明底 PNG 素材

每套风格均已按官方仓库规范（无腮红、无耳朵、无肉色、纯平无场景底）内置两套可用资产：
- **给 Google Flow 挂参考图用（纯底 2K 防串景）**：`assets/characters/<style>.jpg`（总览见 `assets/characters/all-4-styles-preview.jpg`）
- **给封面 / 剪映 / 板书叠层用（透明底 PNG，含双人版与单人版）**：`assets/characters/transparent/<style>.png`、`<style>-kid.png`、`<style>-doubao.png`（棋盘格验收见 `assets/characters/transparent/all-4-transparent-qa.png`，生成脚本见 `scripts/make-transparent-cutouts.py`）

| 风格代号 | 风格名称 | Flow 2K 纯底定妆图 | 透明底 PNG（双人/单人） | 9:16 明亮主舞台白板场景图（0 积分可复用） | 最适合的选题类型 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`A8`（默认）** | **清亮现代动漫风（Bright Anime）** | `assets/characters/a8-ghibli.jpg` | `transparent/a8-ghibli*.png` | `assets/scenes/a8-whiteboard-bright.jpg` | 通用首选：数学思维、自然科普、户外与奇思妙想（纯细线骨架） |
| **`A4`** | **治愈故事风（Cozy Storytelling）** | `assets/characters/a4-cozy.jpg` | `transparent/a4-cozy*.png` | `assets/scenes/a4-cozy-whiteboard.jpg` | 语文作文、看图写话、英语日常、画画/手抄报、家庭习惯（瘦长纯白身） |
| **`A5`** | **历史卡通风（Historical Cartoon）** | `assets/characters/a5-historical.jpg` | `transparent/a5-historical*.png` | `assets/scenes/a5-historical-whiteboard.jpg` | 古诗背诵、成语典故、历史常识、古典数学（如《孙子算经》鸡兔同笼） |
| **`A3`** | **史前搞笑风（Prehistoric Comedy）** | `assets/characters/a3-prehistoric.jpg` | `transparent/a3-prehistoric*.png` | `assets/scenes/a3-prehistoric-whiteboard.jpg` | 搞笑科普、数学/科学起源、反差吐槽、脑洞十万个为什么 |

> **全系明亮配色与同舞台衔接铁律**：
> - 4 套明亮主舞台总览见 `assets/scenes/all-4-bright-scenes-preview.jpg`（统一 ~20% 顶部留白 + 四边完整居中洁白大展板 + 高饱和晴朗日光配色，**严禁土黄色、暗沉怀旧滤镜、发灰发闷色调**）。
> - 同一期视频的第 1/2/3/5 幕 Flow 镜头默认锁定在**同一明亮主舞台空间的多机位切换**，脑洞/户外画面作为“脑内小剧场”切入再切回主舞台，彻底杜绝场景跳戏。

---

## 3. 各风格 Google Flow 9:16 Prompt 模板（统一预留上方 35% 板书留白 + 严格禁人声）

> **9:16 竖屏三段式安全构图（全风格通用）**：
> - **顶部 `y = 60..620`（上方 35%）**：干净蓝天或浅色纯净墙面留白 → 后期叠加**逐行手写板书**，绝不压人物头脸；
> - **中部 `y = 620..1500`（中间 45%）**：双人表演 + 融合动画场景/道具；
> - **底部 `y = 1520..1700`**：双人字幕安全区（避开小红书/视频号/抖音底部按钮）。

### 风格 `A8` · 吉卜力水粉风（挂载 `assets/characters/a8-ghibli.jpg`）
```text
CHARACTERS. Match the exact two hand-inked cel stick figures from the attached reference sheet: Left (Elementary School Kid) with plain pale ivory round head (no blush, no ears), two tiny curved hair tufts, sky-blue neckerchief, mustard-yellow backpack, single-stroke thin black ink stick body and Y-shaped hips; Right (Doubao AI Tutor) with plain pale ivory round head (no blush, no ears), asymmetrical side-parted chin-length dark brown bob haircut, bright red chunky knit scarf at her neck, single-stroke thin black ink stick body and Y-shaped hips.

ART DIRECTION. Vertical 9:16 full-bleed hand-inked 2D Studio Ghibli gouache animation, [SCENE_SETTING]. Frame both characters in the lower-middle third so the top 35 percent is clean open space (cobalt sky with soft clouds or smooth warm buttercream wall) for later blackboard overlays. Delicate dry-brush gouache grain, hard-edged cel shadows, flat unshaded ivory faces. Edge-to-edge vertical picture, strictly NO phones, NO screens, NO speech bubbles, NO text, NO letters, NO numbers, NO watermarks.

AUDIO. Pure subtle environmental ambience and physical sound effects only. Strictly NO spoken dialogue, NO human voices, NO speech, NO narration, NO English chatter, NO background music.
```

### 风格 `A4` · 治愈故事风（挂载 `assets/characters/a4-cozy.jpg`）
```text
CHARACTERS. Match the exact two minimalist white-headed cartoon characters from the attached reference sheet: pure white circular heads (no blush, no ears), slim closed tapered solid-white torsos, dark single-line stick limbs and small dark rounded mitten hands. Left (Cozy Elementary Kid) with two neat hair tufts, sky-blue neckerchief, mustard-yellow backpack; Right (Cozy Doubao AI Tutor) with asymmetrical side-parted dark brown bob haircut and bright red knit scarf over her slim white torso.

ART DIRECTION. Vertical 9:16 full-bleed warm 2D Cozy Storytelling cartoon animation, [SCENE_SETTING: e.g. sunlit study room / cozy art desk / warm park bench] with soft dappled leaf shadows and pastel daylight. Keep characters in the lower-middle third so the top 35 percent is clean uncluttered sage-cream wall or soft sky for blackboard overlays. Strictly NO phones, NO screens, NO speech bubbles, NO text, NO letters, NO numbers, NO watermarks.

AUDIO. Pure subtle environmental ambience and physical sound effects only. Strictly NO spoken dialogue, NO human voices, NO speech, NO English chatter, NO background music.
```

### 风格 `A5` · 历史卡通风（挂载 `assets/characters/a5-historical.jpg`）
```text
CHARACTERS. Match the exact two cel-shaded historical cartoon stick figures from the attached reference sheet: Left (Ancient Chinese Little Student) with two small hair buns, cream-and-sky-blue tunic, woven bamboo book-basket on back; Right (Ancient Chinese Doubao Tutor) with asymmetrical side-parted dark brown bob haircut, bright red scarf over dark charcoal traditional scholar robe, holding a rolled scroll.

ART DIRECTION. Vertical 9:16 full-bleed crisp cel-shaded 2D Historical Cartoon animation, [SCENE_SETTING: e.g. sunlit ancient Chinese wooden courtyard / traditional academy / riverside pavilion]. Frame characters in the lower-middle third so the top 35 percent is clean uncluttered plaster wall or soft sky for blackboard overlays. Crisp black ink outlines, cel-shaded period details. Strictly NO phones, NO screens, NO speech bubbles, NO text, NO letters, NO numbers, NO watermarks.

AUDIO. Pure subtle environmental ambience and physical sound effects only. Strictly NO spoken dialogue, NO human voices, NO speech, NO English chatter, NO background music.
```

### 风格 `A3` · 史前洞穴搞笑风（挂载 `assets/characters/a3-prehistoric.jpg`）
```text
CHARACTERS. Match the exact two sketchy hand-drawn prehistoric stick figures from the attached reference sheet: Left (Prehistoric Kid) with messy spiky hair tufts, spotted brown-orange leopard hide tunic, sky-blue cloth tie, woven straw pouch; Right (Prehistoric Doubao Tutor) with asymmetrical side-parted dark brown bob haircut, bright red cloth scarf over dark charcoal primitive tunic, black stick limbs.

ART DIRECTION. Vertical 9:16 full-bleed A3 Prehistoric Cave hand-drawn comedy cartoon animation, [SCENE_SETTING: e.g. warm earthy ochre stone cave / sunny prehistoric meadow]. Frame characters in the lower-middle third so the top 35 percent is clean uncluttered ochre cave wall or warm sky for blackboard overlays. Rough sketchy black ink outlines, funny expressive faces. Strictly NO phones, NO screens, NO speech bubbles, NO text, NO letters, NO numbers, NO watermarks.

AUDIO. Pure subtle environmental ambience and physical sound effects only. Strictly NO spoken dialogue, NO human voices, NO speech, NO English chatter, NO background music.
```
