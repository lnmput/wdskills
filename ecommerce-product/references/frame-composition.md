# Frame Continuity & Composition Intelligence — V1.5 Runtime Reference

## Core Principle
A multi-frame module is ONE composition, not multiple independent pictures pasted together.
Every additional frame must earn its place through new purchase evidence AND must participate in a deliberate visual transition.

## 1. Frame Necessity Gate
Before assigning more than one frame to any D module, ask:
1. Can one strong frame prove the required evidence clearly?
2. What exact information would be lost if Frame B were removed?
3. Does Frame B complement, compare, sequence, or contextualize Frame A?

Default: `frame_count: 1`.
Use 2 or 3 frames only when the extra frame adds material Information Gain. Never add frames merely to fill space, make a collage, or make a module look richer.

## 2. Allowed Frame Relationships
Use one primary relationship:
- DETAIL_TO_CONTEXT — macro/detail then wider context, or reverse.
- COMPLEMENT — two different views answer different parts of one question.
- COMPARE — front/side, open/closed, color A/color B, etc.
- CONTINUOUS_ACTION — one action continues across frames.
- ZOOM_IN — wider frame resolves into a detail.
- ZOOM_OUT — detail resolves into the overall garment/context.
- SEQUENCE — ordered states such as open → closed or static → movement.
- VARIANT_COMPARE — only when variant comparison itself is useful evidence.
- INTENTIONAL_CONTRAST — a deliberate visual break with a commercial reason.

Forbidden relationship:
- DECORATIVE_DUPLICATION — visually similar frames that add no meaningful evidence.

## 3. Visual Hierarchy
For multi-frame modules define:
- PRIMARY frame — carries the main commercial evidence.
- SECONDARY frame — adds complementary evidence.
- SUPPORTING frame — optional; use rarely and only when it adds distinct information.

Do not default to equal visual weight. Typical ratios may be 65/35, 70/30, or a dominant frame with a small supporting frame, but choose ratio from evidence needs rather than a fixed template.

## 4. Inter-Frame Continuity
When frames touch or appear in one module, explicitly design continuity across the seam. Evaluate:
- subject/model identity
- garment state
- styling
- body direction
- hand/action direction
- garment line/zipper/hem direction
- crop boundary
- camera axis and perspective
- background geometry
- horizon/architectural lines
- light direction
- shadow direction
- color temperature
- exposure/contrast
- scale transition
- negative space

At least one strong continuity mechanism must be planned unless `INTENTIONAL_CONTRAST` is selected.

## 5. Transition Types
Choose one primary transition:
- ZOOM_IN
- ZOOM_OUT
- CONTINUOUS_ACTION
- DIRECTIONAL_FLOW
- SHAPE_CONTINUITY
- BACKGROUND_CONTINUITY
- COLOR_CONTINUITY
- BEFORE_AFTER
- CONTRAST
- INTENTIONAL_BREAK

## 6. Seam Strategy
Choose deliberately:
- SEAMLESS — visual line/action/background appears to continue naturally.
- SOFT_TRANSITION — related composition, light, palette, and direction; seam remains visible but harmonious.
- DELIBERATE_GAP — whitespace or layout gap creates breathing room between complementary frames.
- HARD_CUT — strong contrast used intentionally, not accidentally.

Never allow an accidental hard seam caused by unrelated crop, light, direction, or scale.

## 7. Group-Level Generation Contract
For a multi-frame generated module, first create ONE `frame_group` specification. Individual frame prompts are children of that group and MUST inherit shared visual state.

Required shared state when continuity is strong:
- same model identity
- same product variant
- same product locks
- same styling state unless sequence requires a change
- same environment or explicitly related environment
- compatible camera axis
- compatible lighting direction
- compatible color temperature

Frame B must be compiled with knowledge of Frame A's exit conditions. Do not independently art-direct Frame B from scratch.

## 8. Frame Group Schema
```yaml
frame_group:
  module_id: D03
  frame_count: 2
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
    styling: same
    environment: same_or_continuous
    light_direction: same
    color_temperature: same
  continuity_anchors:
    - zipper_line
    - hand_direction
    - garment_front_opening
  frame_A:
    role: zipper_and_snap_detail
    evidence:
      - closure_construction
    exit_direction: downward
    crop_boundary_intent: zipper_exits_bottom_center
  frame_B:
    role: upper_body_context
    evidence:
      - closure_in_wearing_context
    entry_direction: from_top
    must_continue:
      - zipper_line
      - garment_state
```

## 9. Generation Strategy
Preferred strategies, in order:
1. Generate/derive the multi-frame group with shared context when the image system supports coherent multi-image or reference-conditioned generation.
2. Generate the PRIMARY frame first, then use it as visual/reference context for SECONDARY frame.
3. If only independent generation is possible, encode shared visual state and continuity anchors explicitly in every child prompt and flag continuity risk for QA.

Do not claim perfect seam continuity when the generation runtime cannot preserve shared state.

## 10. Group-Level QA
Fail a multi-frame module when:
- removing one frame loses almost no information
- frames repeat the same crop/evidence
- no frame is clearly primary
- body/garment direction collides at the seam
- background or horizon jumps accidentally
- light direction or color temperature changes without reason
- product state changes unintentionally
- scale change feels arbitrary rather than zoom/contextual
- frames look like separate stock photos pasted together

Pass only when the module reads as one visual sentence.
