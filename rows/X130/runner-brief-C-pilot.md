# X130 Part C runner brief: the `learner-assessment-longitudinal` pilot

Runner: Sonnet, run only. The work is mechanical. Do not change code, thresholds, seeds, tests,
laws, pipelines, counts or artifacts. Never rerun to change a result, and never refill a lost
key. If anything here does not work as written, stop and report to the X130 thread
("Plan and build nuisance validation tools"). Do not improvise a fix.

This is the **pilot** (plan-C rev C4, section 5.4), not the declared run. The declared run
refuses to start until the X130 thread fills `PILOT_RECORD` from this pilot's verdicts. Do not
try to start it.

## What and how long

- Repo `esbraun/cleverly-tmle`. Code commit **`712deb2457b34e262d569a342ba06ff1fb94ccd7`**, the
  head of `claude/project-thread-vt4nh2-c` after implementation review C1's remediation.
- Placement: **one cloud runner with 4 cores, unsharded.** The run is about 8.8 CPU-h, which is
  about 2.5 h of wall time on 4 cores. Sharding would save little, because one cell (the P-ok-SL
  ladder) carries more than half the cost and its keys already spread over the 4 cores.
- Budget, measured by the pilot smoke at the code commit (one process per key,
  `OMP_NUM_THREADS=1`):

  | kind | CPU-h |
  | --- | --- |
  | ladder | 5.13 |
  | direct simulation | 2.88 |
  | slope | 0.45 |
  | history | 0.26 |
  | density, balance and the three oracles | 0.03 |
  | **total** | **8.76** |

- The pilot has 4,120 keys. The longest single key is a P-ok-SL ladder data set, about 7 minutes.
- Measured CPU-seconds per key, for the budget check:

  | kind | pipeline | keys | seconds per key |
  | --- | --- | --- | --- |
  | ladder | P-ok-SL | 40 | 415 |
  | ladder | P-ins | 40 | 46 |
  | history | P-gSL | 40 | 22 |
  | direct | P-gSL@1000 | 400 | 22 |
  | direct | P-ok-SL@1000 | 400 | 3.5 |
  | slope | P-ok-SDR-SL | 400 | 3.6 |
  | slope | P-ok-SL | 40 | 3.5 |
  | everything else | | 2,720 | 0.6 or less |

## Branches

- `claude/project-thread-vt4nh2-c-pilot-base` points at the code commit and never moves. It
  already exists. The run tree tracks it, because the run guard needs HEAD equal to its pushed
  upstream on a clean tree.
- `claude/project-thread-vt4nh2-c-pilot-run` starts at the code commit and already exists. It
  receives the checkpoint pushes and the final results commit, pushed from the push worktree
  only. Never push to it from the run tree.

Before you start, check that both branches point at the code commit:

```
git ls-remote https://github.com/esbraun/cleverly-tmle.git 'refs/heads/claude/project-thread-vt4nh2-c-pilot*'
```

Both lines must show `712deb2457b34e262d569a342ba06ff1fb94ccd7`. If the base branch does not,
stop and report. The run branch moves once you start pushing checkpoints; on a first start it
must still be at the code commit.

## Setup

The constraints file is in the plans repository at
`rows/X130/c-run/constraints.txt` (branch `claude/project-thread-vt4nh2-c`). It pins numpy
2.5.5, scipy 1.18.1, scikit-learn 1.9.1, pandas 3.1.2 and threadpoolctl 3.8.0. The pilot's
resume key records the Python and library versions, so install exactly these, on Python
3.13.14:

```
git clone https://github.com/esbraun/cleverly-tmle.git ~/lal && cd ~/lal
git fetch origin claude/project-thread-vt4nh2-c-pilot-base claude/project-thread-vt4nh2-c-pilot-run
git checkout -b pilot-base --track origin/claude/project-thread-vt4nh2-c-pilot-base
git rev-parse HEAD     # must print 712deb2457b34e262d569a342ba06ff1fb94ccd7
cat > /tmp/lal-constraints.txt <<'EOF'
numpy==2.5.5
scipy==1.18.1
scikit-learn==1.9.1
pandas==3.1.2
threadpoolctl==3.8.0
EOF
uv venv --python 3.13.14 && uv pip install -e ".[dev]" -c /tmp/lal-constraints.txt
.venv/bin/python -c "import numpy, scipy, sklearn, pandas, threadpoolctl, platform; \
  print(platform.python_version(), numpy.__version__, scipy.__version__, sklearn.__version__, \
  pandas.__version__, threadpoolctl.__version__)"
git worktree add ~/lal-push origin/claude/project-thread-vt4nh2-c-pilot-run -b pilot-push
git status -s          # must print nothing
```

