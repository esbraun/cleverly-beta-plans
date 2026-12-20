# R · Early resource checks through X155

**The eight fixed checks met their stated criteria.** The two X155 crashes did
not recur in the tested cases. The X154 guard distinguished the two encodings.
The admitted wide fit stopped on purpose, leaving its feasibility open. The
X153 grid agrees with the planned search counts. No new finding from these
records. I recommend seven bounded cold pilot groups for coordinator review.
The dose fits, all expansions and all warm runs remain held.

I reviewed the [fixed brief](briefs/R-res-early.md), [source inventory](R-scale.md),
[open comparisons](reviews/R-open-0406.md), [driver](probes/R/res_early.py),
[dispatch](probes/R/res_early.sh) and [deposited records](runs/R-res-early/)
through plans `2b700856e21`. The [worker record](runs/wave-res-early-fixed.txt)
pins execution to plans `418d5715d59ff8f35f7aecdbc266e605ee5564fc` and library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Debian 12, eight CPUs, 31 GiB
reported, no swap, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4, SciPy 1.18.1,
pandas 3.1.1, scikit-learn 1.9.1 and psutil 7.2.2. All six thread limits were
one. This is a records and source review only. Remote packet reconciliation
and worker retirement belong to the coordinator.

## What completed

All eight status files and GNU time exits were zero, with empty stderr.
The archived scripts can catch exceptions and print them to stdout. Both
grids printed all nine plans and all four Riesz cases printed two successes.
No printed exception, unexpected refusal, missing stage or sampling failure.
The file suffix `.jsonl` also covers unstructured historical stdout.

| Case | End state | Cold process seconds / cap | GNU max RSS KiB | Sampled whole peak RSS / PSS, bytes |
| --- | --- | ---: | ---: | ---: |
| [meter](runs/R-res-early/meter.jsonl) | completed | 5.39 / 60 | 423,872 | 434,044,928 / 430,843,904 |
| [counts100](runs/R-res-early/counts100.jsonl) | completed | 13.39 / 420 | 1,186,936 | 1,096,679,424 / 1,081,907,200 |
| [counts300](runs/R-res-early/counts300.jsonl) | completed | 27.55 / 420 | 2,938,736 | 2,791,530,496 / 2,800,740,352 |
| [widecodes](runs/R-res-early/widecodes.jsonl) | entry | 5.76 / 120 | 290,592 | 296,628,224 / 293,298,176 |
| [mean](runs/R-res-early/mean.jsonl) | completed | 5.90 / 90 | 278,452 | 284,966,912 / 282,125,312 |
| [contrast](runs/R-res-early/contrast.jsonl) | completed | 5.87 / 90 | 277,840 | 282,488,832 / 280,256,512 |
| [tensor](runs/R-res-early/tensor.jsonl) | completed | 6.12 / 90 | 306,728 | 313,839,616 / 311,725,056 |
| [sieve](runs/R-res-early/sieve.jsonl) | completed | 6.12 / 90 | 306,424 | 313,466,880 / 311,472,128 |

No sampled children or shared-memory use. At least 30,130,212,864 bytes
remained available in the recorded samples. The meter detected one then two
completed fits and increments of 10.070 RSS and 10.008 PSS designs for ten
retained 16 MiB arrays, both above eight. This validates the planted serial
control. RSS and PSS are read sequentially and maximized separately. In
counts300 the sampled PSS maximum slightly exceeds sampled RSS. GNU high
water exceeds sampled RSS on both grids. Short peaks can escape the 50 ms
sampler. These records supply no simultaneous copy count for library work,
parallel validation, warm median, exponent or statistical verdict.

## X153-F2 · Planning and advance notice

The archived seed-0 binary point law has 100,000 rows and 355 or 1,051
encoded mechanism columns. Each entry below is **search fits / total fits**.
The last three rows count DR reduced fits in the first column of each pair.
No fitting ran in either grid.

