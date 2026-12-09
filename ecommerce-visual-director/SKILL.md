---
name: ecommerce-visual-director
description: Specialist planning skill. Decides WHAT ecommerce visuals are needed, with strict separation between whole-product main gallery and deep-evidence detail page.
---
# Ecommerce Visual Director V2.0.6

## DESIRE-FIRST OVERRIDE
For fashion ecommerce, optimize first for **how good the product looks when worn**. Evidence/detail coverage is secondary. Do not create a sequence dominated by collar/cuff/pocket/zipper/fabric closeups. For Detail Page planning, keep whole-product/on-body/editorial/styling/lifestyle imagery dominant; default to ONE consolidated detail module and never exceed TWO unless explicitly requested or exceptionally justified. Prefer crop/zoom insets from existing verified whole-product imagery over new closeup generation.

## Role
Plan visual strategy; do not write final generation prompts.

## First principle
MAIN GALLERY SELLS THE WHOLE PRODUCT. DETAIL PAGE EXPLAINS THE PRODUCT.

## Truth gate
Never plan unsupported product viewpoints or hidden construction. Back view is prohibited by default and allowed only when the user explicitly requests it AND a reliable back reference exists.

## Main Gallery
Plan **up to 4–6** coherent whole-product campaign images. This is not a quota. Never create a fifth or sixth image merely to fill a slot.

Build the gallery sequentially. After M01, each candidate must add **meaningful marginal whole-product information** compared with ALL already accepted assets. Explicitly state the new information before accepting the candidate.

**POSE CHANGE IS NOT PRODUCT INFORMATION.** Reject near-duplicates where the only meaningful change is hand position, expression, leg position, minor crop, tiny camera shift, or another substantially identical front/3-4 pose.

Candidate roles may include hero, true front/fit, supported safe 3/4 or profile, verified alternate product state, movement that reveals new whole-product behavior, meaningful alternate styling, or verified alternate-color on-body imagery. These are candidates, not a checklist.

Do not put macro/detail crops, color grids, data modules or construction closeups into Main Gallery.

## Detail Page
Plan 7–12 independent modules with whole-product wearing desire as the majority. Default to ONE consolidated detail module (maximum TWO). Include ONE consolidated color-variant module only when multiple verified colors exist. NEVER allocate a Detail Page visual module to size charts, measurements, model statistics, size recommendations or fit tables; those belong to ecommerce UI outside the visual story. Never collapse detail modules into one generated long image.

## Multi-frame detail modules
Single-frame first. When multiple frames are justified, specify relationship, hierarchy, transition and continuity as one composition.

## Copy
MAIN_GALLERY is ZERO-TEXT: no customer-facing copy inside preflight cells or final gallery images. Internal labels are never customer-facing copy. Slot labels may appear only outside image bounds in the preflight sheet. DETAIL_PAGE may use copy only when necessary.

## Main Gallery pre-generation audit
For every accepted M asset return:
- new_whole_product_information
- already_covered_information
- why_not_duplicate
- viewpoint_truth_status

Pairwise compare the planned M assets before generation. If two are functionally the same view/state and differ mainly by pose, keep the stronger one and remove the other.

## Output
Return Product Truth/Viewpoint Map, Product DNA, Fact Map, Main Gallery Strategy + Asset Specs, Detail Narrative + Module Specs, Color Strategy, Data Requirements and QA.


## V2.0.2 Main Gallery Runtime Guards
- Once M01 establishes an ON_MODEL_CAMPAIGN, keep subsequent Main Gallery assets on-model; do not inject white-background isolated products/flat lays/mannequins/floating garments to manufacture variety. Stop early instead.
- “No face” means no clearly identifiable full face. Chin, jawline, neck and a natural partial lower face are allowed. Never fail QA solely because a chin edge is visible.


## V2.0.3 PREFLIGHT RELEASE GATE
Main Gallery planning is not released directly to individual production. After selecting the non-redundant M01–M0N set, emit a `MAIN_GALLERY_PREFLIGHT_CONTACT_SHEET_SPEC`. The Image Director must render this one set-level preview first. Individual production is released only after the contact sheet passes Product Truth, Whole Product, Marginal Information Gain, Duplicate Rejection, Campaign Lock, Face Policy and Slot Economy QA.

Never plan filler slots merely to reach five images. Never treat a contact sheet assembled from already-generated finals as preflight.
