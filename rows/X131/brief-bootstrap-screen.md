# X131 bootstrap screen runner brief (2026-12-03)

The underflow screen of every fit of `continuous-survival-bootstrap` (3,200 fits) and
`continuous-survival-bootstrap-cross-fitted` (1,000 fits). Eric chose "Screen every bootstrap fit".
Follow the steps exactly. Do not make design judgments. Never change code, seeds or tests. Never
rerun a fit to change a result.

The screen reruns each fit's original sample in full. Each of its 500 bootstrap refits then draws
its row index and fold plan exactly as `ContinuousSurvivalTMLE._bootstrap` draws them, and runs only
the refit's initial pass. A refit is flagged when that pass raises main's survival-underflow
refusal ("The initial survival falls below ..."). Every other refusal is recorded with its reason.
The output is the list of (study, fit, refit) keys that main refused on underflow. The row thread
reads that list to decide which bootstrap fits the narrowed refusal moves.

## Placement

- **Commit.** Branch `claude/x131-bootstrap-screen` at
  `fc869eb7d235bb6ef1a5e67c3bc6e277ea1c3b1e`. That commit is main at `249ed4ce9` (the code whose
  refusals the committed bootstrap records hold) plus the screen script
  `tests/studies/continuous_survival_bootstrap_screen.py` from `claude/x131-underflow-fix`. The
  screen must run on main's refusal code, not on the fix branch: on the fix branch a refit whose
  received-arm survival underflows raises the narrowed refusal, whose message the screen does not
  count. The screen was validated on this code. It found 0, 34, 0 and 7 underflow refits in b1 27,
  b1 2894, b2 171 and b2 543, the counts that full refits read. It also found 9, 0, 6 and 0
  no-cause-2-event refusals. The fix branch's screen agreed refit by refit (seed and row-index
  hash).
- **Work.** Measured on a 4-vCPU cloud machine at 4 jobs: about 56 s of machine time per b1 fit
  (224 s per fit, 4 at once) and about 470 s per b2 fit (1,870 s per fit, 4 at once). The machine
  saturates at about 2 concurrent fits: 2 at once took 113 s per b1 fit. In all, 3,200 × 56 s +
  1,000 × 470 s ≈ 180 machine-hours, about 720 vCPU-hours. That is above the 410 core-hours
  estimated earlier, which counted the b2 fits at the b1 rate.
- **Sharding.** `--shard i/10` takes every 10th fit of the list of b1 fits then b2 fits, so each
  shard holds 420 fits: 320 b1 fits and 100 b2 fits. Shard `i` holds b1 replicates `i-1, i+9, ...,
  i+3189` and b2 replicates `i-1, i+9, ..., i+989`. That is about 18 h of compute per runner.
- **Cloud estimate.** Ten runners with 4 cores each, one shard per runner: about 0.5 h to set up
  and validate, then about 18 h of compute, then 0.5 h for the merge. About 19.5 h to a pushed
  result. Each share stays under the 24 h limit, but restarts are likely, so the checkpoints below
  matter. If the coordinator can give 20 runners, use `--shard i/20` with the same commands: 210
  fits per shard, about 9 h each.
- **Local estimate.** Not used. The work is 180 machine-hours, and it does not block a merge.
- **Choice: cloud, ten runners.** Runner `K` runs shard `K/10`. Runner 10 also runs the merge
  once every shard is complete and pushed. A runner whose shard finishes early does not take
  another shard's fits: a started shard finishes on its own machine.

## Setup (each runner)

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x131-bootstrap-screen --track origin/claude/x131-bootstrap-screen
git rev-parse HEAD @{u}       # both must print fc869eb7d235bb6ef1a5e67c3bc6e277ea1c3b1e
uv python install 3.13.14
uv sync --locked --python 3.13.14 --extra dev     # the lock at 249ed4ce9; never `uv lock` or upgrade
git status -s                 # must be empty (.venv is ignored)
nproc --all                   # J = this number (4)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
K=1                           # runner K: 1 to 10
O=/tmp/x131-screen/s$K        # outside the repo; must not exist
mkdir -p /tmp/x131-screen
```

**Identical versions on every shard.** The merge refuses shards whose Python, numpy, scipy,
pandas, scikit-learn or joblib versions differ. Each shard's `shard.json` records them, and they
are part of its resume key. Check before running:

```bash
.venv/bin/python -c "
import platform, importlib.metadata as m, cleverly
v = {'python': platform.python_version(), **{p: m.version(p) for p in ('numpy','scipy','pandas','scikit-learn','joblib')}}
want = {'python':'3.13.14','numpy':'2.4.6','scipy':'1.17.1','pandas':'3.1.1','scikit-learn':'1.9.1','joblib':'1.6.0'}
print(v); print('cleverly from', cleverly.__file__)
assert v == want, 'versions differ from the lock: stop and report'
assert cleverly.__file__.startswith('/home/user/cleverly-tmle/src/'), 'cleverly is not this tree'"
```

**Validate this environment (each runner, about 31 min at 4 jobs).** The screen ran its validation
on numpy 2.5.5, scipy 1.18.1 and pandas 3.1.2. The lock pins the versions above, so each runner
first checks that its environment reproduces the four known fits:

```bash
.venv/bin/python -m tests.studies.continuous_survival_bootstrap_screen validate \
  --write /tmp/x131-screen/validate$K --jobs $J > /tmp/x131-screen/validate$K.stdout.log 2>&1
