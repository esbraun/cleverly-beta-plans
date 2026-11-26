# Docs review: `docs/examples/point-treatment-tmle.ipynb`

Reviewed at `esbraun/cleverly-tmle` `origin/main` d30703e (package version 0.2.8). The notebook is
"One treatment, one outcome: TMLE", the first example a newcomer reads. Read first: `CLAUDE.md`,
`docs/development/writing-for-readers.md`, `docs/development/example-notebooks.md`,
`docs/technical-reference/index.md`, `inference.md`, `validation-methods.md`, the callback
`tests/unit/tutorial_semantics/point_treatment_tmle.py`, `docs/examples/index.md`, and the two
sibling reviews on the plans repo's `claude/docs-review-ex-plots` and
`claude/docs-review-ex-coverage` branches, so that plot and coverage gaps are cited, not repeated.
No docs or code were changed and no PR was opened.

## How this was checked

- Every code cell was compared with the code by name. The eleven code cells that are not refit
  cells were **re-executed on current main** in a fresh venv (`pip install -e .[all]`, so libraries
  floated: scikit-learn 1.9.1, numpy 2.5.5, pandas 3.1.1; 4 cores) and diffed against the stored
  text. Nine reproduce byte for byte. Two moved: `setup` (the version line) and `odds-bounds`
  (PT-S1).
- The four refit cells were **not** executed as the notebook runs them: `refutation` (stored
  170.5 s), `generated-outcomes` (119.0 s) and `simulated-confounding` (43.1 s) were not run at all.
  For the `sensitivity` cell I ran its `benchmark()` calls one by one (about 2 s each, nine calls
  in all) to check two claims. That is a small deviation from "do not execute refit cells". It
  showed that the `sensitivity` output has moved too (PT-S1). The three cells not run may have
  moved as well: I do not know.
- Availability claims in the MISSING-USE rows were run as probes on the page's own `flexible` fit
  (boosted learners, five folds, n = 3,000) where that was cheap, and with linear learners where the
  probe only asks whether a call runs. Each row says which.
- `python scripts/render_for_reader_review.py` **fails its gated main-path word measure** (PT-S3).
  `python -m tests.prose --path` gives only advisory long-sentence rows, so no style findings are
  listed here.
- "Confirmed" means I checked it in code, in a committed file, or by running it. "Guess" marks a
  judgment I did not test.

## Methods and options the notebook uses

`CausalStudy`, `PointTreatment`, `ATE(reference=0)`, `StudyProtocol` through `navigation_protocol()`,
`study.identify()`; `TMLEMethod` with `ModelSpec` (boosted outcome and treatment learners),
`CrossFitting(n_folds=5)`, `Targeting(q_bounds=(0.0, 1.0))`, `Inference(alpha=0.05)`, `Runtime`;
`replace(flexible, models=...)` for the three wrong-model fits; `result.assess()` with the `support`,
`nuisance_models` and `score_equations` reports; `plotting.overlap`; `result.diagnostics.refute()`
with the default `placebo`, `random_common_cause` and `subset`, and with `simulated_outcome` and
`plasmode` under `BoundedAdjustmentOutcome` at 20 draws; `result.diagnostics.truncation_curve()`;
`result.sensitivity.robustness_value()`, `benchmark()`, `omitted_confounding()`, `elements()`,
`contour().plot()`, `evalue()`, `marginal_bounds()` (ATE, `ey1`, `ey0`), and
`simulated_confounding()` with `ConfounderStrengthGrid` and `calibration_frame()`;
`cleverly.learners.thread_limit`.

## Claims verified against code (no finding)

