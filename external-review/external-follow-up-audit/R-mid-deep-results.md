# R-mid deep #50 · X167-F1

**No new finding in this pilot.** The historical joint guard miss did not recur. Both low budgets refused before training, the 4 GiB call fitted, and the tiny network returned identical estimates and variance fields across job counts. Parallel memory remains substantial. The probe cannot clear larger cells or establish a scaling law.

## Evidence and controls

Static review of plans deposit `f88fb170766` against the [brief](briefs/R-res-mid.md) and [X167-F1](../library-audit-2026-12-06/findings/X167-F1.md). From the audit directory the declared command was `bash briefs/short.sh rmid-deep-a 251857bbd2d5599d0267abddac1e5afbc23a1aac all`. Library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, cleverly 0.2.11. The [dispatcher](probes/R/res_mid.sh#L80-L86) checks the historical scripts and specifications at `a1ec91c863147bcce9f325903dde37f98fe37710` and harness at `1ca15c3b195c08bf4dbd2c10f4dee542cc291330`.

The [environment](runs/wave-rmid-deep-a.txt) shows Debian 12 x86_64, eight CPUs, 31 GiB, no swap, six thread limits at one. The header precedes torch installation. The [post-install check](runs/R-res-mid/check-rmid-deep-a.jsonl) records Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, psutil 7.2.2, polars 2.1.0, matplotlib 3.11.2, joblib 1.6.0, threadpoolctl 3.8.0 and torch 2.16.0+cpu. CatBoost absent. Four distinct children (2332–2335 under 2266) passed the unfitted learner check with matching interpreter and CPU torch, torch and reported native pools at one. This checks setup only. The planted nine-design allocation registered 8.987548828125 float64 designs above baseline, exceeding eight, and three Newton entries were detected.

| Packet | Wall s / cap s | GNU max RSS KiB |
|---|---:|---:|
| [check](runs/R-res-mid/check-rmid-deep-a.jsonl) | 17.26 / 90 | 586064 |
| [guard](runs/R-res-mid/guard.jsonl) | 5.77 / 180 | 283708 |
| [admit](runs/R-res-mid/admit.jsonl) | 16.24 / 150 | 758168 |
| [trace](runs/R-res-mid/trace.jsonl) | 22.32 / 210 | 804320 |
| [deep1](runs/R-res-mid/deep1.jsonl) | 20.04 / 180 | 781056 |
| [deep4](runs/R-res-mid/deep4.jsonl) | 22.15 / 180 | 754280 |

The coordinator verified transfers, zero statuses, finish markers and empty stderr. No resource stop under the 24 GiB entry requirement, 16 GiB process address limit, 20 GiB tree RSS cutoff and 3 GiB host floor. The [driver](probes/R/res_mid.py) sampled the process tree about every 50 ms. Samplers remained live. RSS can double count shared pages, PSS apportions them, and each sampled maximum may miss transients. GNU max RSS cannot substitute for the tree sum.

## Guard and batch trace

At n=2,000 the original p07 used the shipped 65.7 MiB prediction even for joint fits, admitting both 200 and 500 MiB. Here the four calls shared a process. In order, joint 200 MiB, joint 500 MiB, shipped GLM 1 MiB and joint 1 MiB all raised `LongitudinalMemoryError` naming LTMLE and the budget, with no panel fit entry. Each joint prediction was 607,979,843 bytes (579.8 MiB), versus 68,886,518 (65.7 MiB) shipped. Only the shipped GLM message flags extrapolation for this censored 410-column setup. The technical reference (longitudinal TMLE, lines 4393–4400) gives eligible joint fits their own calibration range. These are refusal witnesses only.

The fresh 4 GiB joint variant kept the same prediction, made ten panel fits and returned three estimates. RSS started at 280,092,672 bytes and peaked at 776,364,032 with PSS 773,132,288. The p07 meter reported 473 MiB added, below prediction. A single larger-budget observation cannot establish an erroneous refusal at 500 MiB.

At n=5,000 p06 predicted 659,500,247 bytes. Pre-fit RSS was 283,144,192 bytes and sampled fit RSS/PSS reached 823,623,680 / 820,311,040. The nested 10 ms trace read 0.54 GB above start, including 0.52 GB for all joint folds. Panel tokens and token scaling added 0.02 and 0.13 GB at their own boundaries versus the historical 0.61 and 0.53. The [updated hooks](probes/R/res_mid_fixed.py) show 0.07–0.08 GB for batch construction and 0.01–0.15 GB for training including epoch evaluation. These nested rises cannot be summed. The removed tensor hook measured a different operation (+1.34 GB historically). All ten folds kept training batches at most 64 and evaluation batches at most 512 with torch at one. Across 570 training and 100 evaluation entries the largest entry RSS readings were 689,414,144 and 710,881,280 bytes respectively. They sample boundaries only. Both archived scripts suppress warnings internally, limiting interpretation of zero captured warnings.

## Matched cold fits

The [route](probes/R/res_mid_routes.py) uses the historical n=3,000, p=100, seed 0 tiny TDTransformer, five nodes, always and never, ten folds, one epoch, width 8, two heads, one layer and feed-forward width 16. Only jobs changed. No explicit budget. The archived route lacks a plan callable, so its plan marker gives no prediction. Internal learner time is unmeasured.

| Bytes except where indicated | One job | Four jobs |
|---|---:|---:|
| Data phase peak RSS including truth setup | 621,162,496 | 562,868,224 |
| RSS after data and again before fit | 285,986,816 | 286,613,504 |
| Fit tree RSS peak | 799,801,344 | 3,039,453,184 |
| Fit RSS added above either baseline | 513,814,528 | 2,752,839,680 |
| Fit tree PSS peak | 796,769,280 | 2,419,496,960 |
| Maximum descendants during fit | 0 | 6 |
| Parent RSS on entering report | 629,239,808 | 324,370,432 |
| Cold fit seconds | 12.222 | 13.910 |

Both RSS rises exceed eight historical designs of 9,864,000 bytes each. They include runtime and worker overhead and cannot establish a count of tensor copies. Even absolute PSS peaks fall below the historical 1.22 and 5.33 GB above-input readings, though there is no paired PSS baseline here. The four-job parent alone misses most of the cost.

| Key | Estimate in both | Variance field in both |
|---|---:|---:|
| always | 0.5005801555891232 | 0.038601158146285834 |
| never | 0.35610496232608846 | 0.03847402434858252 |
| never vs always | −0.1444751932630347 | 0.07707690890294153 |

Both three-row reports matched at full printed precision. Both fits emitted the same two `PositivityWarning` records. Cumulative mechanism truncation at t=5 affected 37.0% for always and 51.5% for never. All three parameters took `truncated_cumulative_plugin` status, withholding inferential standard errors, intervals and p-values. The finite variance fields support a numerical comparison only. There were no further captured warnings on these variants.

The pilot leaves n=30,000, the 100,000-unit R0 allowance, wider networks, warm timing and growth untested.
