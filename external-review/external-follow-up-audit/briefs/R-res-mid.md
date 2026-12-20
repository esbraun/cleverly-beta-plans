# R historical resource checks, X163 through X171

**Hold for independent design review and explicit coordinator release.**
This packet covers all 18 IDs in the [inventory](../R-scale.md) from X163-F9
through X171-F8. It authorizes no registered study, statistical simulation,
large ladder, warm series, confirmation or extrapolation. Each task is one
fixed replay, cost preflight or cold pilot. The harness's auxiliary truth
draws are never judged. Monte Carlo SE and coverage rules do not apply.

## Mechanical assignment

Use the [GCP guide](../../../guide/study-vm.md) and [handoff](../handoff.md).
Only the coordinator previews the cost and whole wave, checks fleet, quota
and slots, then launches approved groups. Use a separate, otherwise idle,
expiring Linux worker per group, 8 vCPU, 32 GiB RAM. A group is an independent
queue of short probes, never concurrent fits on one worker. Run in
`external-review/external-follow-up-audit` on a clean detached checkout at
the reviewed **plans** SHA supplied in full as `REV`. That whole directory
is the only plans sparse path required. Choose just the released line.

```bash
bash briefs/short.sh rmid-fixed-a  "$REV" all
bash briefs/short.sh rmid-choice-a "$REV" all
bash briefs/short.sh rmid-panel-a  "$REV" all
bash briefs/short.sh rmid-deep-a   "$REV" all
bash briefs/short.sh rmid-cat-a    "$REV" all
bash briefs/short.sh rmid-hazard-a "$REV" all
bash briefs/short.sh rmid-walk-a   "$REV" all
bash briefs/short.sh rmid-visits-a "$REV" all
```

| Group | Lease | Tasks | Sum of task caps, seconds | Expected fit work before uploads |
| --- | --- | ---: | ---: | --- |
| fixed | 2 h | 6 | 2,070 | 6–18 min |
| choice | 2 h | 6 | 2,750 | 12–27 min |
| panel | 2 h | 10 | 2,910 | 10–30 min |
| deep | 1 h | 5 | 900 | 2–8 min |
| cat | 1 h | 4 | 1,380 | 2–12 min |
| hazard | 2 h | 10 | 1,830 | 3–15 min |
| walk | 2 h | 5 | 1,980 | 6–18 min |
| visits | 2 h | 9 | 3,210 | 8–30 min |

Rough planning ranges use the earlier finding times, with no timings yet
on this pin. No single task may reach 20 minutes. Allow separately for
setup, a 90 s preflight per worker and private uploads. The
[dispatcher](../probes/R/res_mid.sh) starts no task without its cap plus
180 s remaining before 3,300 s (one hour) or 6,750 s (two hours) of shell time.
Also check remaining VM lease before dispatch.

[short.sh](short.sh) checks both pins, uses the **library** at
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, with `src` and `tests/studies`
in cone mode including top-level files and `tests/parallel.py`. No library
writes. Python 3.13, locked dev environment, study extra for cat only.
Deep adds the CPU torch wheel from the PyTorch CPU index to the disposable
environment only. The environment packet precedes that install. Use the
deep preflight's post-install inventory of all distributions, Python version,
CPU check and threads for recovery and comparison. Require
authenticated read access to the two Git origins. The dispatcher fetches
the exact historical plans parents listed in its revision map. It writes
only verified source and specs to a fresh private directory and checks all
24 selected blob IDs across the eight groups. Four harness files are
materialized and checked in each group even on a sparse checkout. The
X137 and X163 routes have the same blob. X165's old shell file is a
specification only, never executed.

Before any case, [the driver](../probes/R/res_mid.py) verifies physical
imports, CPU affinity, free memory and numerical pools. Require all pools at
one thread and the planted nine retained float64 designs to raise sampled RSS
by **over eight** design sizes. The injected three tiny deterministic Newton
calls must count as three. Any failed control stops the group. The controls
test the meter only. No method clears from these cold checks alone.

