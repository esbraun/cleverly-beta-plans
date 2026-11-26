# X118 part (e) plan: `collaborative-tmle` notebook, rev 1

Docs-only part. Base: cleverly-tmle main `3f6dea23`. Review source: `reviews/ex-collaborative-tmle.md`
(at `d30703e`); EC-22 and EC-29 come from `rows/X122/reviews/ex-coverage.md`. Every number below was
rerun on `3f6dea23` with the notebook's own objects (scratch scripts, not committed).

Owned files: `docs/examples/collaborative-tmle.ipynb`, `tests/unit/tutorial_semantics/collaborative_tmle.py`,
`tests/prose-report.md` (ledger refresh), and one sentence of `docs/technical-reference/collaborative-tmle.md`
(item 9). No shared infrastructure changes.

## 0. Constraints

- Main-path budget: `scripts/render_for_reader_review.py` gives **1,975 of 2,000** words today. Main-path
  edits (items 1, 6, 7) must be paid for by trims in the same cells or other main-path cells. All new lessons
  go after "Go deeper" (decision 2026-11-25).
- Non-refit cells under 60 s; refit cells under 5 min in total (today about 15 s). All new fits below take
  under 1 s each.
- Narration scope: each new lesson is its own section, so its readings quote only its own cells.
- One re-execution, from a clean committed tree, with `scripts/execute_notebook.py`; that also fixes ECT-S2
  (stamp names 0.2.6 and a dirty tree).

## 1. Items in scope

| item | finding | where | what |
| --- | --- | --- | --- |
| 1 | ECT-U1 | `sensitivity-heading`, `sensitivity`, `sensitivity-reading` (main path) | add the declared point bound on the collaborative fit |
| 2 | ECT-U2 | new Go deeper lesson + `tmle` code comment + `method-evidence` | five-fold cross-fitted collaborative fit |
| 3 | ECT-U5 | new Go deeper lesson | covariate balance under each fit's weights, table + `plotting.balance` |
| 4 | EC-29, EC-22 | new Go deeper lesson | the default `greedy` search, its selection table and `plotting.learners` figure |
| 5 | ECT-U3 | same lesson as 4, second code cell; `where-next` | `strategy="derivative"` (C-TMLE0) fit |
| 6 | ECT-P1 | `interpret` | one sentence: the page shows one simulated draw |
| 7 | ECT-S3 | `interpret` | name the target section "Patients who share a navigator team" in words; say a grouped standard TMLE fit is supported when cross-fitted |
| 8 | ECT-S1 | `generated-reading` | `level L2` here is exact by construction (known truth), not study-backed |
| 9 | review note | `docs/technical-reference/collaborative-tmle.md:152` | the omitted-variable paragraph omits that `assume_consistent_mechanism=True` gives a point bound |
| 10 | ECT-P3 | `method-evidence` | label the page's own probe "not a simulation study that validates the method"; gap sentence; link the cross-fit, derivative and selector studies |

### Item 1: declared point bound (main path)

Rule: `example-notebooks.md` sensitivity table, row "C-TMLE": `robustness_value()`, `omitted_confounding()`,
`simulated_confounding()` on the selecting fit, under `assume_consistent_mechanism=True`; a per-arm OAT fit also
needs a declared `mechanism_learner=`; the reading states the declaration and the learner.

Code, appended to the `sensitivity` cell (already a refit cell because of `benchmark`):

```python
# The collaborative fit's own treatment models read only predicted success, so its bound needs a model
# of the offer given all three characteristics, declared consistent.
declared = {"assume_consistent_mechanism": True,
            "mechanism_learner": LogisticRegression(C=np.inf, max_iter=1000)}
collaborative_rv = collaborative.sensitivity.robustness_value(**declared)
collaborative_bound = collaborative.sensitivity.omitted_confounding(
    cf_y=readiness.cf_y, cf_d=readiness.cf_d, **declared)
print(robustness value, collaborative fit, rv)            # 0.111
print(range for a confounder as strong as readiness)      # [0.0565, 0.2401], shift 0.0918
```

