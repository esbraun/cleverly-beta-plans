# PRIORITY: fix study

## Runner brief: mtp-density-tails declared run, cloud parts P1 to P11

Row Fix-9, study `mtp-density-tails`. This brief is mechanical: follow it exactly and make no
design choice. It runs the heavy streams of the study's **declared run** as eleven independent
cloud parts, one runner each. Every part runs at the **declaration commit `58538bfa`**
(`58538bfa7ce7a5395afa2137aa447db1b707e81e`) on `claude/project-thread-3rxpsh`. Each part writes the declared run's own checkpoints,
one `.pkl.gz` per property key. The assembly run (`runner-brief-assembly.md`, local queue) checks
each part's reported commit against `58538bfa`, copies the checkpoints into its scratch, and fits the
cheap cells. A split changes no draw, because each replicate has its own seed. The parts can run
in any order and all at once.

| part | streams and replicates | keys | CPU-h (pilot seconds) | with 25% margin | wall at 4 cores | result branch |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | `classifier_G`, replicates 0 to 3,199 | 3,200 | 40.2 | 50.2 | 10.1 h | `fix9/declared-p1` |
| P2 | `classifier_T`, replicates 0 to 3,199 | 3,200 | 48.1 | 60.1 | 12.0 h | `fix9/declared-p2` |
| P3 | `classifier_S`, replicates 0 to 3,199 | 3,200 | 34.6 | 43.2 | 8.7 h | `fix9/declared-p3` |
| P4 | `classifier_dr_G`, `classifier_dr_T`, `classifier_dr_G_both_wrong` (400 each), `control_density_G`, `control_classifier_G` (1,000 each) | 3,200 | 34.3 | 42.9 | 8.6 h | `fix9/declared-p4` |
| P5 | `longitudinal_LTMLE`, replicates 0 to 1,599 | 1,600 | 51.9 | 64.9 | 13.0 h | `fix9/declared-p5` |
| P6 | `longitudinal_LTMLE`, replicates 1,600 to 3,199 | 1,600 | 51.9 | 64.9 | 13.0 h | `fix9/declared-p6` |
| P7 | `control_LTMLE`, replicates 0 to 999 | 1,000 | 32.4 | 40.5 | 8.1 h | `fix9/declared-p7` |
| P8 | `longitudinal_SDR`, replicates 0 to 799 | 800 | 48.2 | 60.2 | 12.1 h | `fix9/declared-p8` |
| P9 | `longitudinal_SDR`, replicates 800 to 1,599 | 800 | 48.2 | 60.2 | 12.1 h | `fix9/declared-p9` |
| P10 | `longitudinal_SDR`, replicates 1,600 to 2,399 | 800 | 48.2 | 60.2 | 12.1 h | `fix9/declared-p10` |
| P11 | `longitudinal_SDR`, replicates 2,400 to 3,199 | 800 | 48.2 | 60.2 | 12.1 h | `fix9/declared-p11` |

Total 486.1 CPU-h (607.6 with margin). The longest part, P5 or P6, takes about 13 h on 4 cores.
With 11 runners free the parts finish in about 13 h; with 6, in two rounds, about 26 h. A
longitudinal draw writes nothing for two to four minutes: that is expected, not a hang.

## What a runner must never do

- Change code, seeds, thresholds, cell lists, replicate counts or tests, or edit any file under
  `src/` or `tests/`.
- Run any part but your own, pass `--streams` or `--replicates` instead of `--part`, or run
  `regenerate.py`, `--collect` or any pilot label.
- Delete, edit, rename or filter a checkpoint file, or rerun a finished key to change its result.
  A key whose fit raised is recorded by the driver as a failure: keep it.
- Open a pull request, or push to any branch other than your part's result branch.
- If anything in this brief fails or does not match, stop the run, keep every checkpoint, and
  report back (see "Report back"). Do not improvise a fix.

## Part P1

classifier calibration on G (default stack, five folds, the steps). Streams and replicates: `classifier_G`, replicates 0 to 3,199 (`RUNNER_PARTS["P1"]`). Keys: **3,200**. Cost: 40.2 CPU-h at the
pilot's seconds (about 45 s per fit), 10.1 h on 4 cores. Result branch: `fix9/declared-p1`.

```bash
export PART=P1 BRANCH=fix9/declared-p1 KEYS=3200
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P2

classifier calibration on T. Streams and replicates: `classifier_T`, replicates 0 to 3,199 (`RUNNER_PARTS["P2"]`). Keys: **3,200**. Cost: 48.1 CPU-h at the
pilot's seconds (about 54 s per fit), 12.0 h on 4 cores. Result branch: `fix9/declared-p2`.

```bash
export PART=P2 BRANCH=fix9/declared-p2 KEYS=3200
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P3

classifier calibration on S (reported). Streams and replicates: `classifier_S`, replicates 0 to 3,199 (`RUNNER_PARTS["P3"]`). Keys: **3,200**. Cost: 34.6 CPU-h at the
pilot's seconds (about 39 s per fit), 8.7 h on 4 cores. Result branch: `fix9/declared-p3`.

