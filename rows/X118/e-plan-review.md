# Review of X118 part (e) plan, rev 1 (`collaborative-tmle` notebook)

**Verdict: amend then implement.** Counts: blocker 0, major 4, minor 8, nit 2.

Reviewed against cleverly-tmle `3f6dea23` (`git log --oneline -1` prints
`3f6dea23 Merge pull request #818 ...`). Every number below was rerun in scratch with the notebook's
own objects (`scratchpad/nbcode.py`, exec'd), by these scripts under
`/tmp/claude-0/-home-user/29beb2c2-c962-5b09-8d68-a53249830e66/scratchpad/review/`: `item1.py`,
`items2to7.py`, `deriv.py`, `warn.py`. Each run took under 1 s after the notebook prefix.

## Verified plan claims

| plan claim | rerun result | status |
| --- | --- | --- |
| main path 1,975 of 2,000 words | `render_for_reader_review.py --output ... docs/examples/collaborative-tmle.ipynb` → `PASS; 1975 main-path words of 2000` | holds |
| declared collaborative `rv = 0.111` (standard 0.122) | `RobustnessValue(ate, rv=0.111)`; standard `rv 0.121674 rva 0.079425` | holds |
| readiness strengths give shift 0.0918, range [0.0565, 0.2401] | `col bias 0.0917967689 lower 0.0565 upper 0.2401 psi 0.148302` | holds at 4 dp |
| bound's `bias` equals the standard readiness bias **to 1e-9** | standard `0.0917802556`, collaborative `0.0917967689`, diff `1.65e-05` | **fails** (finding 1) |
| `lower`/`upper` are `psi -/+ bias` | diffs `0.0` and `0.0` | holds |
| `ci_lower` raises `CapabilityError` | `SensitivityBounds.ci_lower is not defined under assume_consistent_mechanism=True: ... no source this package cites gives its standard error` | holds |
| `rva` absent | keys `['rv', 'max_bias', 'limit_refusal']` | holds |
| `elements()` refuses; `benchmark()` takes no declaration | `elements CapabilityError ... no nu^2 estimate for a 'collaborative_tmle' fit`; `benchmark TypeError got an unexpected keyword argument 'assume_consistent_mechanism'` | holds |
| cross-fit: 0.1482, SE 0.0285, (0.0918, 0.2032), `supported`, C11.stacked | `ITEM2 psi 0.1482 se 0.0285 ci (0.0918, 0.2032) inf influence_curve`; `support supported C11.stacked`; header `Out-of-fold predictions: 5 folds`; in-sample diff `0.00015` | holds |
| balance: standard 0.385/0.029/1.159 → 0.004; collaborative readiness → 0.256, need → 0.099, staffing 1.159 → 1.159 | `smd_unweighted 0.385, -0.029, 1.159`; standard `smd_weighted 0.004` x3; collaborative `0.256, -0.099, 1.159`; figure title `Covariate balance before and after weighting` | holds; need's sign and growth unstated (finding 6) |
| greedy picks candidate 3 of 4 (need, readiness); CV risk 872.799, 872.708, 872.562, 874.099; 0.148; no interval; `supported` C01.greedy | table reproduces; `selected` True at index 2; `ITEM4 psi 0.1485 inf working_mechanism_plugin`; `.ci` raises `CapabilityError`; `Row C01.greedy`; summary `Chosen: candidate 3 of 4`; figure title `Treatment model selection` | holds |
| derivative: 0.160 (0.096, 0.223), 11 vs 15 at the cap, `supported` C10.in_sample, rv 0.120, rva 0.081 | `ITEM5 psi 0.1604 ci (0.0964, 0.2226)`; `truncated count 11.0` vs standard `15.0`; `Row C10.in_sample`; `rv=0.120, rva=0.081` | numbers hold; "same models" does not (finding 2) |
| grouped standard TMLE: in sample `experimental`, 5 folds `supported` T10.unweighted (10 rows per made-up `day`) | `ITEM7 insample experimental ... Nearest row: T01.binary ... differing on dependence`; `ITEM7 cf5 supported ... Row T10.unweighted` | holds |
| `generated_outcome` rows are `rung="L2"`, `exact=True` | `_interpretation.py:1762-1806` (three rows, each `exact=True`); header `:11-25` defines an exact reference "a generated law with a known truth"; pass rule "a reading passes when its 95% interval lies inside its band" (`validation/_readings.py:274`) | holds |
| item 9: `collaborative-tmle.md:152` | the sentence spans `:150-151` ("**Omitted-variable outputs refuse a collaborative fit.** The robustness value, the bounds, and `elements()` raise ...") | holds within a line; wording issue (finding 7) |
| `scope-and-refusals.md:169` already states the declaration and `mechanism_learner=` | line 169 does | holds |
| study pages exist; C01.greedy cites the selector study | `ctmle-derivative.md`, `outcome-adaptive-per-arm-c-tmle-parametric-crossfit.md`, `selector-based-point-treatment-c-tmle.md` exist; C01.greedy evidence `canonical-ctmle-selector`, whose fixture `tests/canonical/ctmle_selector/` that page cites (`:181-184`) | holds |
| `REFIT_CELLS` today | `refit_cells()` → `refutation`, `sensitivity`, `generated`, `stress` | holds (see nit 1) |
| re-execution "fixes ECT-S2 (stamp names 0.2.6 and a dirty tree)" | stored stamp: `cleverly_version 0.2.8`, `cleverly_worktree_clean True`, commit `12d2f15`; `setup` prints `cleverly 0.2.8` | stale (finding 9) |

## Findings

### 1. major: the declared bound's sigma^2 is not the standard fit's, so the 1e-9 gate fails and the "same models" argument is overstated

Evidence: `_consistent_draws` says "`sigma^2` reads the fit's targeted outcome regression"
(`omitted_variable.py:1298`), and `_elements_for` computes it from `fluctuation.targeted.observed`
of the fit's own repeat (`:1830-1836`). The two fits target differently, so `item1.py` prints
`sigma2 std 0.19574717 col 0.19581761; nu2 std 8.04150341 col 8.04150341`. nu^2 is identical,
because the declared `LogisticRegression(C=np.inf)` refits the standard treatment model within the
same `g_bounds`. The bias differs by `1.65e-05`, so the planned assertion "bias equals the standard
fit's readiness bias to 1e-9" fails in the slow tier.

Statistics: reusing readiness's strengths is still valid. `cf_y` is a share of the residual variance
of the long outcome regression and `cf_d` a share of the long representer's nu^2. Under the
declaration both fits estimate the same two population quantities: nu^2 by the same estimator, and
sigma^2 by the residual variance of two targeted fits of one correctly specified outcome model.
These differ only by the targeting step. The plan's sentence "its sigma^2 comes from the same
outcome model ... That is also why the shift equals" is wrong as an equality.

Remediation: reword the reasoning and the reader sentence to "the same treatment model and the same
outcome model before its final correction, so the shift is nearly the same (0.0918 on both)". In
`_check_bound`, replace the 1e-9 equality with `abs(cb.bias / standard.bias - 1) < 1e-3`. A
deliberate-mutation witness that the bound reads the declared learner: a refit with
`mechanism_learner=LogisticRegression(C=0.01, max_iter=1000)` moves the bias by more than 1e-3. Run
that witness in the callback only, not on the page.

### 2. major: the derivative cell's `treatment_learner` is ignored; its treatment model is a cross-validated lasso

Evidence: with `lambdas=None` the derivative strategy fits "the L1 logistic at the penalty that
`learner_folds`-fold weighted deviance cross-validation chooses ... the partner [at] the nearest
penalty of the grid" (`collaborative-tmle.md`, "C-TMLE0", source table). `deriv.py` prints
`CTMLEDerivativeFit`, `source lasso`, `penalties ((0.006065..., 0.005526...),)`, and the summary
header reads `Treatment model: lasso logistic regression at penalty 0.00607`. `warn.py` shows no
warning (`derivative []`), so a `LogisticRegression(C=np.inf)` in the cell does nothing.

The plan writes "`strategy="derivative"` with the same models", and its reading says the strategy
"selects nothing". It does select a penalty, by ordinary cross-validation, not collaboratively. The
11-versus-15 capped-row contrast then comes partly from the penalized treatment model, not only from
the derivative direction.

Remediation: drop `treatment_learner` from the derivative cell, or keep it and say it is unused.
State in the reading that the treatment model is a lasso logistic regression at a cross-validated
penalty, with a partner model at the next penalty, and that collaborative selection is absent. Do
not attribute the cap count to the derivative column. Send the silent ignore to the coordinator as a
code finding, as ECT-U11 is: an accepted argument that has no effect and raises no warning.

### 3. major: "the derivative strategy accepts grouped patients" repeats ECT-S3's defect, a remedy without its label

Evidence: `items2to7.py` with a made-up `day` column (10 rows per cluster):
`ITEM7 derivative cluster 0.1601753490974127 experimental` in sample. `deriv.py` at
`CrossFitting(n_folds=5)`: `Row C10.clustered covers this configuration`, `supported`. Items 5
(`derivative` reading and `where-next`) and 7 (`interpret`, main path) state the acceptance without
a label. ECT-S3 is exactly a grouped remedy offered without its support label.

Remediation: wherever the page says the derivative strategy accepts `cluster=`, add "reads supported
when cross-fitted (five folds)", as for standard TMLE. Take the label from the owning page
(`collaborative-tmle.md:133-141`, or the support-row docs) and link it, per
[Facts a reader page borrows](https://github.com/esbraun/cleverly-tmle/blob/main/docs/development/writing-for-readers.md#facts-a-reader-page-borrows).
Recheck both standard-TMLE labels on `3f6dea23` before writing them. On the main path, prefer
dropping the derivative clause from `interpret` and keeping it in `where-next` only. That also saves
words (finding 5).

### 4. major: the main-path reading will set a point range beside one-sided limits

Evidence: the `sensitivity` cell prints the standard fit's readiness row as
`one-sided 95% limits [0.0123, 0.3111]`. The planned collaborative row prints the point range
`[0.0565, 0.2401]`. The standard fit's own point range at the same strengths is `[0.0711, 0.2547]`
(`item1.py`: `std readiness bias ... lower 0.0711 upper 0.2547`), and the page never prints it.
Side by side, a reader sees 0.0565 against 0.0123 and concludes the collaborative estimate is the
more robust one. The comparable numbers are 0.0565 against 0.0711. "A point range without sampling
limits" alone does not stop that reading.

Remediation: print the standard fit's point range (`bound.lower`, `bound.upper`) on the line beside
the collaborative one, and compare like with like in the reading. The robustness values 0.111 and
0.122 are both point values and may be compared. Callback: assert the collaborative point range's
lower end is below the standard point range's lower end, a relation the reading then narrates.

### 5. minor: the budget arithmetic names no trims

Evidence: the plan replaces 26 + 21 = 47 words (counted with `str.split` on the two sentences it
quotes). The additions are one declaration-and-learner sentence (about 30), the collaborative rv and
range with the point-range caveat and the strengths sentence (about 55 to 65), item 6 (about 20)
and item 7 (about 25). That is a net of roughly +80, so the page reaches about 2,055 against 1,975
now and needs about 55 words trimmed. The gate catches an overrun, so the result cannot pass
wrongly, but the plan should name its trims.

Remediation: name them now. Candidates: the second `sensitivity-reading` paragraph (the staffing
benchmark sentences duplicate the Details dropdown), the derivative clause of item 7 (finding 3),
and the `refutation-heading` bullet list.

### 6. minor: the balance reading omits that the collaborative weights unbalance need

Evidence: need's signed difference goes from `-0.029` to `-0.099` under the collaborative weights,
three times larger, while the standard weights take it to `0.004`. The planned reading says only
that staffing stays unbalanced and readiness is partly balanced. The cause is the same: the per-arm
mechanisms read the predicted success, which moves with need in opposite directions by arm. Stating
it supports the page's lesson rather than weakening it.

Remediation: add one clause on need. Callback: `abs(col need weighted) > abs(col need unweighted)`
as a nonzero witness. State the "balance predicted success" claim as "they are fitted to the
predicted chance of success, not to the characteristics".

### 7. minor: the item 9 sentence implies that `elements()` is lifted too

Evidence: `item1.py` shows `elements()` still raising `CapabilityError` under the declaration.
Appending "unless the call declares `assume_consistent_mechanism=True`" to a sentence whose subject
is "The robustness value, the bounds, and `elements()`" misstates the scope, and the bold lead
"Omitted-variable outputs refuse a collaborative fit" stays unqualified.

Remediation: "The robustness value and the bounds raise `CapabilityError` on every strategy except
`"derivative"` unless the call declares `assume_consistent_mechanism=True`, which gives a point bound
with no limits. A per-arm outcome-adaptive fit also needs `mechanism_learner=`. `elements()` and
`benchmark()` stay refused." Adjust the bold lead to match.

### 8. minor: `method-evidence` needs a row for each new fit, not only links

Evidence: example-notebooks.md, "How we know the method works", asks for "one row for each fit: the
section, a link ..., and whether the study uses the law of the page or another law". Item 10 adds
three links but no law statement for the cross-fit, greedy and derivative fits.

Remediation: extend the paragraph or table with one entry per new fit, each saying same law or
another law, read from each study page. Do not copy cell names or numbers. The gap sentence should
also name the derivative fit's lasso treatment model if the study fixes a different one.

### 9. minor: ECT-S2 is already fixed

Evidence: the stored stamp records `cleverly_version 0.2.8`, `cleverly_worktree_clean True` and
commit `12d2f15`. Re-execution is needed for the code edits, not for S2.

Remediation: drop the S2 claim from section 0 and from the PR body.

### 10. minor: the At-a-glance caveat still bounds the standard estimate only

Evidence: `title` ends "could pull the low end of the standard estimate's worst-case range to
zero". Once the page's headline estimate has its own bound, the "one caveat that matters most" (the
outline's At-a-glance row) reads the other fit. The sentence stays true, so this is not wrong, but
the plan does not decide it.

Remediation: decide explicitly. Either keep it and justify why the standard bound is the headline
caveat (it alone has limits), or add the collaborative rv in a few words, paid from the trims.

### 11. minor: the greedy cell must not print a refusal

Evidence: the greedy summary prints a `Warnings: [1] No confidence interval or p-value for ate ...
For an interval, fit TMLE or DR-TMLE` block, and `.ci` raises (`items2to7.py` traceback). The page
may not show "a refusal message" as a lesson (example-notebooks.md, "Do not show a refusal as a
lesson"). The plan's wording "print ... that no interval is reported" leaves the form open.

Remediation: print the estimate and the selection table only. Say "no interval" once in the reading,
as a one-sentence requirement. In the callback, use `pytest.raises(CapabilityError)` on
`greedy["ate"].ci` and assert `inference == "working_mechanism_plugin"`, not a summary-note string.

### 12. minor: the ECT-P2 waiver misreads the "mark each line" rule

Evidence: that rule concerns lines a reader changes for their own data. The outline row "each fit,
with each setting explained in a short list" is a separate requirement. P2 is not in scope part (e),
so deferral is acceptable, but the stated reason is not.

Remediation: in the PR body, waive P2 as out of scope for (e) and over budget, without citing the
comment rule.

### Nit 1: keep the new cells clear of refit-bound names

`refit_bound()` today lists, among others, `name`, `report`, `table`, `columns`, `test`, `reading`,
`record`, `bound`, `readiness`, `staffing`, `elements`, `robustness`, `sensitivity` and `cells`.
After item 1 it will also list `declared`, `collaborative_rv` and `collaborative_bound`. A new Go
deeper cell that reads any of them before binding it becomes a refit cell, and its `check`
assertions then raise `KeyError`. The REFIT_CELLS test fails loudly, so this cannot pass wrongly.
Pick fresh names.

### Nit 2: derivative reading scope

If the derivative reading quotes 0.148 and 0.163 ("sits between"), print both in the `derivative`
cell, as the plan already does for the count 15, rather than adding `NARRATION_SOURCES` entries.

## Checks with no finding

- Checks rule: the balance lesson changes the conclusion's reading, by showing the outcome-model
  dependence. Cross-fit, greedy and derivative are comparisons that each teach a distinction:
  fold-robust interval, selection without an interval, selection-free targeting. The stress section
  stays because the C-TMLE sensitivity row itself names `simulated_confounding()` on the selecting
  fit (example-notebooks.md:304), so the "only sensitivity output" condition (:339-341) does not
  apply. The plan argues this correctly.
- Figures: both new figures sit in cells that print their values (selection table, balance table).
- Callback placement: every planned `check` assertion reads `crossfit`, `balance`, `greedy` or
  `derivative` results, which are ordinary cells. The item 1 assertions sit in `check_refits`.
  `_check_bound_limit`'s two refusals still hold (`omitted_variable.py:1271-1288`). The item 2 to 5
  assertions are non-vacuous on the rerun values: cross-fit covers 0.1186, psi diff 0.00015, C11
  row; balance 0.004 / 1.159 / 0.256; greedy index 2, staffing excluded, path length 4; derivative
  covers, `0 < 0.081 < 0.120`, C10.in_sample.
- Item 8 wording matches the code: exact by construction, and a pass means each reading's 95%
  interval lies inside its band.
- Declines: U4, U6, U7, U8 and U10 restate printed numbers. U9's "a large gap warns" is a
  size-controlled one-directional claim backed by the probe's 95th percentile (0.0381, callback
  `_check_committed_sources`). U11 is a code defect. P4 goes to X120/X122 per the scope. Nothing in
  scope part (e) (U1, U2, U3, U5, EC-22, EC-29, P1) is missing.
- Timing: each new fit takes 0.1 to 0.4 s (`items2to7.py` `t` lines).

## Open questions

1. **Order.** Put balance first: method-evidence, balance, cross-fit, other strategies, generated,
   stress. Balance pictures the main lesson, and the strategy comparisons read better after the
   reader has seen what the collaborative weights do and do not balance. The plan's order is also
   acceptable.
2. **Balance on the main path?** No, as the plan says. The budget forbids it, and
   `assessment-reading` already states the condition.
