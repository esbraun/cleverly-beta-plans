# H2 post-fit final results

**Accept the final ledger.** Of 544 planned keys, 124 were measured. Only 13 numeric L0 operations support size slopes. The strongest timing signal outside the existing assessment finding is covariate balance. At 10,000 rows and 100 columns it took about twice as long as the paired CatBoost fit in all four repeats. Its larger sizes remain unmeasured.

## Evidence and coverage

I reviewed [deposit 1599b1eaf28](runs/H-final/scale-routes-hfinal-final-a.jsonl) at full commit `1599b1eaf28534327e7d856f21f4b282160e391a` against the [reader contract](briefs/H-post-final.md), [controls](reviews/H-post-final-controls.md) and [disposition review](H-post-disposition-review.md). The [reader environment](runs/wave-scale-routes-hfinal-final-a.txt) records plans `4be041379c16faae41df02788242d03fdb5db824`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, eight CPUs, Debian 12, Python 3.13.18 and matplotlib 3.11.2. The [timer](runs/H-final/scale-routes-hfinal-final-a.time) gives 4.51 s for the reader, exit zero matching [status](runs/H-final/scale-routes-hfinal-final-a.status), with empty stderr. The coordinator verified both receipts. This review used stored records without rerunning the probes or regressions.

The two-line prelude reports final mode and passed controls. Five [smoke records](runs/H-final/scale-routes-hfinal-final-a.jsonl#L3-L7), including the expected raw categorical refusal, sit outside the product. Lines 8–551 give the 544 keys, followed by 120 numeric axis rows, eight grouped summaries and the [footer](runs/H-final/scale-routes-hfinal-final-a.jsonl#L680). Both metadata file hashes match the review. Both approved orders are complete, with two decisions on [quote a3](reviews/H-post-price-a.md) and 56 on [quote b17](reviews/H-post-price-b.md).

| Learner | Measured | Budget deferred | Forecast hold | Blocked | Pending |
|---|---:|---:|---:|---:|---:|
| L0, five columns | 88 | 68 | 0 | 116 | 0 |
| L1, full-width CatBoost | 36 | 63 | 4 | 169 | 0 |
| Total | 124 | 131 | 4 | 285 | 0 |

No attempted product key ended in failure, timeout, refusal or guard. All 420 exceptions are unmeasured. Budget deferrals reflect the two reserved orders, and blocked keys lack a required predecessor. The four [L1 refutation holds](H-post-disposition-review.md#four-immediate-holds) use actual P clocks with the recorded host. Both encodings project above 3,300 s at 30,000 × 100 and 100,000 × 20. Neither reached the memory gate. These are admission scenarios only.

## What the numeric axes support

The [reader](probes/H2/post_routes.py#L194-L224) fits log outcome on log size with an intercept within an uninterrupted comparable segment. Each reported slope below uses **three points**. The n axis uses 10k, 30k and 100k rows at p = 100. The p axis uses 20, 100 and 300 columns at n = 100k. Both use the same 100k × 100 cell. All 13 series stop before 300k and 1M rows or 1,000 columns. No L1 or grouped slope is available.

Time is the warm median operation residual after removing the recorded learner interval union. These 13 operations had no supplied learner calls. RSS is the largest sampled operation increment across the cold and three warm repeats. Dashes indicate a withheld fit because a measured rise was zero.

| Numeric L0 operation | Time n | Time p | RSS n | RSS p |
|---|---:|---:|---:|---:|
| [Support](runs/H-final/scale-routes-hfinal-final-a.jsonl#L560-L561) | .9258 | .0045 | — | — |
| Influence | .8668 | .0007 | — | — |
| Score equations | .1914 | .0016 | — | — |
| E-value | .2607 | .0141 | — | — |
| Sensitivity elements | .3971 | .0037 | — | — |
| Contour | .2626 | .0019 | — | — |
| [Binary marginal bounds](runs/H-final/scale-routes-hfinal-final-a.jsonl#L580-L581) | .8139 | −.0008 | — | −.0005 |
| Forest plot | .0773 | .0031 | −.0519 | .0003 |
| Overlap plot | .0431 | .0139 | −.0244 | .0014 |
| Influence plot | .0711 | .0012 | −.0437 | −.0169 |
| Repeats plot | .0456 | .0016 | −.0444 | −.0003 |
| Survival curve plot | .0450 | .0013 | .0157 | −.0158 |
| [Survival weights plot](runs/H-final/scale-routes-hfinal-final-a.jsonl#L610-L611) | .0644 | .0002 | .0464 | .0007 |

All 26 time slopes and 13 RSS slopes are local descriptions. Support rose from 6.38 to 53.72 ms and influence from 1.74 to 12.76 ms across the n axis. These are compatible with row reductions in the [algorithm review](H-post-theory.md). Binary marginal bounds returned three rows using analytic endpoints. They do not price continuous-outcome regressions. E-value timing includes obtaining the inputs to the scalar transformation. Fixed rendering costs can dominate a small range. Small negative RSS slopes do not imply that increasing size saves memory. Preserve zero rises, which can reflect allocator reuse or sampling. No extrapolation, asymptotic claim or general performance clearance follows.

The remaining 47 numeric series reach only P. The footer lists 46 measured keys with unresolved internal work across both kinds, including calibration eligibility, redraws, numerical solves and inner targeting. An empty price-review list cannot resolve those paths. Keep these fresh calls separate from earlier [after-assessment measurements](H2.md).

## Grouped reach and default refutations

The [L0](runs/H-final/scale-routes-hfinal-final-a.jsonl#L612-L615) and [L1](runs/H-final/scale-routes-hfinal-final-a.jsonl#L676-L679) grouped summaries use encoded width. Both levels reach 10k × 148 for assessment and diagnostics. L0 sensitivity and refutation reach 30k × 148. L1 refutation reaches 10k × 148. L1 sensitivity has two nondominated points, **30k × 148 and 100k × 68**, with warm operation walls .0501 and .1369 s. Combining their maxima would invent a 100k × 148 result. Both joint sizes are blocked in every grouped series.

The [R1](H-post-R1-results.md) warm numeric and grouped default refutations took 592.893 and 612.344 s after separate previews. Each successful default call used three ordered 20-draw blocks, 60 full refits and 240 model fits within 160–240 planned. Only model fits can be assigned to the blocks. The [L0 grouped extension](H-post-run-b-results.md#grouped-results) took 9.684 s warm at 30k. Neither elapsed time nor finite draws establish statistical validity. The reader shows no greater-than-twofold planning miss, prediction-only alert or recorded warning category. Nuisance report members did carry warning status, and deferred members earn no measured cost.

## Signals for findings review

The [scale protocol](../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method) compares each operation with its own fit, dividing by actual full refits first. Across the product, **84 repeat ratios exceeded one on 34 keys**. Seventeen keys exceeded one by warm median. All 17 are at P. See the [pilot comparisons](H-post-pilot-results.md), [R1 exception](H-post-R1-results.md) and [11 additional cold plot crossings](H-post-run-b-results.md#numeric-results).

- **Balance merits separate scale review.** [L1 balance](runs/H-final/scale-routes-hfinal-final-a.jsonl#L51) took 18.971 s warm versus 9.664 s to fit, median paired ratio 1.965. [Plot from the fit](runs/H-final/scale-routes-hfinal-final-a.jsonl#L64) took 19.178 versus 9.596 s, ratio 1.9995. Both used zero supplied learner calls. L0 ratios were 320.3 and 320.5. The [plot obtains the table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_weights.py#L607-L613), so the costs overlap. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md#L299-L315) explains redraws and table reuse. The comparison meets the audit threshold. Actual eligible family, selected draws, cap breach, undocumented cost and excessive growth remain unproven.
- **Assessment reinforces H2-001.** L0 warm assessment took .367 s numeric and .370 s grouped, paired ratios 6.231 and 4.596. Numeric diagnostics and nuisance models alone took .342 and .341 s. The overlapping calls support the existing finding. L1 simulated confounding and grouped refutation each exceeded parity in only one repeat, at 1.0062 and 1.0256. Both warm medians were below one.
- **Memory needs direct attribution.** Of 91 rises above eight design units, 35 occurred during fits and 56 during post-fit calls. The largest operation rise was 230,596,608 bytes, 28.825 units, on cold L1 balance plotting. The largest whole-cell peak was 1,168,367,616 bytes on the L0 survival curve plot at 100k × 300. Retained fits, transient learner or graphics buffers and sampled peaks prevent counting simultaneous copies. Requested thread limits do not establish enforcement.

## All 17 warm median crossings under §7

Each link opens the raw timing record. Each key used 10,000 rows and 100 raw columns. Grouped inputs encoded to 148. Fit and operation columns are warm medians in seconds. The last numeric column is the median of within-repeat ratios. Every row crossed in all three warm repeats and every cold repeat except missingness. None made an additional supplied learner call. Keep every threshold crossing visible even where the likely explanation is fixed rendering or expected repeated work.

| Raw record | Fit | Operation | Ratio | Recommended treatment |
|---|---:|---:|---:|---|
| [L0 assessment](runs/H-post/assess-num-L0-10000-100.jsonl) | .05895 | .36725 | 6.231 | Reinforces H2-001 on a fresh fit. |
| [L0 grouped assessment](runs/H-post/assess-cat-L0-10000-100.jsonl) | .08052 | .37004 | 4.596 | Same finding, second encoding. |
| [L0 diagnostics](runs/H-post/diagnostics-num-L0-10000-100.jsonl) | .05912 | .34229 | 5.790 | Keep with H2-001 as the diagnostic battery inside assessment. |
| [L0 grouped diagnostics](runs/H-post/diagnostics-cat-L0-10000-100.jsonl) | .07825 | .34357 | 4.397 | Same battery and encoding comparison. |
| [L0 nuisance models](runs/H-post/nuisance_models-num-L0-10000-100.jsonl) | .05993 | .34097 | 5.690 | Standalone component supports the calibration attribution. Exact work and redraw family remain unknown. |
| [L0 calibration plot](runs/H-post/plot_calibration-num-L0-10000-100.jsonl) | .05988 | .41070 | 6.859 | Include as another entry point to nuisance work. The plot also renders. |
| [L0 balance](runs/H-post/balance-num-L0-10000-100.jsonl) | .05922 | 18.95268 | 320.307 | Separate balance comparison, including the cheap-fit denominator. |
| [L1 balance](runs/H-post/balance-num-L1-10000-100.jsonl) | 9.66408 | 18.97064 | 1.965 | Same balance finding, strongest realistic learner evidence. |
| [L0 balance plot](runs/H-post/plot_balance-num-L0-10000-100.jsonl) | .06028 | 19.32037 | 320.525 | Same balance work when starting from a fit. No isolated draw price. |
| [L1 balance plot](runs/H-post/plot_balance-num-L1-10000-100.jsonl) | 9.59616 | 19.17840 | 1.99953 | Same balance work with CatBoost. Reusing a prepared table was untested. |
| [L0 truncation curve](runs/H-post/truncation_curve-num-L0-10000-100.jsonl) | .05914 | .10810 | 1.823 | Separate replay cost signal. Eight rows returned. Targeting pass counts unknown. |
| [L0 missingness](runs/H-post/missingness-num-L0-10000-100.jsonl) | .08267 | .10834 | 1.311 | Tilt analysis returned 11 rows. Cold ratio .519. Retain warm excess with the tipping comparison. |
| [L0 tipping gamma](runs/H-post/tipping_gamma-num-L0-10000-100.jsonl) | .08488 | .46794 | 5.509 | Same tilt family with additional search. No crossing is valid. Exact probe and refinement counts unknown. |
| [L0 overlap plot](runs/H-post/plot_overlap-num-L0-10000-100.jsonl) | .05982 | .10839 | 1.805 | Rendering comparison. Warm ratio falls below one at all four larger measured coordinates. |
| [L0 influence plot](runs/H-post/plot_influence-num-L0-10000-100.jsonl) | .06091 | .06729 | 1.092 | Rendering comparison. About 6 ms difference and no larger warm crossing. |
| [L0 sensitivity plot](runs/H-post/plot_sensitivity-num-L0-10000-100.jsonl) | .06086 | .16268 | 2.673 | Two axes drawn. Truncation preparation excluded. Selected grid and intervals unresolved. |
| [L0 confounding plot](runs/H-post/plot_confounding-num-L0-10000-100.jsonl) | .06015 | .08574 | 1.425 | One axis drawn. E-value preparation excluded. Optional limit curve unknown. |

The [calibration plot calls nuisance_models](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_diagnostics.py#L226-L235). Keep its total as overlapping evidence. Distinguish [truncation](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/positivity.py#L1551) from the [missing-outcome search](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/missingness.py#L1717-L1769). Both have algorithmic reasons to repeat work despite zero full refits. Report their comparisons separately from calibration and balance. The four remaining plots share the [Agg draw protocol](probes/H2/post.py#L72-L102). Group their small-fit crossings for reporting without assigning one implementation cause. The two prepared plots cannot inherit timing claims from the preparation methods. None of these exceptions warrants removing a crossing or inferring a growth defect from P alone.
