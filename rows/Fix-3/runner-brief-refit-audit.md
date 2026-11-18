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

## Step 7: main's new studies, then four regenerations (added 2026-11-18)

Same machine, environment and cache (`~/fix3-refit-cache`) as before. Main merged ten studies
into the screen. Seven of them read `refits` (absent) and need the scope and refit stages.
`score-assessment` needs no run: its step 5 `settle.csv` already holds every replicate, and
the screen now settles a power cell on its rejections against 0 (it reads `neutral` at
1ca46cc3589df9d64ee3f9bb0d7293a9b212d700). Then four studies that moved are regenerated in full, as approved. Every stage
commits and pushes its own results, so the tree is clean and `HEAD` equals its pushed upstream
before each run.

```bash
cd ~/cleverly-tmle
git status -s                             # must be empty
git fetch origin claude/fix3-pr3 fix3-refit-audit
git merge-base --is-ancestor origin/fix3-refit-audit 1ca46cc3589df9d64ee3f9bb0d7293a9b212d700 && echo ancestor-ok   # must print ancestor-ok
git checkout -B fix3-refit-audit 1ca46cc3589df9d64ee3f9bb0d7293a9b212d700
git push -u origin fix3-refit-audit       # a fast-forward; never force
git rev-parse HEAD @{u}                   # both 1ca46cc3589df9d64ee3f9bb0d7293a9b212d700
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JOBS=$(nproc --all) CACHE=$HOME/fix3-refit-cache
```

If `git status -s` shows anything, the ancestor check prints nothing, or the push is refused:
STOP and report. Each commit below uses the trailers of the earlier commits and is pushed with
`git push origin fix3-refit-audit` (a fast-forward; never force). Do not open a PR.

**7a: scope, projection and refits for the seven new studies (projected under 1 CPU-hour).**

```bash
S7="continuous-survival-functionals hazard-multinode hazard-time-varying hazard-time-varying-multinode known-mechanism-sample-weights known-score-att learned-rule-optimal-compositions"
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit scope $S7 --jobs $JOBS --cache $CACHE > /tmp/fix3-7a-scope.log 2>&1; echo "exit $?"
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit project $S7 > /tmp/fix3-7a-project.log 2>&1; tail -n 1 /tmp/fix3-7a-project.log
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit refits $S7 --jobs $JOBS --cache $CACHE > /tmp/fix3-7a-refits.log 2>&1; echo "exit $?"
```

The implementer's projection, from each study's committed run time per key: scope 79 keys,
about 0.03 CPU-hours; R_a at most 1,580 keys, about 0.6 CPU-hours (if every group remained).
**Stop limit for 7a: 5 CPU-hours** (wall hours x JOBS) over both fitting commands. Do not start
the refits if the projection line exceeds 5. The stop conditions are those of steps 1 and 2, and
`unselected_groups` must be absent from every `capture.json`.

**7b: the screen for those eight studies.**

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_audit $S7 score-assessment --jobs $JOBS > /tmp/fix3-7b-screen.log 2>&1; echo "exit $?"
git diff --numstat tests/canonical/asymmetric-audit-screen.csv     # at most 8 changed lines
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit targets --settle
```

`targets --settle` lists only the studies that still need settling. It leaves out the four
studies regenerated in 7d and every study a full refit already moved. If it prints nothing,
skip 7c.

**7c (only if 7b listed studies): settle them, with a cost cap of 20 CPU-hours.**

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit project --settle > /tmp/fix3-7c-project.log 2>&1; tail -n 1 /tmp/fix3-7c-project.log
nohup .venv/bin/python -u -m tests.studies.evidence.asymmetric_refit settle --jobs $JOBS --cache $CACHE > /tmp/fix3-7c-settle-1.log 2>&1 &
echo $! > /tmp/fix3-refit.pid
```

If the projection line exceeds 10 CPU-hours, do not start the settle run: STOP and report the
projection log. Stop the run if it passes 20 CPU-hours, and report. When it exits, rerun the 7b
screen command for the settled studies only.

Then commit 7a to 7c:

```bash
git add tests/canonical/asymmetric-refit tests/canonical/asymmetric-audit-screen.csv
git status -s                             # nothing else may be modified or untracked
git commit -m "Refit main's new studies for the PR 3 audit"
git push origin fix3-refit-audit
```

**7d: regenerate four studies, cheapest first.** Each run writes into a new, empty scratch
`--output` outside the repository, and each is committed and pushed before the next starts.

