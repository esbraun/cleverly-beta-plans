# X46 run procedure: `longitudinal-repeated-crossfit`

## Local run (current): the 16-core Windows machine

**Declaration commit: `e1b27e0f572921e7749604db0566d55d8179744d`** on
`claude/project-thread-hmaaex` (24,000 calibration replications, RM39b2 property contract).
Take no commit on that branch until the artifact commit. The study is Python only: it needs
no Docker and no R.

| item | value |
| --- | --- |
| cost | about 357 CPU-hours by the one-key timings; `calibration_i` (law I, n = 80,000, 24,000 fits at about 41 s) is about 290 of them |
| wall time | about 26 h at 14 workers at the cloud per-core speed; plan for 24 to 40 h |
| memory | one law-I fit peaks at about 825 MB (14 workers: about 12 GB), and the driver holds about 2 GB of rows (1.34M rows, measured): peak about 15-16 GB plus the OS. Keep `--jobs 14` only with at least 24 GB RAM free; the host has 34 GB. Check the physical core count first |
| workers | `--jobs 14` leaves two of the 16 cores for the system |

Run in PowerShell. Use a clone with `core.autocrlf=false`, so the tree the guard checks and the
module bytes the manifest hashes are LF. The run guard refuses a dirty tree, a `HEAD` other than
its pushed upstream, or a thread variable other than 1.

```powershell
# 1. The declared commit, in a clean LF clone
git clone -c core.autocrlf=false -b claude/project-thread-hmaaex https://github.com/esbraun/cleverly-tmle C:\x46\repo
cd C:\x46\repo
git rev-parse HEAD   # must print e1b27e0f572921e7749604db0566d55d8179744d
git status           # must be clean and up to date with origin

# 2. The venv from uv.lock (the resume key holds the Python and library versions)
$env:UV_PROJECT_ENVIRONMENT = "C:\x46\venv"
uv sync --frozen --extra dev --python 3.13.16

# 3. The thread variables and a persistent LOCALAPPDATA (the scratch and checkpoints live there)
$env:OMP_NUM_THREADS = "1"
$env:OPENBLAS_NUM_THREADS = "1"
$env:MKL_NUM_THREADS = "1"
$env:VECLIB_MAXIMUM_THREADS = "1"
$env:NUMEXPR_NUM_THREADS = "1"
New-Item -ItemType Directory -Force C:\x46\localappdata | Out-Null
$env:LOCALAPPDATA = "C:\x46\localappdata"

# 4a. Pre-flight (one wave of law-I fits, about 10 minutes): proves memory and the run path on
#     this machine. Watch peak memory in Task Manager. Its checkpoints are reused by step 4.
C:\x46\venv\Scripts\python.exe -m tests.canonical.longitudinal_repeated_crossfit.part --part calibration_i --first 14 --jobs 14 *> C:\x46\preflight.log

# 4. The declared run, into a fresh empty --output outside the repository
if (Test-Path C:\x46\out-1) { throw "--output must be a new, empty directory" }
C:\x46\venv\Scripts\python.exe -m tests.canonical.longitudinal_repeated_crossfit.regenerate --jobs 14 --output C:\x46\out-1 *> C:\x46\declared-1.log
```

The run prints `run scratch: ...\cleverly\runs\longitudinal-repeated-crossfit\<key>`. It
fits the primary phase, then every property fit set, and checkpoints each replicate there.

**If it stops** (reboot, crash): open a new PowerShell, repeat steps 3 and 4 with the same
`LOCALAPPDATA`, the same venv and the same commit, and a new empty `--output`
(`C:\x46\out-2`, log `declared-2.log`). It prints `reusing N checkpointed replicates` and fits
only the rest. A different key means a different commit, Python or library version: stop and
fix the environment, never re-run under a new key. A stale `_lock` of a dead run in the scratch
directory must be deleted before the rerun.

**Recorded fitting failures** do not stop the run. The driver writes `property-failures.csv`,
`property-failure-accounting.csv` and `property-failure-witnesses.csv` and reads each cell under
`FAILURE_BOUND = 0.01`. Under the project-wide RM39b2 contract this bound now also covers the primary phase (it was 0 before the re-declaration). Read them, and `run.log`, before any verdict (`RED_CELL_POLICY` rule 9).

**After the run:** the artifacts, `manifest.json` and `run.log` are in
`tests/canonical/longitudinal_repeated_crossfit/`. Then step 5 below: check
`git ls-files --eol` (LF), apply `_x46/study/staged/registration.patch` (`git apply --check`
passes at e1b27e0), fill the `RUN` placeholders, read every red row by `RED_CELL_POLICY` beside
`PASS_PROBABILITIES` (the nine calibration cells pass jointly with probability about 0.89), run
the handoff checks and push.