Within the same preflight cap, cat and deep each pass four unfitted learner
templates through the same process backend as the fold jobs. Require four
distinct child PIDs, matching interpreter, pinned library and harness paths,
the expected learner class, CPU torch or CatBoost set to one thread and
nonempty native pool reports with every pool at one. No network or CatBoost
training runs in this check. The child import skips main task initialization.
Each archived invocation restores its own command arguments on exit. This
checks worker setup and pickling, without measuring effective training threads.

## Fixed inputs and gates

Caps are seconds per named task in order. All route inputs are seed 0,
p=100, L0 on five columns with one job and historical defaults unless
specified. No changes to the input, controls, order, timeouts or output
based on observations. See [archived scripts and exact substitutions](../probes/R/res_mid_fixed.py)
and [route selections](../probes/R/res_mid_routes.py). A preflight calls
both planning and estimation. An intentional sentinel exits before training,
after the opportunity for a cost warning or guard. Read warning records by
phase. Only fit-phase messages show what a caller skipping the preview sees.
Accept an intentional stop only after one recorded plan and in the fit phase,
at the sequential fit body for default, cheap and search, the initial nuisance
stage for grid and binned, or the first cap fit for ctprice and dayprice.
Every other sentinel, missed required stop or unexpected refusal fails the
task and halts dispatch.