- The version line must print `3.13.14 2.5.5 1.18.1 1.9.1 3.1.2 3.8.0`. If it does not, stop
  and report.
- The constraints file is written to `/tmp`, outside the repository. A file inside `~/lal` would
  make the tree dirty, and the run would refuse to start.

Set every thread variable to 1 in every shell that runs Python. The pilot refuses to start
otherwise:

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

## Smoke first

Run the pilot's smoke, about 10 minutes. It takes 2 keys per cell (62 keys) on the `smoke`
stream, which the pilot never uses, so it cannot touch a pilot result:

```
cd ~/lal
.venv/bin/python -m tests.canonical.learner_assessment_longitudinal.regenerate \
    --pilot --scale 0.01 --jobs 4 --output /tmp/lal-smoke > /tmp/lal-smoke.log 2>&1
tail -n 3 /tmp/lal-smoke.log
```

- The last line must read `pilot whole wrote /tmp/lal-smoke; complete: True`.
- `/tmp/lal-smoke/pilot-verdicts.json` must exist.
- The smoke prints stop rules and a family product near 0.82. **That is expected.** The stop
  rules count against the pilot's 40 or 400 data sets, and the smoke has 2 per cell. Ignore the
  smoke's verdicts.
- If the smoke exits non-zero or prints `complete: False`, stop and report the last 30 lines of
  `/tmp/lal-smoke.log`.
- Then check `git status -s` in `~/lal` prints nothing.

## The pilot

Start it in the background from `~/lal`, with its output and log outside the repository:

```
cd ~/lal
nohup .venv/bin/python -m tests.canonical.learner_assessment_longitudinal.regenerate \
    --pilot --output /tmp/lal-pilot --jobs 4 > /tmp/lal-pilot.log 2>&1 &
```

- The pilot takes `--output`, `--jobs`, `--fresh`, `--shard` and `--scale` only. Pass exactly
  the flags above. **Never pass `--fresh`, `--shard` or `--scale`.**
- The pilot refuses to start in four cases. Report the refusal text and stop:
  - the tree is dirty;
  - HEAD is not equal to its upstream;
  - `cleverly` is imported from somewhere other than this tree's `src`;
  - any thread variable is not 1.
- The first log line is `pilot whole: 4120 keys into /tmp/lal-pilot`.
- Everything the pilot writes goes into `/tmp/lal-pilot`:
  - `pilot.json`, its stamp and resume key;
  - `checkpoints/`, one file per finished key;
  - `run.log`;
  - at the end, `pilot-verdicts.json`, `pilot-replicates.csv` and, only if a key was lost,
    `pilot-failures.csv`.

## Keep the session alive

Never end your turn while the pilot is alive. Poll in the foreground with sleep-and-check, a few
minutes at a time:

```
sleep 240; pgrep -f "learner_assessment_longitudinal.regenerate --pilot" >/dev/null && echo alive || echo stopped; \
  find /tmp/lal-pilot/checkpoints -name '*.pkl.gz' | wc -l; tail -n 2 /tmp/lal-pilot.log
```

Print one short status line per poll: alive or stopped, the checkpoint count (of 4,120), and the
last log line.

If a foreground `sleep` is refused, wait with the Monitor tool instead. Give it this until-loop,
which ends when the pilot exits, with a timeout of 30 minutes, and re-arm it on each expiry:

```
until ! pgrep -f "learner_assessment_longitudinal.regenerate --pilot" >/dev/null; do
  echo "checkpoints $(find /tmp/lal-pilot/checkpoints -name '*.pkl.gz' | wc -l)"; sleep 300; done
echo "pilot exited"; tail -n 5 /tmp/lal-pilot.log
```

**Budget check.** The checkpoint count grows unevenly, because ladder keys are slow and direct
draws are fast, so read the wall time instead. If the pilot is still running after 3.8 h on
4 cores (1.5 times its estimate), post that to the X130 thread with the checkpoint count. Keep
running unless the thread says stop.

## Push checkpoints as you go

At least every hour, and again when the pilot finishes, copy the output into the push worktree
and push it. `git add -f` is needed because `.gz` files may be ignored:

```
rsync -a --delete /tmp/lal-pilot/ ~/lal-push/runs/learner-assessment-longitudinal-pilot/
cp /tmp/lal-pilot.log ~/lal-push/runs/learner-assessment-longitudinal-pilot-console.log
cd ~/lal-push && git add -f runs && \
  git commit -q -m "learner-assessment-longitudinal pilot checkpoints $(date -u +%FT%TZ)" && \
  git push -q origin HEAD:claude/project-thread-vt4nh2-c-pilot-run
```

