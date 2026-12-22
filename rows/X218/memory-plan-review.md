implement

Reviewed rows/X218/memory-plan.md Rev 1 at plans 4a65d0e551f1c4fd6594d914fade3faba371d035, unchanged at f931339c13957c32e5a43d1e2448b4f84cef501c. Library audit/x218 at dfc67c7f42a97c30f032f3f0f9575721a35815fc.

Blocker 0 · Major 0 · Minor 0 · Nit 1

| Claim | Verdict and evidence |
| --- | --- |
| Failure and attribution | No finding. The CI byte pair is supplied evidence. I did not reproduce Linux RSS on Windows. tests/unit/test_atmle_parallel.py:242–337,496–519 and git show -s --format=%B 4114296211c confirm fresh workers and the maximum of two bounds. Neither the failing pair nor historical peaks identify the winning phase. The missing term is independently justified. Linux remains the empirical gate. |
| Lifetime and dimensions | No finding. atmle.py:2156–2188,3003–3024,3060–3061,3089–3221,3613–3652,3653–3766,4309–4364 keep tasks, fits, raw copies and cross_fitted live. Each CV row appears in one outer and V−1 pair results. Each task partitions all rows except single-fold pooled, where every and held are distinct. Count both raw source columns even for controls only. The observed path adds q and both delta vectors. The measure is logical array bytes, independent of learner backing buffers. |
| Aliases and routes | No finding. CV pieces are copied into separate selection arrays. Pooled reuses every and cross_fitted, and never ships whole selections. Its _select creates separate row work (4242–4280). Count the pooled stack once. Do not charge pairs, out_of_fold or pooled references again. The term covers specified retained arrays only, excluding e.g. last CV pieces. atmle.py:3834–3949,3965–3978,3980–4100 distinguish dispatch, worker and working storage. Add once outside the fold maximum. |
| Guard and planner | No finding. atmle.py:3598–3636,3750–3772,4166 and atmle_result.py:1066–1112 support explicit seen propagation, unchanged serial comparison, frozen-model bypass and unchanged later check. Keep the 1.5 factor in route choice only. |
| Controls | No finding. Actual map widths and uneven folds witness omissions. Compare to a zero-retention budget with identical dimensions. Exercise both sides of the fold maximum by also setting a synthetic dominant peak_bytes. Boundary and ladder detect failure to use the term. Keep Linux checks intact. Call sites include test_atmle_streamed.py:1080 and test_atmle_parallel.py:128,356,379,391,515. |
| Scientific scope and learners | No finding. No change to estimation, interval, remainder, result class, support key or any downstream plot or assessment input. No new or inspected learner class. LinearRegression and LogisticRegression in test_atmle_parallel.py:28–56 serve as fixtures. No learner tracking, certification, study gate or learner advice. Integer-thread and near-tie qualifications remain. |
| Studies and docs | No finding. tests/studies/_atmle_laws.py:903–918 leaves Runtime at its methods.py default of one job. adaptive_tmle_trial.py:482–490 parallelizes replicates. Neither rerun trigger in method-benchmarking.md:673–689 applies. No moved statistic found. Searches for X218, 320 MiB and fold paths across docs and tests support adaptive-tmle.md:213–226 and planner prose. architecture-invariants.md:1016–1019 still holds. No open statistical question. |

## Findings

1. **Nit** — §8 mentions an existing X218 PR. The coordinator reports no library PR yet. Refer to the X218 branch and its eventual merge-ready PR.

## Arithmetic checks

Commands from the pinned library checkout. The first output gives base bytes for selections then paths in increasing worker order, followed by the supplied shortfall and corrected prediction.

```powershell
.venv/Scripts/python.exe -B -c "import numpy as np; import cleverly.estimators.atmle as a; w=np.zeros((1,20)); b=a.SelectionBudget((np.arange(400000),)*5,(None,)*5,((600,1200),)*5,a._lasso_bytes(1200,400000,20,1200,5)); print([[a._route_peak(b,(k,j),w,5) for j in (2,3,4)] for k in ('selections','fold paths')]); print(886095872-866300640,866300640+60000*75*8)"
# [[2284255232, 3170382848, 4056510464], [1003888640, 1420072960, 1836257280]]
# 19795232 902300640
.venv/Scripts/python.exe -B -c "print([500000*8*(15+6*c) for c in (10,13)]); print([[(x+r)*1.5<=3*1024**3 for x in (1420072960,1836257280)] for r in (300000000,372000000)])"
# [300000000, 372000000]
# [[True, True], [True, False]]
```

The last matrix checks three and four path workers at 3 GiB for complete then masked outcomes. Two selections still fit at 4 GiB and lose affordability at 3 GiB.

## Rev 2 remediation

| Finding | Disposition | Section changed | Reason |
| --- | --- | --- | --- |
| 1 (nit) | Adopted | §8 Order | X218 has a library branch but no open library PR. The plan now places PR creation after implementation review. |
