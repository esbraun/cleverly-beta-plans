# X179 audit evidence for X142: the history check's basis and SVD

Audit row X179 (nuisance validation tools) found that the `history` learner check holds about
14 copies of the covariate design at R0 (finding
[X179-F4](../../external-review/library-audit-2026-12-06/findings/X179-F4.md), major, memory).
It is the same chokepoint X142's scope names for the density coverage test: `coverage_basis`
builds the full `n x (1 + 4p)` spline design, and `_orthonormal` takes its thin SVD
(`validation/_density_checks.py`). Plan section 7 routes the fix here.

Measured on cleverly-tmle `90ae450c` (identical to `87a787f8` for these modules), 4 cloud cores,
a binary-treatment point ATE with logistic nuisances, one fresh process per call
(`external-review/library-audit-2026-12-06/evidence/X179/probes/p05_memory.py`; outputs in `external-review/library-audit-2026-12-06/evidence/X179/results/p05_100k_x100.txt`). These are
informal probe timings, not harness cells; the harness cell `X179-R1-history` (CatBoost, R1) is
in `external-review/library-audit-2026-12-06/evidence/X179/scale/` once its runner reports.

| n | p | history time | peak RSS above the fit |
| --- | --- | --- | --- |
| 30,000 | 100 | 3.1 s | +397 MB |
| 100,000 | 100 | 10.4 s | +1,155 MB (X is 80 MB) |
| 300,000 | 100 | 35.4 s | +3,470 MB |
| 100,000 | 300 | 41.9 s | +3,520 MB |

Linear in n (11.6 KB per row at p = 100): about 11.6 GB at n = 1M, p = 100. The findings review
split the R0 peak: basis construction +619 MB, `_orthonormal` +615 MB, redraws nothing extra.
`learners(plan_only=True)` runs the test too (+1,153 MB). Not measured: the widest longitudinal
history design, which is likely larger. The density coverage test on the density route at R0
(`density_bins=40`) took 28 s under the fit's own 6 GB peak (`external-review/library-audit-2026-12-06/evidence/X179/results/p08_100k_x100.txt`).

Fix direction (X179-F4): build the basis in row blocks, blocked TSQR, then the current SVD rank
rule on the small R factor (not a Gram/Cholesky route, which squares the condition number), never
holding `Q`; results must match the current code to rounding on the same seed stream.
