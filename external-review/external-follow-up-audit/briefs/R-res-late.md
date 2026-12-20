# R historical costs for X173 through X181

**Hold for independent design review and a coordinator release.** This assignment
contains 27 deterministic checks, preflights and first cold pilots from
[R-scale](../R-scale.md#regression-of-earlier-fixes). No Monte Carlo inference,
level judgement, warm median, fitted exponent or scale clearance. The scripts
preserve published historical inputs or explicitly reduce them for planning.
[H post-fit](../H-post.md) owns generic diagnostic and sensitivity batteries,
refutation and plotting ladders. Do not re-enter these build times there, repeat
H cells here or use a related unit test as a historical result. No registered
studies, PyPI run, or library writes.

## Review amendments

The X176 p02 fits now supply `Runtime(random_state=0)` for the otherwise
unseeded cross-fitting. Both X178 sensitivity variants use random_state=0
and retain the original unmodified default assessment separately.
Inspect every item status. X177 f4k reports each call's full wall time
and reference. Its internal hook times accumulate across calls.
Use the distinct late_measure hook in X181 to avoid the archived helper's
own measure function. These amendments precede all collection.

## GCP assignment

Use one unused private Linux worker with 8 vCPUs, 32 GiB RAM and a two-hour
lease under the [launcher guide](../../../guide/study-vm.md). From the audit
directory on the clean, detached, reviewed plans commit supplied as full
`REV`, after the coordinator checks budget, fleet, existing outputs and
private namespace, run exactly

```bash
bash briefs/short.sh res-late-pilot "$REV" all
```

[short.sh](short.sh) checks both pins, installs locked Python 3.13 dev
dependencies, records the environment, sets BLAS, OpenMP and auxiliary thread
limits to one and backs up the environment. Library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` throughout, jobs one.
[Dispatch](../probes/R/res_late.sh) stages 22 files in a new private
`$HOME/r-late` from the five specified plans commits. E is
`1ca15c3b195c08bf4dbd2c10f4dee542cc291330` under
`external-review/library-audit-2026-12-06/`. Others use
`rows/X<number>/probes/` at the row parents in [Sources](../R-scale.md#sources).
Check E's harness tree and every physical staged Git blob before execution.
The dispatch lists all paths, SHAs and local names. No additional plans
sparse paths or library study dependencies. Do not substitute a checkout copy.

One fresh `-I` interpreter per task. The [driver](../probes/R/res_late.py)
compiles the staged sources in memory with exactly-once checked edits, records
archive names, arguments and edits, and sets a 12 GiB address limit per process.
Each fit is serial. Collect GNU time and summed RSS of self and descendants
every 50 ms, plus phase boundaries where instrumented. A sampler failure
invalidates measurement. Stop the group below 3 GiB host availability. The
27 caps sum to 5,505 seconds. Expect seconds to several minutes per case and
under 90 minutes overall with setup and snapshots, subject to the start gate
`SECONDS + cap + 240 < 6900`. Never launch a second assignment within this lease.

## Frozen checks in order

Seeds are zero except as shown. Harness data use their original independent
auxiliary truth streams, never judged. The same seed, law, learners, folds and
options apply within each matched pair except the named dimension. A pilot at
a different size from the historical call cannot clear that call.

| Tasks and caps in seconds | Witness and required observation |
| --- | --- |
| control 45 | Inject three instrumented L0 regression fits and retain two touched 32 MiB arrays for 300 ms. Require exactly three fits and at least 56 MiB sampled RSS growth. Abort otherwise. |
| dr 150, drminus 120, drplus 360 | X178-F2. Archived p06, point-drtmle at 1,500 rows, L0. Original no-flag assess should perform zero additional fits. Require E-value refit classification and no new fit on the original TMLE E-value control. On separate fresh DR fits change only include_refits false to true on sensitivity.run_all. Require no E-value execution when off. When on, require a measured E-value with positive reduced fit counts and a non-evictable cache entry. Check the E-value hook separately from all other operations. Skip the redundant TMLE control in this pair. No full diagnostics refit battery. |
| pointplan 120, point 240 | X179-F4. E/X179 p05 100000 100 history, Gaussian data seed 7 and logistic fit seed 1. Keep checks=(history,) and random_state=0, change only plan_only. No basis/projection at preview. Require observable construction on execution, record form and width, history reading and RSS above post-fit baseline. Inspect raw 80 MB design and expanded basis equivalents separately. |
| swapglm 120, swapentry 120 | X179-F1. E/X179 p01 500, archived _law seed 21, MTP fit seed 2 and check seed 0. Expose cost warnings suppressed by p01. Explicit single parametric alternative (GLM outcome and penalized logistic treatment, max_iter=1000, as on this classifier route) versus default only, on both plan and calls. Inspect plan counts, actual refits and failures, logistic learner calls and elapsed time per check. In default only intercept before the first swaps refit, after the earlier checks. Expect default library costs in preview. A CostWarning naming alternatives, checks and plan_only must precede that refit if the priced best wall time exceeds the pin's one-hour line. Missing entry is inconclusive. No default swap timing from this sentinel. |
| lp100 90, lp355 150, gamma 360 | X176-F2. Archived p01 single primal sklearn LP at 2,000 rows per width, 100 and 355. These give the old solver baseline only. E/X143 X176 p02 3000 100 continuous L0 marginal_g2. Require fit and analysis success, inspect linear quantile shapes, solver choices, elapsed time and primal fallback counts. Compare later sizes only within each fixed width and method. |
| tilt 120, complete 90 | X176-F4. Same p02 10000 100 binary L0 missingness tipping. Toggle only missing_outcome to false while retaining both calls. Require successful tilt and search on missing data and observed targeted evaluations, with explicit missing-outcome refusals and no solves on complete data. A valid no-crossing result is acceptable. |
| redraw 180, arms 180, matched 120 | X177-F4. E/X143 p07 1 reduced to n=10k and first call, p=11. Then original review1/f4k at 50k, p=2, K=3 then 5. The latter uses the next RNG stream. For the one-dimensional comparison use original first K=3 against a standalone K=5 from the **same first stream**, both B=1,000. Verify draws, references, measured redraw seconds and current draw_price × B in seconds. Ignore old printed 6 B n m price as a current contract. |
| separate 420, benchmark 360, anchor 90 | X175-F2. Original p11 20000 100. Require finite strength on the nonseparating design and observe separation and calibration individually. Pilot the archived calibration-k1 spec at 10k × 100 with and without the sole benchmark keyword. Hold the zero grid fixed. Expect calibration work only with a benchmark and zero simulated refits in both. |
| reassign 240, codes 240, small 240 | X173-F5. R0-reassign 100k × 100, binary L0, 20 requested, categorical then codes. Observe actual members at select_propensity entry and halt there before expensive fitting. For n rows, k encoded columns and r training rows require pairwise retained iff 12 r k(k+1)/2 ≤ max(4 × 8 n k, 2^30) and spline iff 16 r (7 k) meets the same bound. Compare plan omissions and costs to actual candidates. On 1k × 10 categorical with 20 draws let the same route finish. Require both members admitted and a nonempty report. No inference on rejection level. |
| five 360, three 300 | X179-F7. E/X179 R0-ltmle-history L0 at n=5k, p=100. Five versus three nodes only with censoring retained. Compare plan price, basis/projection counts, history wall and checks against matched build, including actual early stops where reported. Inspect stderr even at zero exit. |
| trace 240, split 210, long 240 | X181-F4. E/X143 X181 p11 profile and p03 long_balance_split and long at 10k, p=100, five visits, two folds. Require a populated profile and table, both split stages, all six long plots and successful PNG/SVG saves. Split uses a blank figure to time table preparation. Never treat that save as the balance figure. Compare draw versus fit and report save costs separately. Profile timing includes instrumentation. |

Use event-level counts where available. Harness CALLS covers instrumented
learners only. For raw L0 p02 and p03 use separate class counters. Do not
sum nested times, e.g. primal fallback inside linear quantile or separation
inside calibration. Absolute process high-water marks include setup, allocator
retention and auxiliary truth. Read sampled stage increments separately.
Original scripts print mixed JSON/text, suppress some warnings, and can catch
exceptions. A zero exit alone proves nothing. Read all error, status, reference,
failure, warning and stage records, including stderr and the original printed
summaries. Require start, metrics and end, expected stops only and no missing
outputs before interpretation.

## Conditional follow-up, no release

After pilot review, require an independent design and a **new** pinned
brief and dispatcher for each admitted extension. Exclude elapsed pilot work
from warm medians. Preserve fixed results and partials. For each resource
dimension, qualify the next rung using measured incremental and total RSS,
elapsed time and price. Keep a factor of two in reserve above a conservative
projection and stay below the process limit, host floor and 60-minute per-cell
limit. Split independently checkpointed observations if necessary. When unsafe,
measure intermediate matched sizes, regress log cost on log n at fixed width
using at least three completed rungs and label extrapolations with those sizes.
Do not extrapolate through a changed solver, guard, redraw reference or node count.

- X173 selection checks at R0 do not license completion. Price a 100-column
  pilot of the admitted spline and HGB workload before considering the full
  20 draws at either encoding. X175 next 30k then 100k with and without the
  benchmark at p=100. Keep the completed internal p11 fixed check.
- X176 p01 target argv sequence is 8000x100 16000x100 20000x355. Preserve
  the advancing seed-0 stream when isolating these sizes. Add 4k × 100 and
  5k, 10k × 355 before the expensive targets. Compare separately with the
  pin's selected solver. p02 next continuous 5k and 10k and binary
  30k and 100k with the same complete-data controls.
- X177 p07 1 at 100k, f4b.py 300000 6 and f4.py at 50k for p=1,4,11,20.
  The [review table](../R-scale.md#sources) at X177's archived
  `findings-review-1.md` gives no binary forced B. Use a declared
  reconstruction (proposed B=2,000) unless that argument is recovered.
  Preserve the original f4k observations. X178 has no further size request.
- X179 p01 500 needs a priced default swap execution after entry review.
  Keep the explicit result. Longitudinal next 10k, 30k and 100k at both
  node counts. X181 p11 next 20k only, p03 next 30k and 100k, fixed p
  and history. No generic H batteries.

Before any performance conclusion require a cold observation and at least
three warm observations on fresh results matching the historical operation,
with isolated timing, learner interval unions and operation-specific RSS.
Compare original thresholds and [§7](../../external-follow-up-audit.md)
against documented current costs. A no-refit call beyond matched fit wall,
per-refit wall beyond the matched fit, a greater than twofold plan mismatch,
over eight design equivalents without explanation, or an unpriced guard
failure warrants investigation. Account for documented bounded costs, especially
longitudinal history. A cap or timeout is inconclusive.

## Recovery and custody

Keep foreground sleep-and-check polling every few minutes for the whole run,
including after restarts. Never end a runner turn mid-run. Back up environment
and each `rl-<task>` immediately via the supervisor. The coordinator verifies
private SHA-256, identity and contents, then commits and pushes each checkpoint
and all partials to the audit branch. Paths are `runs/wave-$job.txt` and
`runs/R-res-late/<task>.{jsonl,stderr,status,time}`. Preserve original packets
and verify worker and disk removal. On interruption, bad status or mismatched
source stop and reconcile VM, repository and private outputs before any
recovery. Only unstarted cases at the same commit may resume on a new worker,
new `res-late-<suffix>` and explicit comma list instead of `all`, after
coordinator review. Never overwrite, rerun a started case to change a result,
change code or settings, or launch any conditional ladder under this brief.