- Post each push's commit to the X130 thread.
- Never run git commands that change files in `~/lal` while the pilot is alive.
- If a push fails with "commit_refs", use the REST git data API.

## Resume after a stop or a restart

1. Do not pass `--fresh`.
2. On the same machine, if `/tmp/lal-pilot` still exists, skip to step 4.
3. On a new machine, rerun Setup with these changes:
   - create the push worktree from the existing `-pilot-run` branch, as written;
   - skip the smoke.

   Then restore the output:

   ```
   mkdir -p /tmp/lal-pilot
   rsync -a ~/lal-push/runs/learner-assessment-longitudinal-pilot/ /tmp/lal-pilot/
   ```

   Keep the path `/tmp/lal-pilot`.
4. Check that `git status -s` in `~/lal` prints nothing. Then relaunch the same command into the
   same `--output`, with a new console log:

   ```
   nohup .venv/bin/python -m tests.canonical.learner_assessment_longitudinal.regenerate \
       --pilot --output /tmp/lal-pilot --jobs 4 > /tmp/lal-pilot-2.log 2>&1 &
   ```

   The log prints `reusing N checkpointed replicates`. Confirm that `N` matches the checkpoint
   count you restored.
5. If it refuses with "under another resume key", the commit, the tree, the Python version or a
   library version differs from the first start. Do not pass `--fresh`. Stop and report the
   refusal text and the version line.

A key lost to a fit error is recorded in `pilot-failures.csv` and counted in
`pilot-verdicts.json` as `lost_keys`. Leave it.

## When it finishes

The log ends with `pilot whole wrote /tmp/lal-pilot; complete: True`. A line of JSON before it
prints the stop rules, the G4s decision and the family table.

- **The pilot's stop rules are its verdict, not a run failure.** The pilot exits 0 whether or
  not a stop rule fires. Commit the result either way. The X130 thread reads the stop rules.
- If the pilot exits non-zero, or prints `complete: False`, report the last 30 lines of the log
  and stop. Do not relaunch to try again, except to resume after a machine stop.

Push the final state:

1. Push the final checkpoints and console log as in "Push checkpoints as you go".
2. Copy the result files into the results directory and commit them:

   ```
   mkdir -p ~/lal-push/runs/learner-assessment-longitudinal-pilot-result
   cd /tmp/lal-pilot
   cp pilot-verdicts.json pilot-replicates.csv pilot.json run.log \
      ~/lal-push/runs/learner-assessment-longitudinal-pilot-result/
   [ -f pilot-failures.csv ] && cp pilot-failures.csv ~/lal-push/runs/learner-assessment-longitudinal-pilot-result/
   cp /tmp/lal-pilot.log ~/lal-push/runs/learner-assessment-longitudinal-pilot-result/console.log
   cd ~/lal-push && git add -f runs
   git commit -m "learner-assessment-longitudinal pilot" \
     -m "Co-Authored-By: <your model> <noreply@anthropic.com>" -m "Claude-Session: <your session URL>"
   git push origin HEAD:claude/project-thread-vt4nh2-c-pilot-run
   ```

The result directory holds exactly these files:

- `pilot-verdicts.json`
- `pilot-replicates.csv`
- `pilot.json` (the stamp, with the commit, the resume key, the machine and each invocation's
  seconds; it stands in for a manifest)
- `run.log` (the run log the driver wrote, with the code, runtime and file hashes)
- `console.log` (the console log; on a resume, the last invocation's)
- `pilot-failures.csv`, only if a key was lost

Do not add anything under `tests/` or `src/`.

Report to the X130 thread:

- the final commit on `claude/project-thread-vt4nh2-c-pilot-run`;
- from `pilot-verdicts.json`, quoted as written:
  - `stops`;
  - `g4s`;
  - `record`;
  - `family`;
  - `counts`;
  - `direct`;
  - `ipsi_truth`;
  - `lost_keys`;
  - `pilot_cpu_hours`;
- wall time, from `pilot.json`'s `runs`, and the CPU model, from its `machine`;
- the number of invocations, which is more than one after a resume;
- the last 30 lines of `run.log`.

Do not fill `PILOT_RECORD`, start the declared run, open a pull request, register the study, or
edit docs. The X130 thread does that.

## Smoke at the code commit

The pilot smoke (`--pilot --scale 0.01 --jobs 2`) was run at `712deb245` on a 4-core cloud
container.

- It fitted 62 keys and lost none, in 10 min 9 s of wall time and 19 min 11 s of CPU.
- It wrote `pilot-verdicts.json`, `pilot-replicates.csv`, `pilot.json` and `run.log`, and
  printed `complete: True`.
- The budget above comes from its seconds per key.
- At the same rates, the declared run comes to about 62 CPU-h.
