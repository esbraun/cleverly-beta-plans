# X119 part (e) plan: `model-based-over-time` notebook

Review: `reviews/ex-model-based-over-time.md` (MBT-01 to MBT-16), written at `d30703e`. Every finding
below was re-checked on cleverly-tmle main `86e18339` with the probes in the thread's scratchpad.
Docs-and-callback PR, plus one small dataset extension and one plotting bug fix found while probing.
No registered study is touched.

## Re-check of each finding on `86e18339`

| id | status on main | action |
| --- | --- | --- |
| MBT-01 note number | still wrong: `gformula-heading` says "note [2]'s natural-treatment model"; the stored output prints it as [3] | refer to the note by its words, not its number |
| MBT-02 stamp | fixed (re-executed on 0.2.8 in `9d351ce6`) | re-stamp at the end anyway |
| MBT-03 TMLE pointer | still points at `weekly-outcomes`; `where-next` lacks `sequential-offers` | fix both |
| MBT-04 evidence wording | still "no simulation study covers it"; probe: `check.support.reason` = nearest row `G08.cross_fitted`, differing on outcome and treatment, so the LTMLE half holds the label down | reword; add gap sentences in `method-evidence` |
| MBT-05 `RegimeContrast` | still `RegimeMean` + hand `contrast`. Probe: `RegimeContrast` g-formula gives 10.66 [9.49, 11.82], `supported` `G29.g2_g5`, same numbers | switch |
| MBT-06 refute the reported fit | still on the blip fit. Probe: `refute(gformula_contrast_fit, placebo/subset/random_common_cause, R=20)` runs in 12 s, all `descriptive`, placebo t 1.033, rho 1.069, shift -0.004 | switch to the g-formula fit |
| MBT-07 no TMLE fit | still none. Probe: in-sample `TMLEMethod` (GLM gaussian/logistic, `q_bounds=RECOVERY_BOUNDS`) gain 10.42 [9.08, 11.73], covers 11.22, `experimental` (nearest `G08.in_sample`, differing on outcome and treatment); 0.2 s | add |
| MBT-08 targeted plan | still "did not estimate". Probe: rule (discharge if `lives_alone`, day 10 if day-10 flag, day 20 if day-20 flag) g-formula 5.86 [5.26, 6.46] `supported` `G29.g2_g5`; TMLE 6.00 [5.17, 6.84] `experimental`. Exact truth by the finite sum: gain 6.0765, 0.82275 expected offers per patient (against 3) | add as a Go deeper lesson with a truth extension |
| MBT-09 no figure | still none. Probe: `plotting.forest(mapping, truth=...)` and `plotting.overlap(blips)` draw | add two figures |
| MBT-10 blip positivity | not read. Probe: `blips.structural_diagnostics.summary()` prints eigenvalues 0.2758, 0.4277, 1 and 0.0% near 0 or 1 | add in the overlap lesson |
| MBT-11 interval status, bootstrap | not said. Probe: `Inference(n_bootstrap=100)` about 21 s (B = 200 took 42 s); `result.simulation.summary()` prints the three models | one main-path sentence + Go deeper lesson |
| MBT-12 helper and study route | X123 (scope says so) | out of scope; no change |
| MBT-13 guide back-links | missing | add one link in each of the two `user-guide/longitudinal.md` sections |
| MBT-14 overlap limit | missing; "worry when ... a few percent" unsourced | add the limit, drop the threshold |
| MBT-15 sensitivity rows | fixed by X108 (f): both rows are in `example-notebooks.md` | none |
| MBT-16 generated outcomes | optional, unverified | not added: under "Which checks a page runs" it changes nothing in the conclusion. Waived in the PR body |

