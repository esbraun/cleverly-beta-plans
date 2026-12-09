# X173 findings review 2

Opus medium, independent, 2026-12-09. Scope: X173-F4, X173-F5, X173-F6 and
`fixes/F5/plan.md`, against cleverly-tmle `828bb2c7`. The reviewer recomputed every F6 figure
from `results/p01_*.jsonl` and checked the cited lines.

Verdicts: F4 accept with changes; F5 accept; F6 accept with changes; F5 plan accept with changes.

| # | item | severity | remediation |
| --- | --- | --- | --- |
| 1 | F5 plan witness k = 60, n = 2,000 also skips spline under the column rule | must-fix | column rule dropped (item 3); witnesses now test the skip predicate on the R0 shape and a forced-low small fit |
| 2 | skip decision must be one helper used by `fit` and `preparation_fits`, or `planned_refits` stays at 70 | must-fix | plan names `_skipped_members(n, k)` called from both, plus a planned-equals-counted test |
| 3 | `n_train / 10` rule not needed for the blocker and unsupported; the real argument (truth known by construction; such fits are outside the registry scope) missing | should-fix | rule dropped; argument added, with the blind note and `yours_tied` caveat |
| 4 | no-rerun pin should use the registry scope corner from `VERDICT_EVIDENCE` and check mechanism width against covariate width | should-fix | done in the plan |
| 5 | memory rule under-counts the spline member's peak; R1 not witnessed | should-fix | peak factors 2 (spline) and 1.5 (pairwise); R1-reassign cell reports its measured peak |
| 6 | `planned_refits` cannot size an arbitrary user pipeline | nit | warning limited to recognized `PolynomialFeatures` and `SplineTransformer` steps |
| 7 | F6 "binary and bounded fail one in nine" contradicted by D (0.065, bias only); E "every fail on the bias" vacuous | must-fix | D added to the table; claim narrowed to non-Gaussian processes that read the SE ratio; E noted as bias-only |
| 8 | F6 test statistics mixed reference rates | must-fix | exact binomial against 0.07 and 1/15, multiplicity over eight configurations stated |
| 9 | between-design SD for H not established (CI 0 to 0.021) | should-fix | bootstrap intervals reported; H's term marked not established; column labelled |
| 10 | other F6 figures recompute exactly | nit | none needed |
| 11 | F4 TR line is 4100-4102 | nit | fixed |
| 12 | F4 resolver text change optional and needs a wording test | nit | code change dropped; docs edits only |
| 13 | F5 blocker correct and figures check; "statistical note" overstated | nit | softened to "likely" |
