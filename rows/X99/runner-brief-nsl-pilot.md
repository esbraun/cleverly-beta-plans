# Runner brief: X99 N-sl cloud smoke, pilot and extended pilot, `blip-projection`

This is a run-only task. Do not change code, thresholds, seeds, tests or the declaration in
cleverly-tmle, and do not change the plan. Do not rerun anything to change a result, and do not
read the pilot against the declaration. Report the numbers. The X99 thread ("X99 history-dependent
treatment effects") reads them, and so reads steps 3 and 4 of plan 5.4.

**Why.** N-sl is `blip-projection`'s learned calibration cell: law N at n = 4,000, with the study
Super Learner (GLMs and an early-stopped CatBoost) fitting every nuisance, five outer folds. It is
the only calibration cell still unpiloted, and every fit costs about a minute. Plan 5.4 needs:

- its plain pilot: 400 draws on the `pilot` stream;
- its extended pilot: 2,000 draws on the `extpilot` stream.

Then steps 3 and 4 are read over all 37 gated rows, and the study can be declared.

## Placement

**Cloud, three runners.**

- **Work.** 2,400 N-sl fits, plus a 2-fit timing smoke on each runner.
- **Rate.** Measured locally (4 vCPU, four concurrent study workers, threads at 1) at 59-61
  CPU-s a fit. That makes about 40.7 CPU-h. Each runner's smoke re-measures the rate.
- **Cloud estimate.** Each runner takes 800 fits. At 61 s a fit on 4 workers, that is about
  3.4 h, plus about an hour to set up and push: **about 4.5 h wall clock**. No runner's share is
  near 24 h. On one runner the same work would take about 11 h.
- **Local estimate.** Queue item 63 holds all 16 local CPUs until at least 2026-12-01 08:00Z. A
  local run would therefore wait more than 13 h before it started, then take about 3 h.
- **Choice: cloud.**

## Setup (every runner)

- **Runner number.** Each runner is told its number `K`, which is 1, 2 or 3. The table below
  gives its replicate ranges.
- **Repository.** cleverly-tmle, branch `claude/x99-study-wt`, commit
  `e4f05a6559c428bbeaf93944e96613a8411b7473`, or the later commit the X99 thread names when it
  hands over this brief. Later commits add only local pilot outputs, not code.
  - Check that `git rev-parse HEAD` prints that commit and that `git status -s` is empty.
  - **Do not push to this branch.** Results go to a results branch (see "When it finishes").
- **Python environment.** CatBoost is in the `study` extra, which is not in `dev`. Build the venv
  with both extras:

```bash
uv sync --extra dev --extra study
source .venv/bin/activate
python -c "import catboost, sklearn, numpy, sys; print(sys.version.split()[0], catboost.__version__, sklearn.__version__, numpy.__version__)"
```

  Record the four versions. If `import catboost` fails, stop and report: the drivers refuse to
  start without it.
- **In every shell:**

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all); echo "nproc --all = $L"
```

  The smoke and the pilot driver refuse to start unless all five thread variables are 1.
- **Check the design.** Stop and report if the last line differs:

```bash
python -m pytest -q -n 2 tests/unit/test_blip_projection_design.py tests/unit/test_blip_projection_run.py -p no:cacheprovider 2>&1 | tail -1
# 83 passed
```

## Step 1: the cloud timing smoke (two fits)

```bash
S=$HOME/x99-nsl-smoke; mkdir -p $S
python -m tests.studies.blip_projection --smoke 2 --jobs 2 --scenes n_sl --output $S 2>&1 | tail -3
```

- It writes `$S/smoke.csv` and `$S/learned-bound.json`. The rate is the `seconds` column of
  `smoke.csv`, and it should be about 60 s a fit.
- **The cost gate** (plan 5.6). If the mean is above **76 s** a fit (1.25 times 61 s), do not
  start step 2. Report the rate, and the X99 thread re-prices the run.
- Otherwise go on. A rate under 76 s needs no report before the run.

## Step 2: N-sl's plain pilot and extended pilot, runner K's ranges

Each runner fits one contiguous block of each stage's replicates:

| runner `K` | plain pilot (`pilot`, 400) | extended pilot (`extpilot`, 2,000) | fits |
| --- | --- | --- | --- |
| 1 | `--replicates 0 134` | `--replicates 0 667` | 801 |
| 2 | `--replicates 134 267` | `--replicates 667 1334` | 800 |
| 3 | `--replicates 267 400` | `--replicates 1334 2000` | 799 |

Write each stage to its own directory outside the checkout. Run the two stages one after the
other with `$L` jobs: the plain pilot first, then the extended pilot.

```bash
P=$HOME/x99-nsl-pilot-K; X=$HOME/x99-nsl-extpilot-K; mkdir -p $P $X
nohup sh -c "python -m tests.studies.blip_projection_properties --pilot pilot --scenes n_sl \
    --replicates <pilot FIRST> <pilot STOP> --jobs $L --output $P > $P/run.log 2>&1; \
  python -m tests.studies.blip_projection_properties --pilot extpilot --scenes n_sl \
    --replicates <extpilot FIRST> <extpilot STOP> --jobs $L --output $X > $X/run.log 2>&1" \
  > /dev/null 2>&1 &