New finding while probing (plotting bug, fixed here with a regression test): `plotting.forest(...,
truth=mapping)` slices the per-row truths by panel in input order (`plotting/_forest.py:357-381` and
`_draw_truth`), but the panels regroup rows by scale. When the rows of one scale are not contiguous
in input order (a structural fit reports blips, then `ey_*` means, then the `ate_*` contrast), the
crosses land on the wrong rows: on `forest(blips, truth=truth)` the `ey_regimen[never]` truth is
drawn on the `ey_reference` row, `always` on `never`, and the contrast truth on `always`. Fix: map
each row's truth by row identity, not by slice. Test: a structural fit (or a mapping of estimates
whose scales interleave) where each cross must sit on its own row.

Side finding reported to the coordinator for its owner, not fixed here: a known deterministic rule
is classed `static`, and `G29.g2_g5` has no rule cell (its rule cell is on `G29.g1`, the binary
law), so the targeted plan's g-formula label reads `supported` with no rule cell on the continuous
law. The page will not lean on that label: the lesson cites the page's own sweep for the rule and
says which study cells exist.

## Main path (budget 2,600; now 2,573)

Room comes from moving "Try to break the result" to open Go deeper, which the outline allows
(about 140 words), and from shorter g-formula readings once the contrast is one row.

1. `identify-heading`, `identify`: `RegimeContrast(plans, reference="never")`. `identify-reading`:
   TMLE sentence names `sequential-offers.ipynb` (MBT-03) and says the comparison below fits LTMLE.
2. `gformula-heading`: refer to "the summary's note on the natural-treatment model" (MBT-01).
3. `gformula`: `result = question.estimate(method=gformula)`, one contrast row. `gformula-reading`
   reads the row; drop the simultaneous-bands sentence (no bands on one row) and the "ignore the
   p-values" sentence (the p-value now tests no gain, which is meaningful).
4. `gformula-plans`: `means = study.identify(RegimeMean(plans)).estimate(method=gformula)` for the
   two plan means against the truth beside the contrast row; `against_truth` unchanged. Reading:
   one sentence on the interval's status (MBT-11): no published formula for the simulated
   g-formula's interval, `cleverly` derives its own, and Go deeper checks it with the bootstrap,
   linking `parametric-gformula.md#inference`.
5. `failure-mode`: `wrong = question.estimate(method=replace(gformula, covariate_learner=None))`,
   the gain only. The reading quotes the gain and its interval; the dropdown keeps the sweep's
   level numbers (they are sweep facts).
6. `compare`: add `ltmle = question.estimate(method=TMLEMethod(...))`, in sample, GLM, `q_bounds`.
   The table becomes the gain only, one column per fit plus truth: g-formula, g-formula simple,
   blip model, LTMLE, truth. Add `plotting.forest({...four gains...}, truth=11.22)` with the
   printed table as its companion. Keep `check_model`. `compare-reading`: move the LTMLE
   description here (it already exists in the check paragraph), say LTMLE needs neither symptom
   models nor a form for the effects, read its `experimental` label in one sentence (nearest
   study row has a binary outcome and a categorical treatment). The check paragraph shrinks to the
   test and its result, with the corrected reason for its label (MBT-04).
