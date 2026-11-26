# X120 (c) plan: `separable-effects` notebook

Source: `reviews/ex-separable-effects.md` (16 findings) and `rows/X122/reviews/ex-coverage.md`
EC-32. Re-checked on cleverly-tmle main `f430d8f1` (0.2.8), branch `claude/project-thread-1zpgwf`.
Docs-only part: no study. Probes: `/tmp` scripts, logistic learners, the notebook's own draw.

## State on current main

- SE-S1 (stamp) and SE-S2 (methods table) are done: #755 (X124) and the X123 merge re-executed the
  notebook on 0.2.8. The `identify` cell prints six conditions and one method (`tmle`), note [2]
  says 11 others cannot estimate it. `identify-reading` already reads six conditions. Part (c) still
  re-executes, because code cells change.
- Main path: **2,000 of 2,000 words** (`scripts/render_for_reader_review.py`). Every main-path
  addition must be paid for by a cut or a move.
- Probes (all confirmed on main):
  - `result.contrast(...)` on the `RegimeMean` fit reads `experimental` ("Row G49.in_sample
    licenses no derived estimate"). `RegimeContrast(plans, reference="no pill", horizons=(90,))`
    gives four `supported` rows (G49.in_sample) with the same estimates and intervals:
    readmission whole -0.18561 [-0.21549, -0.15526], fluid -0.13588 [-0.16812, -0.10294];
    death whole 0.23429, fluid 0.00969. 2.9 s.
  - `horizons=(30, 60, 90)` fit: 18 `supported` rows, 4.9 s; `curve()` has `regimen`, `cause`,
    `time`, `psi`, `support`, `ci_lower`, `ci_upper`. Day-90 values move in the third or fourth
    decimal against the one-horizon fit (no pill readmission 0.3801 against 0.3792), because the
    correction step solves the three days' equations together.
  - `CrossFitting(n_folds=2)`: six `supported` rows from `G49.cross_fitted`, 2.8 s; high-dose
    readmission 0.1938 against 0.1935.
  - `nuisance_models` report: calibration slope 1.00 to 1.04, mean predicted = observed to three
    places for the two follow-up models and six hazards; the multinomial dose model reports log
    loss only.
  - `TimeToEvent(time_varying=)` accepts only `None` (`study.py:1734`), and a `Separable` regimen
    refuses covariates after baseline (`longitudinal/separable.py:189`, `inference_gap`, X91 (e);
    `scope-and-refusals.md` "Separable effects").

## Changes, by cell

Cell ids that the callback reads stay. New cells get new kebab-case ids.

1. **`estimate-heading`** (SE-S3). Reword the `Targeting(algorithm="one_step")` bullet: the step
   first moves in small steps and, if they stall, refits each event's correction until the
   equations are solved; the form a supplement plan requires. Same length.
2. **`estimate-reading`** (SE-S5 bands). One clause: no study checks the bands yet, so note [2]
   marks them experimental.
3. **`effects-heading`, `effects`, `effects-reading`** (SE-S5). Build `contrast_fit =
   study.identify(RegimeContrast(plans, reference="no pill", horizons=(90,))).estimate(method=method)`
   here. Whole-medicine and fluid-part rows read its typed estimates (`supported`). The potassium
   part (high dose against the supplement plan) cannot be typed (a `Separable` plan cannot be the
   reference), so it is `contrast_fit.contrast(whole - fluid)`, derived, `experimental`. The table
   gains a `label` column; the old last line (`label of every estimate`) goes. `effects` keeps its
   `(cause, part)` keys. The reading says in plain words what each label means: `supported`, a
   simulation study checks this kind of estimate; the potassium part `experimental`, since no study
   checks a difference built from two fitted differences. Link `reading-output.md`.
4. **`assessment`, `assessment-reading`** (SE-U2, SE-P2). Print one table from
   `assessment.report("nuisance_models")`: the two follow-up models and six hazard models, with
   `n`, calibration slope (2 places), mean predicted and mean observed (3 places). The reading names
   the logistic dose, follow-up and hazard models, says the checks are in-sample, and that a clean
   table shows neither that the models are right nor that every kind of patient had a real chance
   of each dose (the guide's overlap and calibration rule).
5. **Refutation moves under "Go deeper"** as a level-three lesson "Try to break the result"
   (allowed by `example-notebooks.md`, word-budget paragraph). This pays for 3 and 4. The `refute`
   cell reuses `contrast_fit` from step 3, drops its own fit and the "as a named estimate" print,
   and prints the chi-squared reference range of the scatter ratio at R = 20,
   `sqrt(chi2.ppf([0.025, 0.975], 19) / 19)` = 0.69 to 1.31 (SE-P3; source: the `subset` test's
   `(R - 1) rho^2` approximately chi-squared, `validation/refute.py:34`). `refute-reading` quotes
   the printed range and names it. The `UNPRINTED_DECIMALS` entries for 0.7 and 1.3 go.
   `REFIT_CELLS` stays `("refute",)`.
6. **`sensitivity`**. The leave-one-out refits use `RegimeContrast` too, so each move reads a typed
   estimate. Numbers do not move (same estimates both ways); verify on execution.
7. **`interpret`**. Unchanged numbers. If words allow, one clause that the potassium part's
   difference is experimental. Says once that the page is one draw (already does).
8. **`method-evidence`**. Add the gap sentences (SE-P1, guide "the gap" row): the
   readmission-first fit, the derived potassium-part difference, the bands and the leave-one-out
   refits have no registered study. The page's logistic learners already have their sentence.
9. **Order lesson** (SE-P1). `order` fits both orders with `RegimeContrast`; prints each order's
   fluid-part difference, its truth and its label (death first `supported`, readmission first
   `experimental`, no support row). `order-reading` says only the death-first fit is covered by
   the study.
10. **New lesson "Readmissions and deaths month by month"** (SE-U1), after the order lesson. One
    fit with `horizons=(30, 60, 90)`; print each plan's risk by day beside the truth from
    `heart_failure_truth`; draw `plotting.curve(fit, cause="readmission")` and `cause="death"` in
    the same cell (printed values are the companion). Reading: when the potassium part's deaths
    accrue against the fluid part's readmissions; day-90 values differ slightly from the main fit
    because all three days are corrected together; the simultaneous band of the figure is
    experimental. Check figure legibility at the notebook's size.
11. **New lesson "Fit with out-of-fold predictions"** (SE-U4). Refit with
    `CrossFitting(n_folds=2)`; print the six risks beside the in-sample ones and their labels
    (`G49.cross_fitted`). Reading: same answer to the third decimal here; the study covers two-fold
    fits but with saturated models; and the method's technical entry reports that 0.65% of two-fold
    study fits stop with a model cell at its bound (`longitudinal-tmle.md:481-483`), so a run can
    stop early. Point flexible learners here.
12. **`where-next`** (EC-32). One sentence: a separable fit adjusts only for characteristics
    measured at discharge and refuses later measurements (link scope-and-refusals "Separable
    effects"); a covariate measured after baseline needs the wide `LongitudinalTreatment` layout,
    which `longitudinal-survival.ipynb` uses. EC-32 is therefore resolved as "no separable fit can
    show it, and `TimeToEvent` does not take it", not by a new fit.

Optional findings not taken, with reason (recorded in progress.md): SE-U3 weight figures and SE-U6
truncation curve (the curve cannot test the supplement plan's uncapped factor, and the printed
weights table already says what the figure would); SE-U5 prevented-death comparison (no exact
truth, and its fit is experimental; `longitudinal-survival.ipynb` owns that question); SE-U7
composite risk and RMTL (experimental; the page reads each cause on its own).

## Cross-page (unowned findings, small)

- SE-S4: `technical-reference/index.md:43` theory cell gains Young et al. (2020) and Stensrud et
  al. (2022) and links to `longitudinal-tmle.md#eliminated-competing-events` and
  `#separable-effects`.
- SE-P4: `user-guide/estimands.md` "Known regimes" names `Separable` (with a link to the
  tutorial); README feature line "Treatments over time ..." gains "and the separate effects of a
  treatment's two parts". `survival.md` already links the tutorial.

## Callback (`tests/unit/tutorial_semantics/separable_effects.py`)

- `_check_fit`: the per-risk `supported`/G49.in_sample assertion stays, with the comment pointing
  at the real sentence.
- `_check_effects`: typed rows `supported` with row G49.in_sample, potassium part `experimental`;
  typed estimates equal `result.contrast` of the same pair to 1e-6; existing sums and covers stay.
- `_check_assessment`: calibration slopes in [0.9, 1.1] and |mean predicted - observed| < 0.001 for
  the eight models; the dose model reports no slope.
- `_check_order`: labels of both orders; covers stay.
- New `_check_curve`: 18 rows `supported`; every interval covers `heart_failure_truth`; any
  relation the reading narrates about timing.
- New `_check_cross_fit`: rows `G49.cross_fitted`, `supported`; |cross-fitted - in-sample| < 0.001
  where the reading says "to the third decimal".
- `check_refits`: the chi-squared range is asserted against `scipy.stats.chi2`; the subset ratio
  lies inside it.
- `NARRATION_SOURCES` updated for any reading that quotes another section.

## Checks before the PR

`ruff format` / `ruff check` on the notebook; commit, then `python scripts/execute_notebook.py`
from a clean tree; `--check`; LF check; `python -m tests.prose --path` then `--update`, judging
findings; `pytest tests/unit/test_documentation_runtime.py -k separable-effects` (fast and
`-m slow`), `test_documentation_links.py -k separable-effects`, the refit-cells test by name;
`render_for_reader_review.py` (main path <= 2,000); reader review (the page is not a whole
rewrite, but three lessons are new: run the reader review on the changed cells);
`python -m tests.docs_impact --worktree --body-file <body>`; `nox -s docs`.

## Plan review and remediation (2026-11-26)

Opus plan review: "revise", 14 findings, none blocking. Remediation, folded into the steps above:

1. Range prints at three places, 0.685 to 1.315.
2. The potassium part stays `contrast_fit.contrast(whole - fluid)` (one fit for the table); its
   readmission interval prints -5.8 to -4.1, and `effects-reading` quotes that.
3. The SE-S4 and SE-P4 edits the reviewer saw on the tree are this branch's own uncommitted edits
   (made during the review); kept.
4. The cross-fit lesson borrows the study page's figure (`method-evidence/separable-effects.md`:
   66 of 9,200 two-fold fits, 0.7%, stopped short and warn), not the technical entry's 0.65%. The
   mismatch goes to X124 through the coordinator.
5. Cross-fit lesson says "within 0.001" and prints four places.
6. The leave-one-out gap sentence is replaced: the refits read `supported`, but no study checks
   reading a move as the size of a missing confounder (a benchmark, not a bound).
7. `assessment-reading` says a logistic model checked on its own rows matches on average by
   construction, so the table catches only gross errors; the cross-fit lesson prints the
   out-of-fold slopes of the same models.
8. The month-by-month lesson prints typed `RegimeContrast(..., horizons=(30, 60, 90))`
   differences for the timing reading, states that the death risks sit below the truth on days 60
   and 90 in this sample, and asserts coverage only as a relation of this draw.
9. Label readings link `method-evidence/separable-effects.md`.
10. `RegimeContrast` import and the fluid-part name bind in `effects`; nothing outside `refute`
    reads its names.
11. Measure words after each cell; dropdown fallback if needed.
12. EC-32 recorded in progress.md as a false premise, already covered by `longitudinal-survival`.
14. Capture the placebo warnings once at execution, or soften the comment.
