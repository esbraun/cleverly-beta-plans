# X106 part G5 comparison plan: refuter input reuse

Rev 1, 2026-11-20. Plan: `rows/X106/plan.md` rev 3, section 3.7 G5. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Harness and counting rules:
part A's, unchanged except where stated. Mode: **E, bitwise** for every number a refutation
reports, plus two **I** items that add a stated learner and family to a test's text.

Owner: cloud thread "Bound refuter memory and add refit preview". Design review and
implementation review: independent Opus medium subagents. Branch `claude/x106-part-g5`, cut from
G3's branch head (all four G PRs touch `validation/refute.py`; chaining them avoids conflicts).
Code is cited at main `6e54011d`.

## Profile first (pilot, 2026-11-20)

Plan 3.7 lists six reuse items. The assessment did not profile them. A cProfile pilot on main
`6e54011d` (cloud container, 4 cores, threads 1; scripts in
`rows/X106/G5/evidence/2026-11-20-pilot/`) at n = 100k, six covariates, linear outcome and logistic
treatment learners, two folds, so a refit is cheap (0.16 to 0.21 s) and work outside the refits is
as visible as it can be:

| item | test | per-draw work outside the refit | share of the test's wall time | main cost |
| --- | --- | ---: | ---: | --- |
| G5a | `random_common_cause` (2 draws) | 4.5 ms | 2% | the `hstack` of one new column, which every refit needs |
| G5b | `negative_control_outcome` | 12 ms (one refit) | 5% | `with_outcome` validation; covariates are already shared by `replace` |
| G5c | `future_treatment` | 39 ms history (twice: refusal check and test) | 1% | **the control TMLE's default simultaneous band: 4.17 s of 4.54 s (92%)** |
| G5d | `simulated_outcome`, `dummy_outcome` (10 draws) | 2.5 ms | 1.5% | `process.sample` and `with_outcome`; the invariant mean is already computed once (`refute.py:4065-4075`) |
| G5e | `plasmode` (10 draws) | 28 ms | 14.5% | the resample (`data.subset`), the arm draw and `with_treatment`; the per-draw `cumsum` of the frozen probabilities is under 1 ms |
| G5f | `bootstrap_measurement_error` (40 draws) | 14 ms (9 ms resample) | 6.5% | the resample; column location lookups are under 0.1 ms |

With the default learner library a refit takes 30 to 120 s, so these shares fall by two orders of
magnitude, except G5c's, whose band does not depend on the learners.

The pilot also shows a cost the plan did not list: a refit of a fit that reports more than one
estimate recomputes that fit's simultaneous band (10,000 multiplier draws by default,
`estimators/tmle.py:3407-3466`), and no refutation reads a refit's band. G5c's control TMLE is the
plainest case. This plan adds it as **G5g**, a declared deviation from plan 3.7's list (the rule
"fix issues within the row").

## Threshold, declared now

An item is changed only if its pilot share is at least 5% of the test's wall time on this fixture
**and** the work it removes is invariant across draws (not the draw itself), or if it removes a
retained array of at least 20 MiB at 100k. Otherwise it is recorded "assessed, below practical
threshold" with its pilot numbers, as K6 did. The two I items (stating learners) are not
performance claims and are judged on their witnesses only.

Applying it: G5a, G5d, G5f are below threshold (2%, 1.5%; G5f's 6.5% is the resample itself,
which each draw needs). G5b's 5% is per-call validation of the new outcome, which is the draw's own
input, so below threshold for performance; its I item stays. G5e's 14.5% is the resample and the
treatment draw; the invariant part (`cumsum` of frozen probabilities, the arm code array) is under
1 ms per draw, so below threshold, recorded. G5c and G5g are changed.

## G5c `future_treatment`: no band on the control fit; one history; state the learner

