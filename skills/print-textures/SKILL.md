---
name: print-textures
description: 为 UI 主视觉、海报、包装和插画选择或实现十种印刷与手绘肌理。适用于按编号或技法生成英文提示词、制作同主体肌理标本卡、比较排线与点画等风格，或将指定质感落实到图片与网页。
---

# 印刷与插画肌理

根据 [Levi 卧云的十张标本卡](https://x.com/Leviwoyun/status/2138116134104699290) 整理。编号与墨色对应原卡，英文技法描述为改写。可离线使用。

## 从需求到画面

1. 保留用户指定的主体、构图、文案、品牌色和交付格式。按编号或名称直接选技法。未指定时按下表用途选一种，简述它如何服务画面。只有在用户希望比较时才展开多个版本。
2. 确定纸色、墨色、光向和笔触尺度。默认暖白纸、单色墨、左上光。表中墨色可替换。先确定亮部、中间调与暗部，再用对应笔触表现体积。让纸色从亮部透出，接触阴影处最密。
3. 将表中英文片段嵌入具体画面描述。按实际任务交付提示词、成图或可运行的实现。用户只要提示词时直接给可复制文本。需要成图时用可用的图像工具，修改已有图时带上原图作为参考。

## 使用本地原图

选定技法后，先用图片查看工具打开下表中对应的原图，路径相对于本文件。多款对照时逐张查看所选编号。观察梨的亮部、暗部、投影边缘和底部五档样本，提取笔触方向、疏密与纸纹。若生图工具支持参考图，将对应文件作为风格参考，用户提供的主体图负责形状和构图。普通插画或 UI 只借鉴肌理，避免带入梨、卡片文字、编号和署名。若无法读图，说明限制并使用表中描述。

## 技法索引

|编号与技法|参考墨色|适用方向|英文笔触描述|
|---|---|---|---|
|[01 交叉排线 Cross-Hatching](references/01-cross-hatching.jpg)|#1F3448|书籍扉页、设计工作室|Lay fine parallel pen strokes along the form. Cross them at a second angle in shadow and leave clean gaps in the light.|
|[02 矿石粉笔 Chalk Pastel](references/02-chalk-pastel.jpg)|#264396|绘本、手作海报|Drag the broad side of dusty chalk over toothy paper. Let raised fibers catch pigment while tiny white pits remain visible.|
|[03 针管点画 Stippling](references/03-stippling.jpg)|#1E1F22|自然图鉴、精细包装|Model volume with individually placed round ink dots of similar size. Vary their spacing irregularly, without outlines or a grid.|
|[04 木刻版画 Woodcut](references/04-woodcut.jpg)|#B83424|文化海报、封面|Start with a solid ink silhouette. Cut tapered slivers of paper white into it with emphatic curved gouges.|
|[05 孔版网点 Risograph Halftone](references/05-risograph-halftone.jpg)|#E34F43|独立刊物、活动主视觉|Keep a diagonal lattice at fixed pitch. Enlarge ink dots toward the shadows until they nearly join, with slight ink bleed.|
|[06 木炭擦绘 Charcoal Smudge](references/06-charcoal-smudge.jpg)|#242220|展讯、情绪叙事|Rub charcoal dust into soft smoky masses, lift highlights with an eraser and retain a sharp dark contact edge.|
|[07 枯笔焦墨 Dry Brush Sumi](references/07-dry-brush-sumi.jpg)|#1C2422|茶饮、人文专题|Sweep a nearly dry ink brush in a few decisive arcs. Let separated bristles trail long white channels through each stroke.|
|[08 石版蜡笔 Lithograph Crayon](references/08-lithograph-crayon.jpg)|#1A4A6E|杂志、唱片封套|Build soft continuous midtones with greasy crayon on finely pitted stone. Keep mottled grain inside the ink and gently feather the edges.|
|[09 铜版蚀刻 Copper Etching](references/09-copper-etching.jpg)|#6E3F24|酒标、博物馆导览|Wrap slender etched curves around the changing surface. Tighten their spacing in recesses and taper each end delicately.|
|[10 油画棒刮绘 Oil Pastel](references/10-oil-pastel.jpg)|#1F5E43|餐饮品牌、生活插画|Press overlapping slabs of waxy pigment into paper. Scrape back short highlights and leave thick crumbs along broken edges.|

## 按交付方式处理

- **提示词或成图**。依次写明画幅与用途、主体和位置、光影、技法、纸墨与留白。把笔触落实到主体的具体部位。示例为 03 号咖啡包装插画。

  > Vertical 4:5 coffee label illustration. A single branch with three coffee cherries occupies the lower two thirds. Reserve the top third for lettering. Use #1E1F22 ink on warm ivory paper. Place tiny irregularly spaced dots under each cherry and along the curled leaves. Thin them out toward the upper left, leaving a bare crescent on each fruit. No outlines, regular screen or printed text.

- **网页或 UI**。把肌理限制在插画、分隔带或背景局部。保留可读的独立文字层和控件。代码绘制时用主体遮罩裁切，按局部明暗控制线距、点距或墨块覆盖率。随机点固定种子，检查缩放后网点是否出现摩尔纹。
- **标本卡或对照组**。沿用指定主体，缺省用一颗带短梗的梨。锁定轮廓、尺度、机位、光向和投影位置，优先复用同一张轮廓参考。纯技法比较时统一墨色，按原卡展示时采用各自色值。单卡默认竖版 4:5，左上中英文技法名，右上编号，中部静物，下方列气质、用途、关键动作、英文短句与色值。底部展示 10%、30%、50%、70%、90% 五档由疏到密的笔触样本。百分比表示相对覆盖程度，改变笔触本身，避免只调图层透明度。用排版工具叠加准确文字与编号。

## 验收

在目标尺寸查看亮部与暗部，确认仍能辨认笔触。放大中间调检查易混技法。01 有交叠线网，09 的线随曲面转向。03 的散点靠疏密变化，05 的规则点阵靠点径变化。02 有干粉纸孔，08 的中间调连贯，10 有厚蜡断边。若只剩均匀噪点，回到主体明暗分区调整笔触。
