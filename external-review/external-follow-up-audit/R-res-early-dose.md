# X158 resource pilots at 3,000 rows

**All six completed.** Reviewed the [brief](briefs/R-res-early.md),
[preflights](reviews/R-res-early-dosecheck.md), [environment](runs/wave-res-early-dose.txt)
and packets deposited at 631a0b2345e. Execution pins were plans
418d5715d59ff8f35f7aecdbc266e605ee5564fc and library
e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. No additional runs.

One cold L0 fit per process, one job, seed 0, continuous treatment, binary
outcome, p=100. Direct uses 13 billion bytes. Study calls use automatic
budgets. A 17 suffix specifies core bins. Every case reached its first
learner in fit0, completed 20 wrapped fits on one worker and printed ten
curve rows or two MSM rows. All four study previews predicted exactly 20.
Direct has no preview. No warnings, refusals, sampled children, sampler
failures or truncated stages. Empty stderr and both exits zero. Curve
printouts omit middle columns, precluding an estimate comparison.

## Cold observations

Seconds for GNU wall, fit, learner interval union and fit less union. Memory
in decimal MB. RSS and PSS are sampled absolute whole peaks. The final two
columns subtract data exit from whole PSS and fit entry from fit peak PSS.

| Packet | GNU | Fit | Union | Residual | RSS | PSS | Above input | Above pre-fit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [direct](runs/R-res-early/directmemsmall.jsonl) | 8.31 | 2.733 | .400 | 2.333 | 519 | 516 | 247 | 246 |
| [direct17](runs/R-res-early/direct17memsmall.jsonl) | 7.72 | 2.010 | .286 | 1.724 | 449 | 446 | 177 | 176 |
| [curve](runs/R-res-early/curveautosmall.jsonl) | 8.47 | 2.672 | .401 | 2.272 | 521 | 517 | 248 | 237 |
| [curve17](runs/R-res-early/curve17autosmall.jsonl) | 7.74 | 1.926 | .289 | 1.637 | 449 | 446 | 178 | 167 |
| [msm](runs/R-res-early/msmautosmall.jsonl) | 7.43 | 1.628 | .276 | 1.352 | 563 | 559 | 293 | 247 |
| [msm17](runs/R-res-early/msm17autosmall.jsonl) | 6.94 | 1.162 | .202 | .960 | 491 | 488 | 219 | 176 |

The 8.544 MB historical design yields about 21–34 designs of sampled
incremental RSS above input. The largest logged learner matrices were
198.70 MB by default and 126.06 MB at 17 core bins. Against those expanded
inputs the same increments fall below 1.75 matrices. Neither ratio counts
independent allocations. The 50 ms sampler can miss peaks. MSM plan notes
predict 324 and 226 MB above preparation, respectively. Both exceed the
sampled fit increments. Default and 17 settings respectively produced
646,920 and 436,950 fit rows. Curve probability calls fell from 770 to
510, MSM from 530 to 340. The workload changes with binning.

## Historical coverage

[X158-F9](../library-audit-2026-12-06/findings/X158-F9.md) and its
[underlying evidence](https://github.com/esbraun/cleverly-beta-plans/blob/e1bc7d417b8c/rows/X142/audit-evidence-X158.md)
reported the fixed curve node cap, rejected study budget, MSM quadrature
pressure, direct density guard and large admitted costs. At 100k the
current study curve accepts an explicit budget through planning at 17 and
uses it in the default refusal. Default curve routes now stop on the
40.41 GiB density forecast. MSM hits the 32.6 GiB pooled design check
against available RAM before any conclusion about downstream quadrature.
The 17-bin entry stops establish neither maximum admissible density nor
completed R0 costs. The phase-inappropriate curve remedies are independently
covered by [R-119](reviews/R-res-density-challenge.md).

The 3k pilots establish feasibility here only. No matched 10k–30k growth,
100k completion, warm timing, profiling of per-node gathers, validation of
refusal necessity or R1 evidence follows. No further defect established.
Separate forecasts and review remain required before expansion.
