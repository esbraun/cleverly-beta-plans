# X106 part G2 comparison plan: refutation fit-count preview

Rev 1, 2026-11-20. Plan: `rows/X106/plan.md` rev 3, section 3.7 G2. Procedure:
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

**Proposed: `refute(..., preview=True)`**, on the function and therefore on every facade that
binds `refute`'s signature (`result.diagnostics.refute`, `CausalStudy` results, and X104's
variable-importance facade, which forwards keywords to each candidate). It returns a new frozen
record `cleverly.validation.PlannedRefits` instead of a `RefutationResult`, and fits nothing.

Why a keyword rather than a separate function: the preview must refuse exactly where `refute`
refuses, and the facades already route `refute` through their capability rows (a curve refuses
naming P1, dose response naming X82 part K, a SNMM with its own rules, variable importance per
candidate). A keyword reuses that routing and every row unchanged. A separate
`planned_refits()` operation would need a new capability row in every family and a second copy of
the routing, which can drift from `refute`'s. The cost is a return type that depends on a flag; the
docstring states both, and the type checker sees an `@overload` on `Literal[True]` /
`Literal[False]`. This keeps part I's vocabulary ("planned fits") in the record name. The design
review is asked to confirm or overturn this choice.

The facade's assessment cache keys on the arguments, so `preview=True` gets its own entry and
never returns a stored `RefutationResult` (witness W6).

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

The unit is part I's count, computed fit-free, on the data the test's refit would receive where
that data can be built without fitting; otherwise on the original data, and the row says so.

| test | refits | unit priced on | bound |
| --- | --- | --- | --- |
| `placebo` | `R` | `refit_plan` on the original data (a placebo changes only the treatment column; the counts read the outcome and folds) | exact where `refit_plan` is exact |
| `random_common_cause` | `R` (`2R` with `seed_spread`) | `refit_plan` on the original data; the noise column changes no count | exact likewise |
| `subset` | `R` | the estimator's `_planned_refit` on draw 1's subset with its sliced folds, regenerated through G1's pass 1 on a private generator | upper if any count depends on fold contents (part I's one-value rule), with a note |
| `negative_control_outcome` | 1 | `_control_estimator`'s estimator and `data.with_outcome(control)`, both fit-free | exact likewise |
| `future_treatment` | 1 | the point TMLE it builds on the risk set (`_future_treatment_test`), priced through `TMLE._planned_fits` on the same history | exact likewise |
| `dummy_outcome`, `simulated_outcome` | `R` (400 default) | draw 1's replacement, which `process.sample` builds without fitting | exact likewise |
| `plasmode` | `R` | the original data with the process family; preparation adds the law's treatment model fits | exact likewise |
| `bootstrap_stability`, `bootstrap_measurement_error` | `R` (100 default) | draw 1's resample with copy folds (`_CopyFolds`, fit-free) | upper: a draw that fails to build is dropped, so realized refits can be fewer (`min` recorded) |

Adapters (option table, plan 3.7):

| adapter | covered how |
| --- | --- |
| point (`TMLEResult` and every point engine with `_planned_refit`) | the table above |
| longitudinal | the table above; the longitudinal engines define `_planned_refit` |
| structural (`StructuralNestedMean`) | G2 adds `_planned_fits` and `_planned_refit` beside its `fit` and `refit`, and removes its `UNPREVIEWED` entry (pinned both ways today); the structural refits freeze folds and seeds (`structural_frozen_folds`, `structural_fit_seeds`), so the counts are realized |
| continuous survival | its own adapter (`_continuous_survival_refute.py`) gets the same rows for its tests (placebo, noise, subset); the engine defines `_planned_refit` |
| adaptive TMLE trial family | `refit_plan`'s existing branch |
| variable importance (X104) | the facade forwards `preview=True` to each candidate; its `CandidateReports` holds one `PlannedRefits` per candidate, and the facade's combined record sums them |
| effect curve, dose response (X104) | refute is refused by their rows; the preview raises the same refusal (P1, X82 part K) |

If an adapter cannot price a test, the preview refuses that request with a reason code and a
roadmap id, as part I's `refit_plan` does; G2 adds none of these, because every adapter above is
priced.

## Refusal parity

The preview runs every check `refute` runs before its first refit, in the same order, and raises
the same error with the same record: `_validated_tests`, the request rules (`_first_refusal`,
`continuous_survival_rules`), the generated-process eligibility, and G1's pass 1 (subset fold
checks and the banded placebo preflight, on a private generator seeded like `refute`'s, so the
caller's state is untouched). A request the preview accepts can still fail inside a refit (a
learner error), which the record's notes say. A refusal that only a refit can discover is not
previewed.

## Witnesses (fast suite)

- **W1 counting.** For each adapter and each test, an instrumented counting learner (part I's
  pattern: every top-level and candidate `fit` call increments a counter) runs the real
  `refute()` at small `n` with `n_replicates=3` and `seed_spread` on and off. Realized fits equal
  `learner_fits` where `bound == "exact"` and lie in `[min, learner_fits]` where upper. Not a
  hand count.
- **W2 fits nothing.** `preview=True` under the counting learner records zero fits, and the
  caller's estimator and result are unchanged (`==` on their stored arrays).
- **W3 refusal parity.** Every refusal in `test_refutation_gate.py`, the capability sweep's
  refute rows and X104's curve, dose-response and SNMM refute cases raises the same reason code
  and condition with `preview=True` as without. Mutation control: dropping G1's pass 1 from the
  preview must fail a banded case whose third draw refuses.
- **W4 seed spread.** `random_common_cause` doubles its refits with `seed_spread=True` and only
  that test changes.
- **W5 structural preview.** `StructuralNestedMean` joins `test_planned_fits_refit.py`: its
  `_planned_refit` counts equal a counted refit, and `UNPREVIEWED` is empty and pinned.
- **W6 cache.** On a facade, `refute(preview=True)` followed by `refute()` returns a
  `RefutationResult`, and the reverse order returns a `PlannedRefits`.
- **W7 variable importance.** The facade's summed record equals the sum of each candidate's.

## Studies and measurement

Information mode: nothing reported by any estimator or refuter changes, so no study moves. No
performance acceptance applies. One bound is declared: the preview of a default `refute()` at
100k on the assessment's fixture finishes in at most 2% of the default `refute()` wall time
measured in the same subprocess pairs (3 pairs, descriptive), and its peak RSS adds at most
the size of one subset draw. G1's draws dominate its cost.

## Docs and deliverables

`docs/technical-reference/validation-methods.md` (how many fits each test makes, and the preview),
a short user-guide note beside the refute section, `PlannedRefits` in the API index and
`docs/api/object-index.rst`, a roadmap X106 (g) line. One cleverly-tmle PR. Plans: acceptance
packet (counting witness output and the 100k preview timing), reviews, progress line.
