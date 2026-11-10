# P1 part (a): design review of the `conditional-projection` study

Reviewed: `tests/studies/conditional_projection.py` and `tests/unit/test_conditional_projection_design.py`
at `e87244d0` (branch `claude/project-thread-r45xys`), against P1-plan.md rev 2.2 section 5.0 and 5.1,
its three reviews, `_p1_probes/`, and P1-progress.md. Reviewer: design-review subagent, 2026-11-05.
Probes are in `/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/p1a-design/`
(`*.py`, outputs in `*.log`). Every run used `OMP_NUM_THREADS=1` and seeds disjoint from `SEED` and
`SMOKE_SEED`.

## Verdict: redesign (of the driver and three laws), then queue

The laws, truths and the GLM calibration cells are sound. The module cannot be queued, though.
No run driver, verdict code or control fit exists, so a runner thread would have to write the gates
after it sees results. Three cells cannot detect the component they are named for. Most of the work
is in the driver, not in the science. The fixes below change the declaration. Once they are in, the
whole run fits in one cloud run of about 13 to 15 hours.

Counts: 6 blockers, 6 should-fix, 3 nits.

## Gated cells

Pass probabilities use the shipped rules: a 99% bootstrap SE-ratio interval inside [0.93, 1.07],
a 99% Clopper-Pearson coverage interval inside [0.92, 0.98], a 99% t interval of the bias inside
+-0.25 SD, the type-I rule, and `power_cell_pass_probability`. I computed them in
`design_numbers.py` with a normal approximation to the percentile bootstrap (SE CV 0.1, kurtosis 3).
The "cell" column assumes three rows that pass independently, which is a lower bound when the rows
are positively associated. Smallest size means rows per arm in one training fold (10 outer folds,
the default `fit_cell` uses).

| cell | rows | pass P at R = 2,400, ratio 1 (row; cell) | at the pilot's ratio | control power | smallest size |
| --- | --- | --- | --- | --- | --- |
| `trial_2k` | 3 | 0.974; 0.923 | not piloted | n/a | 900 |
| `obs_1k` | 3 | 0.974; 0.923 | W3 SE/SD 1.035 +- 0.016 (2,000 reps): row ~0.5 | n/a | 450 |
| `obs_4k` | 3 | 0.974; 0.923 | W3 0.957 +- 0.027 (700 reps) | n/a | 1,800 |
| `crr_1k` | 3 | 0.974; 0.923 | intercept 0.959, W1 0.968 +- 0.022 (1,000 reps) | n/a | 450 |
| `crr_4k`, `multi_4k`, `clustered_4k`, `obs_missing_4k`, `obs_missing_crr_4k` | 3 each | 0.974; 0.923 | not piloted | n/a | 1,200 (multi arm 2); 720 clusters |
| `weighted_sl_2k` | 3 | 0.974; 0.923 | not piloted; **weights inert (B4)** | none | 900 |
| `assess_score_2k` | 3 (+3 undeclared) | 0.974; 0.923 | not piloted | n/a | 900 |
| `slow_1k` bias | 3 | 0.963 at bias/SD 0.161 (corrected learner, 1,400 reps); 0.641 at 0.19 | as implemented 0.075 | n/a | 450 |
| `slow_4k`, `slow_16k` bias | 3 each | 1.000 (bias/SD <= 0.12, 120 reps) | | n/a | 1,800; 7,200 |
| `slow_*` calibration | 9 | 0.974 per row | | n/a | |
| `null_2k` (type I) | 1 | 1.000 at size 0.05; 0.996 at 0.07 | | n/a | 900 |
| `power_4k` | 1 | 1.000 (power 0.9326, lambda 14.27; recomputed by quadrature) | | power itself | 1,800 |
| `t_learner` | | | | **not implemented (B2)** | |
| `ipw_1k/4k/16k` | | | | not implemented (B2); computed power 0.981 / 1.000 / 1.000 | |
| `iid_se` | | | | not implemented (B2); 1.000 at the plan's ratio 0.78 (upper end 0.809) | |
| `no_weight` | | | | not implemented, and its law's wrong `mu` fit is missing (B2) | |