| Group and tasks | Caps | Historical comparison and observations required |
| --- | --- | --- |
| fixed · gf5, gf3 | 330, 240 | X166-F1 p11 at n=1,500, five vs three nodes, ten draws. Inspect traced peak, weakly observed simultaneous projections and curve blocks. Expect active curve blocks without accumulation of projections. The old printed “held” total counts unique keys that ever projected. It cannot measure simultaneous retention. Compare the encoded history separately. |
| fixed · glm, logistic | 240 each | X166-F8 p14 n=20,000, K=10, one fold, shift density. Seed 0 plus noise seed 1. Change only the treatment learner. Read calibration scope and all captured predictions. Compare predicted bytes against traced peak from the fit boundary, and RSS added separately. Investigate ratio below 1, and check any stronger margin against the current calibrated cells. |
| fixed · drift20, drift25 | 480, 540 | X168-F7 p22 n=30,000. Data and 98 noise columns seed 22, fit seed 0. Increase intervals only, fixing horizons 5, 10, 15, 20. Require mechanism and hazard entries and eight targeting phases. Inspect start, incremental and end bytes per target. Nested peak resets prevent interpreting the outer drift reading as an independent peak. |
| choice · search | 90 | X169-F1 p01 study, n=100,000 with all 20 horizons, pooled, no outer cross-fit. Expect 4,872,480 pairs at w=100, a serial price and cost warning with cheaper alternatives before the sequential fit body. Never run the search. |
| choice · g10, g30, g100 | 90, 150, 270 | X169-F2 p04 n=10k, 30k, 100k, 20 intervals, one fold. Expect a blocked full-term g2 fit before g1. Use actual fitted rows and columns including intercept, plus historical denominator without intercept. The old “GB” print uses Linux KiB divided by a million. Compare sampled g2 peak above g2 start in bytes, separately from earlier data peaks. No whole-call guard verdict. |
| choice · h10, h5 | 1,150, 1,000 | X169-F1 original p01 arguments 2000 20 10 1 0. Move the single horizon from 10 to 5. Its count stays at one, so the inventory's check of scaling in horizon count remains open. Require two arm records, each with six paths of 862 pairs (10,344 total). Compare reported solves and counted solver entries, and check Newton entries against treatment and censoring ranges. Keep separate search work and top-level learner counts. |
| panel · sdr, end | 120 each | X164-F6 n=10k repeated SDR vs end-only, five nodes. Inspect the repeated-frame copy between data and plan, and peaks per encoded history during fit. Historical route includes room for repeated outcomes in both denominators. Check learner shapes. |
| panel · snmm5, snmm3, blip5, blip3, learned2, learned3 | 150, 120, 300, 210, 120, 150 | X165-F11 n=10k cold pilots. SNMM and BlipProjection without censoring, learned regimens with censoring. Only node count varies within route. Inspect plans, counts, encoded history and peak. The separate hazard-separable comparison is outside this ID's three reported breaches. |
| panel · ipw5, ipw3 | 900, 720 | X166-F9 original n=100k cold IPW and three-node variant, default GLMs. Inspect factor counts, direct array fields and RSS. Expect no retained pair of n by P arrays per factor. This inspection excludes arrays reachable only through closures or nested models. |
| deep · guard, admit, trace | 180, 150, 210 | X167-F1 p07 n=2,000 at 200 and 500 MiB, then one MiB joint and shipped controls. Read every caught error and prediction. The one MiB controls must refuse. The same joint call at 4 GiB should fit. The four original p07 attempts share one process and serve only as guard witnesses. p06 n=5,000 replaces the removed tensor hook with the current batch factory and adds the actual train loop. Check training and evaluation batch sizes separately. Batch entry RSS is a sample, not a phase maximum. |
| deep · deep1, deep4 | 180 each | X167-F1 historical n=3,000 tiny network, one epoch, jobs one vs four. Read the original specs for data, network and jobs only. Require finite matched estimates, compare variances, peak RSS and PSS including workers. |
| cat · default, cheap | 90 each | X163-F10 five-node LTMLE, integer codes, n=100k. Default library vs L0 only. Stop at sequential fit body. Expect a priced warning with alternatives on the costly call. Inspect plan and actual messages independently. |
| cat · cat1, cat4 | 600 each | X163-F9 reduced n=2,000, 50 CatBoost iterations, depth six, one learner thread. Change only jobs. Compare complete learner calls, distinct learner processes, estimates and tree peaks. This pilot cannot establish effective CatBoost thread usage or the 500-iteration R1 envelope. |
| hazard · tiny8, node8, pool8, nodefit8 | 90, 90, 330, 330 | X168-F6 original hazard one-step model at n=100k, eight intervals and horizon 5. Pooled and node-wise at one byte, then same order with automatic budget. Expect named pre-learner refusal for both one-byte calls at plan and fit. Check predictions against actual added fit peaks and pooling-specific widths. An intentional entry stop here means a missed guard. |
| hazard · hazard, pooled, iter, iterpool, dr20, dr25 | 150, 150, 150, 150, 180, 210 | X168-F5/F7 n=10k, codes, 100k truth rows, 20 intervals for hazard and iterated mean in node and pooled pairs. DR-TMLE with 20 vs 25 intervals. Keep four horizons fixed. Inspect largest actual training shape beside full n × T × 102 pooled reference and n × 101 node reference. |
| walk · grid, binned | 90 each | X170-F3 R0 n=100k point law, codes, treatment L0, time seed 1700. Stop at initial nuisance stage. Compare exact observed times with rounding up to tenths, retaining the same continuous engine and causes. Read price, grid shrinkage and warning. This isolates ties and does not validate the separate binned estimator. |
| walk · exact10, budget10, tied10 | 660, 660, 480 | X170-F3/F4 original n=10k pilot with engine-selected treatment. Then 1e9 bytes only, then default with times rounded as above. Read available RAM, walk passes, retained blocks, peak and all estimates and variances. The archived trace's prediction uses the base memory shape, so distinguish the kept-block count. |
| visits · ctprice, dayprice | 150 each | X171-F5 n=100k, p=100 including time-varying L. Original continuous times vs resolution=1 on exactly the same data. Stop at first cap fit. Read grid by regime and node, serial price, memory and actual warning. Verify alternatives disclose changed time scale. |
| visits · ct500, day500, low500, ct1000, day1000 | 150, 210, 180, 300, 240 | X171-F5/F6 p09, p=3, two regimes, exact times vs resolution=1. Original CT law seed 20261210 throughout. The separate historical sample_day law changes the event process, so it is excluded from this one-variable comparison. At 500 also compare exact times under 80,000,000 bytes versus automatic budget. Inspect chosen residency, grid and 24 keys including variances. |
| visits · nu100, nu50 | 990, 840 | X171-F8 p14 at n=10k. Add 97 AR columns with seed 1, then retain only their first 47 in the variant, preserving the original types. Require cap fits and stop at default cutoff before continuation. A fallback continuation sentinel is a failed measurement. Inspect visit count, actual treatment shape, guard and fit RSS increment. |