| claim | evidence |
| --- | --- |
| The default cap `[0.0114, 0.9886]` is `5 / (sqrt(n) log n)` at n = 3,000 | `utils/bounds.py:149` (`resolve_g_bounds`), and the header of the stored estimate prints it |
| A cross-fitted continuous outcome needs declared `q_bounds` (0 to 1 here) | `Targeting.q_bounds`; the scaler is the identity, asserted in the callback |
| The bold line of the contour is where the lower bound, with no sampling error, reaches zero | `SensitivityContour.plot` docstring, "Bias-adjusted lower bound, no sampling error" (`sensitivity/_objects.py`) |
| The omitted-variable limits are read with `cf_y` clipped at 1 and still finite because `cf_d` stays at 0.0282 | re-run: `benchmark(covariates=("discharge_risk",))` gives `cf_y` 1.0000, gain 1.3360, `cf_d` 0.0282 |
| The tipping weight-side strength at `cf_y = 1` is about 0.24 | re-run of the cell's bisection: 0.2392 |
| `refute()` defaults to 20 refits for `placebo`, `subset` and `random_common_cause` (t on 19 df) | `validation/refute.py:193`, `:5669-5676`; `planned_refits()` counts 60 refits for the default call |
| No registry row licenses a verdict for this fit's refutation tests | `VERDICT_EVIDENCE` rows for `placebo`/`subset` on TMLE and a gaussian outcome name `LinearRegression()` and `LogisticRegression(C=inf)` learners and `folds=5`, n at least 2,000; the page's boosted regressor is outside them. `random_common_cause` has no row at all |
| The marginal-bound limits carry no calibration for this fit, and the printed sentence names the learner and n below 8,000 | `msm_bound_limit` rows (the marginal sensitivity model bound; `validation/_interpretation.py`): the gaussian row needs `LinearRegression()` + `LogisticRegression` and n at least 8,000 |
| `marginal_bounds` rests on Tan's (2006) marginal sensitivity model | `sensitivity/marginal.py` module docstring (the estimator follows Dorn, Guo and Kallus; the page does not need to name it) |
| The registered stacked study uses a bounded nonlinear confounded law of the page's family, and checks that cross-fitting repairs a deliberately overfit tree | `method-evidence/stacked-point-treatment-cv-tmle.md`, `crossfit_overfitting` cells (in-sample coverage 0.5225 against 0.9450 cross-fitted) |
| The default `CrossFitting` is the stacked CV-TMLE (`targeting_scheme="pooled"`, `fold_evaluation=False`), so the cited study is the right one | `methods.py` `CrossFitting` defaults (`:565-568`) |
| The page's decimals that no stored output prints each match a committed probe log | `_assert_committed_numbers` in the callback runs in the fast tier |
| The cross-page statements that name this page (`cross-fitting`, `randomized-pilot`, `plots` where-next) still describe it | read each sentence against this notebook: the shuffled offer, the known-effect score, the two strengths, the overlap figure and the confounding map are all here |

## Findings

Kinds: STALE (a statement or stored output that is wrong or out of date), MISSING-USE (a shipped
feature the scenario calls for that the page does not use), MISSING-PAGE (something
`example-notebooks.md` requires that is absent). Size: S under about 2 hours, M about half a day,
L more.

### STALE

