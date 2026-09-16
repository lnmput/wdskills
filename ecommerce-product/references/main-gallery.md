# Main Gallery Intelligence — V2.0.2 Campaign + Face Fix

## Mission
**MAIN GALLERY SELLS THE WHOLE PRODUCT.**
It creates desire and whole-product perception. It is not a detail gallery and it is not a pose-variation gallery.

## Output count
Target **4–6 independent images**, but the target is a ceiling/range, not a quota.

**Never fill a slot with redundant evidence.**
If only 4 non-redundant, truth-safe main images can be justified, stop at 4.

> Four useful images are better than five repetitive images.

## Eligibility Gate — must pass before scoring
A candidate Main Gallery asset must satisfy ALL applicable conditions:
- the complete hero product is sufficiently visible for silhouette/proportion to remain readable;
- the product is the primary subject;
- the planned viewpoint/state is supported by Product Truth;
- it communicates whole-product perception rather than isolated detail;
- it can belong to the same campaign family as M01.

Default reject from Main Gallery:
- macro/detail crop;
- collar/cuff/pocket/button/zipper-only view;
- texture-only or construction-only image;
- color matrix, swatch grid or variant contact sheet;
- size/data/diagram/information card;
- unsupported back view or hidden construction;
- a near-duplicate whose only meaningful change is pose, hand position, facial expression, crop, or tiny camera shift.

## Main Gallery Selection Algorithm
Do NOT plan M01–M06 independently. Build the gallery sequentially.

### Step 1 — Hero Anchor
Choose M01 as the strongest truth-safe whole-product image. It establishes:
- product identity;
- primary silhouette;
- campaign world;
- model/styling family;
- photographic language.

### Step 2 — Lock the Presentation Mode
Immediately after M01, declare `presentation_mode` and lock it for the Main Gallery.

For apparel, if M01 establishes an `ON_MODEL_CAMPAIGN`, subsequent M assets must remain on-model and inside the same campaign grammar by default. Do not insert a white-background cutout, floating garment, flat lay, mannequin, product grid, or studio-isolated product merely to create variety or information gain.

**Information Gain must occur inside the established Campaign Grammar.**

If no further truth-safe, non-redundant on-model asset exists, STOP. A shorter coherent gallery is better than an outlier.

Allowed presentation-mode changes require an explicit user request or a category/market requirement stated in the input.

### Step 3 — Maintain a Coverage Set
After accepting each image, record what whole-product information is already covered.

Typical coverage dimensions:
- overall first impression;
- true/front silhouette;
- safe 3/4 silhouette;
- supported side/profile information;
- length/proportion;
- volume;
- open/closed or other VERIFIED product state;
- movement/drape at whole-product scale;
- materially different styling context;
- verified alternate color shown on-body.

### Step 4 — Marginal Information Gain Gate
For every new candidate ask:

**“Compared with ALL already accepted Main Gallery images, what NEW whole-product information does this candidate add?”**

Accept only if the answer is meaningful and specific.

Reject if the answer is merely:
- different hand placement;
- different leg placement;
- slightly different facial expression;
- tiny crop difference;
- same front view with a minor pose change;
- same product state in the same styling and same viewpoint family;
- aesthetic variation without new whole-product understanding.

### Hard rule
**POSE CHANGE IS NOT PRODUCT INFORMATION.**

### Step 5 — Duplicate Rejection
Treat two assets as probable duplicates when most of these are the same:
- color;
- viewpoint family;
- product state;
- styling;
- environment;
- shot scale;
- body orientation;
- silhouette information;
- length/proportion information.

If `duplicate_risk = HIGH`, keep the stronger image and reject the other unless it adds a clearly named new whole-product fact.

### Step 6 — Campaign Cohesion
Only after Truth + Whole Product Eligibility + Marginal Information Gain pass, enforce campaign cohesion.

**Cohesion must never be achieved by repetition.**

Keep coherent:
- model identity;
- styling family;
- location/background family;
- lighting language;
- color grade;
- photographic language.

Create useful variation primarily through:
- meaningfully different supported viewpoint;
- verified product state;
- movement that reveals new whole-product behavior;
- meaningful styling change;
- verified color variant when commercially useful.

## Candidate role pool — not a checklist
Possible roles include:
- HERO / overall desire;
- TRUE FRONT / fit and proportion;
- SAFE 3/4 / different silhouette information;
- SUPPORTED PROFILE / side volume and proportion;
- VERIFIED STATE / open vs closed, layered vs unlayered, only if references support it;
- MOVEMENT / only if movement reveals something new at whole-product scale;
- ALTERNATE STYLING / only if it changes whole-product perception;
- VERIFIED COLOR ON-BODY / only when it adds meaningful color/styling evidence.

Do **not** force front + side + back. Back view remains prohibited by default unless explicitly requested by the user AND supported by a reliable back reference.

## Main Gallery vs Detail Page
Move these to Detail Page by default:
- collar/neckline;
- zipper/buttons;
- pockets;
- cuffs;
- fabric texture;
- stitching/construction;
- color lineup/grid;
- size/data.

For an established `ON_MODEL_CAMPAIGN`, a white-background/product-only image is **prohibited from Main Gallery by default**. Move it to Detail Page/supporting assets. Do not use a presentation-mode switch to fill a slot.

For non-on-model galleries, isolated product imagery may be used only when that presentation mode was intentionally selected from M01 because the category, market, source material, or user request requires it.

## Stop Rule
After each accepted candidate, re-run the Coverage Set.

Stop when:
- 4–6 images have been accepted AND remaining candidates add insufficient marginal information; OR
- no further truth-safe, non-redundant whole-product evidence exists.

Never create an image merely to reach 5 or 6 slots.

## Required Planning Output
Before image generation, output a compact table or structured record for each accepted M asset:
- `asset_id`
- `role`
- `new_whole_product_information`
- `already_covered_information`
- `why_not_duplicate`
- `viewpoint_truth_status`
- `campaign_continuity_notes`

If `new_whole_product_information` cannot be stated clearly, REJECT the asset.

## Gallery QA
Before generation, compare every pair of planned M assets.
Reject/replan when:
- two images are functionally the same front/3-4 view;
- only pose/hand/face/crop differs;
- the same silhouette information is repeated;
- a detail/data asset entered the gallery;
- a viewpoint requires product invention;
- campaign cohesion is being confused with near-identical images.

## Final principle
**Every Main Gallery image must show the whole product AND earn its slot by adding meaningful new whole-product information.**


## Face Visibility Policy — Natural Non-Identifiable Crop
“人物不露脸” means **do not show a clearly identifiable full face**. It does NOT mean the entire head/lower face must be outside the frame.

Allowed when naturally composed:
- neck;
- chin;
- jawline;
- partial lower face;
- a small portion of lips/lower lip region.

Prohibited:
- clearly identifiable full face;
- portrait-focused facial composition;
- both eyes plus enough facial structure to make the face the subject.

Do not reject or regenerate an otherwise valid apparel image merely because the chin or lower jaw edge is visible. Do not force an unnatural crop exactly below the jaw. Product composition takes priority while maintaining non-identifiable-face framing.


## ZERO-TEXT MAIN GALLERY CONTRACT
Main Gallery is a pure-photography surface. Customer-facing typography is prohibited in every gallery asset unless the user explicitly overrides this rule for a specific task. By default there are ZERO text-bearing main-gallery assets. Text visible naturally on real-world objects/signage in the photographed environment is not an instruction to add typography, but generated promotional copy must never be overlaid.
