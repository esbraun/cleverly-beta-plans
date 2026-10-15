# X46 run procedure: `longitudinal-repeated-crossfit`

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
   `X46-progress.md`. At this remediation it is `ce0c8018cca14931fe8378a0ca6344f0d47cc552`.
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
`PASS_PROBABILITIES`. The calibration family passes jointly with probability about 0.55, so a red
calibration row is likely; rules 3 to 5 read it. No size, margin or law moves after a verdict.

## 5. The artifact commit (unfreezes the branch)

Commit the artifacts, apply `_x46/study/staged/registration.patch` (`git apply --check` passes
at `ce0c8018`), fill the `RUN` placeholders of the grid row and the descriptions, run the handoff
checks, and push. The `x46-checkpoints` branch can then be deleted.

## Restore smoke (verified 2026-10-15)

`./smoke_restore.sh <declared sha>` builds a venv from `uv.lock`, runs `rate_2000 --first 2`,
pushes to a local bare remote, deletes the scratch, the venv and the store clone, rebuilds the
venv with no uv cache (same key), plants a foreign `_lock` and a `.started` marker, restores,
resumes with `--first 3` ("reusing 2 checkpointed replicates"), and checks that the rows from the
restored checkpoints equal a fresh fit and that the restored files are byte-identical. Log:
`_x46/dr_fix/smoke.log` (SMOKE PASSED); a periodic-push check (`--first 12 --every 5`, three
pushes during one part) is in `_x46/dr_fix/smoke_periodic.log`.
