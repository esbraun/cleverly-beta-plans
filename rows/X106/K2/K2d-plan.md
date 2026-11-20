# X106 part K2d comparison plan: rewrite the built-in L1 solver

Rev 2, 2026-11-20. Rev 2 adopts every finding of [design review 1](K2d-design-review.md)
(REVISE: 5 major, 8 minor, 2 nit); the table at the end maps each finding to its fix. The review
asked for a second Opus medium review of the replay and tolerance sections only. Owner (planning
and implementation): cloud thread "Speed up C-TMLE candidate search". Design reviews: Opus medium
subagents, independent of the implementer's context.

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

**The replay rule is K2c's in-call design, with the old solver as the reference arm.**

1. **Arms.** Baseline: main `4fca3008` (today's built-in solver), in its own worktree. Candidate:
   the K2d head, in its own worktree. Both under the 2.2 isolation rule (each arm's worktree on
   `PYTHONPATH`, `cleverly.__file__` and HEAD recorded, sentinel read back, refusal on mismatch).
   **In-call reference.** In the candidate arm the harness wraps `penalty_path` for **every**
   caller (C-TMLE, `cv_penalty` and `L1Logistic.fit`, review finding 1). On each call it also
   solves the same inputs with the reference solver: main's `_l1_logistic.py` at `4fca3008`,
   loaded under a private module name from the baseline worktree, with its blob hash recorded. It
   returns the new path to the study and calls K2c's `_measure(fast=new, slow=reference)`
   unchanged, which records per call the largest probability and gradient change, the coordinates
   whose membership differs (`flips`) and each flipped coordinate's reference margin
   (`flip_margin`) (`k2c-replay/replay.py:104-150`). The study therefore runs exactly as it would
   on the K2d head, and every fold-level active-set flip is seen, including those that leave the
   `path` union unchanged and those inside derivative fits (finding 2). The judge's rules then need
   no change (`judge.py:110-138`).
2. **Studies.** The rows and studies of the K2c replay:
   - C-TMLE candidate sequences: `canonical_ctmle_sequences.py`, `ctmle_sequence_properties.py`,
     the lasso cells (the `multi_arm` three-class pair included) and the `binary_learners` cells
     whose propensities come from `L1Logistic(penalty > 0)`;
   - patience on the cross-validated path: `canonical_option_patience.py`,
     `option_patience_properties.py`, lasso under patience and the `lc2_learners` stream;
   - C-TMLE derivative: `canonical_ctmle_derivative.py`, `ctmle_derivative_laws.py`,
     `ctmle_derivative_properties.py`, every cell that reads the path (the declared-learner cells
     do not, `canonical_ctmle_derivative.py:315`). `ctmle_derivative_dr_pilot.py` stays excluded,
     as in K2c (its rows are not on the grid).
   K2c's margin pass and replay covered only the C-TMLE path keys. Its harness ran `L1Logistic`
   unmeasured, so `binary_learners` (800 keys) and `lc2_learners` (1,600 keys) show `paths: 0` in
   `k2c-replay/pilot/project.json` and have no margins and no replayed key (finding 1). Stage 1
   reruns `project` with the all-callers wrapper and confirms the list against its `paths` column
   as well as the manifests and the validation grid; the packet states any difference.
3. **Baseline rows and margins.** For the C-TMLE path keys, K2c's margin pass on the built-in arm
   (38,570 keys, `evidence/k2c-replay/run/margins.jsonl.gz` plus `run-three-class/`, at
   `69d4eff`) supplies the baseline rows and the decision margins. They hold for the K2d baseline
   because the built-in path is the same code at `69d4eff` and `4fca3008`: K2c-2 changed
   `_l1_logistic.py` only in the glmstar branch, an import and the fallback warning, and
   `ctmle.py` only in an option message and a docstring (the design review checked the diff and
   the NumPy 2.5.4 and SciPy 1.18.1 versions of the margin-pass environment). Stage 1 confirms it
   on five keys per study, both commits in one venv, every study row and record bitwise; if any
   differs, the margin pass reruns on `4fca3008` in a runner thread.
   The baseline worktree arm runs fresh for every key K2c has no margin row for: all 2,400 keys of
   the two learner cells (about 25 CPU-minutes per arm; their margins come from this run's
   instrumented baseline) and K2c's 30 pilot keys, which K2c excluded from its margin pass
   (`replay.py:440`, finding 12).
   Margin definitions are K2c's: risk gaps to the runner-up, `λ − |g_j|` for a zero coefficient and
   `|b_j| · c_j` for a nonzero one (gradient units, from the in-call reference for active-set
   flips), the patience gap. Flips in the final step, the patience stop or the constructed path
   have no measured margin and are REVISE, never near ties (`judge.py`, `_measured_flip`).
4. **Tolerances, declared before the replay, on the implementation head after implementation
   review** (finding 3; K2c review 3 finding 12). If solver code changes after they are set and
   before the replay, they are measured again. By K2c's steps 3 and 4: δ and each tolerance is 10
   times the largest change measured on the fixtures and on the pilot, in its own units; δ only from
   quantities at fixed decisions (the in-call gradient and probability changes, and risk changes at
   fixed candidate indices), estimate and SE tolerances only from pilot keys whose every decision
   agrees, each with K2c's floor of `1e-12`.
   **Pilot strata** (K2c's 1,451 exceedances tracked these factors, `K2c-acceptance.md`, "Two
   contributing factors"), each with ten keys drawn with seed `20261120` from the path keys of
   that stratum:
   - derivative keys by the chosen pair's smaller penalty: below `1e-4`, `1e-4` to `5e-4`, above
     `5e-4` (three strata);
   - derivative treatment-correct (misspecified outcome) cells;
   - three-class derivative cells;
   - cross-fitted derivative cells;
   - keys with a glmstar-polished path in K2c (a marker of hard paths);
   - lasso cells, patience cells, and each of the two learner cells (four strata).
   That is about 110 keys. A pilot key that is also in the replay set is judged as a replay key as
   well (it can still set a tolerance only if every decision agrees), as K2c's flipped pilot keys
   were.
   **Cap.** Each declared tolerance (10 times the measured change) may not exceed K2c's declared
   tolerance for the same quantity (`evidence/k2c-replay/pilot/tolerances.json`: active-set δ
   `1.02e-9` gradient units, risk δ `4.5e-8`, estimate `1.12e-9`, SE `2.98e-11`). The cap is only
   K2c's declared contract, not a measure of glmstar's accuracy (glmstar exceeded it on 1,451
   keys); a declared tolerance above it is REVISE before the replay. Stage 0's path agreement
   (probabilities within `2.1e-13`, coefficients within `2.3e-12`, `k2d-stage0/stress.log`) puts
   the expected tolerances orders of magnitude below the caps.
5. **Replay set and what must match.** Every margin key within the K2d δ of a decision; 50 keys
   per study drawn with seed `20261121`; the first key of every path-reading cell; every key the
   K2c replay refit (14,861, its 1,451 exceedances among them); all 2,400 learner-cell keys; and
   K2c's 30 pilot keys. Each key runs the candidate arm (with the in-call reference) and is compared
   with its baseline rows.
   Must match: exact keys, row counts and row labels (`estimand`, `cell`, `property`); every
   discrete output of the K2c M1 table (null shortcut, every fold path's active set through
   `flips`, the `path` union, every pass's argmin and `selected`, `final`, `stopped_at`, the
   patience stop, `cv_penalty`'s chosen index and the derivative pair, refusal status and text);
   every derived threshold decision a row carries (finding 12): for each row with a truth or a
   critical value in the study's row schema, the coverage or rejection indicator on both arms, a
   flip classed like a decision flip with its margin the baseline distance to the threshold in
   estimate units (stage 1 lists the studies whose rows carry these); estimates and SEs within the
   item 4 tolerances.
   **Harness changes, test-only, in `evidence/k2d-replay/`** (copied from `k2c-replay/`): the
   all-callers wrapper and in-call reference of item 1; `judge.py` reports a row-count or label
   mismatch as REVISE instead of raising (`judge.py:120` zips with `strict=True` today); the
   threshold indicators above. `selftest.py` gains controls that the judge classes (a) a planted
   coordinate flip inside one fold path that leaves the `path` union unchanged, by its margin;
   (b) a planted estimate change above tolerance; (c) a planted coverage-indicator flip; (d) a
   row-count mismatch as REVISE.
   **Runner thread.** The replay (about 17,000 keys with in-call reference solves) is well over 90
   minutes, so it goes to a run-only runner thread through a coordinator brief (plan 2.2); the
   pilot and the learner-cell baseline runs may run in this thread.
6. **Outcomes.**
   - Every key matches: the change is result-neutral under **plan 2.4's replay rule** (the basis
     for not regenerating, against `testing-strategy.md:72`'s default; the packet and PR cite it and
     record the selected studies and the replay as `testing-strategy.md:81` asks). No study
     regenerates, and nothing goes in `tests/canonical/provenance-revisions.md` (only Python module
     hashes move, which no test gates).
   - A flip with margin inside δ is a near tie. The study holding that key **regenerates only if a
     recorded output moves** (`selected`, `final`, `stopped_at`, the `path` union, the derivative
     pair, a refusal, or a row outside tolerance), in a runner thread before merge, and the packet
     names it (finding 7). A fold-level flip inside δ with every recorded output equal and the rows
     within tolerance is a reported near tie, as in K2c.
   - A flip with margin above δ, any flip without a measured margin, or a threshold-indicator flip
     with margin above the estimate tolerance, is REVISE: a defect to fix before merge.
   - **An estimate or SE outside tolerance with no flip** is resolved by a rule declared now, not
     after the fact (K2c accepted 1,451 such keys by explanation). It is *explained* only if (a)
     every in-call path change on that key is within the declared probability and gradient δ, and
     (b) the estimate change is at most `1e-6` of that row's baseline SE and the SE change at most
     `1e-6` relative. Explained keys are counted and reported, with their cells. Anything else is a
     defect, and the change does not merge until it is fixed or the plan is revised and reviewed.
7. **The glmstar arm.** `l1_solver="glmstar"` re-solves with the built-in `_solve`, and its
   documented agreement (estimates within `8e-8`, SEs within `6e-9`, no decision flips over 14,861
   replicates, `docs/technical-reference/collaborative-tmle.md:356-363`) was measured against the
   old built-in solver. On every key with no K2d flip, decision equality is transitive and the
   numeric bounds add, so glmstar against the new solver flips no decision there and differs by at
   most the K2c bound plus the K2d maximum. On any key where K2d has a near-tie flip, the glmstar
   arm is rerun against the new solver (finding 14). The reference's sentence is reworded to name
   the solver it compared against, and the figure changes only if the sum changes its rounded
   value. The glmstar witness's polish counts (`tests/unit/test_l1_glmstar.py`) are rechecked,
   since polish now runs the new solver.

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
  proximal Newton solver of stage 0, in `_l1_logistic.py`. One solver serves `penalty_path`
  (including the glmstar polish at `_l1_logistic.py:760`) and `L1Logistic(penalty > 0)`. `_solve`
  gains a keyword `previous` (the previous penalty, `None` for a cold start).
- **Keep** `_mle`, `_hessian_parts`, `Problem.objective`, `_kkt`, `_smooth_gradient`, `_moved`,
  `_bounded`, `null_start` and the `_Problem` arrays byte-identical, so `_mle` stays bitwise
  (K2c invariant). `_hessian_parts` stays only for `_mle`. `_CURVATURE_FLOOR`, `_MAX_SWEEPS`,
  `_MAX_OUTER` and `_MAX_ROUNDS` go with the code that reads them (no-compatibility rule).
- **Working set and cold start.** Warm: the active set plus the sequential strong rule
  `|g_j(λ_prev)| ≥ 2λ − λ_prev`. Cold (no previous penalty: the first penalty below the null
  gradient, a declared pair solved cold, `L1Logistic`'s one-value grid, and the glmstar polish,
  which starts from glmstar's point): the active set plus every coordinate with `|g_j| ≥ λ` at the
  start point, the rule stage 0 measured (`pn3.py:164`). The basic strong rule `2λ − λ_max` is not
  used: below `λ_max / 2` it screens nothing (finding 10). After every accepted step the working
  set grows by every KKT violator, so neither rule can leave a violator out of the final solution.
- **Working-set memory.** Each working-set change copies `z[:, W]` (n by |W|, F-ordered), and each
  Gram build makes one n by (|W| + 1) scaled copy, or for K > 2 one n by (|W| + 1) temporary per
  class block. At p = 20 and 100k that is about 17 MiB each, against today's stacked design of the
  active columns; the p = 50 cell bounds it (gates).
- **Acceptance and refusal.** The stored `L1Fit.kkt` is recomputed by the unchanged
  `problem.kkt` (`_kkt`), and a solution is accepted only when that value is at most
  `KKT_TOLERANCE`. A penalty that fails raises today's `L1ConvergenceError` with today's text. There
  is no fallback to the old algorithm: the fixture witness and the replay's refusal column show no
  new refusal, and a dormant second solver would carry code no study exercises.
- **Quadratic subproblem stop rule.** The coordinate sweeps stop on the subproblem's own KKT
  residual over every working coordinate, intercepts included (the gradient `g + HΔ`, with the
  penalty term on nonzero coefficients and the `max(0, |·| − λ)` form on zeros), at most
  `max(1e-3 · r, 1e-16)`, where r is the outer KKT residual at the current point (finding 5). The
  sign-fixed linear solve on the nonzero set is accepted only when its signs agree, the zero
  coordinates meet their condition, **and** the free coordinates are stationary to the same
  threshold, `max |g_free + (HΔ)_free + λ s_free| ≤` threshold (finding 6): in the symmetric
  multinomial system the free block is singular along each covariate's shift across classes, and
  `lstsq` can return a point that does not solve an inconsistent system.
- **Iteration caps.** A per-penalty cap on proximal Newton steps (100) and on quadratic sweeps
  (10,000), each ending in the KKT acceptance test above, so a cap can only produce today's
  refusal, never an unchecked solution.
- **Multinomial gauge.** The symmetric parameterization leaves a common intercept shift free, and
  for an even number of classes the class-level coefficients need not be unique (the review found
  12 class-level membership differences at about `1e-13` on four-class fixtures). Intercepts may
  differ from main by a common shift, and for even K the contract compares predictions and the
  covariate-level `path` only, not class-level membership (module docstring,
  `_l1_logistic.py:19-21`). No registered cell has K = 4.
- **Docs.** The module docstring, `docs/technical-reference/collaborative-tmle.md` ("The solver
  has a residual contract") and the `l1_solver` docstrings say what the solver now is. The glmstar
  speed sentence (`docs/user-guide/methods-learners.md` "A faster lasso path") is rewritten to the
  measured state (see gates, G3). Prose procedure and ledger, and `nox -s docs`, as CLAUDE.md
  requires.
- **Determinism.** Three runs of the new solver in one process are bitwise equal, binary (the
  `dsyrk` Gram) and three-class, as K2c stage 0's `determinism.py` checked for the old one; in the
  stage-1 evidence and as a fast witness.
- **Why NumPy and SciPy, not a library.** K2c's survey
  (`evidence/2026-11-18/k2c-libraries/SURVEY.md`) found no maintained compiled glmnet binding that
  is permissively licensed and covers the weighted symmetric multinomial objective on every
  supported OS and Python; glmstar (GPL-2.0-only, about 390 MB of dependencies) stays the opt-in
  compiled path. The default keeps no new dependency.
- **Rollback.** Revert the cleverly-tmle PR. If a near-tie regeneration merged with it, the revert
  also restores those studies' artifacts, since they are in the same PR.

## Invariants kept bitwise

K2c's invariant section holds. Its witnesses were K2c-1 items and were never written, because
K2c-1 was withdrawn (finding 4), so K2d **adds** them, in one new module
`tests/unit/test_l1_solver.py` that also holds the frozen copies the contract witness needs:
- `_Problem.z`, `_standardization`, `_null_gradient`, `default_penalty_grid` and
  `check_penalty_grid` bitwise: `grid[0] == _Problem(...).null_gradient()` on binary, weighted and
  three-class fixtures, and the mutation control that C-ordering `_Problem.z` fails it on at least
  one of 20 seeded fixtures.
- `_mle` bitwise at run time against a frozen test-side copy of today's `_mle` and its helpers, on
  binary, weighted and three-class fixtures, so penalty 0, the sensitivity refit and derivative
  pairs ending at 0 keep their bits. A library release moves both sides alike.

## Gates

### Stage 1 (before implementation is reviewed)

On the K2d baseline, with the prototype ported into the module behind a private switch for the
measurement only:
- **Share.** s of the public 100k fit, measured again at `4fca3008` with three runs each (K2c's
  0.358 and 0.526 were one run each, finding 8): `lasso_default` (p = 4), `lasso_default:p=20`, and
  the derivative fit with `lambdas=None` (the `cv_penalty` reader; the K2 harness gains a
  `derivative_cv` case).
- **Projection.** Fit ratio `1 / (1 − s (1 − 1/r))`, with r the five-run median path ratio of the
  port **including** the production `_kkt` recomputation of each stored residual (pn3 left it out;
  a ratio of 3.3 instead of 4 projects P1 at 1.33).
  Stage 0's r near 4 projects 1.36 at p = 4 and 1.65 at p = 20.
- **Margin.** Each primary claim's projection must clear its threshold by 10% (the K2c rule,
  primary claims only). Nonregression cells only must not regress: a projected ratio at or below
  1.00.
- **Partial gate.** A primary claim whose projection misses its margin becomes descriptive. K2d
  proceeds if at least one of P1 and P2 clears, and is withdrawn before any replay only if neither
  does; the packet says which.
- **Controls fire on the port** (finding 5). Before the witnesses are written, stage 1 shows each
  positive control firing on the port and records the hook counts in `k2d-stage1/`: the planted
  line-search overshoot, the strong-rule fixture, the quadratic stop rule and the work guard's
  counts.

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
- **N2:** binary p = 50 lasso public fit at 100k, incremental stage RSS at most 1.05 (20 MiB
  floor), the widest working set in the cells (finding 9).
- **G3 (glmstar, descriptive with a docs consequence):** `l1_solver="glmstar"` against the new
  built-in solver on `lasso_default` at 100k, five pairs. If the glmstar arm is no longer faster
  (ratio of built-in over glmstar below 1.05 at the median), the user guide stops calling glmstar
  "a faster lasso path" and states the measured ratio, and whether to keep the option goes to Eric
  on a decision card after merge. K2d itself neither removes nor changes the option.
- **Descriptive:** three-arm lasso at 100k; p = 50 binary wall time at 100k; `lasso_default` at
  300k and 1m, one pair each (the plan 2.2 ladder; the review ran the prototype at 1m in 15.6 s).

## Witnesses (fast suite)

- **Contract.** On the K2c fixture list (binary, lognormal weights, three-class, near-collinear,
  quasi-separated, rare arm, a constant column on one fold, zero weights, absent class, which
  refuses as today, p > n with ratio 1e-2, a grid ending at 0) and four-class: every positive
  penalty's `kkt_residual` at most `1e-12`; refusal status equal to a frozen test-side copy of
  today's solver; predicted probabilities within `1e-10` of that copy, coefficients within `1e-8`
  on the binary well-conditioned fixtures only. The frozen copy runs in the same process, so a
  library release moves both arms alike.
- **Strong rule.** Stage 1 constructs and commits a fixture where the rule leaves out a
  coordinate that is active at the solution (on the stress fixtures it missed none in 990
  penalties, because the grid ratio of about 1.1 makes `2λ − λ_prev` nearly inclusive), for
  example a declared two-value grid with a large ratio and a covariate whose gradient grows
  between the penalties.
  - Positive control: a test hook counts at least one such coordinate on that fixture.
  - Mutation control: with the violator step disabled (monkeypatched to return the working set
    unchanged), the same fixture ends with a KKT residual above `KKT_TOLERANCE` and refuses.
- **Quadratic solve.** Its stop rule is the subproblem KKT residual (the change section), so the
  witness tests the rule the code uses: on exit, on binary, three-class and four-class fixtures,
  the residual is at most `max(1e-3 · r, 1e-16)` unless the sweep cap ended it. Mutation controls:
  (a) accepting the sign-fixed solve without its zero-coordinate check, and (b) without its
  free-coordinate check, each fail that test on a fixture stage 1 commits where it fires.
- **Line search, tested directly** (the prototype halved no step on any path fixture). From a
  quasi-separated point, plant a direction known to overshoot (eight times the Newton direction);
  assert the step halves and the accepted objective does not rise beyond the `64 ε` allowance. The
  mutation (always accept the unit step) fails that assertion. The control is not tied to the path
  contract.
- **Four-class.** The contract witness includes four-class fixtures, compared on predictions and
  covariate-level membership only (the change section).
- **Work guard (plan 2.2).** Both solvers counted in one unit, n-length column operations (a
  linear-predictor or gradient pass over |W| columns counts |W|, a Gram build over |W| + 1 columns
  counts (|W| + 1)(|W| + 2)/2, a coordinate update counts 1), on a p = 20, n = 2,000 binary
  default-grid path. The bound is the stage-1 count of the implementation times 1.25, and the
  frozen copy's count on the same path must exceed the bound at least 10 times (finding 11).
- **Determinism.** Three runs bitwise equal in one process, binary and three-class.
- **Invariants** above, and the R glmnet comparisons of
  `tests/unit/test_ctmle_sequence_witness.py` (binary, weighted, multinomial) unchanged.
- **Audit of pinned fast tests** (K2c review 2 finding 15). Stage 1 lists every fast test that
  builds a positive-penalty lasso or derivative fit and asserts exact floats or selections, and
  says how each stays valid (the change is below its tolerance, or a fixture away from ties).
  No assertion is loosened after the fact; a test that fails is a finding.

## Order

1. Second design review (Opus medium) of the replay and tolerance sections of rev 2.
2. Stage 1: port, shares (three runs), gate, controls firing on the port, `project` with the
   all-callers wrapper and the study list, the bitwise check that lets K2c's margins stand, the
   pinned-test audit.
3. Implementation and witnesses; implementation review (Opus medium).
4. On the reviewed head: stratified pilot and the tolerances file; learner-cell and pilot-key
   baseline runs; then the replay in a runner thread. Acceptance pairs (P1 to N2, G3) in this
   thread while the replay runs (no tests during timing). Packet, acceptance review.
5. Any near-tie regeneration in a runner thread, before merge.
6. PR, merge on green, post-merge P1 check on main, progress and TRACKER, plans PR, merge line to
   the X106 lead thread.

## Note: K2c-2's record fields and the J2 post-merge check (2026-11-20)

J2's post-merge bitwise harness found `survival_ctmle` not bitwise between `8e339be` and
`4fca3008`. The cause is K2c-2's four new fields on the C-TMLE selection record (`l1_solver`,
`l1_polished`, `l1_fallbacks`, `l1_fallback_reasons`), which J2's digest hashes by field name. Rerun
of J2's `bitcells.py` on `survival_ctmle` at both commits in one venv: result digests `9a3e9179`
and `cce3e142` as shipped; with those four fields skipped, `9a3e9179` on both. Summary, warnings and
every estimate are bitwise equal. The default path did not move; it is a declared record-schema
change of K2c-2.

## Design review 1: findings and fixes

| finding | fix in rev 2 |
| --- | --- |
| 1 (major) `L1Logistic` cells never replayed | all-callers wrapper; all 2,400 learner-cell keys replayed, baseline run fresh; stage 1 confirms the list against `project.json` `paths` (Mode and replay rule, items 1 to 3, 5) |
| 2 (major) two worktrees lose the active-set check | in-call reference solver (main's module at `4fca3008`) inside the candidate arm with K2c's `_measure` unchanged; baseline worktree for rows; selftest control for a fold flip hidden from the union (items 1, 5) |
| 3 (major) cap premise, ambiguity, strata, overlap, timing, exceedance | cap on the declared tolerance, reason restated; eleven pilot strata; overlap rule; tolerances on the reviewed head, remeasured on solver change; exceedance resolution declared (items 4, 6) |
| 4 (major) invariant witnesses never written | added in `tests/unit/test_l1_solver.py` (Invariants kept bitwise) |
| 5 (major) controls that cannot fire | controls shown firing on the port in stage 1; line search tested directly; strong-rule fixture constructed; quadratic stop rule is the subproblem KKT residual (Gates, Witnesses, The change) |
| 6 (minor) sign-fixed solve, four-class | free-coordinate stationarity check; four-class fixtures; even-K contract on predictions and covariate `path` (The change, Witnesses) |
| 7 (minor) regeneration too broad | regenerate only when a recorded output moves (item 6) |
| 8 (minor) thin P1 margin, partial gate | s remeasured with three runs; r includes `_kkt`; partial-gate rule (Gates) |
| 9 (minor) memory and ladder | working-set memory sentence; N2 p = 50 RSS cell; descriptive 300k and 1m (The change, Gates) |
| 10 (minor) cold rule, polish start | one cold rule (`|g_j| ≥ λ`), used by the polish; `_solve(previous=...)` (The change) |
| 11 (minor) work-guard units | one unit, n-length column operations; bound 1.25 times the stage-1 count (Witnesses) |
| 12 (minor) harness details | row-count and label mismatch is REVISE; K2c's 30 pilot keys replayed; threshold indicators compared (items 3, 5) |
| 13 (minor) procedure fields | rollback, library alternatives, runner thread, determinism, `nox -s docs` (The change, item 5, Witnesses) |
| 14 (nit) glmstar transitivity | holds on keys with no K2d flip; glmstar rerun on flipped keys; reference names its solver (item 7) |
| 15 (nit) basis for not regenerating; `_MAX_ROUNDS` | plan 2.4 cited with `testing-strategy.md:72, 81`; `_MAX_ROUNDS` listed (item 6, The change) |
