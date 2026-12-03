# X139 runner brief: PR B equivalence check and performance cells (plan 11.6)

Run-only. Do not change code, thresholds, seeds, tests or artifacts, and do not rerun to change a
result. Report back to the X139 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9FnsDQdXCWiidXRzGU7PBYv)
when done or blocked.

## Commits

- base: cleverly-tmle `564c2de8` (PR A head, branch `claude/project-thread-fq426a`). PR A changes
  nothing in the continuous-time longitudinal engine after it (ed99e875 to 564c2de8 is tests and
  docs), so PR A's 5.1 second-pass output for `continuous_time_longitudinal` (at ed99e875) is the
  equivalence base and is not rerun.
- candidate: cleverly-tmle `0749ea70` (PR B head, branch `claude/x139-pr-b`).
- scripts: cleverly-beta-plans `rows/X139/evidence/equivalence.py`,
  `rows/X139/evidence/pr-b/perf_b.py` and `rows/X139/evidence/pr-b/run_b.sh` on branch
  `claude/project-thread-fq426a`.

## Setup (cloud runner, 4 vCPU, 15.7 GiB)

Memory: no cell needs more than about 6 GiB predicted (L2 walked whole 5.9 GiB; L5 is capped at
an 8 GiB budget and predicted 5.1 GiB whole), so the machine holds one large cell beside the
equivalence run. `run_b.sh side` runs its cells one after another, never two at once. Check
`free -g` shows at least 15 GiB total, else report and stop.

If `~/cleverly-tmle/.venv` does not exist, create it first (one time, a few minutes):
`cd ~/cleverly-tmle && uv sync --extra dev --extra study` (docs/development/testing-strategy.md).

```bash
cd ~/cleverly-tmle   # the venv above lives here
git fetch origin claude/project-thread-fq426a claude/x139-pr-b
git worktree add --detach /tmp/x139b/base 564c2de8
git worktree add --detach /tmp/x139b/cand 0749ea70
for arm in base cand; do cp src/cleverly/_version.py /tmp/x139b/$arm/src/cleverly/; done
PLANS=~/cleverly-beta-plans
git -C $PLANS fetch origin claude/project-thread-fq426a claude/x139-equivalence-run
git -C $PLANS checkout -B claude/project-thread-fq426a origin/claude/project-thread-fq426a
# Record the machine (the equivalence base ran on another runner):
mkdir -p /tmp/x139b/out
{ lscpu; $HOME/cleverly-tmle/.venv/bin/pip freeze; $HOME/cleverly-tmle/.venv/bin/python -c "import numpy; numpy.show_config()"; } > /tmp/x139b/out/machine.txt 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=~/cleverly-tmle/.venv/bin/python
mkdir -p /tmp/x139b/out/eq /tmp/x139b/out/perf
```

Check each arm imports its own tree:
`cd /tmp/x139b/cand && PYTHONPATH=/tmp/x139b/cand/src $PY -c "import cleverly; print(cleverly.__file__)"`
must print `/tmp/x139b/cand/src/cleverly/__init__.py` (likewise `base`).

## Part 1: equivalence (plan 5.1 rule), about 1 to 2 hours

```bash
cd /tmp/x139b/cand && PYTHONPATH=/tmp/x139b/cand/src nohup $PY $PLANS/rows/X139/evidence/equivalence.py \
  run --out /tmp/x139b/out/eq/candidate --jobs 2 --only continuous_time_longitudinal > /tmp/x139b/eq.log 2>&1 &
```

When it prints `done` (or `FAILED`), take the base from the results branch and compare:

```bash
mkdir -p /tmp/x139b/out/eq/base
git -C $PLANS show origin/claude/x139-equivalence-run:rows/X139/evidence/5.1/candidate-ed99e875/continuous_time_longitudinal.csv.gz \
  > /tmp/x139b/out/eq/base/continuous_time_longitudinal.csv.gz
$PY $PLANS/rows/X139/evidence/equivalence.py compare /tmp/x139b/out/eq/base /tmp/x139b/out/eq/candidate \
  > /tmp/x139b/out/eq/compare-B.json
```

If `compare-B.json` says `regenerate: true` for a reason other than a lost replicate, run the
base on this machine before reporting, so a CPU or library difference cannot pass for a code
change: `git worktree` 564c2de8 is already at `/tmp/x139b/base`;
`cd /tmp/x139b/base && PYTHONPATH=/tmp/x139b/base/src $PY $PLANS/rows/X139/evidence/equivalence.py run --out /tmp/x139b/out/eq/base-here --jobs 2 --only continuous_time_longitudinal`,
then compare `base-here` against `candidate` into `compare-B-here.json`, and report both.

## Part 2: performance cells

`run_b.sh` runs every cell; each writes `<name>.json` (and `<name>.frame.csv`), a `.started`
marker, and an `exits.txt` line. A cell started before and without a JSON was killed: the
script records `<name>.killed`, skips it and moves on (report it; never rerun it with other
settings).

