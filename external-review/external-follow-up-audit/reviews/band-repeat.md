# Independent review of the X149-F1 band replay

Pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. I reviewed the saved run and the pinned code. No local execution or coverage study.

**Verdict.** X149-F1 stays fixed. There is a new, confirmed inconsistency in a documented submodule helper. I would record it as S3 seam / RESULT if the report includes direct use of helpers named in the technical reference. Otherwise keep it as a regression-table observation. The replay does not establish undercoverage, a defective fitted band or a supported repeated point-treatment route.

## What the replay proves

[Saved results](../runs/evidence/bands-only.jsonl), lines 2–11, from [primary_data.py](../probes/R/primary_data.py), lines 222–249. With 60 clusters of 40 rows, absent codes, 30 codes and 2,400 codes each raise `CapabilityError` on both paths. The correct codes give 2.2841219753813253 from the fit and the direct single-family call, versus 2.201462496962051 from two identical copies with the same seed. Both exceed the 1.959963984540054 floor. The last deliberately wrong row-draw control also uses reported standard errors, so it changes two things relative to the single-family call. It cannot attribute that full difference to clustering alone.

The archived [X149-F1](../../library-audit-2026-12-06/findings/X149-F1.md) concerns absent or incompatible cluster codes. Both paths now check them at `src/cleverly/inference/multiplier.py:295–319,951,1686`. X149-F2 covers level and draw counts, F3 replicate-weight documentation, F4 small helper input and wording issues. X151-F5 and F18 concern sparse-arm calibration. None reports this split between standardizations. X150-F3 concerns when a repeated point fit refuses a band.

## Why the critical values differ

The intended identity is explicit in `tests/unit/test_inference.py:1092–1102`, which compares a duplicated family with the direct band. `tests/unit/test_arm_leverage.py:1208–1229` separately requires the critical value to survive a leverage correction. The two tests do not cross these conditions.

- `inference/influence.py:3088–3098` multiplies variance by a factor m, leaving the influence curve unchanged. In `inference/multiplier.py:937,1295–1315` the direct call divides the reported SE by √m before forming the maximum. The helper's own rule says “the critical value is the uncorrected fit's”. Endpoints use the reported SE at lines 1551–1554.
- With no replicate weights, `median_bands` uses `_band_std_error(estimate)` at line 1693. This keeps √m in the denominator of each draw's statistic. It uses the same seed for each split at line 1699 and takes their median at line 1703. Replicate weights take a different branch at lines 1660–1685.
- For fixed numerator magnitudes U and raw SE s, the direct draw is max_j U_j/s_j and the repeated draw is max_j U_j/(s_j √m_j). With factors at least one the latter cannot increase, and neither the empirical quantile nor its floor reverses that ordering. Duplicating a draw gives median(c,c) = c. The gap therefore arises before the median. It cannot be explained by random draw variation. This is an algebraic check of the library's own rules, with no inference about population coverage.

**Exposure.** [Technical reference, The band scale](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#the-band-scale), lines 1381–1386, discusses a “direct call” to both functions. `median_bands` is in the multiplier module's `__all__` at line 376. The [Python API](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/api/index.md) lines 7–9 defines the supported public API by its object index, which lists `simultaneous_bands` only at `docs/api/object-index.rst:349–355`. The replay duplicates a single fit. Ordinary repeated point fits skip or refuse the band. The projection exception skips arm leverage, and the learned-rule path uses a single band (`estimators/tmle.py:4879–4896,4911–4928,5131–5167`). The engine applies arm leverage to the combined estimates after aggregation. The documented repeated longitudinal case has no point-arm correction. Keep any finding confined to the direct helper.

**Suggested fix.** Use the same critical-value SE rule on non-replicate draws as in the direct call, then cross the two existing tests with a leverage-corrected clustered family.

## Distinct support-label check

The same direct helper can also carry pointwise support onto a repeated t band. This is independent of the numerical mismatch. `inference/multiplier.py:1704–1716` calls `combine_support` on the estimates, which preserves matching records (`_support.py:253–260,291–296`). The fitted longitudinal engine reclassifies its band at `longitudinal/estimator.py:11009–11021`. The repeated t rule in `_support.py:4805–4815` makes it experimental. The [t reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#the-t-reference) at lines 1488–1492 and `docs/technical-reference/method-evidence/band-t-reference.md:278` explicitly require that label on every repeated fit. The same engine safeguard applies in `longitudinal/structural.py:2736–2748`. Narrowed study bands receive an additional experimental label at `study.py:4430–4440`.

[Fixed diagnostic](band-repeat.py), for the GCP coordinator from the pinned library root with the sibling plans checkout:

```bash
PYTHONPATH="$PWD:$PWD/src" .venv/bin/python -B ../efa-plans/external-review/external-follow-up-audit/reviews/band-repeat.py
```

The first check removes only the variance factor and expects equality to return. The second uses actual G44 repeated splits from the fixture in `tests/unit/test_longitudinal_repeats.py:1275–1285`. Compare the engine and the helper at identical settings. Both should report experimental with identical endpoints. The code predicts a supported label on the standalone helper when all G44 members are supported. The original saved run prints no support labels and cannot establish this separate observation. Check the new output before assigning it a finding. A standalone helper could default to unclassified until the engine establishes band support, as the single-family helper does.
