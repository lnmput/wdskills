# Asset Specification Runtime Contract — V1.3.1

Use this structure between planning and prompt compilation.

## Critical Asset Rule
ONE Asset Specification = ONE independent production module.

Main Gallery IDs:
M01–M06

Detail Page IDs:
D01–D12

Never use one umbrella Asset Specification to replace several detail modules.
Do not create `D00_detail_page_long`, `DETAIL_PAGE_ALL`, or equivalent as a replacement for D01–Dxx.

A final long-form composition is a separate downstream layout artifact and must consume existing D modules rather than replace them.

```yaml
asset_id: M01

destination: main_gallery | detail_page

asset_type: generated_photo | source_based_image | comparison | lineup | data_module | layout_module

decision_stage: ATTRACT | ORIENT | UNDERSTAND | PROVE | RESOLVE | IMAGINE | DECIDE

role: short_semantic_role
priority: critical | high | medium | low

commercial_objective: "..."
customer_question: "..."

evidence_required:
  - ...

subject:
  focus:
    - ...
  visibility:
    required:
      - ...
    optional:
      - ...
    prohibited_occlusion:
      - ...

view:
  shot_type: full_body | medium | close_up | macro | product_3_4 | top_view | side_profile | n/a
  preferred_angle:
    - ...
  acceptable_angles:
    - ...

behavior:
  preferred:
    - ...
  avoid:
    - ...

environment:
  visual_world: ...
  function: ...
  requirements:
    - ...

visual_rhythm:
  shot_scale: ...
  composition: ...
  light: ...
  palette_family: ...
  color_temperature: ...
  energy: ...
  adjacent_contrast_targets:
    - ...

product_lock:
  shape: strict | flexible
  proportion: strict | flexible
  color: strict | flexible
  pattern: strict_if_present | n/a
  construction: strict | flexible
  transparency: strict_if_relevant | n/a

facts_allowed:
  - ...

claims_forbidden:
  - ...

information_gain: 0-5

generation_notes:
  - ...

qa_targets:
  - product_fidelity
  - evidence_visibility
  - natural_anatomy
  - commercial_credibility
```

Do not skip Asset Specification and jump directly from strategy to prompt.

## Detail Page Module Contract
For each planned detail module D01–Dxx:
- create a separate Asset Specification
- keep its own commercial objective and customer question
- declare its production type
- if generated_photo: compile one independent prompt
- if source_based_image / comparison / lineup / data_module / layout_module: give production/layout instructions instead of inventing an image-generation prompt

A Purchase Narrative is represented by the ORDER of D01–Dxx, not by a single combined Asset Specification.

## V1.3 Multi-Color Extension
When the SKU has multiple colors, every Asset Specification must declare its variant intent.

```yaml
variant:
  mode: single_variant | multi_variant
  color_id: null
  color_label: null
  color_role: PRIMARY | SUPPORTING | ACCENT | RISK_PRIORITY | null
  reference_status: CONFIRMED | UNVERIFIED_COLOR | null
  color_specific_objective: null
  shared_evidence: true
  risk_delta: []

color_fidelity:
  source_reference_required: true
  exact_variant_lock: strict
  cross_variant_inference_allowed: false
```

For `multi_variant`, replace single color fields with `included_colors` and require a trustworthy reference for each included color.

## Optional Final Composition Contract
Only when the user explicitly asks for a final long-form detail page, create a separate downstream composition specification AFTER D modules exist:

```yaml
composition_id: FINAL_DETAIL_COMPOSITION
source_assets:
  - D01
  - D02
  - D03
  - D04
  - D05
  - D06
  - D07
  - D08
layout_stage: commerce_designer
replaces_source_assets: false
```

This composition is not a substitute for independent D assets.

## V1.4 Copy fields — REQUIRED

Every asset must separate internal intent from visible copy:

```yaml
asset_intent:
  internal_label: "Relaxed Silhouette Evidence"

customer_facing_copy:
  required: false
  type: NONE
  content: []
  reason: visual_evidence_is_self_explanatory
```

Allowed types: NONE, FACTUAL_LABEL, MICRO_CAPTION, SELLING_COPY, DATA, NAVIGATION.

`internal_label`, `role`, `customer_question`, `evidence_required`, `commercial_objective`, `information_gain`, and director notes are planning metadata and MUST NOT be rendered as text unless separately approved in `customer_facing_copy`.

## V1.5 Frame Composition Extension — REQUIRED FOR MULTI-FRAME D MODULES

Default `frame_count` is 1. If `frame_count > 1`, the asset specification MUST include a `frame_group` block and follow `references/frame-composition.md`.

```yaml
frame_count: 2

frame_group:
  relationship: DETAIL_TO_CONTEXT
  hierarchy:
    primary_frame: A
    secondary_frame: B
    primary_weight: 0.65
  transition:
    type: ZOOM_OUT
    seam_strategy: SOFT_TRANSITION
    continuity_strength: strong
  shared_visual_state:
    model_identity: same
    product_variant: same
    garment_state: same
    styling: same
    environment: same_or_continuous
    camera_axis: compatible
    light_direction: same
    color_temperature: same
  continuity_anchors:
    - zipper_line
    - hand_direction
  frames:
    A:
      role: closure_detail
      evidence:
        - zipper
        - snap_position
      exit_direction: downward
      crop_boundary_intent: zipper_exits_bottom_center
    B:
      role: wearing_context
      evidence:
        - closure_relationship_to_upper_body
      entry_direction: from_top
      must_continue:
        - zipper_line
        - garment_state
```

Rules:
- Every child frame must add distinct Information Gain.
- `DECORATIVE_DUPLICATION` is forbidden.
- Multi-frame modules must define visual hierarchy; do not default to equal 50/50 weighting.
- Transition/seam is part of the art direction, not an afterthought in layout.
- A frame group is still ONE D module. Child frames do not become extra D IDs unless they answer separate purchase questions and deserve independent modules.