Family-wise at R = 2,400: about 42 gated calibration rows (30 in 10 calibration cells, 3 in
`assess`, 9 on the ladder) plus the ladder's bias rows. Even if every SE were exactly calibrated,
P(no false red) is 0.974^42 = **0.33**, times 0.96 for `slow_1k`'s bias row, so **0.31**. The
probability of at least one false red is about 0.69. At the SE ratios the pilots read (1.03 to
1.04 on `obs_1k` W3, 0.96 on `crr_1k`), single rows already pass with probability 0.5 to 0.6.

## Blockers

**B1. No declared run exists: no driver, verdict rules, margins, record or seed streams.**
`main` says "the declared run is not started from here" (`conditional_projection.py:718-730`).
`DECLARATION` (`:734-744`) holds only slug, seed, cells and the comparator note. It has no margins,
no red-cell reading, no `publication_policy`, no `FAILURE_BOUND`, no `PROPERTY_RULES` and no
per-cell seed streams. The commit message defers the property module and the `StudyRecord` to land
"with the run". A Sonnet runner would then write the gates after seeing data, which the
pre-declaration rule (5.0; AGENT-BRIEF "Declare red-cell reporting policy before a re-run")
forbids. Fix: commit, before queueing, the driver loop, the property module with its verdict rules,
the `StudyRecord` (margins, `failure_bound` 0.01, `publication_policy`, red-cell reading copied from
5.0), and named streams (`stream_seed(record, cell)`). Registration can wait for artifacts, but the
code that reads them cannot. *Changes the declaration.*

**B2. None of the six controls is implemented, and `no_weight` cannot fail as written.**
`fit_cell` (`:622-654`) has no branch for any control. `t_learner`, `ipw_*` and `iid_se`
(`:471-515`) would refit exactly the TMLE of `slow_4k`, the ladder rungs and `clustered_4k`, then
read it as a control. `no_weight` runs the plain TMLE with the consistent spline GLM
(`learners`, `:592-599`). The plan's declared wrong `mu` fit (logit error `1.5(W1^2-1/3)` in arm 1,
`-W1` in arm 0) and its unit debiasing weights exist nowhere. That cell would cover about 0.95 and
the control would read red. Fix: derive the controls from the same fits. The T-learner control
projects `mu_n(1)-mu_n(0)` with no fluctuation. The IPW control projects `(2A-1)Y/pi_n(A,W)`. The
`iid_se` control reads the row-level IC SE. `no_weight` gets its declared wrong-`mu` learner and a
study-side unit-weight one-step. Then recompute each power on the control's own SD (see S3).
*Changes the declaration.*

**B3. The ladder's outcome learner is not the declared correct-family GLM.** The plan says
"correct-family logistic GLM (per arm for `mu`)" plus the offset (5.1). The code gives
`SlowOffset("outcome")` no `outcome_by_arm` (`:587-591`), so it fits one pooled main-terms logistic
regression on `[A, W1, W2, W3]` (checked with a spy in `spy.py`: X has shape (900, 4) and column 0
is A). That model has no `A*W1` term and no `A*sin(pi W3)` term. A per-arm linear GLM would still
miss `sin(pi W3)`. The `mu` error is therefore O(1), not `n^{-1/3}`, so the ladder no longer measures
the both-consistent product rate that 2.4 claims. The T-learner and bias numbers in the plan
(`slow_m1.py`) came from the true `mu` plus the offset, not from this learner. Measured bias/SD
as implemented: 0.075, -0.001, 0.075 at 1k (700 reps); 0.026, -0.014, 0.047 at 4k (120 reps). With a
correctly specified base (features `[A, W, A*W1, A*sin(pi W3)]`, unpenalized): 0.161, 0.121, 0.120
at 1k (1,400 reps, MC SE 0.027); 0.086, 0.056, 0.120 at 4k. Fix: give `SlowOffset` the correct base
design above (`slow.py:Fixed`) with `penalty=None`. Then recompute the ladder and control numbers
from fitted runs, not from the oracle. *Changes the declaration.*