| order | study | form | projected | stop at |
| --- | --- | --- | --- | --- |
| 1 | `refuter-calibration-band` | declared run, no comparator | 0.3 CPU-h | 1 CPU-h |
| 2 | `cde-tmle` | full run, with its R comparator (container `cleverly-tmle-cde:2.1.1`) | 2.7 CPU-h | 6 CPU-h |
| 3 | `weighted-ltmle` | full run, its committed R rows reused (`--skip-reference`) | 42 CPU-h | 85 CPU-h |
| 4 | `ctmle-derivative` | full run, with its R comparator (container `cleverly-ctmle-reference:18de559`) | 171 CPU-h | 340 CPU-h |

```bash
mkdir -p /tmp/fix3-7d
# 1. A declared run: it takes only --output, --jobs and --fresh, refuses to start unless the tree
#    is clean, HEAD equals its upstream and the thread variables are 1, and copies its record
#    into tests/canonical/refuter_calibration_band/ itself when it ends.
.venv/bin/python -u -m tests.canonical.refuter_calibration_band.regenerate --output /tmp/fix3-7d/band-1 --jobs $JOBS > /tmp/fix3-7d/band-1.log 2>&1; echo "exit $?"
# 2 to 4. The shared driver, into scratch; it copies nothing into the tree (see "Copy" below).
nohup .venv/bin/python -u -m tests.canonical.tmle_cde.regenerate --output /tmp/fix3-7d/cde-1 --jobs $JOBS > /tmp/fix3-7d/cde-1.log 2>&1 &
nohup .venv/bin/python -u -m tests.canonical.weighted_ltmle.regenerate --skip-reference --output /tmp/fix3-7d/wltmle-1 --jobs $JOBS > /tmp/fix3-7d/wltmle-1.log 2>&1 &
nohup .venv/bin/python -u -m tests.canonical.ctmle_derivative.regenerate --output /tmp/fix3-7d/ctmle-1 --jobs $JOBS > /tmp/fix3-7d/ctmle-1.log 2>&1 &
```

Start each line only after the one before it has exited and been committed, saving its pid with
`echo $! > /tmp/fix3-7d.pid`, and poll it. The shared driver has no guard of its own, but its
manifest records `git status`, so a run started on a dirty tree records an unclean worktree:
check `git status -s` is empty and `git rev-parse HEAD @{u}` agree before each start. The first
run of a comparator builds its container if the image is missing, which needs `docker info` to
work in the VM; if it does not, STOP and report.

