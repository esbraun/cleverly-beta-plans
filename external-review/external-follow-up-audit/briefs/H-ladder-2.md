# H1 and H2 numeric scale ladders, second assignment

## Release and scope

Run [axis.py](../probes/H1/axis.py) and [axis_controls.py](../probes/H1/axis_controls.py)
at the reviewed plans SHA containing this brief. Record the full SHA before release.
Keep that driver and library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
fixed across workers. The [pilot records](../runs/H-ladder-pilot/) through
`5d38c87bc62` supply all 16 cells at 10k × 100. Never assign them again.
Keep the Windows records separate. Use the exact [pilot setup and measurement
definitions](H-ladder-pilot.md), including the locked Python 3.13 dev and study
extras outside the library. Run from the audit directory on dedicated remote
Linux hosts, eight available CPUs, 32 GiB provisioned, one cell at a time per
host. No desktop workload. Follow [handoff](../handoff.md) and the
[operator guide](../../../guide/study-vm.md). The coordinator owns fleet and
spend checks, previews, launches, checksum verification and all Git operations.
Sol 6.2 runs the reviewed assignment, reports observations and makes no design
changes or findings. These are fixed-input resource measurements. There is no
Monte Carlo inference, SE, coverage alarm or registered study rerun.

The pilot used Debian 12, Python 3.13.18, cleverly 0.2.11, NumPy 2.5.4,
pandas 3.1.1, SciPy 1.18.1, scikit-learn 1.9.1, CatBoost 1.2.10 and
psutil 7.2.2. Check these against each recorded environment. Freeze the
pilot laws, estimands, dimensions other than n and p, seed 402 for point,
long and surv and 7319 elsewhere, two folds, one job, native thread limits
one, L0 first-five-column regressions and L1 CatBoost on all columns
(500 iterations, depth 6, eight threads for training and prediction,
`verbose=0`, no file writes). Each cell runs the unchanged [ladder](../probes/H1/ladder.py),
first planning in isolation, then one cold and three warm fits in another
fresh subprocess. Keep one worker free of other jobs throughout its assignment.

## Cells, order and costing

All eight families are point, cond, tilt, shift, long, surv, med and imed in
that order. Joint means point, long and surv. Values of n below are thousands.
Each coordinate is a separate cell per family and learner. The two axes
share 100 × 100 once. With the pilot this gives eight distinct axis cells
per family and learner, plus two **numeric** joint sizes for each of three
families and both learners. High-cardinality categoricals and isolated
post-fit analyses remain separate coverage. Do not infer those costs here.

| Batch | Learner | Ordered (n thousands, p) | Families | New cells | Planning minutes, extrap. |
| --- | --- | --- | --- | ---: | ---: |
| light | L0 | (30,100), (100,20), (100,100) | all | 24 | 8 |
| learn | L1 | same | all | 24 | 88 |
| light-wide | L0 | (300,100), (100,300), (1000,100), (100,1000), then (300,300), (1000,300) | all then joint | 38 | 67 |
| learn-mid | L1 | (300,100), (100,300) | all | 16 | 292 |
| learn-edge | L1 | (1000,100), (100,1000) | all | 16 | 334, 363 |
| learn-joint | L1 | (300,300), (1000,300) | joint | 6 | 284 |

All 16 pilots finished four fits of the study and matched the plan. Their
total cell elapsed times, including planning and imports, were about 97 s
across L0 and 922 s across L1. Individual L1 cells took 50.8–207.6 s.
The first allocation covers the controls (allow 3 minutes), light and
learn on one three-hour worker. After verifying those observations release
light-wide after light and learn-mid after learn. Both learn-edge and
learn-joint depend on learn-mid. Keep the two joint coordinates in order.
Split learn-edge at the coordinate boundary, first eight and last eight,
on separate assignments. Never run the whole edge batch twice.

These are scheduling scenarios from 10k × 100 only. With N = n / 10k,
P = p / 100 and E the corresponding pilot elapsed seconds, use
`min(3300, 11 + (E − 11) × F)` per cell. Eleven seconds approximates fixed
setup. For L0 use `F = N × max(1,P)`. For L1 use `F = (0.7 + 0.3N) × P`,
allowing for a per-feature cost and a per-row cost. The 30% row share is
a planning assumption. One pilot size cannot identify either exponent.
The table allows a full timeout for any projected overrun and omits transfer
time. It is **not** a prediction of successful completion. About 24 serial
worker-hours before setup would reserve 3, 3, 6, 7, 8 and 6 hours respectively
across the six assignments, including one hour each for setup and transfer
and rounding up. At the guide's USD 0.13 per reserved hour that is **USD 4.29**
for 33 hours, excluding storage, transfer and interruptions.

