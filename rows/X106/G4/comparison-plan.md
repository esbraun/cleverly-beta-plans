# X106 part G4 comparison plan

Rev 1, 2026-11-20. Owner (implementation): cloud thread "Profile slow sensitivity and truncation
paths". Design review and implementation review: Opus medium subagents, each independent of the
implementer's context. Plan: `rows/X106/plan.md` rev 3, section 3.7 G4. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Harness and counting rules:
part A's (`rows/X106/A/comparison-plan.md`, "Harness" and "Counts and rules"), reused unchanged
except where this plan says otherwise.

Early start: plan 3.7 says G waits for Fix-15, X101 and X104. Fix-15 and X101 are merged; the X106
lead approved starting G4 before X104. G4 stays in the sensitivity modules
(`sensitivity/missingness.py`, `sensitivity/_tilt_targeting.py`, `sensitivity/marginal.py`) and
does not touch `validation/refute.py`. X104 (facades for effect curves, SNMM, dose response and
variable importance) is told before any file it touches is edited; none of the three files above is
expected to be one.

Baseline: cleverly-tmle main `8eafe154`, re-pinned to the branch point when the PR opens.
Candidate: branch `claude/project-thread-wagbtn`. Evidence: `rows/X106/G4/evidence/<date>/`.
Machine: the cloud class of part A (4 cores, 16 GiB, thread variables at 1), recorded in
`environment.json`.

## Profiles (stage 0)

Fixtures are the assessment's (`refuters/probe.py`), copied to `evidence/2026-11-20/fixtures.py`:
two covariates, binary treatment, logistic or linear learners, the probe's seed. The DR-TMLE fixture
adds `DRTMLE(estimands=["ate", "ey0", "ey1"], reduced_outcome_learner=LinearRegression(),
reduced_mechanism_residual_learner=LinearRegression())` (both guards, the default; the probe's
logistic outcome learner is a classifier, which the reduced regression slots refuse). Profiles are
`cProfile` runs (`prof.py`), with unprofiled times beside them.

### `tipping_gamma()` with missing outcomes

`sensitivity/missingness.py:1188`. 100k: the assessment stopped it at 50.6 s; on main it takes
**199 s profiled, 196 s unprofiled**. 10k: 20.4 s profiled. Default `use_ci=False`,
`estimand="ate"`, no crossing on this fixture, so the call is the baseline row plus one probe frame
of 1,025 unique tilts (the 257-point search grid and the 1,025-point transition grid over the same
[-8, 8]) and no root evaluations.