Do not pass `--fresh`, `--replicates` or `--skip-properties`. Do not pass `--skip-reference` to
`cde-tmle` or `ctmle-derivative`: the driver refuses it for both, because each writes a
study-specific extra artifact (and `cde-tmle` reads its comparator's result file in a hook).
`weighted-ltmle` may reuse its R rows. It writes no extra artifact, and its committed run has no
failures file. The two R files that changed since its run are declared result-neutral, with
byte-for-byte witnesses, in `tests/canonical/provenance-revisions.md`. Its paired gate compares
the R rows' own estimates and coverage, which the package's interval does not touch.

A gated study whose verdict fails exits non-zero after writing its record. That is a result:
commit it and go on. A run that crashes before it writes `manifest.json` into its `--output` is
not: relaunch with a new empty `--output` (`-2`, `-3`, ...) and a new log name; its scratch and
checkpoints resume. **Pause rule:** if another Fix study needs the machine, let the run in
progress finish and commit it, then stop and report; the next run starts from the table.

Copy, for runs 2 to 4 (run 1 copies itself):

```bash
out=/tmp/fix3-7d/cde-1; dir=tests/canonical/tmle_cde     # wltmle-1 weighted_ltmle; ctmle-1 ctmle_derivative
ls $out                                                  # the study's artifacts and manifest.json only
for f in failures.csv failure-accounting.csv property-failures.csv property-failure-accounting.csv property-failure-witnesses.parquet; do
  [ -e $out/$f ] || rm -f $dir/$f                        # an old failure file must not outlive this run
done
cp $out/* $dir/
```

If an `--output` holds anything other than the study's artifacts and `manifest.json`, STOP and
report its listing before copying. Commit each run:

```bash
git add tests/canonical/<dir>
git status -s                             # only that study directory
git commit -m "Regenerate <study> under the PR 3 intervals"
git push origin fix3-refit-audit
```

**7e: the screen and the report.**

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_audit refuter-calibration-band cde-tmle weighted-ltmle ctmle-derivative --jobs $JOBS > /tmp/fix3-7e-screen.log 2>&1; echo "exit $?"
.venv/bin/python -m pytest -q -p no:cacheprovider -n 4 tests/unit/test_asymmetric_audit.py > /tmp/fix3-7e-test.log 2>&1; tail -n 15 /tmp/fix3-7e-test.log
git add tests/canonical/asymmetric-audit-screen.csv
git commit -m "Screen the four regenerated PR 3 studies"
git push origin fix3-refit-audit
```

Report to the Fix-3 thread through the coordinator:

- each commit SHA; wall time and CPU-hours of 7a, 7c (if run) and each 7d run; the 7a and 7c
  projection lines;
- the exit code and the last 20 lines of each 7d log;
- for each regenerated study, the rows whose `passed` or `property_passed` changed in
  `properties.csv`, and whose `passed` changed in `performance-tests.csv` and
  `equivalence.csv`, printed with

  ```bash
  for d in refuter_calibration_band tmle_cde weighted_ltmle ctmle_derivative; do
    for f in properties.csv performance-tests.csv equivalence.csv; do
      [ -e tests/canonical/$d/$f ] || continue
      echo "== $d/$f"
      .venv/bin/python - "$d" "$f" 1ca46cc3589df9d64ee3f9bb0d7293a9b212d700 <<'EOF'
  import io, subprocess, sys
  import pandas as pd
  d, f, base = sys.argv[1:4]
  path = f"tests/canonical/{d}/{f}"
  old = pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"{base}:{path}"], capture_output=True, text=True, check=True).stdout))
  new = pd.read_csv(path)
  keys = [c for c in ("property", "cell", "role", "scenario", "estimand", "implementation") if c in new.columns]
  cols = [c for c in ("passed", "property_passed") if c in new.columns]
  joined = old[keys + cols].merge(new[keys + cols], on=keys, how="outer", suffixes=("_old", "_new"))
  changed = joined.loc[[any(str(r[f"{c}_old"]) != str(r[f"{c}_new"]) for c in cols) for _, r in joined.iterrows()]]
  print(changed.to_string(index=False) if len(changed) else "no change")
  EOF
    done
  done
  ```

- the screen's disposition counts and its `refits`/`moved` table, printed as in step 3;
- the last 15 lines of the test log.

Do not interpret the results.

## Step 8: sensitivity-bound studies (added 2026-11-18; after step 7 is committed)

Four studies whose rows are sensitivity-bound ends need the scope, R_a and (only if flagged)
settle stages again: `ovb-limit-coverage`, `omitted-variable-bound-se`,
`marginal-bound-limit-coverage` and `omitted-variable-bound-plugin-se`. Their committed refit
records were written at `1ef658e7`, before the bounds read the shipped interval rule. They match
every row `own`, because the recorder did not see `bound_limits`. 2aa594a1526161ac74d8384811c8d2f4739b0146 adds that hook,
which logs each bound read at the row alpha 0.05. It also makes the two omitted-variable
harnesses report each end's own standard error. Replicate 0 reproduces the committed rows to
about 1e-16. The plan is `rows/Fix-3/sensitivity-studies-plan.md`.

**Use a fresh cache.** The checkpoints do not record the code that wrote them, and these
studies' old checkpoints in `~/fix3-refit-cache` were written before the hook.

```bash
cd ~/cleverly-tmle
git status -s                             # must be empty
git fetch origin claude/fix3-pr3 fix3-refit-audit
git merge-base --is-ancestor 2070185c0fec5a5768629555e2944bd88675951d origin/claude/fix3-pr3 && echo on-branch   # must print on-branch
git checkout fix3-refit-audit && git merge --ff-only origin/fix3-refit-audit   # step 7's pushed results
git merge --no-edit 2070185c0fec5a5768629555e2944bd88675951d   # the hook, plus the screen's recorder gate (see below)
git merge-base --is-ancestor 2070185c0fec5a5768629555e2944bd88675951d HEAD && echo merged-ok        # must print merged-ok
git push origin fix3-refit-audit          # never force
git status -s                             # must be empty
git rev-parse HEAD @{u}                   # the two must be equal
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JOBS=$(nproc --all) CACHE8=$HOME/fix3-refit-cache-sens
test ! -e $CACHE8 && mkdir -p $CACHE8 && echo fresh   # must print fresh
S8="ovb-limit-coverage omitted-variable-bound-se marginal-bound-limit-coverage omitted-variable-bound-plugin-se"
```

Run this only after step 7's results are committed and pushed to `fix3-refit-audit`.

`2070185c` (revised 2026-11-18, after the audit review) also gates the screen: it reads these four
studies' refit records only when the new recorder wrote them (`capture.json` records
`"recorder": 2`), so until 8a and 8b land they read `refits` with `recorder:scope+refits`. It
also changes the screen file. If the merge conflicts in `tests/canonical/asymmetric-audit-screen.csv`
and nowhere else, keep the run branch's file (`git checkout --ours
tests/canonical/asymmetric-audit-screen.csv && git add tests/canonical/asymmetric-audit-screen.csv
&& git commit --no-edit`); 8b recomputes the rows the merge would have changed. If the
merge of `2070185c` conflicts anywhere else, a check above prints nothing, or the push is refused:
STOP and report (run `git merge --abort` first after a conflict).

**8a: scope (projected 0.1 CPU-hours, about 64 keys).**

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit scope $S8 --force --jobs $JOBS --cache $CACHE8 > /tmp/fix3-8a-scope.log 2>&1; echo "exit $?"
.venv/bin/python - <<'EOF'
import pandas as pd
for s in "ovb-limit-coverage omitted-variable-bound-se marginal-bound-limit-coverage omitted-variable-bound-plugin-se".split():
    f = pd.read_csv(f"tests/canonical/asymmetric-refit/{s}/scope.csv", keep_default_na=False)
    print(s, f["scale"].value_counts().to_dict(), f["replay"].value_counts().to_dict())
EOF
```