| id | where | evidence | fix | size |
| --- | --- | --- | --- | --- |
| PT-S1 | cells `setup`, `sensitivity`, `odds-bounds` (stored outputs); prose in `sensitivity-reading` and `odds-reading`; callback comment at `point_treatment_tmle.py:245` | Confirmed by re-execution. `setup` prints `cleverly 0.2.4` (stamp: 0.2.4, commit 26d6a17, `cleverly_worktree_clean: false`); the package is 0.2.8. The notebook was last executed 2026-11-13 23:02Z. `odds-bounds`: the 95% limits moved in every row (gamma 1 lower 0.1559 to 0.1557, gamma 2 0.0755 to 0.0749, gamma 3 0.0308 to 0.0298, gamma 4 -0.0032 to -0.0044). `sensitivity`: the one-sided limits moved at the fourth decimal (`discharge_risk` [0.1099, 0.2230] to [0.1098, 0.2231]; `medication_burden` [0.1342, 0.1989] to [0.1341, 0.1989]). Cause, confirmed from the commit message: 6fb0dd9 (2026-11-14, "Read the shipped interval rule in sensitivity limits") makes the omitted-variable and marginal limits read the fit's own interval rule, so at no confounding they now equal the fit's interval [0.1557, 0.1774]; the stored gamma-1 limit 0.1559 did not. Every conclusion survives (breakdown gamma 4, tipping 0.24, robustness value 0.445). Two prose quotes are now wrong: "stays at 0.1099" and "fall to -0.0032 at gamma = 4". Nothing gates this: no CI step runs `execute_notebook.py --check` (`contributing.md:119-122` says a hash cannot see it). | Re-execute with `scripts/execute_notebook.py`, then run `--check`. Change "0.1099" to "0.1098" and "-0.0032" to "-0.0044" in the prose, and the comment in the callback. Do it once, after the other fixes. | S |
| PT-S2 | At a glance, `sensitivity-reading`, `interpret` | The text says a missing factor "would need to sway who got the offer more than three times as much as any recorded characteristic does". The cell benchmarks only `discharge_risk` (weight-side strength 0.0282) and `medication_burden` (0.0587). Re-run for all four: `prior_utilization` 0.0766, `age` 0.0308. The tipping strength is 0.2392, so the margin over the strongest recorded characteristic is 3.12 times, not the 4.1 or 8.5 times that the two printed benchmarks suggest. The sentence is true but tight, and the reader cannot check it from the page. The callback asserts `3 * max < tipping < 4 * max` over all four (`point_treatment_tmle.py:466-468`), in the slow tier only. The OVB lesson of the pilot (compare with all recorded covariates) applies. | Loop `benchmark()` over the four covariates in the cell, print each `cf_d`, and write "about three times the largest recorded one, `prior_utilization`" in At a glance and the reading. Two more benchmarks cost about 5 s. | S |
| PT-S3 | whole page | Confirmed. `scripts/render_for_reader_review.py` exits 1: "main-path words: 2123 of 2000", a gated measure (`writing-for-readers.md:172`). Nothing runs the script in a test, so the page drifted past the budget. The largest main-path cells are `assessment-reading` (222 words), `sensitivity-reading` (192), `title` (158), `interpret` (152), `plan` (152) and `estimate-heading` (139). Project memory records the 2,000-word budget as tight for this pilot. Any fix that adds content (PT-U1, PT-U4, PT-U6) lands under "Go deeper", which the budget does not count. | Trim at least 125 words, keeping each claim in a dropdown or the claim ledger (R7), then re-run the script. | S |
| PT-S4 | refit time, and `example-notebooks.md:215` | Confirmed from the stored cell timestamps. The four refit cells sum to 337 s (refutation 170.5, generated-outcomes 119.0, simulated-confounding 43.1, sensitivity 4.7), above the 5-minute rule (`example-notebooks.md:216`). The non-refit cells sum to 22.9 s, not "about 11 seconds" as `:215` says. The `odds-bounds` cell takes 14.5 s of that: `marginal_bounds` refits its quantile and tail learners (its capability row reads `execution: refit`) but is not in `REFIT_CALLS` (`tests/unit/tutorial_semantics/__init__.py:215`), so the fast tier runs it. The stamp machine is not recorded, so the timings may differ on CI (guess). | Cut about 40 s: `generated-outcomes` at 10 draws (the smallest budget `refute` accepts) saves about 60 s, but see PT-U2 before adding `dummy_outcome`. Correct the sentence at `example-notebooks.md:215`. Whether `marginal_bounds` joins `REFIT_CALLS` is a shared-infrastructure call: report it, do not change it in the page's PR. | S |
| PT-S5 | `estimate-reading` dropdown, printed note [1] of `result.summary()` | The dropdown says "The Wald interval, from the influence curve of the targeted estimate". The shipped interval for an unclustered continuous outcome is the skew-widened t (`inference.md` "small-sample scale"; `inference/sparse.py:83-87`; study `method-evidence/asymmetric-wald-intervals.md`). The estimate cell prints note [1] ("widened on the side where a skewed outcome makes misses more likely ... t distribution has 250 or more degrees of freedom ... p-value is the level at which the interval would just reach the null value"), and no reading explains it. This breaks the rule that every printed library word gets a plain meaning (`example-notebooks.md:222`). The numbers barely differ here (plain Wald [0.1558, 0.1774], printed [0.1557, 0.1774]). | One sentence in the reading or the dropdown: the interval is the standard error times a t value, widened a little on the side the data's skew points to; link `inference.md` and the study. | S |
| PT-S6 | the dropdown of `estimate-reading` and `failure-reading`, and the probe `sweep.py` | Confirmed from `reviews/notebook-review/probes/point-treatment-tmle-final/sweep.csv`: every one of the 200 stored intervals equals `psi +/- 1.959964 * se` (largest deviation 1.9e-10). So "contained the true ATE on 189 of them" and the 195, 190 and 30 of 200 in the failure-mode table count the plain Wald interval, not the skew-widened t that the page prints now. The log names a bridge worktree path and no commit. The effect on the counts is probably one or two draws, because the shipped half-widths at the headline draw are 0.0109 and 0.0108 against a Wald 0.0108 (guess). | Re-run `sweep.py` on the shipped interval (200 draws at 15.6 s a draw is about 52 min, so a local-queue job), update the logs and the callback's `_assert_committed_numbers`, or add one sentence saying the counts are for the plain Wald interval. | M |
| PT-S7 | `docs/technical-reference/point-treatment-tmle.md:31` | The sentence says the point-treatment tutorial "also demonstrates the conditional-population effects below". The notebook calls `ATT` and `ATC` nowhere (search of its code and prose: it prints their true values and sends the reader to `estimands.md`). Probably left from the markdown tutorial before the X88 rewrite (guess). | Either fix by PT-U1, or change the sentence to name the page that does show ATT (`twins-causal-inference`). | S |

