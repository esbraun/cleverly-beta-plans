# X326 Part B: implementation review

Code: cleverly-tmle `9abbff7f` against `9d282be4`. Design: plan.md rev 7. Nothing was edited. No fast suite was run.

**Verdict: merge after fixes.** 0 blockers, 1 major, 8 minors, 3 nits. The study's results are right and the declaration did not move.
The major is a fit that reads licensed while its limits cover about .77.

| # | severity | finding |
| --- | --- | --- |
| 1 | major | a cross-fitted learner with product terms reads licensed, and its 95% limits cover .77 to .91 |
| 2 | minor | a 0/1 outcome declared `family="gaussian"` takes the continuous row, so the event floor is skipped |
| 3 | minor | the evidence page does not name the ends below nominal, which the declaration promised and `validation-methods.md` says it does |
| 4 | minor | `index.md` lists this gated study under "reporting-policy studies" |
| 5 | minor | `sampling-weights.ipynb` says no study checks the limits on a continuous outcome |
| 6 | minor | tutorials quote a limit past the strength cap with no word on it, and their evidence tables cite only the older study |
| 7 | minor | no test sees `robustness_value()` ask the wrong estimator's rule |
| 8 | minor | the new clause of `check_scope_containment` has no test |
| 9 | minor | the estimate cap is tested only with a hand-set `supported=False` |
| 10 | nit | "covers no less" at n = 8,000 is not true at 97.5% |
| 11 | nit | `CalibrationScope.describe()` can drop the new axis and no test fails |
| 12 | nit | `docs_impact` still fails on three pages, which need a waiver or an edit |

## Findings

### 1, major. Built columns: licensed at .77

`_interpretation.py`, `_PLAIN_WIDTH` and the sentence in `_plain_rows()`. The cap counts `data.covariates`, not the columns that a learner builds.

Probe: 10 covariates, n = 2,500, 5 folds, binary outcome, unpenalized logistic models on `PolynomialFeatures(2)` (65 columns). Both models contain the truth.
800 draws, only the licensed ones (796 to 800 per estimand), one-sided 95% limits:

| estimand | default strength, lower and upper | measured strength, lower and upper | the estimate's own 95% interval |
| --- | --- | --- | ---: |
| `atc` | .938, .926 | **.828, .766** | .947 |
| `ate` | .953, .938 | .909, .866 | .946 |
| `ey1` | .945, .944 | .897, .862 | .965 |

(Standard error about .008 to .015.) The estimate reads `supported` and covers, so nothing else warns the user. The sentence gives 93.9% as the lowest coverage measured, then says
another learner "is covered under the rate condition", and that no cell ran many product terms. The page says such a learner "can be biased more". Neither gives a size.

The plan accepts this because the nuisance standard forbids a gate on a learner's behavior. A column count is not behavior: the in-sample width limit already counts built columns, and the same learner in sample reads descriptive here.

**Fix, one of:**
- count the design columns of a cross-fitted parametric learner where they can be read, and hold them to the same p^2/n;
- or keep the scope, and state a measured shortfall like the one above in the row's sentence, `validation-methods.md`, the page's limitation row and the user guide.

The first is better. The second is a scope decision for the row's owner. The table is a probe, not registered evidence.

### 2, minor. The event floor can be skipped

`TMLE(family="gaussian", q_bounds=(0, 1), outcome_learner=LinearRegression())` on a 0/1 outcome has `min_event_count=None` and `outcome_family="gaussian"`, so it reads the continuous row.
At n = 2,000 with 15 and 19 events per arm it reads licensed for `ate`, `ey1` and `ey0`. The same data as binomial read "fewer events than studied".

I found no harm: over 1,200 draws of that law the limits cover .940 to .981, and at about 4 to 5 events per arm .966 or more. But no cell ran it, and the event floor is the axis that keeps rare outcomes out.
**Fix.** Count events whenever the outcome takes two values, and refuse a two-valued outcome on a gaussian row; or state it in the limitations.

### 3, minor. The ends below nominal are not named

