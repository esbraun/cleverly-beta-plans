# X131 Part B declared-run runner brief (2026-12-06)

Declared run of `survival-calibration-local` (plan-B rev 5, section 5). Mechanical; no design
judgment. Never change code, thresholds, seeds, tests or artifacts, and never rerun to change a
result.

**Ready.** P0 fixed the interaction sizes (`INT55c` at 0.7, the others at 0.55;
`tests/studies/survival_calibration_local_p0.json`), the study design review
(`rows/X131/study-B-review.md`) is remediated, and the declaration is committed at 4e179ed7.
Start when the coordinator assigns a runner.

## Placement

- **Work.** 26,000 property keys (16,000 fits at about 6 s with both readings, 9,500 oracle
  draws at about 1.3 s, 500 `L1` fits at `n = 8000` at about 57 s) and 1,000 primary fits at
  about 3 s: about 39 CPU-hours. Shard 1/2 holds 13,000 keys (about 19 CPU-hours), shard 2/2
  holds 14,000 (the same plus the primary, about 20 CPU-hours). Each shard carries half of every
  cell, `L1` included.
- **Cloud estimate.** Two runners, one shard each: about 5 h of compute on 4 cores, plus about
  1 h to set up and push and 0.5 h for the merge: about 6.5 h to a pushed result.
- **Local estimate.** None recorded; the study has no R phase, and the laptop is offline until
  about 2 PM Pacific.
- **Choice: cloud, two runners** (runner A: shard 1/2; runner B: shard 2/2, then the merge). If
  only one runner is available, it runs shard 1/2, then shard 2/2, then the merge, on the same
  machine with the same commands.

## Setup (each runner)

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x131b-declared --track origin/claude/x131b-declared  # pushed by the row thread at 4e179ed7; both runners
git status -s                                # must be empty
uv sync --locked --extra dev                 # if .venv is missing
git rev-parse HEAD @{u}                      # both must print 4e179ed7e45366c121be6bdab4c265e5a9851fb2
nproc --all                                  # J = this number
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
K=1                                          # runner A: 1; runner B: 2
O=/tmp/x131b-declared/s$K                     # outside the repo; must not exist or be empty
mkdir -p /tmp/x131b-declared
```

The run guard refuses unless the tree is clean, `HEAD` equals its pushed upstream, `cleverly`
imports from this tree's `src`, and all five thread variables are 1. A shard refuses an `$O` that
holds anything other than its own `shard.json`, `checkpoints/` and `run.log`, so stdout goes to
`$O.stdout.log` beside it, never into `$O`.

## Run the shard

```bash
nohup .venv/bin/python -m tests.canonical.survival_calibration_local.regenerate \
  --shard $K/2 --output $O --jobs $J > $O.stdout.log 2>&1 &
```

The first stdout line reads `shard K/2: <keys> keys into ...` (13000 keys for shard 1, 14000 for
shard 2, which also fits the primary). The last reads `shard K/2 wrote ...; complete: True`.

**Keepalive.** Keep the session active for the whole run: a foreground check every 3 to 5
minutes, never end the turn mid-run. Each check prints one line:

```bash
pgrep -f "survival_calibration_local.regenerate" >/dev/null && echo alive || echo stopped; \
  echo "$(find $O/checkpoints -name '*.pkl.gz' | wc -l) of $(python3 -c "import json;print(json.load(open('$O/shard.json'))['keys'])")"; \
  tail -1 $O.stdout.log
