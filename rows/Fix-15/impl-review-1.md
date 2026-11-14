# Fix-15 PR 1 implementation review 1

Commit `65e5834` on `claude/project-thread-abqnh4`, reviewed 2026-11-14 at medium depth against
plan rev 2 and `plan-review.md`. Probes ran on the committed tree (clean working tree) with
`.venv/bin/python`. I did not run the sweep module, because another run was in progress. The
sweep failure in finding 1 was reproduced with the sweep's own helpers.

**Verdict: fix then merge.**

Parts A, B and C are correct where they run. The df rule matches the fit over stratum rows,
weights and CV-TMLE fits. The default-estimand helper and the facade branch agree, and the
truncation helper closes X62's row and call disagreement. But the zero-candidate deferral that
review finding 1 asked for makes `test_capability_row_sweep.py` fail on two existing kinds,
because the sweep fills the deferred `estimand` with a name the bounds cannot take. Several
witnesses the plan names are missing, and three contract docs still describe the old rule.

## Findings

### 1. high: the sweep fails on `par+missing` and `natural_course_study`

Evidence. On `65e5834`, with `sweep_arguments` and `problems` from
`tests/unit/_capability_sweep_support.py`:

```
par+missing ['par', 'paf']
 bare row deferred ('estimand',)
 args {'estimand': 'par'}
 resolved passed None
 problems ["assess raised ValueError: estimand must name an arm mean, a contrast, att, atc, rr or or
   of this fit (atc, ate, att, ey0, ey1, ey[0], ey[1], or, rr), ...; got 'par'"]
natural_course_study ['ey_obs']
 args {'estimand': 'ey_obs'}  ->  same "assess raised ValueError ... got 'ey_obs'"
```

The row now defers correctly. `fill_deferred` then supplies `_fillers()["estimand"]`, which is
`next(iter(result.estimates))` (`_capability_sweep_support.py:1168`). That is `par` or `ey_obs`,
which `_named_targets` does not contain. With an explicit estimand the gate passes
(`assessment.py:2408`), the row resolves `passed`, and the call raises `ValueError`. So
`test_every_row_a_request_resolves_available_answers_it[par+missing]` and
`[natural_course_study]` fail. Every `test_the_sweep_fails_on_exactly_the_named_kinds[*-par+missing]`
and `[*-natural_course_study]` case fails too, M0 included, because `sweep` finds a problem
without any mutation. `multi_arm` and `drtmle+missing+multi_arm` pass only because their first
reported name happens to be eligible.

There are two defects here. The test filler picks an ineligible name. The library also lets a
row resolve available for an explicit name that the call rejects, which breaks the documented
contract: "A name the fit never reported, an unsupported contrast ... report `unavailable`"
(`validation-methods.md:755-757`).

Fix.
- Required: make the sweep's `estimand` filler per operation. Take the first candidate the
  deferred row names (`facade._estimand_candidates(operation)[0]`), and fall back to the first
  reported name only when the row lists none.
- Recommended, and needed for the documented contract: a request rule for `marginal_bounds`.
  When `arguments["estimand"]` is neither a key of `_named_targets(result)` nor a reported
  stratum alias, resolve the row `unavailable` with the call's own message. The simplest form
  is a small `marginal.estimand_refusal(result, name) -> Refusal | None`, read by both
  `_resolve_target` and the facade's request resolution. Add a witness:
  `par+missing` with `estimand="par"` reads unavailable, and `estimand="ate"` runs.
- Rerun the sweep module in full before merge, and record its `--durations`.

### 2. medium: `marginal_bounds` is missing from `must_run` on 21 existing kinds

Evidence. Plan rev 2 and review finding 3 require `"marginal_bounds"` in the `must_run` of every
kind where it runs. The commit adds it only to the four new kinds. Probe (row resolved under
`sweep_arguments`): it is available on `ordinary`, `binary`, `missing`, `multi_arm`,
`ctmle_oat_shared`, `weighted`, `stratified`, `clustered`, `drtmle`, `drtmle+missing`,
`drtmle+missing+multi_arm`, `drtmle+composite`, `ctmle_ordered`, `rr+missing`, `par+missing`,
`joint+missing`, `split_plan`, `drtmle_companion`, `natural_course_study`,
`reconfigured_stratified` and `reconfigured_unbounded_scale_ate`. None of them lists it. The
multi-arm kinds are the sweep-level witness that the deferral is lifted by an estimand. The
two zero-candidate kinds are the witness for finding 1.

