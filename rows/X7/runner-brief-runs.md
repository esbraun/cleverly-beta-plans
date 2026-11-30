# Runner brief: X7 declared runs, `two-phase-tmle` (S1) and `case-control-known-prevalence` (S2), with their small records

**Status: waits on the case-cohort re-pilot.** Do not launch until the X7 thread names the
commit.

- **The fix.** At cleverly-tmle 0bbdd182 the sampling tilt's step cap is 200 (design review 3,
  M1). That moves the case-cohort augmented fits that reached the old cap of 25.
- **The re-pilot.** The case-cohort pilot family is re-run at that commit
  (`runner-brief-cc-repilot.md`).
- **The run commit.** The X7 thread then commits the new `tests/studies/two_phase_tmle_pilot.csv`
  and re-reads the pilot exit. The run's commit is the one that holds that CSV, and it comes
  after 0bbdd182.
- **Failures.** A tilt that still does not solve raises a recorded `DataError`, which costs its
  replicate under `failure_bound`.
- **S2.** The `ey0` control question is settled: the controls stay as declared.

All rates below are from the pilot.

This is a run-only task. Do not change code, thresholds, seeds, tests or artifacts in
cleverly-tmle, and do not change the plan. Do not rerun anything to change a result. Do not read
the results against the declaration: report the numbers, and the X7 thread ("X7 two-phase and
outcome-dependent sampling") reads them.

## Placement

**Cloud, one runner, with the four records run in sequence.**

- **Work.** Each gated record runs its primary at 1,200 draws per family or design, then its
  property families at the declared count of R = 3,600 per cell. Each small record runs its own
  declared size. No record has an R phase. The txshift comparator is pending (S3), so it is not
  run.
- **Rate.** These are the measured pilot rates: CPU seconds per draw on the cloud pilot runners
  at 385d0baf, with every thread variable at 1.

  | record | phase | CPU per draw | draws | CPU-h |
  | --- | --- | --- | --- | --- |
  | S1 `two_phase_tmle` | primary, shift (4 primary arms) | 24.0 s | 1,200 | 8.0 |
  | | primary, case-cohort | 0.40 s | 1,200 | 0.13 |
  | | properties, shift (all 7 arms) | 29.0 s | 3,600 | 29.0 |
  | | properties, case-cohort | 0.54 s | 3,600 | 0.54 |
  | S1 `two_phase_tmle_small` | n = 1,000 | | | about 2.7 |
  | S2 `case_control_known_prevalence` | 3 designs, all phases | 0.04 to 0.14 s | | under 1 |
  | S2 `case_control_known_prevalence_small` | | | | well under 1 |

  The total is about 41.5 CPU-h, and S1 shift is 90% of it. On 4 cores the pilot ran 430 to 525
  shift draws an hour.
- **Driver.** `declared_run` takes only `--output`, `--jobs` and `--fresh`. **It has no
  `--shard`**, so one record cannot be split across runners. The S1 gated record therefore runs on
  one runner: about 37.7 CPU-h, which is **about 9.5 to 10 h of wall clock on 4 cores. That is
  under 24 hours.**
- **Cloud estimate.**
  - One runner, all four records in sequence: about 10.4 h of compute plus about 1 h to set up
    and push, so **about 11.5 h**.
  - Two runners (S1 gated alone; the other three on the second runner) would take about 10.5 h.
    That saves about an hour, but it costs a push race. The guard needs HEAD equal to its
    upstream, so a relaunch of S1 after the other runner had pushed would first need a pull,
    which changes the tree its run key hashes. One runner avoids both.
- **Local estimate.** It is at least 2 days, though the local work itself is about 10 h. Local
  queue item 63 holds the heavy slot until at least 2026-12-01 08:00Z, and one heavy job runs at
  a time.
- **Choice: cloud, one runner.** Its estimate is the smallest that is safe. It is under 24 h on 4
  cores. If `nproc --all` is below 4, stop before the first run and report it: on 2 cores the
  estimate is about 22 h, and the X7 thread would then place S1 gated on its own runner.

## Setup

- **Repository.** cleverly-tmle, branch `claude/project-thread-w0dhq8`, at the commit the X7
  thread names: the commit holding the re-piloted `tests/studies/two_phase_tmle_pilot.csv`
  (after `0bbdd1826bb0eb8175b8ce438acedeef6292d5a9`).
  - Check that `git rev-parse HEAD` prints that commit and that `git status -s` is empty.
  - Nobody else pushes to this branch during the run. You push only the artifact commits below.
- **Python environment.** Build the venv if it is missing: `uv sync --extra dev`. Record the
  Python, NumPy and scikit-learn versions in the report. The pilots ran Python 3.13.14, NumPy
  2.5.5 and scikit-learn 1.9.1.
- **In every shell:**

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all); echo "nproc --all = $L"
```

  The driver refuses to start unless all five variables are 1.
- **Check the design before the run.** Stop and report if either count differs. These are the
  counts at 0bbdd182; the X7 thread restates them with the run commit.

```bash
python -m pytest -q tests/unit/test_two_phase_tmle_design.py 2>&1 | tail -1                 # 39 passed
python -m pytest -q tests/unit/test_case_control_known_prevalence_design.py 2>&1 | tail -1  # 28 passed
```

  No test may skip. A skip means the pilot CSVs are missing from the checkout.

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs.

- Keep the session active for the whole run with foreground sleep-and-check polling every 3 to 5
  minutes, as a single `sleep 180; <check>` command per call.
- Never end your turn mid-run, and resume from checkpoints after a restart.
- Each check prints one short line: whether the process is alive, the last log line, and the
  count of files under `$O`. Never print a log tail.

## The runs

Run the four records in this order, one at a time:

1. `case_control_known_prevalence`
2. `case_control_known_prevalence_small`
3. `two_phase_tmle_small`
4. `two_phase_tmle`

Run the cheap records first so that a setup problem shows up in minutes, not hours. Commit and
push each record's artifacts (see "After each record") before you start the next one, because
the guard needs a clean tree with HEAD equal to its upstream.

For each record `D` in that order, with `k=1` for its first launch:

```bash
D=case_control_known_prevalence      # then the next record in the order
k=1                                  # 2, 3, ... on a relaunch of the same record
O=$HOME/x7-$D-run-$k; test ! -e $O
nohup python -m tests.canonical.$D.regenerate --output $O --jobs $L > $HOME/x7-$D-run-$k.log 2>&1 &
```

Run it as a module (`python -m`). Running the script by path puts its own directory on
`sys.path` instead of the repository root, and it fails with `No module named 'tests'`. Each
launch gets its own output and log, named by `k`, so a relaunch never overwrites the log of the
stopped run.

- Pass no other flag. `--replicates` makes it a smoke run, and there is no `--shard`.
- The driver refuses to start unless the tree is clean, HEAD equals its upstream and every thread
  variable is 1. If it refuses, report the refusal.
- Near the top of the log it prints its scratch and checkpoint paths. Record them.

**Relaunch after a stop.** The driver writes primary artifacts into `tests/canonical/$D/` before
its property phase ends, and its run key hashes the tree.

1. Move those untracked files out of the tree, for example into `$HOME/x7-moved/$D-<k>/`.
2. Check that `git status -s` is empty.
3. Set `k` to the next number and run the same command. That gives a new empty output and a
   new log (`$HOME/x7-$D-run-2` and `$HOME/x7-$D-run-2.log`, and so on). Pass no `--fresh`.
4. Confirm that the log says it reused the cached phases.

**A stop that is a result.** A gated verdict that fails still publishes the run: the driver
copies its artifacts into the study directory and then exits with its error. A recordable fit
failure is counted against the record's `failure_bound`, not raised. Neither one is a crash, so
do not rerun either.

**Expected failures.** A tilt that does not solve now raises a recorded `DataError`. Expect a
few such failures on the case-cohort augmented arms:

- **Expect none, or very few.** At the 200-step cap, the pilot's one non-solve (1 in 2,000
  booster fits at the old cap) solves.
- **The small record.** At 200 steps, 0 of the first 400 case-cohort draws of
  `two_phase_tmle_small` failed, against 7 at the old cap.
- **Draws that use every step.** 2.5% to 5% of the small record's draws use all 200 steps and
  still solve. That is not a failure.
- **If some do fail,** each one is recorded. `two_phase_tmle_small` is reporting-only, so a breach
  of its failure bound blocks nothing.

**An unrecorded exception.** If the driver stops on an exception it did not record, do not
relaunch. Report the exception, the draw and the arm from the log note, and stop. That covers
`CapabilityError` and any other fatal class.

**Budget stops.** These are 1.5 times each record's estimate. If a run passes its stop, stop it
and report where it stands. A runner reads wall time, so each stop is also given as wall clock:
the CPU-h divided by `nproc --all`.

| record | CPU-h stop | wall clock on 4 cores | in general |
| --- | --- | --- | --- |
| `case_control_known_prevalence` | 1.5 | 23 min | 1.5 / L h |
| `case_control_known_prevalence_small` | 1.5 | 23 min | 1.5 / L h |
| `two_phase_tmle_small` | 4 | 1 h | 4 / L h |
| `two_phase_tmle` | 57 | 14.3 h | 57 / L h |

## After each record

1. **Check the tree.** `git status -s` lists the new artifacts under `tests/canonical/$D/` and
   nothing else.
2. **Commit and push them.** Put the driver's exit status and error line, if any, in the commit
   body:

```bash
git add tests/canonical/$D/
git commit -m "Run $D at the declared size" \
  -m "<exit status, error line if any; nproc; wall and CPU time>" \
  -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push
```

   - If `git push` fails server-side ("commit_refs"), push the same files to the same branch
     with the GitHub `push_files` tool. Then `git fetch` and `git reset --soft @{u}`, so that
     HEAD equals its upstream with an empty `git status -s` before the next record.
   - Never force-push.
   - Do not open a pull request. The X7 thread opens it.
3. **Start the next record.**

## When it finishes

Report to the X7 thread, in your final message:

- each record's run commit;
- `nproc --all`, and the Python, NumPy and scikit-learn versions;
- wall and CPU time per record;
- any restarts, and what was reused;
- the scratch and checkpoint paths;
- each driver's exit status and error line;
- each record's recorded failure counts per arm;
- the rows of each `properties.csv` and the primaries' truth rows with their verdicts, as
  printed.
