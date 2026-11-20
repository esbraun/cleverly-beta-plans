# X106 part G5 comparison plan: refuter input reuse

Rev 4, 2026-11-20. Rev 4 adopts [design review 3](../G1/design-review-3.md) findings 57, 58, 61, 63 and 64 (G5c and G5g READY; G5e longitudinal, G5e point clustered and the below-threshold verdicts READY AFTER FIXES, now fixed). Rev 3 adopted every finding of [design review 2](../G1/design-review-2.md) on G5 (findings 47 to 55): G5e longitudinal becomes a refusal split plus a static-regimen shortcut (no memo), clustered point plasmode draws compute their cluster members once, continuous survival is settled as unchanged in G5g, and every figure is quoted from the recorded files (profiles now print their arguments and environment). Rev 2 adopted every finding of the [design review](../G1/design-review.md) on
G5 (findings 25 to 37; 4 major, 7 minor, 2 nits). The pilot was rerun with full profiles, on
longitudinal and survival targets as well as point ones, with allocation measurements and
unprofiled pilots of the changed items. It found one more cost the plan did not list (the
longitudinal plasmode builds its frozen law and truth twice per call, and three times through a
facade), which joins G5e. Plan: `rows/X106/plan.md` rev 3, section 3.7 G5. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Harness and counting rules:
part A's, unchanged except where stated. Mode: **E, bitwise** for every number a refutation
reports, plus two **I** items that add the control fit's learner and family to a test's text.

Owner: cloud thread "Bound refuter memory and add refit preview". Design review and
implementation review: independent Opus medium subagents. Branch `claude/x106-part-g5`, cut from
G3's branch head (all four G PRs touch `validation/refute.py`). Code is cited at main `6e54011d`.

## Pilot (2026-11-20)

Cloud container, 4 cores, Python 3.13.14, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1, threads
1, main `6e54011d`. Everything is in `rows/X106/G5/evidence/2026-11-20-pilot/rev2/`: scripts
(`point_prof.py`, `lprof.py`, `pilot_band.py`, `mem.py`), full untruncated cProfile output with the
callee sections of the draw and replacement functions (`*-profile.txt`), the allocation run
(`mem.txt`) and the unprofiled pilots (`g5c_pilot.jsonl`, `base20k.json`, `cand20k.json`). The
rev 1 files beside them are kept but superseded (they were cut at 9,000 characters).

Fixtures. Point: n = 100k, six covariates, linear outcome and logistic treatment learners, two
folds (cross-fitting off for the generated tests, which refuse an unbounded cross-fitted Gaussian
outcome), so a refit takes 0.16 to 0.21 s. Longitudinal and survival: the repo's own test
fixtures scaled to 100k (`test_longitudinal_generated_outcomes._panel` and `_fit`;
`test_longitudinal_refutation._survival_panel` with the fit of
`test_longitudinal_generated_events`), a refit taking 0.48 to 0.62 s. Shares are of the test's
wall time inside the profiler.

