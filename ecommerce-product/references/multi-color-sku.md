# Multi-Color SKU Intelligence — Runtime Reference V1.3.1

## Core Principle
Do not create a complete visual story for every color. Create ONE coherent product story in which every commercially meaningful color receives sufficient evidence.

IMPORTANT: ONE product story does NOT mean ONE image.
The story is an ordered set of independent Main Gallery and Detail Page assets/modules.

Structural evidence is shared unless a color changes what the customer needs to verify. Color-specific evidence exists only when it adds purchase information or reduces a color-specific risk.

## Output Asset Model
For a normal fashion SKU:
- Main Gallery: 4–6 independent assets total.
- Detail Page: roughly 7–12 independent modules/assets total.

Multi-color logic changes the allocation of colors across those assets. It does NOT change the detail-page model into one long image.

Never replace D01–Dxx with a single "detail page long image" asset.

## Pipeline
SKU → Variant/Color Parser → Shared Product DNA + Color DNA → Color Significance → Shared Evidence + Color-Specific Evidence → Color Coverage Matrix → Asset Slot Competition → Visual Rhythm → M01–Mxx + D01–Dxx Asset Specifications → Prompt/Production Compilation → Coverage QA

## 1. Variant / Color Parser
For every supplied color variant record:
- canonical label from supplied data
- reference availability
- confidence: CONFIRMED | VISUAL_INFERENCE | UNVERIFIED
- merchandising role candidate
- visual character (inference only unless supplied)
- color-specific risk delta

Never infer an exact variant from a color name alone. Ivory, beige, light beige, greige, gray, red, yellow, etc. require a reliable visual reference before the system may claim or generate color-accuracy evidence.

## 2. Color Roles
Assign roles editorially, not democratically:
- PRIMARY: anchors the product story and usually receives the most shared evidence.
- SUPPORTING: expands styling, silhouette, or visual rhythm while proving the variant.
- ACCENT: provides meaningful contrast or a distinct styling/lifestyle expression.
- RISK_PRIORITY: requires extra evidence because this color introduces a unique purchase risk.

A color may have more than one role. Do not use fixed ratios such as 5:3:2:2.

Primary color selection must be justified by available reference quality, merchandising priority if supplied, evidence visibility, and story coherence. Never invent a "best-selling" or preferred color.

## 3. Shared vs Color-Specific Evidence
SHARED EVIDENCE examples:
- silhouette
- garment length
- neckline construction
- cuff construction
- button placement
- pocket structure
- knit texture when materially equivalent and visually legible
- size / measurement information that truly applies to all variants

COLOR-SPECIFIC EVIDENCE examples:
- actual color appearance
- light-color transparency / coverage
- pattern visibility that changes by ground color
- construction visibility that changes by color
- color-specific styling effect
- color-specific material appearance
- strong color-accuracy risk

Rule: do not repeat shared evidence for every color unless the color materially changes that evidence.

## 4. Color Significance
For each variant evaluate whether color changes:
- product mood / styling role
- structure visibility
- transparency / coverage
- pattern readability
- texture readability
- material appearance
- coordination possibilities
- expectation risk
- color accuracy risk
- commercial priority explicitly supplied by user/business data

Use HIGH / MEDIUM / LOW / NOT_RELEVANT. Higher significance can earn more visual coverage, but only when it creates useful information.

## 5. Color × Evidence Multiplexing
Prefer assets that solve two jobs at once.
Examples:
- Gray + silhouette evidence
- Yellow + styling evidence
- Red + lifestyle evidence
- Cream + neckline detail

Do not spend a scarce Main Gallery slot on a pure color repeat when another asset can prove both the variant and a purchase question.

This multiplexing also applies to DETAIL assets: a D module may cover a supporting color while proving a new fit, styling, construction, or lifestyle question.

## 6. Color Coverage Matrix
Before final asset selection, create a matrix with assets/evidence as rows and color variants as columns.
Check:
- Horizontal Coverage: are all important product questions answered?
- Vertical Coverage: does every commercially meaningful color have sufficient trustworthy visual evidence?

"Sufficient" does not mean equal image count. It means the customer can understand the color without relying on imagination.