echo "exit $?"; grep -E "underflow|MISS" /tmp/x131-screen/validate$K.stdout.log
```

Exit 0 and four `ok` lines (`b1:27: 0 underflow, 9 other`, `b1:2894: 34 underflow, 0 other`,
`b2:171: 0 underflow, 6 other`, `b2:543: 7 underflow, 0 other`) are required. A `MISS` stops the
runner: report it to the row thread and do not start the shard. Keep the session active during the
validation with the keepalive check below. Grep for `MISS` in place of the fits count.

## Run the shard

```bash
nohup .venv/bin/python -m tests.studies.continuous_survival_bootstrap_screen \
  shard --shard $K/10 --write $O --jobs $J > $O.stdout.log 2>&1 &
```

The first stdout line reads `shard K/10: 420 fits, 420 to screen into /tmp/x131-screen/sK`. Each
finished fit prints `done N of 420: b1:R U underflow, X other, S s`. The last line reads
`shard K/10 wrote 420 fits; complete: True`. The shard refuses a dirty tree, a thread variable
other than 1, or an `$O` that holds files and no `shard.json`. That is why stdout goes to
`$O.stdout.log` beside `$O`, never into it.

**Keepalive.** Keep the session active for the whole run. Run a foreground check every 3 to 5
minutes, and never end the turn mid-run. Each check prints one line:

```bash
pgrep -f "continuous_survival_bootstrap_screen" >/dev/null && echo alive || echo stopped; \
  echo "$(ls $O/fits 2>/dev/null | grep -c '\.json$') of 420"; tail -1 $O.stdout.log