| Plan | 100 inputs | 300 inputs | Status |
| --- | ---: | ---: | --- |
| Greedy | 1,579,750 / 1,579,775 | 13,820,650 / 13,820,675 | exact |
| Greedy, cross_fit=False | 1,011,040 / 1,011,056 | 8,845,216 / 8,845,232 | exact |
| Ordered | 8,875 / 17,775 | 26,275 / 52,575 | exact |
| Lasso | 0 / 25 | 0 / 25 | exact |
| Greedy, patience=3 | 1,579,750 / 1,579,775 | 13,820,650 / 13,820,675 | upper bound |
| OAT | no search / 40 | no search / 40 | exact |
| DR default | 3,060 / 3,170 | 3,060 / 3,170 | upper bound |
| DR pooled | 3,060 / 3,080 | 3,060 / 3,080 | upper bound |
| DR, cross_fit=False | 306 / 308 | 306 / 308 | upper bound |

Greedy tries 63,190 or 552,826 nonempty sets per branch, multiplied by 25
or 16 for top-level treatment fits across the branches. The 2,136 and 6,312
path positions include the intercept on each of six branches. Ordered uses
25 times the width for the search, that many again for the logistic preorder
and 25 other fits. Lasso has 606 positions and zero treatment learner fits
in search. OAT has no path. DR counts the initial reduced regressions and
up to 50 further rounds. Pooled avoids 90 additional fits at either width.
See [selector planning](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/ctmle.py#L3487-L3712)
and [DR planning](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/drtmle.py#L1249-L1381).

Only the three greedy settings at each width exceed the
[100,000 search-fit line](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/ctmle.py#L3742-L3762).
The archived grid suppresses warnings. The [seed-1 pair](R-search-results.md)
alone establishes advance notice for greedy and absence for ordered at
100 inputs. The [failed seed-0 import](runs/R-scale/warn.stderr) stands.
The tested advance-disclosure defect did not recur. Keep the guide's
reference-level error under EFA-047. Full search completion, X153-F1
eviction at scale and X153-F8 path retention remain separate.

## X154-F1 · Adaptive TMLE admission

The coded 10,000 × 100 L0 case keeps data and fit seed 0 and source
indicator seed 13. Both it and the [earlier categorical run](runs/R-scale/wide.jsonl)
plan 75 exact learner fits and ten working-model searches. The archived
[basis check](runs/R-scale/basis.jsonl) counts raw effect terms. The
[working dictionary adds a constant](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_working_basis.py#L816-L821),
explaining the one-column difference in the plan.

| Encoding | Encoded inputs | Effect / bias widths before screening | Predicted bytes | Observed |
| --- | ---: | ---: | ---: | --- |
| Categories | 355 | 63,541 / 127,082 | 646,117,540,256 | MethodConfigurationError before any learner. Names quadratic expansion, additive basis, smaller transformer and budget option. |
| Integer codes | 100 | 5,449 / 10,898 | 4,858,487,456 | First wrapped learner reached in fit0. One attempt, zero completions and zero solver paths. |

The coded case's RSS after data was 274,460,672 bytes, before fit
283,660,288 and at the sampled fit peak 296,628,224. Its 8,080,000-byte
input design excludes the working dictionary. The earlier pilot used an
8 GiB process ceiling and this one used 12 GiB. Compare preflight decisions
only. Neither guard accuracy, a false refusal nor full wide feasibility
follows. The earlier [600 × 10 solver result](runs/R-scale/solver.jsonl)
cannot settle X154-F2 at 1,000 × 20.

**Check in trial.** The [plan note](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle_result.py#L1087-L1095)
says “60 penalty paths of 100 penalties each” in these records. The
[serial solver](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle.py#L2029-L2046)
uses the selected prefix on all rows. A [zero maximum](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/atmle.py#L597-L604)
can also collapse the grid. Inspect the trial's actual `path_counts` against
the wording, separately from learner counts. No such lengths were observed
at the entry stop.

## X155-F1 and F2 · Direct Riesz controls

All four cases used seed 0, n=600 and the historical 6,000,000,000-byte
address ceiling. Both steps succeeded in every narrow case. The
[limit is 4,096](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/_refusals.py#L277-L321).

* F1. The [original mean](runs/R-scale/mean.jsonl) and
  [contrast](runs/R-scale/contrast.jsonl) each refused the 1,073,741,825-column
  default at planning and estimation, naming the stage and alternatives.
  Retaining only x001 and empty time-varying adjustment blocks kept both
  regimes and all three nodes. Each plan gave at most 2,220 fits and 60
  candidate fits. Both estimates returned LongitudinalResult.
* F2. The [original tensor](runs/R-scale/tensor.jsonl) and
  [sieve](runs/R-scale/sieve.jsonl) each refused 5,764,802 declared columns
  in both calls, naming smaller dictionaries and the analytic representer.
  Two factors gave 49 printed terms, or 50 columns
  [including the cell](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/riesz/dictionary.py#L327-L329).
  Both plans gave 730 exact fits and ten candidate fits. Each estimate
  printed one ATE row with a reason citing lack of study coverage.

The archived scripts use unwrapped learners and suppress warnings. Their
zero logged calls do not verify learner counts or first-call timing. These
paired observations address the named guard failures only. X155-F4
configuration handling and X155-F5 retained storage have different witnesses.

## Scheduling recommendation

Use the [pilot brief](briefs/R-res-early.md#subsequent-pilots-all-held) and
its reviewed fixed execution pin above for any coordinator-approved group.
One fresh one-hour worker each, job `res-early-GROUP`, argument `GROUP`.
Each part count includes `environment` plus one `re-TASK` per listed task,
in manifest order. Each task contributes jsonl, stderr, time and status.
Caps are seconds, excluding setup and transfer. Prioritize the original
cache and ranking blockers and the direct solver comparison. The seven
recommended groups comprise 34 tasks and seven environment packets.

| Group | TASK names | Cap each, in order | Sum | Parts | Recommendation |
| --- | --- | --- | ---: | ---: | --- |
| search | smallorderedin, smallgreedyin, smallorderedcf, smallgreedycf | 240 | 960 | 5 | Ready for pilot |
| rank | rank3keep0, rank3keep1 | 630 | 1,260 | 3 | Ready for pilot |
| trial | midcodes, midcat | 600 | 1,200 | 3 | Ready for pilot |
| dosecheck | directmemgate, direct17memgate, curveautogate, curvememgate, curve17autogate, curve17memgate, msmautogate, msmmemgate, msm17autogate, msm17memgate | 105 | 1,050 | 11 | Ready for preflight only |
| light | riesz10codes, riesz10cat, plugin10, ate10, multi10, binary10 | 180 × 2, 210 × 4 | 1,200 | 7 | Ready for pilot |
| parallel | cat10j1, cat10j4, ipsi10p100t2, ipsi10p100t3, defaultj4small, g15j4small, g30j4small | 420 × 2, 150 × 2, 135 × 3 | 1,545 | 8 | Ready for pilot |
| projection | inter30n10, linear70n10, inter70n10 | 540 | 1,620 | 4 | Ready for pilot |
| dose | directmemsmall, direct17memsmall, curveautosmall, curve17autosmall, msmautosmall, msm17autosmall | 270 | 1,620 | 7 | Hold pending ten preflights and individual admission review |

* **Search (X153-F1/F8).** Inspect 21 full positions, cache, targeted and submodel fields
  and the de-duplicated array union. The [fold loop](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/ctmle.py#L5408-L5424)
  streams through `iter_path`. The p10 `build_path` hook can identify the
  full path only. Read six mechanism counters separately. Keep the earlier
  [eviction mutation](R-scale-pilot-results.md) distinct.
* **Rank (X160-F2) and trial (X154-F2).** Require planning-stage peaks for 100 candidates, zero
  versus 100 retained, matching ordered keys, estimates and adjusted p-values
  within 1e−10 absolute. Trial changes encoding at 600 × 20. Require solver
  and learner records before pricing either larger trial route.
* **Light (X155-F5, X161-F1, X162-F2).** Inspect actual dictionary arrays,
  matched plug-in versus ATE increments and mediation save sizes.
* **Parallel (X150-F8, X157-F6/F7).** Verify worker participation and tree
  PSS alongside RSS, compare full-precision outputs within like requests,
  and inspect any budget refusal.
* **Projection (X159-F5).** Check the test, curve and interval records at
  widths 466, 71 and 2,486.
* **Dose (X158-F9).** Direct has no plan by design. Check study plans, first entry
  or a named pre-learner refusal and alternatives on each route and bin
  setting. A refusal stops that route. The four explicit-budget study
  pilots belong to the [separate expansion brief](briefs/R-res-early-large.md).
  X158-F9 costs are independent of the dose validation and confirmation runs.

No automatic release, rerun, large case (including widecodes300), warm
experiment or production work follows from this review.
