# X148 promise inventory (C1)

Surface: `CausalResult`, the `TMLEResult` surface, `ParameterEstimate`, `ParameterKey`, `_summary/`,
`provenance.py`, `Replayability`, `save`, `load`, `estimators/serialize.py`, `_saved_version.py`,
`_refusal.py`, `_warnings.py`. Pinned cleverly-tmle `main` 7fec4e78. Sources: `docs/user-guide/reading-output.md`
(RO), `docs/user-guide/results-assessment.md` (RA), `docs/api/results-assessment.md` (API), the
module docstrings (doc), CLAUDE.md "Compatibility" (CL). Checks name a probe in `probes/` or an
existing cleverly-tmle test (T:). Verdicts are in [coverage.md](coverage.md).

## Summaries against numbers and labels

| id | promise | source | check |
| --- | --- | --- | --- |
| P1 | the estimate table prints each row's estimate, std. error, 95% CI and p-value, matching the result's numbers | RO "Reading a summary" | `summary_vs_frame.py`, all 101 families |
| P2 | a `support` column appears only when an estimate is experimental, with a note saying why | RO "Labels, warnings and notes" | `summary_vs_frame.py` |
| P3 | `summary(detail="full")` adds assumptions and settings, each experimental reason under Settings | RO | `point_surface.py`; T: `test_summary_contract.py` |
| P4 | a summary is a `str`, with `facts`, `tables`, `notes` as data | RA "Use a summary in code" | T: `test_summary_contract.py` |
| P5 | the interval contains the point; an asymmetric interval is noted | RO | `pvalue_vs_interval.py` |
| P6 | "the p-value is the level at which the interval would just reach the null value" | summary notes | `pvalue_vs_interval.py` |
| P7 | `repr(estimate)` shows the marker `[experimental]` | RO "Where the label appears" | `label_surfaces.py` |
| P8 | `estimate.to_dict()` and `result.to_frame()` carry `support` on every row; experimental rows add `support_reason`, `support_evidence`; limits add `support_limits` | RO | `label_surfaces.py` |
| P9 | ratios and contrasts: `supported` only with a derived-kind entry and supported inputs | RO "Labels of ratios" | `point_surface.py` (rr, or read supported on a T01 binary fit; derived kind); rest X182 |

## The result object

| id | promise | source | check |
| --- | --- | --- | --- |
| P10 | `result.covariance(names)` gives how the estimates vary together; ordinary rule is the sample covariance of the curves | RA, `TMLEResult.covariance` doc | `family_roundtrip.py` |
| P11 | a fit that withholds its interval refuses `std_error`, `ci`, `pvalue` with `CapabilityError` | RA | `family_roundtrip.py` (withheld families) |
| P12 | a repeated (median) point fit refuses `covariance()` and `contrast()`; a repeated longitudinal fit applies the matrix rule | `covariance` docs | `family_roundtrip.py` |
| P13 | `keep_learners=True` changes no reported number; `n_jobs` changes no number | plan C2 | `path_agreement.py` |
| P14 | `fitted_learners` is a `FittedLearners` under `keep_learners=True`, else `None`, and survives a round trip | API | `path_agreement.py` |
| P15 | `CausalResult` is the protocol every fitted scalar result satisfies; `estimate()` returns one of `TMLEResult`, `LongitudinalResult`, `AdaptiveTMLEResult` | API; user-guide index `estimate(method) -> CausalResult` | `protocol_members.py` |
| P16 | "Every result has `fitted_learners`" | API | `protocol_members.py` |
| P17 | `isinstance(result, CausalResult)` never raises (members read on every result cannot raise) | `CausalResult` doc | `protocol_members.py` |
| P18 | a result is a read-only mapping from each row name to its `ParameterEstimate` | RA | `point_surface.py` |
| P19 | `.estimate` and `psi()` raise `ValueError` naming the rows when there are several | `CausalResult` doc | `point_surface.py` |
| P20 | `ratio(kind="rr")` builds the interval on the log scale, p-value tests 1; refuses non-positive levels (`ValueError`) and `kind="or"` on a non-binary outcome (`CapabilityError`) | `TMLEResult.ratio` doc | `point_surface.py` |
| P21 | `ratio` names the registered alias (`rr`) for arm vs reference and matches the `RiskRatio`/`OddsRatio` estimand | `ratio` doc | `point_surface.py` |
| P22 | `contrast(function, names)` is delta-method inference for a smooth scalar function | `CausalResult.contrast` doc | `point_surface.py` |
| P23 | `to_frame()` returns the input backend's frame (pandas, polars, Arrow) | `CausalResult.to_frame` doc; data-design | `point_surface.py` |
| P24 | the same data through polars, Arrow or pandas give the same numbers and summary under a fixed seed | plan C2 | `point_surface.py` |

## Saving and loading

| id | promise | source | check |
| --- | --- | --- | --- |
| P25 | `save` then `load` keeps every estimate, the method and the models; a loaded result can refit and rerun checks | RA "Save and load a result" | `family_roundtrip.py`; T: `test_serialization.py` |
| P26 | a different writer version warns `VersionMismatchWarning` and loads as saved; same version loads silently; a header-less artifact warns "no version" | RA, `_saved_version` doc, CL | `family_roundtrip.py` (same version); T: `test_serialization.py` routes |
| P27 | a damaged stream end, trailing data, a non-result payload, and a missing module are refused with named errors; a failed save keeps the earlier file | `serialize` doc | T: `test_serialization.py` |
| P28 | no migration code anywhere: every loader of a saved result goes through `warn_on_version_mismatch` | CL | grep of `pickle.load`, `joblib.load` in `src/` |
| P29 | `Replayability` says what a loaded result can redo; each row names its missing slot | RA "What a loaded result can redo" | `point_surface.py`; T: `test_capability_row_sweep.py` |

## Provenance, warnings and refusals

| id | promise | source | check |
| --- | --- | --- | --- |
| P30 | no global state changes: NumPy's global RNG, warning filters, open figures | plan C7 | `family_roundtrip.py`, `global_rng*.py` |
| P31 | "Every warning in the package is raised through `warn`" and recorded; a fit decorated with `records_fit` attaches `fit_warnings`; the summary prints each as a note | `_warnings` doc | `fit_warnings.py`; T: `test_fit_warnings.py` |
| P32 | a warning restated by the summary prints once | `_warnings` doc | `fit_warnings.py` |
| P33 | every `CleverlyError` carries a `Refusal` with a reason code; non-declaration codes name an alternative; implementation gaps name a roadmap item | `_refusal` doc | T: `test_refusal_codes.py`; X145 fuzzer for coverage |
| P34 | `Provenance.data_fingerprint`: "Equal fingerprints mean equal inputs"; `package_versions`: "Versions of the learner libraries used" | `Provenance` doc | `provenance_fingerprint.py` |
| P35 | save writes the result once, streaming, never holding a second uncompressed copy | `serialize` doc | `save_size.py`, `load_peak.py` (exploratory); verdict cells after X145 |
| P36 | `result.config.support_key` is kept with every label through `save()` and `load()` | RO "Where the label appears" | findings review |
| P37 | a fixed `random_state` repeats bit for bit | plan C2 | `repeatability_state.py` |
| P38 | `repeat_spread()` is a diagnostic and the reported SE includes it; `se_without_displacement` holds per-coefficient SEs on a repeated projection fit, empty otherwise | `TMLEResult` docs | `repeatability_state.py` |