## Cloud procedure (superseded for this declaration)

The sections below are the cloud-container procedure of the 6,000-replication declaration
`ce0c8018`. Its sizes and times are stale; its guards still describe the run.

The declared run is about 104 CPU-h, 26-40 h of wall time at 4 workers. It runs in cloud
containers that are reclaimed after about 45 minutes without session activity and rebuilt fresh.
This procedure makes every finished replicate durable within 15 minutes, and lets a fresh
container resume with the same resume key.

Tools in this directory:

| file | what it does |
| --- | --- |
| `x46run.py` | `env`, `key`, `check`, `chunk`, `push`, `restore`, `status` (stdlib only; run with `python3`) |
| `smoke_restore.sh` | the end-to-end restore smoke, against a local bare remote |

Defaults (override by flag or env var): repo `/home/claude/cleverly-tmle` (`X46_REPO`), run venv
`/home/claude/x46-venv` (`X46_VENV`), `LOCALAPPDATA=/home/claude/x46-runs` (`X46_LOCALAPPDATA`),
checkpoint store clone `/home/claude/x46-checkpoints` (`X46_STORE`), remote = the plans repo's
`origin` (`X46_REMOTE`), branch `x46-checkpoints` (`X46_BRANCH`), declared commit `X46_DECLARED`.

## Why each piece is needed

| risk | guard |
| --- | --- |
| the run guard refuses | `part.py` and `regenerate.py` refuse unless the tree is clean and `HEAD == @{u}` (`tests/diagnostics/rm18_shared.py:refusals`) and every thread variable is 1. `x46run.py chunk` also refuses unless `HEAD` is the declared sha |
| a new commit orphans every checkpoint | the resume key holds `git.head` (`tests/canonical/regenerate.py:run_key`). **Freeze `claude/project-thread-hmaaex` at the declaration commit until the artifact commit.** Plans-repo commits are free |
| a rebuilt venv changes the key | the key holds the Python, numpy, scipy, pandas and scikit-learn versions. `x46run.py env` builds the venv with `uv sync --frozen --extra dev --python 3.13.16` from `uv.lock`. Verified: a rebuild with no uv cache gives the identical key (smoke step 4) |
| the container disk is lost | `chunk` pushes every finished `*.pkl.gz` and `_key.json` to the plans repo branch `x46-checkpoints` every 15 minutes and when the part exits. A checkpoint is written by atomic rename, so copying during the run is safe |
| a stale `_lock` of a dead driver on another host refuses the resume; `.started`/`.kills` markers count kills (two kills stop a replicate) | `restore` deletes `_lock` and every `.started`, `.kills` and `.tmp`, and refuses while a part process is running |
| a recorded fitting failure | counted, not raised (`FAILURE_BOUND`, RED_CELL_POLICY rule 9); it is checkpointed and replays on resume |

## 0. Before the declaration (the parent)

1. Merge `origin/main` into `claude/project-thread-hmaaex` if wanted (main moves; a later merge
   would move `HEAD` during the run). Run the handoff checks. Push.
2. The pushed `HEAD` is the declaration commit. Record it: `X46_DECLARED=<sha>` in
   `X46-progress.md`. The current declaration is `e1b27e0f572921e7749604db0566d55d8179744d` (local run above).
3. Take no commit on `claude/project-thread-hmaaex` until step 5.

## 1. Every container (the first one, and after every reclaim)

```bash
cd /home/claude/cleverly-tmle
git fetch origin && git checkout claude/project-thread-hmaaex && git reset --hard origin/claude/project-thread-hmaaex
git rev-parse HEAD          # must print the declared sha
export X46_DECLARED=<declared sha>
cd /home/claude/cleverly-beta-plans/_x46/run
python3 x46run.py env       # builds /home/claude/x46-venv from uv.lock, prints scratch and key
python3 x46run.py restore   # first container: "no checkpoints for key ..." is expected; skip it
python3 x46run.py status
```

`env` prints `key <12 hex>`. After a reclaim it must equal the key in the store
(`x46-checkpoints:longitudinal-repeated-crossfit/<key>/`). `restore` refuses when it does not.
A different key means a different commit or Python version: stop and fix the environment, never
re-run under a new key.

## 2. The parts, in order

Run each command in the background with its output redirected, and check its exit status. Each
`chunk` exits non-zero when the part fails. Wall times are at 4 workers, probe medians
(`X46-progress.md` budget table); law I may run up to 60% slower.