### MISSING-USE

| id | where | evidence | fix | size |
| --- | --- | --- | --- | --- |
| PT-U1 | after `assessment`, or under Go deeper | The page prints the true `ey1`, `ey0`, `att` and `atc` and explains in `data-reading` that the effect is larger among offered patients, but fits only `ATE`. `example-notebooks.md:333` says "No tutorial fits `ATC`" and only twins fits `ATT`. Probes on the page's own `flexible` fit, each 2.7 to 3.0 s: `ATT()` 0.1833 [0.1720, 0.1946] against a true 0.177; `ATC()` 0.1520 [0.1391, 0.1644] against 0.151; `CounterfactualMean()` ey[1] 0.5605 [0.5499, 0.5708] against 0.567, and ey[0] 0.3939 [0.3853, 0.4025] against 0.404. The ey[0] interval excludes the truth on this draw. The default cap for ATT and ATC is 0.025, not 0.0114 (`utils/bounds.py:144-145`), so their header differs. | A "Who gains: offered patients and the others" subsection under Go deeper with the three fits (one `identify`, one `estimate` each) and a reading against the truths. Before reading any coverage, run the 60-draw seed sweep that `example-notebooks.md:240` asks for: the ey[0] miss may be bias or luck, and I did not test which. Update the family table row at `example-notebooks.md:333`. | M |
| PT-U2 | `generated-outcomes` cell | `example-notebooks.md:283` lists three generated-outcome tests: `dummy_outcome`, `simulated_outcome` and `plasmode`. The cell loops over two. The call runs: `refute(tests=("dummy_outcome",), dummy_outcome=BoundedAdjustmentOutcome(intercept=-0.5, effect=0.0, adjustment_scale=0.0), n_replicates=10)` returned level L1, `descriptive`, declared effect 0.0 (linear-learner probe, 0.3 s). On the boosted fit 20 draws would add about 20 refits (`planned_refits` counts one refit a draw), about 50 s. | Add `dummy_outcome` only if PT-S4 is fixed first, or decide that `placebo` already covers a known zero and say so. | S |
| PT-U3 | `refutation` and `generated-outcomes` readings | The page says "400 refits take about 20 minutes per check, too long for this page". `result.diagnostics.planned_refits(...)` now counts them before any fit (60 refits for the default call, 800 for two tests at 400 draws, verified), and `refute()` takes `sample_limit=`, `checkpoint=` and `progress=` for a long run (X106 G2, G3, H). The page uses none of them. | Add a code comment and one sentence: print `planned_refits()` before the 400-draw run, and name `checkpoint=` for a run the reader will leave overnight. Comments cost no main-path words. | S |
| PT-U4 | `failure-reading` dropdown and `method-evidence` | The registered stacked study holds four `double_robustness` cells (`both_correct`, `outcome_correct`, `treatment_correct`, `both_wrong`) on a bounded nonlinear confounded law with the page's mechanism family, which is the lesson of the failure-mode section (`stacked-point-treatment-cv-tmle.md`, properties table; both-wrong bias -0.0358 to -0.0335 outside the margin, n = 700 and 2,000). The page cites only its own 200-draw probes there, and its `method-evidence` cell names the overfit-tree cells but not these. `example-notebooks.md:314-319` asks the cell to link the study that checks each fit. The interval, the calibration slope and the sensitivity limits also have registered pages (`asymmetric-wald-intervals`, `calibration-slope-warning`, `evalue-limit-coverage`, `marginal-bound-limit-coverage`) that the page never names. The page also has no sentence that its probes are "not a simulation study that validates the method" (see PT-P2). | Add the double-robustness cells to the `method-evidence` paragraph and one link from the failure-mode dropdown, saying the study's n and learners differ from the page's. Name the interval study in PT-S5's sentence. Do not copy study numbers. | S |
| PT-U5 | `association` (or `assessment`) | `covariate_balance(result)` runs on the fit and prints the standardized differences before and after weighting: `discharge_risk` 0.462 to 0.014, `age` 0.065 to 0.029, the others under 0.03 both ways (probe). The page's naive-comparison section shows only group means, so the reader never sees that weighting removes the imbalance. `plots.ipynb` has the figure on a linear-learner fit (see `docs-review/ex-plots.md`). | A three-line cell and one reading ("the groups differ by 0.46 standard deviations on `discharge_risk` before the weights and 0.01 after"). Under the budget, place it in Go deeper or trim elsewhere (PT-S3). | S |
| PT-U6 | `failure-mode` cell | The four estimates of the wrong-model lesson are printed as text. `plotting.forest(...)` accepts several results and a `truth=` line (`plots.ipynb`, `forest`), but `fit()` keeps only `["ate"]`, not the results. A picture of the plug-in, the two one-flexible fits and the both-linear fit against 0.163 is the clearest form of the page's lesson. | Keep the result objects, draw the forest, and print the values beside it, as the figure rule asks. | S |
| PT-U7 | `truncation-curve`, `odds-bounds`, `simulated-confounding`, `assessment` | Three more figures draw on this fit with no refit (probes on `flexible`): `truncation_curve().plot()`, `plotting.calibration(result)` and `plotting.influence(result)`. `marginal_bounds().plot()` and `plotting.confounding(surface)` are drawn by `plots.ipynb` on a fit like this one (not run here). `learners`, `repeats` and `bootstrap` refuse on this fit (probes). `docs-review/ex-plots.md` (PL-M3a) already proposes calibration and influence for the plots page. The page draws two figures of fourteen plot functions. | Guess: do not put all of them here. Draw `calibration` in the assessment cell (it shows the printed slope 0.96) and link `plots.ipynb` for the rest (PT-P3). | S |
| PT-U8 | Go deeper, after `evalue` | `result.save()` and `cleverly.load()` appear in one closing sentence and no notebook runs them (search of all 22). A round trip works on this fit (probe: 0.05 s, 453 KB, same estimate). `VersionMismatchWarning` is the only cross-version promise (`CLAUDE.md`, "Compatibility"). | A short cell with `tempfile.TemporaryDirectory()`, which the offline rule allows, that saves, loads and prints the equal estimate. | S |
| PT-U9 | `identify` reading | The `identify` output lists four methods that can answer the question (`tmle`, `adaptive_iptw`, `collaborative_tmle`, `drtmle`). The reading never says why TMLE or where the others appear. | One sentence: this page fits TMLE; `collaborative-tmle.ipynb` covers the collaborative one; `randomized-pilot.ipynb` fits DR-TMLE and adaptive IPTW. No new fit needed. | S |
| PT-U10 | `assessment` | `result.assess().summary()` prints, in one table, the checks run (eight) and the checks "not run" with reasons: the cap on extreme weights, refutation, the covariate benchmark, the simulated confounder and the worst-case bounds. Those are the next five sections. The page builds three reports by hand and never shows that one call lists what else to run. | Guess: one sentence and a pointer, optional. | S |
| PT-U11 | estimate section, pointer | `CrossFitting(n_folds=5, repeats=3)` runs in 8.9 s and moves the estimate from 0.1666 to 0.1680 ([0.1572, 0.1788]), so the single split moved it by about a quarter of a standard error. `cross-fitting.ipynb` already fits `repeats` and draws `plotting.repeats`. | A pointer sentence only, not a fit. | S |

