# Product Truth & Viewpoint Evidence Policy

## Core rule
UNKNOWN VIEWS ARE NOT CREATIVE SPACE.

Create a viewpoint map before planning assets.

- `CONFIRMED_VIEW`: directly shown by reliable reference.
- `SAFE_PARTIAL_VIEW`: angle variation that preserves only confirmed visible construction and does not reveal unknown areas.
- `UNKNOWN_VIEW`: requires guessing hidden structure; prohibited.

## Back view hard rule
`back_view.default = prohibited`
Back generation requires BOTH:
1. `user_explicit_request = true`
2. `reliable_back_reference = true`

If either is false: do not plan or generate back view.

Never invent back pockets, seams, vents, yokes, closures, darts, waist construction, pattern continuation, hem treatment or decoration.

## General hidden-structure rule
Apply the same gate to lining, inside pockets, labels, shoe soles, inner construction, hidden zippers, unseen sides/undersides and obscured pattern placement.

If evidence would be useful but unsupported, output `REFERENCE_REQUIRED`, not an invented asset.
