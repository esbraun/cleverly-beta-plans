# X321 implementation review

**Verdict: merge after fixes.** Blocker 0, major 4, minor 9, nit 3.

Reviewed: `git diff 81c9bc73...9db1c321` against [plan.md](plan.md) rev 3, items A, B, C and E and sections 3, 4 and 7.
The missing study D, its evidence page and grid row, and the PR body were not counted.

## Verified, no finding

- **Numbers.** 192 calls at base and at head (`omitted_variable_bounds` at four levels, `rho = -0.5`, three null
  values, `robustness_value`, `evalue`, `marginal_sensitivity_bounds`) agree in every value apart from the license keys.
  27 of the 192 ended in the same refusal or error on both sides. The fits: a wide in-sample ATE, clustered and weighted, continuous,
  three repeats, `alpha_sig=.1`, stratum with missing outcomes, cross-fitted and in-sample `DRTMLE`, O1 to O5, E3, E4,
  SH1, S1, S4, S6, S7, and a weighted O1.
- **Level and strength.** Every licensed row reads licensed at its measured level only, and an `ovb_limit` strength
  past .274 reads descriptive, on each fit above. Joined rules, repeats, `DRTMLE` and an in-sample marginal bound stay
  descriptive. Greedy `CTMLE` is refused before a reading.
- **Pattern: callers of `resolve`.** No other caller prints a confidence limit without its level. The tilt passes its own;
  the survival diagnostics, the refuters and the reassignment test have no level.
- **Deviations.** No `cap_width`: `width_fault`, `WIDTH_CLAUSES` and one decision function are simpler and leave one
  place to change. `cap_by_estimate` folded in: its cases are still tested. `configuration` as a fifth field: needed, since
  the summary, report and figure must tell "no such study" from a named cause.
- **Tests.** 616 passed in nine modules. Twelve of 19 mutations were caught: an added level on a row, a fixed level for
  `rva_reading`, a `studied_gamma` that reads the passed level, `rr[V=2]` as an estimand kind, no SG strength cap, no support label
  for the cap, `__reduce__` without causes, a repeated note, the figure's sentence, an ignored unread width, the report's reason, and
  the sentence of an uncovered fit. Seven survived: findings 1 (two), 8 (two) and 9 (three).
- **Rates.** On 40 fresh draws each, O2 `cde_z1` and E3 `rr[V=2]` read `sparse_arm_plugin` 40 times, in line with 199
  of 200 and 99 of 100.
- ruff, the format check and mypy on the changed modules pass. No compatibility code. No 3.11 to 3.13 difference found.

## Major

**1. Nothing stops a row from citing the two withdrawn cells again.**
`tests/unit/test_sensitivity_limit_coverage_registry.py:177` (`_check_scope`), `:190`.
Input: put `"cde_z1"` back in `_SG_OVB_CELLS["O2"]`, or `(0, 1, 2)` back in the cells of the `stratum` row. All 616 tests
pass in both cases. `test_each_row_covers_every_cell_it_names` reads the committed `cells.csv`, which still says
`influence_curve` for `cde_z1`. For `rr[V=2]`, `_check_scope` returns early and so accepts a cell that lies outside the row.
Plan section 4 asks for a fresh draw per cited cell at the shipped code, with these two as mutation controls.
Fix: for each cited SG cell, fit one declared draw and require the row to cover it, as
`test_each_row_covers_a_declared_fit_of_every_cell_it_names` does for the learned rules. Drop the early return for a cited cell.

**2. The docs say the `intermediate` row covers `Z = 0` only; the code licenses `Z = 1` too.**
`docs/technical-reference/validation-methods.md:1988`, `docs/technical-reference/method-evidence/ovb-limit-coverage.md:144`
and `:158` ("so its limits stay descriptive").
Input: the O2 law and fit at n = 8,000 or 20,000, `level=0.975`, cf .3 and .2, the estimate at z = 1. Its status is
`influence_curve` and `limit_licensed` is `True`. The same happens at n = 2,000 when Z is relabelled. The configuration holds
the estimand kind `ate` for both levels, and no cited cell measured z = 1. The row's sentence discloses this. Plan
review 2 asked for the same words in the docs table, which has only half of them, and the evidence page says the opposite.
Fix: say that the row was measured at one level, does not key the level, and also licenses the other once its arms clear the
floor. A key on the level would be the stronger fix.

**3. The learned-rule evidence page still claims a license at .95.**
`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:36`: "a licence at the default `level=0.95` rests on
the same center, standard error and interval rule". There is no such license now, and line 336 of the page says the opposite.
Fix: delete the clause, and say that the rows cover .975 only.

**4. The learned-rules guide states when a study covers the limits, without the level.**
`docs/user-guide/learned-rules.md:210-215` and `:304-312`. Both list the conditions under which "a simulation study covers
them". At the default level every such fit now reads descriptive, so a reader who meets each listed condition is told
something false.
Fix: add the level to both lists (`level=0.975`).

## Minor

**5. A false cause on an E-value with a refit replicate variance.** `src/cleverly/sensitivity/evalue.py:1397`,
`src/cleverly/validation/_interpretation.py:3742`.
Input: `replicate_variance="refit"`, 40 JK1 columns, an in-sample GLM with 78 columns, `evalue(fit, "rr")`. The reading says
that the width "can make these limits too narrow". `inference.md:680` says that such an interval does not read training residuals, and the
fit's own label states no direction. Fix: use a clause with no direction for a refit interval.

