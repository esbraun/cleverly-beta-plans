# X104 implementation review

**Verdict: fix then merge.** blocker 0, major 1, minor 4, nit 4.

Reviewed: `git diff d6179903..f473b70e` (branch `claude/project-thread-738fyr`, six commits),
against plan rev 2.1, `plan-review.md` and the stage 1 and stage 2 entries of `progress.md`.
Accepted decisions (scope, refusal codes, no study, SNMM redirects, per-candidate VI) are not
re-raised.

## Verified

| check | item | result |
| --- | --- | --- |
| 1 | plan 3.1 shared machinery: `_FAMILY_METHODS`, `replayability` branches (curve, dose, VI), curve `requires_replay`, dose rows, `SensitivityFacade._declared` branches before the tilt rule, `INTERPRETERS` branches | implemented (`assessment.py`) |
| 1 | plan 3.2 curve facade subclass, `sensitivity`, `validate()`, `assess()`, `replayability` | implemented; summaries cache on the producing fit's facade instead of the curve (recorded deviation, sound: `test_assessment_cache_budget` pins it) |
| 1 | plan 3.3 SNMM rename and facade | implemented; grep for `.diagnostics.<structural field>` on a structural result in src, tests, docs finds no stale read (remaining hits take the record as a parameter) |
| 1 | plan 3.4 dose facade, record, reports | implemented; reports are Repr tier with no `summary()` (recorded deviation, precedent `CurveCalibration`) |
| 1 | plan 3.5 VI facades, `KEEP_FITS_REFUSAL`, `ImportanceFacts.fitted_method`, `CandidateReports` | implemented; `CandidateReports` Repr tier (recorded) |
| 1 | plan 3.6 13 kinds, per-kind arguments, VI-aware fillers, four new seams and mutations, UNSWEPT emptied, `universe()` adds VI methods | implemented, except the EP half of the `Kind.build` copy (finding 1) |
| 1 | tests 4.1 to 4.7, docs section 7 | present; 4.3(c) and 4.1(b) mutation controls were manual (progress), which the plan allowed |
| 2 | curve replay gate: row and call carry one record (`replay_refusal`), saved-curve alternative replaced by "fit the curve again" | correct; a saved curve keeps `fit` and `estimator` (checked: `save`/`load` of `curve_projection` keeps both and every row reads available) |
| 2 | curve fit-wide rules read the call's predicates (`modifier_stability_refusal`, `stability_refusal`, `targeting_curve_refusal`) and are applied before the replay gate, so a fit-less constant curve gives the same record by row and call | correct |
| 2 | dose support item never returns `passed` (`_dose_support_item`), wording restates the `low_dose_support_plugin` label (`estimators/dose_response.py:1262`) | correct |
| 2 | dose score uses `plugin_std_error / scaler.range` through `score_threshold` | correct (`dose_score_report`) |
| 2 | dose nuisance record: `nuisance.outcome.observed`, folds, `cross_fitted = not folds.is_single`, evaluation label from the folds; B1 witnesses (independent `fit_nuisances`, fold-0 reflection with fixed `q_bounds`, lengths, in-sample label) | correct |
| 2 | dose `truncation_curve` "no floor" claim | correct: the clever covariate divides by `density_at` with no bound (`estimators/dose_response.py:1206-1215`); the only clip is the hazard guard `_HAZARD_EPS = 1e-12` (`learners/density.py:679`), a numerical guard and not a declared bound |
| 2 | VI: no run-level gate (`_gated_map`, `_capability_map`, `_capability_for_arguments`, `_require`, `_require_call` all composed from candidates); helpers that read `result.data/estimates/nuisance` overridden or unreachable (`_estimand_candidates`, `_with_default_parameter`, `_bind_arguments`, `_effective_arguments`, `_validated_arguments`, `_dispatch`, `_invoke`; `SensitivityFacade.benchmark`'s `_validate_benchmark_arguments` is a no-op off the point family) | correct |
| 2 | VI interpretation per candidate against `kept_fits[c]`, status order FAILED, WARNING, PASSED, COMPLETED, omissions; `keep_fits=False` refuses `fits`, every row, every call, `influence` | correct (plots: finding 5) |
| 3 | new mutations patch real seams (module globals and a class method looked up at call time) and fail on exactly their kinds; every existing mutation on every new kind | 197 sweep cases for the 13 new kinds passed, including 182 mutation cases (below) |
| 3 | shared-test and allow-list edits: UNSWEPT emptied, UNPREVIEWED (`StructuralNestedMean`, pinned both ways), REPR_CLASSES +3, plot pins (dose learners matches 30 other kinds; dose calibration now draws, SNMM learners/calibration raise the redirect row), M8 `fails_on` + optional `candidate X2: ` prefix, `test_planned_fits_refit` early return | each needed; the early return touches only the new kinds (checked by script: no pre-existing kind lacks an estimator outside `augmented_trial`) |
| 4 | `_without` for `Tensor` and `Interactions` | correct for the shipped cases; tested both ways; edge in nit 7 |
| 4 | `refit_plan` IMPLEMENTATION_GAP naming X106 instead of `assert`; roadmap X82 part K, X66 part (l), X106 part (g), delivered X104 row | correct and in the right sections |
| 5 | prose ledger | `python -m tests.prose` exit 0; `test_documentation_prose.py` 25 passed |
| 5 | docs build | `sphinx-build -W --keep-going` into scratch: exit 0, no warning |
| 5 | docstrings, ruff, mypy | numpydoc forms correct; `ruff check` and `ruff format --check` clean; mypy clean on the five changed modules |

## Test runs (this review, `-n 3`)

- Touched files (curve, dose, VI, VI retention, SNMM, structural refutation, planned-fits refit,
  sweep coverage, assessment contract, summary coverage, plotting x100, plotting matrix): **1135
  passed**, 0 failed (34 min under a shared machine).
- `test_capability_row_sweep.py -k "curve_ or snmm or dose_response or variable_importance or
  copies_the_fits"` (the 13 new kinds' sweep, all 14 mutations on each, both copy tests): **197
  passed**.
- `test_documentation_links.py` and `test_documentation_api.py`: **5438 passed**.
- Related files (cache budget, row predicates, conditional contrast, dose response, structural
  model check and support, targeting curves and memory, VI plan, serialization): **1077 passed**.
- `test_summary_contract.py -k "snmm or structural or curve or score or longitudinal_records or
  dose or importance or candidate"`: **493 passed**.
- Not run: the whole `test_capability_row_sweep.py` (the parent session runs it), the slow tier.

## Findings

### 1. major: `Kind.build` shares the EP curve's inner nuisance fit, its cache and its memoized facade

Plan 3.6 (M3) asks `Kind.build` to copy "an EP fit's nuisance fit" so no inner cache or memoized
facade is shared. `tests/unit/_capability_sweep_support.py` `Kind.build` copies `result.fit`
only. For `curve_ep`, `result.fit` is the EP fit, whose `diagnostics` is
`nuisance_fit.diagnostics` (`estimators/ep.py:1226`), so every build shares `nuisance_fit`.
Checked by script:

```text
fit copied: True nuisance_fit shared: True
b nuisance_fit cache filled by a: 1
memoized facade on shared nuisance_fit: True
```

`test_the_sweep_fails_on_exactly_the_named_kinds` rests on "the copy has an empty report cache
and no memoized facade, so no answer computed before the mutation can hide it". On `curve_ep`
the summaries' rows and reports come from a facade built before the mutation in the same worker,
so a mutation that moves the producing fit's summary rows or reports passes on that kind for the
wrong reason. No current mutation is shown to be masked, so this is not a blocker.
`test_each_build_copies_the_fits_a_facade_reads` covers `curve_projection` and
`variable_importance`, not an EP kind, so it does not see this.

Remediation: in `Kind.build`, when `result.fit` has a dataclass `nuisance_fit`, replace it with
`dataclasses.replace(result.fit, nuisance_fit=dataclasses.replace(result.fit.nuisance_fit))`.
Add `("curve_ep", lambda r: [r.fit.nuisance_fit])` to the copy test's parameters.

### 2. minor: the refusal page says a `keep_fits=False` run's `replayability` refuses

`docs/technical-reference/scope-and-refusals.md` (new paragraph after the curve replay table):
"Its `fits`, every assessment row and `replayability` then refuse as `api_redirection`".
`_importance_replayability` (`assessment.py`) returns
`Replayability(False, False, False, False, False, ("candidate fits",))` and raises nothing, and
`test_a_run_without_fits_refuses_every_row_with_the_keep_fits_record` pins that record. The
progress entry repeats the claim.

Remediation: "Its `fits` and every assessment row refuse as `api_redirection`, and
`replayability` reads every slot false with the code `candidate fits`."

### 3. minor: "the fit refuses an unsolved pair at a far tighter tolerance" holds only below about a million rows

The claim appears in `DoseResponseScoreReport`'s docstring, the `score_equations` row
interpretation and `_dose_score_item` detail ("restates convergence"), and
`docs/technical-reference/dose-response.md`. The solver's tolerance is
`max(1e-10, 1e-6 * sqrt(mean(w * s0^2) / n))` (`dose_response.py:577`), about
`1e-6 * sd(score) / sqrt(n)`. The package threshold is `1e-3 * SE_scaled / sqrt(n)`, about
`1e-3 * sd(IC) / n`. Their ratio is about `1e3 * sd(IC) / (sd(score) * sqrt(n))`: about 40 at the
test's n = 600, about 10 at the study's n = 8,000, and about 1 near n = 10^6. The node memory
guard admits n in the millions with few nodes, where a logistic-fluctuation pair can stop inside
the solver's tolerance and read `failed` here. The row would then be truthful, but the docs say
it cannot happen.

Remediation: say the solver's tolerance is tighter than the threshold at the sizes the study
measured (n up to 8,000), and that a `failed` row means the solver stopped between the two bars.
Keep the row.

### 4. minor: the user-guide paragraph uses package vocabulary before defining it

`docs/user-guide/conditional-effects.md:127-134`: "the overlap, model and targeting checks of the
fit the curve came from, the four checks above and the targeting curve". CLAUDE.md lists
"targeting" among the words the data-scientist pages must not lean on, and "the targeting curve"
is first explained at line 261.

Remediation: say what the checks are ("the overlap check, the held-out fit of the outcome and
treatment models, and the check that the fit's correction step solved its equations") and name
the targeting curve with a link to its section below.

### 5. minor: plots on a `keep_fits=False` run redirect to a call that refuses

`plotting/_diagnostics.py` `_refuse_unread` raises `API_REDIRECTION` with "Call
cleverly.plotting.calibration(result.fits[candidate])" for every `VariableImportanceResult`, and
`test_a_variable_importance_run_redirects_its_nuisance_plots` pins that for
`variable_importance_no_fits`. On that run `result.fits` raises `KEEP_FITS_REFUSAL`, so the
alternative sends the user to a second refusal. `docs/architecture-invariants.md` (new paragraph)
says "anything that reads a run's fits refuses a `keep_fits=False` run with
`KEEP_FITS_REFUSAL`".

Remediation: raise `CapabilityError(refusal=KEEP_FITS_REFUSAL)` when `not source.keep_fits`, and
pin that in the test for the no-fits kind.

### 6. nit: `CandidateReports` is documented but not exported

`docs/api/results-assessment.md` and `object-index.rst` list `cleverly.assessment.CandidateReports`,
and `CandidateDiagnostics` returns it, but `cleverly.assessment.__all__` does not name it.
Add it.

### 7. nit: `_without` on two edge bases

`Tensor(Linear(["V1"], intercept=False), B)` without `V1` returns `B`, whose terms the product
never held (an intercept-free factor puts `V1` in every product term), so the reduced model is not
nested in the full one. An `Additive` whose only other component is a `Constant` reduces to a
basis that reads no modifier. Both are legal declarations the sweep does not reach. Refuse them
in `_without_refusal`, or state in the docstring that the reduced model need not be nested.

### 8. nit: "those three validation rows" has no antecedent

`docs/technical-reference/structural-dynamic-effects.md:369`: the sentence before names two rows
and four attributes. Name the three rows (`score_equations`, `support`, `nuisance_models`).

### 9. nit (observation, outside X104): point and dose score bars use different scales

The point check (`validation/score.py:622-637`) passes the unscaled `plugin_std_error` to
`score_threshold`, while the stored fluctuation score is on the scaled outcome (`_rule_bar`
converts the declared rule with `span` for that reason). The dose check uses the scaled SE, as
plan m3 required. So a point fit's default bar differs from a dose fit's by the factor `range` (looser for an outcome range above 1). No X104
change is needed. The coordinator may want a fix row for the point bar; a change there could move registered
score columns.
