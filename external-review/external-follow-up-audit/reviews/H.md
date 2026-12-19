# Independent review of H2-001

**Confirmed, S2 under section 7.** The first no-flag `assess()` on a fresh ordinary point ATE result took **2.62 times** the full L0 fit by warm medians. This is a scale finding for the combined assessment. The audit explicitly compares elapsed time for a check without refits against the fit it describes.

I ran the following once in a fresh process against `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` on 2026-12-19. The [output](H.jsonl) contains four seeded runs with the same ATE and four learner fits each. The host ran other work concurrently (Windows 11 Home, 10 physical cores, 16 logical, 31.7 GiB, Python 3.13.18, cleverly 0.2.11 editable, NumPy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, Matplotlib 3.11.2, psutil 7.2.2). The script sets OMP, OpenBLAS and MKL to one thread, uses seed 402, two folds and one job.

```powershell
../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/H1/point.py 100000 100
```

| Run | Study construction through estimate (s) | First assess (s) |
| --- | ---: | ---: |
| Cold | 14.771 | 20.173 |
| Warm 1 | 5.199 | 21.850 |
| Warm 2 | 8.334 | 21.630 |
| Warm 3 | 10.338 | 26.401 |
| Warm median | 8.334 | 21.850 |

**Attempts to refute.** Even the slowest warm fit beat the fastest warm assessment. The fit timer includes learner work, identification and study construction. It also includes RSS sampling, which stops before assessment. The reported peak covers the fit only. Both this run and the [original run](../runs/H1/L0-100000-100.jsonl) cross the threshold in every warm pair despite variation in absolute time. These timings do not establish the ratio on a dedicated machine, with heavier learners, or on a second call to the same result.

**Check for refits.** The battery combines validation, diagnostics and sensitivity. `src/cleverly/estimators/base.py:1361-1376` defaults both flags off. `src/cleverly/assessment.py:3977-3985,6587-6601` skips refits but includes validation. The point nuisance check (`assessment.py:4286-4333`, `validation/nuisance.py:1392-1420`) reads the saved scores. In `validation/_weight_calibration.py:1217-1234,1787,2081-2095`, the two arms each draw indicators from those scores and recompute grouped statistics. The [separate profile](../runs/H2/profile.txt) at 10k x 100 counted zero additional Q or g fits and 3.623 s in those redraws out of 5.170 s. The 100k timing probe counts learner fits before assessment, so it establishes the cost difference but cannot on its own locate the time or count subsequent fits.

**Known limits and prior work.** `docs/user-guide/assessment.md:139` says “fits no new model, so it is fast.” Lines 392-395 describe redraws. `docs/technical-reference/validation-methods.md:1005-1009` explicitly describes caching and prices the binary redraw component at about 2.2 s at 100k. That component estimate is distinct from a time budget for the combined call. The guide gives no indication at the call that the first check can exceed a light fit. The December 3 scaling review (`diagnostics.md:20`) listed default assessment as a clean pass. X177-F4 addressed standalone balance bands, X178-F2 guarded DR-TMLE refits, and X163-F6 a summary crash. None reported this cost comparison on ordinary point TMLE. Preserve the statistical reference when addressing cost.