Checked on `3f6dea23`: `rv = 0.111` (standard 0.122); readiness strengths give shift 0.0918, range
[0.0565, 0.2401]. `ci_lower` raises `CapabilityError` ("a point bound ... no source ... gives its standard
error"), `rva` is absent, `elements()` refuses, and `benchmark()` takes no declaration. So the reading says:
point bound, no one-sided limits, and the strengths are readiness's as measured on the standard fit.

Why reusing readiness's strengths is sound: `cf_y` is a share of the outcome variation left after the outcome
model, and `cf_d` a share of $\nu^2$ of the full-adjustment representer. Under the declaration the collaborative
bound's $\sigma^2$ comes from the same outcome model and its $\nu^2$ from the same logistic model of the offer on
all three characteristics as the standard fit, so a confounder's two strengths mean the same on both fits. That is
also why the shift equals the standard fit's 0.0918 and only the centre differs. The reading says this in one
plain sentence.

Text: `sensitivity-heading` last sentence ("It bounds the standard TMLE estimate, because `cleverly` refuses the
bound for this collaborative fit ...") becomes one sentence naming the declaration and learner. In
`sensitivity-reading`, "The margin covers only the standard estimate; it is a rough guide for the collaborative
one, which sits closer to zero." is replaced by the collaborative rv and range, with "a point range without
sampling limits". `interpret`'s "thin margin" sentence stays true.

The stress section stays: the C-TMLE row requires `simulated_confounding()` on the selecting fit, so the
"only sensitivity output" condition of the checks rule (ECT-U1's interaction note) does not apply.

Callback: `_check_bound_limit` keeps its two refusals (they are why the learner and the declaration are
needed) and gains nothing that reads a refit name. `check_refits` -> `_check_bound` gains: `rv` equals
`collaborative_rv["rv"]` and lies in (0, standard rv]; `"rva" not in collaborative_rv`; the bound's
`bias` equals the standard fit's readiness bias to 1e-9 (witness that the same models feed both), its
`lower > 0`, and its `lower`/`upper` are `psi -/+ bias`; `pytest.raises(CapabilityError)` on
`collaborative_bound.ci_lower`. Nonzero witness: `abs(collaborative_bound.psi - standard psi) > 0.01`, so the
range is centred on the collaborative estimate, not copied.

### Item 2: cross-fitted collaborative fit (Go deeper)

New lesson "Cross-fit the collaborative fit", cell id `crossfit`: same method with
`cross_fitting=CrossFitting(n_folds=5)`; print estimate, SE, interval, `Out-of-fold` count, and
`result["ate"].support.label` beside the in-sample values. Checked: 0.1482, SE 0.0285, (0.0918, 0.2032),
label `supported` (row C11.stacked; limits say 5 folds only). Reading: the interval matches the in-sample one;
the cross-fit study checks five folds only, so keep `n_folds=5`. Do not show `repeats=3` (adds a fit for no
reading).

`tmle` cell comment rewrite: keep the cross-fitting advice for standard TMLE, add that a flexible learner gives
collaborative TMLE no interval at all (the `collaborative-heading` already says so). Code-comment only; costs no
prose words.

Callback (`check`, non-refit): `inference == "influence_curve"`, support row `C11.stacked`, label
`supported`, `covers(truth)`, `abs(psi - in-sample psi) < 0.01`, and the fit's out-of-fold flag is set
(witness the refit is not the in-sample object).

### Item 3: balance (Go deeper)

New lesson "Compare balance under each fit's weights", cell id `balance`:
`cleverly.sensitivity.covariate_balance(fit)` for both fits; print one table, covariate by fit, of absolute
standardized difference before and after weighting; draw `plotting.balance(collaborative)` (values printed in
the same cell). Checked: standard readiness 0.385 -> 0.004, need 0.029 -> 0.004, staffing 1.159 -> 0.004;
collaborative readiness 0.385 -> 0.256, need -> 0.099, staffing 1.159 -> 1.159.

Reading (three to four sentences): the standard weights balance all three; the collaborative weights leave
staffing as unbalanced as before and readiness partly, by design, because they balance predicted success, not
the characteristics. This is not a failure, but it is exactly why collaborative TMLE needs its outcome model to
be right. Balance covers only recorded characteristics, so it says nothing about a missing confounder.

Callback (`check`): standard `abs(smd_weighted) < 0.01` for all three; collaborative staffing
`abs(weighted - unweighted) < 0.01` and `> 1.0`; collaborative readiness weighted between 0.1 and 0.35
(nonzero witness that the collaborative weights do move readiness). Figure title asserted with `figure_title`.

### Items 4 and 5: other collaborative strategies (Go deeper)

New lesson "Two other collaborative strategies".

Cell `greedy`: `CollaborativeTMLEMethod` with the page's outcome model, `LogisticRegression(C=np.inf,
max_iter=1000)` as treatment learner, in sample, default strategy (`greedy`, passed explicitly in the code for
the reader). Print `greedy.ctmle_selection` table (candidate, treatment model, CV risk, chosen) compactly, the
estimate and that no interval is reported; draw `plotting.learners(greedy)`. Checked: chooses candidate 3 of 4
(`coordination_need, baseline_readiness`), leaving out staffing; CV risk 872.799, 872.708, 872.562, 874.099;
estimate 0.148; no interval (note: selection from the data, no valid SE); label `supported` (C01.greedy, point
estimate only). Reading: the search adds one characteristic at a time and keeps the set with the lowest
cross-validated risk; it left out staffing, the same move the outcome-adaptive fit makes implicitly; it reports an
estimate with no interval, so for an interval use the page's pair or the next fit.

Cell `derivative`: `strategy="derivative"` with the same models. Print estimate and interval, rows at the cap
(11 vs standard 15), support label, and `robustness_value()` (no declaration). Checked: 0.160 (0.096, 0.223),
`supported` (C10.in_sample), rv 0.120, rva 0.081. Reading: it selects nothing, adds one correction direction and
keeps the standard TMLE interval and bound; on this draw it sits between the two fits. One sentence: it is the
one collaborative strategy that accepts grouped patients (`cluster=`), per `collaborative-tmle.md` "Two other
refusals". `where-next` gains one sentence naming it for a reader who wants the standard interval and bound.

Callback (`check`): greedy `inference` has no interval (assert `ci` absent or the summary note
"No confidence interval"), selection chosen index 2 and `navigator_staffing` not in the chosen set, path length 4;
derivative `covers(truth)`, label `supported`, row `C10.in_sample`, `0 < rva < rv`, capped-row count printed
equals the support report's.

Narration: "11" vs "15" counts are integers (not gated); the standard 15 is printed in the `tmle` cell, so the
derivative cell prints the standard count again rather than adding a `NARRATION_SOURCES` entry.

### Items 6 and 7: `interpret` (main path)

Add once: "This page shows one simulated draw; the simulation studies linked under "Go deeper" check the methods
over many." Grouped-patients sentence: name the section "Patients who share a navigator team" in
`cross-fitting.ipynb`, say a grouped standard TMLE fit reads supported when cross-fitted (checked by the
reviewer: in sample `experimental`, `CrossFitting(n_folds=5)` `supported`, row T10.unweighted; recheck on
`3f6dea23` before writing), and that the derivative strategy also accepts it.

### Item 8: `generated-reading`

Replace "`level L2` means a simulation study backs a pass or fail at this number of refits" with: the check is
exact because the simulated outcome's true effect is known by construction, and a pass means each reading's
interval lies inside its band at 400 refits. Source: `src/cleverly/validation/_interpretation.py` rows for
`generated_outcome` (`rung="L2"`, `exact=True`); recheck the line numbers on `3f6dea23`. Keep the study-backed
sentence in `refutation-reading`, which is right for the three default tests (and add no `L0` claim).

### Item 9: technical entry sentence

`collaborative-tmle.md:152` "raise `CapabilityError` on every strategy except `"derivative"`" gains: "unless the
call declares `assume_consistent_mechanism=True`, which gives a point bound with no limits; a per-arm
outcome-adaptive fit also needs `mechanism_learner=`." Matches `scope-and-refusals.md:169`, which already says it.

### Item 10: `method-evidence`

Add: the per-arm cross-fit study link
(`method-evidence/outcome-adaptive-per-arm-c-tmle-parametric-crossfit.md`, five folds only), the derivative
study (`ctmle-derivative.md`) and the selector study (`selector-based-point-treatment-c-tmle.md`; confirm it is the
one that C01.greedy cites, else the cited one). Gap sentence: the greedy fit's interval is withheld; the balance
and learner figures are descriptive. Label sentence for the page's own probe. No study numbers copied.

## 2. Declined, with reasons

- ECT-U4 forest, ECT-U6 second overlap panel, ECT-U7 truncation curve, ECT-U8 full summary, ECT-U10 ratios: the
  checks rule admits a further check only when its reading changes or adds to the conclusion; the weight table
  already carries U6, and U4/U7/U8/U10 restate printed numbers. The main path cannot hold them.
- ECT-U9: "a large gap warns of a wrong one" is a one-directional claim the probe supports (gap below 0.038 on 95%
  of right-model draws); the page already says a small gap does not prove the model right. No change.
- ECT-U11: `DRTMLEMethod` with `ParametricOutcome` raises a bare `ValueError` from `_nuisance.py`. A code message
  defect; X124 is closed, so it goes to the coordinator as a new finding. `where-next` stays as is.
- ECT-P2 settings list: the main path has no room; the code cells carry one comment per setting (allowed by the
  "mark each line" rule). If trims in items 1/6/7 leave room, convert the `tmle-heading` sentence into a
  three-item list; otherwise state the waiver in the PR.
- ECT-P4 (survival collaborative risk curve): X120 (b) or X122 per the scope.

## 3. Callback and test changes summary

- `REFIT_CELLS` unchanged (`refutation`, `sensitivity`, `generated`, `stress`): the new cells read no refit name.
  Confirm with `test_the_derived_refit_cells_are_the_reviewed_ones`.
- New `check` assertions (items 2 to 5), new `_check_bound` assertions (item 1), `UNPRINTED_DECIMALS` unchanged
  unless a reading quotes an unprinted decimal (none planned).

## 4. Checks before the PR

`ruff format` / `ruff check` on the notebook; commit; `scripts/execute_notebook.py`; `--check`; LF check;
`pytest tests/unit/test_documentation_runtime.py -k collaborative` (fast) and `-m slow`;
`test_the_derived_refit_cells_are_the_reviewed_ones`; link test `-k collaborative`;
`render_for_reader_review.py` (main path <= 2,000); `python -m tests.prose`, judge, `--update`; `nox -s docs`;
`python -m tests.docs_impact --worktree --body-file <body>`. No study (docs-only part).

## 5. Open questions

1. Lesson placement order under Go deeper: method-evidence, cross-fit, balance, other strategies, generated,
   stress. Recommended: as listed (method then extensions, then the checks).
2. Should the balance lesson sit on the main path, since it pictures the page's lesson? Recommended: no; the
   budget forbids it and `assessment-reading` already states the condition it illustrates.

## Rev 2: remediation of `e-plan-review.md` (amend then implement; 0 blockers, 4 majors)

All findings accepted.

1. (major 1) The declared bound's $\sigma^2$ reads each fit's own targeted regression, so the shift is nearly,
   not exactly, the standard fit's. Reading: "the same treatment model and the same outcome model before its
   final correction, so a confounder means nearly the same on both fits". Callback: `abs(bias ratio - 1) < 1e-3`,
   plus a mutation witness in `check_refits` only: `mechanism_learner=LogisticRegression(C=0.01)` moves the
   bias by more than 1e-3.
2. (major 2) The derivative cell passes no `treatment_learner` (it is ignored when `lambdas=None`). Reading: its
   treatment model is a lasso logistic regression at a penalty ordinary cross-validation picks, with a partner at
   the next penalty; nothing is selected collaboratively. No cap-count contrast. The silent ignore goes to the
   coordinator as a code finding.
3. (major 3) `interpret` keeps only standard TMLE for grouped patients, with its label (supported when
   cross-fitted at five folds, rechecked: in sample experimental, T10.unweighted at 5 folds). The derivative
   clause moves to the derivative reading and `where-next`, with its label (C10.clustered at 5 folds; in
   sample experimental).
4. (major 4) The sensitivity cell also prints the standard fit's point range at readiness's strengths
   ([0.0711, 0.2547]); the reading compares point range with point range, rv with rv. Callback asserts the
   collaborative lower end is below the standard one.
5. Trims named in implementation: the staffing sentences of `sensitivity-reading` that the Details dropdown
   repeats, and wording in `title`, `identify-reading`, `tmle-reading`, `collaborative-heading`.
6. Balance reading adds need (-0.029 to -0.099); callback witness `|weighted| > |unweighted|` for need.
7. Item 9 sentence names only the robustness value and the bounds; `elements()` and `benchmark()` stay refused.
8. `method-evidence` gives each new fit its study and whether it uses this page's law.
9. ECT-S2 dropped (already fixed).
10. At a glance keeps the standard-fit caveat: it is the only bound with sampling limits. No change.
11. Greedy cell prints the estimate and selection table only, not the summary; callback asserts
    `inference == "working_mechanism_plugin"` and `CapabilityError` on `.ci`.
12. P2 waived in the PR as out of scope for (e) and over budget.
Order under Go deeper: method-evidence, balance, cross-fit, other strategies, generated, stress.
New cells use fresh names (none of the refit-bound names).
