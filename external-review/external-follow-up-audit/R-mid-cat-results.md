# R-mid cat #51 · X163-F9 and X163-F10

**Flag the longitudinal guide for correction.** The default learner example remains unpriced and silent at entry. The linked runtime guide correctly discloses why. The reduced CatBoost fits agree numerically and show substantial worker memory. Neither the historical five-hour timeout nor the R1 memory test was repeated.

## Reproduction and controls

Static review of deposit `868402a4191` against the [brief](briefs/R-res-mid.md). From the audit directory the declared command was `bash briefs/short.sh rmid-cat-a 251857bbd2d5599d0267abddac1e5afbc23a1aac all`. The [dispatcher](probes/R/res_mid.sh) checks that the X163 and X137 routes share blob `f6b44cc1702cf5fffd302b308c2b55ce7a024634`. The [route driver](probes/R/res_mid_routes.py) uses the archived harness at `1ca15c3b195c08bf4dbd2c10f4dee542cc291330`, seed 0, integer codes, 100 baseline covariates, five nodes, censoring, ten folds and one end-of-study contrast of always versus never.

The [environment](runs/wave-rmid-cat-a.txt) pins library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` (cleverly 0.2.11), Debian 12 x86_64, eight CPUs, 31 GiB, no swap, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, psutil 7.2.2, polars 2.1.0, matplotlib 3.11.2 and CatBoost 1.2.10. All six environment thread limits were one.

The [preflight](runs/R-res-mid/check-rmid-cat-a.jsonl) recovered 9.015625 planted designs and three Newton entries. Parent 2196 sent unfitted learners to four distinct children 2257–2260. Interpreter, imports and class checks passed, with requested CatBoost threads and all reported OpenBLAS and OpenMP pools at one. This checks configuration and serialization only. Six sampled descendants include helpers. The coordinator verified the environment and five command packets. All five commands finished with zero status and empty stderr, with live samplers and no stop under the 24 GiB start requirement, 16 GiB process address cap, 20 GiB tree RSS cutoff and 3 GiB host floor.

| Command | Wall s / cap s | GNU max RSS KiB |
|---|---:|---:|
| check | 13.48 / 90 | 457364 |
| [default](runs/R-res-mid/default.jsonl) | 9.31 / 90 | 768376 |
| [cheap](runs/R-res-mid/cheap.jsonl) | 8.92 / 90 | 768156 |
| [cat1](runs/R-res-mid/cat1.jsonl) | 168.37 / 600 | 610452 |
| [cat4](runs/R-res-mid/cat4.jsonl) | 67.23 / 600 | 610204 |

## X163-F10 · default cost disclosure

The [original finding](../library-audit-2026-12-06/findings/X163-F10.md) recorded a censored five-hour fit at n=100,000. At the same size and one job, the default harness gives all four learner roles `None`, consistent with the route's defaults. Only the learner set changed for L0. Each preview recorded 200 fits, `exact=false`, `default_core_hours=null`, empty thread, search, serial and walk lists and a null structured peak. The notes gave a 1,265,829,786-byte memory extrapolation and candidate counting limitations. They supplied no runtime estimate or cheaper alternative. The [recorder](probes/R/res_mid.py) counts one preview as `priced=1` even when hours are absent. It does not archive the unpriced member breakdown.

In **each** case setup, data, build, plan and fit recorded zero warnings. Both intentional stops occurred in the fit phase immediately before `_SequentialEstimator._fit_preflighted`, after the cost check opportunity and before training. Fit entry RSS equaled sampled fit peak at 533,680,128 bytes default and 531,582,976 L0. Data preparation peaked separately at 767,348,736 and 731,467,776 bytes. These stops cannot measure final memory, runtime or whether any wall threshold would be crossed.

At the library pin, `docs/user-guide/longitudinal-estimators.md` lines 26–31 promises a price for this example and an advance warning above an hour even on every core. Its link to `docs/user-guide/run-time-and-memory.md` lines 79–84 leads to the opposite guidance. The latter accurately describes the failed holdout and recommends timing a representative fit. In `src/cleverly/learners/_cost.py` line 618 the model table is empty. In `src/cleverly/_cost_check.py` lines 378–384 this disables default learner pricing in the absence of separate serial work. The fit is decorated before the sentinel in `src/cleverly/longitudinal/estimator.py` lines 7694 and 7847–7849. Treat the contradictory promise as a documentation issue. Preserve the historical cost example and name the current limits and budgeting advice. The original warning expectation remains unmet. No claim about SDR or a fresh five-hour failure follows.

## X163-F9 · reduced cold jobs comparison

The [original finding](../library-audit-2026-12-06/findings/X163-F9.md) used n=100,000, 500 iterations, four CatBoost threads serially and one per parallel job. Here n=2,000, depth six, 50 iterations and one requested CatBoost thread were fixed. Only jobs changed. Both previews listed 200 fits with `exact=false`. Both fits completed 200 learner fits within 600 timed calls, with identical largest training size of 257,145 cells. The interval union avoids double counting concurrent calls.

| Measurement, bytes except where indicated | One job | Four jobs |
|---|---:|---:|
| Distinct learner processes | 1 | 4 |
| Peak descendants / OS threads at fit | 0 / 20 | 6 / 65 |
| Fit wall s / learner interval union s | 160.578 / 159.961 | 58.875 / 51.481 |
| Data phase peak RSS including truth generation | 539,201,536 | 552,816,640 |
| RSS after data | 285,302,784 | 285,253,632 |
| RSS before fit | 347,152,384 | 345,018,368 |
| Fit tree RSS peak | 482,213,888 | 2,171,510,784 |
| RSS above data | 196,911,104 | 1,886,257,152 |
| RSS above pre-fit | 135,061,504 | 1,826,492,416 |
| Fit tree PSS peak | 480,117,760 | 1,702,664,192 |
| Parent RSS at fit exit | 451,018,752 | 353,533,952 |
| Plan memory note | 35,104,627 | 1,535,151,484 |

Both pre-fit RSS increases exceed the predictions. The notes explicitly exclude custom learner memory and flag extrapolation. Both rises above data also exceed eight historical designs (2,496,000 bytes each, separate from the 2,106,132-byte frame). This includes learner and process overhead. The roughly 50 ms tree samples can miss short peaks, RSS repeats shared pages and PSS apportions them. There is no paired PSS baseline. GNU max RSS alone misses the worker sum. The OS thread peaks cannot establish effective learner concurrency. No duplicate allocation, calibrated guard failure or general speedup is established. The 3 GB above-input R0 line and the original warm R1 envelope remain untested.

Both fits returned only `ate_regimen[always vs never]`, estimate 0.21820832397310008 and variance field 0.018235087291995567. Both support reports had ten converged rows. Only the fit phase warned. Two matching `PositivityWarning` records describe 6.8% cumulative clipping at t=5 for always and `truncated_cumulative_plugin` for its mean and the contrast, withholding inferential standard errors, intervals and p-values. A matching `SparseInfluenceWarning` flags the unreported never mean (Kish 24, relative SD 0.204). Numerical agreement does not validate inference.
