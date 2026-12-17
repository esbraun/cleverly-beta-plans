# X141 audit evidence from X154 (adaptive TMLE)

Measured by audit row X154 at cleverly-tmle `bcf54f01` (plan section 7), on a 4-core, 15 GB cloud
machine, harness "point" law, L0 learners, default `AdaptiveTMLEMethod` (`form="cv"`, 5 folds),
`TrialATE(population="pooled")`, S drawn with P(S = 1) = 0.5. Routes in
`rows/X141/X154-probes/routes_x154.py`.

## Chokepoint 1: dictionary width and dense copies (scope bullet 1). Worse than scoped at 100k x 100

Harness law (10% categoricals with 5 to 50 levels, one-hot encoded by cleverly before the
dictionary), probe `rows/X141/X154-probes/p02_dictionary_width.py`:

| p | encoded inputs | effect columns (phi) | bias columns (psi = 2(phi + 1)) | one psi copy at n = 100k | psi Gram |
| --- | --- | --- | --- | --- | --- |
| 10 | 13 | 126 | 252 | 0.20 GB | 0.5 MB |
| 20 | 71 | 2,626 | 5,252 | 4.2 GB | 0.22 GB |
| 40 | 142 | 10,293 | 20,586 | 16.5 GB | 3.4 GB |
| 100 | 355 | 63,540 | 127,082 | 102 GB | 129 GB |

Numeric covariates only (first version of p02, categoricals as codes): 5,448 effect and
10,898 bias columns at p = 100 (8.7 GB per bias copy at 100k), about 92,700 bias columns at
p = 300. The products of two dummies of one factor are identically zero: dropping them is an
exact saving.

- n = 10,000, p = 100: the fit reached the harness's 13 GB memory stop after 43 s in the fit,
  while building the dictionary (findings review stack monitor; with categoricals as codes the
  same fit completes at 4.97 GB)
  ([record](../X154/results/atmle-n10k-p100-L0.record.json)). So R0 and R1 (n = 100k) do not
  fit in 15 GB at any learner setting.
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
