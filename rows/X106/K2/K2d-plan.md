# X106 part K2d comparison plan: rewrite the built-in L1 solver

Rev 1, 2026-11-20. Owner (planning and implementation): cloud thread "Speed up C-TMLE candidate
search". Design review: an Opus medium subagent, independent of the implementer's context.

Parent plans: [K2c-plan.md](K2c-plan.md) rev 3.1 with its implementation amendments (readers of
the path, invariants, the M1 table, tolerances and margins, the replay harness), and
[comparison-plan.md](comparison-plan.md) (K2, rev 2.2). X106 plan rev 3: sections 2.1 (modes, M1),
2.2 (pairs), 2.4 (replay), 3.11 K2. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`.

Baseline: cleverly-tmle main `4fca3008` (after K2c-2 #726). Evidence: `evidence/k2d-stage0/`,
then `evidence/k2d-stage1/`, then `evidence/k2d-accept/` and `evidence/k2d-replay/`.

## Owner decisions this plan follows

- Eric, 2026-11-19: "Exact changes only, glmstar first" on the K2c scope card, then "queue a bigger
  rewrite after". K2d is that rewrite: an algorithmic change to the default solver, not bitwise.
- Eric, 2026-11-18: the penalized path is C-TMLE's own candidate generator, so scaling it is the
  library's job ("we do want the speedup"), and "speed up our own solver".
- X106 lead, 2026-11-20: declare the mode and the replay rule up front. Model rule: Opus medium
  for planning, reviews and implementation; high only for a genuinely hard planning step. **No step
  of this plan needs Opus high.** The algorithm is textbook (proximal Newton with a working set, as
  in glmnet and newGLMNET), stage 0 already has a prototype that meets the contract on every
  fixture, and the evidence design reuses K2c's reviewed harness unchanged in its rules.

## Mode and replay rule (declared before any implementation)

**Mode E, not bitwise, under M1 (b)** (X106 plan 2.1). Every positive-penalty solution of the
default solver changes in its last bits. Penalty 0 (`_mle`), the null-gradient shortcut, the grid,
the standardization and `_Problem` stay bitwise (invariants below).

**The replay rule is K2c's, with built-in against built-in.**

1. **Arms.** Baseline: main `4fca3008` (today's built-in solver). Candidate: the K2d head. Both
   with `l1_solver="builtin"`, under the 2.2 isolation rule (each arm's worktree on `PYTHONPATH`,
   `cleverly.__file__` and HEAD recorded, sentinel read back, refusal on mismatch).
2. **Studies.** The rows and studies of the K2c replay (`evidence/k2c-replay/`), which cover
   every registered cell that reads `penalty_path` or `cv_penalty`:
   - C-TMLE candidate sequences: `canonical_ctmle_sequences.py`, `ctmle_sequence_properties.py`,
     the lasso cells (the `multi_arm` three-class pair included) and the `binary_learners` cells
     whose propensities come from `L1Logistic(penalty > 0)`;
   - patience on the cross-validated path: `canonical_option_patience.py`,
     `option_patience_properties.py`, lasso under patience and the `lc2_learners` stream;
   - C-TMLE derivative: `canonical_ctmle_derivative.py`, `ctmle_derivative_laws.py`,
     `ctmle_derivative_properties.py`, every cell that reads the path (the declared-learner cells
     do not, `canonical_ctmle_derivative.py:315`). `ctmle_derivative_dr_pilot.py` stays excluded,
     as in K2c (its rows are not on the grid).
   Stage 1 confirms the list against `tests/canonical/` manifests and the validation grid on the
   K2d baseline, and the packet states any difference.
3. **Margins: K2c's pass, reused.** The K2c margin pass measured every path key on the built-in arm
   (38,570 keys, 34 CPU-hours, `evidence/k2c-replay/run/margins.jsonl.gz` plus the three-class
   rerun in `run-three-class/`) at cleverly-tmle `69d4eff`. Its margins are properties of the
   baseline solver, so they hold for the K2d baseline if the built-in path is bitwise the same at
   `69d4eff` and `4fca3008`. K2c-2 touched `_l1_logistic.py` only for the glmstar branch and the
   fallback warning. Stage 1 checks this on five keys per study, both commits in one venv, every
   intercept, coefficient, KKT value and study row bitwise. If any differs, the margin pass reruns
   on the K2d baseline in a runner thread.
   Margin definitions are K2c's: risk gaps to the runner-up, `λ − |g_j|` for a zero coefficient and
   `|b_j| · c_j` for a nonzero one (gradient units), the patience gap. Flips in the final step, the
   patience stop or the constructed path have no measured margin and are REVISE, never near ties
   (`judge.py`, `_measured_flip`).
4. **Tolerances, declared in stage 1 before the replay**, by K2c's steps 3 and 4: δ and each
   tolerance is 10 times the largest change measured on the fixtures and on the pilot, in its own
   units; δ only from quantities at fixed decisions, estimate and SE tolerances only from pilot
   keys whose every decision agrees. **The pilot is stratified** (K2c lesson: ten derivative keys
   under-sampled the small-penalty tail, and 1,451 keys exceeded a tolerance with no flip): ten
   keys per study, plus at least ten derivative keys whose chosen pair's smaller penalty is below
   `1e-4` and at least ten three-class derivative keys, drawn with a stated seed and excluded from
   the replay set.
   **Cap.** No tolerance may exceed the K2c value for the same quantity
   (`evidence/k2c-replay/pilot/tolerances.json`: active-set δ `1.02e-9` in gradient units, risk δ
   `4.5e-8`, estimate `1.12e-9`, SE `2.98e-11`). A measured value above its cap is REVISE before
   the replay: it would mean the rewrite is less accurate against the baseline than glmstar was.
   Stage 0 measured probabilities within `2.1e-13` and coefficients within `2.3e-12` on every
   fixture (`k2d-stage0/stress.log`), so the caps are expected to be far from binding.
5. **Replay set and what must match.** Every margin key within the K2d δ of a decision (the near
   ties under the new, smaller δ), 50 keys per study drawn with a stated seed, the first key of
   every path-reading cell, and every key the K2c replay refit (14,861, its 1,451 REVISE keys among
   them, so K2c's hardest keys are rerun). Each key refits on both arms. Exact keys and counts and
   every discrete output of the K2c M1 table must match (null shortcut, fold active sets unioned
   into `path`, every pass's argmin and `selected`, `final`, `stopped_at`, the patience stop,
   `cv_penalty`'s chosen index and the derivative pair, refusal status and text); estimates and SEs
   within the item 4 tolerances.
   **Harness.** K2c's `replay.py` and `judge.py`, adapted only in which solver each arm runs:
   both arms are separate worktrees running the built-in solver, so the in-call two-solver
   measurement of K2c is replaced by the fixed-decision measurements of the pilot, and `judge.py`
   compares rows and records across arms. `selftest.py` gains a control showing the judge sees a
   planted estimate change and a planted active-set flip on a K2d-shaped record.
6. **Outcomes.**
   - Every key matches: the change is result-neutral under plan 2.4. No study regenerates, and
     nothing goes in `tests/canonical/provenance-revisions.md` (only Python module hashes move,
     which no test gates).
   - A flip with margin inside δ is a near tie. Because K2d changes the default, the study holding
     that key **regenerates** under the normal rule (plan 2.4), in a runner thread, before merge,
     and the packet names it.
   - A flip with margin above δ, any flip without a measured margin, or an estimate or SE outside
     tolerance with no flip, is REVISE: a defect to explain before merge.
7. **The glmstar arm.** `l1_solver="glmstar"` re-solves with the built-in `_solve`, and its
   documented agreement (estimates within `8e-8`, SEs within `6e-9`, no decision flips over 14,861
   replicates) was measured against today's built-in solver. Decision equality is transitive and
   the numeric bounds add: if the K2d replay holds, glmstar against the new solver flips no
   decision and differs by at most the K2c bound plus the K2d maximum. The docs restate the
   figure only if that sum changes its rounded value. The polish count of the glmstar witness
   (`tests/unit/test_l1_glmstar.py`) is rechecked, since polish now runs the new solver.

## Readers of the path

K2c's table holds, with one change: `L1Logistic(penalty > 0)` and every `strategy="lasso"` and
`strategy="derivative"` path now run the new solver by default. `L1Logistic(0.0)` (the
omitted-variable refit) runs `_mle` only and is unchanged. The adaptive-TMLE solver
(`docs/technical-reference/adaptive-tmle.md:134`) is a different module and is out of scope.

## Stage 0 (done, main `4fca3008`)

Files in `evidence/k2d-stage0/`: `pn.py`, `pn2.py`, `pn3.py` (prototypes), `bench.py`,
`common.py`, `prof.py`, `stress.py`, `bench.log`, `stress.log`. Binary probe law of K2c stage 0
(`common.py`), default grid, threads 1, cloud 4-core container, three runs per cell, medians.

**Where today's time goes** (K2c stage 0, `k2c-stage0/profile_p20.txt`): `_cd_class` 37%
(an O(n) residual update per coordinate per sweep, sweeping every coordinate until steps fall
below `1e-9`), `_hessian_parts` 36% (a dense active-set Newton polish each round, with
`np.column_stack`), `objective` 15% (two matrix products per line-search trial), KKT 8%.

**Prototype `pn3.py`.** Per penalty, warm-started from the previous solution:
1. **Working set.** The active coordinates plus the sequential strong rule
   (`|g_j(λ_prev)| ≥ 2λ − λ_prev`), grown by every KKT violator after each step.
2. **Proximal Newton step.** One weighted Gram matrix of `[1, z_W]` (BLAS `dsyrk` for binary; the
   K(K+1)/2 class blocks for K > 2), then the penalized quadratic in `|W| + 1` (or `K(|W| + 1)`)
   unknowns is solved on that small matrix: cyclic coordinate descent, and after each sweep the
   sign-fixed linear solve on the nonzero set, kept when its signs agree and the zero coordinates
   satisfy their condition. The quadratic is solved to `10⁻³` of the current KKT residual
   (inexact Newton, superlinear).
3. **Line search.** The unit step is accepted when the objective does not rise by more than
   `64 ε` relative; otherwise halve. The objective and the gradient come from one linear
   predictor, with one `exp` and one `log1p` per row (binary).
4. **Stop.** The full KKT residual (every coordinate, from the gradient the next step needs anyway)
   at most `1e-14`, or no further decrease once at most `KKT_TOLERANCE`.

**Results** (`bench.log`; ratio = main over prototype, path alone, n = 66,667 unless stated):

| cell | main | prototype | ratio | worst KKT | probabilities vs main | active-set flips |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| binary, p = 4 | 2.97 s | 0.74 s | 4.04 | 8.3e-15 | 3.4e-14 | 0 |
| binary, p = 20 | 6.18 s | 1.50 s | 4.11 | 1.0e-14 | 4.3e-14 | 0 |
| binary, p = 4, n = 6,667 | 0.22 s | 0.11 s | 1.99 | 8.3e-15 | 3.1e-14 | 0 |
| three-class, p = 6 | 24.74 s | 5.07 s | 4.88 | 8.0e-15 | 4.4e-14 | 0 |
| three-class, p = 20 | 46.85 s | 8.71 s | 5.38 | 7.6e-15 | 4.3e-14 | 0 |

About 3.3 steps and 2.3 Gram builds per penalty. For reference, glmstar plus polish took 0.89 s
(p = 4) and 1.68 s (p = 20) on the same cells in K2c stage 1, so the prototype is at glmstar's
speed on binary paths.

**Fixtures** (`stress.log`, ten seeds each, n = 2,000, p = 8 unless stated, every penalty of the
default grid): plain, lognormal weights, three-class, near-collinear (0.999), quasi-separated, rare
arm, constant column, 20% zero weights, p > n (60 by 120). Worst over all: probabilities `2.1e-13`
(quasi-separated), coefficients `2.3e-12`, KKT `1.0e-14`, **no active-set flip, no new
non-convergence**.

**Why it agrees so closely.** Both solvers converge far below `1e-10`: today's polish runs Newton
until the active-set gradient is below `1e-15`, and the prototype stops at `1e-14`. The two land
within rounding of the same optimum, unlike glmstar, whose own stop left KKT residuals near
`1e-10`.

## The change

- **Replace** `_cd_class`, `_descend`, `_polish` and the path's `_solve` with the working-set
  proximal Newton solver of stage 0, in `_l1_logistic.py`. One solver serves `penalty_path`, the
  glmstar polish (`_solve` keeps its name and signature, so `_glmstar.py` and the polish need no
  change) and `L1Logistic(penalty > 0)`.
- **Keep** `_mle`, `_hessian_parts`, `Problem.objective`, `_kkt`, `_smooth_gradient`, `_moved`,
  `_bounded`, `null_start` and the `_Problem` arrays byte-identical, so `_mle` stays bitwise
  (K2c invariant). `_hessian_parts` stays only for `_mle`. `_CURVATURE_FLOOR`, `_MAX_SWEEPS` and
  `_MAX_OUTER` go with the code that reads them (no-compatibility rule).
- **Cold start.** Where no previous penalty exists (the first penalty below the null gradient,
  a declared pair solved cold, `L1Logistic`'s one-value grid), the working set uses the basic strong
  rule with the problem's own null gradient as `λ_prev`, as rev 2 of the K2c plan stated.
- **Acceptance and refusal.** The stored `L1Fit.kkt` is recomputed by the unchanged
  `problem.kkt` (`_kkt`), and a solution is accepted only when that value is at most
  `KKT_TOLERANCE`. A penalty that fails raises today's `L1ConvergenceError` with today's text. There
  is no fallback to the old algorithm: the fixture witness and the replay's refusal column show no
  new refusal, and a dormant second solver would carry code no study exercises.
- **Iteration caps.** A per-penalty cap on proximal Newton steps (100) and on quadratic sweeps
  (10,000), each ending in the KKT acceptance test above, so a cap can only produce today's
  refusal, never an unchecked solution.
- **Multinomial gauge.** The symmetric parameterization leaves a common intercept shift free. The
  quadratic solve uses a least-squares step on the sign-fixed system (singular in that direction),
  as `_polish` does today. Intercepts may differ from main by a common shift; predictions are what
  is compared (module docstring, `_l1_logistic.py:19-21`).
- **Docs.** The module docstring, `docs/technical-reference/collaborative-tmle.md` ("The solver
  has a residual contract") and the `l1_solver` docstrings say what the solver now is. The glmstar
  speed sentence (`docs/user-guide/methods-learners.md` "A faster lasso path") is rewritten to the
  measured state (see gates, G3). Prose procedure and ledger as CLAUDE.md requires.

## Invariants kept bitwise

K2c's invariant section holds unchanged:
- `_Problem.z`, `_standardization`, `_null_gradient`, `default_penalty_grid` and
  `check_penalty_grid` bitwise; the null-gradient shortcut witness and its C-ordering mutation
  control (20 seeded fixtures) stay in the fast suite.
- `_mle` bitwise against the frozen test-side copy (`tests/unit/test_l1_glmstar.py` or the module
  that holds it today), binary, weighted and three-class, so penalty 0, the sensitivity refit and
  derivative pairs ending at 0 keep their bits.

## Gates

### Stage 1 (before implementation is reviewed)

On the K2d baseline, with the prototype ported into the module behind a private switch for the
measurement only:
- **Share.** K2c measured the path share s of the public 100k lasso fit: 0.358 (p = 4) and 0.526
  (p = 20) (`k2c-stage1/RESULTS.md`). Stage 1 reuses them and measures s for the derivative fit
  with `lambdas=None` at 100k (the `cv_penalty` reader, review 2 finding 11 of K2c) with the K2
  harness's new `derivative_cv` case.
- **Projection.** Fit ratio `1 / (1 − s (1 − 1/r))`, with r the five-run median path ratio.
  Stage 0's r near 4 projects 1.36 at p = 4 and 1.65 at p = 20.
- **Margin.** Each primary claim's projection must clear its threshold by 10% (the K2c rule,
  primary claims only). Nonregression cells only must not regress: a projected ratio at or below
  1.00.
- **Withdrawal.** If no claim clears its projection, K2d is withdrawn before any replay and the
  packet says so.

### Acceptance cells (plan 2.2 pairs from a five-pair pilot; thresholds fixed now)

- **P1 (primary):** `lasso_default` (p = 4) public fit at 100k, baseline over K2d, lower bound at
  least **1.20** (projection 1.36 clears 1.20 × 1.10 = 1.32).
- **P2 (primary):** `lasso_default:p=20` public fit at 100k, lower bound at least **1.40**
  (projection 1.65 clears 1.54).
- **P3:** the derivative fit with `lambdas=None` at 100k. Its threshold is
  `floor_0.05(projection / 1.10)`, written into `k2d-stage1/RESULTS.md` before the pilot; if that
  is below 1.10 the cell is descriptive.
- **N1:** `lasso_default` at 10k, upper bound of K2d over baseline at most 1.10 (0.05 s floor);
  incremental stage RSS at most 1.05 (20 MiB floor) at 10k and 100k.
- **G3 (glmstar, descriptive with a docs consequence):** `l1_solver="glmstar"` against the new
  built-in solver on `lasso_default` at 100k, five pairs. If the glmstar arm is no longer faster
  (ratio of built-in over glmstar below 1.05 at the median), the user guide stops calling glmstar
  "a faster lasso path" and states the measured ratio, and whether to keep the option goes to Eric
  on a decision card after merge. K2d itself neither removes nor changes the option.
- **Descriptive:** three-arm lasso at 100k; p = 50 binary at 100k.

## Witnesses (fast suite)

- **Contract.** On the K2c fixture list (binary, lognormal weights, three-class, near-collinear,
  quasi-separated, rare arm, a constant column on one fold, zero weights, absent class, which
  refuses as today, p > n with ratio 1e-2, a grid ending at 0) and four-class: every positive
  penalty's `kkt_residual` at most `1e-12`; refusal status equal to a frozen test-side copy of
  today's solver; predicted probabilities within `1e-10` of that copy, coefficients within `1e-8`
  on the binary well-conditioned fixtures only. The frozen copy runs in the same process, so a
  library release moves both arms alike.
- **Strong rule.**
  - Positive control: on a constructed fixture the strong rule leaves out a coordinate that is
    active at the solution (counted by a test hook).
  - Mutation control: with the violator step disabled (monkeypatched to return the working set
    unchanged), the same fixture ends with a KKT residual above `KKT_TOLERANCE` and refuses.
- **Quadratic solve.** The subproblem's own KKT residual (gradient `g + HΔ`, intercepts included)
  is below its declared threshold on exit, on a fixture where a coordinate enters only after the
  sign-fixed solve is first tried. Mutation control: accepting the sign-fixed solve without its
  zero-coordinate check fails that test.
- **Line search.** On the quasi-separated fixture, a test hook confirms at least one halved step,
  and removing the halving (unit step forced) fails the contract witness there. Nonzero witness
  per CLAUDE.md: the halving branch must be shown to run.
- **Work guard (plan 2.2).** On a p = 20, n = 2,000 binary default-grid path, the count of
  full-data passes (linear-predictor evaluations plus Gram builds) is at most a bound fixed in
  stage 1, and the frozen copy's count of O(n) coordinate updates on the same path exceeds it by
  at least 10x.
- **Invariants** above, and the R glmnet comparisons of
  `tests/unit/test_ctmle_sequence_witness.py` (binary, weighted, multinomial) unchanged.
- **Audit of pinned fast tests** (K2c review 2 finding 15). Stage 1 lists every fast test that
  builds a positive-penalty lasso or derivative fit and asserts exact floats or selections, and
  says how each stays valid (the change is below its tolerance, or a fixture away from ties).
  No assertion is loosened after the fact; a test that fails is a finding.

## Order

1. Stage 1: port, share for the derivative fit, gate, list of studies, the bitwise check that
   lets K2c's margins stand, pinned-test audit, stratified pilot and the tolerances file (before
   the replay).
2. Design review of this plan (may run alongside step 1's port; its findings land before
   implementation review).
3. Implementation and witnesses; implementation review (Opus medium).
4. Acceptance pairs (P1 to N1, G3), replay, packet, acceptance review.
5. Any near-tie regeneration in a runner thread, before merge.
6. PR, merge on green, post-merge P1 check on main, progress and TRACKER, plans PR, merge line to
   the X106 lead thread.
