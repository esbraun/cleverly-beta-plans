# X43 study design: `categorical-incremental`

Status: family P designed and piloted; family L laws and code written, **L pilot waits for
stage 2** (the longitudinal layer, branch `claude/project-thread-k08mub`). Code on worktree
branch `x43-study` (not pushed). Not registered: registration waits for the artifacts (X14/X19
precedent), and the support rows and cases stay `PENDING_*` until then.

## Laws (exact, finite sums; `tests/discrete_law_categorical_ipsi_{point,longitudinal}.py`)

| law | shape | key numbers |
| --- | --- | --- |
| P | W in 4 values (0.30, 0.25, 0.25, 0.20), A in {a, b, c}, Y = mu(A, W) + N(0, 1); g in [0.10, 0.70] | ate T_a = -0.812380, EIF SD 0.9468; ate T_b = 0.721705, SD 1.0053; mechanism share 0.6235 (T_a), 0.6477 (T_b) |
| P0 | mu replaced by its row mean (sharp null) | every tilt mean equal; contrast 0 |
| Pw | mu = row mean + 0.033 (mu - row mean) | ate T_a = -0.026809; exact power 0.8724 at n = 4,000 |
| L | W binary; A1 (3 levels); C1; binary L2; A2 (3 levels); C2; Y continuous | ate_regimen T_a = 0.926745, EIF SD 1.0172; omega in [0.85, 0.97]; propensities 0.070 to 0.774; retention 0.833 |
| L0 | L without dropout | same truths (asserted to 1e-12); SD 0.9597 |

Tilts: T_a = {b: 2, c: 0.5}, T_b = {b: 0.5, c: 2}, natural course = {a: 1}. Truths are checked by
two routes to 1e-12; the closed-form EIF equals the complex-step Gateaux derivative to 1e-10.

Controls and limits (exact):

| control | exact value | rule |
| --- | --- | --- |
| `mechanism_term_dropped` | SD ratio 0.6136, coverage limit 0.77 | below band; pilot 0.6140 |
| `binary_blip` (M2) | SD ratio 0.7848, coverage limit 0.88 | below band; pilot 0.7847 |
| `censoring_complete_case` (L) | limit 4.15089 vs truth 4.05300; 7.1 SE at n = 24,000 | P(error > 2 SE) >= 0.90 |
| `mechanism_constant` (no DR) | population fixed point -0.87713 vs -0.81238 (gap -0.06475) | reported; 200k fit agrees within 4 SE |
| known mechanism bound | 0.5810 = sqrt(1 - share) x 0.9468 | calibration |
| stratum V = 1 | truth -1.018612, bound 1.3636 | calibration |

## Pilots (family P; `reviews/x43/design-pilot/`)

- `pilot_p.py`: 400 draws per rung n in {1k, 2k, 4k, 8k, 16k}, plus P0 and Pw at 4k. Rows in
  `pilot_p_rows.csv.gz`, table in `pilot_p_summary.csv`. 2,800 jobs, 1,091 s wall on 2 processes.
- `pilot_cal_p.py`: 8,000 more draws at n = 4,000 for the four point calibration cells and the
  two necessity curves, pooled with the rung pilot's 400 (8,400). Rows `pilot_cal_p_rows.csv.gz`.
- `size_p.py` applies the sizing rules.

| finding | value |
| --- | --- |
| worst abs standardized bias, primary contrasts (in sample and 5-fold) | 0.164 (1k), 0.136 (2k), 0.103 (4k), 0.118 (8k), 0.054 (16k) |
| family P rung (`POINT_PILOT_N`) | **1,000** (all rungs pass 0.25) |
| median mechanism movement, cross-fitted / in sample | 0.0074 (1k) to 0.0004 (16k) / exactly 0 |
| calibration cells at 4k (k = 8,400): SE ratio, coverage | t_a 0.998, 0.951; t_b 1.003, 0.951; known 1.003, 0.951; stratified 0.995, 0.949 |
| type I at P0 (4k) | 0.0475 |
| power at Pw (4k) | 0.8625 (exact 0.8724) |
| outcome-constant cells, std bias | 8k 0.006, 16k -0.069; SE ratio 0.86 to 0.89 (no verdict reads it) |
| mechanism-constant cells | std bias -4.4 (4k), grows as sqrt(n): no double robustness |