`GREEN_CELL_READING` (`tests/studies/ovb_limit_plain.py:274`) declares that the page "names the cell with its coverage" for a passing cell whose 99% interval lies wholly below nominal.
There are 30 such cells at 95% and 23 at 97.5%, all at the measured strengths: `atc` and `att` in most fits, plus `B5_ate_upper` and some `ey1` ends of C5 and C10. The Result section names four values and the adaptive minima.
`validation-methods.md` ("The pages of ... name each end that falls short and say why") is therefore false for this page. `ovb-limit-default-level.md` has the table.
**Fix.** Add the same table, and the line "a pass is not coverage of 95%".

### 4, minor. Wrong policy in the index

`docs/technical-reference/index.md`, row "Inference, diagnostics, and sensitivity": the link sits in the list that starts "reporting-policy studies of the refuters". The record has `publication_policy="gated"`, and the validation grid says gated.
**Fix.** Move it to the list "gated studies of the limits of ...". `ovb-limit-default-level` is missing from that list too, which predates this change.

### 5, minor. A stale tutorial sentence

`docs/examples/sampling-weights.ipynb`, cell 31: "no simulation study checks them on a weighted fit or a continuous outcome". The new study does check a continuous outcome, cross-fitted and unweighted.
**Fix.** "no simulation study checks them on a weighted fit".

### 6, minor. Tutorials say nothing about the strength cap

Plan section 7 asks that tutorial prose explain a note once. No notebook changed. No stored output looks stale, because the cells print numbers and not the summary, but these cross-fitted continuous fits now have a reading:

| notebook | value at the 95% limit | multiplier |
| --- | ---: | ---: |
| `point-treatment-tmle` | .425 | .56 |
| `cross-fitting` | .398 | .51 |
| `learner-choice` | .416 | .54 |

All are past .274, so `limit_licensed` cannot be true. None says so.
The evidence tables of `cross-fitting` (cell 36) and `ranking-exposures` (cell 35) still cite only the in-sample linear study "for the limit at the 95% interval", though `ovb-limit-plain` ran cross-fitted fits like theirs.
**Fix.** One sentence where the value first appears, and the new study in both tables.

### 7, minor. `robustness_value()` and the estimator

Mutation: pass `"doubly_robust"` in place of `elements.nu2_estimator` in `robustness_value()` (`omitted_variable.py`, near 5163). The two new registry modules, the causes module and the three plug-in and refusal modules all pass.
`test_each_estimator_of_nu2_reads_its_own_rows` calls it with the doubly robust estimator only.
**Fix.** Assert `robustness_value(..., nu2_estimator="plugin", level=0.975)["limit_sentence"]` against the plug-in row, or against the bound's `rva_reading`.

### 8, minor. Containment is untested

Turning off the squared-covariates clause of `check_scope_containment` breaks no test. No row with size and power cells sets the axis, so no existing call can reach it, and plan section 3, item 5, relies on it.
**Fix.** One synthetic row and cell, with a cap above the cell's value.

### 9, minor. No real fit behind the estimate cap

Plan section 4 asks for a sparse-arm fit and one with `treatment_covariates=`, both inside a row and both descriptive with the estimate named. The new tests call `limit_causes(..., supported=False)`.
Passing `supported=True` always in `_limit_reading` passes all three registry and causes modules; only a learned-rule test catches it.
The code is right: my `treatment_covariates=` fit reads descriptive and names the estimate.
**Fix.** Add that fit.

### 10 to 12, nits

- **10.** `ovb-limit-plain.md`, Result: "The larger size at the same p^2/n covers no less, as the cap predicts". At 97.5% the continuous minimum is LC10 (.9702, against .9705 for C10), in the table just above. The gap is noise. Say "about the same", or limit the sentence to 95%.
- **11.** With the new line of `describe()` disabled, `test_check_summaries.py` and the registry modules pass. The same mutation in `plain_mismatches` is caught.
- **12.** `python -m tests.docs_impact --base 9d282be4` lists `pull-requests.md`, `testing-strategy.md` and `refutation.md` as MISSING. I saw nothing in this change that makes them stale, so three waivers in the PR body should do.

