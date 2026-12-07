# X141 audit evidence from X154 (adaptive TMLE)

Measured by audit row X154 at cleverly-tmle `bcf54f01` (plan section 7), on a 4-core, 15 GB cloud
machine, harness "point" law, L0 learners, default `AdaptiveTMLEMethod` (`form="cv"`, 5 folds),
`TrialATE(population="pooled")`, S drawn with P(S = 1) = 0.5. Routes in
`rows/X154/probes/routes_x154.py`.

## Chokepoint 1: dictionary width and dense copies (scope bullet 1). Worse than scoped at 100k x 100

| p | effect columns (phi) | bias columns (psi, about 2 phi + 2) | one dense psi copy at n = 100k | psi Gram |
| --- | --- | --- | --- | --- |
| 10 | 93 | 188 | 0.15 GB | 0.3 MB |
| 20 | 288 | 578 | 0.46 GB | 2.7 MB |
| 40 | 978 | 1,958 | 1.6 GB | 31 MB |
| 100 | 5,448 | 10,898 | 8.7 GB | 0.95 GB |
| 300 | 46,348 | 92,698 | 74 GB | 69 GB |

(probe `rows/X154/probes/p02_dictionary_width.py`; the hinge screen and the categorical
indicators make the counts differ slightly from the scope's 6p + p(p-1)/2 + 1.)

- n = 10,000, p = 100: the fit reached the harness's 13 GB memory stop after 43 s in the fit
  ([record](../X154/results/atmle-n10k-p100-L0.record.json)). So R0 and R1 (n = 100k) do not
  fit in 15 GB at any learner setting. The scope's "about 13 (n, q) copies" is consistent with
  this.
- Audit finding: [X154-F1](../../external-review/library-audit-2026-12-06/findings/X154-F1.md)
  (blocker, memory), with a byte guard before any learner as its release-gating part.

## Chokepoint 2: the Python feature-sign solver (scope bullet 1). Reproduced, and binding before memory

| cell | wall | note |
| --- | --- | --- |
| n = 600, p = 10 | 10.5 s | learners under 0.5 s |
| n = 1,000, p = 20 | over 40 min | timed out at the 2,400 s budget ([record](../X154/results/atmle-n1000-p20-L0.record.json)), still in the lasso; about 80% of py-spy samples in `_lasso_objective`, 15% in `np.linalg.solve` |
| n = 10,000, p = 20 | over 30 min | timed out |

- Audit finding: [X154-F2](../../external-review/library-audit-2026-12-06/findings/X154-F2.md)
  (major, time). `_lasso_objective` is evaluated at every crossing step of every feature-sign
  iteration, so an incremental objective along the segment is an exact saving beside the
  compiled path solver.
- Under default OpenBLAS threads, a busy core elsewhere slows the solver about 30-fold
  ([X154-F3](../../external-review/library-audit-2026-12-06/findings/X154-F3.md), minor).
