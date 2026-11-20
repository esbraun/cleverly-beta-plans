# X106 part G2 comparison plan: refutation fit-count preview

Rev 4, 2026-11-20. Rev 4 adopts [design review 3](../G1/design-review-3.md) findings 58 (the split is measured here), 59, 60, 64 and 65. Rev 3 adopted every finding of [design review 2](../G1/design-review-2.md) on G2 (findings 38 to 43): a nominal mode for every engine's refit preview, the replay copy for held-rule tests, the longitudinal plasmode refusal split shared with G5e, and the checkpoint reading. Rev 2 adopted every finding of the [design review](../G1/design-review.md) on G2 (findings 9 to 15; 3 major, 3 minor, 1 nit): the preview becomes its own operation, subset draws are not replayed, and only the noise and one-off rows are exact. Plan: `rows/X106/plan.md` rev 3, section 3.7 G2. Procedure:
`external-review/scaling-assessment-2026-11-14/review-procedure.md`. Mode: **I, information**
(plan 2.1): a read-only report of planned work that fits nothing.

Owner: cloud thread "Bound refuter memory and add refit preview". Design review and
implementation review: independent Opus medium subagents. Baseline: cleverly-tmle main after
X104 (#733), G4 (#734) and G1 merge; G2's branch `claude/x106-part-g2` is cut from G1's branch
head so the two PRs do not conflict in `refute.py` (G2 reuses G1's single-draw checks). Code is
cited at main `6e54011d` and X104's head `95873299`.

## What exists

- Part I (#697) ships `IdentifiedEffect.planned_fits()` / `CausalStudy.planned_fits()` returning
  `cleverly.PlannedFits`, and the private `cleverly._planned_fits.refit_plan(result)`: the fits
  of one `result.estimator.refit(result.data, ...)` at the fit's own seeds
  (`_planned_fits.py:1184-1248`). Every engine `CausalStudy` dispatches to defines
  `_planned_refit` beside `refit` (`tests/unit/test_planned_fits_refit.py`,
  `test_every_engine_defines_a_preview_beside_its_fit`).
- X104 makes `refit_plan` refuse `StructuralNestedMean` as `implementation_gap` naming X106, and
  pins it in `UNPREVIEWED` as `"X106 part (g)"`; that entry is G2's to remove.
- The assessment counts 60 complete refits for a default `refute()` (20 placebo, 20 noise, 20
  subset), 40 noise refits with `seed_spread=True`, 400 per opt-in generated-outcome test and 100
  per bootstrap test (report, "Refuter" table). Today nothing tells a user this before the refits
  start.

## Name and placement

**`planned_refits`**, beside `refute` as part I put `planned_fits` beside `estimate`
(`study.py:5382-5407, 6569-6600`): `cleverly.validation.planned_refits(result, **refute
keywords)` and a `planned_refits(**kwargs)` method on every facade that has `refute`
(`result.diagnostics`, `CausalStudy` results, X104's variable-importance facade). It takes
exactly `refute`'s keywords, returns `cleverly.validation.PlannedRefits`, and fits nothing.

Rev 1 proposed `refute(..., preview=True)`; the review overturned it (finding 9): a flag that
changes the return type cannot be typed on the facades (`refute(self, **kwargs) -> Any`), it would
file a preview in the assessment cache under `diagnostics.refute`, where the eviction rule,
`run_all` and replay records read refutation answers, and G3's `checkpoint=` and `progress=` would
mean nothing beside it.

**One routing, no drift.** The facade method binds `refute`'s signature
(`_bind_arguments("refute", ...)`), calls `self._require("refute", kwargs)` and
`_validate_refute_arguments`, then calls `cleverly.validation.planned_refits`. The library
function and `refute()` share one request parser (`_validated_tests` building `_RefuteRequest`)
and one preflight function, extracted from today's `refute()` body (`refute.py:5240-5296`), so a
check added to one reaches the other. Where the capability sweep requires a row per facade
method, `planned_refits`'s rows are generated from `refute`'s rows by one function (same
availability, same refusal record), not by a second table. The facade does not cache the preview
(it is cheap and fits nothing), so it never enters `refute`'s cache entries.

## The record

`PlannedRefits` (frozen, numpydoc `Parameters` for fields):

- `tests`: one `PlannedRefitTest` per requested test, in run order: `name`, `draws` (resolved
  replicate count, today's defaults), `refits_per_draw` (2 for `random_common_cause` with
  `seed_spread=True`, else 1), `refits` (`draws * refits_per_draw`, plus one-off refits such as a
  negative-control or future-treatment fit), `unit` (the `PlannedFits` of one refit, or `None`
  where no refit runs, e.g. a longitudinal placebo with a positivity gap), `learner_fits` and
  `candidate_fits` (unit times refits, plus preparation fits), `preparation` (fits made once before
  the draws, e.g. the plasmode law's treatment model), `bound` (`"exact"` or `"upper"`), `notes`.
- `total_refits`, `total_learner_fits`, `exact` (properties), `summary()`, `to_frame()`,
  `__repr__`, `_repr_html_` in the style of `PlannedFits`.

## How each test is priced

Part I's exact rows read per-fold class counts and constant binary targets
(`_nuisance.py:1169-1186`), so they depend on the treatment, the outcome and the fold labels. A
row is exact only where the refit's data, folds and seeds are all known before any draw; every
other row is counted at nominal caps with no constant-fold skip (`_planned_fits.count_nominal`,
the form part I uses for bootstrap replicates) and labelled upper, with `min_fits`.

**Nominal mode.** `count_nominal` counts one learner, and no engine's `_planned_refit` has a
nominal mode; part I builds its nominal bootstrap rows inside each engine (`tmle.py:2535-2568`,
`ctmle.py:3347`, `longitudinal/estimator.py:6955`). G2 adds `nominal: bool = False` to every
engine's `_planned_refit` (and to the new structural one), threading `FitCounter(nominal=True)`
through the plan the engine already builds for its bootstrap replicates, with part I's
`min_fits` rule per row (for a continuous nuisance `fits * fewest // nominal`, else 0).
`test_every_engine_defines_a_preview_beside_its_fit` is extended to require the keyword. Two
engines need new code rather than a pass-through: the continuous-survival engine counts each
bootstrap replicate exactly and has no nominal plan (`survival/engine.py:1012-1024`), so its
nominal mode is written for G2; EP's comes from TMLE's preview.
`min_fits` is the floor **when no draw fails**: a refit that raises after some of its learners
fitted is retained as a failure (`refute.py:3420-3434`) and can fall below it. The notes and the
docstring say so.

**Held rules and frozen folds.** Every test that refits with `hold_rule=True` (noise, subset, the
generated tests) is priced on the replay copy `frozen_rule_replay(estimator, _frozen_rule(result),
...)`, which is fit-free to build (`refute.py:1442-1450`, `interventions/learned.py:853-873`) and
fits no rule learner, with the seeds and options the refit receives (`seed=fit_seed`,
`frozen_folds` and `frozen_seeds` as at `:5545-5561` for noise).

| test | refits | unit priced | bound |
| --- | --- | --- | --- |
| `random_common_cause` | `R` (`2R` with `seed_spread`) | the refit's own estimator (replay copy on a learned-rule fit) and options: fit seed, repeat seeds, and on a structural fit its frozen folds (`refute.py:5545-5568`); the noise column changes no count. The `seed_spread` baseline refits refit the original data at child seeds known in advance (`:5569-5574`), so each of the `R` is priced by its own fit-free preview | exact |
| `negative_control_outcome` | 1 | `_control_estimator`'s estimator on `data.with_outcome(control)`, at refute's seed, both fit-free | exact |
| `future_treatment` | 1 | the point TMLE it builds on the risk set (`_future_treatment_test`), through `TMLE._planned_fits` on the same history and seed | exact |
| `placebo` | `R` | `_planned_refit(..., nominal=True)` on the original data at refute's seed with no frozen folds or seeds, as the placebo refits run (`:5442`, `:5366-5392`); a tuned banded policy's cap fit adds its nominal fits | upper |
| `subset` | `R` | nominal, on the replay copy where the rule is held (draws differ, so draw 1's count bounds nothing) | upper |
| `dummy_outcome`, `simulated_outcome` | `R` (400 default) | nominal on the process family at each child seed | upper |
| `plasmode` | `R` | nominal on the process family; preparation adds the law's fits: the point law's treatment model and, where the data have them, its outcome-missingness, treatment-recording and intermediate models, and on a longitudinal fit the frozen law's models (one per covariate column, treatment node and censoring node, `_longitudinal_plasmode.py:142-205`), all exact | upper |
| `bootstrap_stability`, `bootstrap_measurement_error` | `R` (100 default) | nominal, as part I counts bootstrap replicates | upper |

Adapters (option table, plan 3.7):

| adapter | covered how |
| --- | --- |
| point (`TMLEResult` and every point engine with `_planned_refit`) | the table above |
| longitudinal | the table above; the longitudinal engines define `_planned_refit` |
| structural (`StructuralNestedMean`) | G2 adds `_planned_fits` and `_planned_refit` beside its `fit` and `refit` and removes its `UNPREVIEWED` entry (pinned both ways today); the noise refits freeze folds and seeds (`structural_frozen_folds`, `structural_fit_seeds`), so they are exact |
| continuous survival | its adapter refits `estimator._for_estimate_refits()`, which drops the bootstrap (`_continuous_survival_refute.py:301`, `survival/engine.py:879-894`), so the unit is `_for_estimate_refits()._planned_refit(...)` at each test's own seed: refute's seed for placebo and subset, the fit seed for noise (`:341-346`, `:403`). Pricing the estimator itself would overcount by `B + 1` times with `n_bootstrap = B` |
| adaptive TMLE trial family | `refute()` refuses an augmented-trial fit first (`refute.py:5235`, `_trial_family.py:118-138`, X104's row `assessment.py:686-691`); the preview raises the same refusal |
| variable importance (X104) | the facade's `planned_refits` runs each candidate's, like its other operations, and returns `CandidateReports` of `PlannedRefits`. `CandidateReports.to_frame()` stacks each candidate's per-test frame (one row per test, no total rows) with a `candidate` column; the total is the sum of that frame's `learner_fits` column (W7) |
| effect curve, dose response (X104) | refute is refused by their rows; the preview raises the same refusal (P1, X82 part K) |

If an adapter cannot price a test, the preview refuses that request with a reason code and a
roadmap id, as part I's `refit_plan` does; G2 adds none, because every adapter above is priced.

## Refusal parity

The preview runs the shared preflight function, so every check `refute` runs before its first
draw runs in the same order and raises the same record: `_validated_tests`, the request rules
(`_first_refusal`, `continuous_survival_rules`), the generated-process eligibility, and the
augmented-trial refusal. It also runs the banded placebo preflight (G1's pass 1) on a private
generator set to refute's initial state: the banded sets are the first consumer of the shared
generator (`refute.py:5347`), so that replay is exact.

**Longitudinal plasmode (with G5e, review 2 finding 40).** Today the request rules run
`_validate_generated_eligibility`, which on a longitudinal `plasmode` request builds the whole
target: the frozen law (scikit-learn fits) and the Monte Carlo truth, 15.5 s at 100k. G5e splits
`_longitudinal_plasmode_target` into a fit-free refusal part (the structure checks,
`_held_parameter`, the process checks) and the build; every refusal the function raises today is
raised before `LongitudinalPlasmodeLaw.fit`. The request rules, the facade's `_require` and the
preview run only the refusal part, and `refute()` builds once. G2 lands before G5, so G2's branch
makes the split (the shared preflight needs it to fit nothing) and G5 measures it.

**Errors that are not refusals move (review 3 finding 60).** A regimen rule or a density that
raises `DataError` on simulated histories inside the build today also comes out of
`refute_refusal`, the capability row and `_require`, because those run the build. After the
split it comes only from `refute()`'s body, before the first draw. So the preview accepts such a
request, and the record's notes say a build error can still stop the call. W3's parity claim
covers refusals (`CapabilityError` records), not these errors.

Not previewed (review finding 10): the structural subset fold check and the continuous-survival
subset guard. Their draws follow 20 placebo draws and 20 noise columns on the shared generator,
whose consumption varies (rejection in `permutation` and the ziggurat `normal`; up to 1000
retries in `_drawn_treatment`, `:4758-4781`), so a preview seeded at the initial state would check
draws `refute` never makes. Replaying every earlier draw fit-free would duplicate the draw loop and
could drift from it. The record's notes say that a subset draw, and any refit, can still refuse.

## Witnesses (fast suite)

- **W1 counting.** For each adapter and each test, an instrumented counting learner (part I's
  pattern: every top-level and candidate `fit` increments a counter) runs the real `refute()` at
  small `n` with `n_replicates=3` and `seed_spread` on and off, on fixtures where no draw fails. Realized fits equal `learner_fits`
  on exact rows and lie in `[min_fits, learner_fits]` on upper rows. Nonzero cases: a fixture where
  a permuted treatment, and one where a generated binary outcome, turns one fold constant, so an
  "exact" label on those rows would fail; a continuous-survival fit with `n_bootstrap > 0`, which
  fails if the unit includes the bootstrap. Not a hand count.
- **W2 fits nothing.** The preview under the counting learner records zero fits, and the caller's
  estimator and result are unchanged.
- **W3 refusal parity.** Every refusal in `test_refutation_gate.py`, the capability sweep's refute
  rows, X104's curve, dose-response and SNMM refute cases, and an augmented-trial fit raises the
  same reason code and condition through `planned_refits` as through `refute`. Mutation control:
  dropping the banded replay must fail a banded case whose third draw refuses. A structural case
  with `subset` after `placebo` whose refusal depends on the draw shows the preview accepting it
  with the note, which pins the declared limit.
- **W4 seed spread.** `random_common_cause` adds `R` upper refits with `seed_spread=True`, and only
  that test changes.
- **W5 structural preview.** `StructuralNestedMean` joins `test_planned_fits_refit.py`: its
  `_planned_refit` counts equal a counted refit, and `UNPREVIEWED` is empty and pinned.
- **W6 no cache crossing.** On a facade, `planned_refits()` then `refute()` returns a
  `RefutationResult`, and `refute()` then `planned_refits()` returns a `PlannedRefits`; the
  assessment cache gains no entry from the preview.
- **W7 variable importance.** The facade's stacked frame's total equals the sum of each
  candidate's `total_learner_fits`.
- **W8 shared preflight.** A test that monkeypatches one check in the shared preflight function sees
  both `refute` and `planned_refits` raise it.
- **W9 nominal and replay.** A pseudo-outcome learned-rule fixture on which pricing
  `result.estimator` instead of the replay copy must fail the noise row's exact equality; a
  longitudinal plasmode request whose preview builds no law (the counting hook on
  `LongitudinalPlasmodeLaw.fit` sees zero) and whose preparation row equals the law's realized fit
  count.

## Checkpoint and progress (after G3)

G3, cut from G2's head, adds `checkpoint=` and `progress=` to `refute`, and `planned_refits` takes
`refute`'s keywords. G3's PR defines them there: the preview opens the checkpoint read-only,
refuses a mismatched request as `refute` would, and reports stored and remaining draws per test,
so `refits` counts what a resume would run; `progress` is ignored, and the docstring says so. G3's
witnesses pin both.

## Studies and measurement

Information mode: nothing reported by any estimator or refuter changes, so no study moves. No
performance acceptance applies. One bound is declared: the preview of a default `refute()` at
100k on the assessment's fixture finishes in at most 2% of the default `refute()` wall time
(3 pairs, descriptive). The preview draws nothing except on a banded fit, so a miss means an
unintended cost in the preflight or the counting; the packet records it and the implementation
review finds and removes the cost before merge.

The longitudinal plasmode refusal split is an equivalent implementation (mode E) inside G2's PR,
so it is measured here: 100k on G5's longitudinal pilot fixture, `plasmode` with
`n_replicates=10`, refute stage, unprofiled, called directly and through
`result.diagnostics.refute`. A 5-pair pilot sets n by plan 2.2. Acceptance on the direct call:
lower 95% bound of the paired ratio at least 1.4 (projection from G5's profile: two builds to one,
about 36.7 s to about 20.9 s, 1.76); the facade call (three builds to one) is descriptive. 10k
nonregression per plan 2.2. Witness: the `RefutationResult` equals an in-process baseline under
the field walk on the longitudinal plasmode fixtures, and a counting hook sees one law fit per
call.

## Docs and deliverables

`docs/technical-reference/validation-methods.md` (how many fits each test makes, and the preview),
a short user-guide note beside the refute section, `PlannedRefits` in the API index and
`docs/api/object-index.rst`, a roadmap X106 (g) line. One cleverly-tmle PR. Plans: acceptance
packet (counting witness output and the 100k preview timing), reviews, progress line.
