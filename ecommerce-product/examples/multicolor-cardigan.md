# Golden Test GT-003 — Four-Color Cardigan

Purpose: regression test for Multi-Color SKU Intelligence.

Observed variant references: cream, gray, yellow, red. Treat labels as confirmed only when supplied by source data; visual references establish variant appearance.

Expected strategy pattern (calibration, not a fixed template):
- ONE product story
- Cream may anchor Hero/Detail if selected as PRIMARY for evidence quality/story coherence
- Gray can multiplex silhouette + color coverage
- Yellow can multiplex styling + color coverage
- Red can multiplex lifestyle/accent + color coverage
- one trustworthy four-color lineup/comparison can cover all variants
- neckline/button/knit/length evidence should not be repeated four times if structure is shared
- if a color creates unique transparency, pattern, texture, or visibility risk, add color-specific evidence

Regression failures:
- 4 complete Main/Detail sets are produced
- all colors are forced to equal counts
- supporting colors appear only as tiny swatches with no useful visual evidence
- unseen colors are generated from names or recolored from the primary reference
- structural details are redundantly repeated for every color without Information Gain
