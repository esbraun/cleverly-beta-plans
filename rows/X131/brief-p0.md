# X131 P0 runner brief (draft, 2026-12-02)

Pilot P0 of `survival-calibration-continuous` (plan rev 5, section 5). Not a registered or
declared run: no run guard, no `regenerate.py`. Mechanical; no design judgment.

**Hold.** The oracle part already run by the row thread tripped the plan's P0 stop rule on `C`
(see progress.md, 2026-12-02). Do not start this brief until the row thread confirms that P0's
fit part is still wanted.

**Placement.** One cloud runner. Work: 2,000 fits (about 1.5 CPU-hours measured at 2.7 s per fit
per worker on a 4-vCPU cloud machine) plus 80,000 oracle draws (about 4 minutes). Estimate: about
30 minutes of compute on 4 cores plus about 1 hour to set up and push. Not sharded (the command
takes `--shard i/k` if the coordinator wants two runners; each shard into its own `$O`, then one
`merge` over both directories).

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x131-p0 3fd0d091b39389c71fb0a5544f6a11f00a207bc7   # from claude/project-thread-p97afc
git push -u origin claude/x131-p0
git status -s          # must be empty
nproc --all            # J = this number
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
O=/tmp/x131-p0/run      # outside the repo; stdout goes beside it, never into it
mkdir -p /tmp/x131-p0
```

## Run

```bash
nohup .venv/bin/python -m tests.studies.survival_calibration_continuous_pilot run \
  --output $O --jobs $J --part all > $O.stdout.log 2>&1 &
```

Oracle chunks (500 draws each) finish first, then fit chunks (5 fits each). 160 + 400 = 560
chunks in all.

**Keepalive.** Keep the session active for the whole run: foreground poll every 3 to 5 minutes,
never end the turn mid-run. Each check prints one line:

```bash
pgrep -f survival_calibration_continuous_pilot >/dev/null && echo alive || echo stopped; tail -1 $O/run.log
```

`run.log` lines read `done <k>/560 <group> <first>-<stop> <seconds>s`; the last line is
`finished 560/560`. A Python traceback in `$O.stdout.log` stops the run: report it to the row
thread, do not patch anything.

## Checkpoints and resume

- Each finished chunk is `$O/chunks/<group>__<first>-<stop>.parquet`, written atomically.
- At least hourly and when the run finishes, push the chunks to `claude/x131-p0-ckpt` from a
  second worktree (never commit into the running tree):

  ```bash
  git worktree add /tmp/x131-ckpt -B claude/x131-p0-ckpt origin/claude/x131-p0 2>/dev/null || true
  mkdir -p /tmp/x131-ckpt/p0/chunks && cp $O/chunks/*.parquet /tmp/x131-ckpt/p0/chunks/
  cd /tmp/x131-ckpt && git add p0 && git commit -qm "X131 P0 checkpoint $(ls p0/chunks | wc -l) chunks" && git push -q origin claude/x131-p0-ckpt; cd -
  ```

  Post each push's commit to the row thread. If `git push` fails server-side ("commit_refs"), use
  the REST git data API (environment.md, cloud sessions).
- After a restart: recreate `$O/chunks/` from `p0/chunks/` of `claude/x131-p0-ckpt`, then rerun
  the exact Run command into the same `$O`. It skips every finished chunk (its first log line reads
  `todo=<remaining> of 560`).

## Finish

```bash
.venv/bin/python -m tests.studies.survival_calibration_continuous_pilot merge --part all --output /tmp/x131-p0/merged $O
.venv/bin/python -m tests.studies.survival_calibration_continuous_pilot summary --output /tmp/x131-p0/merged
```

`merge` refuses a missing or doubled chunk; `summary` prints the stop rule and writes
`/tmp/x131-p0/merged/p0-summary.json`. Copy `p0-records.parquet`, `p0-summary.json`, `run.log`
and `$O.stdout.log` into `p0/` of `claude/x131-p0` (in the second worktree), commit, push, and
report the commit and the printed stop-rule line to the row thread. Do not edit any file under
`tests/` and do not open a PR; the row thread commits the summary into the tree.