## Reading and recovery

Require each of tiny8 and node8 to return two named
`LongitudinalMemoryError` refusals at one byte, one each at plan and fit,
before learner entry. The deep guard uses the same named error for each
one MiB control, shipped GLM and joint. Each such refusal must name LTMLE
and max_memory_bytes, state that no learner was fitted, carry the exact
requested budget and predict more than that budget. Only the intermediate
200 and 500 MiB calls may either refuse this way or fit. The 4 GiB call
must fit with a recorded prediction within budget, network entry and finite
estimates. The archive's generic exception catches are narrowed to typed
refusals. For nu100 and nu50 require nonempty completed cap fits, positive
observed design dimensions, positive streamed and whole predictions and
exactly one actual cutoff stop. Entry to continuation fails the task.

If the explicit continuous-time budget in low500 or budget10 causes a
named memory refusal, retain predicted and budget bytes as the outcome.
Equality across that pair then remains untested. Read the host's GNU time
peak and the driver's roughly 50 ms samples of
summed RSS, PSS, OS threads and descendants by stage. Use actual bytes.
Report absolute peaks, increments above data and pre-fit RSS, and denominators
separately. Phase samples can miss short peaks. Compare learner time by union of
logged call intervals only for instrumented harness learners. Never subtract
unmeasured internal learner work as zero. Treat harness truth generation and
tracing overhead separately. For matched budgets or jobs flag any change in
reported keys, estimates or variances and inspect the magnitude against rounding.
No equality expectation across different laws, times, nodes or pooling settings.

Flag overruns of predicted memory, expensive admitted calls without notice,
any incorrect exact count or a greater than twofold pricing discrepancy for
review against the pin. Record the historical 3 GB above data at R0 and eight
design thresholds together with current documentation, X168's amended stack,
record and walk allowances, and X170's exception for intrinsic n × grid work.
The default walk cache ceiling is 2 GiB subject to the required streamed working
set. A large RSS ratio is no proof of duplicate allocation. No growth fit,
warm median, time claim or clearance here. Larger cells, especially n=30k
deep or continuous walks, X171 at 2k and above, R1, 20k g-formula and full
n/p ladders need a new reviewed brief informed by these pilots.

Each command produces `runs/wave-<job>.txt`, then
`runs/R-res-mid/check-<job>.{jsonl,status,time,stderr}` and one such quartet
per task using its exact name. Stdout mixes JSON and archived text. The common
wrapper immediately backs up environment and each `mid-<name>` packet to the
private prefix. Keep foreground polling every few minutes throughout, including
after a restart. Never end a runner turn mid-run. The coordinator verifies the
SHA-256, names, pin, preflight and case records and pushes each checkpoint and
partials to the audit branch as they arrive. Never upload frames, credentials,
per-process learner logs or temporary source trees. Confirm VM and disk removal.

The worker requires 24 GiB available before each start. A 16 GiB per-process
address ceiling, 20 GiB sampled tree RSS cutoff and 3 GiB host floor bound
these witnesses. Treat a ceiling, raw allocation error or missed stage as
inconclusive. Stop on nonzero status, missing final `finished <task>`, missing
file, interrupted upload or failed control. Inspect warnings and exceptions
even on zero exit. Preserve 75, 77, 78, 124, 137 and incomplete records. After
reconciling the VM, backups and repository with the coordinator, only untouched
tasks may resume at identical REV and environment with a new suffix such as
`rmid-fixed-b` and a comma-separated subset in declared order in place of
`all`. Never reuse an output, repeat a started case to change a result, edit
the scripts or extend caps. Report raw observations and gaps to the coordinator.
