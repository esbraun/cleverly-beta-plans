# X130 Part D runner brief: the `learner-assessment-families` pilot, one of 2 shards

Runner: Sonnet, run only. The work is mechanical. Do not change code, thresholds, seeds, tests,
laws, pipelines, counts or artifacts. Never rerun to change a result, and never refill a lost
key. If anything here does not work as written, stop and report to the X130 thread
("Continue X130 after part A"). Do not improvise a fix.

This is the **pilot** (plan-D rev D3, section 5.4), not the declared run. `SCREEN_RECORD` is
filled at the code commit (the screen chose no P-se-CS candidate). The declared run refuses to
start until the X130 thread fills `PILOT_RECORD` from this pilot. Do not try to start it.

The pilot is split into **2 shards**, one per runner. The X130 thread tells you yours, `K` (1 or
2). Every `K` below is your shard's number. You fit your shard and push it. **You do not merge.**

## What and how long

- Repo `esbraun/cleverly-tmle`. Code commit **`1f2cac598c2f6bd9176d71c8da1ff8e92be38c65`**, the
  head of `claude/project-thread-vt4nh2-d` with `SCREEN_RECORD` filled.
- Placement: **one cloud runner with 4 cores per shard.** Each shard has 1,560 keys, about
  4.3 CPU-h measured, so about 1.1 to 4 h of wall time on 4 cores (wall time ran 1.5 to 3.5 times
  CPU time in the timing check). The longest single key is a P-bSL ladder data set, about 6
  minutes.

## Branches

- `claude/project-thread-vt4nh2-d-pilot-base` points at the code commit and never moves. The
  run tree tracks it, because the run guard needs HEAD equal to its pushed upstream on a clean
  tree.
- `claude/project-thread-vt4nh2-d-pilot-K`, one per shard, starts at the code commit. It
  receives your checkpoint pushes and final commit, pushed from the push worktree only. Never
  push to the other shard's branch.

Check both first:

```
git ls-remote https://github.com/esbraun/cleverly-tmle.git 'refs/heads/claude/project-thread-vt4nh2-d-pilot*'
```

The base line, and on a first start your `-pilot-K` line, must show `1f2cac598c2f6bd9176d71c8da1ff8e92be38c65`. If not, stop and report.

## Setup

Install the same pinned versions the Part C runs used, on Python 3.13.14. The resume key records
the Python and library versions.

```
git clone https://github.com/esbraun/cleverly-tmle.git ~/laf && cd ~/laf
git fetch origin claude/project-thread-vt4nh2-d-pilot-base claude/project-thread-vt4nh2-d-pilot-K
git checkout -b pilot-base --track origin/claude/project-thread-vt4nh2-d-pilot-base
git rev-parse HEAD     # must print 1f2cac598c2f6bd9176d71c8da1ff8e92be38c65
cat > /tmp/laf-constraints.txt <<'EOF'
numpy==2.5.5
scipy==1.18.1
scikit-learn==1.9.1
pandas==3.1.2
threadpoolctl==3.8.0
EOF
uv venv --python 3.13.14 && uv pip install -e ".[dev]" -c /tmp/laf-constraints.txt
.venv/bin/python -c "import numpy, scipy, sklearn, pandas, threadpoolctl, platform; \
  print(platform.python_version(), numpy.__version__, scipy.__version__, sklearn.__version__, \
  pandas.__version__, threadpoolctl.__version__)"
git worktree add ~/laf-push origin/claude/project-thread-vt4nh2-d-pilot-K -b pilot-push
git status -s          # must print nothing
```

- The version line must print `3.13.14 2.5.5 1.18.1 1.9.1 3.1.2 3.8.0`. If not, stop and report.
  Do not substitute another Python patch version.
- Keep the constraints file in `/tmp`; a file inside `~/laf` makes the tree dirty and the run
  refuses to start.

Set every thread variable to 1 in every shell that runs Python (the run refuses otherwise):

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

## Smoke first

About 5 to 10 minutes, 26 keys on the `smoke` stream, which the pilot never uses:

```
cd ~/laf
.venv/bin/python -m tests.canonical.learner_assessment_families.regenerate \
    --pilot --scale 0.01 --shard K/2 --jobs 4 --output /tmp/laf-smoke-K > /tmp/laf-smoke-K.log 2>&1
tail -n 3 /tmp/laf-smoke-K.log
```

