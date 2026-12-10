# X132 Part C design pilot runner brief (2026-12-10)

The design rows of pilot P0-C (plan C sections 2.6 and 5.2), through
`tests/studies/inverse_weight_calibration_designs_pilot.py`. Mechanical; no design judgment.
The study design reviews (`study-review-designs-C.md` and its two re-reviews) are fixed at the
commit below.

**Commit:** `23b50e4cb289f3b896894ede7816a5ea20b88a43` (on `claude/x132-designs`).
**Branches:** the run creates `claude/x132-designs-p0` (the run and its results) and
`claude/x132-designs-p0-ckpt` (checkpoint tarballs only). Do not touch any other `x132` branch.
Never force-push or reset an existing remote branch. The runner may commit and push results to
`claude/x132-designs-p0` and checkpoints to `claude/x132-designs-p0-ckpt`; open no PR. If the
container has no `.venv`, create it with `uv sync --extra dev --extra study` (changes no repo
file). Keep scikit-learn below 1.10 in the venv (`uv pip install 'scikit-learn<1.10'` if a newer
one resolved).

**Report to:** the row thread "Deliver roadmap row X132". Report once, at the finish or on a
failure. **Never** change code, thresholds, seeds, laws or tests, and never rerun anything to
change a result. A traceback or a refusal: report it to the row thread with the log tail; do not
patch, do not rerun.

**Scratch:** `/tmp/x132-designs-p0` and `/tmp/x132-designs-ckpt`; delete both after the final
push has landed and been reported.

## What the run decides (declared before it runs)

`summary` reads every gate by code (`summarize`). A *candidate* gate decides whether a form
ships, and its failure selects the declared fallback: replicate `F` with the default grouping,
else with the coarse grouping, else numbers only; case-control bootstrap-t, else sandwich, else
numbers only; two-phase augmented chi-square, else numbers only; each design's bands tested,
else descriptive (the two-phase bands also need each witness row, `W1^2` and `W2^2`, at level on its own gate).
A *stop* gate checks the pilot itself, including that every mutation control fails; the printed
`stop` list names the stop gates that failed. A non-empty `stop` list is a result to report, not
a reason to rerun.