| # | command | wall |
| --- | --- | --- |
| 1 | `python3 x46run.py chunk --part primary` | 0.6 h |
| 2 | `python3 x46run.py chunk --part calibration_d` | 0.8 h |
| 3 | `python3 x46run.py chunk --part calibration_s` | 0.5 h |
| 4 | `python3 x46run.py chunk --part calibration_c` | 0.6 h |
| 5 | `python3 x46run.py chunk --part calibration_m` | 0.3 h |
| 6 | `python3 x46run.py chunk --part rate_2000` | 0.1 h |
| 7 | `python3 x46run.py chunk --part rate_8000` | 0.1 h |
| 8 | `python3 x46run.py chunk --part rate_32000` | 0.4 h |
| 9 | `python3 x46run.py chunk --part stability_d` | 0.1 h |
| 10 | `python3 x46run.py chunk --part stability_i` | 1.5-2.4 h |
| 11 | `python3 x46run.py chunk --part ipsi_primary --first 800`, then `--part ipsi_primary` | 2.2-3.5 h each |
| 12 | `python3 x46run.py chunk --part calibration_i --first 1200`, then `--first 2400`, `--first 3600`, `--first 4800`, then `--part calibration_i` | 3.3-5.3 h each |

The cheap parts run first, so a defect shows before the law-I hours. A chunk with `--first K`
reuses every checkpoint below `K` and fits the rest. Rerunning a finished part fits nothing.

Example, in the background:

```bash
cd /home/claude/cleverly-beta-plans/_x46/run
nohup python3 x46run.py chunk --part calibration_i --first 1200 > /home/claude/x46-runs/chunk.out 2>&1 &
echo $! > /home/claude/x46-runs/chunk.pid
```

**Keep the session active.** A background process alone may not count as activity. Check
`python3 x46run.py status` and the tail of `chunk.out` at least every 30 minutes (for example a
Monitor until-loop with a 25-minute timeout). A reclaim then costs at most 15 minutes of fits
plus the replicates in flight.

**After a reclaim:** step 1 again (`env`, `restore`), then rerun the chunk that was running. It
reuses every pushed replicate.

**Manual push:** `python3 x46run.py push` copies and pushes whatever is finished.

## 3. The declared run (collects every part and writes the artifacts)

```bash
cd /home/claude/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export LOCALAPPDATA=/home/claude/x46-runs
python3 /home/claude/cleverly-beta-plans/_x46/run/x46run.py status   # every part complete
test ! -e /home/claude/x46-out                                          # a new, empty --output
nohup /home/claude/x46-venv/bin/python -m tests.canonical.longitudinal_repeated_crossfit.regenerate \
    --jobs 4 --output /home/claude/x46-out > /home/claude/x46-runs/declared.out 2>&1 &
```

It fits nothing a part finished, summarizes, and copies the artifacts, `manifest.json` and
`run.log` into `tests/canonical/longitudinal_repeated_crossfit/`. If it stops, run it again with
a new empty `--output`. Read `run.log` for recorded failures before reading any verdict.

## 4. Reading the result

Read every red row by `RED_CELL_POLICY` in
`tests/studies/longitudinal_repeated_crossfit_properties.py`, beside its declared probability in
`PASS_PROBABILITIES`. The calibration family passes jointly with probability about 0.89, so a red
calibration row has probability about 0.11; rules 3 to 5 read it. No size, margin or law moves after a verdict.

## 5. The artifact commit (unfreezes the branch)

Commit the artifacts, apply `_x46/study/staged/registration.patch` (`git apply --check` passes
at `e1b27e0f`), fill the `RUN` placeholders of the grid row and the descriptions, run the handoff
checks, and push. The `x46-checkpoints` branch can then be deleted.

## Restore smoke (verified 2026-10-15)

`./smoke_restore.sh <declared sha>` builds a venv from `uv.lock`, runs `rate_2000 --first 2`,
pushes to a local bare remote, deletes the scratch, the venv and the store clone, rebuilds the
venv with no uv cache (same key), plants a foreign `_lock` and a `.started` marker, restores,
resumes with `--first 3` ("reusing 2 checkpointed replicates"), and checks that the rows from the
restored checkpoints equal a fresh fit and that the restored files are byte-identical. Log:
`_x46/dr_fix/smoke.log` (SMOKE PASSED); a periodic-push check (`--first 12 --every 5`, three
pushes during one part) is in `_x46/dr_fix/smoke_periodic.log`.
