# X182-F8 declared-run runner brief: `clustered-in-sample-tmle`

PRIORITY: fix study

**NOT READY.** Start only when the row thread (X182) replaces this line with "Ready" and names
the declaration commit below: the design review (guide/studies.md step 2) has not run, and a
remediated declaration gets a new commit. Mechanical: no design judgment. Never change code,
thresholds, seeds, tests or artifacts, and never rerun to change a result.

Design and readings: [plan.md](plan.md); the cells, rule and declared red-cell readings are in
the docstring of `tests/studies/clustered_in_sample_properties.py`.

- **Branch:** `claude/x182-f8-study` (cleverly-tmle). **Declaration commit:** `7ea4b395f5f256279653ffb5023e4951682b587e` (replace after review).
- **Checkpoint branch:** `claude/x182-f8-study-ckpt`.
- **Scratch:** `/tmp/x182-f8/out`, `/tmp/x182-f8/out.stdout.log`,
  `~/.cache/cleverly/runs/clustered-in-sample-tmle/`, `/tmp/x182-f8-ckpt` (worktree).

## Placement

- **Work.** 28,800 property fits (2 laws x 3 counts x 4,800 draws; one in-sample GLM fit of five
  estimands per draw) and 1,000 primary fits. Smoke on the declaration branch: 0.017 to 0.020 s
  per draw-and-fit on one thread at every (law, J); the summary of 432,000 rows about 90 s.
  About 0.2 CPU-h of fits plus driver overhead: under 1 CPU-h.
- **Cloud estimate:** one runner, under 0.5 h of compute on 4 cores, plus about 1 h to set up
  and push: about 1.5 h to a pushed result.
