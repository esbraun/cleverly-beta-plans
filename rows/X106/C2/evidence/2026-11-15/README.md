# C2 design pilot, 2026-11-15

Cloud 4-core class, 15 GiB, thread variables 1, cleverly-tmle main `b2cc2573`, Python 3.13,
OpenBLAS 0.3.34 (scipy-openblas, SkylakeX).

- `probe.py n seed [insample]`: the assessment's continuous-survival law (`C1/evidence/2026-11-14/bench.py`),
  `ContinuousSurvivalTMLE([1, 2], n_folds=3, learner_folds=3, random_state=20261114)`; prints M,
  distinct event times up to the last target time, steps, halvings, phase seconds and, per kernel,
  `[calls, seconds, ns per (arm, unit, time) cell]`. Output: `probe-out.jsonl`.
- `bitcheck.py`: Cox predictions on row subsets are not bitwise equal to the full-fold prediction
  (BLAS gemv), Cox jumps are exactly zero off the event times, and a GEMM with dense weights is not
  row-count invariant.
- `bitcheck2.py`: regenerating Cox jumps from a cached `exp(linear predictor)` and the baseline is
  bitwise equal on any row subset; a GEMM with unit-vector (point) weights is row-count invariant
  and equals a gather.
- `colcheck.py`: numpy's axis-0 mean over column subsets. It stops at the first failing group size;
  design review 1 (DR14) showed only one-column groups differ, and a row-sequential accumulator
  carried across chunks reproduces the full-width sum and mean (`review/merge.py`).
- `review/`: the design review's checks (row-locality and the reduced-grid walk end to end,
  `walkcheck.py`; restricted direction, `dircheck.py`; BLAS and X6 block sums, `prim.py`,
  `thr.py`; Cox fit memory, `coxmem.py`; thread scaling, `thrscale.py`; carried sums, `merge.py`).
