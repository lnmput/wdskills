# MAIN GALLERY PREFLIGHT — CONTACT SHEET FIRST

## PURPOSE
Before generating any individual Main Gallery image, generate ONE low-cost set-level preview/contact sheet containing all approved Main Gallery candidates. The preview exists to catch expensive set-level mistakes before individual production.

**CONTACT SHEET FIRST. INDIVIDUAL ASSETS SECOND.**

The contact sheet is a validation artifact, not a final ecommerce deliverable.

## HARD RUNTIME ORDER
1. Plan M01–M0N.
2. Run Product Truth / Whole Product / Marginal Information Gain / Duplicate Rejection / Campaign Lock checks on the plan.
3. Generate exactly ONE `MAIN_GALLERY_PREFLIGHT_CONTACT_SHEET` showing the complete proposed set together.
4. Run SET-LEVEL PREFLIGHT QA on that preview.
5. If it fails: revise only the failed slots/plan and regenerate the contact sheet. DO NOT generate individual Main Gallery images yet.
6. Only after the preflight passes may M01–M0N be generated as separate final images.

## CRITICAL COST RULE
Never generate the individual images first and then combine them into a contact sheet. That defeats the purpose.

The contact sheet must be generated as a single preview generation from the approved set plan before individual assets exist.

## SLOT COUNT
Use the actual selected Main Gallery count, normally 4–6. Never create an empty/filler fifth slot merely to make a five-panel sheet. If only four images earn a slot, make a four-panel preview.

## CONTACT SHEET DESIGN
- One coherent sheet, all candidate images visible simultaneously.
- Each panel labeled internally as M01, M02, etc. Labels are for validation only and must not leak into final product images.
- Equal or clearly readable panel sizes; do not hide a weak slot by making it tiny.
- Preserve intended aspect ratio sufficiently to judge composition.
- Preview quality is sufficient; final-detail rendering is unnecessary.
- Do not add decorative layout, marketing copy, frames, or graphics that make campaign problems harder to see.

## SET-LEVEL PREFLIGHT QA
The contact sheet passes only if ALL are true:

### A. Product Truth
- No unsupported back/interior/hidden construction.
- Product identity and key visible construction remain faithful.
- No invented color or variant.

### B. Whole Product
- Every Main Gallery slot communicates the whole hero product rather than a detail-only crop.

### C. Marginal Information Gain
For every slot after M01, the reviewer can name meaningful NEW whole-product information.
- Pose-only difference = FAIL.
- Hand-position-only difference = FAIL.
- Expression-only difference = FAIL.
- Tiny crop/camera shift = FAIL.

### D. Duplicate Rejection
If two panels feel interchangeable from a shopper's perspective, keep the stronger one and remove/replan the other.

### E. Campaign Lock
The complete sheet must look like one campaign.
If M01 establishes ON_MODEL_CAMPAIGN, isolated white-background product shots, flat lays, mannequins, floating products or unrelated visual worlds = FAIL unless the user explicitly requested a mixed presentation strategy.

### F. Face Policy
If `no face` is requested, chin/jawline/neck/natural partial lower face are acceptable. Clearly identifiable full face is not.

### G. Slot Economy
A weak slot must be deleted rather than filled. Four strong panels pass; five panels with one redundant/outlier panel fail.

## FAILURE OUTPUT
When preflight fails, report only actionable set-level corrections, for example:
- `M03 REJECT — duplicates M01 front silhouette; pose change only.`
- `M04 REJECT — white-background product shot breaks ON_MODEL_CAMPAIGN.`
- `M05 REPLAN — exposes unsupported rear construction.`

Then regenerate the contact sheet before individual production.

## PASS OUTPUT
When the sheet passes, mark:
`MAIN_GALLERY_PREFLIGHT_STATUS: PASS`

Only then release the approved M01–M0N specs to individual final generation.

## FINAL PRINCIPLE
**Spend one preview generation to validate the set before spending multiple final generations to execute it.**


## ZERO-TEXT PREFLIGHT HARD GATE
The contact sheet is a visual validation artifact, not an advertisement. Every image cell must be pure photography.

Automatic FAIL if ANY generated/added text appears inside an image cell, including:
- headline or slogan;
- selling/feature copy;
- Japanese/English/Korean/Chinese captions;
- badges or promotional labels;
- color names;
- decorative typography;
- internal strategy/evidence labels.

Allowed: `M01`, `M02`, etc. only in the sheet margin/header OUTSIDE the photographic image bounds.

A sheet containing text inside a photo can NEVER receive `MAIN_GALLERY_PREFLIGHT_STATUS: PASS`.
