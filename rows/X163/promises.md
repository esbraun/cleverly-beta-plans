# X163 promise inventory (C1)

Pinned cleverly-tmle commit: `7fec4e78` (main, 2026-12-05). One line per promise, with the probe
(`probes/pNN_*.py`) or the coverage item that tests it. Sources: `docs/user-guide/longitudinal.md`
(UG-L), `longitudinal-plans.md` (UG-P), `longitudinal-estimators.md` (UG-E),
`docs/technical-reference/longitudinal-tmle.md` (TR), `msm-projections.md` (TR-M), docstrings,
support rows G01 to G08, G19 to G21, G44, G46, G55 to G57, G64, G66, G67 (`_support_rows.py`), the
tutorials weekly-outcomes and sequential-offers.

Sections of TR owned by other rows and not inventoried here: survival, competing risks,
hazard targeting, isotonic (X168); repeated outcomes and SDR (X164); IPSI, known stochastic
policies (X157); MTPs, continuous nodes, tuned caps, density route (X156); learned regimens,
separable effects (X165); Deep LTMLE (X167); sequential baselines and g-formula (X166).

## Declaration and ingestion

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | `LongitudinalTreatment` wide declaration fits; the doc example runs | UG-L "Declare temporal roles" | p01 |
| P2 | a dynamic rule sees only history available at its node; a rule reading a later node raises `DataError` | UG-L, UG-P | p02 |
| P3 | an inline callable in `regimens=` is refused; `DynamicRegimen(rule_kind=None/"estimated")` with a callable node raises `CapabilityError` when built and at fit | UG-P, `DynamicRegimen` docstring | p02, p02b |
| P4 | `LongPanel` / `from_long_panel` reshape a long frame into the same container; rows in any order; container follows sorted unit ids | UG-L "Read a long panel" | p02 |
| P5 | `history_names(2)` of the doc panel is `('age', 'eng@1', 'eng@2')`; `panel.decision_times` lists the labels | UG-L | p02 |
| P6 | `to_long_panel()` returns one row per unit and node while in study, sorted; differs only in weights, screened columns, known-probability columns; refuses a wide-built container | UG-L "Go back to a long panel" | p02 (round trip exact on every column) |
| P7 | the reader's refusal table (14 rows), each a `DataError` before any learner naming the first unit | UG-L "What the reader refuses" | p02 (12 of 14 rows exercised) |
| P8 | a leading run of missing values in a time-varying column is allowed and listed in `panel.omitted`; a later gap is refused | UG-L "Put each measurement on the right row" | p02 |
| P9 | `times=` declares order for non-sortable labels and cannot coarsen | UG-L | p02 |
| P10 | LTMLE on an adapted panel equals the wide fit to 1e-12 | UG-L (claims `tests/unit/test_long_panel.py`) | p02 (study and direct paths agree); test exists |
| P11 | covariates may be any column a point study accepts (implicit: the study API and data ingestion promise one-hot encoding of non-numeric covariates, `causal_data.py:491`) | `CausalData.from_frame` docstring, C3 | p05, r12: **X163-F1** |

## Estimation

| # | promise | source | check |
| --- | --- | --- | --- |
| P12 | target $E[Y^{g^*}]$ by the iterated mean; targeted fit solves $P_n D = 0$ | TR "End-of-study regimen means" | p11 (mean IC / SE below 1e-10, in sample and cross-fitted) |
| P13 | known-truth recovery on `make_longitudinal` for static and the known L2 rule | dataset truth | p03 (200 reps, in sample and 5-fold: no alarm) |
| P14 | one-node LTMLE agrees with the point estimate within SE | plan T8 | p04 (|diff| below 0.06 SE, 3 seeds, both splits) |
| P15 | `g_bounds=(0.01, 1.0)` default, applied to cumulative prefixes | TR "Finite-sample choices" | p10 (bound binds from 0.1) |
| P16 | every mechanism training fold holds every observed level, refused before fitting | TR | p05 |
| P17 | targeting options `stopping`, `step_bound`, `step_search`, `iterate` accepted; `one_step` needs hazard; isotonic refused at end of study | TR "Targeting options" | p09 |
| P18 | the regimen MSM estimates the projection of the true plan means; doc example reads 0.171 (0.139 to 0.203); design without `design_kind` and collinear designs refused | UG-P "Summarize several plans", TR-M | p07 (doc numbers reproduce; 200-rep smoke in sample and 10-fold: coverage 0.92 to 0.96) |
| P19 | clusters: folds keep whole clusters; t reference with J-2 df below 40; floors 4 (ate, cross-fitted, the measured design), 9 / 12 for the means, 40 otherwise | TR "Clusters" | p12 |
| P20 | `cluster_variance="jackknife"`, replicate designs (G67), known mechanisms (G21), Markov order (`LongitudinalTreatment(markov_order=)`), repeated fold draws (G44), bootstrap | TR | p09, p12, p13 (jackknife, known mechanisms, Markov order); replicate designs pending |

## Result surface and paths

| # | promise | source | check |
| --- | --- | --- | --- |
| P21 | study API, direct class, `to_frame`, `summary`, attributes agree; `save`/`load` round trip | C2 path agreement | p01 |
| P22 | `keep_learners=True` changes no number; `n_jobs=4` equals `n_jobs=1`; fixed seed repeats bit for bit | estimator docstring | p01 |
| P23 | `contrast()` is joint delta method; `ratio()` builds log-scale intervals that contain the point and invert | `LongitudinalResult` docstrings | p10 |
| P24 | `planned_fits` counts the learner fits before any learner, also with `repeats` and `n_bootstrap` | TR "Memory", plan C6 | p09 (24/24, 72/72, 144/144) |
| P25 | the memory guard predicts the whole call's peak and refuses above the budget; `max_memory_bytes=` overrides | UG-L "Long horizons", TR "Memory" | p08 (5 nodes: predicted 73 / 194 / 1020 MiB against measured 57 / 151 / 769 MiB increments; conservative by 1.2x to 1.3x) |
| P26 | the frame is not mutated | plan C2 | p01 |

## Labels

| # | promise | source | check |
| --- | --- | --- | --- |
| P27 | two binary nodes with censoring, in sample or cross-fitted, read `supported` (G01, G02); three or more nodes with learned mechanisms read experimental; weights fixed (G03, G04) | support rows | p05, p02b, p12 |
| P28 | non-default `node_bounds` reads experimental | support rows | p09 |
