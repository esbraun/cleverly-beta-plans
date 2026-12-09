# X148-F11 runner brief: regenerate the two adaptive TMLE records (2026-12-07)

Declared reruns of `adaptive-tmle-trial` and `adaptive-tmle-selective`, unchanged in design, on
the fix that makes the adaptive TMLE cv form's small-sample df and acceleration read the terms its
variance sums ([finding](../../../../external-review/library-audit-2026-12-06/findings/X148-F11.md)).
Mechanical; no design judgment. Never change code, thresholds, seeds, tests or artifacts, and
never rerun to change a result.

**Design review** (Opus, 2026-12-07): the fix is right; a full declared rerun of both records is
forced (the declared form has no cell selector and a manifest records one commit); no verdict
can flip (endpoints move at most 0.1 % of the width; the nearest gate, `a3_pi` coverage lower
0.918 against 0.90). Its one finding (no witness for the fold-size weight) is fixed at the run
commit.

**Run commit:** `65a9ed7fe5c720d8af54b15e8d00fc79b4af69de` on cleverly-tmle branch `claude/x148-f11` (it holds X148-F7, PR #1025).

## Placement

Smoke (`--replicates 4`, 4 cloud cores, 2026-12-07): trial 66 s, selective 331 s.

| record | replicates | cloud, one 4-core runner | local, 16 cores (last run.log) | choice |
| --- | ---: | --- | --- | --- |
| `adaptive_tmle_trial` | 2,800 | about 13 h + 1 h setup and push | 6.9 h | **cloud runner** |
| `adaptive_tmle_selective` | 2,400 | about 55 h (no `--shard` in this driver) | 23.1 h | **local queue** |

Neither driver shards. Running both at once (trial in the cloud, selective locally) gives the
earliest pushed result, about 23 h; both locally in sequence would take about 30 h.

## Setup (each machine)

```bash
cd <cleverly-tmle checkout>
git fetch origin
git checkout -B claude/x148-f11 --track origin/claude/x148-f11
git status -s                      # must be empty
git rev-parse HEAD @{u}            # both must print 65a9ed7fe5c720d8af54b15e8d00fc79b4af69de
nproc --all                        # J = this number (16 locally, 4 in the cloud)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
```

`uv sync --locked --extra dev` first if `.venv` is missing. The guard refuses unless the tree is
clean, `HEAD` equals its pushed upstream, `cleverly` imports from this tree's `src` and the five
thread variables are 1. On Windows set the same variables in the shell and use
`.venv\Scripts\python.exe`.

## Run

Cloud runner (trial), `S=trial`, `D=adaptive_tmle_trial`; local queue (selective), `S=selective`,
`D=adaptive_tmle_selective`:

```bash
O=/tmp/x148-f11/$S                 # outside the repo, new and empty
mkdir -p /tmp/x148-f11
nohup .venv/bin/python tests/canonical/$D/regenerate.py --output $O --jobs $J > /tmp/x148-f11/$S.stdout.log 2>&1 &
```

The driver prints its scratch directory (the checkpoints, under
`~/.cache/cleverly/runs/adaptive-tmle-<S>/<key>/checkpoints`, or `%LOCALAPPDATA%\cleverly\runs\...`
on Windows). Record that path in your first report.

**Keepalive (cloud).** Keep the session active for the whole run: a foreground check every 3 to
5 minutes, never end the turn mid-run. Each check prints one line:

```bash
pgrep -f "$D/regenerate.py" >/dev/null && echo alive || echo stopped; \
  echo "$(find <scratch>/checkpoints -type f | wc -l) checkpoint files"; tail -1 /tmp/x148-f11/$S.stdout.log
```

A Python traceback stops the run: report it to the row thread ("Audit result surfaces and saved
artifacts"), patch nothing.

## Checkpoints and resume

- At least hourly, and at the end, push the scratch directory to `claude/x148-f11-ckpt` from a
  second worktree (never commit into the running tree):

  ```bash
  git -C <checkout> fetch -q origin; git -C <checkout> worktree prune
  git -C <checkout> worktree add /tmp/x148-ckpt -B claude/x148-f11-ckpt origin/claude/x148-f11-ckpt 2>/dev/null \
    || git -C <checkout> worktree add /tmp/x148-ckpt -B claude/x148-f11-ckpt origin/claude/x148-f11 2>/dev/null || true
  cd /tmp/x148-ckpt && git pull -q --rebase origin claude/x148-f11-ckpt 2>/dev/null; \
  rm -rf $S && mkdir -p $S && cp -r <scratch>/. $S/scratch/ && cp /tmp/x148-f11/$S.stdout.log $S/ && \
  git add -A $S && git commit -qm "X148-F11 $S checkpoint: $(find $S/scratch/checkpoints -type f | wc -l) files" && \
  (git push -q origin claude/x148-f11-ckpt || (git pull -q --rebase origin claude/x148-f11-ckpt && git push -q origin claude/x148-f11-ckpt)); \
  git log --oneline -1; cd <checkout>
  ```

  Each machine writes only its own `$S/`. Post each push's commit to the row thread.
- **After a restart:** redo Setup. If `<scratch>` is gone, restore it from the branch
  (`git archive origin/claude/x148-f11-ckpt $S/scratch | tar -x -C /tmp/x148-restore` and copy
  `/tmp/x148-restore/$S/scratch/.` back to `<scratch>`). Then relaunch the Run command with a
  **new empty** `--output` (for example `$O-2`); `run.log` records what it reused. If the driver
  refuses the scratch under another key, the commit or tree differs: stop and report. Never pass
  `--fresh`.

## When the run finishes

The driver copies the record into `tests/canonical/$D/` and exits. It exits non-zero only on a
failed gate, after copying.

```bash
git status -s                      # only files under tests/canonical/$D/
git checkout -b claude/x148-f11-$S
git add tests/canonical/$D && git commit -m "X148-F11: regenerate $D at 65a9ed7fe5c720d8af54b15e8d00fc79b4af69de"
git push -u origin claude/x148-f11-$S
```

Report to the row thread: the exit code, the last 20 lines of stdout, the run's wall seconds from
`run.log`, and the branch. Do not open a PR: the row thread merges both result branches into
`claude/x148-f11`, reads the gates, checks that only `ci_lower`, `ci_upper` and `covered` moved
on the cv cells (estimates, standard errors and the pooled cells `f1a`, `f1b`, `s6_pooled`
match to rounding), refreshes the quoted figures, and registers the result.
