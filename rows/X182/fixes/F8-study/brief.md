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
  `~/.cache/cleverly/runs/clustered-in-sample-tmle/`, `/tmp/x182-f8-ckpt` (worktree), `/tmp/x182-f8/env.sh` (sourced by every block), `/tmp/x182-f8/run.pid`.

## Placement

- **Work.** 2,000 primary keys, then 54,000 property keys (3 laws x 3 counts x 6,000 draws,
  one in-sample GLM fit of five estimands per key), then a summary of 810,000 rows.
- **Rate.** Measured on the declaration branch with `--rate-smoke 200 --jobs 4` (1,800 keys,
  with checkpoints): **7,700 keys per minute on 4 workers**, which is about 1,900 per worker.
- **Cloud estimate.** About 15 min of wall time on 4 workers:
  - about 7 min for the property keys;
  - under 1 min for the primary;
  - about 3 min for the summary;
  - the rest for driver overhead.

  Add about 1 h to set up and push, for about 1.25 h to a pushed result. Under 1 CPU-hour in all.
- **Local estimate.** The same work. The local Study queue's launch wait is unknown: its
  statuses were last checked 2026-11-28, and if a step needs Eric's hands it waits until about
  8 AM Pacific.
- **Choice: cloud, one runner, no shards.** If the coordinator confirms that the local thread
  can start at once, run the same commands locally, with Windows paths per guide/studies.md.
- **First checkpoint.** After 5 minutes, the done count should be about 5 x 1,900 x J keys,
  less the primary. If the run is on track to finish more than 50% later than the rate above,
  tell the row thread.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x182-f8-study --track origin/claude/x182-f8-study
git status -s                                # must be empty
git rev-parse HEAD @{u}                      # both must print the declaration commit above
mkdir -p /tmp/x182-f8
cat > /tmp/x182-f8/env.sh <<'ENV'
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
export J=$(nproc --all)
export O=/tmp/x182-f8/out
export PIDFILE=/tmp/x182-f8/run.pid
export RUNS=$HOME/.cache/cleverly/runs/clustered-in-sample-tmle
export TOTAL=56000
ENV
source /tmp/x182-f8/env.sh
echo "J=$J"
uv sync --locked --extra dev                 # never `uv lock` or upgrade
git status -s                                # must be empty
.venv/bin/python -c "
import platform, importlib.metadata as m, cleverly
print({'python': platform.python_version(), **{p: m.version(p) for p in ('numpy','scipy','pandas','scikit-learn','joblib')}})
print('cleverly from', cleverly.__file__)
assert cleverly.__file__.startswith('/home/user/cleverly-tmle/src/'), 'cleverly is not this tree'"
test ! -e $O || test -z "$(ls -A $O)"        # $O must not exist, or be empty
```

Post the printed versions and `J` to the row thread. The run guard refuses unless:

- the tree is clean;
- `HEAD` equals its pushed upstream;
- `cleverly` imports from this tree's `src`;
- all five thread variables are 1.

The declared run refuses an `--output` that is not empty, so stdout goes to `$O.stdout.log`
beside it, never into `$O`.

## Run

```bash
source /tmp/x182-f8/env.sh
nohup .venv/bin/python -m tests.canonical.clustered_in_sample_tmle.regenerate \
  --output $O --jobs $J > $O.stdout.log 2>&1 &
