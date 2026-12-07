# X149 coverage

A verdict for every checklist item of the plan (sections 2 and 3, T14 inference) over the
surface of the `## X149` section of the symbol map. Pinned cleverly-tmle commit `7fec4e78`.
Probes are in [probes/](probes/); promise numbers refer to [promises.md](promises.md). Exact
checks hold to 1e-9 relative unless stated.

Findings review 1 (fresh reviewer, 2026-12-06) reran every repro, confirmed F1 (major), F2, F3
and F4, found no in-package caller that omits `cluster=` on clustered estimates, and listed the
gaps closed below (promises 46 to 51, probes p10 to p12, the read-only verdicts marked unprobed).

## C1. Promise inventory

pass: [promises.md](promises.md), 45 promises, each with its check. No tutorial is assigned to
X149 by the roster.

## C2. Correctness against the promise

| item | verdict | evidence |
| --- | --- | --- |
| iid, clustered and CV variance, covariance matrix (exact) | pass | p01 (30 of 30), p02 |
| range-logit, MOVER, skew-widened t, few-cluster t intervals of a fit (exact) | pass | p02 (39 of 39) |
| p-value inversion of the asymmetric intervals | pass | p02: p = 0.05 at the MOVER lower limit to 1e-6 |
| ratio, odds ratio, transformed and non-linear contrasts, `wald_test` (exact) | pass | p02; `Transform.log()` and `scale="ratio"` agree bit for bit; both agree with `ratio()` to 1e-11 |
| covariance rules and their six refusals | pass (read, unprobed) | code at `inference/results.py:111`; `tests/unit/test_inference.py::TestTheCovarianceRule` |
| multiplier critical value against theory (asymptotic, k stated: 0.06, three MC SE) | pass | p03: independent k = 1, 2, 5, 20 against Sidak for all three kinds; collinear columns give 1.96 |
| logit band and t-reference band (exact) | pass | p03 |
| clustered band | **X149-F1** (major), fixed in cleverly-tmle #1005 | p03: `simultaneous_bands()` without `cluster=` gives c = 1.92 against the fit's 2.34 |
| bootstrap SE, percentile, BCa (exact) | pass | p01 bca_interval, p04, p09 |
| bootstrap draw reproduced by hand from the documented seeding | pass | p04 |
| cluster bootstrap draws whole clusters with occurrence codes | pass (read, unprobed) | `_bootstrap_draw`; p04 cluster and iid draws differ |
| replicate linearized variance BRR, JK1, Fay; t on the design df; BRR refit (exact) | pass | p05 (13 of 13) |
| replicate bootstrap and JKn constants | pass (read, unprobed) | `inference/replicate.py`; T2 and T3 of `tests/unit/test_replicate_weights.py`; not re-derived here |
| cluster jackknife by hand refits; t on J - 2; no band | pass | p06 (9 of 9) |
| median rule over repeats (Chernozhukov et al. 2018, (3.14)) | pass | p09 (6 of 6) |
| policy-weighted, switched and boundary-node combination rules | pass (read, unprobed) | `policy.py`, `switched.py`, `node_variance.py`: max rule with floor, union interval on every scale incl. asymmetric (`influence.py` `_policy_union`, `_policy_grid`); the inner variances are the method rows' (X163, survival rows) |
| influence report columns and the sparse warning | pass | p08 (19 of 19); the Edgeworth term matches Hall's two-sided $q_2$ times 2 |
| invariances: relabelled cluster codes, singleton clusters | pass | p01 |
| few-cluster statuses, df and floors; constant arm cell; out of range; `interval_reference` | pass | p11, p10, p07 (findings review spot checks) |
| clusters counted by positive weight mass | pass for the df; docs nit for the variance (X149-F4) | p12 |
| replicate centring warning | pass on the silent side (converged fit); the firing side is pinned by T2b and T13 of `tests/unit/test_replicate_weights.py`, unprobed | p12 |
| invariance to row order | not applicable to the band and bootstrap: their draws are indexed by row, so a permutation changes them within Monte Carlo error by construction |
| path agreement: `n_jobs` 1 against 4 (bootstrap) | pass | p04 |
| path agreement: `keep_learners`, `max_memory_bytes` | not applicable: neither touches the inference helpers, which read stored curves; the estimator rows (X150, X163) check both |
| path agreement: `save()` and `load()` | pass | p09: intervals, p-values, bands, bootstrap draws, BCa limits, sup-t band |
| path agreement: study API against the direct class (bootstrap label) | pass | the study `ATE` fit reads the bootstrap `supported` as the user guide says; the direct `TMLE()` default reads it `experimental` because the default fit also reports P2 and P3 targets and the row licenses P1 only (by design of `SupportRow.licenses`; sent to X182 as a note, not a finding) |
| fixed `random_state` repeats bit for bit; global RNG untouched | pass | p03, p04 |
| nonzero witness for terms that vanish at the truth | pass | the cluster-total term $-N_j\hat\psi$ (p01 uses unequal clusters of a non-centred curve); MOVER with $r \ne 0$ (p01); skew term with $a \ne 0$ both signs (p01) |
| Monte Carlo smoke | not applicable: the plumbing's coverage claims rest on the registered studies of each fit; no alarm to raise from exact arithmetic |