**6. An in-sample learned rule past its studied width does not name it.** `src/cleverly/validation/_interpretation.py:3742`.
`width_fault` does not know the learned-rule sentence ("The rule was learned and evaluated on the same ...").
Input: the S10 fit on 700 rows. The label states the width; the reading, both summaries and `to_dict()` do not.
It is descriptive anyway, because no row covers an in-sample rule. `inference.md:685` says the limits "name the width" on such
a fit. Fix: read that sentence too, or limit the claim in the docs.

**7. "Could not be counted" and "names each cause" claim too much.** `docs/technical-reference/validation-methods.md`,
"The width", the paragraph after it, and the E-value section.
(a) A plain in-sample fit with a random forest has no countable columns, yet its bound and its E-value have
`limit_reading is None`: the label names the Donsker condition and not a width. (b) On a fit that no row covers, such as
three repeats at `level=.9`, `causes` holds `configuration` alone, so the level is not named as a cause. Fix: say "a learner in the
Donsker classes whose columns could not be counted", and "each cause that holds beside a row that covers the rest of the fit".

**8. Two guards for a second study have no test.** `src/cleverly/validation/_interpretation.py:1657` and `:3653`.
`pending_limits(row.study_ids[:1])` and removing the duplicate-study `ValueError` both survive. Plan section 3, item 9
exists so that no reader skips the second study. Fix: a two-study test row, with the second one pending. Do this before study D is registered.

**9. Three rules have no witness.** Each mutation survives.
(a) `interval_reference(sided="one", level=0.5)` accepted again, `src/cleverly/inference/influence.py:3819`.
(b) `_limit_reason` without the generic clause when `configuration` stands beside a width, `src/cleverly/assessment.py:5779`.
(c) `evalue._limit_reading` reading the source's label and not the combined one: the only test makes the source the wide
one. Fix: one assertion each; for (c), a narrow source beside a wide derived ratio.

**10. Stale docstrings on `None`.** `src/cleverly/sensitivity/omitted_variable.py:3126-3132` says that `limit_reading` is `None` "on the
shipped bound, whose limits carry registered coverage evidence". A wide plain fit now has a reading, and the property beside
it says that `None` means "not assessed". `EValue.limit_reading` (`evalue.py:307`) says both in one sentence. The return section of
`robustness_value` (`omitted_variable.py:4947`) says that `limit_licensed` appears only when `features` is not empty.
Fix: one wording for the three, "not assessed, or a width".

**11. 199 of 200 and 99 of 100 have no source in the repository.** `ovb-limit-coverage.md:158`,
`evalue-limit-coverage.md:79`. The draws live in the plans repo only. Fix: with the test of finding 1, cite it and say
"nearly every draw", or commit the count.

**12. A notebook still says that a study covers these limits.** `docs/examples/interventions.ipynb`, the details under the
omitted-variable bound: "A validation study covers these limits for a stochastic regime ... cell O3". The limits it prints are one-sided 95%,
which O3 did not measure. The conclusion (descriptive) stays true. Fix: "covers one-sided 97.5% limits". No printed notebook
output was found that the change makes false; the notebooks were not re-run.

**13. A weighted fit reads licensed on an SG rule (present before this change).** `src/cleverly/validation/_interpretation.py:2811`
(`_sg_scope`). Input: O1 with random weights, `level=0.975`: licensed, and every cell ran unweighted. The learned-rule and
`time_to_event` rows key `weighted`; the SG `ovb_limit` rows and the `stratum` row do not. The plan does not list it, so it can be a
row of its own. Fix: `weighted=frozenset({False})` in `_sg_scope`.

## Nits

- `docs/user-guide/sensitivity.md:229-231`: "Others have one that measured only 95% intervals, or an outcome model with too many columns"
  joins two unlike things, and the paragraph is not wrapped again. The same holds in `validation-methods.md` near the event floors.
- `tests/unit/test_marginal_sensitivity.py:775` now checks a constant text. The old check that the row's own gamma prints apart from
  1.5 in the sentence is gone, because the sentence no longer holds that gamma. The summary still checks it.
- Plan section 7 lists `docs/api/sensitivity-validation.md`, `evidence.md` and `docs_map.py`. None changed, and none was
  found to say something false.

## Docs impact

`python -m tests.docs_impact --base 81c9bc73` lists six pages as missing: `api/plotting.md`, `development/pull-requests.md`,
`development/testing-strategy.md`, `user-guide/assessment.md`, `user-guide/plots.md` and `user-guide/refutation.md`. A text search found none to
say something false, so each needs a waiver in the PR body. The pages that do say something false are those of findings
2, 3, 4, 7 and 12. The tool does not name `learned-rules.md`, the two evidence pages or `interventions.ipynb`.

## Remediation (cleverly-tmle `09791d4a`)

Findings 1 to 12 and the nits were fixed, apart from finding 13, which X322 closes with its weight axis. The
[second review](implementation-review-2.md) found the fixes sound, with two one-line docs corrections and four minors. All were fixed in
the next docs commit on the branch.