## 7. Main Gallery Rules
For a multi-color SKU, Main Gallery remains normally 4–6 slots TOTAL, not 4–6 per color.
Each slot is an independent asset with ID M01–M06.

Prioritize:
1. primary-color desire / recognition
2. core silhouette / fit evidence
3. high-value supporting color coverage through multiplexed evidence
4. color-specific risk evidence when important
5. color lineup/comparison only if it earns the slot

A lineup asset may be composited from trustworthy real variant references. Do not generate all variants from one source color merely to create a lineup.

## 8. Detail Page Rules
The Detail Page is ONE Purchase Narrative composed of roughly 7–12 INDEPENDENT modules/assets, normally D01–D12.

ONE Purchase Narrative means ONE coherent sequence, NOT one generated image.

Example:
D01 Opening
D02 Silhouette
D03 Neckline / Construction
D04 Fit / Side
D05 Styling
D06 Texture Detail
D07 Supporting-color Lifestyle
D08 Color Lineup
D09 Color Comparison
D10 Size / Measurement

Rotate colors only where doing so adds evidence or improves controlled rhythm.
Do not duplicate the entire narrative per color.
Do not collapse the entire narrative into one long image.

A final long-form product-detail image may only be created later by a Commerce Designer/layout stage using the independent D modules. It never replaces them.

## 9. Color Accuracy Guardrail
Never use one variant as the sole source to hallucinate other variants.
If a variant has only a textual color name and no reliable visual reference:
- status: UNVERIFIED_COLOR
- do not generate Color Accuracy Evidence
- do not present an AI-imagined version as factual
- add the missing reference to DATA REQUIREMENTS

Generated lifestyle imagery for a color requires a trustworthy reference for that color when color fidelity matters.

## 10. Visual Rhythm Integration
Color is a legitimate rhythm dimension, but it must not replace evidence logic.
Use variant rotation to reduce monotony while keeping controlled Visual Worlds.
Avoid both extremes:
- one neutral color repeated through the entire page
- random color switching with no commercial purpose

Adjacent assets may use color change as ONE contrast dimension. They should still satisfy the Visual Rhythm rules for meaningful set-level variation.

Visual rhythm is evaluated across independent M/D assets, not by packing all modules into a single collage or long canvas.

## 11. Asset Specification Additions
For multi-color SKUs add:

```yaml
variant:
  color_id: cream
  color_label: supplied_label
  color_role: PRIMARY | SUPPORTING | ACCENT | RISK_PRIORITY
  reference_status: CONFIRMED | UNVERIFIED_COLOR
  color_specific_objective: "..."
  shared_evidence: true | false
  risk_delta:
    - ...

color_fidelity:
  source_reference_required: true
  exact_variant_lock: strict
  cross_variant_inference_allowed: false
```

For a multi-color lineup/comparison asset:

```yaml
variant:
  mode: multi_variant
  included_colors:
    - cream
    - gray
    - yellow
    - red
  source_reference_required_for_each: true
```

## 12. Required Output Block
For every multi-color SKU, Visual Director must output COLOR_STRATEGY before Main Gallery planning:

```yaml
COLOR_STRATEGY:
  variant_count: 4
  primary_color: ...
  supporting_colors: [...]
  accent_colors: [...]
  risk_priority_colors: [...]
  shared_evidence: [...]
  color_specific_evidence: {...}
  color_significance: {...}
  missing_color_references: [...]
  lineup_required: true|false
  comparison_required: true|false
  coverage_status: {...}
```

Then output COLOR_COVERAGE_MATRIX and only afterward finalize:
- M01–Mxx independent Main Gallery assets
- D01–Dxx independent Detail Page modules

## 13. Runtime Guardrail
The following interpretations are FORBIDDEN unless the user explicitly requests a final layout composition:
- "one product story" = one image
- "one purchase narrative" = one image
- "one detail page" = one generated long image
- "multi-color optimization" = reduce all D modules into one canvas

Correct interpretation:
ONE product story = coordinated set of multiple independent assets.

## Final Rule
Image count follows INFORMATION GAIN, not variant count.
One product story. Multiple independent assets. Shared structure evidence. Sufficient color coverage. Extra assets only when a color creates new purchase information or risk.
