# X132 Part B targeted slope rerun: runner brief (2026-12-04, rev 1)

Plan B 1.1 item 4: the X130 `__slope` cells of `learner-assessment-longitudinal` (history and
slope keys, 5,400) and `learner-assessment-families` (law L1's history keys, 600) through the
targeted rerun `tests/studies/evidence/family_regen.py`, whose plan is committed
(`tests/canonical/family-regen-plan.json`). Study design review: `study-review-family-regen.md`
(B1 and S1-S8 fixed at the commit below; S9, the method-evidence pages, is the row thread's).
Mechanical; no design judgment.

**Commit:** `fd8e13af6a3adcc0df903c7f79a7983a54735dda` (on `claude/project-thread-nzzhpp`).
**Branches:** create `claude/x132-partb-slope` from the commit (the run's result) and
`claude/x132-partb-slope-ckpt` (checkpoint tarballs). Never force-push or reset an existing
remote branch. Runners may commit and push to these two branches; open no PR. If the container
has no `.venv`, create it with `uv sync --extra dev --extra study` (changes no repo file).

**Report to:** the row thread "Deliver roadmap row X132". **Never** change code, thresholds,
seeds, laws, tests or the plan file, and never rerun anything to change a result. A traceback, a
refusal or a `stop:` line: report it to the row thread with the log tail; do not patch, do not
rerun.

**Scratch:** `/tmp/x132-slope-b` and `/tmp/x132-slope-b-ckpt`; delete both after the final push
has landed and been reported.

## Placement and budget

Cloud, one runner, 4 vCPU, Python only. About 2.4 CPU-h of replaced keys and 0.9 of witnesses
(declared seconds; the smoke ran at about that rate): about 1 to 1.5 h of wall time on 4 cores.
If on track for more than 1.5 times this, post that to the row thread and keep running.

## Setup and run (one Bash call)

Environment variables do not survive between Bash calls; every block sets its own.

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-nzzhpp
if git ls-remote --exit-code origin claude/x132-partb-slope >/dev/null; then
  git fetch origin claude/x132-partb-slope
  git checkout -B claude/x132-partb-slope origin/claude/x132-partb-slope
else
  git checkout -B claude/x132-partb-slope fd8e13af6a3adcc0df903c7f79a7983a54735dda
  git push -u origin claude/x132-partb-slope
fi
test "$(git rev-parse HEAD)" = "fd8e13af6a3adcc0df903c7f79a7983a54735dda" || { echo "wrong commit: stop"; exit 1; }
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
O=/tmp/x132-slope-b; mkdir -p $O
nohup .venv/bin/python -m tests.studies.evidence.family_regen fit --output $O --jobs $(nproc --all) >> $O.stdout.log 2>&1 &
echo $! > $O.pid
```

The output stays outside the repository, so the tree stays clean for a relaunch. `$O/run.log`
reads `done <k>/<total> ...` every 50 keys and ends `finished <total>/<total>`; witnesses run
first.

**Keepalive.** Cloud machines restart when a session sits idle, killing background jobs. Keep the
session active for the whole run with foreground polling every 3 to 5 minutes and never end the
turn mid-run. A bare foreground `sleep` is blocked: wait with `timeout 240 tail -f /dev/null || true`
(one Bash call), then check:

```bash
O=/tmp/x132-slope-b
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; find $O -name '*.pkl.gz' | wc -l; tail -1 $O/run.log; tail -2 $O.stdout.log
```

## Checkpoints and resume

Every 20 minutes and when the fit finishes, push a tarball of `$O` to
`claude/x132-partb-slope-ckpt` from a second worktree (never commit into the running tree):

```bash
cd /home/user/cleverly-tmle
O=/tmp/x132-slope-b; C=/tmp/x132-slope-b-ckpt
if [ ! -d $C ]; then
  git worktree prune
  if git ls-remote --exit-code origin claude/x132-partb-slope-ckpt >/dev/null; then
    git fetch origin claude/x132-partb-slope-ckpt
    git worktree add $C -B claude/x132-partb-slope-ckpt origin/claude/x132-partb-slope-ckpt
  else
    git worktree add --no-track $C -B claude/x132-partb-slope-ckpt origin/claude/x132-partb-slope
  fi
fi
mkdir -p $C/ckpt
tar czf $C/ckpt/run.tgz --exclude='*.partial' --warning=no-file-changed --warning=no-file-removed -C /tmp x132-slope-b x132-slope-b.stdout.log
echo "tar exit $?"   # 1 is expected while the run writes; 2 is an error: report it
cd $C && git add -f ckpt/run.tgz && git commit -qm "X132 slope rerun checkpoint $(find $O -name '*.pkl.gz' | wc -l) keys" && git push -q origin claude/x132-partb-slope-ckpt
```

Post each push's commit to the row thread. If `git push` fails server-side ("commit_refs"),
push through the REST git data API (guide `environment.md`).

After a restart: restore and relaunch.

```bash
cd /home/user/cleverly-tmle
C=/tmp/x132-slope-b-ckpt
git worktree prune
git fetch origin claude/x132-partb-slope-ckpt
[ -d $C ] || git worktree add $C -B claude/x132-partb-slope-ckpt origin/claude/x132-partb-slope-ckpt
[ -d /tmp/x132-slope-b/learner-assessment-longitudinal ] || [ -d /tmp/x132-slope-b/learner-assessment-families ] || tar xzf $C/ckpt/run.tgz -C /tmp
find /tmp/x132-slope-b -name '*.pkl.gz' | wc -l
```

Then run the Setup and run block again (same commit; the checkout branch now exists). The fit
skips every key already written. `run.json` holds the run's provenance: if the relaunch refuses
with "records another run" (a different image or machine), report it and stop.

## Analyse and install (after the fit has exited with `finished`)

```bash
cd /home/user/cleverly-tmle
export PYTHONPATH=.
O=/tmp/x132-slope-b
.venv/bin/python -m tests.studies.evidence.family_regen analyse --output $O --install 2>&1 | tail -5
git status -s
```

It prints one JSON line (each study's moved flags and changed verdicts) or a `stop:`/`refused:`
line. On a stop, push a final checkpoint, report the line and `$O/*-replay-miss.json` to the row
thread, and commit nothing. On success `git status -s` lists exactly: modified `manifest.json`,
`printed.csv`, `properties.csv`, `property-replicates.parquet`, `run.log` in each of
`tests/canonical/learner_assessment_longitudinal/` and `tests/canonical/learner_assessment_families/`,
and new `family_regen/record.json` and `family_regen/slope-readings.parquet` in each. Anything
else: report and commit nothing. Then:

```bash
cd /home/user/cleverly-tmle
PYTHONPATH=. .venv/bin/python -m pytest -q tests/unit/test_family_regen.py 2>&1 | tail -2
git add tests/canonical/learner_assessment_longitudinal tests/canonical/learner_assessment_families
git commit -qm "X132 Part B: targeted slope rerun of the X130 slope cells" && git push -q origin claude/x132-partb-slope
git log --oneline -1; cp /tmp/x132-slope-b/analysis.json /tmp/x132-slope-b-analysis.json; cat /tmp/x132-slope-b-analysis.json
```

Report the commit, the test line and `analysis.json` to the row thread.