| item | target | per-draw work outside the refit | share | what it is |
| --- | --- | ---: | ---: | --- |
| G5a `random_common_cause` | point | 4.5 ms | 2% | the new covariate matrix (`hstack`), which is the refit's input |
| G5b `negative_control_outcome` | point | 19 ms, one refit (0.247 s refute against 0.228 s refit) | 7.7% | `with_outcome` validation of the control outcome |
| G5c `future_treatment` | longitudinal, two nodes | 39 ms history | 1% | **the control TMLE's default band**: unprofiled refute stage 4.3 to 5.6 s with it, 0.34 to 0.41 s without (`g5c_pilot.jsonl`, five pairs) |
| G5d `dummy_outcome`, `simulated_outcome` | point | 2.3 ms, 2.1 ms (`replacement`, 0.023 s and 0.021 s over 10) | 1.4% | `process.sample`, `with_outcome`; the mean is already computed once (`refute.py:4065-4075`) |
| G5d | longitudinal | 7.5 ms, 9.7 ms | 1.4%, 1.5% | the draw, including `_generated_adjustment` per draw (`refute.py:2205-2210`) |
| G5d `simulated_outcome` | survival | 17 ms | 2.7% | the event draw (`_SurvivalGenerated.draw`) |
| G5e `plasmode` | point, iid | 28 ms (`replacement`, 0.279 s over 10) | 15% | the resample (`data.subset`), the arm draw and `with_treatment`; the invariant `cumsum` of the frozen probabilities is 1.6 ms (0.016 s over 10, rev 1 run; it has no line of its own in the rev 2 file) |
| G5e `plasmode` | longitudinal | 34 ms per draw; **31.6 s once per call** | 6.6% per draw; **86% of the call at 10 draws** | per draw: the resampled history. Once: `_longitudinal_plasmode_target` runs twice (`_refuse_generated_eligibility` in the request rules, `refute.py:1786-1798`, and `_validate_generated_eligibility` in the body, `:5293-5296`), 15.5 s each. Over the 8 truth calls of the two builds (4 per build), `_policy_density` takes 17.8 s over 16 calls, of which `_histories` (mostly `LongitudinalData.subset`) 7.2 s and `resolve_plans`/`encode_assignment` most of the rest; 16 of the 36 `encode_assignment` calls come from the truths, 20 from the refits |
| G5f `bootstrap_measurement_error` | point | 13 ms (`<lambda>`, 0.533 s over 40; resample `sample` 7.9 ms, 0.316 s over 40) | 6.9% | the resample; column lookups under 0.1 ms |

Allocation (`mem.txt`, n = 100k): the noise draw allocates exactly one copy of the covariate
matrix plus the new column (6.1 MiB at p = 6, 154.1 MiB at p = 200, against 4.6 and 152.6 MiB of
covariates). That copy is the refit's input, and nothing else is copied. `with_outcome` shares the
covariate array with the original (`np.shares_memory` true) and allocates 4.7 MiB at both widths.
So the storage halves of G5a and G5b are already what plan 3.7 asks. The plasmode draw's
allocation was not measured, so no storage verdict is recorded for G5e. The point profiles record
their arguments and environment in their first line (`argv ... env ...`); the longitudinal and
survival profiles were run with `R = 10` (the rev 2 script now prints it); n = 100k, draws: noise
2, negative control 1, measurement error 40, generated and plasmode 10. The noise `hstack` time is
read as the refute total minus the refits (0.433 s against 0.424 s over 2 draws, rev 1 run) because
`_noise_data` has no callee section.

With the default learner library a refit takes 30 to 120 s, so the per-draw shares fall by two
orders of magnitude. The changed items below do not depend on the learners: G5c's and G5g's bands
and G5e's once-per-call preparation.

The pilot also found that a refit of a point fit that built a simultaneous band builds it again
(10,000 multiplier draws by default, `estimators/tmle.py:3407-3466`), and no refutation reads a
refit's band. This is **G5g**, a declared addition to plan 3.7's list under "fix issues within the
row".

## Threshold

The threshold was set after the rev 1 pilot and before any acceptance run. The procedure forbids
choosing a threshold after acceptance results, not after a pilot, and K6 followed the same order.
An item is changed if its pilot share is at least 5% of the test's wall time **and** the work it
removes is invariant across draws (not the draw itself), or if it removes a retained array of at
least 20 MiB at 100k, or a transient copy of the inputs that no refit needs. The cheap learners
make a per-draw share an upper bound for realistic learners only where the work does not scale
like a refit, which holds for every item here. Otherwise the item is recorded "assessed, below
practical threshold" with its pilot numbers, scoped to the targets measured. The I items are not
performance claims.

Verdicts:

- G5a: below threshold, point (2%); the one copy per draw is the refit's input at both widths.
- G5b: below threshold, point (7.7%, all of it validation of the draw's own new outcome, which is
  not invariant); covariates already shared. Its I item is specified below.
- G5d: below threshold on point (1.4%), longitudinal (1.4%, 1.5%) and survival (2.7%) targets.
  The per-draw `_generated_adjustment` is invariant but is inside those shares.