- The last line must read `pilot K/2 wrote /tmp/laf-smoke-K; complete: True`.
- If it exits non-zero or prints `complete: False`, stop and report the last 30 lines of the log.
- Then check that `git status -s` in `~/laf` prints nothing.

## The pilot shard

```
cd ~/laf
nohup .venv/bin/python -m tests.canonical.learner_assessment_families.regenerate \
    --pilot --shard K/2 --output /tmp/laf-pilot-K --jobs 4 > /tmp/laf-pilot-K.log 2>&1 &
```

- Pass exactly these flags. **Never pass `--fresh` or `--scale`.**
- If it refuses to start (dirty tree, HEAD not equal to its upstream, `cleverly` imported from
  elsewhere, a thread variable not 1), report the refusal text and stop.
- The first log line is `pilot K/2: 1560 keys into /tmp/laf-pilot-K`.
- It writes into `/tmp/laf-pilot-K`: `pilot.json` (stamp and resume key), `checkpoints/` and
  `run.log`. A shard writes no verdicts; the X130 thread merges the two shards.

## Keep the session alive

Cloud runner machines restart when a session sits idle, killing background jobs. Never end your
turn while the shard is alive. Poll in the foreground every few minutes:

```
sleep 240; pgrep -f "learner_assessment_families.regenerate --pilot" >/dev/null && echo alive || echo stopped; \
  find /tmp/laf-pilot-K/checkpoints -name '*.pkl.gz' | wc -l; tail -n 2 /tmp/laf-pilot-K.log
```

Print one short status line per poll. If a foreground `sleep` is refused, use the Monitor tool
with an until-loop that ends when the process exits (timeout 30 minutes, re-arm on expiry).

**Budget check:** if it is still running after 6 hours, post that to the X130 thread with the
checkpoint count (of 1,560), and keep running unless told to stop.

## Push checkpoints

At least every hour, and again when the shard finishes, push the output. If `rsync` is
missing, `cp -a SRC/. DST/` after emptying `DST` does the same.

```
rsync -a --delete /tmp/laf-pilot-K/ ~/laf-push/runs/learner-assessment-families-pilot-K/
cp /tmp/laf-pilot-K.log ~/laf-push/runs/learner-assessment-families-pilot-K-console.log
cd ~/laf-push && git add -f runs && \
  git commit -q -m "learner-assessment-families pilot shard K/2 checkpoints $(date -u +%FT%TZ)" && \
  git push -q origin HEAD:claude/project-thread-vt4nh2-d-pilot-K
```

Never run git commands that change files in `~/laf` while the shard is alive. If a push fails
with "commit_refs", use the REST git data API.

## Resume after a stop or restart

1. Never pass `--fresh`.
2. On a new machine, redo Setup exactly (skip the smoke), then restore:
   `mkdir -p /tmp/laf-pilot-K && rsync -a ~/laf-push/runs/learner-assessment-families-pilot-K/ /tmp/laf-pilot-K/`
3. Check `git status -s` in `~/laf` prints nothing, then relaunch the identical command into the
   same `--output` with a new console log (`/tmp/laf-pilot-K-2.log`); the log prints `reusing N checkpointed replicates`, and N must match the restored count.
4. If it refuses "under another resume key", stop and report the refusal and the version line.

## When it finishes

The log ends with `pilot K/2 wrote /tmp/laf-pilot-K; complete: True`. If it exits non-zero or
prints `complete: False`, report the last 30 lines and stop. Do not relaunch except to resume
after a machine stop.

1. Push the final checkpoints as above, then a final commit:

   ```
   cd ~/laf-push && git add -f runs
   git commit --allow-empty -m "learner-assessment-families pilot shard K/2 complete" \
     -m "Co-Authored-By: <your model> <noreply@anthropic.com>" -m "Claude-Session: <your session URL>"
   git push origin HEAD:claude/project-thread-vt4nh2-d-pilot-K
   ```

2. Report to the X130 thread: your `K`; the final commit; `pilot.json` (complete, keys, head,
   key, machine, runs); the checkpoint count; the number of invocations; the last 30 lines of
   `run.log`.

Do not merge shards, fill `PILOT_RECORD`, start the declared run, open a pull request, register
the study, or edit docs. The X130 thread does that.
