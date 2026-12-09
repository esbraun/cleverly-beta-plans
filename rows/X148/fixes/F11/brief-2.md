# X148-F11 runner brief 2: finish both adaptive TMLE reruns from their checkpoints (2026-12-09)

PRIORITY: fix study

Resumes the declared reruns of [brief.md](brief.md) (read its Setup, Checkpoints and "When the
run finishes" sections; this brief overrides only what it states). Mechanical; no design
judgment. Never change code, thresholds, seeds, tests or artifacts, never pass `--fresh`, and
never rerun to change a result.

**Run commit (unchanged):** `65a9ed7fe5c720d8af54b15e8d00fc79b4af69de` on cleverly-tmle branch
`claude/x148-f11`. **Checkpoint branch:** `claude/x148-f11-ckpt`.

**Scratch:** `/tmp/x148-f11/` (outputs, logs, both venvs), `/tmp/x148-ckpt` (worktree),
`/tmp/x148-restore`, `~/.cache/cleverly/runs/adaptive-tmle-selective/`,
`~/.cache/cleverly/runs/adaptive-tmle-trial/`. Delete them after the result branches are pushed.

## Where each run stands

- **selective** (local queue item 69): every replicate is done (4,800 checkpoint files and the
  cached `python-rows.csv.gz`). The Windows run then crashed while writing
  `property-replicates.parquet` (WinError 32: the last memory-mapped column file was still open
  when its temporary folder was removed; a Windows-only harness bug, fixed on main separately).
  On Linux the same step succeeds, so this is minutes of work: the driver reuses the cached
  phase and only writes the record.
- **trial** (cloud runner of 2026-12-07): stopped after 705 checkpoint files when its session
  ended. About 11.5 h of work is left on 4 cores.

Both scratches are on `claude/x148-f11-ckpt` under `selective/scratch/` and `trial/scratch/`.
Each `_key.json` there is the resume key the driver must reproduce. The key holds the Python
version, so each run needs its own interpreter:

| run | Python | numpy | pandas | scipy | scikit-learn |
| --- | --- | --- | --- | --- | --- |
| selective | 3.13.16 | 2.5.4 | 3.1.1 | 1.18.1 | 1.9.1 |
| trial | 3.13.14 | 2.5.4 | 3.1.1 | 1.18.1 | 1.9.1 |

## Setup

Do brief.md's Setup (checkout at the run commit, clean tree, `HEAD` equals `@{u}`, the five
thread variables at 1, `PYTHONPATH=.`). Then build one environment per run, outside the repo:

```bash
mkdir -p /tmp/x148-f11
uv python install 3.13.16 3.13.14
UV_PROJECT_ENVIRONMENT=/tmp/x148-f11/venv-sel   uv sync --locked --extra dev --python 3.13.16
UV_PROJECT_ENVIRONMENT=/tmp/x148-f11/venv-trial uv sync --locked --extra dev --python 3.13.14
git status -s                      # must be empty
for v in sel trial; do /tmp/x148-f11/venv-$v/bin/python -c "
import platform, numpy, pandas, scipy, sklearn, cleverly
print(platform.python_version(), numpy.__version__, pandas.__version__, scipy.__version__, sklearn.__version__, cleverly.__file__)"; done
```

Each line must match its row of the table above and import `cleverly` from this checkout's
`src`. If a version differs, stop and report it to the row thread; do not run.

Restore both scratches:

```bash
rm -rf /tmp/x148-restore && mkdir -p /tmp/x148-restore
git archive origin/claude/x148-f11-ckpt selective/scratch trial/scratch | tar -x -C /tmp/x148-restore
SEL=$HOME/.cache/cleverly/runs/adaptive-tmle-selective/5cb6468f1255
TRIAL=$HOME/.cache/cleverly/runs/adaptive-tmle-trial/978a30682e76
mkdir -p $SEL $TRIAL
cp -r /tmp/x148-restore/selective/scratch/. $SEL/
cp -r /tmp/x148-restore/trial/scratch/. $TRIAL/
rm -rf $SEL/.columns-*      # the crashed write's leftover temporary folder
rm -f $TRIAL/_lock          # the stopped run's lock
find $SEL/checkpoints -type f | wc -l     # 4800
find $TRIAL/checkpoints -type f | wc -l   # 705
```

A declared run takes `--output`, `--jobs` and `--fresh` only, so the driver finds its scratch
by the key's digest: the two folder names above are the digests of the two `_key.json` files.
The driver prints `run scratch: <folder>` first. If it prints any other folder, the key differs
(Python, a library, the commit or a dirty tree): stop the run at once (`pkill -f regenerate.py`
is wrong here only if another run shares the machine; use the PID) and report.

## Run

1. **selective first** (foreground, minutes):

   ```bash
   /tmp/x148-f11/venv-sel/bin/python tests/canonical/adaptive_tmle_selective/regenerate.py \
     --output /tmp/x148-f11/selective-2 --jobs $(nproc --all) \
     > /tmp/x148-f11/selective-2.stdout.log 2>&1; echo "exit $?"
   ```

   If its first line names a folder other than `$SEL`, or it refuses the scratch, stop and
   report (the driver's message); never pass `--fresh`. Otherwise follow brief.md "When the run finishes"
   with `S=selective`, `D=adaptive_tmle_selective`: commit `tests/canonical/adaptive_tmle_selective/`
   to `claude/x148-f11-selective`, push, and report.

2. **trial** (background, about 11.5 h): restore the clean tree first
   (`git checkout claude/x148-f11 && git status -s` empty, `HEAD` the run commit), then

   ```bash
   nohup /tmp/x148-f11/venv-trial/bin/python tests/canonical/adaptive_tmle_trial/regenerate.py \
     --output /tmp/x148-f11/trial-2 --jobs $(nproc --all) \
     > /tmp/x148-f11/trial-2.stdout.log 2>&1 &
   ```

   Check at once that `/tmp/x148-f11/trial-2.stdout.log` starts with `run scratch: $TRIAL`; if
   not, kill that PID and report.

## Keepalive and checkpoints

Keep the session active for the whole run: a foreground check every 3 to 5 minutes, never end
the turn mid-run (cloud machines restart when a session sits idle, and that kills background
jobs). Each check prints one line:

```bash
pgrep -f "adaptive_tmle_trial/regenerate.py" >/dev/null && echo alive || echo stopped; \
  echo "$(find $TRIAL/checkpoints -type f | wc -l) checkpoint files"; \
  tail -1 /tmp/x148-f11/trial-2.stdout.log
```

At least hourly, and at the end, push `$TRIAL` to `claude/x148-f11-ckpt`
under `trial/scratch/` with brief.md's checkpoint block (`<scratch>` = `$TRIAL`,
`S=trial`, stdout log `/tmp/x148-f11/trial-2.stdout.log`). After a restart, redo Setup and the
restore from the newest checkpoint commit, and relaunch with a new empty `--output`
(`trial-3`, ...).

When trial finishes, follow brief.md "When the run finishes" with `S=trial`,
`D=adaptive_tmle_trial` (branch `claude/x148-f11-trial`). Report to the row thread
("Land X182 findings and owed reruns"): exit codes, last 20 lines of each stdout, wall seconds
from each `run.log`, and both branches. Do not open a PR.
