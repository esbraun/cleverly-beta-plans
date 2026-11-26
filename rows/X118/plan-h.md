# X118 part (h): the `plots` notebook, plan rev 2

Base: cleverly-tmle `main` 3f6dea23 (2026-11-26). Review: `reviews/ex-plots.md` (18 findings, at
d30703e). Notebook `docs/examples/plots.ipynb`, callback `tests/unit/tutorial_semantics/plots.py`.
Docs-only part: no study, no code change under `src/`.

## 0. Re-check of every finding against 3f6dea23

Probes ran every non-refit cell in one namespace (Agg backend), then the proposed calls.

| id | status on 3f6dea23 | action |
| --- | --- | --- |
| PL-S1, S2, S3 | discharged by X108 (setup prints 0.2.8; gamma reading now quotes 0.088 and 2.3) | none, beyond the final re-execution |
| PL-S4 | still open: `policy-reading` ("The figure calls this kind of fit experimental"), `gamma-reading` ("The figure calls the interval descriptive"), `tilt-reading` ("so the figure calls them descriptive"), `simulated-confounding-reading` ("The colour bar calls the map qualitative: neither a bound nor an interval"). `plotting.notes(fig)` holds each statement; the figures hold none | rewrite each as "`plotting.notes(...)` says ..." in the fewest words |
| PL-S5 | still open: notes give three routes (known probabilities on complete data, TMLE, DR-TMLE); prose names DR-TMLE only | name the routes in one clause |
| PL-S6 / PL-M5 | discharged by X123: `EValue.plot()` ships (`src/cleverly/sensitivity/evalue.py:366`), the `evalue` cell already calls it, the callback pins the curves through public gids | none |
| PL-S7 | still open, `docs/development/example-notebooks.md:329-330` | reword after M1: plots draws the bound with benchmarks, `evalue()`, `marginal_bounds()`, `simulated_confounding()` and the truncation curve; refutation, `simulated_outcome` and `plasmode` have no figure |
| PL-S8 | still open (`ate_ipsi[...]` label unexplained) | one clause in `policy-reading` |
| PL-S9 | still open (true-chance gap unprinted) | print it in `balance` from `make_weak_overlap`'s known propensity, assert it in `check` |
| PL-M1 | runs, but the reviewer's benchmark does not: `benchmark(covariates=("discharge_risk",))` has `gain_d` 1.86 and `prior_utilization` 1.24, and `omitted_confounding(benchmark=...)` raises "the bound is unbounded at cf_d = 1, so this benchmark calibrates no finite bound" for both. `medication_burden` calibrates a finite bound. rv 0.255, rva 0.222, nu2 13.64 | see 1.1 |
| PL-M2 | `plotting.weights(visit_result)` and `covariate_balance(visit_result).plot()` draw (0.1 s, 0.3 s) | add, Go deeper |
| PL-M3a | `plotting.calibration(result)` and `plotting.influence(result)` draw, no refit | add, Go deeper |
| PL-M3b | `learners` draws on an in-sample fit with `SuperLearner([LinearRegression(), RandomForestRegressor(50, depth 4)])` (0.4 s); `bootstrap` draws on `effect.estimate(**fit_settings, n_bootstrap=200)` (1.4 s). `repeats` needs cross-fitting, and a cross-fitted Gaussian fit refuses without a declared `q_bounds`; this outcome has no known finite range, so no honest bounds exist | add learners and bootstrap; repeats: one sentence linking `cross-fitting.ipynb`, which draws it |
| PL-M4 | `weights(exact_result)` and `learners(exact_result)` draw. `restricted_horizons=(2.0,)` adds the RMST at 2 (experimental: 59% of events by 2) and `curve(measure="rmst")` draws; the refit moves the printed curve in the third decimal (two-year relapse effect -0.202 to -0.204) | add weights, learners and RMST; update the exact readings to the new numbers |
| PL-P1 | open | see 1.3 |
| PL-P2 | covered by M2, M3a, M3b, M4 | none beyond them |
| PL-P3 | owned by the workflow and quickstart reviewers | out of scope |
| where-next | targeting curve unnamed; no link to the new plots user-guide page | name `ranking.plot` (targeting curve) in `conditional-effects.ipynb`; link `../user-guide/plots.md` (#817, X114 (c)), which owns the question-to-plot table, and do not copy that table |

## 1. Scope

### 1.1 Main path: the sensitivity section

The sensitivity table (`example-notebooks.md:302`) names the omitted-variable bound for a
point-treatment TMLE; `evalue.py:35-37` prefers it over the converted E-value for a continuous
outcome, which is this page's outcome. So the section "How strong would a missing confounder have
to be?" leads with the bound:

- new cell `omitted-variable` (a refit cell: it calls `benchmark`): `robustness_value()`, then
  `benchmark()` for each of the three covariates, printing `cf_y`, `gain_d` and `cf_d` for each;
  `omitted_confounding(benchmark=...)` only for `medication_burden`, whose `gain_d` is below 1
  (selected by the printed gain, not hard-coded); then
  `sensitivity.contour(grid_bounds=...).plot(robustness=..., benchmarks=[medication])`.
- reading (about 150 words): the two strengths in plain words (score side, weight side), the
  robustness value read as a floor (rule at `example-notebooks.md:281`), and the finding that the
  two characteristics that drive the offer each add more to the weights than the bound can
  absorb (weight-side gain above 1), so a missing confounder as strong as either on the weight
  side could erase the effect; only `medication_burden`, which barely drives the offer, gives a
  finite range. This changes the page's conclusion, so `interpret` gets one sentence on it.
- The E-value cell (`evalue`, id kept) and its reading move under "Go deeper" as the lesson "A
  rougher view: the E-value", reading cut to what the figure needs.

Main path today: 1,850 of 2,000 words. The bound reading replaces the E-value reading (about 190
words), so the net change is near zero; S4, S5, S8 edits trim words. Target at most 1,950.

### 1.2 Go deeper lessons (order)

1. "A rougher view: the E-value" (moved `evalue`).
2. "Do the models fit, and which patients carry the estimate?" new cell `model-checks`:
   `plotting.calibration(result)` and `plotting.influence(result)`, printing the calibration
   numbers the figure draws and the influence summary (largest shares of the influence curve).
   Reading names the fitted models and what they cannot see (rule `example-notebooks.md:278`),
   and says an in-sample calibration slope near 1 does not show a model is right.
3. "Which learner carried the outcome model, and how far do resampled estimates spread?" new cell
   `learners-bootstrap`: a two-candidate `SuperLearner` fit drawn with `plotting.learners`, and
   `effect.estimate(**fit_settings, n_bootstrap=200)` drawn with `plotting.bootstrap`, printing
   each candidate's risk and weight and the bootstrap interval beside the influence-curve one.
   Read the bootstrap interval as experimental (its notes say no study licenses it) and point to
   [full-refit bootstrap](../technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md)
   only if it covers this fit (check at implementation). One sentence: repeated cross-fitting
   (`plotting.repeats`) needs a cross-fitted fit, which a score with no known range cannot have
   here; `cross-fitting.ipynb` draws it.
4. Visits (existing `node-overlap`), plus new cell `visit-weights`: `plotting.weights(visit_result,
   regimens=...)` with the plotted weights printed, and `covariate_balance(visit_result)` averaged
   over history (`.average(over="history")`) printed and drawn. Reading follows the longitudinal
   row of the checks table (`example-notebooks.md:324`): read the averaged balance; feedback rows
   need not shrink; balance covers recorded covariates only.
5. Exact times (existing `exact-curve`, `exact-overlap`): add `restricted_horizons=(2.0,)` to the
   fit; new cell `exact-models`: `plotting.weights(exact_result)`, `plotting.learners(exact_result)`
   and `plotting.curve(exact_result, measure="rmst")`, each with printed values. Readings quote the
   re-executed numbers; RMST reads experimental with the notes' reason.
6. Zipper (unchanged).
7. "How we know the methods work" new markdown cell `method-evidence` (see 1.3).

Each new code cell under 60 s; refit cells (`simulated-confounding`, `omitted-variable`) under 5
minutes together. Measure with `scripts/execute_notebook.py`.

### 1.3 Outline decision (PL-P1)

Add `method-evidence` under Go deeper, one row per fit: TMLE ([canonical point-treatment
TMLE](../technical-reference/method-evidence/canonical-point-treatment-tmle.md) or the study that
covers in-sample linear fits; verify), adaptive IPTW (`adaptive-iptw.md`), IPSI
(`incremental-propensity-interventions.md`), missing-outcome TMLE and the tilt
(`missingness-tilt.md`), LTMLE (a cross-fitted end-of-study study; verify which matches
`n_folds=2` with censoring), continuous-time survival (`continuous-time-survival.md`,
`continuous-survival-functionals.md` for the RMST), plus one gap sentence per fit that no study
covers as run. No copied numbers.

Record in `example-notebooks.md` that `plots` is a tour of figures on four fits, not one analysis,
so it has no `plan`, `association`, `protocol` or `identify` landmark and records no
`StudyProtocol`; it keeps At a glance, the data, the fit, the checks, the sensitivity section,
`interpret`, Go deeper (with `method-evidence`) and Where to go next. Reason: a protocol and a naive
comparison would add main-path words that teach nothing about reading a figure, and
`point-treatment-tmle` shows both for the same design.

## 2. Theory

No new estimator. Claims that need care:

- The omitted-variable bound for a point-treatment TMLE ATE is derived (technical reference,
  omitted-variable bounds); nu2 finite needs E[1/g], E[1/(1-g)] finite, true for this law
  (logistic propensity on normal covariates: 1/g is 1 + a lognormal). The fitted nu2 (13.6) reads
  low when the propensity has error, as on `point-treatment-tmle`; say so only if a probe shows it,
  otherwise leave it out.
- A benchmark gain above 1 means the bound has no finite value at that strength, not that the
  effect is erased; phrase as "could", not "would".
- The robustness value is a floor, never "the strength a confounder needs".

## 3. Files

- `docs/examples/plots.ipynb`: edits above, `ruff format`, one re-execution from a clean commit.
- `tests/unit/tutorial_semantics/plots.py`: `REFIT_CELLS = ("omitted-variable",
  "simulated-confounding")` in notebook order; new checks per new cell; `check_refits` gains the
  bound assertions; S9 assertion; exact-curve numbers re-pinned; `NARRATION_SOURCES` for any
  `interpret` quote of the bound.
- `docs/development/example-notebooks.md`: S7 reword (line 329-330), the outline exemption (1.3),
  the worked-examples row "Continuous-time survival" (line 410: plots now reads its estimates and
  the RMST).
- `tests/prose-report.md`: refresh.

## 4. Tests (callback witnesses)

- Bound: rv in (0.15, 0.4) and rva < rv; `gain_d` > 1 for `discharge_risk` and
  `prior_utilization`, < 1 for `medication_burden`; the finite bound's lower limit > 0; mutation
  control: `omitted_confounding(benchmark=strong)` raises `ValueError` for a gain above 1 (the
  reading's claim "no finite bound" rests on it).
- S9: true-chance weighted SMD of `prior_utilization` within 0.05 of the fitted-weight value and
  above 0.1.
- Calibration/influence: figure titles; the printed influence share relation the reading quotes.
- Learners: SuperLearner weights sum to 1; the reading's "which candidate carries" relation.
- Bootstrap: 200 replicates, 0 failed; bootstrap interval contains the point estimate.
- Visits: weights printed max equals support `max_weight` per visit; averaged balance after <
  before for the baseline rows the reading quotes.
- Exact: RMST row present at t=2, label `experimental`; existing assertions kept.
- Figure titles for each new figure via `figure_title`.

## 5. Studies

None. The page quotes no repeated-draw number.

## 6. Plots and assessment

No new estimator, engine, target or option; the matrix and sweep are unchanged.

## 7. Docs

The notebook, `example-notebooks.md`, and the prose ledger. `python -m tests.docs_impact
--worktree --body-file <body>` before the PR; `nox -s docs`; reader review of the main path
(the sensitivity section is rewritten). `docs/user-guide/plots.md` is #817's page: link only.

## 8. Order and dependencies

1. Markdown-only fixes (S4, S5, S8) and the S9 print.
2. Sensitivity section (1.1), Go deeper lessons (1.2), method-evidence and outline note (1.3).
3. Ruff, commit, execute once, read outputs, write readings, callback, targeted tests.
4. Where-next link to `../user-guide/plots.md` needs #817 merged first; if it has not merged at PR
   time, bring in main after it merges (the link test resolves relative links).

## 9. Open questions

1. Main path or Go deeper for the omitted-variable bound? Recommend main path, replacing the E-value
   there: the guide names it the default for this fit, and its finding (two offer drivers too
   strong for a finite bound) changes the conclusion.
2. Split the page (over 60 cells after this)? Recommend no: each lesson is short, the
   question-to-plot table now lives in the user guide, and a split would duplicate the four fits.

## 10. Rev 2: remediation of review 1 (`reviews/plan-h-review-1.md`)

Every finding accepted. Changes to the sections above:

- B1, B2, S2 (replaces the `omitted-variable` design in 1.1). Two main-path cells. `omitted-variable`
  (fast): `robustness_value()` and `sensitivity.contour(...).plot(robustness=...)` with the
  robustness-value marker only. `benchmarks` (refit, calls `benchmark`): for each covariate, print
  `gain_y`, `gain_d` and the estimate refitted without it (1.093 to 2.658 without
  `discharge_risk`, 1.887 without `prior_utilization`). No `omitted_confounding(benchmark=...)`
  call and no medication bound (its weight-side gain is about 0, so its range is one point). The
  reading names both sides: the robustness value 0.255 is a floor (a confounder weaker than it on
  both sides cannot erase the effect); the two characteristics that drive the offer each move the
  estimate far more than the interval's width when left out, so the bound cannot rule out a
  missing confounder like them. It does not say "adds more to the weights than the bound can
  absorb". `REFIT_CELLS = ("benchmarks", "simulated-confounding")`; refit assertions in
  `check_refits`: both offer drivers have `gain_d` > 1 and their drop moves exceed 5 standard
  errors; medication's drop move below 1 standard error (mutation-style witness that the reading's
  contrast is real).
- S1. The law is a weak-overlap law, outside the table row's "true propensity stays away from 0 and
  1". nu2 is finite here (true about 12.7, fitted 13.64), so the bound is defined; the reading says
  in one clause that the bound does not cover the bias from capping chances at 0.018, which the
  truncation section shows. No claim of robustness is read from it, only the floor and the
  benchmark moves.
- S3. `title` (At a glance) and `interpret` each get one clause on the finding. No
  `NARRATION_SOURCES` entry for main-path numbers.
- S4. The outline exemption (1.3) goes to Eric as a decision card, recommending the exemption plus
  the Go-deeper `method-evidence` lesson; work proceeds on that option.
- S5. S9 uses `cleverly.datasets.weak_overlap_dgp(1.5)`'s public propensity, with the SMD
  definition of `covariate_balance` (read its code), printed in `balance`.
- S6. RMST stays; the reading gives the notes' reason for the experimental label.
- S7. Visits lesson adds the second cell of the longitudinal checks row: `truncation_curve(bounds=...)`
  moves divided by the fit's standard error, and the `kish` column of `diagnostics.influence()`.
- S8. Gates: `execute_notebook.py --check`, `-k plots`, `-k plots -m slow`,
  `test_the_derived_refit_cells_are_the_reviewed_ones` by name, the link test, the whole
  `test_documentation_runtime.py` once.
- N1 line numbers: use current lines at implementation. N2: quote the Kish count of the influence
  notes, no in-sample slope. N3: never read the SuperLearner fit's estimate. N4: one sentence on the
  `q_bounds` requirement for repeats, link `cross-fitting.ipynb`. N5: link after #817 merges.
