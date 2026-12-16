# X182 promises (C1)

Pinned cleverly-tmle commit: `7fec4e78` (main, 2026-12-06). One line per promise, with the check
that tests it. Probes are in [probes/](probes/); verdicts are in [coverage.md](coverage.md).

## Support rows and their evidence (`_support.py`, `_support_rows.py`)

| # | promise | source | check |
| --- | --- | --- | --- |
| S1 | A fit is `supported` only when a registered study covers its configuration | `_support.py` module docstring; reading-output.md "Read the support label" | p02, p03 |
| S2 | Each support row names the study cells that license it | `_support_rows.py` docstring; `SupportRow.cells` | p01 |
| S3 | Every evidence slug is a registered study | `test_support_rows.py` | existing test (read) |
| S4 | Every inference kind a row licenses (wald, wald_t, band, bootstrap) is measured by a passing positive cell of one of its evidence studies | plan C5; "every supported row has a registered study cell" | p03 |
| S5 | A red licensing cell inside a row's configuration is a shortfall or a stated limit, so the kind reads experimental or carries the limit | `SupportRow.shortfalls`; red-cell ledger `support_dispositions.py` | p01 (failing list), existing ledger test (read) |
| S6 | An in-sample fit with a learner outside the Donsker classes reads experimental under B2, and names the row it would otherwise read | decisions 2026-11-30 (B2); `IN_SAMPLE_ADAPTIVE_REASON` | p02 |
| S7 | CatBoost and other unmarked learners read adaptive (no family marker) | plan C5 | p06 |
| S8 | Below 40 clusters an adaptive fit reads experimental; cluster floors move the label | `_inference_status.py` floors; memory (Eric 11-29) | p05 |
| S9 | A derived estimate is supported only when its row lists `derived` and every input is supported | reading-output.md "Labels of ratios" | p02 |

## Where the label appears (reading-output.md "Where the label appears")

| # | promise | check |
| --- | --- | --- |
| L1 | `repr(estimate)` shows the marker `[experimental]` after the estimate | p02 |
| L2 | `result.summary()` has a `support` column and a note only when an estimate is experimental | p02 |
| L3 | `to_dict()` and `to_frame()` carry `support` on every row, `support_reason` and `support_evidence` when experimental, `support_limits` when there are limits | p02 |
| L4 | `save()` and `load()` keep every label | p02 |
| L5 | The `evidence` of an experimental estimate holds roadmap ids that would supply the missing evidence | p02 |
| L6 | The reason of an experimental label names the support entry it read | p02 |

## Catalog: `available_methods()`, capabilities page, refusals

| # | promise | source | check |
| --- | --- | --- | --- |
| A1 | `available_methods()` carries, before any fit, the same record the fit gives: an available method fits at its defaults, an unavailable one refuses with the same code | capabilities.md "Why a request can be refused" | p04 |
| A2 | Every refusal is a `CleverlyError` with `error.refusal.reason` one of five codes | capabilities.md | p04, p07 |
| A3 | The refusals listed in scope-and-refusals.md refuse, with the stated code | scope-and-refusals.md | p07; existing ledger test `test_refusals.py` (read) |
| A4 | Riesz claims: default direct representer; supported configurations as listed; a direct fit over 4,096 basis columns at one time point stops before any model; a yes/no outcome with one value in an arm stops `riesz_tmle` with an error while `tmle` reports a point without an interval | capabilities.md "Weights learned without a treatment model" | p08 |
| A5 | A continuous outcome on the cross-fitted default needs `q_bounds` and refuses without it | quickstart, README | p02 (observed) |
| A6 | EP reports no interval; survival C-TMLE reports point estimates only; continuous-time survival takes the default method only | capabilities.md | p08 |
| A7 | Longitudinal fits beyond the studied horizons (3 to 5 times) read experimental | capabilities.md | p08 |

## Inference status (`_inference_status.py`, inference.md "Inference status")

| # | promise | check |
| --- | --- | --- |
| I1 | A shown status returns the plug-in interval under the experimental label | p05 |
| I2 | A withheld status raises `CapabilityError` on `std_error`, `ci`, `pvalue` and keeps the point | p05 |
| I3 | Statuses are declared as the table says (few-cluster, no-cluster-variance, constant-arm-cell, working-mechanism) | p05; existing `test_inference_status_registry.py` (read) |

## Declarations (`_declarations.py`)

| # | promise | check |
| --- | --- | --- |
| DC1 | `None` (undeclared) and `"estimated"` refuse with `CapabilityError`; any other value raises `DataError` naming the field; arrays and `pd.NA` get the `DataError`, not a truth-value error | p09 |
| DC2 | `declarations_pass` is False exactly when the refusal raises | p09 |