Only request the first allocation initially. Reprice subsequent allocations
from verified predecessors with the projection below. Sum eligible cell
seconds, add one hour per assignment and round up. Skip empty assignments,
split at whole cell boundaries if needed and respect remaining capacity.
Preview each wave against the shared ledger, spend and other assignments.
Keep at most three workers across the project while the quota in the handoff
applies. No reservation or launch is implied by this estimate.

## Commands and checkpoints

Use the shell environment from [pilot setup](H-ladder-pilot.md#assignment-and-setup).
Use only verified predecessor files from the audit branch or the current
assignment, with their exit status files. On a later worker restore these
from reviewed checkpoints without changing the driver. Have the coordinator
check for live assignments, uploaded snapshots, committed records and partials
before releasing any cell. All probe commands below run under the supervisor.

1. Run the independent controls once before light. Set an outer 600-second
   timeout, reserve 3 GiB available and stop the process group below that
   reserve. Use a fresh output path. Save stdout as `runs/H-ladder-2/controls.jsonl`
   and the exit code beside it as `controls.status`.
   `"$py" -B -u probes/H1/axis_controls.py`. Expect status zero and 15 records,
   beginning with the detector control, then 13 estimate attempts and
   ending in `done`. Stop and inspect deviations before timings.
2. Run `"$py" -B probes/H1/axis.py list "$batch"` for the assigned batch name
   above. It prints the four shell fields `family level n p` in order with
   actual row counts. Use only the assigned contiguous range. The script
   checks the 124 unique new coordinates and dependency order before any
   action. Run each unstarted assigned line once using
   `"$py" -B -u probes/H1/axis.py run "$family" "$level" "$n" "$p"`.
   The supervisor captures the exit code even on failure. The driver
   exclusively creates `runs/H-ladder-2/$family-$level-$n-$p.jsonl` and
   the supervisor writes the adjacent `.jsonl.status`. Logs stay private.
   The pilot's relative output directory is redirected in a temporary
   working directory. Existing pilot files are never opened for writing.
3. Check the library pin and clean tree before and after each cell. Save
   both files together immediately, including holds and partials. Exit 0
   requires all seven stages as in the pilot, four ordered completed estimates,
   exact or bounded counts matching the preview, nonnegative learner time
   and overhead and peak ≥ base. Exit 75 with one valid `hold` record is a
   preflight skip. Continue independent cells. A mismatch, missing file or
   other exit stops this assignment for inspection. Preserve observations,
   even for failed cells. The coordinator may release remaining independent
   cells after inspection. Never fill in a missing repeat, relaunch a started
   cell or reduce the workload to change an outcome.
4. Monitor in the foreground every few minutes without ending the turn
   mid-run. Use the same live job after a disconnect. Start no new cell with
   less than 3,300 s plus transfer and cleanup time left. Take a private
   snapshot after each cell, and at least every 30 minutes on assignments
   over six hours, preserving partial records under distinct snapshot names.
   Verify archive checksums, paths, contents, statuses and environment and
   have the coordinator commit and push each checkpoint on
   `external/follow-up-audit-2026-12-19`. On interruption reconcile remote
   and branch state, resume only unstarted work on equivalent compute.
   Report holds and unstarted cells. Verify worker and disk removal.

## Safety and projections

The existing 3,300 s watchdog covers planning, setup and all four estimates
combined. The pilot guard requires 3 GiB free plus room for the larger of
1 GiB or ten baseline designs. It monitors available memory and summed
process-tree RSS at about 10 ms intervals and stops at the 3 GiB reserve.
For 1M × 300 the initial check requires about 25.35 GiB available including
the reserve. These are external safety limits. Keep library refusals separate.

Before launch the driver checks the nearest smaller same-family, same-learner
records. For a first step use elapsed seconds times the increase in n, taking
no credit for the width reduction at 100k × 20. With two measured axis points
use the nonnegative local log slope of **total cell elapsed** over their size
ratio. Multiply the last elapsed by the next size ratio raised to that power.
Use first the 10k and 30k timings to reach 100k × 100. For increasing p use
20 and 100, then 100 and 300 at n = 100k. For 300k × 300 project both from
100k × 300 using the measured 30k to 100k n slope at p = 100 and from
300k × 100 using the 20 to 100 p slope at n = 100k. Take the larger. For
1M × 300 use both smaller points at p = 300. For RSS multiply the larger
of the anchor's planning peak and estimation process peak by the same size
ratio, with power one. This deliberately includes fixed costs. A projected
time at least 3,300 s or RSS at least physical RAM less 3 GiB holds that
cell. A predecessor held, refused, guarded or timed out blocks the dependent
step. Do not classify a hold as a measured refusal. Retain the projection
and inputs with the hold. Partial or invalid predecessor records need review.

## Direct controls and interpretation

The separate untimed witness exercises `estimate` directly on 12,000 × 100,
using pilot seeds and options. For point, long and discrete survival at L0,
set `max_memory_bytes` to 1 MiB. Require a PointMemoryError or the panel
LongitudinalMemoryError with matching budget, predicted B greater than
1 MiB and no learner calls. Require the same refusal at B − 1 and an
actual fit at B. Stop if B exceeds 1 GiB. The expected strict comparison is
in the [point estimator](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py)
and [panel guard](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/_memory_guard.py#L2927-L2952).
The test distinguishes a guard that never fires from one that always refuses.
It checks the threshold logic only. The guide explicitly excludes learner
workspace from its estimate.

At the peak repeat the [med](../runs/H-ladder-pilot/med-L1-10000-100.jsonl)
and [imed](../runs/H-ladder-pilot/imed-L1-10000-100.jsonl) L1 increments
were 31.12 and 14.30 design units. Compare all four increments, especially
cold versus warm, and matched L0. In the [point L1](../runs/H-ladder-pilot/point-L1-10000-100.jsonl)
pilot the cold increment was 18.75 units while the largest total peak's
increment was 3.61. Allocator retention and native models affect these ratios.

For the three boundary successes and separate med and imed L0 and L1 default
fits the witness samples arrays at learner entries. It inspects the supplied
matrix, direct ndarray locals of active library frames and their ndarray
bases, accepting only row-aligned float64 blocks exactly equal to every
baseline column. Exclude input aliases and any overlap with an already
counted block. A planted copy, transpose alias, partial and reordered copy
must count one. Adding eight distinct copies must count nine. Report the
largest simultaneous **observed extra baseline copies** with the source
locations, separately from RSS equivalents. This lower bound can miss
objects held in containers, gathers, native allocations and peaks between
calls. It does not establish exact copies at the RSS peak. Escalate more
than eight observed distinct copies for source and documentation review.
A smaller count gives no clearance. Likewise send any plan miss beyond
twice the nearest licensed bound for review.

After reconciliation run `"$py" -B probes/H1/axis.py report` on the worker
with the complete record set. The auditor reviews the 32 family, learner
and axis summaries. Ordinary least squares of log warm median overhead on
log size uses every completed axis cell, separating n and p and excluding
joint sizes. Report measured coordinates. With at least three positive
points the same calculation applies to maximum incremental RSS over repeats.
Mark all predictions for unmeasured axis cells **extrap.** in the order of
`unmeasured_np`. Fewer points or nonpositive data yield no fit. Never use
the launch forecasts as measured slopes or extrapolate joint performance
from separate axes. Interpret against the source algorithms and documented
envelope before calling a finding.

## Launch and restart

Use `bash briefs/short.sh scale2-early "$sha" "$limit_s"` for the first
assignment. The [supervisor](H-ladder-2.sh) gets an integer limit from
remaining lifetime in seconds at dispatch, less 120 seconds. After the
coordinator checks all 15 control rows and both status and warning logs,
release with `touch "$HOME/checked"` within 15 minutes. On a new worker
use a pushed SHA with the identical frozen drivers and reviewed records.
Continue past an existing failure only with explicit coordinator disposition.
Check all existing records before dispatch. For a replacement worker on the
same assignment pass a new lowercase attempt tag as the fourth argument to
short.sh to retain separate environment records. Require the same manual
handshake before resuming an early batch with committed controls. For follow-up assignments use
scale2-light-wide, scale2-learn-mid, scale2-learn-edge-n (first eight),
scale2-learn-edge-p (last eight), or scale2-learn-joint. Any in-progress
cell lasting 1,650 seconds also receives its own immutable snapshot in
`runs/H-ladder-2/inflight`. Never count it as a new cell.
