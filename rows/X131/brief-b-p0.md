# X131 Part B P0 runner brief (2026-12-06)

Pilot P0 of `survival-calibration-local` (plan-B rev 4, section 5, "Interaction sizes"). Not a
registered or declared run: no run guard, no `regenerate.py`. Mechanical; no design judgment. The
rule below is applied by the `summary` command, not by the runner.

**Placement.** One cloud runner (Sonnet medium). Work: 600 fits at `gamma = 0.55` (200 each of
`INT55c`, `CINT`, `CINTc`), about 6 s per fit per worker in the thread's smoke (4 to 7.5 s), so about
1 CPU-hour, about 15 to 20 minutes on 4 cores; plus at most three fallback rounds of 200 fits per
law that the summary asks for (up to about 3.4 CPU-hours in all). Not sharded.

**Restart note (2026-12-06, 21:35 UTC).** The first pin (b2998041) recorded 64-bit seeds with a
dtype that the merge rounded. If you started from it, stop the run, delete `/tmp/x131b-p0`,
and start again from Setup below at the new pin. Reset `claude/x131b-p0-ckpt` too: its first
checkpoint command below recreates it from `origin/claude/x131b-p0`, so first run
`git push origin --delete claude/x131b-p0-ckpt` and `git worktree remove --force /tmp/x131b-ckpt`
if either exists. Chunks from the old pin have no `stream` column and `merge` refuses them.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-a3gr5k
git checkout -B claude/x131b-p0 578d4d32f6b52766aa4c2ee8231f823f67a12f2a
git push -u origin claude/x131b-p0
git status -s          # must be empty
uv sync --locked --extra dev   # if .venv is missing
nproc --all            # J = this number
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
O=/tmp/x131b-p0/run     # outside the repo; stdout goes beside it, never into it
mkdir -p /tmp/x131b-p0
P="nohup .venv/bin/python -m tests.studies.survival_calibration_local_pilot"
```

## Round 1

```bash
$P run --output $O --jobs $J --gamma 0.55 > $O.stdout.log 2>&1 &
```

120 chunks of 5 fits. `run.log` lines read `done <k>/120 <group> <first>-<stop> <seconds>s`; the
last line is `finished 120/120`.

**Keepalive.** Cloud machines restart when a session sits idle, which kills background jobs. Keep
the session active for the whole run with foreground sleep-and-check polling every 3 to 5 minutes,
and never end the turn mid-run. Each check prints one line:

```bash
pgrep -f survival_calibration_local_pilot >/dev/null && echo alive || echo stopped; tail -1 $O/run.log
```

A Python traceback in `$O.stdout.log` stops the run: report it to the row thread, do not patch
anything.

## Summary and later rounds

```bash
.venv/bin/python -m tests.studies.survival_calibration_local_pilot merge --output /tmp/x131b-p0/merged $O
.venv/bin/python -m tests.studies.survival_calibration_local_pilot summary --output /tmp/x131b-p0/merged
```

`summary` prints, per law, `"selected": <gamma>`, `"next": <gamma>` or `"redesign": true`. While
any law prints `"next": G`, run exactly those laws at that `G` into the same `$O`, then merge and
summarize again:

```bash
$P run --output $O --jobs $J --gamma G --laws <every law whose next is G> > $O.stdout-G.log 2>&1 &
```

Stop when no law prints `next`. A law that prints `redesign` is a result, not a failure: report
it. Do not run any gamma the summary did not name.

## Checkpoints and resume

- Each finished chunk is `$O/chunks/<group>__<first>-<stop>.parquet`, written atomically.
- At least hourly, at the end of each round and when everything finishes, push the chunks to
  `claude/x131b-p0-ckpt` from a second worktree (never commit into the running tree):

  ```bash
  git worktree add /tmp/x131b-ckpt -B claude/x131b-p0-ckpt origin/claude/x131b-p0 2>/dev/null || true
  mkdir -p /tmp/x131b-ckpt/p0/chunks && cp $O/chunks/*.parquet /tmp/x131b-ckpt/p0/chunks/
  cd /tmp/x131b-ckpt && git add p0 && git commit -qm "X131 Part B P0 checkpoint $(ls p0/chunks | wc -l) chunks" && git push -q origin claude/x131b-p0-ckpt; cd -
  ```

  If `git push` fails server-side, retry up to 4 times with backoff.
- After a restart: recreate `$O/chunks/` from `p0/chunks/` of `claude/x131b-p0-ckpt`, then rerun
  the exact command of the round you were in, into the same `$O`. It skips every finished chunk
  (its first log line reads `todo=<remaining> of <total>`).

## Finish

Copy `/tmp/x131b-p0/merged/p0-records.parquet`, `/tmp/x131b-p0/merged/p0-summary.json`,
`$O/run.log` and every `$O.stdout*.log` into `p0/` of the second worktree, commit, push to
`claude/x131b-p0-ckpt`, and report to the row thread ("Resume X131 Parts B and C") the commit and
the printed rule. Do not edit any file under `tests/` or `src/`, do not change seeds or gammas,
and do not open a PR; the row thread commits the summary into the tree.