```

A Python traceback in `$O.stdout.log` stops the run: report it to the row thread, patch nothing.

## Checkpoints and resume

- Each finished key is one file under `$O/checkpoints/cleverly-censored-pit-local/{properties,primary}/`;
  `$O/shard.json` holds the shard's resume key and `complete`.
- At least hourly, and when the shard finishes, push the shard's files to
  `claude/x131b-declared-ckpt` from a second worktree (never commit into the running tree, whose
  hash the resume key reads):

  ```bash
  git -C /home/user/cleverly-tmle fetch -q origin; git -C /home/user/cleverly-tmle worktree prune
  git -C /home/user/cleverly-tmle worktree add /tmp/x131b-ckpt -B claude/x131b-declared-ckpt \
    origin/claude/x131b-declared-ckpt 2>/dev/null \
    || git -C /home/user/cleverly-tmle worktree add /tmp/x131b-ckpt -B claude/x131b-declared-ckpt origin/claude/x131b-declared 2>/dev/null || true
  cd /tmp/x131b-ckpt && git pull -q --rebase origin claude/x131b-declared-ckpt 2>/dev/null; \
  mkdir -p shard$K && cp -r $O/checkpoints $O/shard.json $O/run.log shard$K/ && cp $O.stdout.log shard$K/stdout.log && \
  git add shard$K && git commit -qm "X131 Part B declared shard $K/2 checkpoint: $(find shard$K/checkpoints -name '*.pkl.gz' | wc -l) keys" && \
  (git push -q origin claude/x131b-declared-ckpt || (git pull -q --rebase origin claude/x131b-declared-ckpt && git push -q origin claude/x131b-declared-ckpt)); \
  git log --oneline -1; cd /home/user/cleverly-tmle
  ```

  Post each push's commit to the row thread. Each runner writes only its own `shard$K/`.
- **After a restart** (machine or session): redo Setup, then restore and relaunch the exact Run
  command into the same `$O`:

  ```bash
  git fetch origin claude/x131b-declared-ckpt
  rm -rf $O && mkdir -p $O
  git archive origin/claude/x131b-declared-ckpt shard$K | tar -x -C /tmp/x131b-declared
  mv /tmp/x131b-declared/shard$K/checkpoints /tmp/x131b-declared/shard$K/shard.json /tmp/x131b-declared/shard$K/run.log $O/
  rm -rf /tmp/x131b-declared/shard$K
  git status -s                              # must be empty before relaunching
  ```

  The shard skips every checkpointed key and appends to `run.log`. If it refuses with "under
  another resume key", the commit or the tree differs from the run's: stop and report.

## Merge (runner B, after both shards report `complete: True` and are pushed)

```bash
git fetch origin claude/x131b-declared-ckpt
for k in 1 2; do
  [ -f /tmp/x131b-declared/s$k/shard.json ] || { mkdir -p /tmp/x131b-declared/s$k; \
    git archive origin/claude/x131b-declared-ckpt shard$k | tar -x -C /tmp/x131b-declared; \
    mv /tmp/x131b-declared/shard$k/checkpoints /tmp/x131b-declared/shard$k/shard.json /tmp/x131b-declared/shard$k/run.log /tmp/x131b-declared/s$k/; \
    rm -rf /tmp/x131b-declared/shard$k; }
  python3 -c "import json;r=json.load(open('/tmp/x131b-declared/s$k/shard.json'));print(r['shard'],r['complete'],r['head'])"
done                                          # both: complete True, head 4e179ed7...
git status -s                                 # must be empty
M=/tmp/x131b-declared/merged                   # new and empty
.venv/bin/python -m tests.canonical.survival_calibration_local.regenerate \
  --merge /tmp/x131b-declared/s1 /tmp/x131b-declared/s2 --output $M --jobs $J > $M.stdout.log 2>&1
echo "exit $?"; tail -3 $M.stdout.log
```

The merge fits nothing; it rebuilds the record from the shards' checkpoints in the driver's
scratch (`~/.cache/cleverly/runs/survival-calibration-local/<key>/`), writes the artifacts,
`manifest.json` and `run.log` into `$M`, and copies them into
`tests/canonical/survival_calibration_local/` (`copied N files ...`). The study is gated: a
red gate still copies the record and then exits non-zero with `... gates failed:`. That is a
result, not a crash: commit it as below and report the printed gate table. Do not rerun.

**Relaunch trap.** If the merge crashed before `copied N files` (a traceback, no manifest), move
any untracked files under `tests/canonical/survival_calibration_local/` out of the tree,
check `git status -s` is empty, and rerun the merge with a new empty `--output` and `--fresh`
(the scratch is not empty after a first attempt).

## Finish

```bash
git add tests/canonical/survival_calibration_local
git commit -m "Record the survival-calibration-local declared run" \
  -m "Merged from shards 1/2 and 2/2 at 4e179ed7; checkpoints on claude/x131b-declared-ckpt."
git push origin claude/x131b-declared
cp $M.stdout.log /tmp/x131b-ckpt/merge-stdout.log && cd /tmp/x131b-ckpt && git add merge-stdout.log \
  && git commit -qm "X131 Part B declared merge stdout" && git push -q origin claude/x131b-declared-ckpt; cd -
```

Report to the row thread: the result commit, the merge's exit status, the gate table (the
`gates.csv` rows with verdict `red` or `defect suspect`, or "none"), the performance row of the
primary from `performance-tests.csv`, the size and power rows of `L1` and every `D` cell, and each shard's `seconds` from its `shard.json`. Do not
open a PR and do not edit any other file under `tests/`; the row thread reads and registers.

**Push fallback.** If `git push` fails server-side ("commit_refs"), push the files through the
REST git data API (guide/environment.md, cloud sessions).