## C3. Input edge cases

| item | verdict | evidence |
| --- | --- | --- |
| n = 1, one cluster, length mismatches | pass | p07: named `ValueError` |
| NaN and inf in a curve | pass (propagate to `nan`, interval `(nan, nan)`) and nit | p07; X149-F4 (`supplies_inference` stays `True`, and a band drops the member silently, on a hand-built NaN curve) |
| zero curve, zero SE | pass | p07: point interval, p-value `nan`, Kish and df `inf`, acceleration 0 |
| ratio of a zero or negative mean; OR at 1 | pass | p07: named refusals |
| alpha and df out of range in the helpers | pass | p07 (`wald_ci`, `make_estimate`, `TMLE(alpha_sig=)`) |
| band draws and level out of range | **X149-F2**, fixed in #1017 | p07 |
| NaN cluster codes | pass (not reachable from a fit: data validation encodes clusters first, X147) | p07 |
| the remaining C3 data inputs (dtypes, polars, categoricals) | not applicable: data ingestion is X147's; the helpers take arrays |

## C4. Errors and refusals

| item | verdict | evidence |
| --- | --- | --- |
| band refusals (t reference, second moment, constant arm, out of range, jackknife, known regime, policy-weighted, boundary node) | constant arm: pass (p11); the rest pass (read, unprobed) | `multiplier.py:1189` `_checked_items`; each raises `CapabilityError` with a `Refusal` |
| ratio, contrast, covariance, `wald_test` refusals | pass | p07: named `ValueError`/`KeyError` with the result's parameter list |
| raw library errors on likely inputs | **X149-F2**, **X149-F4**, fixed in #1017 | p07 |
| BCa on a point fit | pass | `TMLE` takes no `bootstrap_interval` (a `TypeError`); the method objects refuse it ([engine settings](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/scope-and-refusals.md#engine-settings-on-a-method-object)) |
| failed replicates | pass (read, unprobed) | `_run_draws`: dropped, counted, one warning; all failed raises |
| composition fuzzer output for this surface | pass | X145 fuzzer on main 90ae450c (n = 600, L0), cases point-bin-bin, point-bin-cont, point-cluster, point-weights, long-codes: 1,476 attempts under `simultaneous=True`, `n_bootstrap=20` and `repeats=2` (218 fit, 1,250 refused, 8 timeouts); no crash, no refusal after learner work, no `planned_fits`/`estimate` disagreement, every fitted `summary()`, `to_frame()` and `plot()` ran; clustered `simultaneous=True` TMLE fits all 9 estimands (the F1 refusal never fires inside a fit). The 8 timeouts are C-TMLE with `n_bootstrap=20` past 120 s at n = 600, X153's surface (already in observations.md). The earlier `repeats=2` late refusal no longer appears |

## C5. Support-label honesty

| item | verdict | evidence |
| --- | --- | --- |
| band label: non-default kind, scale or fewer than 10,000 draws read experimental | pass | p07 (`n_multiplier=10`) |
| bootstrap label | pass | p04 and the study-API check above |
| replicate labels | **X149-F3** (docs only; the label is right), fixed in #1017 | p05 |
| jackknife reads experimental | pass | p06 |
| X145 cross-check over this surface | pass | `harness crosscheck --fuzz` on the run above: 84 supported fits, nothing listed against a band or bootstrap label. p13: on T02.binary the band reads `supported` (the row licenses `band`) and the 20-draw bootstrap `experimental` (no `bootstrap` kind); a clustered default fit reads experimental for all three. Information only, for X182: 205 rows rest some interval kind (19 of them `band`, 2 `bootstrap`) on reporting-policy studies alone |

## C6. Scale

pass: [scale.md](scale.md) (X145 harness, 100k x 100, L0). The default band costs about 4.6 s
with no refit; a bootstrap refit costs 0.78 of a fit and `planned_fits` counts the refits
exactly; peak memory is at most 2.2 designs; 2,000 clusters add no visible cost. The band buffer
is sized in bytes, independent of the replicate count (`_block_size`).

## C7. API consistency

| item | verdict | evidence |
| --- | --- | --- |
| `BootstrapResult.summary`, `to_frame`, `interval` | pass | p09 |
| transformed contrast: `summary`, `to_frame`, `to_dict`, `repr` | pass | the default p-value under `log` is `nan` in the frame and raises on `.pvalue` with a message, as the user guide says |
| `alpha` naming across engines | note for X150 | `TMLE` and `LTMLE` call the significance level `alpha_sig` and use `alpha` for the R-style probability shrinkage; `TMLE(alpha=0.1)` is accepted and refused only inside targeting, after every nuisance fit |
| no global state changes | pass | p03 (NumPy RNG) |