```

Replace `K` and the four numbers from your row of the table.

- **A failed fit.** The driver records it in `<stage>-failures.csv` and goes on. That is a
  result, not a crash. Do not rerun it, and do not delete the line.
- **A crash.** If a process exits with a traceback, stop and report the traceback without
  changing anything.
- **Counting progress.** Each finished fit is one checkpoint file:
  `find $P/checkpoints $X/checkpoints -name '*.pkl.gz' | wc -l`. It should reach your row's fit
  count.

## Checkpoints and relaunch

- **The checkpoints are under `$P/checkpoints` and `$X/checkpoints`,** one file per fitted
  replicate.
- **To resume after a stop,** rerun the same `nohup` command with the same `$P` and `$X`. The
  finished replicates load from their checkpoints and are not refitted. If the plain pilot had
  already finished, it reloads in seconds and the extended pilot resumes.
- **Never** edit or delete a checkpoint, and never relaunch into a fresh directory.
- **The relaunch trap.** The pilot driver writes nothing into the checkout, unlike a regenerate
  run. Before any relaunch, check that `git status -s` is empty. If it lists anything, move those
  files out of the tree, then report what it listed.

## Keepalive

Cloud runner machines restart when a session sits idle, and a restart kills background jobs.
Keep the session active for the whole run:

- poll in the foreground every 3 minutes, one `sleep 180; <check>` command per call;
- never end your turn while the run is going;
- after a restart, resume from the checkpoints as above.

Each check prints one short line. Never print a log tail:

```bash
sleep 180; echo "$(pgrep -f blip_projection_properties >/dev/null && echo alive || echo stopped)" \
  "$(find $P/checkpoints $X/checkpoints -name '*.pkl.gz' 2>/dev/null | wc -l)/<your fits>" \
  "$(tail -n 1 $X/run.log 2>/dev/null | cut -c1-120)"
```

## Budget

If the run passes either limit, stop and report where it stands:

- 18 CPU-h on this runner, which is the 13.6 CPU-h priced plus about 25% contingency, rounded up;
- 7 h of wall clock from the start of step 2.

## When it finishes

1. **Check the counts.** The two `run.json` files (`$P/pilot-run.json` and
   `$X/extpilot-run.json`) give the `keys` fitted and the `failed_keys`. If a process exited
   before its keys were all fitted, rerun the command once, which resumes, and then report both
   counts.
2. **Commit to a results branch of cleverly-tmle.**
   - Create branch `claude/x99-nsl-pilot-K` from the brief's commit:
     `git checkout -b claude/x99-nsl-pilot-K`.
   - Copy into `tests/studies/blip_projection_pilot/nsl-cloud/runner-K/`:
     - from `$P`: `pilot-rows.csv.gz`, `pilot-rows-read.csv`, `pilot-cells.csv`,
       `pilot-run.json` and `run.log` (as `pilot.log`);
     - from `$X`: `extpilot-rows.csv.gz`, `extpilot-rows-read.csv`, `extpilot-cells.csv`,
       `extpilot-run.json` and `run.log` (as `extpilot.log`);
     - any `*-failures.csv`;
     - from `$S`: `smoke.csv` and `learned-bound.json`.
   - Do not copy the checkpoints.
   - Commit with `git add -f` for any ignored file. End the message with this runner's
     attribution lines, then push: `git push -u origin claude/x99-nsl-pilot-K`.
   - If `git push` fails server-side ("commit_refs"), push the same files to the same branch with
     the GitHub `push_files` tool.
   - Do not open a pull request, and do not push to `claude/x99-study-wt`.
3. **Do not read the pilot against the declaration.** The X99 thread merges the three runners'
   rows with `--read` (which refuses a replicate fitted twice) and reads steps 3 and 4.
4. **Report to the X99 thread:**
   - the results branch and commit;
   - `nproc --all`, and the Python, CatBoost, scikit-learn and NumPy versions;
   - the smoke's seconds per fit;
   - the wall and CPU time of each stage, from the `seconds` and `jobs` of each `run.json`;
   - the keys fitted and failed per stage;
   - any restart, and any traceback.
