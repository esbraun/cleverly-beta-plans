# X130 Part C runner brief: the `learner-assessment-longitudinal` declared run, one shard

Runner: Sonnet, run only. The work is mechanical. Do not change code, thresholds, seeds, tests,
laws, pipelines, counts or artifacts. Never rerun to change a result, and never refill a lost
key. If anything here does not work as written, stop and report to the X130 thread
("Plan and build nuisance validation tools"). Do not improvise a fix.

The declared run is split into **4 shards**, one per runner. This brief is for one shard: the
X130 thread tells you which, `K` (1, 2, 3 or 4). Every `K` below is your shard's number. You fit
your shard and push it. **You do not merge.** The X130 thread merges the four shards.

## Revision 2 (12-03): restart from scratch

The first declared run, at `1fa0486e3`, stopped on shard 1 when an LM draw reached the outcome
bound (a law defect: the bounds sat about 5 SD out). Commit `b31ed819` widens LM's bound to ±25
and LC's to ±20 and changes nothing else. Wider bounds change every fit, so **no checkpoint
from the first run carries over**: never restore or reuse anything from the old `-run-K`
branches or `/tmp/lal-shard-K`. Use only the new names below (`-run2-base`, `-run2-K`,
`~/lal2`, `/tmp/lal2-shard-K`). The old branches stay as the record of the stopped run. If
`rsync` is missing, `cp -a SRC/. DST/` (after emptying `DST`) does the same job.

## What and how long

- Repo `esbraun/cleverly-tmle`. Code commit **`b31ed81962b4768f24c2f6f9409c872517e3b11b`**, the declaration commit on
  `claude/project-thread-vt4nh2-c`. `PILOT_RECORD` is filled there from the pilot (pilot
  review C), so the declared run starts.
- Placement: **one cloud runner with 4 cores per shard, 4 shards.**
- Each shard is the `K`-th contiguous block of every cell's data sets, so each carries a quarter
  of every cost. Shard 4 also fits the primary phase (1,000 P-ok fits, about 3 minutes of CPU).
- Budget per shard, from the pilot's measured seconds per key (its runner) and the declared
  seconds per fit where the pilot did not time a cell:

  | kind | CPU-h per shard |
  | --- | --- |
  | ladder | 4.75 |
  | direct simulation | 4.8 |
  | drift | 1.3 |
  | history, slope, witnesses and the rest | 0.45 |
  | **total** | **about 11.3** |

  That is about 3 h of wall time on 4 cores, about 45 CPU-h for the four shards. A slower
  machine can take longer: the container that ran the pilot smoke measured about 1.47 times the
  pilot runner's seconds, which gives about 16.6 CPU-h per shard, or about 4.2 h on 4 cores.
