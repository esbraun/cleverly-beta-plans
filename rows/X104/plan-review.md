# X104 plan review (plan rev 1, code at d6179903)

**Verdict: amend then implement.**

Counts: blocker 2, major 6, minor 8, nit 4.

The row's shape is sound: every supported reading restates a stored number or runs a candidate
fit's own operation, the refusals carry honest codes, and no study is needed. The amendments are
about two unsupported or untestable claims (B1, B2), the variable-importance composition's
interaction with the base facade and the sweep helpers (M1 to M3), undeclared curve refusals and
the EP score reading that the new surface exposes (M4, M5), and a wrong "plots unchanged" claim
(M6).

Scratch scripts behind the numbers below are in `/tmp/claude-0/x104-review/` (cited by name).

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `UNSWEPT` X104 entries at `tests/unit/test_sweep_coverage.py:79-110`; `universe()` reads `method:` from `ASSESSMENT_CAPABILITIES` (175-178); `covered()` reads `assessment_family/fitted_method` (200-203) | confirmed |
| An SNMM fit covers `engine:snmm` and `family:blips` through `config.support_key` | confirmed: `snmm_cov.py` printed `['engine:snmm', 'family:blips', ..., 'method:structural/snmm', 'result:StructuralNestedMeanResult']`, all four SNMM exemptions covered |
| `_FAMILY_METHODS` at `assessment.py:342`; augmented-trial early return at 983; family branches at 3208-3214, 3303-3309; `INTERPRETERS` at 4703; structural redirect rows 546-579 | confirmed |
| `CurveDiagnostics.capabilities/capability` at `_curve_assessment.py:313-337`; `_fit()` at 339-347 raises on every call when the fit is absent | confirmed |
| Today a curve with `fit=None` reads every row available | confirmed: `replayability(curve)` falls through to the point branch (`assessment.py:1944-1946`) and no curve row declares `requires_replay` |
| `CurveDiagnostics` can subclass `DiagnosticsFacade` and inherit its gates | confirmed for the projection curve: `curve_proto.py` ran `capabilities`, `run_all(include_refits=True, ...)` (11 items, all expected statuses) and `validate_result(curve, facade)` on a scratch subclass. Exceptions in M4, M5, m1 |
| `DiagnosticsFacade` already works on an SNMM fit; its `refute` row survives mutation M3 | confirmed: `snmm_m3.py` printed candidates `('blip[A1:1.0:intercept]', ...)`, row available, `refute_refusal` `None` for each default test on the first candidate. No SNMM entry is needed in M3's `fails_on` |
| No density floor in `target_pair`; `support_floor` only labels (`estimators/dose_response.py:787-830`, `src/cleverly/dose_response.py` `target_pair` 516-612) | confirmed: `h_obs = w / g` with no floor; the fit raises on a zero density instead |
| The stored score is the mean weighted score on the scaled outcome; `std_error` is on the unscaled level (`dose_response.py:843-857`) | confirmed. The stored score equals `P_n D*` on the scaled scale, since `psi = mean(omega * integral)`; dividing `std_error` by `scaler.range` gives the scaled SE |
| `std_error` is readable on a below-floor pair | confirmed: `supplies_inference('low_dose_support_plugin')` is `True`; see m3 for the accessor |
| `DoseResponseResult` keeps no nuisance, data or estimator, so a record is needed | confirmed (fields at `dose_response.py:139-148`) |
| `fits` refusal at `variable_importance.py:150-157` (API_REDIRECTION) | confirmed |
| VI admits DRTMLE and CTMLE(strategy="derivative") | confirmed: `vi_methods.py` printed `TMLE accepted tmle`, `DRTMLE accepted drtmle`, `CTMLE-deriv accepted collaborative_tmle`, `AdaptiveIPTW refused`. So `_FAMILY_METHODS["variable_importance"] = POINT_METHODS` (see minor m8) |
| A candidate bound or refutation reads that candidate's own unadjusted estimate, never the BH test | confirmed: each candidate fit's facades read its own `estimates`; BH lives only on the entries (`variable_importance.py:637`) |
| Roadmap P1 at 1642 holds "the truncation curve and the sensitivity analyses and refutations of a curve" (1660); X82 at 1417 and X66 at 1332 hold no dose-response part yet | confirmed; part letter K is free in X82 |
| Point projection precedent refuses every sensitivity route with P1 (`assessment.py:5219-5233`) | confirmed; the curve branch must come before `_tilt_rule()` and the `self._result.data` read (5238-5250), which an `EffectCurveResult` lacks (`curve_proto.py`: `SensitivityFacade(curve)` raised `AttributeError ... no attribute 'data'`) |
| `VariableImportanceResult` in `NOT_FITS` (`test_plotting_result_matrix.py:453`); `DoseResponseResult` has a matrix family (316-328, 691-702) | confirmed. But see M6 |
| No study needed | confirmed: no reading enters `VERDICT_EVIDENCE`, no estimate moves, and every new status restates a stored number or a candidate's own item (once B2 and M5 are fixed) |
| Curve refit cost is small enough for the mutation grid | confirmed: `curve_cost.py` timed calibration 0.04 s, risk_comparison 0.04 s, stability 0.03 s, modifier_stability 0.11 s, targeting_curve 0.12 s at the planned settings; `MUTATIONS` has 10 entries and `KINDS` 127 |

