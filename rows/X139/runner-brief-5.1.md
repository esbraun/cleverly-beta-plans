# X139 runner brief: plan 5.1 study-equivalence slices (base vs candidate)

Run-only. Do not change code, thresholds, seeds, tests or artifacts, and do not rerun to change a
result. Report back to the X139 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9FnsDQdXCWiidXRzGU7PBYv)
when done or blocked.

## Commits

- base: cleverly-tmle `628f4134` (main before X139)
- candidate: cleverly-tmle `b2072995` (first pass), then `ed99e875` (second pass, `--out /tmp/x139/out/candidate-ed99e875`; results under `evidence/5.1/candidate-ed99e875/`; compare base vs it into `compare-ed99e875.json`)
- script: cleverly-beta-plans `rows/X139/evidence/equivalence.py` on branch
  `claude/project-thread-fq426a` (fetch that branch; the file is not on plans main yet)

## Setup (cloud runner, 4 vCPU)

```bash
cd ~/cleverly-tmle            # the repository checkout; its .venv has cleverly[dev]
git fetch origin main claude/project-thread-fq426a
git worktree add --detach /tmp/x139/base 628f4134
git worktree add --detach /tmp/x139/cand b2072995
# The editable install points at the main checkout; PYTHONPATH below wins over its .pth entry.
# Each worktree needs the generated version file:
for arm in base cand; do cp src/cleverly/_version.py /tmp/x139/$arm/src/cleverly/; done
PLANS=~/cleverly-beta-plans   # checked out at branch claude/project-thread-fq426a
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

Check each arm imports its own tree before running:
`cd /tmp/x139/base && PYTHONPATH=/tmp/x139/base/src ~/cleverly-tmle/.venv/bin/python -c "import cleverly; print(cleverly.__file__)"`
must print `/tmp/x139/base/src/cleverly/__init__.py` (and likewise for `cand`).

## Commands

Run both arms at once, each with `--jobs 2` (4 processes in all), each from its own worktree:

```bash
mkdir -p /tmp/x139/out
cd /tmp/x139/base && PYTHONPATH=/tmp/x139/base/src nohup ~/cleverly-tmle/.venv/bin/python \
  $PLANS/rows/X139/evidence/equivalence.py run --out /tmp/x139/out/base --jobs 2 > /tmp/x139/base.log 2>&1 &
cd /tmp/x139/cand && PYTHONPATH=/tmp/x139/cand/src nohup ~/cleverly-tmle/.venv/bin/python \
  $PLANS/rows/X139/evidence/equivalence.py run --out /tmp/x139/out/candidate --jobs 2 > /tmp/x139/cand.log 2>&1 &
```

The cells are the first 20 replicates of every cell of 10 studies and 5 of the three bootstrap
studies (`SLICES` in the script, declared before the run). Expected time: 1 to 3 hours per arm
(the longitudinal slice is the longest, about 3 minutes per replicate).

When both logs show every module `done` or `FAILED`:

```bash
~/cleverly-tmle/.venv/bin/python $PLANS/rows/X139/evidence/equivalence.py compare \
  /tmp/x139/out/base /tmp/x139/out/candidate > /tmp/x139/out/compare.json
```

## Keepalive, checkpoints, relaunch

- Keep the session active for the whole run with foreground sleep-and-check polling every few
  minutes (`tail` both logs); never end the turn mid-run. Cloud machines restart idle sessions and
  kill background jobs.
- After each module finishes in either arm, copy the new `<module>.csv.gz` (and any
  `.failed.txt`) to `$PLANS/rows/X139/evidence/5.1/<arm>/`, `git add -f` (plans ignores `*.gz`),
  commit and push to the plans branch `claude/x139-equivalence-run` (create it from
  `origin/claude/project-thread-fq426a`). Push at least every 30 minutes.
- After a restart: recreate the worktrees if missing, restore finished modules from the branch
  into `/tmp/x139/out/<arm>/`, and relaunch the same commands; `run` skips modules already written.
- A module that raises writes `<module>.failed.txt` and the run continues; report it, do not fix it.

## Where results go

Commit `compare.json`, both logs and every csv.gz under `rows/X139/evidence/5.1/` on
`claude/x139-equivalence-run` in cleverly-beta-plans. Do not open a PR (the X139 thread folds it
into its plans PR). Report the branch head and a one-line summary per study from `compare.json`
(regenerate true/false, flips, worst scaled difference) to the X139 thread.