**B4. `weighted_sl_2k` cannot tell a weighted fit from an unweighted one, and it does not run the
ensemble.** `learners` gives the weighted law the spline GLM (`:592-599`). The plan's claim is
"weights, ensemble learner", and its budget assumes the ensemble. The weight
`0.5 + 1.5 expit(2 W1)` (`:101-103`) moves the truth by (0.0002, -0.0008, 0.0000), which is 0.01 to
0.02 SD at n = 2,000 (`weights.py`). A defect that drops the weights everywhere would fit the
unweighted truth, report a self-consistent SE, and pass. Fix: use the ensemble with 5 outer folds
as the plan states. Choose a weight that moves the estimand, such as `0.25 + 1.75 expit(6 W3)`
(intercept +0.47 SD, W3 slope -0.28 SD, weight ratio 7.8). Add a `weights_ignored` control on the
same replicates, read against the weighted truth. Compute its power in the design test (about 1.000
at R = 2,400 at 0.47 SD). *Changes the declaration.*

**B5. The missing-outcome cells cannot see the missingness weight.** The `Pi` term in the
remainder is multiplied by the `mu` error. The missing cells fit a near-correct per-arm spline GLM
on a MAR law (`:173-176`, `:597-598`), so the complete-case fit is consistent. A defect that drops
`Delta/Pi` from both the clever covariate and the IC would report the complete-case estimator's own
SE and pass both cells. This is the "term that vanishes at the truth" case in CLAUDE.md. Fix: add a
`missing_ignored` control. It needs an outcome learner that is wrong in a direction correlated with
`Pi`, such as a main-terms GLM per arm with `Pi` also depending on `W3`. Or move the witness to the
unit tier and say in the declaration that the cells test only calibration under MAR.
*Changes the declaration.*

**B6. R = 2,400 is not sized for the measured SE ratios, and no pass probability is computed.**
`pass_probability` holds strings copied from the plan ("0.95 to 0.975", `:352` and so on).
`test_conditional_projection_design.py` computes none of them, contrary to "compute that in the
design test, and never copy R". The rule's effective tolerance at R = 2,400 is +-0.033 on the
ratio. The pilots read 1.035 +- 0.016 (`obs_1k` W3) and 0.96 +- 0.02 (`crr_1k` intercept and W1).
Rows at those ratios pass with probability 0.54 to 0.58, and the family-wise P(no false red) is
0.31 even at ratio 1. A red row whose interval excludes 1 is a defect suspect under the declared
reading, and that would force a re-run. Fix: compute per-row and family-wise pass probabilities in
the design test. Raise R for the GLM cells to 4,800: per row 1.000 at ratio 1, 0.92 at 0.97 or 1.03,
and the family 0.999 at ratio 1. The GLM cells cost about 5.3 CPU-hours at that R. Keep
`weighted_sl_2k` at 3,600 (0.81 at ratio 0.97). Before declaring, run a pilot of about 2,400 reps
per 1k cell on disjoint seeds to pin the 1k ratios. This is sizing before declaration, which the
brief requires; it does not buy a pass after a result. *Changes the declaration.*

## Should-fix

- **S1. `slow_1k` bias row is marginal.** With the corrected learner, intercept bias/SD is
  0.161 +- 0.027, so P(pass) is 0.963, falling to 0.64 at 0.19. The plan's 0.998 assumed the oracle
  value 0.138. Pin it with the B6 pilot and declare the measured probability. If it falls below about
  0.9, declare beforehand that a `slow_1k`-only bias red is a finite-sample red. Do not move c or the
  margin. *Changes the declaration (text).*
- **S2. Shared fits and streams are undeclared.** The plan's controls share fits: `iid_se` on
  `clustered_4k`, `t_learner` and `ipw` on the ladder. Its single "both scales" missing cell is
  split into `obs_missing_4k` and `obs_missing_crr_4k`. `smoke` keys seeds by `CELLS.index`, which
  moves if cells reorder (`:682`). Declare which cells share replicates and key every stream by
  label. *Changes the declaration.*