- Keys per shard: 13,560 property keys, plus 1,000 primary keys in shard 4.
- The longest single key is a P-ok-SL ladder data set, about 5 minutes.
- Seconds per key the pilot measured, for the budget check:

  | kind | pipeline | keys per shard | seconds per key |
  | --- | --- | --- | --- |
  | ladder | P-ok-SL | 50 | 282 |
  | ladder | P-ins | 50 | 31 |
  | ladder | P-ok-SDR | 25 | about 27 (not timed; P-ok-SDR's fit rate times 121) |
  | ladder | P-ok | 50 | about 16 (not timed; P-ok's fit rate times 121) |
  | history | P-gSL | 50 | 15 |
  | direct | P-gSL@1000 | 500 | 15 |
  | direct | P-ok-SL@1000 | 500 | 2.4 |
  | slope | P-ok-SL | 50 | 2.4 |
  | everything else timed | | | 0.5 or less |

## Branches

- `claude/project-thread-vt4nh2-c-run2-base` points at the code commit and never moves. It
  already exists. The run tree tracks it, because the run guard needs HEAD equal to its pushed
  upstream on a clean tree.
- `claude/project-thread-vt4nh2-c-run2-K`, one per shard, starts at the code commit and already
  exists. It receives your shard's checkpoint pushes and its final commit, pushed from the push
  worktree only. Never push to it from the run tree. Never push to another shard's branch.

Before you start, check the branches:

```
git ls-remote https://github.com/esbraun/cleverly-tmle.git 'refs/heads/claude/project-thread-vt4nh2-c-run*'
```

- The `-run2-base` line must show `b31ed81962b4768f24c2f6f9409c872517e3b11b`. If it does not, stop and report.
- On a first start your `-run2-K` line must show it too. It moves once you push checkpoints.

## Setup

The constraints file is in the plans repository at `rows/X130/c-run/constraints.txt`. It is the
pilot's stack, and every shard must install the same one: the run's resume key records the
Python and library versions, and the merge refuses shards that ran under different keys.

```
git clone https://github.com/esbraun/cleverly-tmle.git ~/lal2 && cd ~/lal2
git fetch origin claude/project-thread-vt4nh2-c-run2-base claude/project-thread-vt4nh2-c-run2-K
git checkout -b run-base --track origin/claude/project-thread-vt4nh2-c-run2-base
git rev-parse HEAD     # must print b31ed81962b4768f24c2f6f9409c872517e3b11b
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
git worktree add ~/lal2-push origin/claude/project-thread-vt4nh2-c-run2-K -b run-push
git status -s          # must print nothing
```

- The version line must print `3.13.14 2.5.5 1.18.1 1.9.1 3.1.2 3.8.0`. If it does not, stop
  and report.
- The constraints file is written to `/tmp`, outside the repository. A file inside `~/lal2` would
  make the tree dirty, and the run would refuse to start.

Set every thread variable to 1 in every shell that runs Python. The run refuses to start
otherwise:

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

## Smoke first

Run a smoke of your shard, about 10 to 15 minutes. It caps every cell at 4 data sets on the
`smoke` stream, which the declared run never uses, so it cannot touch a declared result. Each
shard takes one data set of every cell:

```
cd ~/lal2
.venv/bin/python -m tests.canonical.learner_assessment_longitudinal.regenerate \
    --shard K/4 --replicates 4 --jobs 4 --output /tmp/lal2-smoke-K > /tmp/lal2-smoke-K.log 2>&1
tail -n 3 /tmp/lal2-smoke-K.log
```

- The last line must read `shard K/4 wrote /tmp/lal2-smoke-K; complete: True`.
- If the smoke exits non-zero or prints `complete: False`, stop and report the last 30 lines of
  `/tmp/lal2-smoke-K.log`.
- Then check `git status -s` in `~/lal2` prints nothing.

## The shard

Start it in the background from `~/lal2`, with its output and log outside the repository:

```
cd ~/lal2
nohup .venv/bin/python -m tests.canonical.learner_assessment_longitudinal.regenerate \
    --shard K/4 --output /tmp/lal2-shard-K --jobs 4 > /tmp/lal2-shard-K.log 2>&1 &
```

- Pass exactly these flags. **Never pass `--fresh`, `--replicates` or `--merge`.**
- The shard refuses to start in four cases. Report the refusal text and stop:
  - the tree is dirty;
  - HEAD is not equal to its upstream;
  - `cleverly` is imported from somewhere other than this tree's `src`;
  - any thread variable is not 1.
- The first log line is `shard K/4: N keys into /tmp/lal2-shard-K`. N is 13,560, or 14,560 for
  shard 4, which adds the primary phase.
- Everything the shard writes goes into `/tmp/lal2-shard-K`, and nothing else:
  - `shard.json`, its stamp, resume key and runtimes;
  - `checkpoints/`, one file per finished key;
  - `run.log`.

## Keep the session alive

Never end your turn while the shard is alive. Poll in the foreground with sleep-and-check, a few
minutes at a time:

```
sleep 240; pgrep -f "learner_assessment_longitudinal.regenerate --shard" >/dev/null && echo alive || echo stopped; \
  find /tmp/lal2-shard-K/checkpoints -name '*.pkl.gz' | wc -l; tail -n 2 /tmp/lal2-shard-K.log
```

Print one short status line per poll: alive or stopped, the checkpoint count (of N), and the
last log line.

If a foreground `sleep` is refused, wait with the Monitor tool instead. Give it this until-loop,
which ends when the shard exits, with a timeout of 30 minutes, and re-arm it on each expiry:

```
until ! pgrep -f "learner_assessment_longitudinal.regenerate --shard" >/dev/null; do
  echo "checkpoints $(find /tmp/lal2-shard-K/checkpoints -name '*.pkl.gz' | wc -l)"; sleep 300; done
echo "shard exited"; tail -n 5 /tmp/lal2-shard-K.log
```

**Budget check.** The checkpoint count grows unevenly, because ladder keys are slow and direct
draws are fast, so read the wall time instead. If the shard is still running after 6.5 h on
4 cores (1.5 times the slower estimate), post that to the X130 thread with the checkpoint count.
Keep running unless the thread says stop.

## Push checkpoints as you go

At least every hour, and again when the shard finishes, copy the output into the push worktree
and push it. `git add -f` is needed because `.gz` files may be ignored:

```
rsync -a --delete /tmp/lal2-shard-K/ ~/lal2-push/runs/learner-assessment-longitudinal-shard-K/
cp /tmp/lal2-shard-K.log ~/lal2-push/runs/learner-assessment-longitudinal-shard-K-console.log
cd ~/lal2-push && git add -f runs && \
  git commit -q -m "learner-assessment-longitudinal shard K/4 checkpoints $(date -u +%FT%TZ)" && \
  git push -q origin HEAD:claude/project-thread-vt4nh2-c-run2-K
```

- Post each push's commit to the X130 thread.
- Never run git commands that change files in `~/lal2` while the shard is alive.
- If a push fails with "commit_refs", use the REST git data API.

## Resume after a stop or a restart

1. Do not pass `--fresh`.
2. On the same machine, if `/tmp/lal2-shard-K` still exists, skip to step 4.
3. On a new machine, rerun Setup as written. It creates the push worktree from your existing
   `-run2-K` branch, which holds your pushed checkpoints. Skip the smoke. Then restore the output:

   ```
   mkdir -p /tmp/lal2-shard-K
   rsync -a ~/lal2-push/runs/learner-assessment-longitudinal-shard-K/ /tmp/lal2-shard-K/
   ```

   Keep the path `/tmp/lal2-shard-K`.
4. Check that `git status -s` in `~/lal2` prints nothing. Then relaunch the same command into the
   same `--output`, with a new console log:

   ```
   nohup .venv/bin/python -m tests.canonical.learner_assessment_longitudinal.regenerate \
       --shard K/4 --output /tmp/lal2-shard-K --jobs 4 > /tmp/lal2-shard-K-2.log 2>&1 &
   ```

   The log prints `reusing N checkpointed replicates`. Confirm that N matches the checkpoint
   count you restored.
5. If it refuses with "under another resume key", the commit, the tree, the Python version or a
   library version differs from the first start. Do not pass `--fresh`. Stop and report the
   refusal text and the version line.

A key lost to a fit error is recorded and its cell turns red at the merge. Leave it.

## When it finishes

The log ends with `shard K/4 wrote /tmp/lal2-shard-K; complete: True`.

- If the shard exits non-zero, or prints `complete: False`, report the last 30 lines of the log
  and stop. Do not relaunch to try again, except to resume after a machine stop.
- A shard prints no verdict. The verdicts come at the merge.

Push the final state:

1. Push the final checkpoints and console log as in "Push checkpoints as you go". After that
   push, `runs/learner-assessment-longitudinal-shard-K/` on your branch holds exactly
   `shard.json`, `run.log` and `checkpoints/`, the shard's whole `--output`.
2. Make the final commit, with the trailers:

   ```
   cd ~/lal2-push && git add -f runs
   git commit --allow-empty -m "learner-assessment-longitudinal shard K/4" \
     -m "Co-Authored-By: <your model> <noreply@anthropic.com>" -m "Claude-Session: <your session URL>"
   git push origin HEAD:claude/project-thread-vt4nh2-c-run2-K
   ```

Do not add anything under `tests/` or `src/`.

Report to the X130 thread:

- your shard `K` and the final commit on `claude/project-thread-vt4nh2-c-run2-K`;
- from `shard.json`, quoted as written:
  - `complete`;
  - `keys`;
  - `head`;
  - `key`;
  - `machine`;
  - `runs`;
  - `seconds`;
- the checkpoint count;
- the last 30 lines of `run.log`.

Do not merge, register the study, open a pull request, or edit docs. The X130 thread does that.

## The merge (the X130 thread's step, for reference)

Once all four shards are complete, the X130 thread fetches the four `-run2-K` branches into a
tree at `-run2-base` and runs, on the same stack:

```
python -m tests.canonical.learner_assessment_longitudinal.regenerate \
    --merge D1 D2 D3 D4 --output /tmp/lal-declared --jobs 4
```

Each `DK` is the shard's `runs/learner-assessment-longitudinal-shard-K/` directory. The merge
refuses unless every shard is complete, ran at this commit under this run's resume key, and the
shards hold every key exactly once. It fits nothing, and publishes as an unsharded run does.

## Smoke at the code commit

The declared property smoke (`--property-smoke 0.005`) was run at `1fa0486e3` (before the bounds fix) through the
shared driver's property step. It used the `smoke` stream, at least two data sets per cell, and
one injected failure.

- It fitted 300 property keys in one process, one of them the injected failure. It wrote
  `properties.csv`, `printed.csv`, the row file, the three failure files and `timings.csv`, and
  ran two primary fits on the `smoke_primary` stream (both covered).
- The injected failure on the first P-ok history key was accounted: P-ok's history cells, left
  with one data set, were set aside as "bound exceeded", and `FAILURE_BOUND = 0` turned the
  family's gated rows red, as declared.
- At two data sets per cell the other gated rules read red or green by chance. That is
  expected, and it says nothing about the run.

Seconds per fit, one process per key (the smoke's container, about 1.47 times the pilot
runner's seconds):

| kind | fits | seconds per fit |
| --- | --- | --- |
| history | 5 | 9.9 |
| slope | 28 | 0.8 |
| ladder | 8 | 137 (mean over the four pipelines) |
| drift | 4 | 20 |
| direct | 170 | 2.2 |
| witness | 46 | 0.06 |
| density, balance and the oracles | 38 | 0.7 or less |