Fix. Add `"marginal_bounds"` to those kinds, probably by adding it to `_ARM` and to the
`_LIVE` kinds above, and confirm with `ran()`. Do this after finding 1, so that `par+missing`
and `natural_course_study` actually run it.

### 3. medium: witnesses the plan names are missing

Evidence. `tests/unit/test_marginal_reference_and_default.py` has A1, the mutation control, a
40-cluster normal case, the summary line, B1, B3, C1 and the hazard witness. These are absent:

- **A2, stratum df.** Plan §4 requires it. A probe shows the code is right. With
  `make_clustered(600, cluster_size=20, seed=7)` and `V = cluster < 12`, the bounds give
  `ate[V='a']` df 10, `ate[V='b']` df 16 and `ate` df 28, each equal to the estimate's
  `reference_df`. A mutation that reads all rows would give 28 for both strata. Add this test.
- **A4, CV-TMLE.** Review finding 4 asks for it. Probe: a `cv_evaluation=True`, 5-fold,
  30-cluster fit (`estimands=("ate","ey1","ey0")`, `q_bounds` set) gives
  `estimate.reference_df == 25` (J − V) and `bounds.reference_df == 28` (J − 2). The code is
  right, but no test pins it. Add it, with a mutation that reads `estimate.reference_df`.
- **Threshold pair.** Only J = 40 is tested. Add J = 39 → df 37. The 12-cluster case shows that
  the t branch runs, but not where it stops.
- **B2 zero-candidate witness.** Review finding 1 requires it: on `par+missing` and
  `natural_course_study`, the row is deferred, the bare call raises, and `estimand="ate"` runs.
  Nothing tests this, and the gap is how finding 1 got through.

Fix. Add the four tests. Each is cheap, since all use in-sample linear fits.

### 4. medium: three contract docs still state the old default rule

Evidence. The commit edits only `validation-methods.md` §marginal. These still contradict it:

- `docs/user-guide/results-assessment.md:462-475`, the table of operations that defer on an
  ambiguous default. `marginal_bounds()` is not listed, though it now defers. Line 800 still
  says the bounds "cover two-arm and multi-arm" fits, and does not say that a multi-arm fit now
  needs `estimand=`.
- `docs/technical-reference/validation-methods.md:725-750`. The operation table omits
  `marginal_bounds`. The count table's "none → keeps the fit's own refusal" row is now false for
  `marginal_bounds`, which defers with every name the bounds take.
- `docs/architecture-invariants.md:581-584` says "A fit that reports no eligible parameter stays
  `unavailable`". `marginal_bounds` is the exception, and the reason is that the bounds take
  unreported parameters.

Review finding 2 listed all three.

Fix. Add a `marginal_bounds()` row with default `None` ("the fit's reported parameter") to both
tables. Add a sentence that this route defers in the zero case, because an explicit name runs.
Fix line 800. Then run `python -m tests.prose`, refresh the ledger, and run `nox -s docs`.
`tests/unit/test_documentation_prose.py` passes on the current tree.

### 5. low: the new doc paragraph overstates the Γ = 1 match

Evidence. `validation-methods.md` §"Reference distribution" says "so at Γ = 1 the set interval
is as wide as the fit's interval". The bound's Γ = 1 point is the cross-fitted AIPW mean with
its own standard error, not the TMLE estimate's. The new test needs `abs=0.05` on the ratio for
that reason. On a CV-TMLE fit the fit uses t with J − V df while the bound uses J − 2 (probe:
25 against 28), so even the reference differs. Review finding 5 also asked to rewrite the
"Interval" formula ($z = \Phi^{-1}(\cdot)$, line 2448) as the two-sided `level` quantile of the
fit's reference, and to name the 40-cluster threshold. The module docstring
(`sensitivity/marginal.py:77`) still states the normal $z$ alone.

Fix. Write "uses the same small-cluster t convention as the fit (J − 2 over the bounded rows,
below 40 clusters)". Drop "as wide as". State that the union-bound claim is asymptotic as
before. Update the formula and the module docstring.

### 6. low: `reference_df` reaches neither the assessment item nor the frame

Evidence. Plan §3 asks for "the frame column, the summary line, and `_marginal_item`". Only the
summary line shipped. `to_frame()` emits the row fields only, and `_marginal_item`
(`assessment.py:4345`) does not mention a t reference.