- G5e point, iid: below threshold (15%, but the invariant part is 1.6 ms per draw).
- G5e point, clustered: **changed**. `PlasmodeLaw._rows` rebuilds `np.unique(clusters)` and every
  cluster's member list on every draw (`_point_generated.py:906-915`), O(n K) and invariant; the
  review's probe at 100k timed 0.048 s per draw with 1,000 clusters and 0.325 s with 10,000,
  against a 0.16 to 0.21 s refit.
- G5e longitudinal: **changed** (once-per-call preparation, 86% of a 10-draw call).
- G5f: below threshold, point (6.9%, the resample and the declared perturbation, which each draw needs).
- G5c and G5g: **changed**.
- Not profiled: the longitudinal plasmode on a survival target and the bootstrap tests on
  longitudinal fits. No verdict is recorded for them.

## G5c `future_treatment`: no band on the control fit; state its learner

- **Change.** The control TMLE (`refute.py:4717-4724`) reads only `ate`'s estimate, plug-in SE and
  Wald test, and builds the default band over its default estimands (`ate, att, atc, ey1, ey0`).
  Pass `simultaneous=False`. The band is computed after the estimates from its own
  `random_state`, and `inference_status` is fixed before it, so the reported numbers are bitwise
  unchanged. The review's probe (20k) and the pilot (100k, three pairs) found identical
  `float.hex` values.
- **Warnings.** The implementation lists every warning the band code can emit on the control fit
  (`simultaneous_bands`, `multiplier_critical_value`) and the PR states that they no longer reach
  the caller; none is part of the test's reading.
