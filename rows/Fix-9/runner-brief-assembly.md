# PRIORITY: fix study

## Runner brief: mtp-density-tails declared run, assembly (cloud or local)

Row Fix-9, study `mtp-density-tails`. This brief is mechanical: follow it exactly and make no
design choice. It is the last step of the study's declared run: runner K3 of
`runner-brief-cloud-regenerations.md` (formerly local queue item Q10). It runs on a 4-core cloud
runner or on the local machine, once all eleven cloud parts of `runner-brief-declared.md` have
pushed. It needs no R and no Docker. It runs at the
**declaration commit `58538bfa`** (`58538bfa7ce7a5395afa2137aa447db1b707e81e`). It checks each part's reported commit, copies the parts'
checkpoints into the declared run's scratch, and runs `regenerate.py` once. That run reuses the
20,200 heavy keys and fits the density, DR, `ic_gap`, `cluster_warning` and primary cells itself,
about 3 CPU-h (about 1 h on 4 cores, under 1 h at 16 jobs). Then it commits the artifacts.

## What the runner must never do

- Change code, seeds, thresholds, cell lists or tests, or edit any file under `src/` or `tests/`.
  The only files the run writes are those `regenerate.py` copies into
  `tests/canonical/mtp_density_tails/`.
- Copy a part whose reported commit is not `58538bfa`, or whose checks below fail.
- Pass any flag to `regenerate.py` other than `--output` and `--jobs`, or pass `--fresh`.
- Edit, delete or filter a checkpoint file, or rerun the declared run after it has written its
  artifacts.
- Open a pull request, or push anywhere but `fix9/declared-assembly`.
- If anything fails or does not match, stop, keep everything, and report back. Do not improvise.

## Setup

1. Clone, check out the declaration commit on the assembly branch, and push that branch, so that
   `HEAD` equals its upstream as the declared run's guard requires:

   ```bash
   git clone https://github.com/esbraun/cleverly-tmle.git
   cd cleverly-tmle
   git fetch origin claude/project-thread-3rxpsh
   git checkout -B fix9/declared-assembly 58538bfa7ce7a5395afa2137aa447db1b707e81e
   git push -u origin fix9/declared-assembly
   ```

2. Install: `python -m venv .venv && .venv/bin/pip install -e '.[dev]'` (on Windows,
   `.venv\Scripts\pip`).
3. **Run guard**, before every launch:

   ```bash
   test "$(git rev-parse HEAD)" = "58538bfa7ce7a5395afa2137aa447db1b707e81e" && echo "HEAD ok"
   test "$(git rev-parse HEAD)" = "$(git rev-parse '@{u}')" && echo "upstream ok"
   test -z "$(git status -s)" && echo "clean ok"
   ```

