# H1 and H2 scale ladder pilot

Run [ladder.py](../probes/H1/ladder.py) from the reviewed plans commit containing
this brief. Record its full SHA before dispatch. Library pin
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. This is the smallest n-axis
timing cell per route and learner under [§7](../../external-follow-up-audit.md).
The outputs are reusable ladder measurements. Preserve the [H1](../runs/H1/)
and [H2](../runs/H2/) Windows records separately. These fixed inputs assess
resource use and fit counts only. No inferential study, Monte Carlo SE,
coverage judgement, registered rerun or statistical alarm applies.

## Assignment and setup

The auditor pilots one cell per configuration. The coordinator owns launches,
checkpoint transfers and Git. Use one otherwise idle Linux worker per concurrent
assignment, eight available vCPUs and 32 GiB provisioned RAM, no tighter quota
or memory limit. Run cells serially per worker. Verify effective affinity and
limits before starting. Follow the [handoff](../handoff.md) and
[worker guide](../../../guide/study-vm.md). Keep credentials and transfer logs
private. Hold unallocated cells in the queue. Do no desktop computation.

Start in the audit directory of a clean checkout at the assigned plans SHA.
Set `sha` to that full SHA and `root` to an absolute path to the clean pinned
library checkout, with its project files, lock and source. Put the environment
outside both checkouts. Use the study extra for CatBoost.

```bash
set -euo pipefail
pin=e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
test "$(git rev-parse HEAD)" = "$sha"
test -z "$(git status --porcelain)"
test "$(git -C "$root" rev-parse HEAD)" = "$pin"
test -z "$(git -C "$root" status --porcelain)"
export UV_PROJECT_ENVIRONMENT="$HOME/work/env"
export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 POLARS_MAX_THREADS=1
uv sync --project "$root" --locked --python 3.13 --extra dev --extra study
py="$UV_PROJECT_ENVIRONMENT/bin/python"
"$py" -B - "$root" <<'PY'
import sys
from pathlib import Path
import cleverly, catboost, psutil
assert Path(cleverly.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve() / "src")
PY
```

## Cells and procedure

Use n = 10,000 and p = 100, both L0 and L1, for **each** row. Fixed seeds
apply to the generator, estimator and CatBoost. All routes use two folds,
one job and the previous pilot laws in [point.py](../probes/H1/point.py),
[family_scale.py](../probes/H1/family_scale.py) and [panel.py](../probes/H2/panel.py).
The last column gives planning references from previous fit counts, including
the two upper bounds. Check the actual same-cell plan every time.

| Family | Target and dimensions | Seed | Expected fits per estimate |
| --- | --- | ---: | ---: |
| point | continuous-outcome ATE, randomized binary treatment | 402 | 4 |
| cond | conditional contrast, one linear modifier, by arm | 7319 | 6 |
| tilt | incremental effects at 1, 2 and 0.5 | 7319 | 4 |
| shift | continuous shifts of 0, 0.25 and 0.5, cap 4 for positive shifts | 7319 | 8 |
| long | two treatment nodes, one time-varying covariate, always vs never | 402 | ≤12 |
| surv | discrete grid 1 and 2, always vs never at horizon 2 | 402 | ≤10 |
| med | interventional mediation, one intermediate confounder and mediator | 7319 | 20 |
| imed | incremental mediation at 0.5 and 2 on the same law | 7319 | 20 |

First allocate L0 in table order, then L1 in table order. Give each pair to
only one worker. In a continued allocation take only unstarted pairs. For each
assigned pair substitute the row and level for `family` and `level` below.
Run once, inspect and save the checkpoint before the next cell.

```bash
file="runs/H-ladder-pilot/$family-$level-10000-100.jsonl"
test ! -e "$file"
test "$(git -C "$root" rev-parse HEAD)" = "$pin"
rc=0
"$py" -B -u probes/H1/ladder.py "$family" "$level" 10000 100 || rc=$?
test -z "$(git -C "$root" status --porcelain)"
printf 'exit=%s file=%s\n' "$rc" "$file"
```

