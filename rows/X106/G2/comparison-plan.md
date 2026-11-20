# X106 part G2 comparison plan: refutation fit-count preview

Rev 2, 2026-11-20. Rev 2 adopts every finding of the [design review](../G1/design-review.md) on G2 (findings 9 to 15; 3 major, 3 minor, 1 nit): the preview becomes its own operation, subset draws are not replayed, and only the noise and one-off rows are exact. Plan: `rows/X106/plan.md` rev 3, section 3.7 G2. Procedure:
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

| test | refits | unit priced | bound |
| --- | --- | --- | --- |
| `random_common_cause` | `R` (`2R` with `seed_spread`) | `refit_plan` on the original data: the noise refits reuse the fit seed, the repeat seeds and on a structural fit its folds (`refute.py:5545-5568`); the noise column changes no count. The `seed_spread` baseline refits redraw folds at child seeds, so those `R` refits are nominal | exact for the noise refits; upper for the seed-spread refits |
| `negative_control_outcome` | 1 | `_control_estimator`'s estimator on `data.with_outcome(control)`, at refute's seed, both fit-free | exact |
| `future_treatment` | 1 | the point TMLE it builds on the risk set (`_future_treatment_test`), through `TMLE._planned_fits` on the same history and seed | exact |
| `placebo` | `R` | nominal caps on the original data at refute's seed with no frozen folds or seeds, as the placebo refits run (`:5442`, `:5366-5392`); a tuned banded policy's cap fit adds its nominal fits | upper |
| `subset` | `R` | nominal caps (draws differ, so draw 1's count bounds nothing) | upper |
| `dummy_outcome`, `simulated_outcome` | `R` (400 default) | nominal caps on the process family at each child seed | upper |
| `plasmode` | `R` | nominal caps on the process family; preparation adds the law's treatment model fits (exact) | upper |
| `bootstrap_stability`, `bootstrap_measurement_error` | `R` (100 default) | nominal caps, as part I counts bootstrap replicates; a draw that fails to build is dropped, so `min_fits` assumes none drops | upper |

Adapters (option table, plan 3.7):

| adapter | covered how |
| --- | --- |
| point (`TMLEResult` and every point engine with `_planned_refit`) | the table above |
| longitudinal | the table above; the longitudinal engines define `_planned_refit` |
| structural (`StructuralNestedMean`) | G2 adds `_planned_fits` and `_planned_refit` beside its `fit` and `refit` and removes its `UNPREVIEWED` entry (pinned both ways today); the noise refits freeze folds and seeds (`structural_frozen_folds`, `structural_fit_seeds`), so they are exact |
| continuous survival | its adapter refits `estimator._for_estimate_refits()`, which drops the bootstrap (`_continuous_survival_refute.py:301`, `survival/engine.py:879-894`), so the unit is `_for_estimate_refits()._planned_refit(...)` at each test's own seed: refute's seed for placebo and subset, the fit seed for noise (`:341-346`, `:403`). Pricing the estimator itself would overcount by `B + 1` times with `n_bootstrap = B` |
| adaptive TMLE trial family | `refute()` refuses an augmented-trial fit first (`refute.py:5235`, `_trial_family.py:118-138`, X104's row `assessment.py:686-691`); the preview raises the same refusal |
| variable importance (X104) | the facade's `planned_refits` runs each candidate's, like its other operations, and returns `CandidateReports` of `PlannedRefits`. `CandidateReports.to_frame()` stacks each candidate's frame with a `candidate` column; a `total_learner_fits` reading is the sum over that frame's rows (W7) |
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

Not previewed (review finding 10): the structural subset fold check and the continuous-survival
subset guard. Their draws follow 20 placebo draws and 20 noise columns on the shared generator,
whose consumption varies (rejection in `permutation` and the ziggurat `normal`; up to 1000
retries in `_drawn_treatment`, `:4758-4781`), so a preview seeded at the initial state would check
draws `refute` never makes. Replaying every earlier draw fit-free would duplicate the draw loop and
could drift from it. The record's notes say that a subset draw, and any refit, can still refuse.

## Witnesses (fast suite)

- **W1 counting.** For each adapter and each test, an instrumented counting learner (part I's
  pattern: every top-level and candidate `fit` increments a counter) runs the real `refute()` at
  small `n` with `n_replicates=3` and `seed_spread` on and off. Realized fits equal `learner_fits`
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

## Studies and measurement

Information mode: nothing reported by any estimator or refuter changes, so no study moves. No
performance acceptance applies. One bound is declared: the preview of a default `refute()` at
100k on the assessment's fixture finishes in at most 2% of the default `refute()` wall time
(3 pairs, descriptive). The preview draws nothing except on a banded fit, so a miss means an
unintended cost in the preflight or the counting; the packet records it and the implementation
review finds and removes the cost before merge.

## Docs and deliverables

`docs/technical-reference/validation-methods.md` (how many fits each test makes, and the preview),
a short user-guide note beside the refute section, `PlannedRefits` in the API index and
`docs/api/object-index.rst`, a roadmap X106 (g) line. One cleverly-tmle PR. Plans: acceptance
packet (counting witness output and the 100k preview timing), reviews, progress line.