### MISSING-PAGE

| id | kind | where | evidence | fix | size |
| --- | --- | --- | --- | --- | --- |
| PT-P1 | MISSING-PAGE | `assessment` cell | `example-notebooks.md:211`: "Print a score check as pass or fail and the rounded ratio to its threshold." The cell prints only the reading sentence of `scores`. The report holds both: result `passed`, ratio `0.00e+00`, allowed `1.001e-07` (probe). | Print `scores` pass or fail and the rounded ratio, with the plain reading already there. | S |
| PT-P2 | MISSING-PAGE | `method-evidence` cell | `example-notebooks.md:318` asks the cell for one sentence that a simulation run for the page (a script under `reviews/notebook-review/probes/`) checks a reading and is not a simulation study that validates the method. The cell has no such sentence. The probes are described in dropdowns instead. | Add the sentence. | S |
| PT-P3 | MISSING-PAGE | `where-next` cell | The outline asks for "the next tutorial and the related reference entries" (`example-notebooks.md:94`). The cell links `cross-fitting`, `collaborative-tmle`, `estimands.md` and the index, and no reference entry. It omits `plots.ipynb` (`example-notebooks.md:290` says it draws the checks), `conditional-effects.ipynb` (the page's own "larger among offered patients" remark), and `randomized-pilot.ipynb` (for a program that can still randomize). | Add those links and `../technical-reference/point-treatment-tmle.md`. Link files, not heading anchors (R14). | S |

## Considered and not recommended

| item | why |
| --- | --- |
| `negative_control_outcome` | The data hold no outcome the offer cannot affect, and no pre-treatment measure; `cross-fitting` says the same. A data change would be needed. |
| A linear-learner refit of the page to get a verdict | Verdict rows exist for TMLE with `LinearRegression` and `LogisticRegression` at five folds and n at least 2,000, but this law is misspecified for linear learners (the both-linear fit is biased), so a printed pass would mislead. |
| DR-TMLE in the failure-mode table | The interval is established with one wrong model only for a declared mechanism or a parametric one (`dr-tmle/index.md`); a boosted mechanism is "not established". |
| `Inference(n_bootstrap=)` | Runs in 1.2 s with linear learners, but the printed note reads "No validation study covers the bootstrap interval ... marked experimental". The `subset` refutation already checks the standard error. |
| `missingness()` and `tipping_gamma()` | Their capability rows read `not_applicable`: the fit has no missing outcomes. |
| `ConditionalContrast` and `heterogeneity_test` | They belong to `conditional-effects.ipynb`; PT-P3 links it. |

## Counts

| kind | count |
| --- | --- |
| STALE | 7 |
| MISSING-USE | 11 |
| MISSING-PAGE | 3 |
| total | 21 |

Sizes: S 19, M 2 (PT-U1, PT-S6), L 0.

## Notes for the roadmap grouping

- **Re-execution group** (one pass after the content edits): PT-S1, PT-S4, and the version line. Do it last, and run `--check`.
- **Reader-page claims** (one edit of the prose): PT-S2, PT-S5, PT-U9, PT-P2, PT-P3, PT-S3 (the trim).
- **New content under Go deeper** (needs the budget decision of PT-S3 and the refit budget of PT-S4): PT-U1, PT-U2, PT-U5, PT-U6, PT-U7, PT-U8.
- **Probe re-run, a local-queue job**: PT-S6.
- **Other pages**: PT-S7 (technical reference), the `example-notebooks.md:215` sentence (PT-S4), and `REFIT_CALLS` for `marginal_bounds` (shared infrastructure, report only). The stored-output drift of PT-S1 comes from a library commit, so any notebook that prints omitted-variable or marginal limits is probably stale in the same way (guess; `plots`, `cross-fitting` and `collaborative-tmle` print limits). `ex-plots` found the same kind of drift in `plots.ipynb`.
- **No CI gate** re-executes notebooks (`execute_notebook.py --check` is manual). PT-S1 and PT-S3 are the two ways this page drifted without a red test.