## Findings

### B1 (blocker). The dose-response nuisance control cannot fail

Plan 4.3: "the outcome model's held-out MSE equals the hand computation from the record; a
mutation that reads in-sample instead of out-of-fold predictions changes it (the record keeps only
out-of-fold predictions, so the test builds the in-sample vector from a refit and checks they
differ)". The first half recomputes the MSE from the record it is checking. The second half
compares two vectors the test builds itself, so it measures the data, not the code. If the
implementation filled the record from the targeted fit, from a quadrature node column, or from an
in-sample refit, both halves still pass. The claim "held-out outcome regression" then rests on a
gate that passes for the wrong reason.

Remediation: (a) witness that the record's predictions equal `nuisance.outcome.observed` from an
independent `fit_nuisances(...)` call with the result's folds and seed, or an explicit per-fold
refit; (b) a fold-flip control, as `test_curve_assessment.py:66-90` does for the curve: flip the
outcomes of fold 0, refit, and assert the record's fold-0 predictions do not move while the others
do; (c) a deliberate mutation at the record-building seam (fill it with the targeted vector) that
makes (a) fail.

### B2 (blocker). "Passed when no pair is below the floor" is an unsupported positivity clearance

Plan 4.3 drives the support item "to passed when no pair is" below the floor. The package's support
interpreter never returns `PASSED`: support has no pass criterion
(`assessment.py:4012-4021`), and "a Kish ratio has no derived cutoff, so a status keyed on one would
present a house convention as a finding" (`assessment.py:4755-4758`). The dose floor is exactly such
a cutoff, and it is provisional: X95 records that the fitted Kish size does not separate the
intervals that under-cover from those that do (`docs/roadmap.md:1717-1722`). A `PASSED` row would
read as a positivity clearance that no evidence licenses.

Remediation: `COMPLETED` when no pair is below the floor, with the minimum Kish size, the count
below the floor and the quadrature shift as facts. `WARNING` when some pair is below it, worded as a
restatement of the fit's own label ("N pairs carry the experimental `low_dose_support_plugin`
interval; the floor is provisional, X95"). Keep the nonzero witness both ways, on those two statuses.

### M1 (major). The VI composition is re-gated by the base facade, and inherited methods read the VI result

Plan 3.5 has `CandidateDiagnostics(DiagnosticsFacade)` and `CandidateSensitivity(SensitivityFacade)`
compose candidate rows in `_declared`. The inherited `_gated_map` (`assessment.py:2326-2341`) then
applies `_replay_gated` with `replayability(vi_result)`. Plan 3.1 makes that "summarize when
`keep_fits`; nothing else at the result level". So every composed row with `requires_replay`
(`refute`: `refit_nuisances`; `truncation_curve`: `retarget_cached_nuisances`, `assessment.py:455-472`)
is refused on a VI result whose candidates can run it. That contradicts the plan's own table
("S per candidate"). Other inherited paths read `self._result` as a point fit and break on a
`VariableImportanceResult`: `_bind_arguments` calls `_with_default_parameter` for every available
sensitivity row (`assessment.py:2808-2825`), `_effective_arguments` calls `_evalue_selection`
(2827-2845), every inherited operation method reads `self._result.nuisance`, `.data` or
`.estimates`, and `_run_all` and `validate_result` dispatch on `INTERPRETERS[operation]` with the VI
result (2726, 4812).

