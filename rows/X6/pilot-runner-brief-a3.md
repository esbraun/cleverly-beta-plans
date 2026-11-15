# X6 PR A: runner brief for the `continuous-survival-variance` pilot rerun

Mechanical brief for a run-only thread. No design judgment: if anything differs from this brief,
stop and report to the X6 thread ("Add continuous-time survival and competing risks").

## What

The pilot of `continuous-survival-variance` was run at 9512940b (V1 and V4 at 2,000 draws, V2,
V3 and V7 at 1,000). Commit `bc630ef4` then fixed a defect: the clever covariate lost its digits
where the fitted survival is tiny, and the code refused those fits with `DataError` (31 pilot
draws). Fits that succeeded are unchanged to about 1e-13, but the refused draws now fit, so the
pilot reruns from scratch at the fixed code. Same cells, same draw counts, same streams.

- Repo: esbraun/cleverly-tmle, branch `claude/x6-part-a`, commit `47a19d04`.
- Never push to `claude/project-thread-jceyf4`.
- Budget: about 10 CPU-hours (median seconds per fit on one core: V1 6.1, V2 7.4, V3 3.0,
  V4 2.7, V7 7.0; 7,000 fits), so about 2.5 hours on 4 cores. Stop and report past 5 hours of
  wall time.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x6-part-a
git checkout -B x6-part-a origin/claude/x6-part-a
test "$(git rev-parse --short=8 HEAD)" = 47a19d04
git status -s   # must be empty
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # skip if .venv exists and imports cleverly from this tree
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
```

## Run

Step 1 replaces the committed file (no `--resume`) and runs V1 and V4 to 2,000 draws:

```bash
nohup .venv/bin/python -m tests.studies.continuous_survival_variance_pilot --jobs "$JOBS" \
  --cells v1_rare_cause2 v4_in_sample --draws 2000 > /tmp/x6-pilot-rerun-1.log 2>&1 &
```

Step 2, after step 1 exits 0, adds the other three cells at 1,000 draws (with `--resume`, which
keeps step 1's rows):

```bash
nohup .venv/bin/python -m tests.studies.continuous_survival_variance_pilot --jobs "$JOBS" \
  --cells v2_heavy_weights v3_half_n v7_quadratic --draws 1000 --resume > /tmp/x6-pilot-rerun-2.log 2>&1 &
```

**Keepalive.** Keep the session active for the whole run with foreground sleep-and-check polling
every few minutes (`sleep 240; tail -2 /tmp/x6-pilot-rerun-*.log`), and never end the turn
mid-run.

**Relaunch after a stop or restart.** Rerun the interrupted step's command **with `--resume`
added** (never rerun step 1 without it once it has written a block, which would discard its rows).
Check that the log resumes from the last 100-draw block.

## When both steps finish

1. Each process exited 0, no traceback in either log; V1 and V4 hold 2,000 draws, V2, V3 and V7
   1,000 (rows that raised count as draws).
2. Print the readings:

   ```bash
   .venv/bin/python - <<'EOF2'
   from tests.studies import continuous_survival_variance_pilot as p
   rows = p.read()
   print("draws", {cell: p.draws(rows, cell) for cell in rows["label"].unique()})
   print("count", p.primary_count(rows))
   print("failure shares", p.failure_shares(rows))
   print("refusals", rows.loc[rows["refusal"].notna(), ["label", "replicate", "refusal"]].drop_duplicates().to_string())
   print("failure refusals", p.failure_refusals(rows))
   print("confirmed departures", p.confirmed_departures(rows, 6000))
   print(p.plug_in_checks(rows, 6000, first=True).to_string())
   print(rows.groupby("label")["seconds"].median())
   EOF2
   ```

3. Run `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_variance_design.py`.
   Expected: one failure, `test_a_declared_run_waits_for_the_pilot`, whose assertion names the
   confirmed departures and the missing `pilot-diagnosis.md` (the X6 thread writes it). Any
   other failure, a non-empty "failure refusals", or a count other than 6,000 is a
   stop-and-report: commit the rows anyway and report.
4. Do not change code, seeds, thresholds, tests or declarations. Do not diagnose. Do not open a
   PR. Do not write `pilot-diagnosis.md`.
5. Check that `git status -s` lists only `tests/studies/continuous_survival_variance_pilot.csv.gz`,
   commit only that file with message "Rerun the continuous-survival-variance pilot at the stable
   conditional risk (at 47a19d04)" and the session's trailer lines, and push to
   `claude/x6-part-a`. If `git push` fails server-side ("commit_refs"), push the file with the
   GitHub `push_files` tool.
6. Report to the X6 thread: the pushed commit, wall time, every printed reading of step 2, and
   the pytest output.
