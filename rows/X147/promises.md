# X147 promise inventory (C1)

Surface: the study API and data ingestion (`study.py`, `protocol.py`, `methods.py` option
objects, `_planned_fits.py`, `data/`, `utils/`, `exceptions.py`; symbol-map section X147), the
README and `docs/getting-started/`. Pinned cleverly-tmle commit `7fec4e78`. One line per promise,
its source, and the probe or check that tests it (`probes/`). Verdicts are in
[coverage.md](coverage.md).

## Inputs and backends

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | `CausalStudy` accepts pandas, polars, Arrow-backed pandas and `pyarrow.Table` | data-design.md "Accepted table backends"; README key features | p02 (estimate equal to the pandas baseline bit for bit) |
| P2 | table output comes back in the study's backend | data-design.md; `utils/frames.py` module docstring | p02, p17 |
| P3 | column-role and dtype validation happens before nuisance fitting | data-design.md | p03, p05, p19 (errors raised at `CausalStudy(...)` or before any learner) |
| P4 | missing values are supported only in roles whose design models missingness; nothing is silently imputed | data-design.md; `validate.check_covariates` | p03 (NaN, inf, `pd.NA`, `None`, polars null in W, A, Y, weights), p19/p20 (cluster ids) |
| P5 | the outcome family `"auto"` reads 0/1 as binomial, else gaussian; a continuous cross-fitted outcome needs `q_bounds` | data-design.md, `outcome_family` | p03 ("Y in {0,2}") |
| P6 | an empty adjustment set refuses unless `randomized=True` | data-design.md; `PointTreatment` | p03 |
| P7 | a stratum must be in the adjustment set | data-design.md | p09 |
| P8 | `treatment_adjustment` makes the treatment model read only those columns; outcome model keeps all | data-design.md "Let the treatment model read fewer columns" | p07, p09, p10 |
| P9 | constant and exactly duplicated covariates are dropped with a warning; missing covariates refuse | `check_covariates` docstring | p05, p06, p09 |
| P10 | non-numeric covariates are one-hot encoded, first sorted level dropped; encoding recorded on `encodings` | `CausalData.from_frame` docstring | p05, p06, p07 |
| P11 | a treatment takes at most 20 levels; a single-level treatment refuses | `validate.MAX_TREATMENT_LEVELS`, refusal text | p05, p19 |
| P12 | cross-fitting needs each arm in at least two independent units; refuses otherwise | data-design.md | p03 ("one 0.5 value"), p05 ("2 treated") |
| P13 | `cluster=` gives cluster-robust inference and grouped folds; a single cluster refuses | data-design.md | p19, p20 |
| P14 | weights: negative, non-finite and all-zero refuse; frequency-like weights warn | `from_frame` docstring, `weighting` | p03 |
| P15 | the caller's frame is not changed | plan C2 (blocker class) | p01, p03 (pandas, categorical pandas, polars) |

## Identification and estimation

| # | promise | source | check |
| --- | --- | --- | --- |
| P16 | `identify` takes typed estimands only; a string refuses and names the object | `CausalStudy.identify` docstring | p14 |
| P17 | `identify` fits no model and lists conditions and methods | quickstart | p01 |
| P18 | `study.estimate(e, ...)` equals `study.identify(e).estimate(...)`; `planned_fits` likewise | `CausalStudy.estimate`, `planned_fits` docstrings | p14 |
| P19 | `available_methods()` lists the methods that can answer the question and why the others cannot | README; identify summary note | p08, p11, p15, p16 |
| P20 | unknown or misspelled options refuse and name the keyword | `MethodConfigurationError` text | p14 |
| P21 | a fixed `random_state` repeats bit for bit; `n_jobs` and `keep_learners` change no number | plan C2; `keep_learners` docs | p14 |
| P22 | `max_memory_bytes` refuses on point fits (no guard there) | refusal text | p14 |
| P23 | symmetries: `ATE(reference=1)` is minus `ATE(reference=0)`; arm relabeling and level dtype do not move the estimate | plan C2 | p02, p03 |
| P24 | invariance to row order, column order and adjustment order in sample with deterministic learners; to a non-default or duplicated index | plan C2 | p03 |
| P25 | a saved result loads with the same estimate | CLAUDE.md compatibility; `save` docstring | p14 |
| P26 | no global state changes (NumPy RNG, warning filters, thread pools) | plan C7 | p14 |

## Planned fits

| # | promise | source | check |
| --- | --- | --- | --- |
| P27 | `planned_fits` counts the attempted fits and candidate fits exactly, or gives an upper bound with a minimum, before any learner runs | `_planned_fits.py` module docstring; run-time-and-memory.md | p08 (point: every listed method x 11 estimands), p13 (longitudinal and time-to-event, cross-fitted and in sample) |
| P28 | `planned_fits` raises the refusal `estimate` would raise | `test_planned_fits_parity.py` (X106 part I) | p08, p13, p16 |
| P29 | the quickstart's binary example plans 360 candidate fits with the default library | quickstart "On your own data" | p08 default-library rows (dose routes count HGB/RF/LogisticRegressionCV candidates exactly) |

## Records and errors

| # | promise | source | check |
| --- | --- | --- | --- |
| P30 | `StudyProtocol` round-trips through `to_dict`/`from_dict`; `canonical_json` and `fingerprint` are stable | `protocol.py` docstrings | p18 |
| P31 | every error is a `CleverlyError` carrying a `Refusal` | `exceptions.py`, `CleverlyError` docstring | p03, p05, p11, p18 |
| P32 | errors name the user's columns | plan C4, C7 | p03, p04, p05, p19 |

## README and getting started

| # | promise | source | check |
| --- | --- | --- | --- |
| P33 | the README quick start prints ATE 1.513, CI [1.422, 1.603], E-value 3.52, robustness value 0.514 | README | p01 (reproduced exactly) |
| P34 | the quickstart's Methods table holds TMLE and "three related estimators" | quickstart.md:322 | p01 |
| P35 | the quickstart fit reads `supported` | quickstart | p01 |
