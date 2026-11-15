# X106 part A comparison plan

Rev 2.3, 2026-11-14 (A4 revisions 2.2 and 2.3 below). Rev 2 adopted every finding of [design review 1](design-review.md) (7
majors, 10 minors, 4 nits); rev 2.1 adopts the minors and nit of
[design review 2](design-review-2.md) (22 to 29; all components READY). Finding numbers are cited
where each change lands.

Owner (implementation): cloud thread "Implement plans PR 646 next". Implementation review: an Opus
medium subagent of the same thread, independent of the implementer's context (21). Plan:
`rows/X106/plan.md` rev 3, section 3.1. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`.

Baseline: cleverly-tmle main `ace81996`, which contains Fix-3 PR 2 (merge `7cd04de1`), re-pinned to
the branch point when the PR opens. Candidate: branch `claude/x106-part-a`. Evidence:
`rows/X106/A/evidence/<date>/`. Machine: the assessment's cloud class (4-core quota, 16 GiB,
thread variables at 1), recorded in `environment.json`.

The four components are **E, bitwise**. Each claim is "proposed optimization" until its acceptance
packet. None changes a fitted analysis, so none regenerates a study (plan 2.4). A component whose
witness shows any non-bitwise output is withdrawn from part A, not relabelled.

**A3b is withdrawn (7).** The two sorts it would merge cost about 6 ms at 1m against about 100 ms
of quantiles in `positivity_report`, below any practical threshold. It is recorded as "assessed,
below practical threshold" in the acceptance packet. `top_weight_share` stays as it is.

A1, A2 and A4 have no cache. A3a's public route files its answer in the result's in-memory
`assessment_cache`; the `nuisance_models` stage times the first call only, the harness asserts the
cache is empty before it, and a cache hit (no AUC work) is out of scope (20, 23).

## Harness (1, 16, 19)

`rows/X106/A/evidence/<date>/run.py` runs one case per fresh subprocess:

- **Isolation.** `PYTHONPATH=<arm worktree>/src`. Each record writes `cleverly.__file__` and the
  worktree's `git rev-parse HEAD`; a run whose imported path is outside the arm's worktree is
  refused. One sentinel per component: a SHA-256 of the changed function's `co_code` and,
  recursively, its `co_consts`, each nested code object replaced by its own hash, with no filename
  or line numbers. Both arms' values are recorded in the evidence directory before the pilot; a
  run of component X is refused unless the two recorded values for X differ and the run's value
  equals its arm's (16, 26).
- **Stages.** Flushed JSON start and end markers for import, fixture, each named stage below.
- **Budgets, declared now.** Wall budget per subprocess: 600 s at 1m, 300 s at 300k (600 s for
  A2's 300k cell), 120 s at 100k and below (27). Memory: the 16 GiB cgroup limit, no `RLIMIT_AS`; a parent-side guard kills the
  process tree when its RSS passes 12 GiB. Termination reason recorded: completed, refused (a
  library refusal), timed out (budget, stage of the last start marker), memory-guarded, or failed
  (exit code, signal, traceback). A budget stop is a censored observation with its bound and
  stage, never a speedup.
- **Memory.** The parent polls the process tree's RSS with `psutil` every 20 ms (process-tree
  coverage, interval recorded). The child writes its own RSS into every start and end marker.
  Whole-process peak RSS, and incremental stage RSS = polled peak during the stage minus the
  child's RSS at its start marker, labelled "incremental"; the number of parent samples per stage
  is recorded and a stage with fewer than 3 is reported as under-sampled, not as a ratio (29). `tracemalloc`
  peaks are taken in separate runs, never in timed runs, and labelled "absolute within the stage"
  (1, 15).
- **Order.** Each pair's arm order is drawn from a recorded seed per pair (19). Every attempt,
  failure and retry is kept.

## Counts and rules (11)

Plan 2.2: a 5-pair pilot at each acceptance and nonregression cell; pilot pairs set n and do not
count toward it; n from the 2.2 formula against that cell's limit (at least 7, REVISE above 30);
acceptance on the lower 95% bound of the mean paired log ratio (baseline over candidate);
nonregression on the upper 95% bound of candidate over baseline. Each component names its 10k
control fixture below. Thresholds are fixed now.

## A1 projection constant-cell early exit

- Plan row: 3.1 A1. Change: in the contrast branch, reuse the existing `np.unique(signature[rows],
  axis=0)` call and return `frozenset()` before the cell loop when its row count exceeds `terms`.
  The MSM branch is unchanged. What remains: that `np.unique` (about 0.09 s at 100k) and the
  nuisance fits (10).
- Entry point, the probe's call exactly (18): `CausalStudy(plot_frame, design=PointTreatment(outcome='Y', treatment='A', adjustment=('W1','W2'))).identify(ConditionalContrast(Modifiers(['W1'], domains={'W1': (-1, 1)}), model=Linear(['W1'])))`, then `.estimate(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=721, simultaneous=False)` and `.effect_curve()`. Fixture law and seed 721 as in `estimators/probe.py` (`plot_conditional_no_simultaneous`). Stages: `construct_identify`, `estimate`, `effect_curve_conversion`.
- Bottleneck: `_coefficients_on_constant_cells` (assessment profile, 100k). An unprofiled
  baseline on the review container spent 3.18 s of a 3.41 s estimate stage there, so the expected
  ratio is about 10. The pilot only sizes n; 1.5 is the fixed minimum useful size (8).
- Acceptance cell: 100k, `estimate` stage wall ratio, lower 95% bound at least 1.5.
- 1m: 3 descriptive pairs, not an acceptance cell; a baseline over 600 s is censored and the cell
  reports capacity (9). 300k: 3 descriptive pairs.
- Saturated control (2): the same law with `W1` replaced by a three-level categorical modifier and
  `Modifiers(['W1'], levels={'W1': (0, 1, 2)})` and `model=Indicators('W1', levels=(0, 1, 2))` (with its intercept, so `P = q = 3`; the exact constructor is fixed in the harness and checked by the assertion below). The harness asserts `P <= q` from the
  fitted basis before timing, so the control always runs the loop. Nonregression at 100k:
  `estimate` stage time ratio at most 1.05 upper bound (0.05 s floor).
- 10k control: the continuous fixture at 10k, plan 2.2 limits.
- Semantics: bitwise every estimate, SE, interval, status and the constant-cell code set at every
  cell. The public witness compares the `constant_arm_cell_plugin` status after Fix-3 PR 2, whose
  consumer is `tmle.py:6446-6454` (`_modifier_cells` feeding that status) (3), on the timing
  fixtures, on the saturated control, and in the unit witnesses of plan 3.1. Because no timing
  fixture sets that status, a nonzero public witness is added (24): 2,000 rows of the saturated
  control with every treated row at level 2 having `Y = 1`; the harness asserts the baseline sets
  `constant_arm_cell_plugin` on the coefficients reading that cell, then compares both arms
  bitwise. Saturated control law: `W1` uniform over levels 0, 1, 2; `W2` uniform(-1, 1); `A`
  Bernoulli(0.5); `Y` Bernoulli(0.25 + 0.05 W2 + A (0.15 + 0.05 W1)) with `W1` the level code.

## A2 Cox Breslow event counts: a bitwise simplification, no speed claim (4, 5, 12)

- Plan row: 3.1 A2. Change: `times, counts = np.unique(time[events], return_counts=True)`, the
  counts cast to float (25), with the count at a NaN time set to 0 so it matches the baseline, which counts 0 deaths there
  (`time == nan` is false) while `np.unique` collapses NaNs and counts them (5). What remains: the
  Newton `_loglik_parts` (10).
- The review measured `_risk_sets` at about 1% of a `CoxHazard` fit at 10k and 30k (0.12 s of
  10.1 s at 30k). A2 therefore makes no performance claim and needs no acceptance run (4). Its
  packet records the scan as "assessed, below practical threshold at 30k" with that measurement,
  and the evidence gives one descriptive pair at 300k (budget 600 s per arm, censored if it stops)
  to record how the quadratic scan grows.
- Fixture (12): seed 20261114, four standard-normal covariates, event time exponential with rate
  `0.1 * exp(0.3*W1 - 0.2*W2)`, censoring exponential with rate 0.05 (about two thirds events),
  `CoxHazard()` defaults; a tied variant with times rounded to 0.01; a variant with two NaN event
  times. 1m: not attempted (the fit itself, not the scan, dominates and was not part of A2).
- Semantics, compared by `tobytes()` and dtype (NaN-equal, zero signs kept) (25): `times`, `deaths`, coefficients, converged flag, iteration count, baseline
  hazard and predicted cumulative hazards on all three fixtures and on the unit witnesses (12).
- Note for the X6 and C1 threads: `CoxHazard.fit` accepts NaN event times. A2 keeps that behavior
  bitwise; whether it should refuse is outside part A and is passed to the continuous-survival
  owner.

## A3a weighted AUC

- Plan row: 3.1 A3a. Change: tie blocks found by adjacent comparison
  (`p_sorted[1:] != p_sorted[:-1]`, which keeps each NaN as its own block, as the baseline's
  `==` test does), then `below + 0.5 * block` and the same `np.sum` order, vectorized with
  `np.repeat`. `np.unique` is not used, because it collapses NaNs (13). What remains: the stable
  argsort, about 0.10 s at 1m (10).
- Entry points (6): the kernel `_weighted_auc` on the assessment's `auc_compare` inputs (1m unique
  and tied predictions), and the public `cleverly.validation.nuisance.nuisance_diagnostics`
  (`validation/nuisance.py:903`), reached by `result.diagnostics.nuisance_models()`, on the
  assessment's 4-covariate point fixture with the probe's `cheap` settings
  (`GLM(family='binomial')` outcome, `LogisticRegression(max_iter=1000)` treatment, `n_folds=3`,
  `random_state=20261114`). The stage makes two AUC calls of n rows (propensity and outcome) (22).
  Stages: `fit` (excluded from the comparison), `nuisance_models`.
- Acceptance cell: kernel wall ratio at 1m unique predictions, lower 95% bound at least 2.
  Nonregression: `nuisance_models` stage at 1m, upper 95% bound at most 1.02 (0.05 s floor).
- Stress: 100k and 1m; unique, 10-level tied and all-tied predictions; zero weights in 10% of
  rows; NaN predictions (two NaNs, adjacent after sorting) (13).
- 10k control: the public fixture at 10k.
- Semantics: bitwise AUC on every fixture, so the `auc > 0.9` findings at `nuisance.py:769, 779`
  (the consumers re-located at the baseline, 3) cannot change; the plan 3.1 witnesses (weighted
  half-credit ties, zero weights, one effective class giving NaN, all tied, absent class).

## A4 duplicate-covariate digests

- Plan row: 3.1 A4. Change: `hashlib.blake2b` digests map to the list of kept column indices with
  that digest; a column is a duplicate when its bytes equal any kept column in that list. The
  `matrix[:, keep]` copy stays (plan rev 3). What remains: that copy of `8np` bytes and the
  `isfinite` mask of `np` bytes (10).
- Entry point: `CausalData.from_arrays` (through `check_covariates`), n = 1m, p = 20 distinct
  float columns; a variant with 5 duplicated columns and a signed-zero pair. Stage: `from_arrays`.
- Acceptance cell (deterministic): absolute `tracemalloc` peak of `from_arrays` at 1m, p = 20,
  reduced by at least 100 MiB; 3 runs per arm to confirm the peak is deterministic. Whole-process
  peak RSS is reported beside it (15).
- Nonregression: `from_arrays` wall time at 1m, upper 95% bound at most 1.15, replacing plan
  2.2's 100k cell because the stage is about ten times longer at 1m (less relative noise) and the
  memory effect is largest there (28); 10k control: the same fixture at 10k, plan 2.2 limits.
- Stress: 100k and 1m; p in {20, 100} at 100k.
- **Revision 2.2 (recorded before its run, 2026-11-14).** Two results came first and are kept:
  (i) candidate rev 1 (blake2b digests) ran 1.6 times slower at 100k, p = 100 (one pair), so the
  digest became the built-in bytes hash, confirmed byte for byte (candidate `33e34354`); (ii) at
  rev 2 the 7 acceptance pairs at 1m read an upper bound of 1.213 on the time ratio against the
  1.15 limit, with per-arm times from 0.52 to 0.94 s in both arms. The 2.2 rule then asks for 75
  pairs, so the 1m nonregression cell is **REVISE: unresolved by noise**, not accepted. The time
  nonregression is instead judged at 100k, p = 100, where the per-column hashing the change
  touches is the largest share of the stage: the 5-pair `stress-r2` run is its pilot, and the 2.2
  rule asks for 26 acceptance pairs, upper 95% bound at most 1.15. The memory claim is unchanged.
- **Revision 2.3 (recorded before its runs, 2026-11-14, after the acceptance review).** The
  rev 2.2 move of the time check to 100k, p = 100 was chosen after the 1m miss with its pilot
  already seen, so it does not count as acceptance; that cell stays a stress result. A4 leaves the
  part A PR for its own branch (`claude/x106-part-a4`, candidate `33e34354`). Its time
  nonregression is re-measured at the declared 1m, p = 20 cell with a lower-noise stage: each
  fresh subprocess makes 5 consecutive `CausalData.from_arrays` calls on the same arrays and
  reports their median (stage `from_arrays_median`). A fresh 5-pair pilot sizes n by the 2.2
  rule against the unchanged 1.15 limit (REVISE above 30), then fresh pairs decide. Seeds 31
  (pilot) and 32 (acceptance).
- Semantics (14): identical retained names, dropped names and drop order (constants ahead of
  duplicates, as `validate.py:621-643`), warning text and stored covariate bytes. Witnesses under
  a constant digest (monkeypatched): `[a, b, b]` (the second `b` is dropped even though the first
  kept column with that digest is `a`); a `0.0` / `-0.0` pair (compared as bytes, so both kept); a
  column that is both constant and duplicated (dropped in the constant pass). The plan 3.1 input
  mutation test: mutate the array after `from_arrays` and the stored covariates are unchanged.

## Library and native decision

NumPy and the standard library (`hashlib`) only. No new dependency.

## Study impact

None: every component is bitwise on its witnesses.

## Rollback

Each component is one function; a regression found after merge reverts that function alone.