Remediation: state the override points. Either keep composed rows out of the base gates (override
`_gated_map`, `_capability_for_arguments`, `_require` to compose the candidates' own resolved rows,
which each candidate facade has already method-, replay-, estimand- and request-gated), or define VI
replayability as the conjunction of the candidates'. Override `_with_default_parameter`,
`_evalue_selection` and `_estimand_candidates` to delegate to the candidates, override every
operation method (or one `_invoke` point), and add one `CandidateReports` dispatch in front of
`INTERPRETERS` used by both `_run_all` and `validate_result`, passing each candidate fit as the
interpreter's `result`.

### M2 (major). The proposed heterogeneity witness cannot be built

Plan 4.4 and M-vi-compose rely on "a candidate with a constant arm cell". Variable importance refuses
such a run: `vi_constant.py` printed `constant_arm_cell_plugin supplies inference: False` and
`raised CapabilityError .pvalue is not defined here. An estimate reports no confidence interval, no
p-value ...`, because the BH step needs every candidate's p-value (`variable_importance.py:637`). So
the composition mask has no witness as planned.

Remediation: pick a heterogeneity that VI accepts and that changes a row's availability. One
candidate: `covariates=["W", "X2"]`, `candidates=["X1", "X2"]`, `adjust_for_other_candidates=False`,
so X2 adjusts for `W` alone and its `benchmark` refuses ("cannot drop every covariate") while X1's
runs. Check it before relying on it. Then audit every existing mutation's `fails_on` against each new
kind, because `test_the_sweep_fails_on_exactly_the_named_kinds` runs every mutation on every kind
(`test_capability_row_sweep.py:114-131`). With that witness, M8 (`_benchmark_gated` identity) would
fire on the heterogeneous VI kind and must list it.

### M3 (major). The sweep helpers need changes the plan says they do not

Plan 3.6: "`sweep_arguments` and `problems` read `result.diagnostics` generically, so they need no
change beyond the per-kind arguments". Two helpers read the result directly. `_fillers`
(`_capability_sweep_support.py:2504-2515`) reads `result.data` for `covariates`, and `_first_estimand`
(2488-2501) reads `result.estimates`. A `VariableImportanceResult` has neither. On an ordinary-like
candidate the benchmark row defers on `covariates` (`ord_args.py` printed
`{'refute': {'n_replicates': 1}, 'benchmark': {'covariates': ['W1']}}`), so the composed VI row
defers and `fill_deferred` raises `AttributeError` ("reading the rows raised").

