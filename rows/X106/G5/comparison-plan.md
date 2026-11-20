# X106 part G5 comparison plan: refuter input reuse

Rev 2, 2026-11-20. Rev 2 adopts every finding of the [design review](../G1/design-review.md) on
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
| G5b `negative_control_outcome` | point | 12 ms, one refit | 5% | `with_outcome` validation of the control outcome |
| G5c `future_treatment` | longitudinal, two nodes | 39 ms history | 1% | **the control TMLE's default band: 4.17 s of 4.54 s** |
| G5d `dummy_outcome`, `simulated_outcome` | point | 2.5 ms | 1.5% | `process.sample`, `with_outcome`; the mean is already computed once (`refute.py:4065-4075`) |
| G5d | longitudinal | 7.5 ms, 9.7 ms | 1.4%, 1.5% | the draw, including `_generated_adjustment` per draw (`refute.py:2205-2210`) |
| G5d `simulated_outcome` | survival | 17 ms | 2.7% | the event draw (`_SurvivalGenerated.draw`) |
| G5e `plasmode` | point | 28 ms | 14% | the resample (`data.subset`), the arm draw and `with_treatment`; the invariant `cumsum` of the frozen probabilities is under 1 ms |
| G5e `plasmode` | longitudinal | 34 ms per draw; **31.6 s once per call** | 6.6% per draw; **86% of the call at 10 draws** | per draw: the resampled history. Once: `_longitudinal_plasmode_target` runs twice (`_refuse_generated_eligibility` in the request rules, `refute.py:1786-1798`, and `_validate_generated_eligibility` in the body, `:5293-5296`), 15.5 s each, and `encode_assignment` takes 10.2 s over 36 calls inside it (`longitudinal/data.py:3608`, via `resolve_plans`) |
| G5f `bootstrap_measurement_error` | point | 14 ms (9 ms resample) | 6.5% | the resample; column lookups under 0.1 ms |

Allocation (`mem.txt`, n = 100k): the noise draw allocates exactly one copy of the covariate
matrix plus the new column (6.1 MiB at p = 6, 154.1 MiB at p = 200, against 4.6 and 152.6 MiB of
covariates). That copy is the refit's input, and nothing else is copied. `with_outcome` shares the
covariate array with the original (`np.shares_memory` true) and allocates 4.7 MiB at both widths.
So the storage halves of G5a and G5b are already what plan 3.7 asks.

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
- G5b: below threshold, point (5%, all of it validation of the draw's own new outcome, which is
  not invariant); covariates already shared. Its I item is specified below.
- G5d: below threshold on point (1.5%), longitudinal (1.4%, 1.5%) and survival (2.7%) targets.
  The per-draw `_generated_adjustment` is invariant but is inside those shares.
- G5e point: below threshold (14%, but the invariant part is under 1 ms per draw).
- G5e longitudinal: **changed** (once-per-call preparation, 86% of a 10-draw call).
- G5f: below threshold, point (6.5% is the resample itself).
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
  clause: "outcome learner `<name>` for a `<family>` control", where `<name>` is the learner as a
  result summary names it (`_interpretation.learner_fingerprint`-style naming used by summaries)
  and `<family>` is `binomial` or `gaussian`. When a classifier cannot regress a continuous control
  and the pseudo-outcome learner stands in (`:4712-4716`), the clause says so ("the fit's
  pseudo-outcome learner `<name>`, because its outcome learner is a classifier"). Tests that pin
  the `future_treatment` detail string are updated in the same PR.
- **Pilot (unprofiled, 100k, three alternating pairs).** Baseline 4.33, 5.61, 4.77 s; candidate
  0.34, 0.38, 0.41 s; ratio about 12. **Acceptance:** lower 95% bound of the paired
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
detail are updated. Witness: binary and continuous controls, and the swap case.

## G5e longitudinal plasmode: build the frozen law and truth once per call

- **Change.** `_longitudinal_plasmode_target` (`refute.py:2299-2358`) fits the plasmode law and
  computes the Monte Carlo truth; the request rules call it to decide refusals and the body calls
  it again for the contrast, and through a facade the refusal check (`_require`) runs it a third
  time. The target is a deterministic function of the result (immutable), the estimand, the
  process and the test name: the law's fit is deterministic, and every truth call takes an
  explicit seed (`seed=index`, `seed=1000 + index`). It is filed in the result's own assessment
  cache under a private key built from `(estimand, _normalize(process), name)` the first time and
  read from there afterwards, so the facade's check, the request rules and the body share one
  computation, and nothing outlives the result. A refusal raised while building it is not filed.
  Inside the truth computation, `resolve_plans` and `encode_assignment` are called with the same
  regimen on the same data for every truth call (36 calls in the pilot); the resolved plan per
  regimen label is computed once per target build.
- **Equivalence.** Bitwise: the same calls with the same arguments, made fewer times. Witness: the
  `RefutationResult` equals an in-process baseline under the field walk on the longitudinal
  plasmode fixtures of `test_longitudinal_plasmode.py` (enumerable and Monte Carlo truths); a
  counting hook sees one law fit and one truth sequence per facade call. Invalidation: another
  estimand, process or result builds its own target; a mutation control that keys the memo on the
  test name alone must fail. A deliberate-mutation check that the cached target is the one the
  draws read: perturbing the cached truth changes the reading.
- **Measurement.** 100k on the pilot's longitudinal fixture, `plasmode` with `n_replicates=10`
  (the preparation dominates and does not depend on the draw count), refute stage, unprofiled.
  Projection from the profile: the two 15.5 s builds become one, and the 10.2 s of
  `encode_assignment` falls to about 0.6 s, so about 37 s to about 11 s. **Acceptance:** lower 95%
  bound of the paired ratio at least 2.0, n by plan 2.2 from a 5-pair pilot; 10k nonregression
  per plan 2.2. Descriptive: the same call through `result.diagnostics.refute`.

## G5g point refits skip the band no refutation reads

- **Scope.** Point engines whose `refit` builds a band: `TMLE` and the engines sharing its fit path
  (`estimators/tmle.py:3407-3466`). Longitudinal engines are out: the pilot measured no gain (two
  regimens at 20k, refute 1.08 s baseline against 1.10 s with the band off), and the longitudinal
  fit path reads `simultaneous` in several places that are not the band (finding 29). Continuous
  survival refits go through `_for_estimate_refits` (`survival/engine.py:879-887`); if its band is
  built on refits the change goes there, else it is recorded "no band on refit". Structural fits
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

One cleverly-tmle PR: G5c, G5g, G5e longitudinal, the two information clauses, witnesses, a
roadmap X106 (g) line listing the assessed items. Plans: acceptance packet with every item's
verdict (changed, or assessed below threshold with its pilot numbers and the targets measured),
evidence, reviews.