7. `assessment-reading`: name the model (the g-formula's offer models), add that a clean result
   of a fitted model does not prove overlap (MBT-14), drop the unsourced threshold.
8. `interpret`: replace "did not estimate a targeted plan" with the lesson's result in one
   sentence (declared in `NARRATION_SOURCES`), and keep the conditions.

## Go deeper (after `interpret`), in this order

- `method-evidence` ("How we know the method works"): add LTMLE to the table (its nearest study,
  `canonical-categorical-ltmle`, other law, binary outcome); gap sentences for the model check
  (LTMLE half off-row), the refutation (B3 and SN1 are two-node, SN1 intercept-only, from
  `refuter-calibration-longitudinal.md`), and the targeted rule (the g-formula study's rule cell
  is on its binary law G1).
- `### Try to break the result` (moved): `refute(result, ...)` on the g-formula contrast;
  `REFIT_CELLS` stays `("refute",)`; `check_refits` reads `result`. Reading rewritten from the new
  numbers.
- `### A targeted plan for limited navigators` (MBT-08): `DynamicRegimen("targeted", (offer_if_alone,
  offer_if_flagged_day10, offer_if_flagged_day20), rule_kind="known")` with named functions (the
  summary prints them), fit with the g-formula and LTMLE on `RegimeContrast({never, always,
  targeted}, reference="never")`; print gain, interval, truth, expected offers per patient, gain per
  offer. Reading: share of the `always` gain kept with a fraction of the offers; both intervals
  hold; the label caveat; the page's sweep counts for the rule.
- `### Overlap as the blip model sees it` (MBT-09, MBT-10): `blips.structural_diagnostics.summary()`
  printed, then `plotting.overlap(blips)`. Reading names the model (the blip fit's cross-fitted
  offer models) and what it cannot see.
- `### Check the g-formula's interval with the bootstrap` (MBT-11): refit with
  `Inference(n_bootstrap=100)`, print the analytic and bootstrap standard errors and intervals, and
  `result.simulation.summary()`. Reading: one draw, the bootstrap interval is `experimental`
  (printed note), the two agree or not; no general claim.

## Code outside the notebook

- `src/cleverly/datasets/recovery.py`: `recovery_score_truth(o1, o2, o3)` accepts, at each node, 0,
  1 or a known rule: a callable handed the history frame (columns `lives_alone`, then
  `symptoms_day10`, then `symptoms_day20`, the names a `DynamicRegimen` rule sees, without
  `discharge_risk`) returning 0 or 1 per row. So `recovery_score_truth(*targeted.plan)` reuses the
  notebook's own rule objects. New `recovery_offer_count(o1, o2, o3)`: the expected number of offers
  per patient under the plan. Both are exact finite sums over `lives_alone`, the offers and the two
  flags. A rule that reads `discharge_risk` raises a `KeyError`-derived `ValueError` saying the
  finite sum needs a plan that reads the binary history only. Numpydoc with Examples; module
  docstring "Truths" paragraph updated. `__all__` and `cleverly.datasets` export.
- `tests/unit/test_datasets_recovery.py`: the rule truth and offer count against a Monte Carlo draw
  of the intervened law (same pattern as the static truths), fixed plans unchanged, a rule equal to
  a fixed plan gives the fixed plan's truth, refusal of a rule reading `discharge_risk`, and a
  nonzero witness (a rule that ignores the flags differs from the targeted one).
- `src/cleverly/plotting/_forest.py` truth mapping fix, with a test in the forest test module.
- `docs/user-guide/longitudinal.md`: two back-links (MBT-13). `docs/api` page for datasets if it
  lists functions explicitly.

## Callback and probe

- `tests/unit/tutorial_semantics/model_based_over_time.py`: update `_check_gformula` (contrast from
  `result`, levels from `means`), `_check_failure_mode` (gain only), `_check_compare` (LTMLE
  value, label and reason, the forest companion), new `_check_targeted` (rule truth from
  `recovery_score_truth(*targeted.plan)` equals the dataset value; both intervals cover; offer
  count; the g-formula and LTMLE gains), `_check_overlap_lesson`, `_check_bootstrap` (fast tier if
  under 60 s; otherwise it is not a refit cell by the rule, so keep B small enough), `check_refits`
  on the g-formula fit. `NARRATION_SOURCES` for any summary number taken from a lesson.
- `reviews/notebook-review/probes/model-based-over-time/sweep.py`: switch to `RegimeContrast`, add
  columns for LTMLE's gain and the targeted plan (g-formula, LTMLE, truth, coverage). Re-run 400
  seeds in the background (about 10 to 20 min on 4 cores). Verify every existing column is
  unchanged to 1e-9 before the new columns are used, so the existing page counts stay valid.
  Readings quote counts from it only where needed (rule coverage, LTMLE coverage), each listed in
  the callback with its source and asserted.

## Checks before the PR

`ruff format`/`ruff check` over the tree; `scripts/execute_notebook.py` then `--check`; `pytest -q
tests/unit/test_documentation_runtime.py -k model_based`, the refit test with `-m slow`,
`test_the_derived_refit_cells_are_the_reviewed_ones`, link and prose tests, dataset and forest
tests, doctests of the touched modules; `python -m tests.prose` and `--update`;
`render_for_reader_review.py` word count; reader review of the rewritten sections; `nox -s docs`;
`python -m tests.docs_impact --worktree --body-file <body>`.

## Open questions for the review

1. Is moving "Try to break the result" to Go deeper right, or should it stay and something else
   move?
2. TMLE as a comparison column on the main path rather than the reported method: the page's point
   is model-based methods, and `sequential-offers` reports LTMLE. Enough for the TMLE-first rule?
3. Is the plotting fix in scope here (found while probing; small, with a test), or should it go to
   the plots owner?
4. The g-formula rule label: report and cite the sweep, or refuse to print the label on the page?

## Rev 2: remediation of `plan-e-review.md` (amend then implement; 0 blocker, 1 major, 10 minor, 2 nit)

1. (major) Cost of the targeted plan is estimated, not read from the truth. One LTMLE fit (in
   sample, GLM, `q_bounds=(0, 3)`) on a two-decision design (`offer_discharge`, `offer_day10`;
   day-10 flag before the second) with the derived outcome `offers_made = lives_alone +
   symptoms_day10 + symptoms_day20`, which under the rule equals the number of offers it makes
   (node 3 changes nothing in it), and the rules `(offer_if_alone, offer_if_flagged_day10)`. Its
   mean is the expected offers per patient, with an interval; printed beside the truth from
   `recovery_offer_count`. "Gain per offer" is dropped. The share of the `always` gain kept is
   `contrast(lambda v: v[1] / v[0], [always, targeted])` on the three-plan g-formula fit, with its
   interval. Both pinned in `_check_targeted` by literals.
2. Dataset tests: `_intervened` applies each rule row by row on the drawn history, independently of
   the truth code; a deliberate mutation (the day-10 offer kept out of `_symptoms_day20`) must fail
   the same comparison; node 1 sees only `lives_alone`, node 2 no `symptoms_day20`. Callback pins
   6.0765 and 0.82275 as literals.
3. MBT-13 already fixed: only update the `:1090` sentence if it lists the comparison methods.
4. Interval-status sentence: no published formula, `cleverly` derives one, the simulation study at
   the end checks its coverage on other data, Go deeper compares it with the bootstrap on this draw.
5. `method-evidence`: link `ordinary-categorical-longitudinal-tmle.md` for LTMLE; gap sentences for
   the bootstrap interval, and for the rule (g-formula rule cell on law G1; LTMLE study's dynamic
   plan on its own law).
6. Sweep rule: any new count outside 371 to 388 of 400 is read as measured bias or under-coverage,
   never "both hold" in general. New counts go in `UNPRINTED_DECIMALS` if decimal, and are asserted
   in `_check_probe_log` / `_check_prose_phrases`.
7. Cell list adds `sensitivity` (`RegimeContrast`, `result[CONTRAST]`), `compare-heading`,
   `failure-reading`, the `0.3` entry.
8. Overlap lesson prints, per decision, the quantiles of the plotted offer probabilities beside the
   positivity summary.
9. Truth contract: accept booleans, refuse other values with `ValueError`, refuse a `Stochastic`
   node by name, pass each node only its columns.
10. Docs: `docs/api/datasets.md` (table, autosummary, "Six names"), `object-index.rst`,
    `examples/index.md` methods column names LTMLE.
11. `compare-reading` says `check_model` refits LTMLE on five fold splits (the second number). The
    bootstrap cell prints only the SE and interval lines; the "3 rows" band note goes to the
    coordinator for X124.
12. Later cells do not reuse names bound in `refute`.
13. `title` gets one clause with the LTMLE cross-check.
