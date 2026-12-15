# X148 coverage

Pinned cleverly-tmle `main` 7fec4e78. Each item: pass, a finding id, pending (with what it waits
on), or not applicable with the reason. Promise ids are in [promises.md](promises.md); probes in
[probes/](probes/README.md). Findings live in the plan's
[findings folder](../../external-review/library-audit-2026-12-06/findings/README.md).

## C1 Promise inventory

Pass: [promises.md](promises.md), 35 promises, each with its check. Tutorials: the roster assigns
none to X148.

## C2 Correctness against the promise

| item | kind | verdict |
| --- | --- | --- |
| summary estimate table against `to_frame()` (point, CI to printed precision, support column), 101 families | exact | pass: 89 families by the probe; `dose_response`, `dose_response_study`, `mediation_interventional` (other frame columns, X148-F2) and `time_to_event_ctmle` (plug-in SE column) read by hand; the EP curves print no estimate table; withheld fits print no interval |
| interval holds the point; p-value against interval at the null, every estimate of every family | exact | pass |
| `covariance` diagonal against reported SE | exact | X148-F7 (learned-rule ddof); repeats differ as documented |
| ratio and odds ratio from `ratio()` equal the `RiskRatio` and `OddsRatio` estimands | exact | pass |
| path agreement: `keep_learners`, `n_jobs=4`, polars, Arrow, pandas under a seed | exact | pass |
| a fixed `random_state` repeats bit for bit (`to_frame`, summary) on point repeats, seeded LTMLE repeats, continuous survival, mediation, dose-response, Riesz | exact | pass (`repeatability_state.py`) |
| study API against the direct class | exact | X148-F1 (`TMLE.fit` returns `TMLEResultSet`, which has no `save()`); numbers agree (the study route wraps the class) |
| path agreement: `max_memory_bytes` | exact | not applicable: point fits refuse it with `MethodConfigurationError` (no guard); the longitudinal guards belong to X163 |
| path agreement: `save` then `load` (type, summary, `to_frame`, same-version silence), 101 families | exact | pass |
| re-dump of a loaded result is byte-identical | exact | not a promise: the artifact holds a fresh provenance clock and caches; recorded, not judged |
| oracle identities, TMLE against one-step ladder, Monte Carlo smoke | asymptotic | not applicable: X148 owns no estimator; X150 and the family rows run them |
| nonzero witness for vanishing terms | exact | not applicable: no estimating equation in this surface |

## C3 Input edge cases

| item | verdict |
| --- | --- |
| polars, Arrow and pandas inputs on the result surface (`to_frame` backend, numbers, summary) | pass |
| non-positive levels to `ratio`; `kind="or"` on a continuous outcome | pass (named `ValueError`, `CapabilityError`) |
| `contrast` with a vector-valued or NaN function | X148-F8 |
| unknown alias, several estimates with `.estimate` or `psi()`, bad `detail=` | pass (named errors) |
| damaged, truncated, header-less, wrong-payload artifacts; failed save | pass (existing `test_serialization.py` routes, read); a header naming another version warns `VersionMismatchWarning` at the caller's line (re-probed in the findings review) |
| the rest of the C3 list (dtypes, NaN, categories, times, weights) | not applicable here: data ingestion is X147, estimators their rows |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| `Refusal` record rules (code, alternative, roadmap) | pass by reading `_refusal.py` and `test_refusal_codes.py` |
| every composition fits or refuses with a named refusal | pending: X145 fuzzer output for this surface |
| withheld-interval families refuse `std_error`, `ci`, `pvalue`, `covariance` with `CapabilityError` | pass (12 families) |
| warnings fire once and are recorded | X148-F5 (four families unrecorded); pass on 92 families; restated warning prints once (pass) |
| warning count on the reference workload | pass: the R0 point ATE fit (L0, default cross-fitting) shows and records no warning (`warning_count.py`) |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| summary support column agrees with each estimate's label | pass, 101 families |
| `to_dict` keys, `to_frame` support column, `repr` marker | X148-F2 (dose-response frame), X148-F9 (marker text) |
| derived ratio labels | pass on T01 binary (`rr`, `or` read supported, matching the registered estimands) |
| labels against support rows and evidence | pass for the result surfaces: X145's `harness crosscheck` at cleverly-tmle main 5535a74b (2026-12-15) lists no label that disagrees with its row, study or grid page (457 rows, 221 studies, 212 grid pages; only the information list of reporting-policy intervals and one non-study grid page, `how-to-read.md`). The display layer (`plotting/_curves.py`, `plotting/_core.py`, `_summary/_effect_curve.py`, `_dose_response_summary.py`) only reads `Support.label`, which has two values, and every estimate defaults to `UNCLASSIFIED` (experimental), so no surface promotes a label. The 41 emitters outside the row machinery are X182's reading |
| `config.support_key` kept across save and load | pass (findings review) |

## C6 Scale

Harness cells: see [the X136 evidence file](../X136/audit-evidence-X148.md) (R0 default, R0 and R1 with kept learners; no threshold breached). The plain-`dev`-venv L0 rerun is not applicable: save size and load peak do not depend on the `study` extra's NumPy and pandas caps. Exploratory pre-harness reading, linear learners on
all 100 columns, 4 cores: at n = 100,000, p = 100 the frame is 81.6 MB, `save()` writes 163.5 MB
(2.0 copies: `result.data` and the study's source frame each pickle at about 82 MB, uncompressible
floats) in 6.4 s, and `load()` takes 1.3 s with a 0.50 GB process peak. This reproduces X136's
"`save()` writes X twice" at 100k x 100; it breaches no section 4 threshold. The evidence file
`rows/X136/audit-evidence-X148.md` follows the harness cells.

## C7 API consistency

| item | verdict |
| --- | --- |
| `CausalResult` protocol across the result families | X148-F1 |
| a result is a read-only mapping (P18) | X148-F10 |
| `to_frame` columns across families | X148-F2 |
| `covariance` rules across siblings | X148-F7 |
| global state: NumPy RNG, warning filters, open figures, 101 families; rcParams and thread pools on six families | X148-F6 (unseeded stratified folds, also X146-F7); filters, figures, rcParams and thread pools pass |
| repeat surfaces: `repeat_spread`, `se_without_displacement` (projection fits only, as documented), `influence_frame`, `estimand_floors` | pass (`repeatability_state.py`) |
| provenance record | X148-F3, X148-F4 |
| `VersionMismatchWarning` as the whole contract: every loader of a saved result goes through it, no migration code | pass (grep: `serialize._read` is the only result loader; `DirectoryCheckpoint` pickles coverage-study replications without a version check, reported to X178, which owns `CoverageStudy` checkpoints) |