Declared expectations (the pilot's docstring, from the design probes): a design at level passes
all its gates with probability about 0.98, so some design falls back falsely with probability
about 4%, and a false "numbers only" has probability about 0.03%. Expected: replicate numbers
only (the replicate variance's tails at `U_SD = 1` are heavier than `F`; the coarse grouping
does not fix the degrees of freedom), case-control likely numbers only (sandwich off level at the
strong law `CC_EFFECT = 2.5`), two-phase likely numbers only (members reject below level, about 0.005 at 0.0125) and its bands likely descriptive (`W1^2` about 0.017). The first 500 two-phase keys also run a band control with the phase-two sampling term dropped.
These are not targets: the runner reports whatever the summary prints.

## Placement and work

Cloud, Python only (no R, no container). **One runner, 4 vCPU.** Parts in order: `replicate`
(600 chunks), `case_control` (1,200 chunks), `two_phase` (1,000 chunks), then the merge and
summary. Timing from single keys: replicate about 0.05 s a key, case-control about 0.3 s, the
two-phase fit about 0.6 s; about 6 CPU-hours in all, 2 to 3 hours wall on 4 cores. If the run is
on track for more than 1.5 times that, say so in the final report.

## Shell variables

Environment variables do not survive from one Bash call to the next (`cd` does). Every block
starts with its own variables line; run each block in one call.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x132-designs
if git ls-remote --exit-code origin claude/x132-designs-p0 >/dev/null; then
  git fetch origin claude/x132-designs-p0
  git checkout -B claude/x132-designs-p0 origin/claude/x132-designs-p0
else
  git checkout -B claude/x132-designs-p0 23b50e4cb289f3b896894ede7816a5ea20b88a43
  git push -u origin claude/x132-designs-p0
fi
git branch --set-upstream-to=origin/claude/x132-designs-p0
test "$(git rev-parse HEAD)" = "23b50e4cb289f3b896894ede7816a5ea20b88a43" || { echo "wrong commit: stop"; exit 1; }
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
mkdir -p /tmp/x132-designs-p0
```

## Run (one part at a time, in the order above, into the same `$O`)

```bash
cd /home/user/cleverly-tmle
PART=replicate
O=/tmp/x132-designs-p0/runner; P=tests.studies.inverse_weight_calibration_designs_pilot; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
mkdir -p $O
nohup .venv/bin/python -m $P run --output $O --jobs $J --part $PART >> $O.stdout.log 2>&1 &
echo $! > $O.pid
```

`run.log` lines read `done <k>/<total> <group> <first>-<stop> <seconds>s`; a part is finished
when the process has exited and `run.log`'s last line reads `finished part=<part> <total>/<total>`.
Start the next part only then.

**Keepalive.** Cloud machines restart when a session sits idle, killing background jobs. Keep
the session active for the whole run with foreground sleep-and-check polling every 3 to 5
minutes; never end the turn mid-run. A bare foreground `sleep` is blocked; wait with
`timeout 240 tail -f /dev/null || true` (one Bash call, about 4 minutes), then run the check:

```bash
O=/tmp/x132-designs-p0/runner
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; ls $O/chunks | wc -l; tail -1 $O/run.log
```

## Checkpoints, pushes and resume

- Each finished chunk is `$O/chunks/<group>__<first>-<stop>.parquet`, written atomically.
- At least every 30 minutes and after each finished part, push one tarball of the output to
  `claude/x132-designs-p0-ckpt` from a second worktree (never commit into the running tree):

  ```bash
  cd /home/user/cleverly-tmle
  O=/tmp/x132-designs-p0/runner; C=/tmp/x132-designs-ckpt
  if [ ! -d $C ]; then
    git worktree prune
    if git ls-remote --exit-code origin claude/x132-designs-p0-ckpt >/dev/null; then
      git fetch origin claude/x132-designs-p0-ckpt
      git worktree add $C -B claude/x132-designs-p0-ckpt origin/claude/x132-designs-p0-ckpt
    else
      git worktree add --no-track $C -B claude/x132-designs-p0-ckpt origin/claude/x132-designs-p0
    fi
  fi
  mkdir -p $C/p0c
  tar czf $C/p0c/runner.tgz --exclude='*.partial' --warning=no-file-changed --warning=no-file-removed -C /tmp/x132-designs-p0 runner runner.stdout.log
  echo "tar exit $?"    # 1 is expected while the run writes; 2 is an error: report it
  cd $C && git add -f p0c/runner.tgz && git commit -qm "X132 design pilot checkpoint $(ls $O/chunks | wc -l) chunks" \
    && git push -q origin claude/x132-designs-p0-ckpt
  ```

  If `git push` fails server-side ("commit_refs"), push the tarball through the REST git data
  API (guide `environment.md`, cloud sessions).
- After a restart, restore and resume:

  ```bash
  cd /home/user/cleverly-tmle
  O=/tmp/x132-designs-p0/runner; C=/tmp/x132-designs-ckpt
  git worktree prune
  git fetch origin claude/x132-designs-p0-ckpt
  [ -d $C ] || git worktree add $C -B claude/x132-designs-p0-ckpt origin/claude/x132-designs-p0-ckpt
  mkdir -p /tmp/x132-designs-p0
  [ -d $O/chunks ] || tar xzf $C/p0c/runner.tgz -C /tmp/x132-designs-p0
  ls $O/chunks | wc -l
  ```

  If `/tmp` survived the restart, `$O/chunks` is newer than the tarball and is kept. Check
  `git status -s` prints nothing and `HEAD` is the commit above, then run the Run block of the
  unfinished part into the same `$O`; it skips every finished chunk.

## Merge and summary (after all three parts have finished)

```bash
cd /home/user/cleverly-tmle
P=tests.studies.inverse_weight_calibration_designs_pilot; export PYTHONPATH=.
.venv/bin/python -m $P merge --output /tmp/x132-designs-p0/merged /tmp/x132-designs-p0/runner
.venv/bin/python -m $P summary --output /tmp/x132-designs-p0/merged
```

`merge` refuses a missing or doubled chunk (2,800 in all) and writes
`p0c-designs-records.parquet`; `summary` writes `p0c-designs-summary.json` and prints one line
with the decisions and the stop list.

**Finish in the main tree** (on `claude/x132-designs-p0`; nothing is running): copy
`p0c-designs-summary.json` to `tests/studies/inverse_weight_calibration_designs_p0c.json`, and
`p0c-designs-records.parquet`, `run.log` and the stdout log to `p0c-designs/`; commit, push, and
report the commit and the printed line to the row thread. Do not edit any other file and do not
open a PR.
