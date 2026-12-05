# X131 rerun runner brief (2026-12-03)

Full rerun of `survival-calibration-continuous` at the fixed engine (underflow-fix plan, section 8;
the rerun declaration is in the driver's docstring and `regenerate.py`). The first declared run
lost 36 of D4's fits to a library defect fixed in esbraun/cleverly-tmle#986, so it is void.
Mechanical; no design judgment. Never change code, thresholds, seeds, tests or artifacts, and
never rerun to change a result.

**Ready.** Design-review check passed (`rows/X131/rerun-design-check.md`, verdict run; minors fixed at 3e63b5b1). Declared at `3e63b5b146f19a7654dd2ae36c257faf02f821ce` on branch `claude/x131-rerun`;
start when the coordinator assigns a runner.

## Placement

- **Work.** 15,500 property fits, 9,000 oracle draws (minutes), 1,000 primary fits (the sanity
  row). P0 measured 2.6 (C), 4.4 (Cc), 1.9 (Ch), 1.4 (C10), 3.4 (NPH), 2.4 (CW) s per fit on a
  4-vCPU cloud machine at 4 jobs: about 14.4 CPU-hours by law (shard 1/2: 6.8, shard 2/2: 7.6
  with the primary). The declaration smoke on 4 jobs read 4.0 s per fit on average (C 3.7,
  Cc 5.3, Ch 1.7, NPH 3.5, CW 2.9, the `c` twins 4.3 to 5.9), so allow up to about 19 CPU-hours.
- **Cloud estimate.** Two runners, one shard each: about 2 to 2.5 h of compute on 4 cores, plus
  about 1 h to set up and push and 0.5 h for the merge: about 4 h to a pushed result. One
  runner unsharded: about 4 to 5 h of compute, about 5.5 h to a pushed result.
- **Local estimate.** No local rate is recorded for this study; it has no R phase.
- **Choice: cloud, two runners** (runner A: shard 1/2; runner B: shard 2/2, then the merge). If
  only one runner is available, it runs shard 1/2, then shard 2/2, then the merge, on the same
  machine with the same commands.

## Setup (each runner)

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x131-rerun --track origin/claude/x131-rerun   # pushed by the row thread; both runners
git status -s                                # must be empty
git rev-parse HEAD @{u}                      # both must print 3e63b5b146f19a7654dd2ae36c257faf02f821ce
nproc --all                                  # J = this number
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
K=1                                          # runner A: 1; runner B: 2
O=/tmp/x131-rerun/s$K                     # outside the repo; must not exist or be empty
mkdir -p /tmp/x131-rerun
```

**Identical versions on both shards.** The first run's merge refused shards with different
numpy and pandas versions. Install from the lock and check before running:

```bash
uv python install 3.13.14
uv sync --locked --python 3.13.14 --extra dev     # never `uv lock` or upgrade
git status -s                                     # must be empty
.venv/bin/python -c "
import platform, importlib.metadata as m, cleverly
v = {'python': platform.python_version(), **{p: m.version(p) for p in ('numpy','scipy','pandas','scikit-learn','joblib')}}
want = {'python':'3.13.14','numpy':'2.5.4','scipy':'1.18.1','pandas':'3.1.1','scikit-learn':'1.9.1','joblib':'1.6.0'}
print(v); print('cleverly from', cleverly.__file__)
assert v == want, 'versions differ from the lock: stop and report'
assert cleverly.__file__.startswith('/home/user/cleverly-tmle/src/'), 'cleverly is not this tree'"
```

The run guard refuses unless the tree is clean, `HEAD` equals its pushed upstream, `cleverly`
imports from this tree's `src`, and all five thread variables are 1. A shard refuses an `$O` that
holds anything other than its own `shard.json`, `checkpoints/` and `run.log`, so stdout goes to
`$O.stdout.log` beside it, never into `$O`.

## Run the shard

```bash
nohup .venv/bin/python -m tests.canonical.survival_calibration_continuous.regenerate \
  --shard $K/2 --output $O --jobs $J > $O.stdout.log 2>&1 &
```

The first stdout line reads `shard K/2: <keys> keys into ...` (12250 keys for shard 1, 13250 for
shard 2, which also fits the primary; the counts are unchanged from the first run). The last reads `shard K/2 wrote ...; complete: True`.

**Keepalive.** Keep the session active for the whole run: a foreground check every 3 to 5
minutes, never end the turn mid-run. Each check prints one line:

```bash
pgrep -f "survival_calibration_continuous.regenerate" >/dev/null && echo alive || echo stopped; \
  echo "$(find $O/checkpoints -name '*.pkl.gz' | wc -l) of $(python3 -c "import json;print(json.load(open('$O/shard.json'))['keys'])")"; \
  tail -1 $O.stdout.log
```

A Python traceback in `$O.stdout.log` stops the run: report it to the row thread, patch nothing.

## Checkpoints and resume

- Each finished key is one file under `$O/checkpoints/cleverly-censored-pit/{properties,primary}/`;
  `$O/shard.json` holds the shard's resume key and `complete`.
- At least hourly, and when the shard finishes, push the shard's files to
  `claude/x131-rerun-ckpt` from a second worktree (never commit into the running tree, whose
  hash the resume key reads):

  ```bash
  git -C /home/user/cleverly-tmle fetch -q origin; git -C /home/user/cleverly-tmle worktree prune
  git -C /home/user/cleverly-tmle worktree add /tmp/x131-ckpt -B claude/x131-rerun-ckpt \
    origin/claude/x131-rerun-ckpt 2>/dev/null \
    || git -C /home/user/cleverly-tmle worktree add /tmp/x131-ckpt -B claude/x131-rerun-ckpt origin/claude/x131-rerun 2>/dev/null || true
  cd /tmp/x131-ckpt && git pull -q --rebase origin claude/x131-rerun-ckpt 2>/dev/null; \
  mkdir -p shard$K && cp -r $O/checkpoints $O/shard.json $O/run.log shard$K/ && cp $O.stdout.log shard$K/stdout.log && \
  git add shard$K && git commit -qm "X131 rerun shard $K/2 checkpoint: $(find shard$K/checkpoints -name '*.pkl.gz' | wc -l) keys" && \
  (git push -q origin claude/x131-rerun-ckpt || (git pull -q --rebase origin claude/x131-rerun-ckpt && git push -q origin claude/x131-rerun-ckpt)); \
  git log --oneline -1; cd /home/user/cleverly-tmle
  ```

  Post each push's commit to the row thread. Each runner writes only its own `shard$K/`.
- **After a restart** (machine or session): redo Setup, then restore and relaunch the exact Run
  command into the same `$O`:

  ```bash
  git fetch origin claude/x131-rerun-ckpt
  rm -rf $O && mkdir -p $O
  git archive origin/claude/x131-rerun-ckpt shard$K | tar -x -C /tmp/x131-rerun
  mv /tmp/x131-rerun/shard$K/checkpoints /tmp/x131-rerun/shard$K/shard.json /tmp/x131-rerun/shard$K/run.log $O/
  rm -rf /tmp/x131-rerun/shard$K
  git status -s                              # must be empty before relaunching
  ```

  The shard skips every checkpointed key and appends to `run.log`. If it refuses with "under
  another resume key", the commit or the tree differs from the run's: stop and report.

## Merge (runner B, after both shards report `complete: True` and are pushed)

```bash
git fetch origin claude/x131-rerun-ckpt
for k in 1 2; do
  [ -f /tmp/x131-rerun/s$k/shard.json ] || { mkdir -p /tmp/x131-rerun/s$k; \
    git archive origin/claude/x131-rerun-ckpt shard$k | tar -x -C /tmp/x131-rerun; \
    mv /tmp/x131-rerun/shard$k/checkpoints /tmp/x131-rerun/shard$k/shard.json /tmp/x131-rerun/shard$k/run.log /tmp/x131-rerun/s$k/; \
    rm -rf /tmp/x131-rerun/shard$k; }
  python3 -c "import json;r=json.load(open('/tmp/x131-rerun/s$k/shard.json'));print(r['shard'],r['complete'],r['head'])"
done                                          # both: complete True, head 3e63b5b1...
git status -s                                 # must be empty
M=/tmp/x131-rerun/merged                   # new and empty
.venv/bin/python -m tests.canonical.survival_calibration_continuous.regenerate \
  --merge /tmp/x131-rerun/s1 /tmp/x131-rerun/s2 --output $M --jobs $J > $M.stdout.log 2>&1
echo "exit $?"; tail -3 $M.stdout.log
```

The merge fits nothing; it rebuilds the record from the shards' checkpoints in the driver's
scratch (`~/.cache/cleverly/runs/survival-calibration-continuous/<key>/`), writes the artifacts,
`manifest.json` and `run.log` into `$M`, and copies them into
`tests/canonical/survival_calibration_continuous/` (`copied N files ...`). The study is gated: a
red gate still copies the record and then exits non-zero with `... gates failed:`. That is a
result, not a crash: commit it as below and report the printed gate table. Do not rerun.

**Relaunch trap.** If the merge crashed before `copied N files` (a traceback, no manifest), move
any untracked files under `tests/canonical/survival_calibration_continuous/` out of the tree,
check `git status -s` is empty, and rerun the merge with a new empty `--output` and `--fresh`
(the scratch is not empty after a first attempt).

## Finish

```bash
git add tests/canonical/survival_calibration_continuous
git commit -m "Record the survival-calibration-continuous rerun at the fixed engine" \
  -m "Merged from shards 1/2 and 2/2 at 3e63b5b14; checkpoints on claude/x131-rerun-ckpt."
git push origin claude/x131-rerun
cp $M.stdout.log /tmp/x131-ckpt/merge-stdout.log && cd /tmp/x131-ckpt && git add merge-stdout.log \
  && git commit -qm "X131 rerun merge stdout" && git push -q origin claude/x131-rerun-ckpt; cd -
```

Report to the row thread: the result commit, the merge's exit status, the gate table (the
`gates.csv` rows with verdict `red` or `defect suspect`, or "none"), the number of `property-failures.csv` rows per cell (or "none"), the `... gates failed:` line if the merge printed one, the performance row of the
primary from `performance-tests.csv`, and each shard's `seconds` from its `shard.json`. Do not
open a PR and do not edit any other file under `tests/`; the row thread reads and registers.

**Push fallback.** If `git push` fails server-side ("commit_refs"), push the files through the
REST git data API (guide/environment.md, cloud sessions).