Finding: the 400-draw rung pilot cannot carry the arm-pooled rule. With four cells on one law the
chi-square tau bound has 3 degrees of freedom, and family pass stayed below 0.40 at any R. The
8,400-draw pilot gives tau = 0 and the rule below.

Bug found and fixed by the pilot: `functional` divided by a zero-mass W in the stratum law (NaN
truth); it now drops covariate values with no mass.

## Cells and sizes

| cell | n | R | pass probability |
| --- | --- | --- | --- |
| P primary (in sample, 5-fold) | `PRIMARY_N` (provisional 24,000 = max(P rung 1,000, L rung TBD)) | 1,000 | bias rung rule |
| L primary (L, L0, 5-fold) | `PRIMARY_N` | 1,000 | after L pilot |
| `interval_calibration`, 4 point cells | 4,000 | **2,800** (provisional) | P arm 0.958 (2,400: 0.891) |
| `interval_calibration`, 2 L cells | `LONGITUDINAL_N` (provisional 24,000) | 2,800, rises when L arm joins | after L pilot |
| `mechanism_term_necessity` (full, dropped, blip) | 4,000 | 2,800 | controls below band >= 0.95 each |
| `type_i_error` (P0), `power` (Pw) | 4,000 | 2,000 | >= 0.95 each (pilot rates moved 1 MC SE) |
| `single_robustness` (outcome constant) | 8,000 and 16,000 | 2,000 | joint >= 0.95 |
| `mechanism_constant` diagnostic | 8,000 | 2,000 | reported |
| `censoring_complete_case`, `in_sample_fit` (L) | `LONGITUDINAL_N` | per properties | reported |

R follows the arm-pooled predictive rule: the smallest multiple of 400 with family-wise pass
probability >= 0.95. The design test asserts R passes and R - 400 does not, on the point arm.
When the L pilot lands, the L arm joins and R is recomputed (it can only rise).

## Budget (CPU-hours)

Measured per-fit seconds (2 workers, shared machine): point 5-fold 0.138 s at 4k, 0.33 s at 16k;
in sample 0.04 s at 4k; known 0.05 s; stratified 0.25 s at 4k.

| part | estimate |
| --- | --- |
| P primary at 24k (both scenarios, R 1,000) | 0.2 h |
| P calibration + necessity (R 2,800) | 0.45 h |
| null + power (R 2,000 each) | 0.15 h |
| single robustness + diagnostic (R 2,000) | 0.45 h |
| **family P total** | **about 1.3 CPU-h** |
| family L | unknown until the stage-2 pilot; plan prior 20 to 60 CPU-h dominates |

## Red-cell reading (declared before any run)

AGENT-BRIEF "Reading a red calibration row": a red calibration cell is finite-sample only when
the 99% interval of its SE ratio contains 1, its coverage is consistent with 0.95, and the
diagnosis finds no defect; it then goes to `reporting` with an owner. Any other red is a defect
suspect: diagnose, fix, re-run under a fresh declaration. A red primary truth row blocks the merge.
The outcome-constant SE ratio (0.86 to 0.89 in the pilot) is not gated; only its bias is.

## Seeds

`SEED = 20261843`, `RESAMPLING_SEED = 2026184301`. Grep over `tests/`, `src/`, `docs/` of both
checkouts and over this repo finds them only in the X43 files; the design test asserts no
registered study uses either. Pilots read `SeedSequence([4343, ...])`, which no declared stream
reads.

## Open issues

1. L pilot (stage 2): fix `PRIMARY_N`, `LONGITUDINAL_N`, the L arm of R, and confirm
   `LEVEL_KEYS` and the `IPSI` keyword API `fit_longitudinal` assumes.
2. One `StudyRecord` holds one n, so P primary runs at the L rung (P rung is 1,000).
3. The softmax witness reads movement max|g* - g|, since the reported epsilon is the last
   round's (0).
4. Row ids T35 and G37 may collide with concurrent work; descriptions.py entries deferred.
5. Law L's propensities span [0.070, 0.774], outside the [0.08, 0.70] rule that the plan states
   for law P; the design test declares the L range.