```bash
export PART=P3 BRANCH=fix9/declared-p3 KEYS=3200
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P4

the classifier DR cells and two control streams. Streams and replicates: `classifier_dr_G`, `classifier_dr_T`, `classifier_dr_G_both_wrong` (400 each), `control_density_G`, `control_classifier_G` (1,000 each) (`RUNNER_PARTS["P4"]`). Keys: **3,200**. Cost: 34.3 CPU-h at the
pilot's seconds (0.1 s to 80 s by stream per fit), 8.6 h on 4 cores. Result branch: `fix9/declared-p4`.

```bash
export PART=P4 BRANCH=fix9/declared-p4 KEYS=3200
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P5

the gated `LTMLE` arm, first half. Streams and replicates: `longitudinal_LTMLE`, replicates 0 to 1,599 (`RUNNER_PARTS["P5"]`). Keys: **1,600**. Cost: 51.9 CPU-h at the
pilot's seconds (about 117 s per fit), 13.0 h on 4 cores. Result branch: `fix9/declared-p5`.

```bash
export PART=P5 BRANCH=fix9/declared-p5 KEYS=1600
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P6

the gated `LTMLE` arm, second half. Streams and replicates: `longitudinal_LTMLE`, replicates 1,600 to 3,199 (`RUNNER_PARTS["P6"]`). Keys: **1,600**. Cost: 51.9 CPU-h at the
pilot's seconds (about 117 s per fit), 13.0 h on 4 cores. Result branch: `fix9/declared-p6`.

```bash
export PART=P6 BRANCH=fix9/declared-p6 KEYS=1600
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P7

the `LTMLE` control stream. Streams and replicates: `control_LTMLE`, replicates 0 to 999 (`RUNNER_PARTS["P7"]`). Keys: **1,000**. Cost: 32.4 CPU-h at the
pilot's seconds (about 117 s per fit), 8.1 h on 4 cores. Result branch: `fix9/declared-p7`.

```bash
export PART=P7 BRANCH=fix9/declared-p7 KEYS=1000
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P8

the gated `SDR` arm, first quarter. Streams and replicates: `longitudinal_SDR`, replicates 0 to 799 (`RUNNER_PARTS["P8"]`). Keys: **800**. Cost: 48.2 CPU-h at the
pilot's seconds (about 217 s per fit), 12.1 h on 4 cores. Result branch: `fix9/declared-p8`.

```bash
export PART=P8 BRANCH=fix9/declared-p8 KEYS=800
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P9

the gated `SDR` arm, second quarter. Streams and replicates: `longitudinal_SDR`, replicates 800 to 1,599 (`RUNNER_PARTS["P9"]`). Keys: **800**. Cost: 48.2 CPU-h at the
pilot's seconds (about 217 s per fit), 12.1 h on 4 cores. Result branch: `fix9/declared-p9`.

```bash
export PART=P9 BRANCH=fix9/declared-p9 KEYS=800
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P10

the gated `SDR` arm, third quarter. Streams and replicates: `longitudinal_SDR`, replicates 1,600 to 2,399 (`RUNNER_PARTS["P10"]`). Keys: **800**. Cost: 48.2 CPU-h at the
pilot's seconds (about 217 s per fit), 12.1 h on 4 cores. Result branch: `fix9/declared-p10`.

```bash
export PART=P10 BRANCH=fix9/declared-p10 KEYS=800
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Part P11

the gated `SDR` arm, fourth quarter. Streams and replicates: `longitudinal_SDR`, replicates 2,400 to 3,199 (`RUNNER_PARTS["P11"]`). Keys: **800**. Cost: 48.2 CPU-h at the
pilot's seconds (about 217 s per fit), 12.1 h on 4 cores. Result branch: `fix9/declared-p11`.

```bash
export PART=P11 BRANCH=fix9/declared-p11 KEYS=800
```

Then follow "Setup", "Launch", "Keepalive", "Completion check" and "Where results go" below with
these three variables set.

## Setup

1. Clone and check out the exact commit on your part's branch:

   ```bash
   git clone https://github.com/esbraun/cleverly-tmle.git
   cd cleverly-tmle
   git fetch origin claude/project-thread-3rxpsh
   git checkout -B "$BRANCH" 58538bfa7ce7a5395afa2137aa447db1b707e81e
   ```

2. Install: `python -m venv .venv && .venv/bin/pip install -e '.[dev]'`.
3. **Run guard.** All three checks must pass before the first launch and before every relaunch:

   ```bash
   test "$(git rev-parse HEAD)" = "58538bfa7ce7a5395afa2137aa447db1b707e81e" && echo "HEAD ok"
   git branch -r --contains 58538bfa7ce7a5395afa2137aa447db1b707e81e | grep -q 'origin/claude/project-thread-3rxpsh' && echo "pushed ok"
   test -z "$(git status -s)" && echo "clean ok"
   ```

