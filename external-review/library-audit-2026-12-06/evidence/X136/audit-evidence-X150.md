# X136 audit evidence from X150 (point TMLE: core targets and targeting options)

X150 measured the point TMLE engine through the study API with the X145 harness on cleverly-tmle
`7fec4e78`, 4 cloud cores, 16 GB, with no other load on the machine. Data: the harness point law
(100 covariates expand to 355 design columns; a 100k x 100 design is 285 MB, 100k x 300 is
842 MB). Figures are warm medians of 3 fits. L0 is the cheap learner, L1 CatBoost (500
iterations, depth 6). Route and specs: `external-review/library-audit-2026-12-06/evidence/X136/X150-scale/`, moved there when X150 closed;
the full table is in [coverage.md C6](X150-scale/coverage.md#c6-scale).

## Chokepoints in scope

| X136 chokepoint | at 100k x 100 | ladder | verdict |
| --- | --- | --- | --- |
| point TMLE holds several copies of X (`check_covariates`, `_encode_covariates`, the `[A, W]` hstack, per-fold gathers) | peak above data 0.63 GB (2.2 designs) at L0, 0.57 GB (2.0) at L1 | n 10k to 300k: 2.0 to 2.2 designs, flat; p 20 to 300: 1.0 to 2.0 designs at L0, 2.8 at R2 (L1, 100k x 300) | reproduced at about 2 designs above the input (plus the frame), against X136's 3.1 copies with no-op learners at 1e6 x 500; under the plan's 8-design and 3 GB thresholds, and an extrapolated 6 GB at 1M x 100, so no audit finding on memory |
| no byte preflight on point estimators | `Runtime(max_memory_bytes=)` is refused on a point fit (`methods.py`, `memory_budget_refusal`) | not run | reproduced (by reading); no cell came near memory limits |
| `n_jobs > 1` memmaps designs to `/dev/shm` and adds copies | R1 (CatBoost, 1 thread per job) at `n_jobs=4`: 2.98 GB above data (10.5 designs, PSS), `/dev/shm` growth 0.57 GB, wall 183.5 s against 191.0 s at `n_jobs=1` (0.57 GB, 2.0 designs) | not run | worse than at L0 (X147: 5.8 designs at R0); breaches the 8-design threshold, filed as major [X150-F8](../../findings/X150-F8.md) with this row as owner |
| `fingerprint_array` copies, `result.save()` size | not measured here | not run | X148 covers the saved size |

## Other measurements (not X136 chokepoints)

- Library overhead (wall minus learner time) of the default cross-fitted ATE: 6.1 s at R0, 7.2 s
  at R1 (4% of the 184 s of CatBoost time), 20.6 s at R2. The overhead exponent is 1.20 in n and
  1.08 in p (L0 ladders), which puts 1M x 100 near 100 s, below the 2-minute major threshold.
- Every targeting option at R0 stays between 2 and 21 s of overhead: three arms 12.5 s, the `ey`
  arm means with their band 13.4 s, `screen_treatment` 11.7 s, `repeats=3` 20.7 s (about 7 s
  per repeat), and the rest 7 to 8.4 s.
- At R1 (CatBoost) three arms take 290.8 s with 14.0 s of overhead and 2.3 designs above data,
  and a continuous outcome 182.8 s with 7.9 s and 1.9 designs.
- `planned_fits` equals the counted learner fits on every cell (20, 30 with `outcome_by_arm`, 60
  with `repeats=3`, 2 in sample).
- A repeated fit whose band the engine refuses ran every learner first (40 fits at
  `repeats=2`, about 6 minutes of CatBoost at R1) before the refusal: X150-F3, fixed in the
  X150 minors PR.