- **Local estimate:** under 0.5 h of work; the local Study queue is empty, but its statuses were
  last checked 2026-11-28 and the launch wait is unknown (until about 8 AM Pacific if a step needs
  Eric's hands).
- **Choice: cloud, one runner, no shards.** The local estimate is smaller only if the local
  queue thread can start it within the hour without Eric, which is not known; the job is too
  small to be worth the Windows path changes. If the coordinator confirms the local thread can
  start it at once, run the same commands locally (Windows paths per guide/studies.md).
- **First checkpoint:** after 10 minutes, compare the done count with the rate above
  (about 200 draws per minute per core); if the run is on track to finish more than 50% later
  than estimated, tell the row thread.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x182-f8-study --track origin/claude/x182-f8-study
git status -s                                # must be empty
git rev-parse HEAD @{u}                      # both must print the declaration commit above
nproc --all                                  # J = this number
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
uv sync --locked --extra dev                 # never `uv lock` or upgrade
git status -s                                # must be empty
.venv/bin/python -c "
import platform, importlib.metadata as m, cleverly
print({'python': platform.python_version(), **{p: m.version(p) for p in ('numpy','scipy','pandas','scikit-learn','joblib')}})
print('cleverly from', cleverly.__file__)
assert cleverly.__file__.startswith('/home/user/cleverly-tmle/src/'), 'cleverly is not this tree'"
mkdir -p /tmp/x182-f8
O=/tmp/x182-f8/out                           # must not exist, or be empty
```

Post the printed versions to the row thread. The run guard refuses unless the tree is clean,
`HEAD` equals its pushed upstream, `cleverly` imports from this tree's `src`, and all five
thread variables are 1. The declared run refuses an `--output` that is not empty, so stdout goes
to `$O.stdout.log` beside it, never into `$O`.

## Run

```bash
nohup .venv/bin/python -m tests.canonical.clustered_in_sample_tmle.regenerate \
  --output $O --jobs $J > $O.stdout.log 2>&1 &
```

The run fits the primary (1,000 keys), then the property phase (28,800 keys), summarizes, writes
the artifacts, `manifest.json` and `run.log` into `$O`, and copies them into
`tests/canonical/clustered_in_sample_tmle/` (`copied N files ...`). The policy is `reporting`: a
red cell is published, not an error.

**Keepalive.** Keep the session active for the whole run: a foreground check every 3 to 5
minutes, never end the turn mid-run. Each check prints one line:

```bash
pgrep -f "clustered_in_sample_tmle.regenerate" >/dev/null && echo alive || echo stopped; \
  echo "$(find ~/.cache/cleverly/runs/clustered-in-sample-tmle -path '*checkpoints*' -type f | wc -l) of 29800 keys (approximate: one file per finished key)"; \
  tail -1 $O.stdout.log
```

A Python traceback in `$O.stdout.log` stops the run: report it to the row thread, patch nothing.

## Checkpoints and resume

- Each finished key is one file under
  `~/.cache/cleverly/runs/clustered-in-sample-tmle/<key>/checkpoints/cleverly-clustered-in-sample-tmle/{primary,properties}/`
  (the declared run keeps this scratch until the results PR merges).
- At least hourly (the run is expected to finish within the first hour, so at least once mid-run
  if it runs past 30 minutes) and when the run finishes, push the scratch to the checkpoint branch
  from a second worktree, never the running tree (its hash is part of the resume key):

  ```bash
  git -C /home/user/cleverly-tmle fetch -q origin; git -C /home/user/cleverly-tmle worktree prune
  git -C /home/user/cleverly-tmle worktree add /tmp/x182-f8-ckpt -B claude/x182-f8-study-ckpt \
    origin/claude/x182-f8-study-ckpt 2>/dev/null \
    || git -C /home/user/cleverly-tmle worktree add /tmp/x182-f8-ckpt -B claude/x182-f8-study-ckpt origin/claude/x182-f8-study 2>/dev/null || true
  cd /tmp/x182-f8-ckpt && git pull -q --rebase origin claude/x182-f8-study-ckpt 2>/dev/null; \
  rm -rf runs && mkdir -p runs && cp -r ~/.cache/cleverly/runs/clustered-in-sample-tmle runs/ && \
  cp $O.stdout.log runs/stdout.log && \
  git add -A runs && git commit -qm "X182-F8 declared run checkpoint: $(find runs -path '*checkpoints*' -type f | wc -l) keys" && \
  (git push -q origin claude/x182-f8-study-ckpt || (git pull -q --rebase origin claude/x182-f8-study-ckpt && git push -q origin claude/x182-f8-study-ckpt)); \
  git log --oneline -1; cd /home/user/cleverly-tmle
  ```

  Post each push's commit to the row thread.
- **After a restart** (machine or session): redo Setup, restore the scratch, and relaunch the
  exact Run command into a new empty `$O`:

  ```bash
  git fetch origin claude/x182-f8-study-ckpt
  mkdir -p ~/.cache/cleverly/runs /tmp/x182-f8/restore
  git archive origin/claude/x182-f8-study-ckpt runs | tar -x -C /tmp/x182-f8/restore
  rm -rf ~/.cache/cleverly/runs/clustered-in-sample-tmle
  mv /tmp/x182-f8/restore/runs/clustered-in-sample-tmle ~/.cache/cleverly/runs/
  rm -rf /tmp/x182-f8/restore /tmp/x182-f8/out /tmp/x182-f8/out.stdout.log
  O=/tmp/x182-f8/out
  ```

  `run.log` and stdout then say what the run reused. If it reports a different resume key, the
  commit or tree differs from the run's: stop and report.
- **Relaunch trap.** If a run crashed after writing files into
  `tests/canonical/clustered_in_sample_tmle/` but before `copied N files`, move every untracked
  file there out of the tree, check `git status -s` is empty, and relaunch as above. Never commit
  a partial set.

## Finish

```bash
pgrep -f "clustered_in_sample_tmle.regenerate" || echo finished; grep "copied" $O.stdout.log; tail -5 $O.stdout.log
git status -s                                       # the new artifacts under tests/canonical/clustered_in_sample_tmle/ only
git add tests/canonical/clustered_in_sample_tmle
git commit -m "Record the clustered-in-sample-tmle declared run (X182-F8)" \
  -m "Declared run at <declaration commit>; checkpoints on claude/x182-f8-study-ckpt." \
  -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push origin claude/x182-f8-study
```

(The runner adds its own session trailer as its attribution instructions say.)

Report to the row thread: the result commit; the last stdout lines (a traceback or `copied N files`); every row of
`tests/canonical/clustered_in_sample_tmle/properties.csv` with `passed` False (cell, role,
coverage, coverage_ci_lower, se_ratio, se_ratio_ci_lower, se_ratio_ci_upper,
paired_se_ratio_ci_upper), or "none"; the count of positive rows whose SE-ratio interval lies in
0.93 to 1.07 and whose coverage interval lies in 0.92 to 0.98; the primary rows of
`performance-tests.csv`; whether `property-failures.csv` exists and how many records it holds;
the wall time. Do not open a PR and do not edit any other file under `tests/`; the row thread
reads and registers.

**Push fallback.** If `git push` fails server-side ("commit_refs"), push the files through the
REST git data API (guide/environment.md, cloud sessions).

**Last step.** After the row thread confirms receipt: `rm -rf /tmp/x182-f8 /tmp/x182-f8-ckpt`
and `git -C /home/user/cleverly-tmle worktree prune`. Keep
`~/.cache/cleverly/runs/clustered-in-sample-tmle/` (the declared run keeps it until its PR
merges; the row thread deletes it then).
