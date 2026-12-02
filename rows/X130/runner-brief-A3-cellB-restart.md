# X130 Part A3 runner brief: cell B restart (stage 0b, then cell B's pilot arms)

Runner: Sonnet, run-only. This is mechanical work. Do not edit code, gates, seeds, draw counts,
bands, stream labels or results, and never rerun anything to change a result. If something here
does not work as written, stop and report to the X130 thread ("Plan and build nuisance validation
tools") with the command and its output.

The design is `rows/X130/plan-A3.md` rev A3-6, section 6 ("Stage 0b"). Every declared quantity is in
`rows/X130/a3-pilot/design.py`. In stage 0, P-ok2 failed entry on L2 at `n = 4000`, so cell B
stopped. This run restarts cell B only, with two B2 witnesses, P-ok3 and P-ok4. Each has its own
entry, samples and stop rule. **Cell C is not rerun**: its stage 0 results and its pilot stay as
they are, on `claude/project-thread-vt4nh2-a3-run`.

## Estimates

| stage | tasks | CPU-h | wall on 4 cores |
| --- | --- | --- | --- |
| stage 0b: each witness's entry (20 chunks of 100 draws) and 10 samples, for P-ok3 and P-ok4 | 60 | about 7 | about 1.8 h |
| cell B's pilot arms (only if stage 0b marks cell B GO) | 260 | about 16 | about 4.1 h |

The longest single task is a P-ok4 sample: about 15 minutes. If stage 0b stops one witness, its
30 pilot samples do not run (230 tasks, about 9 CPU-h). On `J` cores, divide the wall times
by about `J/4`.

## Repositories and commits

- **Plans:** `esbraun/cleverly-beta-plans`. The code is on branch `claude/project-thread-vt4nh2-a3`
  at `<A3-6_COMMIT>`, the commit the X130 thread names with this brief.
- **Stage 0's results:** branch `claude/project-thread-vt4nh2-a3-run` at `47557b1`. It holds
  `results/stage0/`, whose P-qg entries stage 0b keeps.
- **Library:** `esbraun/cleverly-tmle` at commit `d816db67` (detached), as before.
- **Results branch:** `claude/project-thread-vt4nh2-a3-run-b`, a new branch. You create it from
  `47557b1` and merge the code commit into it. It is separate from the cell C run branch, so this
  run can go while cell C's pilot is still running elsewhere, and the two never push to the same
  branch.

## Setup (once)

```
cd ~
git clone https://github.com/esbraun/cleverly-beta-plans plans-b
cd ~/plans-b
git fetch origin claude/project-thread-vt4nh2-a3 claude/project-thread-vt4nh2-a3-run
git checkout -b claude/project-thread-vt4nh2-a3-run-b 47557b1
git merge --no-edit <A3-6_COMMIT>
git push -u origin claude/project-thread-vt4nh2-a3-run-b

cd ~
git clone https://github.com/esbraun/cleverly-tmle cleverly-tmle
cd ~/cleverly-tmle && git checkout --detach d816db67
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -e ".[pandas]"
```

The merge must report no conflict: the run branch adds only `rows/X130/a3-pilot/results/`. If it
conflicts, stop and report. Check that `ls ~/plans-b/rows/X130/a3-pilot/results/stage0/` lists
`decision.json`.

If a cleverly-tmle checkout already exists, use it, but check `git -C ~/cleverly-tmle rev-parse HEAD`
starts with `d816db67` and `git -C ~/cleverly-tmle status -s` is empty. `run.py` refuses any other
commit.

Set these in every shell that runs a command below:

```
export CLEVERLY_TMLE=~/cleverly-tmle
export PY=~/cleverly-tmle/.venv/bin/python
export J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TRAILERS="<your session's commit trailer lines>"
export RESULTS_BRANCH=claude/project-thread-vt4nh2-a3-run-b
cd ~/plans-b/rows/X130/a3-pilot
```

`RESULTS_BRANCH` makes `push_results.sh` push to the restart branch. Never push this run to
`claude/project-thread-vt4nh2-a3-run`.

Record the environment once:

```
uv pip freeze --python $PY > results/environment-b.txt && $PY --version >> results/environment-b.txt && nproc --all >> results/environment-b.txt
```

## Smoke (about 3 to 5 minutes on 4 cores, about 6 CPU-minutes)

```
$PY run.py smoke --out /tmp/a3-smoke --jobs $J > /tmp/a3-smoke.log 2>&1; echo exit $?
```

It must end with `exit 0` and a `[smoke] wall ...` line. Every entry "FAILS ENTRY" in the smoke,
and the types read VOID or NO VERDICT. That is expected at 6 draws and 5 refits. Never point the
smoke at `results/`.

## Keepalive

Start each stage in the background with its log outside the repository. Then poll **in the
foreground**: `sleep 240`, then print one short status line (process alive, `$PY run.py status`,
and the last line of the log), and repeat. Keep your session active the whole time, and never end
your turn mid-run. Push results about every 30 minutes (below).

## Stage 0b

```
nohup $PY run.py stage0b --jobs $J > /tmp/a3-stage0b.log 2>&1 &
```

It is done when `$PY run.py status` prints `stage0b: 60 of 60 tasks done` and the process has
exited. Then apply the stop rule:

```
$PY run.py decide0b
```

This writes `results/stage0b/decision.json` and `results/stage0b/summary_stage0b.txt`. It prints
one line per witness, `WITNESS P-ok3: GO|STOP ...` and `WITNESS P-ok4: GO|STOP ...`, then
`DECISION cell B: ...`: GO, STOP or INCOMPLETE. Cell B is GO when stage 0's P-qg entries stand and
at least one witness is GO. It reads stage 0's P-qg entries from `results/stage0/decision.json`
and marks them "(stage 0, kept)".

- **INCOMPLETE:** some stage 0b task is missing. Relaunch stage 0b (below), then run `decide0b` again.
- Push (below), then post `summary_stage0b.txt` in full to the X130 thread, with the push commit.
- **STOP:** the run ends here. Do not start the pilot.
- **GO:** start cell B's pilot at once, without waiting for an answer, even if one witness is STOP.
  `pilot` skips a stopped witness's arm by itself. Never edit `decision.json`, and never add,
  drop or replace a witness.

## Cell B's pilot

```
nohup $PY run.py pilot --cells B --jobs $J > /tmp/a3-pilot-b.log 2>&1 &
```

Always pass `--cells B`: it runs only cell B's arms (B and L2 at `n = 1000`), never cell C's. The
log reads `[pilot] cells GO: ['B'] (decisions from {'C': 'stage0', 'B': 'stage0b'})`. If a witness
stopped, a line before it reads `[pilot] witness arms not run (their stage 0b rule stopped them): [...]`.

It is done when the process has exited and a rerun of the same command prints
`[run] ...: N of N done; 0 to run`. `status` counts all pilot tasks, including cell C's, which are
not on this branch, so do not wait on its pilot line. Then:

```
$PY run.py summarize --cells B
```

This writes `results/pilot/gates-B.json` and `results/pilot/summary-B.txt`. Its S6 line reads "no
P-ins reading": S6 is computed later by the thread's declared `run.py combine` step, over both
results branches. Do not run `combine` yourself.

## Checkpoints and pushing

- Each finished sample is one line in `results/<stage>/<arm>.jsonl`, written and synced when the
  sample completes.
- Push from the running tree about every 30 minutes, after `decide0b`, and at the end:

  ```
  ~/plans-b/rows/X130/a3-pilot/push_results.sh
  ```

  With `RESULTS_BRANCH` set as above, it pushes to `claude/project-thread-vt4nh2-a3-run-b` and
  prints the commit. If a push fails with "commit_refs", use the REST git data API.

## Relaunch after a stop or a machine restart

- **New machine:** do the setup, but check out `claude/project-thread-vt4nh2-a3-run-b` at its pushed
  head instead of creating it and merging.
- Rerun the same stage command. It skips every sample already recorded, and drops a line cut by
  the stop (`[resume] dropped 1 incomplete line(s)`).
- A sample recorded with `status` other than `ok` is final. It is never refilled.

## When it finishes

- Push a last time. Post to the X130 thread:
  - the final commit on `claude/project-thread-vt4nh2-a3-run-b`;
  - `results/stage0b/summary_stage0b.txt` (already posted after `decide0b`, so just link it);
  - `results/pilot/summary-B.txt` in full;
  - the wall time and CPU-h of each stage;
  - the count of non-`ok` records;
  - the last 20 lines of each log.
- Do not merge branches, open a pull request, or interpret the gates. The X130 thread reads them.