- **Change.** The control TMLE (`refute.py:4717-4724`) reads only `ate`'s estimate, plug-in SE and
  Wald test, and is built with the default `simultaneous=True` over its default estimands, so it
  builds a band it discards. Pass `simultaneous=False`. The band is computed after the estimates
  from its own `random_state` stream (`tmle.py:3407-3466`), so the estimate, SE and test are
  bitwise unchanged; the control fit's `inference_status` does not depend on the band.
- **History once.** `_future_history(data, node)` runs in `_refuse_future_treatment` (`:1380`) and
  again in the test (`:4693`). The refusal check keeps no state today; the test reads the history
  through a per-call memo keyed by `(id(data), node)` and created inside `refute()`, so nothing
  persists past the call (cache invalidation witness: a second call on other data gets its own
  history). Removes 39 ms; kept because it is free once the memo exists for the learner statement.
- **I: state the resolved learner.** The detail adds the resolved outcome learner and family of the
  control fit (the template's outcome learner, or its pseudo-outcome learner when a classifier
  cannot regress a continuous control, `:4712-4716`), named as a result summary names learners.
- **Measurement.** 100k, the assessment's two-node `LTMLE` fixture (`refuters/probe.py`,
  case `future`), paired: acceptance on the lower 95% bound of the baseline/candidate wall ratio of
  the refute stage, at least 5.0 (pilot 4.54 s against a projected 0.37 s); 10k nonregression per
  plan 2.2. Bitwise witness: value, SE, z, p-value equal to baseline on three fixtures (binary,
  continuous, clustered control).

## G5g refits skip the band no refutation reads

- **Where.** Every refit a refutation runs and reads only through `estimate.psi`,
  `plugin_std_error` and `_plugin_wald_test`: the `refit` closure (`refute.py:5366-5392`), the
  negative-control refit (`:5650-5665`), `_run_empirical_refits` (`:3428-3434`), and the
  continuous-survival and structural adapters if their engines build bands on refit (checked in
  implementation; the option table records each adapter as changed or "no band on refit").
- **Change.** The refit runs on a shallow copy of the estimator with `simultaneous=False` (the
  pattern of `_control_estimator`, `:4629-4665`), only when the fit's band would be built.
- **Equivalence.** The band is computed after every estimate and from its own stream, so `psi`
  and the plug-in SE are bitwise unchanged. One difference is possible: a refit whose only error
  would have been raised inside the band now succeeds. The implementation lists every raise
  reachable from `simultaneous_bands` and `median_bands` after the estimates exist; the repeated
  fit refusal (`refuse_after_repeats`) cannot fire on a refit of a fit that passed it. If any other
  raise is reachable on valid input, G5g declares "decision-equivalent except where the band
  raises" with a witness counting such refits in the replay below, per plan 2.1 (M1 b).
- **Measurement.** 100k point TMLE with three estimands (`ate`, `rr`, `or`) and the default band,
  configured learners, default `refute()` (60 refits): acceptance lower 95% bound of the wall
  ratio at least 1.5 (pilot projection from G5c: about 4 s of band per refit against about
  0.2 s of fitting). 10k nonregression per plan 2.2. A fit with one estimate (no band) is a
  control: candidate equals baseline within the 1.10 nonregression limit.
- **Witnesses.** RefutationResult equality (`==`) with baseline on a three-estimand fixture for
  placebo, noise, subset, negative control and dummy outcome; a counting hook proves no band is
  built on refits; mutation control: a copy that leaves `simultaneous` on must fail the count.

## Studies

Bitwise on every reported number: no registered study moves. The refuter calibration studies fit
with explicit `simultaneous` settings; if any declares `simultaneous=True` on a multi-estimand fit,
G5g's equality witness on that fixture covers it, and the implementation review checks the study
fit functions. If G5g ends "decision-equivalent except where the band raises", plan 2.4's replay
runs over the refuter calibration studies' committed keys before merge.

## Deliverables

One cleverly-tmle PR: G5c, G5g, witnesses, roadmap X106 (g) line listing the assessed items.
Plans: acceptance packet with every item's verdict (changed, or assessed below threshold with its
pilot numbers), evidence, reviews.