## Verified, no finding

**Results.** I recomputed all 626 rows of `properties.csv` from the parquet with my own code (exact 99% intervals, all gates): no mismatch in coverage, interval or verdict.
210 + 210 positive, 100 + 100 + 2 control and 4 diagnostic rows, all as published.

| row | lowest at 95% | lowest at 97.5% | `_PLAIN_LOWEST` |
| --- | --- | --- | --- |
| cross-fitted continuous | .94058, `C10_atc_upper` | .97025, `LC10_atc_lower` | .941, .970 |
| cross-fitted binary | .93929, `B5_atc_upper` | .96908, `B5_atc_upper` | .939, .969 |
| in-sample binary | .94840, `B0_ey0_lower` | .97330, `B0_ey0_lower` | .948, .973 |

- The page's other numbers hold: .9656, .13 SE, .9478, 4 of 24,000, .8779 and .8760 against .9476 and .9468, primary minimum .9447, worst standardized bias .0619, 100 of 100 primary tests.
- In every fit, the lowest coverage among in-scope draws alone is at most .0002 below the lowest over all draws, so no cell passes on draws outside its row.
- Two draws of each of the ten cells, refitted from the declared seeds, return the committed rows exactly.
- The truths agree with a Monte Carlo integral of 6 million draws to within .0001.

**Declaration.** `ovb_limit_plain.py` and its design test are unchanged since `d533fa17`. `ovb_limit_plain_properties.py` changed only its memory use and one alias: no law, gate, seed, count or cell.
The run log gives that commit, a clean tree, and hashes that match all seven artifacts. The committed verdict tests for this study pass on the current code (58 passed, 15 skipped).

**Scope.** Real fits that read descriptive: clusters (also one row per cluster), weights, missing outcome, known mechanism, three repeats, 3 folds, three arms, regimes, strata, `g_bounds`, `alpha`, one-step, linear fluctuation, fold targeting,
fold evaluation, outcome by arm, screening, raw propensity, target weights, looser stopping, n = 1,999, 12 covariates, few events, strength .707, level .90, plug-in at .95, an in-sample forest, an in-sample continuous fit. MSM coefficients carry the `msm` feature, so they never ask the plain rule; I did not fit one.
Licensed and harmless: `reference=1`, string levels, constant weights, `nuisance_bound=` on complete data, `step_bound=`, `iterate="best"`. A heavy-tailed outcome (t with 2 degrees of freedom) also reads licensed; the page says the law is not checked.
Every experimental estimate stayed unlicensed.

**Callers.** The bound, its robustness value, `robustness_value()`, both summaries and `to_dict()` agree. The E-value keeps its own path, and its docstrings are still true. No `read_plain_limits` is left.

**Mutations**, in a `git worktree` that is now removed:

| mutation | result |
| --- | --- |
| covariate cap .06; strength cap .707; event floor 250; `n_min` 1,500; folds plus 3 | caught, all |
| extra level .90 on a plain row | fails at import |
| extra level .95 on the plug-in row; lowest coverage off by .001 | caught, both |
| plug-in reads `plain`; bound passes the wrong estimator; robustness value at the bound's strength | caught, all |
| plain rules dropped from `_CAPPED_FEATURES` | caught |
| `weighted` axis dropped from the plain rows | caught by `test_verdict_settings.py` |
| `plain_mismatches` clause off | caught by `test_check_summaries.py` |
| `supported=True` always | caught by a learned-rule test only (9) |
| wrong estimator in `robustness_value()` | **survives** (7) |
| containment clause off | **survives** (8) |
| `describe()` clause off | **survives** (11) |

**Tests and tools.** 490 passed over the four new or changed study and registry modules, `test_verdict_settings.py` and `test_omitted_variable_part_g.py`. `ruff check src tests` and `ruff format --check .` pass. I did not run mypy, the docs build or the notebooks.