At 10k, 19.2 of 20.4 s is 1,024 calls of `targeted_tilt_estimates` (`_tilt_targeting.py:427`), one
per nonzero tilt, each a full tilted TMLE of the ATE (the psi the search reads is the targeted
tilt's estimate, so the solve is the analysis and cannot be skipped). Inside them:

| piece | 10k seconds | what it is |
| --- | ---: | --- |
| `solve_tilt` | 12.9 | 1,024 Newton solves, 3.8 s in its own body; `covariates` 9,808 calls (4.6 s) and `score` 6,880 calls (6.6 s) |
| per-call setup | 1.3 (own time of `targeted_tilt_estimates`) | `received` built by a Python list comprehension over every row, outcome scaling, `tilt_missingness` bounding, `_validation_weights`, bounded propensity, `column_stack` of the targeted regression, arm-weight arrays: all gamma-invariant, all rebuilt per tilt |
| `finish` (estimate assembly) | 3.2 | `make_estimate` with interval, Satterthwaite df and `curve_acceleration` (2.5 s) for the ATE and its two arm components |
| frame building | 0.4 | `frame_like` |

`solve_tilt` evaluates each iterate three times: the loop head scores `(q, p)` to test
convergence, then the Newton step recomputes the covariates at the same point and calls `score`
again, which recomputes them a third time. 9,808 covariate evaluations for 2,928 iterations
(1,024 initial points plus 2,928 updates would need 3,952).

### Continuous-outcome marginal sensitivity

`sensitivity/marginal.py:1268`, default `gamma=(1, 1.5, 2)`. 100k: the assessment stopped it at
82.3 s. Instrumented learner time (`time_marginal.py`, `marginal-timing.txt`): at 10k the call
takes 7.3 s, of which `QuantileRegressor(solver="highs")` is 5.4 s over 40 fits; at 30k 41.1 s, of
which the same 40 fits are 38.4 s (93%). Its time grows about as n^1.8, so 100k extrapolates to
roughly 350 s. The other candidates (boosted quantile, linear and boosted tail) take 1.9 s at 30k.
The 40 fits are 2 arms x 2 sides x 2 nontrivial Gamma x 5 folds; no two solve the same problem
(each has its own tau, sign and training rows). scikit-learn 1.9 already passes HiGHS a sparse CSC
constraint matrix (`QuantileRegressor.fit`), so no dense-matrix overhead is left to remove.

The cost is the LP itself. Changing the quantile learner, its solver, its options or warm starts is
the analysis change plan 3.7 puts out of G. What G can do without touching any fit: the four sides
of one Gamma (arm x upper/lower) are independent, seeded per side, and run serially today even
when the fit was made with `n_jobs > 1`.

### Guarded DR-TMLE truncation curve

`sensitivity/positivity.py:1421`, default grid (7 canned bounds plus the fitted pair, 8 pairs).
100k: fit 4.2 s, curve **26.8 s profiled**. 10k: fit 1.0 s, curve 10.8 s. At 100k:

| piece | seconds | what it is |
| --- | ---: | --- |
| reduced-regression refits (`DRTMLE.refit`, 64 calls, 960 learner fits) | 13.3 | the alternation refits `Q_r`, `g_{r,1}`, `g_{r,2}` against the current targeted pair at every outer step of every bound |
| `_close_at_frozen_reductions` | 4.2 | the final targeting at frozen reductions |
| mechanism, outcome and reduced fluctuations, scores | about 8 | `solve_bounded_mechanism`, `solve_fluctuation`, `score_scale`, `score_columns` |
| estimate assembly | under 1 | |

At 10k the per-fit overhead of scikit-learn validation and `inspect.signature` is visible (2 s of
10.8 s); at 100k it is under 1 s. Seven of the eight bounds on this fixture clip no unit (every
propensity lies in [0.25, 0.75]) and return the same estimate to the last digit; the one at 0.2
moves the ATE by 7e-7.

The only large saving in sight is to reuse one bound's retarget for another bound whose clipping
is inactive. That needs a proof that the retarget reads the bound pair only through clips that are
no-ops under both pairs. The DR-TMLE alternation reads `bounds` at 55 sites across
`estimators/targeting.py`, `estimators/reduced.py`, `estimators/drtmle.py`,
`fluctuation/reduced.py` and `fluctuation/mechanism.py`, some through `np.clip` and some through
flags and recorded fields, and the fluctuated mechanism `g*` can move below a bound at a later outer
step even when the initial `g` does not. Inactive clipping at the start therefore does not certify
equal results, and a run-time certificate would have to instrument every site. That is an
invariant across five modules for a diagnostic, and a missed site would silently return another
bound's numbers. **G4c is recorded as "assessed, no mode-E change in G"**: the refits are the
method (the docstring already says "budget it as refitting work", and part I and G2 price it), and
the reduced refits already run on the fit's `n_jobs` through `map_parallel`. Nothing in G4 changes
this path.

## G4a tilt sweep (mode E, bitwise)

Change, in `sensitivity/_tilt_targeting.py` and `sensitivity/missingness.py`:

1. **`solve_tilt` evaluates each iterate once.** One `evaluate(q, p)` returns the covariates,
   their received-arm rows, the column totals and the relative score. The loop tests convergence on
   it and the Newton step reads the same arrays; after the update it evaluates the new point once.
   The arithmetic of every array is the expression the old code used, in the same order, so every
   iterate, `n_iter`, `converged` and the final score are bitwise unchanged. Covariate evaluations
   per solve fall from `1 + 3 n_iter` to `1 + n_iter`.
2. **Gamma-invariant inputs built once per draw.** A `TiltInputs(result, repeat)` holds
   `received`, `observed`, the scaled outcome, weights, the bounded tilt mechanism, the fold list,
   the fit's validation weights, and lazily the targeted regression, the bounded propensity and the
   arm-weight arrays of each group or contrast key. Each is built by the expression the per-tilt code
   used. `received` replaces the per-row dictionary lookup with a sorted search over the arm codes
   that returns the same column index (`KeyError` on a code that is not an arm, as before). Nothing
   downstream writes into these arrays: `solve_tilt` copies through `np.clip` and `np.asarray`
   without in-place writes, the curve builders allocate their outputs, and the fold rescaling of the
   contrast columns happens inside the builder before the array is stored.
   `targeted_tilt_estimates(..., inputs=None)` builds a fresh one when none is passed, so its other
   callers are unchanged. `_tilt_payload` shares one dict of inputs (keyed by draw position) across
   its grid; `tipping_gamma` shares one across the baseline row, the probe frame and every Brent
   evaluation; `missingness_tilt` shares one across its grid.

Considered and not done:

- A psi-only path for `use_ci=False` (skipping `make_estimate`'s interval, df and acceleration,
  about 3.2 of 13.6 s at 10k after 1 and 2). The psi of a draw is cheap, but the reported psi is
  then combined by `median_estimates` over draws and, under `cv_evaluation`, by
  `_average_over_folds`; a psi-only path would need a second implementation of both rules to keep
  bitwise. Not worth a second copy of the combination rules.
- Vectorizing the probe grid across tilts (one solve over many gammas): each tilt has its own Newton
  path and stopping point, and a batched solve changes the BLAS reduction shapes, so it is not
  bitwise.
- Adaptive bracketing in place of the dense grid: changes which crossings are found (plan 3.7 and
  the assessment exclude it from E).

Expected dimensions: time per tilt falls by the duplicate covariate evaluations and the setup;
memory unchanged (the shared inputs are arrays every solve already held). Prototype: 10k 20.4 s to
13.6 s profiled; 100k 196 s to 126.5 s unprofiled (one run each, not acceptance evidence).

Entry points and cells:

- Acceptance: public `tipping_gamma(result)` at 100k on the probe fixture (stage `tipping_gamma`),
  lower 95% bound of the wall ratio at least **1.25** (prototype about 1.55).
- Descriptive: `missingness_tilt(result)` (default 9-point grid) at 100k, 3 pairs;
  `tipping_gamma` at 300k, 1 pair (the baseline extrapolates to about 10 minutes per call). 1m is
  not run: the baseline extrapolates to over 30 minutes per call, past the 90-minute runner rule for
  any paired count; the descriptive 300k pair shows the scaling.
- Nonregression: `tipping_gamma` at 10k, upper 95% bound of candidate over baseline at most 1.10
  (0.05 s floor), and the plan 2.2 incremental stage RSS limit at 10k.
- Budgets: 600 s at 100k (the baseline is about 3 to 4 minutes), 1,800 s at 300k, 120 s at 10k.
  The part A harness budget of 120 s at 100k is raised for this cell because the baseline
  completes in about 196 s; declared here before runs.
- Sentinel: the code hash of `solve_tilt` and of `targeted_tilt_estimates` (both change).

Witnesses (fast suite, `tests/unit/test_tilt_sweep_reuse.py`, written with the prototype):

- `solve_tilt` against the pre-G4 loop kept verbatim in the test, byte for byte on outcome,
  mechanism, `n_iter`, `converged` and score, over K = 2 and 3, J = 1 to 3, tolerances 1e-10,
  1e-12 and 0 (the last never converges and runs all 200 steps).
- Work guard: `expit` calls in one solve equal `1 + 3 n_iter` (old: `1 + 5 n_iter`), a
  deterministic count the baseline exceeds.
- Shared against fresh inputs at five tilts, every estimate's psi, influence-curve bytes, standard
  error and interval bytes, on four constructions: the conditional contrasts and ratios with `par`
  and `ey_obs`; `cv_evaluation=True` (fold-rescaled contrast columns); three arms with a declared
  nonuniform direction; `repeats=2`.
- Mutation control for the per-draw key: draw 0's inputs read on draw 1 change the estimate.
- `received` equals the per-row lookup on a three-arm fit, dtype included.
- One `TiltInputs` per draw for a whole `tipping_gamma` search with a crossing.
- Public equivalence (evidence, `equiv_tilt.py` at n = 2,000, both arms): six fits (binary
  cross-fitted, the full contrast set, continuous in sample, three arms, fold-evaluated, three
  repeats), each digest covering the `missingness_tilt` frame bytes, `tipping_gamma` under the
  default, a declared direction, a nonzero null, conditional estimands and `use_ci=True`, and the
  warning set. All six digests are identical across arms (`eq-*-2k.txt`). The acceptance run
  repeats the digest at every timed cell.

Studies: bitwise, so no study moves and none is regenerated (plan 2.4).

## G4b marginal sides on the fit's `n_jobs` (mode E, bitwise)

Change, in `sensitivity/marginal.py` `_draw_sides`: the per-side work of the continuous outcome
runs through `utils.parallel.map_parallel(..., n_jobs=result.estimator.n_jobs)`, the helper the
fit and the reduced refits already use, which returns values in payload order and replays each
task's warnings in task order at every `n_jobs`. Each side is a pure function of its arrays, its
learners (fresh instances per side, seeded per side by `seed_unset`) and `seed`; no side reads
another's output. The binary sides are closed forms and stay serial. At the default `n_jobs=1`
the code path is the serial loop it was. What remains expensive: the LP per fit, and with fewer
cores than sides the speedup is bounded by the core count; with 2 arms and both sides wanted the
ceiling is 4 per Gamma.

Not done: parallelizing inside a side over folds and candidates (finer tasks, more pickling of
the covariate matrix per task, and nested `n_jobs` with the learners' own threads); any change of
quantile learner, solver, solver options or warm start (analysis change, out of G).

Entry points and cells (both arms called identically with `n_jobs=4` on the fit, the baseline
ignoring it in this call):

- Acceptance: public `marginal_sensitivity_bounds(result)` on the continuous probe fixture
  refitted with `n_jobs=4`, at 30k (baseline about 41 s), lower 95% bound of the wall ratio at
  least **1.5** (expected 2.5 to 3.5 on 4 cores).
- Descriptive: 100k, 1 pair (baseline about 350 s, the cell the assessment stopped).
- Nonregression: 10k at `n_jobs=1`, upper bound at most 1.10 (0.05 s floor); incremental stage RSS
  at `n_jobs=4`, 30k, reported (worker processes are counted by the process-tree poll), limit 1.5
  of baseline with the reason that each worker holds its side's arrays.
- Budgets: 300 s at 30k, 900 s at 100k, 120 s at 10k.
- Sentinel: code hash of `_draw_sides`.

Witnesses (fast suite, added to `tests/unit/test_tilt_sweep_reuse.py` or a sibling module):

- Bitwise bounds frame at `n_jobs=1` and `n_jobs=2` on a small continuous fit with weights, one with
  missing outcomes, and an `estimand="ey1"` call (one side per bound), each against a reference
  computed by calling `_continuous_side` serially in the test.
- Warning order: a side that warns (a learner that emits a `ConvergenceWarning`) yields the same
  recorded warnings at `n_jobs=1` and `2`.
- Mutation control: a reference that swaps two payloads (sides returned out of order) differs.
- Public equivalence (evidence, `equiv_marg.py` at n = 4,000): three fits, frame digests equal for
  baseline `n_jobs=1`, candidate `n_jobs=1` and candidate `n_jobs=3` (`marginal-timing.txt`).

Studies: bitwise, none moves.

## G4c guarded DR-TMLE truncation curve

Assessed, no change (see the profile above). Recorded in the acceptance packet with the profile.

## Counts, harness, rollback

As part A: 5-pair pilot per acceptance and nonregression cell, n from the plan 2.2 rule (at least
7, REVISE above 30), seeded arm order per pair, fresh subprocess per arm, `PYTHONPATH` per
worktree, imported path and HEAD recorded, sentinels read back. Timings run on the cloud class in
this thread when a cell's whole count fits in 90 minutes; the 100k G4a acceptance cell at about 10
pairs of 3 to 4 minutes for both arms runs in a run-only runner thread if the pilot sets n above 7.
Rollback: G4a and G4b are independent commits; a component whose acceptance cell fails is reverted
from the PR and recorded as such.