The implementer's smoke expects these scales:
- `ovb-limit-coverage`: `mover` on the `ate`, CDE and contrast rows of O1, O2, O3 and O5;
  `range_logit` on `ey1`, `coin` and `plus1`; `identity` on O4.
- `omitted-variable-bound-se`: `skew_t` on every row.
- `marginal-bound-limit-coverage`: SH1 `skew_t`, SH2 `mover`.
- `omitted-variable-bound-plugin-se`: `mover`, or `skew_t` under a linear outcome model.

Every replay must be `ok`. STOP and report if the exit code is not 0, or if any study's
scales are still all `own`. Also STOP and report if any record reads `mismatch` or `failed`, or if
`unselected_groups` appears in a `capture.json`, or if a `scope` entry there does not read
`"recorder": 2`.

**8b: screen, projection and R_a refits (projected 2.3 CPU-hours; stop limit 5 CPU-hours over
the refits).**

```bash
.venv/bin/python -u -m tests.studies.evidence.asymmetric_audit $S8 --jobs $JOBS > /tmp/fix3-8b-screen-1.log 2>&1; echo "exit $?"
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit project $S8 > /tmp/fix3-8b-project.log 2>&1; cat /tmp/fix3-8b-project.log
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit refits $S8 --force --jobs $JOBS --cache $CACHE8 > /tmp/fix3-8b-refits.log 2>&1; echo "exit $?"
.venv/bin/python -u -m tests.studies.evidence.asymmetric_audit $S8 score-assessment --jobs $JOBS > /tmp/fix3-8b-screen-2.log 2>&1; echo "exit $?"
git diff --numstat tests/canonical/asymmetric-audit-screen.csv     # at most 5 changed lines
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit targets --settle | grep -E "ovb-limit|omitted-variable|marginal-bound" || echo "no settle"
```

The implementer's projection, from each `capture.json`'s scope seconds per key, is about
0.04 CPU-hours for `ovb-limit-coverage` (160 keys) and 0.03 for `omitted-variable-bound-se`
(40 keys). `marginal-bound-limit-coverage` needs about 1.8 (80 keys at about 82 s, nearly all of
it SH1), and `omitted-variable-bound-plugin-se` at most 0.43 (960 keys or fewer). Do not start the
refits if the project log's last line exceeds 5. Stop the refits if they pass 5 CPU-hours, and
report.

If the last command prints `no settle`, skip 8c.

**8c (only if 8b listed any of the four): settle, with a cap per study.**

First check whether marginal-bound-limit-coverage's settle reaches SH1:

```bash
.venv/bin/python - <<'EOF'
from tests.studies.evidence.asymmetric_refit import settle_groups
print(sorted(settle_groups("marginal-bound-limit-coverage")))
EOF
.venv/bin/python -u -m tests.studies.evidence.asymmetric_refit project --settle <listed studies> > /tmp/fix3-8c-project.log 2>&1; cat /tmp/fix3-8c-project.log
```

**If any printed marginal group starts with `SH1` (a primary `SH1/...` group or a property cell
`.../SH1_...`), do not settle `marginal-bound-limit-coverage`: STOP and ask, via the
coordinator.** An SH1 settle refits every replicate of the SH1 keys: 8,800 keys at about 160 CPU-s
each, about 390 CPU-hours, close to the cost of regenerating the study. The user decides whether to
settle or rerun. Settle the other listed studies meanwhile.

Caps, from the per-key cost of the refits stage (project `--settle` charges the SH1/SH2 average
to SH2 keys, so its SH2 line overstates):

| study | worst-case settle | stop at |
| --- | --- | --- |
| `ovb-limit-coverage` | 22,400 keys, 5.0 CPU-h | 8 CPU-h |
| `omitted-variable-bound-se` | 20,000 keys, 15.6 CPU-h | 20 CPU-h |
| `marginal-bound-limit-coverage` (SH2 groups only) | 8,800 keys, about 5 CPU-h | 10 CPU-h |
| `omitted-variable-bound-plugin-se` | not projected | 10 CPU-h; STOP and report if its project line exceeds 10 |

```bash
nohup .venv/bin/python -u -m tests.studies.evidence.asymmetric_refit settle <listed studies, less an SH1 marginal> --jobs $JOBS --cache $CACHE8 > /tmp/fix3-8c-settle-1.log 2>&1 &
echo $! > /tmp/fix3-refit.pid
```

When it exits, rerun the 8b screen command for the settled studies only.

Then commit step 8:

```bash
git add tests/canonical/asymmetric-refit tests/canonical/asymmetric-audit-screen.csv
git status -s                             # nothing else may be modified or untracked
git commit -m "Refit the sensitivity-bound studies for the PR 3 audit"
git push origin fix3-refit-audit
.venv/bin/python -m pytest -q -n auto --dist loadgroup tests/unit/test_asymmetric_audit.py > /tmp/fix3-8-test.log 2>&1; tail -n 15 /tmp/fix3-8-test.log
```

Add these to the report:
- the 8a scale and replay table;
- the 8b project log;
- each `capture.json` entry for `scope`, `refits` and `settle`;
- the four screen rows (`grep -E "^(ovb-limit|omitted-variable|marginal-bound)" tests/canonical/asymmetric-audit-screen.csv`);
- the settle groups printed in 8c;
- the last 15 lines of the test log.

Do not interpret the results.

## Step 9: regenerate hazard-time-varying-multinode (added 2026-11-18; after step 8 is pushed)

Its settle would cost about 175 CPU-hours; a full declared regeneration costs about 5 (its
committed run took 4,288 s wall on 4 cores). Delete its partial settle checkpoints first.

```bash
cd ~/cleverly-tmle
git status -s                                   # must be empty
rm -rf "$HOME/fix3-refit-cache/hazard-time-varying-multinode/settle"
git fetch origin claude/fix3-pr3
git checkout fix3-refit-audit
git merge --no-edit origin/claude/fix3-pr3      # a conflict only in tests/canonical/asymmetric-audit-screen.csv: keep origin/claude/fix3-pr3's side; any other conflict: STOP
git push origin fix3-refit-audit                # HEAD must equal its upstream for the declared run
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
OUT=/tmp/fix3-htvm-out-1                        # new and empty; -2, -3 on a relaunch
nohup .venv/bin/python -u -m tests.canonical.hazard_time_varying_multinode.regenerate --output $OUT --jobs $(nproc --all) > /tmp/fix3-htvm-1.log 2>&1 &
```

A declared run accepts only `--output`, `--jobs` and `--fresh`; do not pass `--fresh`. Stop at
15 CPU-hours (wall hours x jobs) and report. On exit 0 the run copies its record into
`tests/canonical/hazard_time_varying_multinode/`; commit every file it wrote there (and nothing
else) as "Regenerate hazard-time-varying-multinode under the PR 3 intervals", push
`fix3-refit-audit`, and report the commit, wall time, and the `passed`/`property_passed` diff of
`properties.csv` and `performance-tests.csv` against the previous commit. A red cell is a result
to report, not a reason to rerun.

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