```

A Python traceback in `$O.stdout.log` stops the run: report it to the row thread and patch nothing.
The first b2 fits finish about 30 min after the start. After the first hour, compare the rate with
about 23 fits an hour per shard. If the shard is on course to take more than 27 h, tell the row
thread.

## Checkpoints and resume

- Each finished fit is one file, `$O/fits/b{1,2}_R.json`, written whole (through a `.part` file).
  `$O/shard.json` holds the resume key (shard, key count, commit, versions), `complete` and
  `seconds`.
- At least hourly, and when the shard finishes, push the shard's files to
  `claude/x131-bootstrap-screen-ckpt`. Push from a second worktree, never from the running tree:
  the shard refuses a dirty tree when it relaunches. Each fit file is gzipped (about 26 KB against
  100 KB):

  ```bash
  git -C /home/user/cleverly-tmle fetch -q origin; git -C /home/user/cleverly-tmle worktree prune
  git -C /home/user/cleverly-tmle worktree add /tmp/x131-screen-ckpt -B claude/x131-bootstrap-screen-ckpt \
    origin/claude/x131-bootstrap-screen-ckpt 2>/dev/null \
    || git -C /home/user/cleverly-tmle worktree add /tmp/x131-screen-ckpt -B claude/x131-bootstrap-screen-ckpt \
       origin/claude/x131-bootstrap-screen 2>/dev/null || true
  cd /tmp/x131-screen-ckpt && git pull -q --rebase origin claude/x131-bootstrap-screen-ckpt 2>/dev/null; \
  mkdir -p shard$K/fits && for f in $O/fits/*.json; do g=shard$K/fits/$(basename $f).gz; \
    [ -f $g ] || gzip -nc $f > $g; done && cp $O/shard.json shard$K/ && cp $O.stdout.log shard$K/stdout.log && \
  git add shard$K && git commit -qm "X131 screen shard $K/10 checkpoint: $(ls shard$K/fits | wc -l) fits" && \
  (git push -q origin claude/x131-bootstrap-screen-ckpt || (git pull -q --rebase origin claude/x131-bootstrap-screen-ckpt \
    && git push -q origin claude/x131-bootstrap-screen-ckpt)); git log --oneline -1; cd /home/user/cleverly-tmle
  ```

  Post each push's commit to the row thread. Each runner writes only its own `shard$K/`.
- **After a restart** (machine or session): redo Setup, including the version check, but skip
  the validation if `validate$K` passed before the restart. Then restore and relaunch the exact Run
  command into the same `$O`:

  ```bash
  git fetch origin claude/x131-bootstrap-screen-ckpt
  rm -rf $O $O.restore && mkdir -p $O/fits $O.restore
  git archive origin/claude/x131-bootstrap-screen-ckpt shard$K | tar -x -C $O.restore
  for g in $O.restore/shard$K/fits/*.json.gz; do gunzip -c $g > $O/fits/$(basename $g .gz); done
  cp $O.restore/shard$K/shard.json $O/ && rm -rf $O.restore
  git status -s                # must be empty before relaunching
  ```

  If `$O` survived the restart, relaunch into it as it is. The shard skips every fit with a file
  under `$O/fits/`, and prints `420 fits, N to screen`. A refusal "written under another resume
  key" means the commit or the versions differ from the run's: stop and report.
- **Relaunch trap.** The shard writes nothing into the repository. If `git status -s` is not
  empty, something else wrote into the tree. Move it out of the tree, never commit it, then
  relaunch.

## Merge (runner 10, after all ten shards are `complete: True` and pushed)

```bash
git fetch origin claude/x131-bootstrap-screen-ckpt
for k in $(seq 1 10); do
  D=/tmp/x131-screen/m$k; rm -rf $D $D.restore; mkdir -p $D/fits $D.restore
  git archive origin/claude/x131-bootstrap-screen-ckpt shard$k | tar -x -C $D.restore
  for g in $D.restore/shard$k/fits/*.json.gz; do gunzip -c $g > $D/fits/$(basename $g .gz); done
  cp $D.restore/shard$k/shard.json $D/ && rm -rf $D.restore
  python3 -c "import json;r=json.load(open('$D/shard.json'));print(r['shard'],r['complete'],r['head'][:9],r['keys'])"
done                          # each: complete True, head fc869eb7d, 420
R=/tmp/x131-screen/merged     # must not exist
.venv/bin/python -m tests.studies.continuous_survival_bootstrap_screen merge \
  $(for k in $(seq 1 10); do echo /tmp/x131-screen/m$k; done) --output $R > $R.stdout.log 2>&1
echo "exit $?"; tail -1 $R.stdout.log
```

The merge fits nothing. It refuses if:

- any shard is incomplete;
- the shards ran different commits or library versions;
- the shards are not the set 1/10 to 10/10;
- any of the 4,200 fits is missing or screened twice.

It writes three files into `$R`:

- `flagged-refits.csv`: one row per underflow refit, with study slug, fit (replicate), refit,
  refit seed, row-index sha256 and reason.
- `fits.csv`: one row per fit, with study, fit, seed, refits, underflow refits, other refusals,
  `withheld` (more than 5 failed refits, so main withheld the bootstrap) and seconds.
- `merge.json`: the commit, the versions, the counts, the fits with underflow refits per study,
  the withheld fits, and the total seconds.

Its last stdout line is the summary.

Check the merge against the known fits:

```bash
grep -E "^continuous-survival-bootstrap,(27|2894)," $R/fits.csv
grep -E "^continuous-survival-bootstrap-cross-fitted,(171|543)," $R/fits.csv
```

The four rows must show 0/9, 34/0, 0/6 and 7/0 underflow and other refits, all with
`withheld True`. The withheld fits in `merge.json` must be exactly these four, the committed
records' failures. If either check fails, report it and commit nothing.

## Finish (runner 10)

```bash
mkdir -p tests/studies/continuous_survival_bootstrap_screen_results
cp $R/flagged-refits.csv $R/fits.csv $R/merge.json $R.stdout.log tests/studies/continuous_survival_bootstrap_screen_results/
git add tests/studies/continuous_survival_bootstrap_screen_results
git commit -m "Record the bootstrap underflow screen of every bootstrap fit" \
  -m "Merged from shards 1/10 to 10/10 at fc869eb7d; per-fit files on claude/x131-bootstrap-screen-ckpt."
git push origin claude/x131-bootstrap-screen
```

Report to the row thread:

- the result commit;
- the merge's exit status and its summary line;
- the number of fits with at least one underflow refit, per study, and how many of them were
  withheld;
- each shard's `seconds` from its `shard.json`.

Do not open a PR, and do not edit any other file. The row thread reads the list and plans the
replacement fits.

**Push fallback.** If `git push` fails server-side ("commit_refs"), push the files through the
REST git data API (guide/environment.md, cloud sessions).
