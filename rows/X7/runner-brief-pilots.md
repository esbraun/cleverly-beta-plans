# Runner brief: X7 pilots, `two-phase-tmle` (S1) and `case-control-known-prevalence` (S2)

This is a run-only task. Do not change code, thresholds, seeds, tests or the declaration in
cleverly-tmle, and do not change the plan. Do not rerun anything to change a result, and do not
read the pilot against the declaration. Report the numbers, and the X7 thread ("X7 two-phase and
outcome-dependent sampling") reads them.

## Placement

**Cloud, four runners (A, B, C, D), started together.**

- **Work.** The pilot is 2,000 draws per S1 family and per S2 design. It runs unconditionally:
  the declared 400 draws plus their single extension, on the same stream.
- **Cloud rate.** It was measured on a 4-core cloud container at 385d0baf, all five thread
  variables at 1, using 10 draws per S1 family and 20 per S2 design. Those draws were on scratch
  seeds outside every declared stream, so they are not part of the pilot.

  | slice | CPU per draw (all arms) | throughput on 4 cores | 2,000 draws |
  | --- | --- | --- | --- |
  | S1 shift | 26.2 s | 494 draws/h | 14.5 CPU-h, about 4.1 h wall |
  | S1 case-cohort | 0.39 s | about 31,000 draws/h | 0.2 CPU-h, about 4 min |
  | S2 design I, J = 1 | 0.08 s | about 146,000 draws/h | under 1 min |
  | S2 design I, J = 3 | 0.13 s | about 96,000 draws/h | about 1 min |
  | S2 design II, J = 2 | 0.37 s | about 33,000 draws/h | about 4 min |

  The total is about 15.3 CPU-h, and S1 shift is 95% of it.
- **Cloud estimate.** S1 shift splits by `--first/--last` into four 500-draw ranges, one per
  runner. Runner A also runs case-cohort and the three S2 designs. Runner A takes about
  70 minutes of compute and B to D about 61 minutes each. With about an hour each to set up
  and push, the raw lines are pushed in **about 2 to 2.5 hours**. One runner would take about
  5.5 hours, and two about 3.3 hours.
- **Local estimate.** It is at least 2 days, though the local work itself would take about
  1 hour. The local Study queue's heavy slot is held by item 63 (`continuous-survival-bootstrap-
  cross-fitted`, done about 2026-12-01 08:00Z at its earlier rate, later after the laptop's
  Modern Standby). One heavy job runs at a time, so this pilot would wait behind it.
- **Choice: cloud.** Its estimate is far smaller, and no R phase is involved.

## Setup (every runner)

- **Repository.** cleverly-tmle, branch `claude/project-thread-w0dhq8`, commit
  `385d0baf0becf9ac5328af8b65ab543ea260b9ca` exactly.
  - Check that `git rev-parse HEAD` prints that commit and that `git status -s` is empty.
  - Nobody pushes to this branch during the run, and **you do not push to it at all** (see
    "When it finishes").
- **Python environment.** Build the venv if it is missing: `uv sync --extra dev`. The probe ran
  Python 3.13.14, scikit-learn 1.9.1 and NumPy 2.5.5. Record yours in the report.
- **In every shell:**

```bash
cd <cleverly-tmle checkout>
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
L=$(nproc --all); echo "nproc --all = $L"
```

  The pilot refuses to start unless all five variables are 1.
- **Check the design before the run.** Stop and report if either count differs:

```bash
python -m pytest -q tests/unit/test_two_phase_tmle_design.py 2>&1 | tail -1                 # 28 passed, 7 skipped
python -m pytest -q tests/unit/test_case_control_known_prevalence_design.py 2>&1 | tail -1  # 22 passed, 6 skipped
```

  The skips are the checks that read the pilot CSVs, which do not exist yet.

## The runs

Each runner writes raw lines to its own directory outside the checkout:
`P=$HOME/x7-pilot-<runner>`, for example `$HOME/x7-pilot-A`. A run appends one JSON line per
draw to `$P/pilot_<family-or-design>_<first>_<last>.jsonl`. Pass exactly the flags below. Do not
pass `--summarize`: it writes `tests/studies/*_pilot.csv` into the tree, and that step is the X7
thread's.

**Runner A:** S1 shift draws 0 to 499, then S1 case-cohort draws 0 to 1,999, then the three S2
designs at 0 to 1,999.

```bash
P=$HOME/x7-pilot-A; mkdir -p $P
nohup sh -c "
python -m tests.studies.two_phase_tmle_pilot --raw $P --family shift --jobs $L --first 0 --last 499 &&
python -m tests.studies.two_phase_tmle_pilot --raw $P --family case_cohort --jobs $L --first 0 --last 1999 &&
for d in design_i_j1 design_i_j3 design_ii_j2; do
  python -m tests.studies.case_control_known_prevalence_pilot --raw $P --design \$d --jobs $L --first 0 --last 1999 || exit 1
done" > $P/run.log 2>&1 &
```

**Runners B, C and D:** one S1 shift range each.

| runner | `--first` | `--last` |
| --- | --- | --- |
| B | 500 | 999 |
| C | 1000 | 1499 |
| D | 1500 | 1999 |

```bash
P=$HOME/x7-pilot-<runner>; mkdir -p $P
nohup python -m tests.studies.two_phase_tmle_pilot --raw $P --family shift --jobs $L \
  --first <first> --last <last> > $P/run.log 2>&1 &
```

**What a failed fit looks like.** The pilot itself records it. A draw whose arm raises writes
that arm with `"failed": true`, its error class and its message, and the draw's other arms go
on. That is a result, not a crash. Do not rerun it, and do not drop the line. If the process
itself exits with a traceback, stop and report the traceback without changing anything.

**Counting progress.** Each study's `--count` prints one number: its own draws under `$P`, each
counted once. Each study skips the other study's lines.

```bash
python -m tests.studies.two_phase_tmle_pilot --raw $P --count                  # S1: A 2,500; B to D 500
python -m tests.studies.case_control_known_prevalence_pilot --raw $P --count   # S2: A 6,000
```

## Checkpoints and relaunch

- **The JSONL file is the checkpoint.** Each draw is flushed as one line.
- **To resume after a stop or a machine restart,** rerun the same command with the same `$P`.
  The pilot reads every complete line under `$P`, skips those draws, and appends the rest. A
  line cut short by the stop is ignored, and its draw runs again.
  - On runner A, the chained command restarts at shift. The finished stages skip through
    quickly because their draws are already on file.
- **No relaunch trap.** The pilot writes nothing into the cleverly-tmle tree, so `git status -s`
  stays empty throughout. Check it before a relaunch anyway, and report anything it lists.
- **Never** delete or edit a JSONL file, or point a relaunch at a fresh `$P`.

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs.

- Keep the session active for the whole run with foreground sleep-and-check polling every 3 to
  5 minutes, one `sleep 180; <check>` command per call.
- Never end your turn mid-run.
- After a restart, resume from the checkpoints as above.
- Each check prints one short line: the process alive or not, the draws done out of the runner's
  total (both `--count` lines on A), and the last line of `$P/run.log` cut to 120 characters. Never print a log
  tail.

## Check at the first checkpoint

After 15 minutes, compare the count with the brief's rate. On 4 cores, a shift range does about
123 draws per 15 minutes, which scales with `nproc --all`. If the run is on track to finish more
than 50% later than estimated (under about 80 shift draws per 15 minutes on 4 cores), tell the
X7 thread and keep running.

## Budget

Stop and report where the run stands if a runner passes either limit:

- **CPU time:** 6 CPU-h. B to D should take about 3.6, and A about 3.9.
- **Wall time:** 3 hours of compute.

## When it finishes

1. **Check the draw counts.** Use both `--count` commands and `wc -l $P/*.jsonl`:
   - runner A holds draws 0 to 499 of shift and 0 to 1,999 of case-cohort and of each S2 design;
   - runners B to D hold their 500 shift draws;
   - each draw appears once.
2. **Copy the files into the plans repo.** Copy every `$P/*.jsonl` and `$P/run.log` into
   cleverly-beta-plans `rows/X7/pilots/raw/<runner>/`. Write `rows/X7/pilots/raw/<runner>/run.md`
   with:
   - the cleverly-tmle commit;
   - the Python, scikit-learn and NumPy versions;
   - `nproc --all`;
   - wall and CPU time per stage;
   - restarts, and what was reused;
   - the count of failed arms per family or design, read with
     `grep -c '"failed": true' $P/*.jsonl`.
3. **Push.** Commit everything under `rows/X7/pilots/raw/<runner>/` (use `git add -f` for any
   ignored file) on plans branch `claude/x7-pilots-<runner>`, and push it.
   - If `git push` fails server-side ("commit_refs"), push the same files to the same branch
     with the GitHub `push_files` tool.
   - Do not open a pull request.
   - Each runner has its own branch, so four runners never race on one ref.
4. **Do not touch cleverly-tmle.** Do not commit or push anything there.
   - The pilot CSVs that the design tests read are `tests/studies/two_phase_tmle_pilot.csv` and
     `tests/studies/case_control_known_prevalence_pilot.csv`. The X7 thread builds them by
     merging the four raw directories and running `--summarize` once for each study.
   - The X7 thread commits them on `claude/project-thread-w0dhq8` together with any count the
     design tests then name.
   - **The runner may not push them**, because they set declared constants
     (`CALIBRATION_REPLICATES`, `BOOSTER_BIAS_GATED`). The thread that owns the declaration
     commits them, after its design tests read them.
5. **Report to the X7 thread in your final message:**
   - the runner letter, the plans branch and its commit;
   - `nproc --all`;
   - wall and CPU time per stage;
   - the lines per file;
   - the failed-arm counts;
   - any restart and what was reused;
   - any traceback.
