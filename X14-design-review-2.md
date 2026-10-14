# X14 study design review, second pass (H and C at cleverly-tmle 7c25b9ae)

Opus, high effort, before rows 20 and 21 of the Study queue. Read-only probes in the cloud
session's scratchpad (`q1_signcheck.py`, `q2_smoke.py`, `q3_stalls.py`); survtmle 1.1.1 source
from CRAN's GitHub mirror (`tmle_hazard.R`, `_hazards_influence_curve.R`).

## Blockers

None.

## Should-fix (done at f1ed949e)

S1. survtmle stops at `maxIter` above `1/n` in about 4 percent of fits (smoke: 4 of 105, all 101
passes, residual up to 3 x tol, one estimate moved 0.10 SD; mean |diff| 0.028 SD on stalled rows,
0.007 SD elsewhere). Declared in the H docstring and `REFERENCE_METADATA["pairing"]`.
`maxIter = 100` and `tol = 1/n` stay.

## Nits (done at f1ed949e unless noted)

- N1. The settings comment called `maxIter = 100` an exported default; `survtmle()` exports 10.
- N2. The runner's sign check catches a negated, cause-swapped or permuted curve, not an arm
  swap; the paired SE rows (per-replicate SE ratio 1.0002 to 1.0009, SD at most 0.0031) catch that.
- N3. C's SE grows against tmle3's with the visit (1.000 to 1.023), from the declared censoring
  convention; a late-visit row can read `superior`. Both pass. Declared in the C docstring.
- N4, N5. Unidentified "other" survtmle warnings and the R side of the budget: left as they are.

## Checks that held

- The df4aec8d remediation is complete: 4,800 replications in code, docstrings and design tests;
  `tol <- 1 / n`, `max_iter <- 100`; every one-cause cell gets `AdditiveLogistic`, two-cause cells
  `CellMeans`.
- `D.j<j>.z<z>` is the identity-scale influence curve of F_j(t0 | z), in input row order.
- The sign check's false-stop probability over 22,400 checks is below 1e-7 (z at least 7.1).
- Every paired row of H (21) and C (15) passes with probability about 1 at 1,600 replicates;
  the smoke's inconclusive `cif_regimen[arm0, death @ t=4]` row resolves.
- Seeds and streams of H, C and X are distinct; both runners are deterministic.
