# H2 R1 results for default L1 refutation

**Accept the partial read. Do not advance R1x.** Both 10,000-row cells completed. Their whole-cell clocks put both first steps above the time limit for each encoding. All 14 extension keys remain pending in this snapshot. One grouped repeat crossed the paired cost threshold. The evidence does not establish a persistent excess or a new serious library defect.

I inspected the [fixed read](runs/H-final/scale-routes-hfinal-r1-a.jsonl) at `489e3a86d8d8fcbb6cc8278910cc13db6004125b` against the [terminal receipts](reviews/H-post-R1-receipts.md), [design](briefs/H-post-main-design.md), [reader contract](briefs/H-post-final.md), [controls](reviews/H-post-final-controls.md) and [scale protocol](../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method). This was a static review without new measurements, recomputation or private transfer checks.

## Scope and ledger

The [reader environment](runs/wave-scale-routes-hfinal-r1-a.txt) records plans `f2c30ed327c0958cebc8db998ab8377a2c6362b8`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, eight CPUs, Debian 12 and Python 3.13.18. The [timer](runs/H-final/scale-routes-hfinal-r1-a.time) records 1.04 s for the reader, exit zero, matching [status](runs/H-final/scale-routes-hfinal-r1-a.status) and empty stderr. The host and passing controls precede five separate smoke rows including the expected raw refusal, 544 keys, 120 numeric axes and eight categorical summaries. The [footer](runs/H-final/scale-routes-hfinal-r1-a.jsonl#L680) identifies only run-a, two decisions in the approved order under [quote 3](reviews/H-post-price-a.md), 34 measured and 238 pending per learner, no exception states and no slopes.

The 90 memory and 73 paired wall alerts count occurrences across the product. R1 contributes two cold fit rises and one operation ratio. Keep the [66 original pilots](H-post-pilot-results.md), including repeated balance excesses, in their own analysis. Empty warning counts describe recorded warning categories. They do not clear report-member warnings or measure advance notice.

## What was measured

The two point ATE fixtures use bounded continuous outcomes, 100 raw columns and either 100 numeric or 148 encoded columns after grouping. L1 uses two folds, one job, CatBoost with 500 depth-six iterations and eight requested threads. Each repeat fits afresh, calls [planned_refits then refute](probes/H2/post.py#L80-L83) with defaults, and retains seed 402. The first refutation may benefit from imports during preview. See the [numeric record](runs/H-post/refute-num-L1-10000-100.jsonl) and [grouped record](runs/H-post/refute-cat-L1-10000-100.jsonl) for individual stages and the reader rows below for all baselines, sampled peaks, increments, denominators and count checks.

| Seconds unless indicated | [Numeric](runs/H-final/scale-routes-hfinal-r1-a.jsonl#L45) | [Grouped](runs/H-final/scale-routes-hfinal-r1-a.jsonl#L75) |
|---|---:|---:|
| Whole cell including setup | 2436.736 | 2512.335 |
| Plan | 0.091 | 0.101 |
| Fit wall, cold / warm median | 10.718 / 10.039 | 10.551 / 10.201 |
| Preview wall, cold / warm median | 0.028 / 0.023 | 0.039 / 0.035 |
| Cold refutation wall / learner union / residual | 601.661 / 598.770 / 2.891 | 623.194 / 619.424 / 3.769 |
| Warm refutation wall / learner union / residual | 592.893 / 590.044 / 2.848 | 612.344 / 608.669 / 3.663 |
| Paired ratios, cold then repeats 1 through 3 | .935611, .976845, .976235, .989287 | .984438, .992887, **1.025621**, .974367 |
| Warm median paired ratio | .976845 | .992887 |
| Whole peak bytes | 524,980,224 | 548,007,936 |
| Largest refutation rise bytes | 27,869,184 | 47,124,480 |

Warm components are separate medians. The residual includes instrumentation and unwrapped work. Discarded interval traces preclude an independent reconstruction of the learner union.

**Count challenge.** Plans and previews used zero learner calls and zero refits. Each estimate used the four planned model fits in 12 wrapper calls. For all four repeats of each kind, the [serial loop](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/refute.py#L7056-L7078) and observed order agree. Placebo, random common cause and subset each returned 20 finite values with zero failures. Each of the 60 full refits had four model fits. The three 20-entry blocks contain 80, 80 and 80 model fits against 40 to 80, exactly 80 and 40 to 80. Each operation used 240 models against 160 to 240 and 720 wrapper calls. Per kind the four operations used 240 refits, 960 models and 2,880 calls. No count miss or prediction-only stage appears. Only the model fits can be assigned to tests. The [algorithm](H-post-theory.md#sensitivity-and-refutation) charges each perturbed fit separately, including changed widths and subset sizes. The frozen evidence leaves inner targeting paths unresolved.

**Cost challenge.** Divide refutation wall by 60 and then by that repeat's fit wall. [Grouped warm 2](runs/H-post/refute-cat-L1-10000-100.jsonl#L9-L11) is the sole crossing. The 614.084 s operation includes 610.428 s in the supplied learners. Its paired fit took 9.979 s, the shortest grouped fit. Learner time alone exceeds 60 such fit walls. The excess therefore cannot be attributed solely to work outside the learners. Preserve this single crossing for scale review. Neither warm median exceeds one and no numeric repeat crosses. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/refutation.md#L62-L64) gives an approximate 60-fit cost and [explains the preview](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/refutation.md#L338-L342). These measurements are consistent with that guidance. Whole-cell time includes four repetitions.

**Memory challenge.** Cold fit rises were 193,556,480 bytes over 331,423,744 numeric and 171,859,968 over 333,701,120 grouped. These are 24.195 and 14.515 units of 8,000,000 and 11,840,000 bytes respectively. Grouped fit peak RSS occurred on repeat 3, where the displayed 2.569 units describe that repeat alone. Both cold rises warrant the existing buffer investigation. Preview rises were zero. Refutation rises stayed below four units. Samples do not establish simultaneous matrix copies, ownership of native allocations or thread enforcement.

## Successor challenge

The [admission rule](probes/H2/post_main_plan.py#L130-L154) projects whole elapsed and absolute peak from the same kind's P. A uses three times P. B uses ten times P even with narrower raw width. The separate 3,300 s limit and physical RAM less 3 GiB apply at equality. These are scheduling scenarios on the recorded 33,664,737,280-byte host.

| Target | Numeric seconds / bytes | Grouped seconds / bytes | Gate |
|---|---:|---:|---|
| A, 30,000 by 100 | 7,310.207 / 1,574,940,672 | 7,537.006 / 1,644,023,808 | Time only for both |
| B, 100,000 by 20 | 24,367.357 / 5,249,802,240 | 25,123.353 / 5,480,079,360 | Time only for both |

The four scenarios cannot supply dispositions by themselves. Preserve the pending keys until reviewed decisions or independently documented holds and dependent blocks exist. C needs A, and subsequent paths lack required predecessors. The [numeric n and p rows](runs/H-final/scale-routes-hfinal-r1-a.jsonl#L622-L623) contain one unresolved point and no width observations respectively. The [grouped maximum](runs/H-final/scale-routes-hfinal-r1-a.jsonl#L679) is 10,000 by 148 encoded, with J and K pending. No slope, performance extrapolation, validity or statistical conclusion follows.

For separate design review, consider fresh 2,500 and 5,000 row observations alongside the existing 10,000-row P at 100 raw columns for each kind. Keep the same encodings, four repeats, full draws and learners. Verify eligibility and comparable work before considering any slope. Without evidence on inner targeting, keep the size comparison descriptive. A smaller ladder cannot fill the original gaps. This review authorizes no run.
