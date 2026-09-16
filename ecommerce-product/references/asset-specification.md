# Asset Specification V2.0

Each asset must use a stable contract.

```yaml
asset_id: M01 | D01
zone: main_gallery | detail_page
role: string
commercial_objective: string
customer_question: string
evidence_required: []

truth_constraints:
  supported_viewpoints: []
  prohibited_viewpoints: []
  reference_required: []

subject:
  focus: []
  whole_product_visibility: high | medium | not_applicable

view:
  shot_type: string
  angle: string

behavior:
  action: string

environment:
  visual_world: string
  campaign_family: string

product_lock:
  shape: strict
  proportion: strict
  color: strict
  pattern: strict_if_present
  construction: strict
  hidden_structure_invention: prohibited

copy_decision:
  required: false
  type: NONE
  content: []

frame_group:
  frame_count: 1
  relationship: none
  transition: none
  seam_strategy: none

information_gain: 0-5
```

For Main Gallery, `whole_product_visibility` should normally be `high`; detail crops are ineligible.
For any back view, the spec must record both explicit user request and reliable back reference; otherwise prohibited.