1. Beside Part 1, start the memory-light and long cells (the L4 guard cells, the base L2
   refusal, and L5 under an 8 GiB budget, about 5 GiB):
   `PLANS=$PLANS PY=$PY nohup $PLANS/rows/X139/evidence/pr-b/run_b.sh side > /tmp/x139b/perf-side.log 2>&1 &`
2. When Part 1 is done and `side` has finished, run the timed cells with nothing else running
   (L1 paired base and candidate, three each, alternating order; L2; L2s untraced and traced;
   L3 untraced and traced):
   `PLANS=$PLANS PY=$PY nohup $PLANS/rows/X139/evidence/pr-b/run_b.sh alone > /tmp/x139b/perf-alone.log 2>&1 &`

What the thread reads from the JSONs (for your report, list them; do not judge):
L1 `wall_s` per arm; L2-base `status` (expect `refused`); L2 and L2s `status`, `wall_s`,
`frame_sha256`, `record_summary`, `walks` (passes, replayed) and `resident`; L2s-traced and
L3-traced `traced_peak` against `predicted_run`; L3 and L1-cand `walks.walk_node_seconds_per_cell`
with `resident` null; L4 `traced_peak` against `predicted_run`; L5 `status`, `wall_s`, `phases`,
`walks`.

## Keepalive, checkpoints, relaunch

- Keep the session active for the whole run with foreground polling every few minutes (tail the
  logs, list the output JSONs); never end the turn mid-run. A bare foreground `sleep` may be
  blocked by the harness: wait with the Monitor tool and an until-loop (for example until a new
  JSON appears or five minutes pass), then check again. Cloud machines restart idle sessions
  and kill background jobs.
- After each finished cell or module, copy its outputs to `$PLANS/rows/X139/evidence/pr-b/runs/`
  (equivalence files under `runs/eq/`), `git add -f` (plans ignores `*.gz`), commit and push to
  the plans branch `claude/x139-pr-b-run` (create it from `origin/claude/project-thread-fq426a`).
  Push at least every 30 minutes.
- After a restart: recreate the worktrees if missing, restore finished outputs from that branch
  into `/tmp/x139b/out/` (JSONs, `.started` and `.killed` markers, `exits.txt`), and relaunch the
  same command; `equivalence.py run` skips written modules and `run_b.sh` skips finished cells
  (a cell whose `.started` marker came back without its JSON was cut by the restart: delete
  that `.started` marker before relaunching, and say so in the report).
- A cell that fails or is killed (out of memory) is recorded as such in its log; report it, do
  not fix it and do not rerun it with other settings.

## Where results go

Commit every output, `compare-B.json` and the logs under `rows/X139/evidence/pr-b/runs/` on
`claude/x139-pr-b-run` in cleverly-beta-plans. Do not open a PR. Report to the X139 thread: the
branch head; from `compare-B.json` regenerate true/false, flips and worst scaled difference; and
per perf JSON its `status`, `wall_s`, `traced_peak`, `predicted`, `memory`, `resident`, `walks`
and `frame_sha256`, plus `machine.txt`.

## Part 3: traced cells after the L4 fix

Parts 1 and 2 found the whole walk holding a fifth node state (L4 n 2,000 whole and L3 traced at
about 1.2x the prediction). The fix is cleverly-tmle `2fa1d7ae` (branch `claude/x139-pr-b`); it
changes memory only, not results. Rerun the L4 cells and the traced L3 cell on it, with nothing
else running (about 30 minutes):

```bash
cd ~/cleverly-tmle && git fetch origin claude/x139-pr-b
git worktree add --detach /tmp/x139b/fix 2fa1d7ae
cp src/cleverly/_version.py /tmp/x139b/fix/src/cleverly/
git -C $PLANS fetch origin claude/project-thread-fq426a
git -C $PLANS checkout -B claude/project-thread-fq426a origin/claude/project-thread-fq426a
cd /tmp/x139b/fix && PYTHONPATH=/tmp/x139b/fix/src $PY -c "import cleverly; print(cleverly.__file__)"  # /tmp/x139b/fix/src/...
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir -p /tmp/x139b/out/perf-fix
OUT=/tmp/x139b/out/perf-fix PLANS=$PLANS PY=$PY nohup $PLANS/rows/X139/evidence/pr-b/run_b.sh fix > /tmp/x139b/perf-fix.log 2>&1 &
```

Same keepalive, checkpoint and relaunch rules as above. Commit the outputs under
`rows/X139/evidence/pr-b/runs/perf-fix/` (and `perf-fix.log`) on `claude/x139-pr-b-run`, and
report per cell `status`, `wall_s`, `traced_peak`, `predicted_run`, `resident` and
`frame_sha256` to the X139 thread.
