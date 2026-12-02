# X130 Part A3 runner brief: the reassignment pilot (stage 0, then the gated pilot)

Runner: Sonnet, run-only. This is mechanical work. Do not edit code, gates, seeds, draw counts,
bands, stream labels or results, and never rerun anything to change a result. If something here
does not work as written, stop and report to the X130 thread ("Plan and build nuisance validation
tools") with the command and its output.

The design is `rows/X130/plan-A3.md` rev A3-4, section 6. Every declared quantity is in
`rows/X130/a3-pilot/design.py`.

Cell B's restart after stage 0 (rev A3-5) has its own brief, `runner-brief-A3-cellB-restart.md`, on
its own results branch. Nothing in this brief changes for cell C.

## Estimates

| stage | tasks | CPU-h | wall on 4 cores |
| --- | --- | --- | --- |
| stage 0: entry simulations (100 chunks of 100 draws) and 20 P-ok2 samples | 120 | about 7.7 | about 2 h |
| pilot: 25 arms, 510 samples (runs only for the outcome types stage 0 marks GO) | up to 510 | about 23.5 | about 6 h |

The longest single task is a cell-B P-ok2 sample: about 17 minutes. On `J` cores, divide the wall
times by about `J/4`.

## Repositories and commits

- **Plans:** `esbraun/cleverly-beta-plans`, branch `claude/project-thread-vt4nh2-a3`, at the commit
  the X130 thread names with this brief. It holds this file, the plan, and `rows/X130/a3-pilot/`.
- **Library:** `esbraun/cleverly-tmle` at commit `d816db67` (detached). The pilot needs no library
  change.
- **Results branch:** `claude/project-thread-vt4nh2-a3-run` on the plans repository. You create it
  from the plans commit above and push to it as the run goes.

## Setup (once)

```
cd ~
git clone https://github.com/esbraun/cleverly-beta-plans plans
cd ~/plans
git fetch origin claude/project-thread-vt4nh2-a3
git checkout -b claude/project-thread-vt4nh2-a3-run d5bddbd
git push -u origin claude/project-thread-vt4nh2-a3-run

cd ~
git clone https://github.com/esbraun/cleverly-tmle cleverly-tmle
cd ~/cleverly-tmle && git checkout --detach d816db67

cd ~/cleverly-tmle
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -e ".[pandas]"
```

If a checkout already exists, use it, but check `git -C ~/cleverly-tmle rev-parse HEAD` starts
with `d816db67` and `git -C ~/cleverly-tmle status -s` is empty. `run.py` refuses any other commit.

Set these in every shell that runs a command below:

```
export CLEVERLY_TMLE=~/cleverly-tmle
export PY=~/cleverly-tmle/.venv/bin/python
export J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TRAILERS="<your session's commit trailer lines>"
cd ~/plans/rows/X130/a3-pilot
```

Record the environment once:

```
mkdir -p results && uv pip freeze --python $PY > results/environment.txt && $PY --version >> results/environment.txt && nproc --all >> results/environment.txt
```

## Smoke (about 1.5 minutes on 4 cores, under 5 CPU-minutes)

```
$PY run.py smoke --out /tmp/a3-smoke --jobs $J > /tmp/a3-smoke.log 2>&1; echo exit $?
```

It must end with `exit 0` and a `[smoke] wall ...` line. Every entry "FAILS ENTRY" in the smoke,
and the types read VOID or NO VERDICT. That is expected at 6 draws and 5 refits, and means nothing.
Never point the smoke at `results/`: `run.py` refuses it.

## Keepalive (for both stages)

Start each stage in the background with its log outside the repository. Then poll **in the
foreground**: `sleep 240`, then print one short status line (process alive, `$PY run.py status`,
and the last line of the log), and repeat. Keep your session active the whole time, and never end
your turn mid-run. Push results about every 30 minutes (below).

## Stage 0

```
nohup $PY run.py stage0 --jobs $J > /tmp/a3-stage0.log 2>&1 &
```

It is done when `$PY run.py status` prints `stage0: 120 of 120 tasks done` and the process has
exited. Then apply the stop rule:

```
$PY run.py decide
```

This writes `results/stage0/decision.json` and `results/stage0/summary_stage0.txt`, and prints
two lines, `DECISION cell C: ...` and `DECISION cell B: ...`. Each is GO, STOP or INCOMPLETE. Cell C
is the continuous outcome type. Cell B is the binary type, which also covers L2 at `n = 1000`.

- **INCOMPLETE:** some stage 0 task is missing. Relaunch stage 0 (below), then run `decide` again.
- Push (below), then post `summary_stage0.txt` in full to the X130 thread, with the push commit.
  That is the report of the stop rule.
- **Both STOP:** the run ends here. Do not start the pilot.
- **At least one GO:** start the pilot at once, without waiting for an answer. `run.py pilot` reads
  `decision.json` and runs only the GO types' arms. Never edit `decision.json`.

## The pilot

```
nohup $PY run.py pilot --jobs $J > /tmp/a3-pilot.log 2>&1 &
```

It is done when the process has exited and its log's first line shows all tasks done on a rerun:
`$PY run.py pilot --jobs $J` prints `[run] ...: N of N done; 0 to run`. `status` counts all 510
pilot tasks, including those of a STOP type, which never run. Then:

```
$PY run.py summarize
```

This writes `results/pilot/gates.json` and `results/pilot/summary.txt`.

## Checkpoints and pushing

- Each finished sample is one line in `results/<stage>/<arm>.jsonl`, written and synced when the
  sample completes. Nothing else holds state.
- Push from the running tree about every 30 minutes, after `decide`, and at the end:

  ```
  ~/plans/rows/X130/a3-pilot/push_results.sh
  ```

  It adds `results/` with `git add -f`, so any ignored file such as a `.gz` is included. It commits
  "X130 A3 pilot: results checkpoint <time>" with `$TRAILERS`, pushes to
  `claude/project-thread-vt4nh2-a3-run`, and prints the commit. If a push fails with
  "commit_refs", use the REST git data API.

## Relaunch after a stop or a machine restart

- **New machine:** do the setup. Then check out `claude/project-thread-vt4nh2-a3-run` at its
  pushed head instead of creating it, which restores `results/`.
- Rerun the same stage command, for example `nohup $PY run.py stage0 --jobs $J > /tmp/a3-stage0.log 2>&1 &`.
  It skips every sample already recorded. If a line was cut by the stop, it prints
  `[resume] dropped 1 incomplete line(s)`, and that sample reruns from its own seeds.
- A sample recorded with `status` other than `ok` (`error`, `refused` or `too few refits`) is final.
  It is never refilled. The summary counts it.

## When it finishes

- Push a last time. Post to the X130 thread:
  - the final commit on `claude/project-thread-vt4nh2-a3-run`;
  - `results/stage0/summary_stage0.txt` (already posted after `decide`, so just link it);
  - `results/pilot/summary.txt` in full;
  - the wall time and CPU-h of each stage;
  - the count of non-`ok` records;
  - the last 20 lines of each log.
- Do not open a pull request, and do not interpret the gates. The X130 thread reads them.
