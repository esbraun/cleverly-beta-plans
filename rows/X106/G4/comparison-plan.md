# X106 part G4 comparison plan

Rev 2.1, 2026-11-20. Rev 2.1 adopts the re-review's findings R1 to R6 (all three components
READY). Rev 2 adopts every finding of [design review 1](design-review.md) (3 major,
8 minor, 5 nits; G4a READY, G4b REVISE, G4c REVISE); the finding numbers are cited where each
change lands. Rev 1 is in git history. Owner (implementation): cloud thread "Profile slow sensitivity and truncation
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
bound's numbers.

One level down there is an exact saving the whole-retarget argument does not cover (3). The
reviewer counted, on the baseline at n = 5,000, 2,190 `fit_learner` calls for 562 distinct
(learner, X, y, weights) problems: 262 problems are fitted seven times, once per bound that clips
no unit. A memo of learner fits keyed on the learner's parameters and the bytes of its inputs would
skip about 74% of the fits, without any clip certificate. (Rev 1's "960 learner fits" counted
`fit_on_rows` calls inside `run_fold` at 100k, where the alternation converged in fewer outer
steps; the reviewer's count covers every `fit_learner` call at 5k, including the primary
closures.)

Decision: **not adopted in G4; G4c is recorded as "assessed, no mode-E change in G"**, with these
numbers. The memo is exact only if a learner fit is a pure function of (learner parameters, X, y,
weights). The package declines that assumption by design (`assessment.py:6118-6124`: "a learner's
nested splitter or a user callback can read global state"), which is why no assessment memoizes
refits today. Making the memo exact would need an allow-list of learners known to be pure, and
the learners a real guarded DR-TMLE uses for its reduced regressions (Super Learner libraries,
user learners) are the ones that cannot be listed. On this plan's own fixture, whose reduced
learners are `LinearRegression`, an allow-list would save about half the curve (refits are 13.3 of
26.8 s at 100k), so the saving is real for simple learners and absent for the learners that need it
most (R2). An unseeded stochastic learner admitted by mistake would also
change its global random-number consumption and therefore every later draw. Adopting the memo is
a change to that package decision, not an implementation detail of a diagnostic, so it is put to
Eric as a question rather than decided here. Owner: this thread asks it in its result message and
records it in `rows/X106/G4/acceptance.md` under "Open questions"; trigger: Eric's answer. A yes
opens a G4d component (allow-list, key, retained-model memory bound, the reviewer's witnesses) under
this plan's rules; a no closes it (R2). The reduced refits already run on
the fit's `n_jobs` through `map_parallel`, and the docstring already tells the user to budget the
curve as refitting work (part I and G2 price it).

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
   Every stored array is a read-only view (`view.flags.writeable = False`; the caller's base array
stays writable), so a write by any later edit raises at once instead of contaminating later tilts
(8). `targeted_tilt_estimates(..., inputs=None)` builds a fresh one when none is passed, so its other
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

Expected dimensions: time per tilt falls by the duplicate covariate evaluations and the setup.
Memory (7): with one draw the shared inputs are arrays every solve already held. With R draws every
draw's inputs stay alive for the whole sweep, because the sweep loops over gamma outside and draws
inside; at K = 2 and the ATE that is about 97n bytes per draw (received 8n, observed n, scaled 8n,
mechanism 16n, regression 16n, propensity 16n, arm columns 32n), plus 16n per extra group or
contrast key and 8n of folds under `cv_evaluation`. Bound: at most 97n R + 16n R per extra key
bytes above the baseline peak, about 400 MB at 1m with five draws. A descriptive incremental-RSS
cell with `repeats=3` at 100k reports it. Prototype: 10k 20.4 s to
13.6 s profiled; 100k 196 s to 126.5 s unprofiled (one run each, not acceptance evidence).

Entry points and cells:

- Acceptance: public `tipping_gamma(result)` at 100k on the probe fixture (stage `tipping_gamma`),
  lower 95% bound of the wall ratio at least **1.25** (prototype about 1.55).
- Descriptive: `missingness_tilt(result)` (default 9-point grid) at 100k, 3 pairs;
  `tipping_gamma` at 100k with `repeats=3`, 1 pair, incremental stage RSS reported against the
  bound above (7); `tipping_gamma` at 300k, 1 pair (baseline about 10 minutes); `tipping_gamma` at
  1m, 1 pair (baseline extrapolates to about 33 minutes, candidate about 22, so one pair is about
  55 minutes plus fixtures), in a runner thread (11).
- Nonregression: `tipping_gamma` at 10k, upper 95% bound of candidate over baseline at most 1.10
  (0.05 s floor), and the plan 2.2 incremental stage RSS limit at 10k.
- Budgets: 600 s at 100k (the baseline is about 3 to 4 minutes), 1,800 s at 300k, 3,600 s at 1m,
  120 s at 10k.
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
  error and interval bytes, on five constructions: the conditional contrasts and ratios with `par`
  and `ey_obs`; `cv_evaluation=True` (fold-rescaled contrast columns); three arms with a declared
  nonuniform direction; `repeats=2`; a clustered `cv_evaluation=True` fit (10; fold evaluation
  refuses clusters of unequal total weight, so its clusters carry equal weight).
- Read-only: a write into each stored array raises; mutation control: a curve builder
  monkeypatched to write into its propensity argument raises on the first tilt (8).
- Warning path (9): the `missingness_bound` `DataWarning` fires inside a shared-input solve with
  the same (category, message) list as a fresh one, on a fit with `nuisance_bound=0.45`.
- Work guard for `missingness_tilt` (14): one `TiltInputs` per draw for the default grid.
- Mutation control for the per-draw key: draw 0's inputs read on draw 1 change the estimate.
- `received` equals the per-row lookup on a three-arm fit, dtype included.
- One `TiltInputs` per draw for a whole `tipping_gamma` search with a crossing.
- Public equivalence (evidence, `equiv_tilt.py` at n = 2,000, both arms): nine fits (binary
  cross-fitted, the full contrast set, continuous in sample, three arms, fold-evaluated, three
  repeats, and from rev 2 a weighted clustered fit, a stratified fit and a fit whose tilt update
  crosses `missingness_bound`, so its warning list is not empty (9, 10); a stratified
  `cv_evaluation=True` fit with missing outcomes is refused by the fit itself, so the stratified
  fold-evaluated weights cannot reach the tilt), each digest covering the `missingness_tilt` frame bytes, `tipping_gamma` under the
  default, a declared direction, a nonzero null, conditional estimands and `use_ci=True`, and
  the ordered list of (category, message, source file) of every warning. Line numbers are left out
  because the warning's source line in `_tilt_targeting.py` moves with the edit (the warning-bound
  case's 1,619 warnings agree on category, message and file, in order, and differ only in that
  line, 542 against 631, the same statement). Rev 1's six digests
were identical across arms (`eq-*-2k.txt`); rev 2's nine are in `eq2-*-2k.txt`. The acceptance run
  repeats the digest at every timed cell.

Studies: bitwise, so no study moves and none is regenerated (plan 2.4).

## G4b marginal sides on the fit's `n_jobs` (mode E, bitwise)

Change, in `sensitivity/marginal.py` `_draw_sides`: on a fit made with `n_jobs > 1`, the per-side
work of the continuous outcome runs through `utils.parallel.map_parallel`, which returns values in
payload order and carries the package's warning records back. `map_parallel` does not carry Python
warnings out of a worker (1): each side therefore runs under `warnings.catch_warnings(record=True)`
with `simplefilter("always")` in the worker, returns its (message, category, file, line) list with
its value, and the parent replays them in task order with `warnings.warn_explicit` and no
registry, so the caller's filters decide visibility and a caller filter `"error"` raises in the
caller. Warning contract (R1, R6): the serial loop resets Python's once-per-location registry
between fits (each learner fit changes the filters), so under the `"always"`, `"default"` and
`"module"` actions it shows every repeat, and so does the replay: the caller's (category, message,
file, line) list is identical at `n_jobs=1` and `n_jobs > 1` under those actions and under
`"error"` and `"ignore"`. Under `"once"` the serial loop shows a repeat after each reset and the
replay shows it once; this difference is declared. If a side raises in a worker, the warnings of
the sides before it are not replayed (the serial loop would have shown them before the error);
declared (R4). At `n_jobs=1`, and for the binary closed forms, `_draw_sides` runs the serial loop itself,
with no recorder wrapper and no parallel marker (4). Each side is a pure function of its arrays, its
learners (fresh instances per side, each seeded by `seed_unset` with the draw's seed) and that seed (R3); no side reads
another's output. The binary sides are closed forms and stay serial. At the default `n_jobs=1`
the code path is the serial loop it was. What remains expensive: the LP per fit, and with fewer
cores than sides the speedup is bounded by the core count; with 2 arms and both sides wanted the
ceiling is 4 per Gamma.

Not done: parallelizing inside a side over folds and candidates (finer tasks, more pickling of
the covariate matrix per task, and nested `n_jobs` with the learners' own threads); any change of
quantile learner, solver, solver options or warm start (analysis change, out of G).

Conditions the claim covers (5, 6): thread variables at 1 (the acceptance configuration). With
threads unpinned the baseline's boosted fits use every core serially, so the gain is smaller;
scikit-learn 1.9.1's boosted fits were bitwise across 1, 2 and 4 OpenMP threads in review, but that
is a property of the library version, not of this code. joblib memory-maps arguments over 1 MB
read-only, which the 100k cell reaches; a fast-suite witness forces it on small arrays.

Entry points and cells (both arms called identically with `n_jobs=4` on the fit, the baseline
ignoring it in this call):

- Acceptance: public `marginal_sensitivity_bounds(result)` on the continuous probe fixture
  refitted with `n_jobs=4`, at 30k (baseline about 41 s), lower 95% bound of the wall ratio at
  least **1.5** (expected 2.5 to 3.5 on 4 cores).
- Descriptive: 100k, 1 pair (baseline about 350 s, the cell the assessment stopped). 300k and 1m:
  not attempted (cost): at the measured n^1.8 the baseline is about 2,500 s per call at 300k and
  about 22,000 s at 1m, and the fits the change parallelizes are unchanged in cost (6).
- Acceptance at 30k rather than 100k loosens plan 2.2's 100k pilot cell, because a 100k pair is
  about 10 minutes and the pilot plus n pairs would pass 90 minutes for a component whose speedup
  is bounded by the core count at any n; declared before runs (6).
- Nonregression: 10k at `n_jobs=1`, upper bound at most 1.10 (0.05 s floor).
- Memory (2): in both arms (R3) the loky pool is **warmed** before the stage start marker by a no-op `map_parallel`
  at `n_jobs=4`, and each worker's RSS is recorded there. The incremental stage RSS is the
  process-tree peak during the stage minus the tree RSS at the start marker (workers included).
  Limit: candidate increment at most the baseline increment plus 4 x 64 MiB (each worker's copy of
  its side's arrays, about 64n bytes = 2 MB at 30k, and the quantile LP working set), 20 MiB floor.
  The cold-pool whole-tree peak (about 1.1 GiB above the serial run at 5k in review, mostly the
  four workers' imports) is reported beside it, labelled as the user-facing cost of `n_jobs=4`.
- Budgets: 300 s at 30k, 900 s at 100k, 120 s at 10k.
- Sentinel: code hash of `_draw_sides`.

Witnesses (fast suite, added to `tests/unit/test_tilt_sweep_reuse.py` or a sibling module):

Implemented in `tests/unit/test_marginal_parallel_sides.py`:

- Bitwise bounds frame at `n_jobs=1` and `n_jobs=2` on a small continuous fit: plain, weighted,
  missing outcomes, `estimand="ey1"`, and a closure `quantile_learner` factory (which only
  cloudpickle can send to a worker) (5).
- The same under `joblib.parallel_config(max_nbytes="1K")`, which forces read-only memory maps (5).
- Warnings (1, R1): the (category, message, file, line) list the caller sees, and the package's
  records, are equal at `n_jobs=1` and `2` under the `"always"`, `"default"` and `"module"` filters, for a package warning (`KNeighborsRegressor` ignoring sampling
  weights, 20 warnings) and a third-party `ConvergenceWarning` from a user tail learner; each case
  asserts the serial list is not empty.
- Mutation control: with the replay monkeypatched out, the caller's list at `n_jobs=2` differs.
- A caller's `simplefilter("error", ConvergenceWarning)` raises from a worker's warning.
- Public equivalence (evidence, `equiv_marg.py` at n = 4,000): three fits, frame digests equal for
  baseline `n_jobs=1`, candidate `n_jobs=1` and candidate `n_jobs=3` (`marginal-timing.txt`).

Studies: bitwise, none moves.

## G4c guarded DR-TMLE truncation curve

Assessed, no mode-E change in G (see the profile above, with the learner-fit memo and why it is
not adopted). Recorded in the acceptance packet with the profile and the reviewer's fit count.

## Nits (12 to 16)

- 12: the unknown-arm `KeyError` keeps its class; its message now says "a treatment value is not
  one of the fitted arms" instead of the bare key. No caller reads the message (a code that is not
  an arm cannot reach the tilt on a fitted result).
- 13: `logit(q)` is evaluated in the covariates and again in the update; reusing it would be bitwise
  but saves one ufunc per step, below any threshold. Not done.
- 14: done (the `missingness_tilt` work guard above).
- 15: evidence paths are under `rows/X106/G4/evidence/2026-11-20/`; `environment.json` is written by
  the acceptance harness; the prototype is split into one commit per component before the PR.
- 16: the inputs are shared over the whole grid of one call, not per gamma; that is the intent, and
  the memory bound above states its cost. The marginal sides of different Gamma values are not
  pooled into one parallel call: with 2 arms and both sides there are already 4 tasks per Gamma
  for 4 cores, and pooling would change the order sides' warnings are shown in (R3).
- R5: `TiltInputs.folds` index arrays are read-only views too.

## Counts, harness, rollback

As part A: 5-pair pilot per acceptance and nonregression cell, n from the plan 2.2 rule (at least
7, REVISE above 30), seeded arm order per pair, fresh subprocess per arm, `PYTHONPATH` per
worktree, imported path and HEAD recorded, sentinels read back. Timings run on the cloud class in
this thread when a cell's whole count fits in 90 minutes. One G4a 100k pair is about 196 s + 127 s
plus two fixture fits, about 5.5 minutes, so the pilot (5) plus n = 7 is about 67 minutes; the G4a
acceptance cell moves to a run-only runner thread if the pilot sets n at 11 or above (11). The 1m
descriptive pair always runs in a runner thread.
Rollback: G4a and G4b are independent commits; a component whose acceptance cell fails is reverted
from the PR and recorded as such.
