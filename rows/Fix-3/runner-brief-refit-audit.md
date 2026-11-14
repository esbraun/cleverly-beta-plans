# PRIORITY: fix study. Runner brief: the PR 3 refit audit (Fix-3, plan 9.8)

Run exactly this brief. No design judgment: do not change code, thresholds, seeds, tests or
artifacts, and never rerun to change a result. Report back to the Fix-3 thread ("Fix small-strata
Wald intervals") through the coordinator when done or blocked.

What it does: PR 3 changed the default interval of bounded differences (correlated MOVER) and of
continuous-outcome estimates (the skew-widened t). 134 registered studies have committed rows the
screen cannot settle. This run refits, under the shipped package, (a) replicate 0 of every
property cell and primary scenario of those studies, to learn which groups take a new interval,
then (b) 20 replicates of each group that does, to bound how far the interval moves. It fits
only seeds the studies already declared, with no held-out law, so a rerun after a crash is safe.
The driver is `tests/studies/evidence/asymmetric_refit.py`; the screen that reads its output is
`tests/studies/evidence/asymmetric_audit.py`.

## RESUME (2026-11-14): the scope stage is done; continue at step 2 on the new commit

The first run (WSL, 16 jobs, at `a4a8a15c`) finished step 1 and stopped on 37 replay
mismatches in 12 studies. Fix-3 diagnosed them (no capture bug: stale rows on main, drift
between machines, and one row PR 3 moves by design). The screen now judges each mismatch
instead of the brief stopping on it. **Do not redo step 1, and do not delete anything**: keep
`~/cleverly-tmle/tests/canonical/asymmetric-refit/` (the untracked scope outputs) and the cache
`~/fix3-refit-cache`. No study needs its scope rerun. Move the run branch to the new commit,
which changes the screen and the driver's exit status and no fitting code:

```bash
cd ~/cleverly-tmle
git status -s                             # only ?? tests/canonical/asymmetric-refit/ may show
git fetch origin claude/fix3-pr3
git checkout fix3-refit-audit
git merge --ff-only 3c7d64741900befb7950ccd15dfae598bda8318d
git push origin fix3-refit-audit          # a fast-forward; never force
git rev-parse HEAD @{u}                   # both 3c7d64741900befb7950ccd15dfae598bda8318d
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JOBS=$(nproc --all) CACHE=$HOME/fix3-refit-cache
```

Then run the step 1 check below once more (with the revised conditions: replay mismatches are
not a stop), and go on to step 2, step 3, the commit and the report. If `git merge --ff-only`
refuses, or `git status -s` shows anything other than the outputs: STOP and report.

## Commit

Run every command at commit `3c7d64741900befb7950ccd15dfae598bda8318d` of branch `claude/fix3-pr3` (the first run used `a4a8a15c5b8523682a8983102af0637f5cd841a0`; see RESUME).

## Machine

The local Study queue machine: a Windows host with 16 cores and 34 GB, running the repository in
its Linux Docker VM (24 GB). Run every command in the VM's shell, from the clone the queue uses.
**Run guard:** the queue refuses a run unless `HEAD` equals its pushed upstream. So run from a
branch pushed at `3c7d64741900befb7950ccd15dfae598bda8318d` (setup below), not from a detached HEAD, and commit the results only
after the run (the outputs are untracked files until then).

Memory: each worker holds one study's fits, and the driver process loads one study's committed
`property-replicates.parquet` at a time (at most about 37 MB on disk, about 1 to 2 GB as row
dictionaries in the key capture). Start with
`JOBS=$(nproc --all)` inside the VM (16 if it sees every core). If the VM reports memory pressure
or a worker is killed (`BrokenProcessPool`, `Killed` in the log), relaunch with `JOBS=8`: the
checkpoints keep every finished key, and a key whose worker was killed reruns alone.

Start each long command in the background with its log redirected to a file, and poll it. After
a stop, a reboot or a VM restart, relaunch with the same command and a new log name; finished
studies are skipped and the per-key checkpoints in `$CACHE` resume the unfinished one.

## Setup

```bash
cd <the queue's cleverly-tmle clone>
git fetch origin claude/fix3-pr3
git checkout -B fix3-refit-audit 3c7d64741900befb7950ccd15dfae598bda8318d
git push -u origin fix3-refit-audit       # the run guard needs HEAD == its pushed upstream
git status -s                             # must be empty
git rev-parse HEAD @{u}                   # both 3c7d64741900befb7950ccd15dfae598bda8318d
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # skip if .venv exists and imports work
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JOBS=$(nproc --all)                # 16 on this machine; 8 after memory pressure
export CACHE=$HOME/fix3-refit-cache       # outside the repo, on the VM disk; keep it across relaunches
mkdir -p $CACHE
```

The driver refuses to fit unless all five thread variables are `1`. Run every command from the
repository root with `.venv/bin/python -u -m` (a script path fails with `No module named 'tests'`).

## Step 0: the target list (seconds)

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit targets > /tmp/fix3-refit-targets.txt
wc -l /tmp/fix3-refit-targets.txt     # must print 134
```

Any other count: STOP and report.

## Step 1: the scope refit (a)

```bash
nohup .venv/bin/python -u -m tests.studies.evidence.asymmetric_refit scope --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-scope-1.log 2>&1 &
echo $! > /tmp/fix3-refit.pid
```

It walks the 134 studies in order and writes, per study, into
`tests/canonical/asymmetric-refit/<study>/`: `scope.csv`, `capture.json`, and
`scope-errors.txt` only when a key failed. Each finished study prints one JSON line; a study that
crashed prints `<study>: CRASH` and a traceback, and the walk goes on to the next study. A study
whose `scope.csv` exists is skipped, so a relaunch (same command, a new log name `-2`, `-3`, ...)
resumes. Expected: 2 to 5 CPU-hours (smoke below), so roughly 10 to 25 minutes wall at 16 jobs.

Poll: `ps -p $(cat /tmp/fix3-refit.pid)` and `tail -n 3 /tmp/fix3-refit-scope-1.log`.

When it exits, check every study:

```bash
.venv/bin/python - <<'EOF'
import json, pathlib
root = pathlib.Path("tests/canonical/asymmetric-refit")
targets = pathlib.Path("/tmp/fix3-refit-targets.txt").read_text().split()
bad = []
for slug in targets:
    path = root / slug / "capture.json"
    if not path.exists():
        bad.append(f"{slug}: no output"); continue
    s = json.loads(path.read_text())["scope"]
    if s["failed_keys"] or not s["rows"]:
        bad.append(f"{slug}: {s}")
    if not s["primary_captured"]:
        print(f"note {slug}: primary loop not captured")
    if s["replay_mismatch"]:
        print(f"replay {slug}: {s['replay_mismatch']} mismatched rows (judged by the screen)")
print("\n".join(bad) or "scope ok")
EOF
grep -c CRASH /tmp/fix3-refit-scope-*.log
```

**Stop-and-report conditions after step 1** (do not run step 2; report to the Fix-3 thread):

- any `CRASH` line in a scope log (report the study and the last 40 lines of its traceback);
- any study with `failed_keys > 0` (report the study and the first 40 lines of
  `scope-errors.txt`);
- any study with no output, or with `rows` 0.

A `primary loop not captured` note is not a stop: report the list. A replay mismatch is not a
stop either (revised 2026-11-14): report the `replay` lines; the screen judges them in step 3.

## Step 2: the projection, then the R_a refits (b)

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit project > /tmp/fix3-refit-project.log 2>&1; tail -n 1 /tmp/fix3-refit-project.log
```

This fits nothing (seconds to minutes: it captures each study's keys). Its last line is the
projected R_a CPU-hours from the scope stage's seconds per key. The projection reads replicate 0's
keys only and under-counted the smoke by up to 4x, so multiply it by 4. **If 4 x the projection
exceeds 80 CPU-hours: STOP and report the projection log**; Fix-3 will split the run.

Otherwise:

```bash
nohup .venv/bin/python -u -m tests.studies.evidence.asymmetric_refit refits --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-refits-1.log 2>&1 &
echo $! > /tmp/fix3-refit.pid
```

It refits replicates 0 to 19 of each group whose scope record takes `mover` or `skew_t` and that
the screen does not recompute exactly, writing `refits.csv` (and `refits-errors.txt` when a key
failed) beside `scope.csv`; a study with no remaining group writes an empty `refits.csv`. Same
resume and skip rules as step 1. Expected: about 25 CPU-hours (range 10 to 60), so 1 to 4 hours
wall at 16 jobs. Poll as in step 1. If the run passes 100 CPU-hours (wall hours x JOBS), stop it
(`kill $(cat /tmp/fix3-refit.pid)`) and report.

Stop-and-report conditions are those of step 1, read from the `refits` entry of each
`capture.json` and from `/tmp/fix3-refit-refits-*.log`: a `CRASH`, `failed_keys > 0`, or a study
with no `refits.csv`. Replay mismatches are not a stop. The driver now exits 1 only on a crash
or a failed key.

## Step 2, split (added 2026-11-14 after the projection stop)

The projection read 132 CPU-hours (the 4x worst case is 528), over the 80 limit. Fix-3 accepts
the cost and splits step 2 into two batches on the same commit `3c7d6474`, with the same scope
outputs and cache. Run batch A, then batch B. The refits stage skips a study whose
`refits.csv` exists, so a relaunch resumes.

```bash
LARGE="missingness-tilt-inference option-outcome-by-arm longitudinal-repeated-crossfit refuter-calibration-point weighted-ltmle canonical-ltmle-competing longitudinal-incremental-dropout option-markov-order ctmle-derivative sequential-baselines weighted-ltmle-crossfit vector-mtp canonical-ltmle-survival"
SMALL=$(python3 -c "import sys; l=set(sys.argv[1].split()); print(' '.join(s for s in open('/tmp/fix3-refit-targets.txt').read().split() if s not in l))" "$LARGE")
# batch A: every study but the twelve largest and missingness-tilt-inference (step 4 redoes it) (projected about 46 CPU-hours)
nohup .venv/bin/python -u -m tests.studies.evidence.asymmetric_refit refits $SMALL --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-refits-A1.log 2>&1 &
echo $! > /tmp/fix3-refit.pid
# batch B, after A exits: the twelve largest (missingness-tilt-inference is skipped: see below) (projected about 86 CPU-hours)
nohup .venv/bin/python -u -m tests.studies.evidence.asymmetric_refit refits ${LARGE#missingness-tilt-inference } --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-refits-B1.log 2>&1 &
echo $! > /tmp/fix3-refit.pid
```

If `/tmp/fix3-refit-targets.txt` is gone, rerun step 0 to rebuild it. Cost limits replace the
80-hour rule: stop batch A if it passes 200 CPU-hours (wall hours x JOBS), and batch B if it
passes 350; report either. After batch A, send a short report (wall time, CPU-hours, the step 1
style check on its `refits` entries) and go straight on to batch B without waiting. If another
Fix study needs the machine, finish the study in progress, stop, and report; the run resumes.
Then do step 3 over all studies.

## Step 3: the screen and the test

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_audit --jobs $JOBS > /tmp/fix3-refit-screen.log 2>&1; echo "exit $?"
.venv/bin/python -m pytest -q -p no:cacheprovider -n 4 tests/unit/test_asymmetric_audit.py > /tmp/fix3-refit-test.log 2>&1; tail -n 15 /tmp/fix3-refit-test.log
```

The screen rewrite took 39 minutes wall (2.2 CPU-hours) at 4 jobs here, so about 10 to 15 minutes at 16 jobs; the refit records add a few minutes of judging. Then count the dispositions:

```bash
.venv/bin/python - <<'EOF'
import pandas as pd
s = pd.read_csv("tests/canonical/asymmetric-audit-screen.csv", keep_default_na=False)
print(s["disposition"].value_counts().to_string())
print(s.loc[s["disposition"].isin(["refits", "moved"]), ["study", "disposition", "scope", "remaining_groups", "bound_flips", "reason"]].to_string())
EOF
```

Then list the replay judgments (a study whose `scope` reads `mismatch:<k>` has records the
replay rule did not accept, and reads `refits`):

```bash
.venv/bin/python - <<'EOF'
import warnings; warnings.simplefilter("ignore")
from tests.studies.evidence import asymmetric_audit as m, asymmetric_refit as r, interval_audit
s = m.read_screen()
print(s.loc[s["replay_shifts"] > 0, ["study", "disposition", "replay_shifts"]].to_string())
for slug in s.loc[s["scope"].str.startswith("mismatch:"), "study"]:
    groups = {g.key: g for g in m._load(interval_audit.record_for(slug)).groups}
    for name in (r.SCOPE_FILE, r.REFITS_FILE):
        records = r.read_records(slug, name)
        if records is not None:
            print(slug, name, m.replay_shifts(records, groups)[1][:10])
EOF
```

`test_no_study_awaits_its_refits` passes only when no study reads `refits`. A failing test or a
`moved` study is a result, not a run failure: commit and report it as is.

## Commit and push

```bash
git add tests/canonical/asymmetric-refit tests/canonical/asymmetric-audit-screen.csv
git status -s                             # nothing else may be modified or untracked
git commit -m "Record the PR 3 refit audit (scope and R_a refits)"
```

with these trailers (plus the Claude-Session trailer your harness gives):

```
Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
```

Then rebase onto the branch and push it (never force):

```bash
git fetch origin claude/fix3-pr3
git rebase origin/claude/fix3-pr3         # only the files above; a conflict there: STOP and report
git push origin HEAD:claude/fix3-pr3
git push origin --delete fix3-refit-audit # the run branch is no longer needed
```

If `git push` fails server-side ("commit_refs"), push the same files with the GitHub
`push_files` tool to `claude/fix3-pr3`. Do not open a PR. Never commit the cache or the logs.

## Step 4 (revised 2026-11-14): three studies on a later commit

Do this only after step 3's commit is pushed. Main registered `hazard-mtp` and
`mtp-policy-variance` after `a4a8a15c`, and `f3d75ef8` changes the interval the missingness tilt
forms off gamma = 0, which `missingness-tilt-inference` measures (its step 1 scope output is
stale, so it is redone with `--force`). Run the scope and refit stages for those three studies
only, on `f3d75ef8` (the PR 3 branch with main merged), into the same output directory:

```bash
cd ~/cleverly-tmle
git fetch origin claude/fix3-pr3
git checkout --detach f3d75ef8
S3="hazard-mtp mtp-policy-variance missingness-tilt-inference"
rm -rf "$CACHE/missingness-tilt-inference"   # its checkpoints hold values from the old code
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit scope $S3 --force --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-scope-new.log 2>&1
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit refits $S3 --force --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-refits-new.log 2>&1
```

The cache checkpoints hold fitted values per study and stage, so the line above deletes the
stale ones of `missingness-tilt-inference`; keep every other study's cache. A replay mismatch is
expected for `missingness-tilt-inference` (its committed off-zero intervals
are identity-scale) and is judged by the screen. The stop conditions are those of steps 1 and 2.
Commit the three studies' output folders on a branch `fix3-refit-audit-2` from `f3d75ef8`, push
it, and report their `capture.json` scope and refits entries and the CPU time. Do not edit the
screen.

## Step 5: settle the moved studies (added 2026-11-14)

The screen lists 22 studies `moved`, but only because a verdict *may* move inside the R_a bound,
which is conservative. This step settles each one exactly: the new `settle` stage refits *every*
replicate of each group the study's `bound_flips` names, and the screen then judges those
verdicts on the refitted intervals instead of the bound. It also redoes the scope and refit
stages of the four studies that read `refits` with `missing:<k>` (a driver bug, fixed in this
commit, skipped the primary loop of studies whose keys fit two scenarios on one draw). Same
machine, cache and environment as before; keep `~/fix3-refit-cache`.

```bash
cd ~/cleverly-tmle
git status -s                             # must be empty (step 3's results are committed)
git fetch origin claude/fix3-pr3
git merge-base --is-ancestor fix3-refit-audit 80af177dc131c5f3757cb7aeaba09ce70b95621b && echo ancestor-ok   # must print ancestor-ok
git checkout -B fix3-refit-audit 80af177dc131c5f3757cb7aeaba09ce70b95621b
git push -u origin fix3-refit-audit       # the run guard needs HEAD == its pushed upstream; never force
git rev-parse HEAD @{u}                   # both 80af177dc131c5f3757cb7aeaba09ce70b95621b
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JOBS=$(nproc --all) CACHE=$HOME/fix3-refit-cache
```

If `git status -s` shows anything, or the ancestor check prints nothing while a local
`fix3-refit-audit` exists (step 4 left you on a detached HEAD or on `fix3-refit-audit-2`; that is
fine, the check reads the branch): STOP and report. If the local branch no longer exists, skip
the check.

**5a: the four `missing:<k>` studies (projected under 1.5 CPU-hours).** `--force` rewrites their
scope and refit records; the property keys come back from `$CACHE`, so only the primary keys are
new.

```bash
S4="cde-tmle learned-rule-intermediate point-treatment-survival point-treatment-survival-policies"
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit scope $S4 --force --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-scope-s4.log 2>&1
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit project $S4 > /tmp/fix3-refit-project-s4.log 2>&1; tail -n 1 /tmp/fix3-refit-project-s4.log
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit refits $S4 --force --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-refits-s4.log 2>&1
```

The stop conditions are those of steps 1 and 2. If the projection line exceeds 5 CPU-hours: STOP
and report it.

**5b: the projection (seconds to minutes; fits nothing).**

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit targets --settle > /tmp/fix3-settle-targets.txt
wc -l /tmp/fix3-settle-targets.txt        # must print 22
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit project --settle > /tmp/fix3-settle-project.log 2>&1; tail -n 1 /tmp/fix3-settle-project.log
```

The last line should read about 463 CPU-hours (from the refits stage's seconds per key). Any other
target count, or a projection above 600: STOP and report the log.

**5c: settle, in two batches.** The settle stage skips a study whose `settle.csv` exists and its
checkpoints sit in `$CACHE/<study>/settle`, so a relaunch (same command, a new log name) resumes.

```bash
LARGE="canonical-ltmle-survival canonical-ltmle-survival-crossfit longitudinal-sdr sequential-baselines canonical-stratified-drtmle"
SMALL=$(python3 -c "import sys; l=set(sys.argv[1].split()); print(' '.join(s for s in open('/tmp/fix3-settle-targets.txt').read().split() if s not in l))" "$LARGE")
# batch A: the 17 cheaper studies (projected about 109 CPU-hours, about 7 hours wall at 16 jobs)
nohup .venv/bin/python -u -m tests.studies.evidence.asymmetric_refit settle $SMALL --jobs $JOBS --cache $CACHE > /tmp/fix3-settle-A1.log 2>&1 &
echo $! > /tmp/fix3-refit.pid
# batch B, after A exits: the five expensive studies (projected about 355 CPU-hours, about 22 hours wall)
nohup .venv/bin/python -u -m tests.studies.evidence.asymmetric_refit settle $LARGE --jobs $JOBS --cache $CACHE > /tmp/fix3-settle-B1.log 2>&1 &
echo $! > /tmp/fix3-refit.pid
```

Cost limits: stop batch A (`kill $(cat /tmp/fix3-refit.pid)`) if it passes 270 CPU-hours (wall
hours x JOBS), and batch B if it passes 890; report either. After batch A, send a short report
(wall time, CPU-hours, the check below on its studies) and go straight on to batch B without
waiting. **Pause rule:** if another Fix study needs the machine, let the study in progress finish
(its JSON line appears in the log), then stop the run and report; it resumes from the next study.

Stop-and-report conditions, read from the `settle` entry of each `capture.json` and from
`/tmp/fix3-settle-*.log`: a `CRASH`, `failed_keys > 0`, or a target study with no `settle.csv`.
Replay mismatches are not a stop; the screen judges them.

```bash
.venv/bin/python - <<'EOF'
import json, pathlib
root = pathlib.Path("tests/canonical/asymmetric-refit")
for slug in pathlib.Path("/tmp/fix3-settle-targets.txt").read_text().split():
    path = root / slug / "capture.json"
    s = json.loads(path.read_text()).get("settle") if path.exists() else None
    if s is None:
        print(f"{slug}: no settle entry"); continue
    flag = "FAILED" if s["failed_keys"] or not s["rows"] else "ok"
    print(f"{flag} {slug}: keys {s['keys_fitted']} rows {s['rows']} mismatch {s['replay_mismatch']} "
          f"cpu-h {s['seconds_fit'] * s['jobs'] / 3600:.1f}")
EOF
grep -c CRASH /tmp/fix3-settle-*.log
```

**5d: the screen, the test and the commit.** Recompute only the 26 studies' rows; every other row
must stay byte-identical.

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_audit $(cat /tmp/fix3-settle-targets.txt) $S4 --jobs $JOBS > /tmp/fix3-settle-screen.log 2>&1; echo "exit $?"
git diff --numstat tests/canonical/asymmetric-audit-screen.csv   # at most 26 changed lines
.venv/bin/python -m pytest -q -p no:cacheprovider -n 4 tests/unit/test_asymmetric_audit.py > /tmp/fix3-settle-test.log 2>&1; tail -n 15 /tmp/fix3-settle-test.log
.venv/bin/python - <<'EOF'
import pandas as pd
s = pd.read_csv("tests/canonical/asymmetric-audit-screen.csv", keep_default_na=False)
print(s["disposition"].value_counts().to_string())
print(s.loc[s["disposition"].isin(["refits", "moved"]), ["study", "disposition", "scope", "bound_flips", "reason"]].to_string())
EOF
git add tests/canonical/asymmetric-refit/*/settle.csv tests/canonical/asymmetric-refit/*/capture.json tests/canonical/asymmetric-refit/*/scope.csv tests/canonical/asymmetric-refit/*/refits.csv tests/canonical/asymmetric-audit-screen.csv
git status -s                             # nothing else may be modified or untracked
git commit -m "Settle the PR 3 moved studies by a full refit of their flagged groups"
git push origin fix3-refit-audit          # a fast-forward; never force
```

Only the four 5a studies change `scope.csv` and `refits.csv`. Use the trailers of the earlier
commit. A study still `moved` with a `@settled` flip, or a failing
`test_no_study_awaits_its_refits`, is a result, not a run failure: commit and report it as is. A
5a study that now reads `moved` is reported, not settled in this run.

Report: the commit SHA; wall time and CPU-hours of 5a and of each batch; 5b's projection line;
the check table above; the disposition counts and the `refits`/`moved` table, verbatim; the last
15 lines of the test log. Do not interpret the results.

## Step 6: mtp-policy-variance's four policy groups (added 2026-11-14; after step 5 is committed)

A driver gap left four `*_policy` groups of `mtp-policy-variance` without refit rows (fixed in
`c8a25eaa`). Projected 0.3 CPU-hours with the cache (80 new keys; the other 340 come back from
`$CACHE`). Run it after step 5d is pushed, or during a pause between batches if the machine is
idle, on the newest `claude/fix3-pr3` commit that contains `c8a25eaa`:

```bash
cd ~/cleverly-tmle
git fetch origin claude/fix3-pr3
git checkout --detach origin/claude/fix3-pr3
git merge-base --is-ancestor c8a25eaa HEAD && echo ok   # must print ok
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit refits mtp-policy-variance --force --jobs $JOBS --cache $CACHE > /tmp/fix3-refit-mpv.log 2>&1; echo "exit $?"
```

Do not regenerate the screen. Commit only
`tests/canonical/asymmetric-refit/mtp-policy-variance/{refits.csv,capture.json}` on a branch
`fix3-refit-audit-3` from that HEAD, push it, and report its `refits` capture entry. Stop
conditions as in step 2; `unselected_groups` in capture.json must be empty.

## Report

To the Fix-3 thread via the coordinator:

- the result commit SHA, wall time and CPU-hours of each step (from `time` or wall x JOBS);
- step 0's count; step 2's projection line;
- totals over all studies, summed from the `capture.json` files: keys fitted, rows,
  `replay_mismatch`, `replay_absent`, `failed_keys` for each stage, and the list of studies whose
  primary loop was not captured;
- the scale counts over all `scope.csv` rows (`mover`, `skew_t`, `range_logit`, `identity`,
  `log`, `own`, `failed`, any `+` combination), from
  `pandas.concat(...)["scale"].value_counts()`;
- the disposition counts and the `refits`/`moved` table printed in step 3, verbatim, and the
  replay judgments printed after it (the `replay_shifts` table and any unresolved records);
- the last 15 lines of the test log.

Do not interpret the results.

## Smoke (done by the implementer, not part of this run)

On the working tree that became `ce4d16c6`, 4 cores, BLAS threads 1, output to a scratch directory:

| study | scope wall | scope keys | R_a wall | R_a CPU | R_a keys | replay |
| --- | --- | --- | --- | --- | --- | --- |
| `canonical-stratified-msm-identity` | 12 s | 2 | 13 s | 24 s | 40 | all ok |
| `canonical-tmle` | 10 s | 12 | 156 s | 580 s | 200 | all ok |
| `canonical-stratified-tmle` | 13 s | 8 | 86 s | 300 s | 100 | all ok |

All three read `neutral` from their records (no verdict moves at any corner of the R_a bound).
Scope wall time is mostly imports and the key capture (1 to 2 s), so the scope stage costs about
10 to 60 s per study on parametric studies. The R_a stage cost 0.07 to 0.16 CPU-hours per cheap
study; flexible-learner, C-TMLE and longitudinal studies cost more per key.