Fix. Append `"; t reference, {df} df"` to the item when `reference_df` is set. Either add a
frame column or record in the PR that the frame stays row-only.

### 7. low: test quality

- `test_the_combined_report_bounds_the_reported_parameter` asserts
  `"att" in item.detail or "att" in str(item.report)`. The second clause can pass on unrelated
  text. Assert `item.detail.startswith("att bounds")`.
- C1 compares `raised.value.refusal == row.refusal`. Review finding 9 asked for identity
  against the module constants (`row.refusal is collaborative.TRUNCATION_REFUSAL`, and
  `drift.TRUNCATION_REFUSAL`). That form also shows which method raised which refusal.
- The C1 test takes 23.7 s, because it fits a C-TMLE at n = 600 with `selection_folds=3`. Build
  through `KINDS["survival_drtmle"]` and `KINDS["survival_ctmle"]` instead (5.6 s warm for the
  C-TMLE sweep).

### 8. info: sweep cost of the new kinds

Warm sweeps measured: `atc` 4.7 s, `ordinary` 4.2 s, `rr` 0.1 s, `survival_drtmle` 1.5 s,
`survival_ctmle` 5.6 s. The first cold `att` sweep took 62 to 93 s, which is imports and the
default boosted learners of `marginal_bounds`. The cost is acceptable. Review finding 8's
option still stands: pass linear `quantile_learner` and `pseudo_outcome_learner` to
`marginal_bounds` in `sweep_arguments`. Once finding 2 adds about 20 kinds that run the
bounds, check the mutation-table wall time.

## Checked and sound

- **df rule.** `_reference_df` uses the same mask as the bound's mass
  (`marginal.py:1056`, `strata == target.stratum`). It passes weights only when `is_weighted`,
  and `cluster_reference_df` drops zero-weight clusters. The result matches
  `InferenceRecord.reference_df` for the non-fold-evaluated case. It cannot raise on a bound
  that runs (the influence-curve status needs at least 10 clusters per stratum). An unreported
  target reads all rows (open question 2).
- **Default rule and facade.** `default_estimand_candidates` gives `("ate",)`, else the
  reported eligible names, else every name. The `marginal_bounds` branch of
  `SensitivityFacade._estimand_candidates` returns `()` for one candidate, so
  `_with_default_parameter` substitutes nothing and the free function resolves the same name.
  Two or more candidates defer the row (`_substitutes_estimand=True`, threshold 2).
  `_defaults_to_ambiguous_estimand` is untouched, so `test_assessment_contract.py:752-785`
  holds.
- **Callers.** Every caller passes `estimand` or uses a fit that reports `ate`:
  `tests/studies/marginal_bound_coverage.py:176` (default TMLE fits, `ate`),
  `docs/examples/point-treatment-tmle.ipynb` and `plots.ipynb` (`ATE(reference=0)` reports
  `['ate']`, probed), `results-assessment.md:794` (`plugin_fit`, `ate`), the plotting tests'
  `binary_fit`, `summary_fixtures/sensitivity.py:254`, and `test_learner_seeding.py:383`. The
  only multi-arm bare call (`test_marginal_sensitivity_compositions.py:112`) was replaced as
  planned. `assess()`/`run_all` reach a multi-candidate fit only through the deferral.
- **Truncation helper.** `longitudinal_truncation_refusal` returns the same module constants
  that the call raised before, in the same order. The row branch moved from
  `estimator in (gcomp, gformula)` to `family == "longitudinal"`, which is equivalent, since
  `estimator` is `None` off the longitudinal family. A hazard LTMLE row stays available.
- **Witness strength.** A1's mutation control is real: forcing `df=None` breaks the t identity.
  The ATT/ATE witness is nonzero: at Γ = 1, `att` lower 0.1681 against `ate` lower 0.1553, a
  difference of 0.0128 > 0.005. B3's item reads `att bounds at gamma=2: ...`.
- **Docstrings.** The `reference_df` Parameters entry and the docstrings of
  `default_estimand_candidates` and `longitudinal_truncation_refusal` follow the numpydoc
  `name : type` form. The private helpers need none.
- **Studies.** Result-neutral as claimed: no registered cell is clustered below 40.
- `tests/unit/test_marginal_reference_and_default.py` passes: 12 tests in 24 s.
