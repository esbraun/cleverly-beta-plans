# X130 Part D runner brief: the `learner-assessment-families` screen

Runner: Sonnet, run only. The work is mechanical. Do not change code, thresholds, seeds, tests,
laws, pipelines, counts or artifacts. Never rerun to change a result, and never refill a lost
key. If anything here does not work as written, stop and report to the X130 thread
("Continue X130 after part A"). Do not improvise a fix.

This is the **screen** (plan-D rev D3, section 5.2: the C-S3 candidate screen), not the pilot.
It runs 200-data-set direct simulations of the three P-se-CS candidates so that the X130 thread
can pick the candidate and fill `SCREEN_RECORD`. The pilot refuses to start until then. Do not
try to start it.

## What and how long

- Repo `esbraun/cleverly-tmle`. Code commit **`42ffad197cba0a8e061bf964f94f68578fb6ad96`**, the
  head of `claude/project-thread-vt4nh2-d` after implementation reviews D1 and D2 and study
  review D.
- Placement: **one cloud runner with 4 cores, unsharded.** 600 keys at about 2.4 CPU-s each,
  about 0.4 CPU-h, so roughly 10 to 25 minutes of wall time on 4 cores.

## Branches

- `claude/project-thread-vt4nh2-d-screen-base` points at the code commit and never moves. The
  run tree tracks it, because the run guard needs HEAD equal to its pushed upstream on a clean
  tree.
- `claude/project-thread-vt4nh2-d-screen-run` starts at the code commit. It receives the
  checkpoint pushes and the final results commit, pushed from the push worktree only.

Check both first:

```
git ls-remote https://github.com/esbraun/cleverly-tmle.git 'refs/heads/claude/project-thread-vt4nh2-d-screen*'
```

Both lines must show `42ffad197cba0a8e061bf964f94f68578fb6ad96`. If not, stop and report.

## Setup

Install the same pinned versions the Part C runs used, on Python 3.13.14. The resume key records
the Python and library versions.

```
git clone https://github.com/esbraun/cleverly-tmle.git ~/laf && cd ~/laf
git fetch origin claude/project-thread-vt4nh2-d-screen-base claude/project-thread-vt4nh2-d-screen-run
git checkout -b screen-base --track origin/claude/project-thread-vt4nh2-d-screen-base
git rev-parse HEAD     # must print 42ffad197cba0a8e061bf964f94f68578fb6ad96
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
git worktree add ~/laf-push origin/claude/project-thread-vt4nh2-d-screen-run -b screen-push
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

About 2 minutes, 6 keys on the `smoke` stream, which the screen never uses:

```
cd ~/laf
.venv/bin/python -m tests.canonical.learner_assessment_families.regenerate \
    --screen --scale 0.01 --jobs 4 --output /tmp/laf-smoke > /tmp/laf-smoke.log 2>&1
tail -n 3 /tmp/laf-smoke.log
```

- The last line must read `screen whole wrote /tmp/laf-smoke; complete: True`. Ignore the
  smoke's `record`.
- If it exits non-zero or prints `complete: False`, stop and report the last 30 lines of the log.
- Then check that `git status -s` in `~/laf` prints nothing.

## The screen

```
cd ~/laf
nohup .venv/bin/python -m tests.canonical.learner_assessment_families.regenerate \
    --screen --output /tmp/laf-screen --jobs 4 > /tmp/laf-screen.log 2>&1 &
```

- Pass exactly these flags. **Never pass `--fresh`, `--shard` or `--scale`.**
- If it refuses to start (dirty tree, HEAD not equal to its upstream, `cleverly` imported from
  elsewhere, a thread variable not 1), report the refusal text and stop.
- The first log line is `screen whole: 600 keys into /tmp/laf-screen`.
- It writes into `/tmp/laf-screen`: `screen.json` (stamp and resume key), `checkpoints/`,
  `run.log`, and at the end `screen-verdicts.json`, `screen-replicates.csv` and, only if a key
  was lost, `screen-failures.csv`.

## Keep the session alive

Cloud runner machines restart when a session sits idle, killing background jobs. Never end your
turn while the screen is alive. Poll in the foreground every few minutes:

```
sleep 180; pgrep -f "learner_assessment_families.regenerate --screen" >/dev/null && echo alive || echo stopped; \
  find /tmp/laf-screen/checkpoints -name '*.pkl.gz' | wc -l; tail -n 2 /tmp/laf-screen.log
```

Print one short status line per poll. If a foreground `sleep` is refused, use the Monitor tool
with an until-loop that ends when the process exits (timeout 30 minutes, re-arm on expiry).

**Budget check:** if it is still running after 1 hour, post that to the X130 thread with the
checkpoint count, and keep running unless told to stop.

## Push checkpoints

If the run passes 30 minutes, push a checkpoint; push again when it finishes. If `rsync` is
missing, `cp -a SRC/. DST/` after emptying `DST` does the same.

```
rsync -a --delete /tmp/laf-screen/ ~/laf-push/runs/learner-assessment-families-screen/
cp /tmp/laf-screen.log ~/laf-push/runs/learner-assessment-families-screen-console.log
cd ~/laf-push && git add -f runs && \
  git commit -q -m "learner-assessment-families screen checkpoints $(date -u +%FT%TZ)" && \
  git push -q origin HEAD:claude/project-thread-vt4nh2-d-screen-run
```

Never run git commands that change files in `~/laf` while the screen is alive. If a push fails
with "commit_refs", use the REST git data API.

## Resume after a stop or restart

1. Never pass `--fresh`.
2. On a new machine, redo Setup exactly (skip the smoke), then restore:
   `mkdir -p /tmp/laf-screen && rsync -a ~/laf-push/runs/learner-assessment-families-screen/ /tmp/laf-screen/`
3. Check `git status -s` in `~/laf` prints nothing, then relaunch the identical command into the
   same `--output` with a new console log (`/tmp/laf-screen-2.log`).
4. If it refuses "under another resume key", stop and report the refusal and the version line.

## When it finishes

The log ends with `screen whole wrote /tmp/laf-screen; complete: True`, after one JSON line
with the `record`. If it exits non-zero or prints `complete: False`, report the last 30 lines
and stop.

1. Push the final checkpoints as above.
2. Commit the results:

   ```
   mkdir -p ~/laf-push/runs/learner-assessment-families-screen-result
   cd /tmp/laf-screen
   cp screen-verdicts.json screen-replicates.csv screen.json run.log \
      ~/laf-push/runs/learner-assessment-families-screen-result/
   [ -f screen-failures.csv ] && cp screen-failures.csv ~/laf-push/runs/learner-assessment-families-screen-result/
   cp /tmp/laf-screen.log ~/laf-push/runs/learner-assessment-families-screen-result/console.log
   cd ~/laf-push && git add -f runs
   git commit -m "learner-assessment-families screen" \
     -m "Co-Authored-By: <your model> <noreply@anthropic.com>" -m "Claude-Session: <your session URL>"
   git push origin HEAD:claude/project-thread-vt4nh2-d-screen-run
   ```

3. Report to the X130 thread: the final commit; `screen-verdicts.json` in full; `lost_keys`;
   wall time and CPU model from `screen.json`; the number of invocations; the last 30 lines of
   `run.log`.

Do not fill `SCREEN_RECORD`, start the pilot, open a pull request, register the study, or edit
docs. The X130 thread does that.