4. Environment, set in every shell that launches or checks the run:

   ```bash
   export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
          VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
   export JOBS="$(nproc --all)"
   ```

5. Checkpoint directory, a sibling of the clone (outside the tree), **empty at the first launch**:
   `export CK="$(cd .. && pwd)/fix9-declared-$PART/checkpoints"` then `mkdir -p "$CK"`. Never
   point `--parts` at a directory inside the clone.

## Launch

```bash
nohup .venv/bin/python -c "import os; from pathlib import Path; import tests.studies.mtp_density_tails_properties as m; s, r = m.RUNNER_PARTS[os.environ['PART']]; m.generate_property_rows(n_jobs=int(os.environ['JOBS']), parts=Path(os.environ['CK']), streams=s, replicates=r)" \
  > "$CK/../run.log" 2>&1 &
echo $! > "$CK/../pid"
```

(Correction, 2026-11-19: `PART`, `CK` and `JOBS` must be exported. The module's `python -m ... --part` entry point cannot pickle its task under loky on cloud machines and respawns workers forever with no `.started` marker. This inline call is exactly what its `__main__` block calls, and checkpoint keys do not depend on the entry point.)

## Keepalive

The runner machine restarts when a session sits idle, and a restart kills background jobs. Keep
the session active for the whole run. Run this as one foreground command, again and again, and
never end your turn while the run is unfinished:

```bash
sleep 240; pgrep -fa 'mtp_density_tails_properties' | head -2; tail -2 "$CK/../run.log"; find "$CK" -name '*.pkl.gz' | wc -l
```

Each call stays under the tool's 10-minute limit. When `pgrep` prints nothing, go to the
completion check. If the machine restarted, go to "Relaunch".

**Stall rule.** If the `.pkl.gz` count has not grown for 30 minutes while the process runs, report
the last 60 lines of `run.log` and `ps -eo pid,etime,pcpu,rss,args | grep -i python`. Do not kill
the run.

## Relaunch after a stop or restart

1. Confirm no run process remains (`pgrep -fa 'mtp_density_tails_properties'` prints nothing).
2. Leave the checkpoints as they are. The driver writes each key through a temporary file and an
   atomic rename, so a file on disk is always complete, and it clears its own temporary and
   in-flight markers when it resumes.
3. **Relaunch trap.** If `git status -s` prints anything, move those untracked files to
   `../fix9-declared-$PART/stray/` (never delete them) until it is empty, and say so in the
   report. Then rerun the run guard (Setup step 3).
4. Re-export the environment, `PART`, `BRANCH`, `KEYS` and `CK`, then run the launch command
   unchanged. The log must show it reusing the checkpointed keys, and the `.pkl.gz` count must
   grow from where it stopped. If it restarts from zero, stop and report.

## Completion check

```bash
tail -5 "$CK/../run.log"
find "$CK" -name '*.pkl.gz' | wc -l
find "$CK" -name '*.kills' | wc -l
```

The process must have exited without a traceback, and the `.pkl.gz` count must equal `$KEYS`.
A short count means relaunch. Report the `.kills` count; any count is kept as it is.

## Where results go

Commit the checkpoint tree **unchanged** on your part's result branch, under
`fix9-declared/$PART/` at the repository root. It is a result branch and is never merged:

```bash
mkdir -p "fix9-declared/$PART"
cp -a "$CK/." "fix9-declared/$PART/"
cp "$CK/../run.log" "fix9-declared/$PART.run.log"
git add -f "fix9-declared/"
git commit -m "mtp-density-tails declared run, part $PART" \
  -m "Declaration commit 58538bfa7ce7a5395afa2137aa447db1b707e81e; jobs $(nproc --all); $KEYS keys; unmodified driver."
git push -u origin "$BRANCH"
```

Compare `find fix9-declared/$PART -type f | wc -l` with `find "$CK" -type f | wc -l` before you
commit; they must be equal.

**Push fallback.** If `git push` fails server-side (an error naming `commit_refs`), or the tree is
too large to push, push the same files to the same branch with the GitHub `push_files` tool:
repository `esbraun/cleverly-tmle`, branch `$BRANCH` (create it from `58538bfa` first if it does not
exist), in batches of at most 200 files, each with its exact contents (base64 for `.pkl.gz`).
Say in the report how many batches you pushed.

## Report back

Report to the project thread **"Fix MTP density-ratio tail weighting"** when the push lands, or
when you stop on a failure. Give:

- the part, the result branch and its commit SHA;
- **`git rev-parse HEAD` of the run tree, which must be `58538bfa7ce7a5395afa2137aa447db1b707e81e`**. The assembly run checks it
  before it copies your checkpoints;
- the completion check's output: the `.pkl.gz` count against `$KEYS`, and the `.kills` count;
- `nproc --all`, the start and end times, and the number of relaunches, with the cause of each;
- any file moved by the relaunch trap, and any step of this brief that failed, quoted exactly.
