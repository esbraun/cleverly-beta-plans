# X131 Part C rerun runner brief: X171's window (2026-12-15)

Full declared rerun of `longitudinal-calibration` at a new pin. X171-F7 (#1144) changed
`ContinuousLongitudinalTMLE`'s window, so every continuous-time fitted cell moved. The cells, laws,
gates and declared red-cell readings are unchanged, and they are in
`tests/studies/longitudinal_calibration.py`'s docstring. This is mechanical work with no design
judgment. Never change code, thresholds, seeds, tests or artifacts, and never rerun to change a
result.

**Ready.** The Opus rerun check (`rows/X131/study-C-f7-check.md`) says go: a full rerun of all
50,000 keys, no pilot. Its two minors are fixed in the pin. The run is declared at
`041cd884e695fef6777cb46475ace373a81328c4` on branch `claude/x131c-f7`. Start when the
coordinator assigns runners.

## Placement

- **Work.** 31,000 property fits (five size cells at 3,000, LC at 6,000, nine power cells at 1,000, L1LD and L1CT at 500), 18,000 oracle draws (LO1, CO1, CO2 at 6,000) and 1,000 primary fits; 50,000 keys. The design check estimates about 58 CPU-hours on a shared machine, about 19.5 per shard; the L1LD and L1CT keys (n = 8000) are the slowest at about 20 to 26 s each.
- **Cloud estimate.** Three runners, one shard each: about 5 h of compute on 4 cores, plus
  about 1 h to set up and push and 0.5 h for the merge.
- **Local estimate.** None recorded; the study has no R phase.
- **Choice: cloud, three runners** (runner A: shard 1/3; runner B: shard 2/3; runner C: shard
  3/3, then the merge). With fewer runners, a runner runs its shards one after another on the
  same machine with the same commands, and the last runs the merge.

## Setup (each runner)

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x131c-f7 --track origin/claude/x131c-f7  # pushed by the row thread at 041cd884; every runner
git status -s                                # must be empty
git rev-parse HEAD @{u}                      # both must print 041cd884e695fef6777cb46475ace373a81328c4 (HEAD and upstream)
nproc --all                                  # J = this number
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
K=1                                          # runner A: 1; runner B: 2; runner C: 3
O=/tmp/x131c-f7/s$K                     # outside the repo; must not exist or be empty
mkdir -p /tmp/x131c-f7
```

**Identical versions on every shard.** The merge refuses shards with different numpy or pandas
versions. Install from the lock (every runner then holds the lock's versions) and post the printed
versions to the row thread before running:

```bash
uv python install 3.13.14
uv sync --locked --python 3.13.14 --extra dev     # never `uv lock` or upgrade
git status -s                                     # must be empty
.venv/bin/python -c "
import platform, importlib.metadata as m, cleverly
v = {'python': platform.python_version(), **{p: m.version(p) for p in ('numpy','scipy','pandas','scikit-learn','joblib')}}
print(v); print('cleverly from', cleverly.__file__)
assert cleverly.__file__.startswith('/home/user/cleverly-tmle/src/'), 'cleverly is not this tree'"
```

**Memory.** Each L1LD or L1CT fit holds a CT path at n = 8000. If `free -g` shows less than 1.5 GB
per job, set `J` to the available GB divided by 1.5 (rounded down) before the Run command.

The run guard refuses unless the tree is clean, `HEAD` equals its pushed upstream, `cleverly`
imports from this tree's `src`, and all five thread variables are 1. A shard refuses an `$O` that
holds anything other than its own `shard.json`, `checkpoints/` and `run.log`, so stdout goes to
`$O.stdout.log` beside it, never into `$O`.

## Run the shard

```bash
nohup .venv/bin/python -m tests.canonical.longitudinal_calibration.regenerate \
  --shard $K/3 --output $O --jobs $J > $O.stdout.log 2>&1 &
```

The first stdout line reads `shard K/3: <keys> keys into ...` (16340 keys for shard 1, 16331 for shard 2, 17329 for shard 3, which also fits the primary). The last reads `shard K/3 wrote ...; complete: True`.

**Keepalive.** Keep the session active for the whole run: a foreground check every 3 to 5
minutes, never end the turn mid-run. Each check prints one line:

```bash
pgrep -f "longitudinal_calibration.regenerate" >/dev/null && echo alive || echo stopped; \
  echo "$(find $O/checkpoints -name '*.pkl.gz' | wc -l) of $(python3 -c "import json;print(json.load(open('$O/shard.json'))['keys'])")"; \
  tail -1 $O.stdout.log
```

A Python traceback in `$O.stdout.log` stops the run: report it to the row thread, patch nothing.

## Checkpoints and resume

- Each finished key is one file under `$O/checkpoints/cleverly-path-calibration/{properties,primary}/`;
  `$O/shard.json` holds the shard's resume key and `complete`.
- At least hourly, and when the shard finishes, push the shard's files to
  `claude/x131c-f7-ckpt` from a second worktree (never commit into the running tree, whose
  hash the resume key reads):

  ```bash
  git -C /home/user/cleverly-tmle fetch -q origin; git -C /home/user/cleverly-tmle worktree prune
  git -C /home/user/cleverly-tmle worktree add /tmp/x131c-f7-ckpt -B claude/x131c-f7-ckpt \
    origin/claude/x131c-f7-ckpt 2>/dev/null \
    || git -C /home/user/cleverly-tmle worktree add /tmp/x131c-f7-ckpt -B claude/x131c-f7-ckpt origin/claude/x131c-f7 2>/dev/null || true
  cd /tmp/x131c-f7-ckpt && git pull -q --rebase origin claude/x131c-f7-ckpt 2>/dev/null; \
  mkdir -p shard$K && cp -r $O/checkpoints $O/shard.json $O/run.log shard$K/ && cp $O.stdout.log shard$K/stdout.log && \
  git add shard$K && git commit -qm "X131 Part C rerun shard $K/3 checkpoint: $(find shard$K/checkpoints -name '*.pkl.gz' | wc -l) keys" && \
  (git push -q origin claude/x131c-f7-ckpt || (git pull -q --rebase origin claude/x131c-f7-ckpt && git push -q origin claude/x131c-f7-ckpt)); \
  git log --oneline -1; cd /home/user/cleverly-tmle
  ```

  Post each push's commit to the row thread. Each runner writes only its own `shard$K/`.
- **After a restart** (machine or session): redo Setup, then restore and relaunch the exact Run
  command into the same `$O`:

  ```bash
  git fetch origin claude/x131c-f7-ckpt
  rm -rf $O && mkdir -p $O
  git archive origin/claude/x131c-f7-ckpt shard$K | tar -x -C /tmp/x131c-f7
  mv /tmp/x131c-f7/shard$K/checkpoints /tmp/x131c-f7/shard$K/shard.json /tmp/x131c-f7/shard$K/run.log $O/
  rm -rf /tmp/x131c-f7/shard$K
  git status -s                              # must be empty before relaunching
  ```

  The shard skips every checkpointed key and appends to `run.log`. If it refuses with "under
  another resume key", the commit or the tree differs from the run's: stop and report.

## Merge (runner C, after all three shards report `complete: True` and are pushed)

```bash
git fetch origin claude/x131c-f7-ckpt
for k in 1 2 3; do
  [ -f /tmp/x131c-f7/s$k/shard.json ] || { mkdir -p /tmp/x131c-f7/s$k; \
    git archive origin/claude/x131c-f7-ckpt shard$k | tar -x -C /tmp/x131c-f7; \
    mv /tmp/x131c-f7/shard$k/checkpoints /tmp/x131c-f7/shard$k/shard.json /tmp/x131c-f7/shard$k/run.log /tmp/x131c-f7/s$k/; \
    rm -rf /tmp/x131c-f7/shard$k; }
  python3 -c "import json;r=json.load(open('/tmp/x131c-f7/s$k/shard.json'));print(r['shard'],r['complete'],r['head'])"
done                                          # all three: complete True, head 041cd884...
git status -s                                 # must be empty
M=/tmp/x131c-f7/merged                   # new and empty
.venv/bin/python -m tests.canonical.longitudinal_calibration.regenerate \
  --merge /tmp/x131c-f7/s1 /tmp/x131c-f7/s2 /tmp/x131c-f7/s3 --output $M --jobs $J > $M.stdout.log 2>&1
echo "exit $?"; tail -3 $M.stdout.log
```

The merge fits nothing; it rebuilds the record from the shards' checkpoints in the driver's
scratch (`~/.cache/cleverly/runs/longitudinal-calibration/<key>/`), writes the artifacts,
`manifest.json` and `run.log` into `$M`, and copies them into
`tests/canonical/longitudinal_calibration/` (`copied N files ...`). The study is gated: a
red gate still copies the record and then exits non-zero with `... gates failed:`. That is a
result, not a crash: commit it as below and report the printed gate table. Do not rerun.

**Relaunch trap.** If the merge crashed before `copied N files` (a traceback, no manifest), move
any untracked files under `tests/canonical/longitudinal_calibration/` out of the tree,
check `git status -s` is empty, and rerun the merge with a new empty `--output` and `--fresh`
(the scratch is not empty after a first attempt).

## Finish

```bash
git add tests/canonical/longitudinal_calibration
git commit -m "Record the longitudinal-calibration rerun on X171's window" \
  -m "Merged from shards 1/3, 2/3 and 3/3 at 041cd884; checkpoints on claude/x131c-f7-ckpt."
git push origin claude/x131c-f7
cp $M.stdout.log /tmp/x131c-f7-ckpt/merge-stdout.log && cd /tmp/x131c-f7-ckpt && git add merge-stdout.log \
  && git commit -qm "X131 Part C rerun merge stdout" && git push -q origin claude/x131c-f7-ckpt; cd -
```

Report to the row thread: the result commit, the merge's exit status, the gate table (the
`gates.csv` rows with verdict `red` or `defect suspect`, or "none"), the performance row of the
primary from `performance-tests.csv`, the reading rows of `L1LD`, `L1CT` and `LC`, and each shard's `seconds` from its `shard.json`. Do not
open a PR and do not edit any other file under `tests/`; the row thread reads and registers.

**Push fallback.** If `git push` fails server-side ("commit_refs"), push the files through the
REST git data API (guide/environment.md, cloud sessions).
