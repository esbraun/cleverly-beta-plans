# X6 PR A: runner brief for the `continuous-survival-variance` pilot

Mechanical brief for a run-only thread. No design judgment: if anything differs from this brief,
stop and report to the X6 thread ("Add continuous-time survival and competing risks").

## What

The sizing pilot of the study `continuous-survival-variance` (X6 part (a), the switched
variance): 1,000 draws in each of five cells. It sets the primary replicate count and reads V7's
coefficient rule, V7's witness, each cell's failure share and the first-quartile plug-in check.
The declared study runs later from a new brief.

- Repo: esbraun/cleverly-tmle, branch `claude/x6-part-a`, commit `e6d5a70d`.
- Never push to `claude/project-thread-jceyf4` (another runner is using it).
- Budget: about 7.2 CPU-hours for the 5,000 base fits (per replicate across the five cells about
  26 s on one core: V1 8.1 s, V2 5.8 s, V3 3.0 s, V4 3.3 s, V7 5.9 s), so about 2 hours on 4 cores.
  Extensions (step 3 below) add about 2 CPU-hours per extended cell. Stop and report if the base
  pilot passes 5 hours of wall time, or an extension passes 2 more.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x6-part-a
git checkout -B x6-part-a origin/claude/x6-part-a
test "$(git rev-parse --short=8 HEAD)" = e6d5a70d
git status -s   # must be empty
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # skip if .venv exists and imports cleverly from this tree
```

## Run

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
nohup .venv/bin/python -m tests.studies.continuous_survival_variance_pilot --jobs "$JOBS" \
  > /tmp/x6-variance-pilot.log 2>&1 &
```

The driver runs the cells in turn (`v1_rare_cause2`, `v2_heavy_weights`, `v3_half_n`,
`v4_in_sample`, `v7_quadratic`) and writes `tests/studies/continuous_survival_variance_pilot.csv.gz`
every 100 draws.

**Keepalive.** Cloud runner machines restart when a session sits idle, which kills background
jobs. Keep the session active for the whole run with foreground sleep-and-check polling every few
minutes (for example `sleep 240; tail -3 /tmp/x6-variance-pilot.log; ls -la
tests/studies/continuous_survival_variance_pilot.csv.gz`), and never end the turn mid-run.

**Relaunch after a stop or restart.** Run the same command with `--resume` added; each cell
continues from its last 100-draw checkpoint in the csv.gz. Check that the log shows the resumed
draw count.

## When the base pilot finishes

1. Check the process exited 0 and the log has no traceback. Each of the five cells holds 1,000
   draws (rows that raised count as draws).
2. Print the readings:

   ```bash
   .venv/bin/python - <<'EOF'
   from tests.studies import continuous_survival_variance_pilot as p
   rows = p.read()
   count = p.primary_count(rows)
   print("count", count)
   print("halving", p.v7_halving(rows), "witness", p.v7_witness(rows))
   print("failure shares", p.failure_shares(rows))
   print("extension cells", p.extension_cells(rows, count))
   print(p.plug_in_checks(rows, count, first=True).to_string())
   EOF
   ```

3. Stop and report without extending if `halving` is `True` (V7's coefficient changes and V7's
   pilot reruns under a new brief), if the witness is at most 0.2, if any failure share is above
   0.01, or if `count` is above 7,200 (including `ValueError: no budget up to 50,000 replications meets the primary rule` from `primary_count`; then print the other readings without `count`). In that case still commit and push the base pilot (step 5) before reporting.
4. **Extension (mechanical).** Only when step 3 did not stop the run: For each cell listed under "extension cells", extend it to 2,000
   draws on the same stream, one cell at a time:

   ```bash
   nohup .venv/bin/python -m tests.studies.continuous_survival_variance_pilot --jobs "$JOBS" \
     --cells <cell> --draws 2000 --resume > /tmp/x6-variance-pilot-<cell>.log 2>&1 &
   ```

   Then print `p.confirmed_departures(rows, count)` after re-reading `rows = p.read()`. A listed
   row needs a diagnosis, which is design work: do not write it, report it.
5. Check that `git status -s` lists only `tests/studies/continuous_survival_variance_pilot.csv.gz`, then commit only that file, message
   "Commit the continuous-survival-variance pilot (1,000 draws per cell at e6d5a70d)" (name the
   extended cells and their 2,000 draws if any) with the session's trailer lines, and push to
   `claude/x6-part-a`. If `git push` fails server-side ("commit_refs"), push the file with the
   GitHub `push_files` tool.
6. Do not change code, seeds, thresholds, tests, `PRIMARY_REPLICATES`, `QUADRATIC` or `V7_GATED`.
   Do not rerun to change a result. Do not open a PR.
7. Report to the X6 thread: the pushed commit, wall time, every printed reading (step 2 and the
   confirmed departures of step 4), the median `seconds` per cell
   (`rows.groupby("label")["seconds"].median()`), and the output of
   `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_variance_design.py`. Two of
   its tests are expected to fail on the placeholder count,
   `test_the_count_is_the_shared_rule_on_the_committed_pilot` and
   `test_a_declared_run_waits_for_the_pilot`, and to print the count the rule gives; any other
   failure is a stop-and-report. The
   X6 thread then sets `PRIMARY_REPLICATES` and restates the budget from these timings.