- **S3. The IPW control's power used the efficient SD.** The shipped bias verdict standardizes by
  the control's own spread. IPW's SD is 1.42 to 1.52 times the efficient SD (`ipw.py`), so its
  bias/SD at 1k is 0.41 to 0.46, not 0.65. P(interval wholly outside +-0.25) is 0.981 at 1k and
  1.000 at 4k and 16k. P(not inside) is 1.000. Declare which reading the control uses and recompute
  with the fitted `pi_n`. *Changes the declaration (numbers).*
- **S4. The `assess` cell reports 6 rows and declares 3.** `fit_cell` also adds the three
  `cate_projection` rows (`:643-651`). Say whether they are gated, because they count in the family.
  *Changes the declaration.*
- **S5. `ep_fixed_obs_4k` (plan 5.1, finding m7) is missing from `CELLS`.** EP refuses until part
  (b), so record in the declaration that the cell moves to `ep-cate`. *Changes the declaration
  (text).*
- **S6. The truth tests cover one difference-scale law.** I recomputed five truths independently
  with 2M-row Monte Carlo and BFGS for the log-CRR (`truths.py`). Observational, crr, weighted,
  clustered (Monte Carlo over u) and assess agree to within 1.5e-4, which is inside MC error. Add
  the crr, weighted, clustered and assess truths to the design test. *No declaration change.*

## Nits

- N1. `SlowOffset` uses `cell.n`, not the training-fold size, for `n^{-1/3}`. That is fine because
  it is declared, but say so in the docstring.
- N2. `Cell.pass_probability` should be computed (B6), not stored as a string.
- N3. `obs_missing_4k` reads "both scales" in the plan. Note the split in the plan or in P1-progress.

## Checks that pass

Positivity: `pi` is in [0.235, 0.766]; the three-arm minimum is 0.207 (arm 2); `Pi` is in
[0.599, 0.891]; the `noweight_law` `pi` is in [0.076, 0.924], as declared. The quadrature error is
below 1e-10. The `W3` slope is a genuine projection (`test_the_projection_is_genuine`). The
`(2, 0)` pair is non-vacuous because arm 1 carries half the blip. Clusters fold as groups
(`learners/crossfit.py` "grouped"). The heterogeneity power is 0.9326 (lambda 14.27). It would be
0.664 at n = 2,000, which matches the plan. The non-H1 cell with an estimated index is
`slow_both`, which works once B3 is fixed. Smoke seeds are disjoint from `SEED`.

## Cost on 4 vCPU (measured, single-thread fits)

Seconds per fit: `trial_2k` 0.22, `obs_1k` 0.18 to 0.21, `obs_4k` 0.26 to 0.31, `crr_1k` 0.23,
`crr_4k` 0.31, `multi_4k` 0.34, `clustered_4k` 0.22, missing cells 0.29 to 0.30, `assess` 0.54,
`null_2k` 0.15, `slow_1k` 0.12, `slow_4k` 0.17, `slow_16k` 0.68. The `weighted_sl_2k` ensemble
(spline, shallow HGB, lasso; nnloglik; 5 inner folds) takes **43 s with 5 outer folds and 83 s with
the default 10**, which is what `fit_cell` would use (`sltime.py`).

- As declared (R = 2,400) with the ensemble at 5 folds: GLM cells 2.7 CPU-h, power and controls
  0.3, weighted 28.7. Total 32 CPU-h, about 8 h wall, or 9 to 10 h with contention.
- Same with the default 10 folds: 58 CPU-h, about 15 to 17 h wall.
- With the B6 sizing (GLM at 4,800, weighted at 3,600, 5 folds): 5.3 + 0.4 + 43 = 49 CPU-h,
  **about 12 to 15 h wall**. That is one run under 24 h, so no split is needed. If the weighted
  cell must reach 4,800, it costs 57 CPU-h on its own. Run it as a second job of about 15 h, and the
  rest takes about 1.5 h.
