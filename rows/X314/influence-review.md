Needs another review. 1 blocker, 1 major, 0 minor, 0 nits.

# X314 correction and influence implementation review

Static review of `codex/x314-treatment` @ fd1564b05b0, specifically c0718148a89 and fd1564b05b0 after aa62c53a4f2, against rev 7 [targeting repair](targeting-repair.md) and [routing](routing-notes.md). No tests, studies or traces run. Existing hold remains. Adjacent companion work and the full solver-to-curve integration matrix are separate reviews.

## Verified, no finding

- With upper probability 15/16 and lower probability 1/16 the lower signed column is -2 and its correction is -1/8. The upper arm correction is -1/16. The fitted upper gr1 of 7/8 becomes 3/4 even on the held pair, giving an outcome correction of 1. The projection witness checks term ordering and unequal multipliers.
- The three-arm bivariate witness changes current g with fixed fitted gr1 and checks both design and curve. Its first observed ratio changes from 4 to 0. No normalization or stale signed target enters this path.
- The free margin sentinel excludes hypothetical treatment contacts from the active list while the fitted gr1 margin remains signed. The legacy bound fallback is intact. No shared tests, thresholds, plots or exemptions changed.

## Findings

**I1 · Blocker · Unsupported evidence and identity claims.** `src/cleverly/validation/_score_summary.py:620–627`, `src/cleverly/_summary/vocabulary.py:1412–1423`, `src/cleverly/validation/drtmle.py:560–578`. The new free fixture itself has an active gr1 margin. Rendering the whole summary tells readers simulation studies support such fits. Older bounded studies cannot establish that claim for the changed policy. Conversely, an initially interior numeric fit can clip during an intermediate update then finish interior with interior final gr1. The terminal diagnostics alone cannot prove the unconstrained trajectory or bit-for-bit equivalence. Free fits do not even call the bounded solver described by the contract. Limit the notes and contract documentation to observed diagnostic activity. Keep any compatibility label explicitly descriptive and separate from coverage, solver identity and empirical support. Update the sibling truncation-count and trajectory descriptions for policy fits. Test the short and full public summaries for active gr1 on free fits and inactive final margins after numeric clipping. The present test checks only the detail line.

**I2 · Major · Misreported numeric contact.** `src/cleverly/_summary/vocabulary.py:1590–1593`, `src/cleverly/validation/_score_summary.py:655–670`, `src/cleverly/inference/influence.py:5200–5224`. For the held fixture both upper probabilities are exactly at the requested limits. The correction uses them unchanged, so clipped is zero by construction and the summary says the cap binds on zero rows. That bit counts changes on a final reapplication, not endpoint contact. Preserve the arithmetic. Describe what the count measures or omit it in favor of the existing margin. If reporting contact counts, count actual required rows at either endpoint once across arms. Pin the numeric full-detail output with this witness and an interior control.

## Response

| Finding | Adoption |
| --- | --- |
| I1 | 1161afd7909 limits the contract to observed activity and keeps legacy codes. Updates both summary lengths and shared assertions on all four stages and split margins. |
| I2 | 1161afd7909 records exact contacts separately from clipping and reports final margins. Tests include the numeric contact and interior controls. |

At 1161afd7909 all 33 deterministic step and influence fixtures passed. Run the two shared simulated fit checks only after clearance. Require independent review of both shared edits.
