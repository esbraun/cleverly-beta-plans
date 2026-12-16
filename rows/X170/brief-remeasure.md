# X170 runner brief: re-measure after the F3 and F4 fixes

Run-only (Sonnet 5.5, medium effort). Do not change code, specs, thresholds, seeds or the route;
do not rerun a finished cell to change its number. Report back to the X170 thread ("Speed up
continuous-time survival fits (X170)").

## What runs and why

Eleven harness cells of `ContinuousSurvivalTMLE` on the X170 route (two causes, target times 0.5,
1 and 2, ten-fold cross-fitting, nearly all-distinct exact event times, L0 logistic treatment
model, p = 100), at cleverly-tmle `9cfc0cd6` (branch `claude/project-thread-8jhxx3-x170`: the
final pass on kept times, the walk's price before the fit, the 2 GiB default block cap from
X171-F6), then one calibrator cell at the pre-fix commit. Plan [plan-f3.md](plan-f3.md) section 6
names them. At 10k the default cap keeps 203 of 455 blocks, `1e9` keeps 82 and `8e9` keeps all
(design review); at 30k no budget the runner has keeps every block.

| cell | n | what differs | warm repeats | compares with |
| --- | --- | --- | --- | --- |
| all-n10000 | 10k | `max_memory_bytes=8e9`: every block kept, as before the fix | 3 | calibrator (F3 speedup) |
| after-n10000 | 10k | defaults (2 GiB cap) | 3 | all-n10000 (F4, default walk) |
| b1g-n10000 | 10k | `1e9` | 1 | all-n10000 |
| model-n10000, model-all-n10000 | 10k | the walk calls the hazard models to rebuild a block (a `CoxHazard` subclass), default cap / `8e9` | 3 | each other (F4, model-calling) |
| long-n10000, long-all-n10000 | 10k | `step_size=0.00125`: 17 accepted steps at 10k (X170 thread, all blocks kept, 290 s), default cap / `8e9` | 1 | each other (F4, replay) |
| after-n30000 | 30k | defaults | 3 | ladder-C build-n30000 (744 s), ret-n30000 |
| ret-n30000 | 30k | `12e9`: about ladder-C's retention | 3 | ladder-C build-n30000 (F3 at 30k) |
| b1g-n30000 | 30k | `1e9` | 1 | after-n30000 |
| after-R0 | 100k | defaults; expected `timed_out` at 3 h | 0 | ladder-C build-R0 (8.9 GB peak); F4 at R0 |
| calib-n10000 | 10k | ladder-C's build-n10000 spec at the pre-fix commit `f29d9f85`, on this machine | 3 | all-n10000 |

Every fit also logs each walk pass and the walk plan (kept blocks, predicted peak, memory before
the walk) to `worker.log`, and the record's `measured` holds them, so a timed-out cell still
shows its plan. Expected: about 3 h of 10k and 30k cells, then R0's 3 h budget, then about 15 min
for the calibrator. The fit at R0 warns before any learner that the walk takes about 1.9 to 6.3
hours ([price-R0.md](scale/remeasure/price-R0.md)); `timed_out` is a valid result there.

## Setup

Every command below spells its paths out: a shell variable does not survive between separate
commands.

```bash
cd /home/user/cleverly-tmle && git fetch origin claude/project-thread-8jhxx3-x170 \
  && git checkout 9cfc0cd6
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-8jhxx3-x170-brief main && git checkout -B x170-remeasure 13347602d
mkdir -p /tmp/audit-X170-remeasure
git worktree add -B claude/x170-remeasure /home/user/x170-results 13347602d
```

PIN: cleverly-tmle `9cfc0cd6`; plans `13347602d` (branch `claude/project-thread-8jhxx3-x170-brief`, kept until the cells are registered; its content is on main once the brief merges). Results go to
`/home/user/x170-results` (branch `claude/x170-remeasure`, from `13347602d`), never the checkout
the cells run from. `max_memory_bytes` in a spec is an integer; do not edit specs.

## Command (resumable)

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06 && \
  nohup /home/user/cleverly-tmle/.venv/bin/python ../../rows/X170/scale/remeasure/run.py \
  /tmp/audit-X170-remeasure/cells > /tmp/audit-X170-remeasure/run.log 2>&1 &
```

`run.py` runs the cells in its `ORDER` (the 10k cells first, R0 last) and skips every finished
cell. Run nothing else on the machine while a cell runs (the harness flags a loaded machine); the
checkpoint pushes below are allowed.

## After a restart

A restart can wipe `/tmp`. Rerun the setup (it is safe to repeat), copy every checkpointed cell
back before relaunching, so finished cells are skipped, then run the same command:

```bash
mkdir -p /tmp/audit-X170-remeasure/cells
cp -r /home/user/x170-results/rows/X170/scale/remeasure/cells/* /tmp/audit-X170-remeasure/cells/ 2>/dev/null
```

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the command in
the background, then keep the turn going with foreground sleep-and-check polling every 4 minutes
(an until-loop that sleeps 240 s and prints one line: process alive, cells finished, the last
line of `run.log`), and never end the turn while a cell runs.

## Checkpoints and results

After each finished cell, and at least hourly, copy each cell's `record.json`, `spec.json` and
`worker.log` (not the learner logs, markers or data) to
`/home/user/x170-results/rows/X170/scale/remeasure/cells/<cell_id>/`, commit and push branch
`claude/x170-remeasure`. During after-R0 push its `worker.log` hourly too.

When `run.py` finishes, run the calibrator: the pre-fix library on this machine.

```bash
cd /home/user/cleverly-tmle && git checkout f29d9f85 && uv sync --locked --extra dev \
  && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06 && \
  /home/user/cleverly-tmle/.venv/bin/python -m harness cell \
  ../../rows/X170/scale/remeasure/specs/calib/calib-n10000.json \
  --out /tmp/audit-X170-remeasure/cells/calib-n10000 >> /tmp/audit-X170-remeasure/run.log 2>&1
```

Checkpoint it as above, then

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06 && \
  /home/user/cleverly-tmle/.venv/bin/python -m harness table /tmp/audit-X170-remeasure/cells \
  > /home/user/x170-results/rows/X170/scale/remeasure/table.md
```

commit and push it with `run.log`, and open a plans PR from `claude/x170-remeasure` into main
titled "X170 re-measure cells". If `git push` fails server-side ("commit_refs"), push through
the REST git data API (plans `guide/environment.md`). Report once, at the end or on a failure, to
the X170 thread: the table, each cell's status, the machine's CPU model (`env.cpu_model` in a
record) against ladder-C's (Intel Xeon @ 2.10 GHz, 4 vCPU), and anything that is not `completed`
or `timed_out`. Delete `/tmp/audit-X170-remeasure` and the worktree at the end.

## How the X170 thread reads the cells (registered before the run)

- F3 at 10k: calib-n10000 against all-n10000, warm medians, same machine.
- F4, the default cap costs no meaningful time when a capped cell's warm median wall exceeds its
  all-kept pair's by at most max(5%, three times the larger warm spread), and the same for the
  walk time from the pass lines. Pairs: after/all, model/model-all, long/long-all (one warm fit:
  read the walk time, whose spread the pass lines show).
- A default-walk pair (after/all or model/model-all) over the line: the cap is revisited (plan
  section 5, applied to factored sources only, or a larger default) before the PR. The long pair
  over the line: the technical reference states the trade-off with the measured times, and that
  `max_memory_bytes=` keeps more blocks.
- The model pair's predict is a Cox model's, cheap per row; the cells record its calls, rows and
  seconds, so the cap's cost for a dearer learner is priced as extra rows times that learner's
  cost per row, and stated as such.
- Each pair must take the same steps and halvings and return the same estimates (the records hold
  them): a budget never changes a result.
- R0: its peak bounds the nuisance phase and the walk so far, not the final pass; it is read
  against the walk plan's predicted peak and its kept blocks.