echo $! > $PIDFILE; cat $PIDFILE
```

The run takes these steps:

1. It fits the primary (2,000 keys).
2. It runs the property phase (54,000 keys).
3. It summarizes, and writes the artifacts, `manifest.json` and `run.log` into `$O`.
4. It copies them into `tests/canonical/clustered_in_sample_tmle/` and prints
   `copied N files ...`.

The policy is `reporting`: a red cell is published, not an error.

**Keepalive.** Keep the session active for the whole run: never end the turn mid-run. Each check
is one foreground block that waits 4 minutes, then prints one status line:

```bash
source /tmp/x182-f8/env.sh
timeout 240 tail -f /dev/null || true
kill -0 "$(cat $PIDFILE)" 2>/dev/null && echo alive || echo stopped
echo "$(find $RUNS -path '*checkpoints*' -type f 2>/dev/null | wc -l) of $TOTAL keys (one file per finished key)"
tail -1 $O.stdout.log
```

A Python traceback in `$O.stdout.log` stops the run. Report it to the row thread and patch
nothing.

## Checkpoints and resume

- **Where checkpoints live.** Each finished key is one file of about 4 KB under
  `$RUNS/<key>/checkpoints/cleverly-clustered-in-sample-tmle/{primary,properties}/`. That comes
  to about 56,000 files and 230 MB at the end. The declared run keeps this scratch until the
  results PR merges.
- **When to push.** Push the scratch to the checkpoint branch:
  - if the run is still going at 30 minutes, and every 30 minutes after that;
  - once when the run finishes.

  Push from a second worktree, never the running tree: the running tree's hash is part of the
  resume key. The block stops at the first failing command:

  ```bash
  source /tmp/x182-f8/env.sh
  git fetch -q origin; git worktree prune
  test -d /tmp/x182-f8-ckpt || git worktree add /tmp/x182-f8-ckpt -B claude/x182-f8-study-ckpt \
    "$(git rev-parse -q --verify origin/claude/x182-f8-study-ckpt || git rev-parse origin/claude/x182-f8-study)"
  ( set -e
    cd /tmp/x182-f8-ckpt
    git pull -q --rebase origin claude/x182-f8-study-ckpt 2>/dev/null || true
    rm -rf runs && mkdir -p runs
    cp -r $RUNS runs/
    cp $O.stdout.log runs/stdout.log
    git add -A runs
    git commit -qm "X182-F8 declared run checkpoint: $(find runs -path '*checkpoints*' -type f | wc -l) keys"
    git push -q origin claude/x182-f8-study-ckpt \
      || (git pull -q --rebase origin claude/x182-f8-study-ckpt && git push -q origin claude/x182-f8-study-ckpt)
    git log --oneline -1 )
  ```

  Post each push's commit to the row thread.
- **After a restart** (machine or session): redo Setup, restore the scratch, then relaunch the
  exact Run block into a new empty `$O`:

  ```bash
  source /tmp/x182-f8/env.sh
  git fetch origin claude/x182-f8-study-ckpt
  mkdir -p $HOME/.cache/cleverly/runs /tmp/x182-f8/restore
  git archive origin/claude/x182-f8-study-ckpt runs | tar -x -C /tmp/x182-f8/restore
  rm -rf $RUNS
  mv /tmp/x182-f8/restore/runs/clustered-in-sample-tmle $HOME/.cache/cleverly/runs/
  rm -rf /tmp/x182-f8/restore $O $O.stdout.log $PIDFILE
  ```

  `run.log` and stdout then say what the run reused. If the run reports a different resume key,
  the commit or the tree differs from the run's: stop and report.
- **Relaunch trap.** A run can crash after it writes files into
  `tests/canonical/clustered_in_sample_tmle/` but before it prints `copied N files`. If that
  happens:
  1. Move every untracked file there out of the tree.
  2. Check that `git status -s` is empty.
  3. Relaunch as above.

  Never commit a partial set.

## Finish

```bash
source /tmp/x182-f8/env.sh
kill -0 "$(cat $PIDFILE)" 2>/dev/null && echo "still running" || echo finished
grep "copied" $O.stdout.log; tail -5 $O.stdout.log
git status -s                                       # the new artifacts under tests/canonical/clustered_in_sample_tmle/ only
git add tests/canonical/clustered_in_sample_tmle
git commit -m "Record the clustered-in-sample-tmle declared run (X182-F8)" \
  -m "Declared run at <declaration commit>; checkpoints on claude/x182-f8-study-ckpt." \
  -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push origin claude/x182-f8-study
```

The runner adds its own session trailer, as its attribution instructions say.

**Report to the row thread:**

- the result commit;
- the last stdout lines (a traceback or `copied N files`);
- every row of `tests/canonical/clustered_in_sample_tmle/properties.csv` with `passed` False,
  with cell, role, coverage, coverage_ci_lower, coverage_ci_upper, se_ratio, se_ratio_ci_lower,
  se_ratio_ci_upper and paired_se_ratio_ci_upper; or "none";
- for the positives at J = 40 and 60, the range of coverage and of SE ratio, and how many read
  inside the band (reported only);
- the primary rows of `performance-tests.csv`;
- whether `property-failures.csv` exists, and how many records it holds;
- the wall time.

Do not open a PR, and do not edit any other file under `tests/`. The row thread reads the
results and registers the study.

**Push fallback.** If `git push` fails server-side ("commit_refs"), push the files through the
REST git data API (guide/environment.md, cloud sessions).

**Last step.** After the row thread confirms receipt, run
`rm -rf /tmp/x182-f8 /tmp/x182-f8-ckpt` and `git -C /home/user/cleverly-tmle worktree prune`.
Keep `$HOME/.cache/cleverly/runs/clustered-in-sample-tmle/`: the declared run keeps it until its
PR merges, and the row thread deletes it then.
