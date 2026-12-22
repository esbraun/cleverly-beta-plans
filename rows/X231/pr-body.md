<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq87uUwV1DkKfiiqGBMCs5eS)_

## What this changes

`StructuralNestedMean` intervals were too short when few rows decide a blip: the estimating equations
are linear, so each row or cluster pulls the fit toward itself and its residual is too small by its own
leverage. The reported curves now carry the inverse root of one minus the unit's share of the Jacobian.
Point estimates, the refusal floor of 5, the degrees of freedom and the support keys do not change.
Read `src/cleverly/longitudinal/_structural_leverage.py` first, then "The leverage correction" in
`docs/technical-reference/structural-dynamic-effects.md`.

- A fit whose least-informed contrast holds under 10 rows' worth of information warns. The warning names
  the rows that decide it and the estimates that rest on them.
- An independent binary outcome reads a Student t at the curve's degrees of freedom.
- A fit in which one row or cluster alone identifies a blip is refused.
- The memory guard counts the correction, and sizes the band by clusters on a clustered fit.

## Evidence

TODO after the study `snmm-near-floor`.

Shared tests edited: TODO list.

## Docs

Updated: `structural-dynamic-effects.md`, `longitudinal-estimators.md`, four method-evidence pages
("Recorded before" notes), the `model-based-over-time` tutorial and the EconML parity README.

Docs-waiver: docs/technical-reference/index.md: the support change is a limits sentence, no row or count moves
Docs-waiver: docs/technical-reference/longitudinal-tmle.md: only the structural diagnostics record summary changed, not an LTMLE output
Docs-waiver: docs/user-guide/assessment.md: only the redirect text of structural fits changed, which the page does not quote
Docs-waiver: docs/user-guide/longitudinal-plans.md: only the structural diagnostics record summary changed, which the page does not show
Docs-waiver: docs/user-guide/longitudinal.md: only the structural diagnostics record summary changed, which the page does not show

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Ym3Z4QigHpFBU2wpA