- **History memo dropped.** It removed 39 ms (1%), below threshold (finding 27).
- **I: state the control's learner and family.** The detail gains one clause after the risk-set
  clause naming the control fit's outcome learner through `_summary/_learners.py:learner_name`
  (the naming summaries use) and the control's family. Three cases (`refute.py:4712-4716`): the
  template's outcome learner; the template's pseudo-outcome learner, when the outcome learner is a
  classifier and the control is continuous ("the fit's pseudo-outcome learner `<name>`, because
  its outcome learner is a classifier"); and the default library when neither exists
  (`learner_name`'s `None` reading). Tests that pin the `future_treatment` detail string are
  updated in the same PR.
- **Pilot (unprofiled, 100k, five alternating pairs, `g5c_pilot.jsonl`).** Pair ratios 12.7,
  14.7, 11.6, 10.9, 13.6, every value identical in `float.hex`. The plan 2.2 formula on these
  pairs gives n = 7. **Acceptance:** lower 95% bound of the paired
  baseline/candidate ratio of the refute stage at least 5.0, n from the plan 2.2 formula on these
  pilot pairs (at least 7); 10k nonregression per plan 2.2.
- **Witnesses.** Bitwise (field walk through `struct.pack`) equality of value, SE, z and p-value
  with an in-process baseline on three fixtures (binary, continuous, clustered control). Each
  fixture asserts that the baseline control fit built a band, so equality cannot pass vacuously; a
  counting hook on `simultaneous_bands` sees none in the candidate. Mutation control: leaving
  `simultaneous` on must fail the count. The fallback clause has its own witness (a classifier
  outcome learner with a continuous control).

## G5b information item: state the control's learner and family

The negative-control detail (`refute.py:5686-5690`) gains the same clause as G5c, naming the
control refit's outcome learner and the control outcome's family; when `_control_estimator` swaps
a classifier for the pseudo-outcome learner (`:4654-4664`), the clause says so. Tests pinning the
detail are updated. The swap occurs only on a longitudinal fit: a point estimator has no
pseudo-outcome learner, keeps the classifier, and its control refit fails (`:4660-4664`), which
is reported as today, not as a clause. Witness: binary and continuous controls on a point fit,
and the swap case on a longitudinal fit.

## G5e longitudinal plasmode: build once, and skip history simulation for static regimens

- **Refusal split (shared with G2).** `_longitudinal_plasmode_target` (`refute.py:2299-2358`)
  is split into a fit-free refusal part (the structure checks, `_held_parameter`, the process
  checks) and the build (`LongitudinalPlasmodeLaw.fit` and the truths). Every refusal the function
  raises today is raised before the law fit, so refusal parity holds. The request rules
  (`_refuse_generated_eligibility`), the facade's `_require` and G2's preview run only the refusal
  part; `refute()`'s body builds once (`:5293-5296`). Three builds through a facade, or two
  directly, become one, with no memo and nothing filed in the assessment cache. G2's branch makes
  the split, because its shared preflight must fit nothing; G5 measures it. Warnings raised by the
  build (a `LogisticRegression` convergence warning) now appear once instead of two or three times;
  the PR says so.
- **Static-regimen shortcut.** `_policy_density` resolves each regimen on
  `_histories(law, rows, blocks, treatment)`, a simulated panel that is new at every node of every
  truth call (`_longitudinal_plasmode.py:538-595`). For a static regimen (`type(regimen) is
  Regimen`, not a `DynamicRegimen` rule and no stochastic node), `plan.values[:, node]` is the same
  on every reachable row, so the density is read from one resolution and broadcast. The
  resolution is made on an all-reachable panel, not on the law's support: on the support,
  `encode_assignment` writes 0 for rows censored or with an event before the node, so reading
  `plan.values[rows, node]` there changes the truths (review 3 finding 57, confirmed by its probe
  for `always` and `(0, 1)`). The panel has at least 10 rows (`LongitudinalData.subset` refuses
  fewer). That skips `_histories` and the per-history `resolve_plans`. The arithmetic on the
  density is the same, so the truth is bitwise unchanged; the implementation review checks the
  broadcast against the per-row read. Dynamic rules and stochastic nodes keep today's per-history resolution.
- **Baselines and projection (review 3 finding 58).** G2 lands the refusal split, so G5's
  baseline (its branch point, after G2) already builds once. The split's gain is measured in G2's
  packet (see G2, "Studies and measurement"). G5e measures the shortcut alone: from the profile,
  about 20.9 s to about 12.0 s, a ratio of about 1.74.
- **Measurement.** 100k on the pilot's longitudinal fixture (static regimens `always`, `never`),
  `plasmode` with `n_replicates=10`, refute stage, unprofiled, baseline G5's branch point. A 5-pair
  pilot of the implemented change runs before any acceptance pair and sets n by plan 2.2.
  **Acceptance:** lower 95% bound of the paired ratio at least 1.4; 10k nonregression per plan
  2.2. Descriptive: the same call through `result.diagnostics.refute`.
- **Witnesses.** The `RefutationResult` equals an in-process baseline under the field walk on the
  longitudinal plasmode fixtures of `test_longitudinal_plasmode.py`, including the dynamic `RULE`
  and stochastic `COIN` regimens (`:62-63`), a per-node static regimen `(0, 1)`, and enumerable
  and Monte Carlo truths, plus a survival plasmode fixture with events and censoring before node 2
  (that file has no survival target; `test_survival_plasmode.py` supplies one). A counting hook
  sees one law fit per facade call and no `_histories` call for a static regimen. Mutation
  controls: applying the static shortcut to a dynamic regimen must fail the equality; reading the
  static plan from the law's support instead of the all-reachable panel must fail it on the
  censored and survival fixtures; a body that skips the build must fail it too.

## G5e point plasmode, clustered: cluster members once

`PlasmodeLaw` computes `labels` and the member lists once in `__post_init__`, kept in a field
declared `init=False, compare=False` (as `_BootstrapDesign` keeps `members`,
`inference/bootstrap.py:118-134`), and `_rows` reads them. The review's probe found rows and ids
identical across seeds with integer and float labels, and 40.2 ms to 3.3 ms per draw at 100k with
1,000 clusters. The
generator calls and the concatenation order are unchanged, so the draws are bitwise. Witness: a
clustered plasmode fixture equals the in-process baseline under the field walk; a counting hook
sees one member computation per call. Measurement: 100k with 1,000 and 10,000 clusters,
`n_replicates=10`, refute stage; a 5-pair pilot sets n by plan 2.2; acceptance lower 95% bound of
the paired ratio at least 1.10 at 1,000 clusters (projection 1.2 to 1.25 from the probes),
descriptive at 10,000; iid control within the 1.10 nonregression limit.

## G5g point refits skip the band no refutation reads

- **Scope.** Point engines whose `refit` builds a band: `TMLE` and the engines sharing its fit path
  (`estimators/tmle.py:3407-3466`). Longitudinal engines are out: the pilot measured little gain (two
  regimens at 20k, band built on the fit, refute 1.24 s baseline against 1.04 s with the band off,
  one pair, `g5g_long.jsonl`), and the longitudinal
  fit path reads `simultaneous` in several places that are not the band (finding 29). Continuous
  survival is **not changed**: its refits go through `_for_estimate_refits`
  (`survival/engine.py:879-894`), whose band is built whenever `simultaneous` is set, with none of
  the point path's data-dependent gates, and `simultaneous_bands` can refuse a refit's estimates
  (`inference/multiplier.py:1032-1060`) where the original passed. Turning it off would turn a
  failing refit into a success, which is not bitwise. Structural fits
  already set `simultaneous = False` for internal fits (`longitudinal/structural.py:1777`).
- **Rule.** A refit runs with the band off only when the original result built one
  (`result.simultaneous is not None`). That implies the original fit passed every gate with the
  same repeats and estimands, so the in-band `refuse_after_repeats` (`tmle.py:3423-3430`) and the
  pre-fit one (`:2963-2975`) cannot fire on such a refit, and turning the flag off skips checks
  that would pass. Where the original built no band (one estimate, a skipped band for a
  data-dependent reason), the refit is untouched, so a refit that would band and refuse today
  still does.
- **Where.** The `refit` closure (`refute.py:5366-5392`, including `frozen_rule_replay`, which wraps
  the estimator, `:5385`), the negative-control refit through `_control_estimator`
  (`:4629-4665`), and `_run_empirical_refits` (`:3428-3434`, including `refit_estimator`). The
  estimator is copied with `simultaneous=False`, in the pattern `_control_estimator` already uses.
- **Reads of `simultaneous` on the point path**, each shown unchanged under the rule in the
  implementation review: the band block (`tmle.py:3407-3466`), the pre-fit repeats refusal
  (`:2963-2975`), and any other read the implementation finds by `grep` in the TMLE-family fit
  path, listed in the PR with its reason.
- **Pilot (unprofiled).** Direct `TMLE` with `estimands=("ate", "rr", "or")` and the default
  band, configured logistic learners, two folds, default `refute()` (60 refits), 20k: baseline
  50.9 s, candidate 3.16 s (band turned off on the refit estimator), ratio 16, every value
  identical in `float.hex` (`base20k.json`, `cand20k.json`).
- **Acceptance.** 100k, the same fixture with `n_replicates=5` (15 refits, so a baseline run stays
  near a minute): lower 95% bound of the paired ratio at least 5.0, n by plan 2.2 from a 5-pair
  pilot. Control: a one-estimate fit (no band) within the 1.10 nonregression limit. 10k
  nonregression per plan 2.2.
- **Warnings.** The PR lists the warnings the band code can raise on a refit and states that they no
  longer appear; no refutation reads them.
- **Witnesses.** `RefutationResult` equality with an in-process baseline under the field walk on
  the three-estimand fixture for placebo, noise, subset, negative control and dummy outcome; a
  counting hook proves no band is built on refits; mutation control: a copy that leaves
  `simultaneous` on must fail the count. Nonzero witness: a repeated, stratified fit whose band
  was skipped, with a refit that would band, shows the rule leaves it untouched.

## Studies

Bitwise on every reported number: no registered study moves. All four refuter calibration
studies fit with `simultaneous=False` (`tests/studies/refuter_calibration_point.py:495`,
`_longitudinal.py:509`, `_band.py:564, 575`, `_continuous_survival.py:373`), and none runs
`future_treatment`. The longitudinal plasmode studies' truths are unchanged by G5e's witness.

## Deliverables

One cleverly-tmle PR: G5c, G5g, the G5e longitudinal shortcut (its refusal split lands with G2), the clustered plasmode members, the two information clauses, witnesses, a
roadmap X106 (g) line listing the assessed items. Plans: acceptance packet with every item's
verdict (changed, or assessed below threshold with its pilot numbers and the targets measured),
evidence, reviews.
