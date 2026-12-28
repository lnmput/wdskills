# 固定双人 IP、A8 吉卜力画风锁与 9:16 竖屏 Flow Prompt 模板

## 1. 固定双人 IP（全系列逐字复用，不可随意更改服饰）

在每一个 Google Flow 生成提示词的 `CHARACTERS.` 段落中，严格复用以下英文描述：

```text
CHARACTERS. Two original hand-inked stick figures animated within the painted 2D Studio Ghibli scene. Each has a simple pale ivory circle head finely outlined in near-black ink, two tiny solid black dot eyes, one short expressive black mouth stroke, blank ivory cheeks (no blush, cheek circles, nose, ears, or face shadows), a slender connected single-stroke ink neck, torso, arms and legs with a visible Y-shaped hip, tiny simple hands and narrow dark shoes.
- Elementary School Kid (left): slightly shorter slender stick figure wearing a neat small red neckerchief and a compact mustard-yellow school backpack strapped on the back, leaving the thin black ink torso and limbs clearly visible.
- Doubao AI Tutor personified (right): slightly taller friendly stick figure wearing a small sky-blue beret cap and a compact sky-blue bow tie, leaving the thin black ink torso and limbs clearly visible.
```

> **单人镜头**：如果某个特写镜头只出现其中一位角色，只保留该角色的描述，但保持其头形、五官与服饰锚点完全一致。

---

## 2. A8 吉卜力 9:16 竖屏画风、构图与静音人声锁（预留上方 35% 板书留白区）

> **场景按主题灵活切换**（不再局限于农家小院）：数学/科普户外题用「阳光小院/草地」；语文/作文/英语用「吉卜力阳光书房/窗边课桌」；画画/手抄报用「吉卜力手绘美术角/画室」；生活小问题用「温馨客厅/公园长椅」。无论切换什么场景，**画面上方 35% 必须保持干净留白（蓝天或柔和浅色墙面）供后期放逐行板书**！

```text
ART DIRECTION. Vertical 9:16 full-bleed hand-inked 2D Studio Ghibli gouache animation, [SCENE_SETTING: e.g. sunny painted summer courtyard / cozy sunlit study room with wooden desk / bright art corner with watercolor jars and paper / warm park bench]. Frame the characters in the lower-middle third of the vertical composition so the top 35 percent is clean open space (deep cobalt sky with soft clouds outdoors, or smooth warm buttercream wall indoors) reserved for later blackboard overlays. Warm buttercream surfaces, leafy greens, subtle vermilion accents, cool blue-violet cast shadows. Hand-painted gouache scenery with delicate dry-brush grain, clean near-black ink outlines, flat unshaded ivory stick-figure faces, hard-edged cel shadows on objects. Edge-to-edge vertical picture, strictly NO phones, NO tablets, NO screens, NO speech bubbles, NO text, NO letters, NO numbers, NO watermarks.

AUDIO. Pure subtle environmental ambience and physical sound effects only (gentle breeze, rustling leaves, soft footsteps, pencil scratch, brass whistle). Strictly NO spoken dialogue, NO human voices, NO speech, NO narration, NO English chatter, NO background music.
```

### 为什么必须强调 `top 35 percent is open sky`？
竖屏 9:16（1080×1920）的三段式安全构图：
- **顶部 `y = 60..620`（约 32%）**：纯天空留白 → 后期叠加**逐行手写板书**，绝不遮挡人物脑袋！
- **中部 `y = 620..1500`（约 46%）**：小学生、豆包与融合动画道具（如小鸡小兔、天平、树木、行星等）主表演区。
- **底部 `y = 1520..1700`**：双人对话字幕区（避开小红书/视频号/抖音底部 220px 的文案与按钮遮挡区）。

---

## 3. 场景动作（`SCENE AND ACTION.`）编写规范

每个镜头只讲 **1 个清晰物理动作**，控制在 4–6 秒内演完，杜绝原地发呆或循环：

- **开场求助镜**：小学生抱着作业本跑入画面、抓头皱眉摊手；豆包淡定微笑倾听。
- **踩坑反差镜**：豆包戴上小圆框黑眼镜严肃指点讲解；小学生听懵向后仰倒、双手交叉摆手喊停。
- **教提词镜**：豆包摘下眼镜微笑，依次举起 1、2、3 清晰手势；小学生托腮前倾、频频点头。
- **融合场景镜（按学科替换）**：
  - 数学·鸡兔同笼：豆包吹响金色小口哨，草地上手绘小鸡齐刷刷抬脚坐下，小兔高举前爪用两条后腿站立。
  - 数学·植树问题：小路旁一排手绘小树苗，小学生和豆包一起数树与空隙。
  - 科学·天空为什么蓝：阳光穿过云层棱镜散出蓝色光芒，两人仰头指着天空惊叹。
- **思考与抢答镜**：小学生歪头掰手指思考 → 眼睛发亮、兴奋举手指向前方，豆包微笑鼓掌。
- **击掌收尾镜**：两人开心击掌、转向镜头挥手告别，微风吹动树叶与红领巾。