Budget a few minutes for all L0 cells. For L1, a **planning assumption** of
5–20 seconds per model across 336 fits gives 28–112 minutes plus imports
and overhead. This is an uncertain budget, with no Linux timing yet. The
[single earlier point fit](../runs/H1/L1-pilot.jsonl) spent 351.59 seconds
on four models on a shared Windows host with ten learner threads. That rate
would exceed an hour for either mediation cell. Inspect the first L1 cold
and warm times before allocating more workers. Each cell has its own
3,300-second cap including both subprocesses. Leave time for transfer and
cleanup. Keep a cell queued if its allocation cannot cover the cap. If pilot
results require a different design, stop that assignment and return to the
auditor for a new brief.

## Measurement and interpretation

- L0 uses logistic regression or least squares on the first five supplied
  columns. L1 takes all supplied columns, CatBoost classifier or regressor,
  500 iterations, depth 6, `thread_count=8` on training and prediction,
  `verbose=0` and `allow_writing_files=False`. The wrappers forward sample
  weights. They measure supplied learner cost. These cells do not test native
  thread enforcement or the library's recognition of bare CatBoost classes.
- A separate fresh subprocess calls `planned_fits` before estimation. A plan
  should invoke no learner. A second fresh subprocess for the cell runs a
  cold estimate and three warm estimates, each constructing a fresh study
  and calling `estimate` including identification on the same synthetic
  frame. Imports, input setup, planning, garbage collection, post-fit calls
  and checkpoint I/O lie outside the estimate clock. No other tools run
  between repeats. Report cold separately and median repeats 1–3 for each
  component. Separate medians need not add.
- Learner time is the union of wall intervals in instrumented fit and
  prediction methods, including model construction and column selection.
  Overhead is wall less that union, including wrapper bookkeeping outside
  the measured intervals. The overlap control requires four seconds for
  intervals (2,4), (1,3), (2,3), (5,6). Count attempted fits, including
  failures. Compare completed estimates to exact totals or the inclusive
  planned range. Synthetic counts outside each range must fail. Report
  any disagreement to the auditor and flag a more than twofold miss against
  the nearest valid bound for §7 review. A loose upper bound alone establishes
  no miss.
- The supervisor sums worker and descendant RSS in bytes at start, end and
  roughly every 10 ms, excluding itself. The largest per-estimate peak across
  repeats is the cell peak. Whole-process peak includes setup. Sampling can
  miss short spikes or count shared pages twice. For each estimate let
  `D = 8 × max(n × p, max(rows × columns))`, using all matrices presented
  to the learner wrappers before slicing, for both fitting and prediction.
  One unit represents the largest observed dense float64 design including
  the baseline covariates as a candidate. Report `(peak − base) / D` for
  the repeat with the largest absolute peak. Its base includes input,
  imports and retained allocations. Keep `(peak − base) / (8np)` for comparison
  and the maximum incremental bytes across repeats. These RSS equivalents
  include learner and temporary allocations. A value above eight calls
  for direct investigation of simultaneously live buffers before claiming
  excess library copies. A smaller value cannot rule out such copies.
- Preflight reserves 3 GiB plus room for the larger of 1 GiB and ten
  baseline designs. The supervisor stops the process group below 3 GiB
  available or at machine RAM less 3 GiB in summed RSS. Separate harness
  guards from library guards, refusals, timeouts and crashes. Report the
  stage that stopped. A planning stop leaves estimates unobserved.

## Checkpoints

Poll in the foreground every few minutes throughout. Never end a turn
mid-run. The probe exclusively creates its file and flushes each record
to disk. Completed cells have seven JSON lines in order, environment,
plan, four estimates indexed 0–3 and summary. Verify input identity,
versions, controls, counts, nonnegative components, RSS, statuses and
exit code. A nonzero exit or incomplete file requires inspection. Save
all records including any partials. Never fill in missing warm repeats or
rerun a cell to change its result. Inspect live processes and snapshots
after interruption. Resume only unstarted cells on equivalent workers.

After each cell save a private snapshot, verify checksums, paths and
contents, and have the coordinator commit and push that checkpoint to
`external/follow-up-audit-2026-12-19`. Confirm worker and disk cleanup.
Report incomplete and unstarted work. Larger axes, fitted exponents, joint
wide point, longitudinal and survival calls and isolated post-fit tools
including default sensitivity and refutation need subsequent briefs.