`Kind.build` is also not isolated for the nested fits. It is `dataclasses.replace(result)`
(2203-2214). For a curve kind the copy shares `curve.fit`, and for a VI kind it shares `kept_fits`.
Those inner fits keep their own `assessment_cache` and memoized facades across tests. That breaks the
guarantee `test_each_build_is_a_fresh_copy_of_one_fit` states ("never a report or a facade another
one filled", `test_capability_row_sweep.py:74-82`). A mutation test can then read an answer cached
before the mutation.

Remediation: make `_fillers` and `_first_estimand` VI-aware (a covariate in every candidate's
adjustment set, the shared alias). Have `build` copy nested fits (`replace(curve, fit=replace(fit))`,
`replace(vi, kept_fits={k: replace(f) ...})`, with an EP fit's nuisance fit too). Extend the
fresh-copy test to one curve kind and one VI kind.

### M4 (major). Curve rows read available where the call refuses fit-wide

The sweep exists to catch this, and the plan adds curve kinds without declaring these rules.
`ep_curve.py`, on the plot tests' EP curve (one modifier, declared sieve), printed:
`modifier_stability raised CapabilityError the basis reads fewer than two modifiers ...` and
`stability raised CapabilityError The sieve declares 2 terms per component at n = 500 ...`. Both rows
read available. The code holds three more fit-wide refusals that rows do not declare. A constant
curve refuses `stability` (`_curve_assessment.py:597-602`). A producing fit with `repeats > 1`
refuses `targeting_curve` with `TARGETING_REPEATS_REFUSAL`, an INFERENCE_GAP
(`_curve_assessment.py:797-798`). A one-modifier projection refuses `modifier_stability` (666-671,
pinned by `test_curve_assessment.py:132-138`). As planned, a `curve_ep` kind either fails the sweep or
is chosen to avoid these cases, which is a pass for the wrong reason.

Remediation: add `effect_modification` rules in `assessment_capabilities` that read the same
predicates as the calls (modifier count and declared columns; repeats; the stability alternative's
sieve check; zero spread), each refusing with the call's own record. Factor the predicates so the call
and the row share them. Add a kind or unit witness for each (a one-modifier curve, the EP curve
above, a repeated projection curve).

### M5 (major). An EP curve's score row would read FAILED

`_score_item` (`assessment.py:3843-3878`) reads `report.rows` and `report.passed`, which
`DebiasingScores` (`estimators/ep.py:1116-1180`) lacks. `ep_curve.py` printed
`score_equations DebiasingScores failed 0 score row(s); worst abs(score) / threshold = nan`. The new
`validate()` and `assess()` would publish that on every EP curve. Plan 3.1 says "check ... if it does
not, add the branch" but sets no status. No tolerance or scale is derived for raw debiasing scores,
because the EP curve carries no standard error, so a pass rule would be a new verdict.

Remediation: a `DebiasingScores` branch returning `COMPLETED` with `max_after` and the feature count
as facts and no pass rule. Test 1(b) asserts that status and that the stored scores reach the detail.
A mutation control returns the generic path and fails the test.

### M6 (major). Plots do read the diagnostics facade; pinned plot outcomes change

Plan 6: "Plots: unchanged ... No plot reads an assessment facade". `calibration()` and `learners()`
probe `hasattr(source, "diagnostics")` and call `source.diagnostics.nuisance_models()`
(`plotting/_diagnostics.py:229-234`, 950-956). After this row the dose-response fit answers with a
`NuisanceDiagnostics`. Its binary outcome model makes `calibration` draw, and `learners` reaches the
reports path. The SNMM's `diagnostics.nuisance_models()` raises the API_REDIRECTION row, so the
pinned `EXPECTED` entries change: `dose_response` learners and calibration
(`test_plotting_result_matrix.py:698-699`) and `structural_nested_mean` learners and calibration
(710-711). Every new kind also enters `test_no_plot_crashes_on_a_capability_sweep_kind` (1095-1102).
That includes the VI kinds, which no plot test has run before. Today they refuse cleanly
(`vi_plots.py`: every plot returned a `TypeError`/`CapabilityError` refusal for both `keep_fits`
values). The plan must still say what each plot does once `vi.diagnostics` exists.
`_overlap_time.py:545` and its margin note (587) read the renamed field.

Remediation: rewrite section 6 with the new pinned outcome per plot for the dose-response, SNMM and
VI results. Say whether drawing the dose outcome model's calibration is intended, which is a
restatement and acceptable. Have the SNMM `learners` plot read `structural_diagnostics.learner_diagnostics`
or refuse with the redirect, and list the `EXPECTED` edits.

### m1 (minor). The inherited `influence()` crashes on the new facades

`DiagnosticsFacade.influence()` (`assessment.py:3320-3384`) reads `self._result.config` and
`.estimates`. On the curve subclass, `curve_proto.py` printed
`influence raised AttributeError 'EffectCurveResult' object has no attribute 'config'`. A
`DoseResponseResult` has no `config` either, though its estimates do carry influence curves. The VI
facade would read its own result. Remediation: refuse `influence` explicitly on the curve and VI
facades, and either support it on the dose-response fit (an `alpha` branch) or refuse it there, with
a test each.

### m2 (minor). Split the curve's summary and refit replay slots and keep one refusal text

Today `_fit()` refuses when `fit.estimator is None`, even for the three summary reads
(`_curve_assessment.py:339-347`). The plan's summarize slot reads only "keeps its producing fit".
With a fit whose estimator is gone, the row would read available and the call would refuse. Have the
summary reads check `fit is not None` and the refits check the estimator. For a `TMLEResult` producer,
derive the refit slot from `replayability(curve.fit).refit_nuisances` so the refit preflight
(`assessment.py:1953-1957`) propagates. The replay gate's record drops today's alternative ("Assess
the curve in the session that fitted it ..."), so carry it through or accept the loss explicitly.

### m3 (minor). Use the package's score threshold and state what the dose score check can see

`score_threshold` (`validation/score.py:133-173`) exists so that no caller copies the arithmetic, and
it uses the largest finite SE of the fit, not each pair's. Call it with the pairs' scaled SEs read
from `plugin_std_error`, and say which SE it uses. The fit refuses an unconverged pair at
`tol = max(1e-10, 1e-6 * sqrt(mean(omega * initial**2) / n))` (`dose_response.py` `target_pair`,
`src/cleverly/dose_response.py:577`, 588 and 606; refusal at `estimators/dose_response.py:817-823`). That is far
below the package bar for any memory-feasible n, so a stored fit cannot fail the check. The docs
should say it restates convergence. The 0.5x/2x scale test is still the right control.

### m4 (minor). A dose fit with `cross_fit=False` has in-sample predictions

The record's "out-of-fold" predictions are in-sample on an in-sample fit. Set the report's
`evaluation` from the folds, as the point report does (`validation/nuisance.py:1078-1080`), and drop
"held-out" from the row text where it is not.

### m5 (minor). The VI status combination rule is incomplete

`_SUMMARY_CHECK_ORDER` holds only FAILED, WARNING and PASSED (`assessment.py:235-239`). Candidate
support and nuisance items are `COMPLETED`, and a candidate call can raise inside a composed call.
Specify the full order (FAILED > WARNING > PASSED > COMPLETED). Specify that a candidate's
`CapabilityError` makes the composed call raise, naming the candidate, so the sweep reports
"declined" rather than a partial report.

### m6 (minor). The test and doc lists miss files the change touches

Tests:

- `test_structural_refutation.py:240-251` reads `structural_result.diagnostics.<name>` to check the
  redirect.
- `test_assessment_contract.py:263-293` pins the family set, which `dose_response` joins.
- `test_summary_coverage.py:108-129` discovers every public class with `summary`/`to_frame`, so the
  new report classes need fixtures.
- `test_variable_importance_retention.py:185-210` constructs `ImportanceFacts`.
- `test_structural_nested_mean.py:1094-1099`, `test_plotting_x100.py:592-662`,
  `summary_fixtures/_record_readers.py:315-324` read the renamed field.

Docs:

- `docs/user-guide/conditional-effects.md:105-125`, the reader page for `curve.diagnostics`: add
  `assess()` and the saved-curve refusal.
- `docs/api/results-assessment.md`: the new public classes.
- `docs/technical-reference/scope-and-refusals.md`: the new refusal rows.
- `docs/architecture-invariants.md:287`: the VI `keep_fits` row.
- `structural-dynamic-effects.md:367` (listed already).

`docs/examples/model-based-over-time.ipynb` and its semantics file do not read the SNMM field (only a
printed study note at line 444), so drop them from the list. So does
`method-evidence/structural-nested-mean.md`.

### m7 (minor). `Kind.arguments` needs a signature change

`sweep(result)` and `sweep_arguments(result)` take the result only, and both test functions call them
that way (`test_capability_row_sweep.py:41-42`, 123-125). Thread the kind, or its arguments, through
both. The arguments are per operation (`{"calibration": {"n_folds": 2}, "stability": {"n_seeds": 2}, ...}`):
`n_seeds` belongs to `stability` alone (`_curve_assessment.py:569`).

### m8 (minor). Declare the VI methods that exist, with a kind for each

VI admits all three point methods (claims table). Set `_FAMILY_METHODS["variable_importance"] =
POINT_METHODS`. Then `method:variable_importance/drtmle` and `/collaborative_tmle` enter the universe,
and each needs a kind (`variable_importance_drtmle`, `variable_importance_ctmle`). Otherwise
`gaps()` fails. Drop the "only if" conditions.

### n1 (nit)

Table 1 says the dose support report carries a "density floor". It carries the Kish
`support_floor` and the minimum density, and there is no density floor.

### n2 (nit)

`NODE_MEMORY_BUDGET` is at `dose_response.py:54`, not 59. The point-only `refits` assertion is
`test_capability_row_sweep.py:69-71`, not line 77. "roadmap X82 (part K, 7)" is garbled.

### n3 (nit)

The dose missingness refusal says the fit "refuses a missing outcome". The fit refuses it as an
IMPLEMENTATION_GAP naming X10 (`estimators/dose_response.py:304-311`). Word it as "this fit has no
missing outcome; the estimator does not yet accept one (X10)", keeping NOT_APPLICABLE.

### n4 (nit)

The repo keeps no release-note fragments (`docs/development/releases.md:74`), so drop the
conditional line.

## Checks with no finding

- Theory: the refusal codes are honest. Curve sensitivity: IMPLEMENTATION_GAP P1, held at
  `roadmap.md:1660`. Dose `refute` and the bounds: IMPLEMENTATION_GAP, X82 part K, which the row adds;
  the smoothed pair is a linear functional of the outcome regression with representer `w/g`, so the
  bound is a natural extension. Dose `simulated_confounding`: X66, new part. `evalue`: NOT_APPLICABLE,
  since a pair is a level (`scale="level"`, `estimators/dose_response.py:845-850`). `truncation_curve`
  and `corrections`: NOT_APPLICABLE, as the SNMM precedent does. No choice trades quality for cost.
- Linear-remainder check: no interval ships.
- Studies: none needed (claims table).
- SNMM under the existing mutations: the identity `_refute_gated` changes nothing on the sweep's
  estimand.

## Open questions

1. SNMM `support` and `nuisance_models` stay redirects: agree, per the 2026-11-14 decision. Update
   the alternative text to `result.structural_diagnostics.*` and the redirect test (m6).
2. Compose or redirect for VI: compose. A redirect-only surface would satisfy the sweep with an empty
   `must_run` and give no witness. Composition names the failing candidate, which is the useful
   answer. It needs the M1 to M3 amendments, and the docs must say that each candidate's reading is
   unadjusted for the m candidates.
3. The O(n) dose nuisance record: keep it, with B1's witness and m4's evaluation label.

## Rev 2 re-review

**Verdict: implement.** Rev 2 resolves every blocker and major. The changes introduce no new
blocker or major. Three new minors (r1 to r3) can be fixed during implementation.

| finding | rev 2 | resolved |
| --- | --- | --- |
| B1 nuisance control cannot fail | 4.3: independent `fit_nuisances` equality, fold-flip control, mutation at the record seam, in-sample label | yes. Fix `q_bounds` in the fold-flip fit so the scaler cannot move with the flipped outcomes |
| B2 dose support "passed" | 2 and 3.1: `completed` or `warning`, never `passed`, X95 wording; test both ways | yes |
| M1 VI re-gated by base facade | 3.5: `_gated_map`, `_capability_map` and `_capability_for_arguments` are overridden to compose the candidates' resolved rows; helpers delegated by grep audit; one `_invoke`; one `CandidateReports` dispatch for `_run_all` and `validate_result`; VI replayability is the conjunction and is not re-gated; refute witness in 4.4 | yes |
| M2 infeasible witness | `variable_importance_mixed` (one-covariate candidate, `benchmark`), with a fallback if it does not hold; audit of existing `fails_on`, and M8 gains the kind | yes |
| M3 sweep helpers and build isolation | VI-aware `_fillers` and `_first_estimand`; nested-fit copies in `Kind.build`; fresh-copy test extended | yes |
| M4 undeclared curve refusals | rules for `modifier_stability`, `stability` (zero spread, sieve) and `targeting_curve` (repeats), with witness kinds and the M-curve-rules mutation | yes, see r3 |
| M5 EP score reads failed | `DebiasingScores` branch reads `completed` with no pass rule; test plus mutation | yes |
| M6 plots | section 6 lists the new outcomes and the no-crash kinds; VI plots refuse `CandidateReports` with a redirect | yes, see r1 |
| m1 `influence` | supported on dose response, refused on curve and VI | yes. It is a bare method (no row in `ASSESSMENT_CAPABILITIES`, `assessment.py:3320`), so the method raises the record directly, the plan's fallback branch |
| m2 replay slots | summary needs `fit is not None`; refit reads the producer's `replayability`; alternative kept | yes |
| m3 score threshold | `score_threshold` with scaled `plugin_std_error`; docs say it restates convergence | yes |
| m4 in-sample label | `evaluation` set from the folds | yes |
| m5 status order | FAILED, WARNING, PASSED, COMPLETED, then the omissions; a candidate raise propagates | yes |
| m6 test and doc lists | all files added; tutorial dropped | yes, see r2 |
| m7 `Kind.arguments` | per-operation mapping threaded through `sweep` and `sweep_arguments` | yes |
| m8 VI methods | `POINT_METHODS`, with drtmle and ctmle kinds | yes |

New minors:

- **r1.** Section 6 says the SNMM `learners` plot "keeps drawing". Today it refuses
  (`test_plotting_result_matrix.py:710`: "TypeError: learners() cannot read the nuisance"). The GLM
  fixture also has empty `learner_diagnostics`, so reading the renamed field still refuses. The
  `calibration` text also changes, because `snmm.diagnostics.nuisance_models()` now raises the
  redirect. Pin both outcomes as the code gives them, as the plan already says for dose response.
- **r2.** 4.6 adds `variable_importance` to the family set of
  `test_assessment_contract.py:272-280`. That test asserts the set equals the families present in
  `ASSESSMENT_CAPABILITIES`, which holds no VI row, so add `dose_response` only.
- **r3.** M-curve-rules must patch the row-side application of the rules, not the shared predicate
  helper. Patching the helper removes the refusal from the call as well. Row and call would then
  agree, the sweep could never report "declined", and the mutation meta-test would fail. Register
  the row-side function as the seam.