4. Environment, in every shell that runs a step below:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export PYTHONPATH="$PWD" JOBS="$(nproc --all)"
   export WORK="$(cd .. && pwd)/fix9-assembly"; mkdir -p "$WORK/parts"
   ```

## Step 1: check each part

Read the eleven part reports in the project thread **"Fix MTP density-ratio tail weighting"**.
For each part the reported run-tree commit (`git rev-parse HEAD` of the run tree) must be
`58538bfa7ce7a5395afa2137aa447db1b707e81e`. A part reported at any other commit is not copied: stop and report.

| part | result branch | keys (`.pkl.gz` files) |
| --- | --- | --- |
| P1 | `fix9/declared-p1` | 3,200 |
| P2 | `fix9/declared-p2` | 3,200 |
| P3 | `fix9/declared-p3` | 3,200 |
| P4 | `fix9/declared-p4` | 3,200 |
| P5 | `fix9/declared-p5` | 1,600 |
| P6 | `fix9/declared-p6` | 1,600 |
| P7 | `fix9/declared-p7` | 1,000 |
| P8 | `fix9/declared-p8` | 800 |
| P9 | `fix9/declared-p9` | 800 |
| P10 | `fix9/declared-p10` | 800 |
| P11 | `fix9/declared-p11` | 800 |

For each part, with `P` and `B` set from the table (for example `P=P1 B=fix9/declared-p1 K=3200`):

```bash
git fetch origin "$B"
test "$(git rev-parse "origin/$B~1")" = "58538bfa7ce7a5395afa2137aa447db1b707e81e" && echo "parent ok"   # one commit on 58538bfa; with push_files batches, every commit's first parent chain must reach 58538bfa
git diff --name-only 58538bfa7ce7a5395afa2137aa447db1b707e81e "origin/$B" | grep -v "^fix9-declared/" | wc -l    # must print 0
git archive "origin/$B" "fix9-declared/$P" | tar -x -C "$WORK/parts"
find "$WORK/parts/fix9-declared/$P" -name '*.pkl.gz' | wc -l                  # must equal K
```

If a part's branch holds more than one commit (the `push_files` fallback), replace the first
check with `git merge-base --is-ancestor 58538bfa7ce7a5395afa2137aa447db1b707e81e "origin/$B" && echo "ancestor ok"` and confirm
from its report that every batch was pushed. Then check that no two parts hold the same file:

```bash
cd "$WORK/parts/fix9-declared" && find . -name '*.pkl.gz' -printf '%P\n' | sed 's|^[^/]*/||' | sort | uniq -d | wc -l; cd -
```

That must print 0, and the total `.pkl.gz` count over the eleven parts must be 20,200.

## Step 2: seed the declared run's scratch

The declared run keeps its checkpoints in a scratch directory keyed by the declaration, the code
and the Python versions. This snippet prints that directory without running anything, and
writes the resume-key stamp the driver itself writes, so that the driver accepts the copied
checkpoints as its own:

```bash
.venv/bin/python - <<'PY' > "$WORK/scratch.txt"
import dataclasses, json, sys
from pathlib import Path
sys.argv = ["regenerate"]
from tests.canonical import regenerate as driver
from tests.studies import canonical_mtp_density_tails as study
here = Path("tests/canonical/mtp_density_tails").resolve()
arguments = driver._arguments(study, here, None)
declared = dataclasses.replace(study.STUDY, replicates=arguments.replicates, n=arguments.n,
                               scenario_n=driver._declared_sizes(study.STUDY, arguments.n))
key = driver.run_key(declared, driver.reference_environment(study))
scratch = driver.runs_root() / declared.slug / driver.digest(key)[:12]
assert not (scratch / "checkpoints").exists(), f"{scratch} already holds checkpoints"
scratch.mkdir(parents=True, exist_ok=True)
(scratch / "_key.json").write_text(json.dumps(driver.canonical(key), sort_keys=True, indent=1) + "\n",
                                   encoding="utf-8", newline="\n")
print(scratch)
PY
export SCRATCH="$(cat "$WORK/scratch.txt")"; echo "$SCRATCH"
# copy rows/Fix-9/probes/assembly-rekey/rekey.py from the plans repo to "$WORK/rekey.py"
.venv/bin/python -I -c "import sys; sys.path.insert(0, '.'); sys.argv = ['rekey', '$WORK/parts/fix9-declared', '$SCRATCH']; exec(open('$WORK/rekey.py').read())"
find "$SCRATCH/checkpoints/cleverly/properties" -name '*.pkl.gz' | wc -l     # must print 20200 on a fresh scratch
```

**Correction (2026-11-20).** The first version of this step copied the part trees into
`$SCRATCH/checkpoints/`, which leaves them at `checkpoints/properties/properties/`. The driver
reads `checkpoints/cleverly/properties/`, and a checkpoint's file name is a digest of
`(implementation, label, cell, replicate)`: a part, run outside the driver, names the
implementation `properties`, and the driver names it `cleverly`. So the copied files were never
found and the first assembly attempt refitted. `rekey.py` copies each part checkpoint to the name
the driver looks for. It refuses unless all 20,200 are present, and checks that each one holds
`(value, None)`. A part runs with no failure collector, where any failure is fatal, so that is
exactly what the driver would have written. It was checked on P8: 800 of 800 names match the
part tree, and all 800 files hold `(value, None)`. Step 3's gate is that the run's log prints
`cleverly/properties: reusing N checkpointed replicates` with N at least 20,200. Stop if it does
not.

If the snippet's assertion fires, an earlier attempt left checkpoints there: stop and report. Do
not delete them.

## Step 3: the declared run

Rerun the run guard (Setup step 3), then:

```bash
nohup .venv/bin/python tests/canonical/mtp_density_tails/regenerate.py \
  --output "$WORK/declared" --jobs "$JOBS" > "$WORK/regenerate.log" 2>&1 < /dev/null &
