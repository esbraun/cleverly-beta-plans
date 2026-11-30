# Runner brief: X7 case-cohort re-pilot, `two-phase-tmle` (S1) at the 200-step tilt cap

This is a run-only task. Do not change code, thresholds, seeds, tests or the declaration in
cleverly-tmle, and do not change the plan. Do not rerun anything to change a result, and do not
read the pilot against the declaration. Report the numbers, and the X7 thread ("X7 two-phase and
outcome-dependent sampling") reads them.

**Why.** Design review 3 (M1) found that the tilt's 25-step cap made its only pilot non-solve.
At cleverly-tmle 0bbdd182 the cap is 200. That moves case-cohort augmented fits that reached the
old cap, by tolerance-scale amounts. The S1 case-cohort family's 2,000 pilot draws are therefore
rerun on their declared streams. The shift family never reached the cap, and four of its draws
refit bit-identically, so it is not rerun. S2 has no tilt and is not rerun.

## Placement

**Cloud, one runner.**

- **Work.** The case-cohort family is 2,000 draws on the declared pilot stream (`--first 0
  --last 1999`), all seven arms.
- **Rate.** At 385d0baf the family measured 0.54 CPU-s per draw. At 0bbdd182 the first 40 draws
  cost the same per fit: 0.21 s for the booster, 0.08 s for each of the other augmented arms.
  That makes about 18 CPU-min, or about 5 minutes of wall clock on 4 cores. With setup and push,
  it takes **under an hour**.
- **Local.** The heavy slot is held until at least 2026-12-01 08:00Z, so a local run would wait
  that long for 5 minutes of work.
- **Choice: cloud.**

## Setup

- **Repository.** cleverly-tmle, branch `claude/project-thread-w0dhq8`, commit
  `0bbdd1826bb0eb8175b8ce438acedeef6292d5a9`, or the later commit the X7 thread names when it
  hands over this brief.
  - Check that `git rev-parse HEAD` prints that commit and that `git status -s` is empty.
  - **Do not push to this branch.**
- **Python environment.** Build the venv if it is missing: `uv sync --extra dev`. Record the
  Python, scikit-learn and NumPy versions.
- **In every shell:**

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all); echo "nproc --all = $L"
python -c "from cleverly.estimators.two_phase import MAX_TILT_STEPS; print(MAX_TILT_STEPS)"   # 200
```

  The pilot refuses to start unless all five thread variables are 1. Stop and report if the cap
  prints anything but 200.
- **Check the design.** Stop and report if the count differs. These tests still read the old
  CSV, which is the expected state.

```bash
python -m pytest -q tests/unit/test_two_phase_tmle_design.py 2>&1 | tail -1   # 39 passed
```

## The run

Write to a directory outside the checkout. Do not pass `--summarize`: it writes into the tree,
and that step belongs to the X7 thread.

```bash
P=$HOME/x7-cc-repilot; mkdir -p $P
nohup python -m tests.studies.two_phase_tmle_pilot --raw $P --family case_cohort --jobs $L \
  --first 0 --last 1999 > $P/run.log 2>&1 &
```

- **A failed fit.** The pilot records it: the arm is written with `"failed": true`, its error
  class and its message, and the draw's other arms go on. That is a result, not a crash. Do not
  rerun it, and do not drop the line.
- **A crash.** If the process exits with a traceback, stop and report the traceback without
  changing anything.
- **Counting progress.** `python -m tests.studies.two_phase_tmle_pilot --raw $P --count` prints
  the draws done. It should reach 2,000.

## Checkpoints and relaunch

- **The JSONL file is the checkpoint.** Each draw is flushed as one line.
- **To resume after a stop,** rerun the same command with the same `$P`. Complete lines are
  skipped, and a line cut short runs again.
- **The tree stays clean.** The pilot writes nothing into the tree, so `git status -s` stays
  empty. Check it before a relaunch, and report anything it lists.
- **Never** edit or delete the JSONL file, or relaunch into a fresh `$P`.

## Keepalive

Cloud runner machines restart when a session sits idle. Keep the session active with foreground
sleep-and-check polling every 3 minutes, one `sleep 180; <check>` command per call, and never end
your turn mid-run. Each check prints one short line: the process alive or not, the `--count`
value, and the last line of `$P/run.log` cut to 120 characters. Never print a log tail.

## Budget

If the run passes either limit, stop and report where it stands:

- 1 CPU-h;
- 30 minutes of wall clock.

## When it finishes

1. **Check the draws.** Run `--count`. If it prints 2000, go on. If the process has exited and it
   prints less than 2000 (a restart can leave a half-written line), rerun the same run command
   once with the same `$P`, which resumes, then run `--count` again. Report both numbers, and go on
   whatever the second one is.
2. **Copy into the plans repo.**
   - Copy `$P/*.jsonl` and `$P/run.log` into cleverly-beta-plans
     `rows/X7/pilots/raw/cc-repilot/`.
   - Write `rows/X7/pilots/raw/cc-repilot/run.md` with: the cleverly-tmle commit; the Python,
     scikit-learn and NumPy versions; `nproc --all`; wall and CPU time; any restarts; and the
     failed-arm count from `grep -c '"failed": true' $P/*.jsonl`.
3. **Push.**
   - Create plans branch `claude/x7-cc-repilot` from `origin/main`
     (`git fetch origin main && git checkout -b claude/x7-cc-repilot origin/main`).
   - Commit `rows/X7/pilots/raw/cc-repilot/` on that branch, using
     `git add -f` for any ignored file, and push it.
   - If `git push` fails server-side ("commit_refs"), push the same files to the same branch
     with the GitHub `push_files` tool.
   - Do not open a pull request.
4. **Do not touch cleverly-tmle.**
   - The X7 thread merges these lines with the existing shift raw lines and runs `--summarize`.
   - It then re-reads c, the plug-ins, the confirmations, the booster rule and R.
   - It commits `tests/studies/two_phase_tmle_pilot.csv` itself.
5. **Report to the X7 thread:** the plans branch and commit; `nproc --all`; wall and CPU time;
   the line count; the failed-arm count; any restart; and any traceback.
