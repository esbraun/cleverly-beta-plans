# X168 promise inventory (C1)

Audit row X168, discrete-time survival and competing risks. Pinned cleverly-tmle `main` 7fec4e78.
One line per promise, with the probe that checks it (`probes/`). Sources: `docs/user-guide/survival.md`
(S), `survival-fitting.md` (F), `survival-competing-events.md` (CE), the `TimeToEvent` docstring
(`study.py:2024`, TTE), the `LongitudinalResult` docstrings of `curve`, `rmst`, `rmtl`,
`incidence_total`, `isotonic_moves`, `initial_hazards` (`longitudinal/estimator.py`, LR), the
technical reference `longitudinal-tmle.md` sections "Survival and competing risks", "Eliminated
competing events", "Hazard-based survival targeting" and its subsections, "The isotonic projection",
"Pooled censoring" (TR), the hazard refusals H3 to H31 of `scope-and-refusals.md` (H), the
`SurvivalDRTMLE` docstring and `drift.py` module docstring (DR), and the support rows G14 to G18 and
the hazard rows of `_support_rows.py` (SR). The tutorial `docs/examples/longitudinal-survival.ipynb`
is checked by its slow-tier run.

## Data layout and binning (TTE, S)

| promise | check |
| --- | --- |
| one row per unit; code 0 censored, positive integer per cause | p02 (negative, fractional, NaN codes refused with the column named) |
| times positive and finite; others refused | p02 (NaN, inf, 0, negative refused) |
| an event counts at the first grid time at or after it | p02 (event between grid times accepted, same estimate as at the next grid time) |
| a censoring between two grid times refused; after the last grid time accepted | p02 |
| an event after the last grid time leaves the unit event-free at the end | p02 |
| `grid=None` needs integer times and uses 1..max; non-integer times refused | p02 |
| grid strictly increasing, positive | p02 (unsorted, duplicate, zero refused) |
| `causes=` names every nonzero code; unnamed code refused | p02 |
| `time_varying=` other than None refused with `api_redirection` | p02-follow-up (docstring) |
| covariates: missing or non-finite refused | p02 (NaN, inf, `pd.NA`) |
| treatment, dtype: bool, int, string labels accepted | p02 |
| covariates: string columns | p10: **refused with a raw ValueError** (finding X163-F1, also seen here) |
| at least 10 observations; at least one baseline column (X63) | p02 |
| a column used for two nodes refused | p02 |
| frame never mutated | p02 (every case compared to a deep copy) |

## Estimands and exact identities (TTE, S, CE, TR)

| promise | check |
| --- | --- |
| risk at each grid time, names keep the grid position, `time` column holds the grid time | p01, p10 |
| iterated-mean and hazard fits target the same parameter; with well-fitting models they agree | p09, p12 (saturated in-sample nuisances: every route equals the hand stratified Kaplan-Meier / Aalen-Johansen g-formula to 1e-14; hazard against iterated mean to 1e-9 on held + L, 3 nodes, 3 nodes + L, two causes) |
| competing risks: cumulative incidence per cause, earlier competing event out of later risk sets | p05, p09 (exact against Aalen-Johansen) |
| `eliminate=`: prevented cause treated as censoring, ordered censoring, prevented, remaining | p09 (exact against hand, death removed from the risk set at its node) |
| `eliminate=` refusals: no competing causes, every cause, unknown cause | p08 |
| RMST = tau - sum spacing x F on a non-unit grid; stored equals derived | p01, p10 (exact) |
| RMTL = sum spacing x F_j; RMST + sum of RMTL = tau | p05 (exact) |
| competing RMST sums the cause-specific incidences | p05 (exact) |
| `ratio()` risk, survival and odds views; interval on the log scale | p10 (point exact; interval to 2e-5 against a hand delta method) |
| `curve(scale="survival")` mirrors levels, negates and swaps contrasts; refused with two causes | p05, p10 |
| `incidence_total()`: sum of incidences, IC-based SE, `excess` | p05 |
| `rmst` on a `RegimeContrast` fit refuses and names the field | p08 |
| hazard one-step curve never dips | p01 (monotone on both arms), smoke |
| `isotonic=True` projects; `isotonic_moves` lists moves | p08 |
| pooled censoring and pooled cause hazards: one regression with a time column; per-unit folds | p13 (saturated pooled equals node-wise exactly), p13b (main-terms pooled moves the estimate) |
| declared treatment and censoring probabilities replace the learner | p13 (estimate unchanged when the learner changes) |
| weights all one equal unweighted; constant weights change nothing | p08 (exact) |
| clusters of size one equal the unclustered SE; one cluster refused | p08 |
| replicates: binned survival estimators report replicate variances | p08 (needs `weights=` with `combined=True`; refusal names it) |
| `SurvivalDRTMLE` (`DRTMLEMethod` on `TimeToEvent`): binary treatment, one cause, no restricted mean; each refuses | p08 |

## Inference and labels (SR, S, F)

| promise | check |
| --- | --- |
| intervals cover at the nominal rate on the supported designs | p11 smoke (200 replicates, n 1,000 and 2,000; alarm rule of plan C2) |
| risk zero with no interval before any event in an arm | p02 (status `constant_node_plugin`) |
| support labels follow the rows: G14 survival_t5 iterated mean in sample, G17 cross-fitted, hazard rows | p01, p02, p05, p08 |
| positivity: truncation warning and `diagnostics.support()` | p03, p04: **blind to a complete baseline violation** (finding X163-F4, also seen here) |
| `planned_fits` matches learner calls | p07 (exact on iterated-mean and hazard, in sample and cross-fitted) |

## Path agreement (plan C2)

| promise | check |
| --- | --- |
| fixed `random_state` repeats bit for bit; `n_jobs=4` equals `n_jobs=1`; `keep_learners` changes no number | p06 (exact) |
| `save` then `load` round trip | p06 (exact, including derived RMST) |
| `to_frame()` and `curve()` agree | p06 |
| `max_memory_bytes` below the prediction refuses before fitting with the prediction stated | p06 |

## Refusals (H)

H3 to H31 of the hazard and isotonic refusals: p14.