echo $! > "$WORK/pid"
sleep 60; grep -m1 "run scratch" "$WORK/regenerate.log"
```

The printed `run scratch:` path must equal `$SCRATCH`. If it differs, stop the run
(`kill "$(cat "$WORK/pid")"`) and report. Watch the log for `reusing N checkpointed replicates`
lines: each heavy stream (`classifier_*`, `classifier_dr_*`, `control_*`, `longitudinal_*`) must
report every one of its replicates reused. A heavy stream that starts fitting instead means a
copy went wrong: stop the run and report, because fitting it locally would take a day.

Launch it exactly so, from an ordinary foreground command. In a cloud session, never pass the
run to the tool's background option: that option stops its task after 2 hours (part P8 lost its
run that way). Keep the session active until the process exits, with this as one foreground
command, again and again, never ending your turn while the run is unfinished:

```bash
sleep 240; kill -0 "$(cat "$WORK/pid")" 2>/dev/null && echo RUNNING || echo EXITED; tail -3 "$WORK/regenerate.log"
```

**If the machine restarts, or the process is gone before it finished**, rerun Setup steps 3 and 4 and `export SCRATCH=...`, then run Step 3's
command again with a **new, empty** `--output` (for example `"$WORK/declared-2"`). The run resumes
from its scratch, and `run.log` records what it reused. If the driver refuses with `another
driver holds .../_lock` and no `regenerate.py` process exists, remove only `$SCRATCH/_lock`.

## Step 4: results

1. The run must exit 0. A gated study whose verdict fails still copies its record and then exits
   with the driver's error. In that case, still commit the record (step 3 below) and report the
   error, because the red-cell readings of `regenerate.py` route it. Any other non-zero exit, a
   traceback before `copied N files`, or a `refused` line: stop, do not commit, and report the
   last 60 lines of the log.
2. `git status --porcelain`: every changed or new file must be under
   `tests/canonical/mtp_density_tails/`. Anything elsewhere: stop and report.
3. Commit and push:

   ```bash
   git add tests/canonical/mtp_density_tails/
   git commit -m "mtp-density-tails declared run" \
     -m "Declaration commit 58538bfa7ce7a5395afa2137aa447db1b707e81e; parts P1 to P11 from fix9/declared-p1 to -p11 (checked at 58538bfa); jobs $JOBS."
   git push origin fix9/declared-assembly
   ```

   **Push fallback**: if `git push` fails server-side, push the same files with the GitHub
   `push_files` tool to `esbraun/cleverly-tmle`, branch `fix9/declared-assembly`.
4. Keep `$WORK` and `$SCRATCH` until the row's PR merges. They are the audit record of the
   declared run.

## Report back

Report to the project thread **"Fix MTP density-ratio tail weighting"**:

- the commit SHA on `fix9/declared-assembly`, and that the run tree was `58538bfa7ce7a5395afa2137aa447db1b707e81e`;
- each part's checks (parent, other paths, `.pkl.gz` count) and the 20,200 total;
- the `run scratch:` line, and the `reusing` lines of the heavy streams;
- the exit status, the last 30 lines of `regenerate.log`, and `properties.csv`'s verdict count by
  family (`python -c "import pandas as pd; print(pd.read_csv('tests/canonical/mtp_density_tails/properties.csv').groupby(['property','passed']).size())"`);
- the start and end times, the number of restarts, and any step that failed, quoted exactly.
