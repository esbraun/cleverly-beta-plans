# X6 PR A: runner brief for the `continuous-survival-variance` pilot extension

Mechanical brief for a run-only thread. No design judgment: if anything differs from this brief,
stop and report to the X6 thread ("Add continuous-time survival and competing risks").

## What

The pilot of the study `continuous-survival-variance` (X6 part (a), the switched variance) is
committed at 1,000 draws per cell (commit `789258e6`). Its readings owe an extension of the two
gated cells `v1_rare_cause2` and `v4_in_sample` to 2,000 draws on the same streams, and a
reading of the confirmed departures at the declared count of 6,000. This brief runs only that
extension. The declared study runs later from a new brief.

- Repo: esbraun/cleverly-tmle, branch `claude/x6-part-a`, commit `9512940b`.
- Never push to `claude/project-thread-jceyf4` (another runner is using it).
- Budget: about 2.7 CPU-hours for the 2,000 new fits (median seconds per fit on one core in the
  base pilot: V1 6.5 s, V4 3.2 s), so about 45 minutes on 4 cores. Stop and report if the
  extension passes 2 hours of wall time.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x6-part-a
git checkout -B x6-part-a origin/claude/x6-part-a
test "$(git rev-parse --short=8 HEAD)" = 9512940b
git status -s   # must be empty
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # skip if .venv exists and imports cleverly from this tree
```

Check that the committed pilot holds 1,000 draws in each of the two cells before running:

```bash
.venv/bin/python - <<'EOF'
from tests.studies import continuous_survival_variance_pilot as p
rows = p.read()
print({cell: p.draws(rows, cell) for cell in ("v1_rare_cause2", "v4_in_sample")})
EOF
```

Both must print 1000. Anything else is a stop-and-report.

## Run

Extend one cell at a time, V1 first, then V4:

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
nohup .venv/bin/python -m tests.studies.continuous_survival_variance_pilot --jobs "$JOBS" \
  --cells v1_rare_cause2 --draws 2000 --resume > /tmp/x6-variance-pilot-v1_rare_cause2.log 2>&1 &
```

When it exits 0, run the same command with `v4_in_sample` in place of `v1_rare_cause2` (and its
own log name). Each run continues its cell from draw 1,000 on the same streams and writes
`tests/studies/continuous_survival_variance_pilot.csv.gz` every 100 draws.

**Keepalive.** Cloud runner machines restart when a session sits idle, which kills background
jobs. Keep the session active for the whole run with foreground sleep-and-check polling every few
minutes (for example `sleep 240; tail -3 /tmp/x6-variance-pilot-v1_rare_cause2.log; ls -la
tests/studies/continuous_survival_variance_pilot.csv.gz`), and never end the turn mid-run.

**Relaunch after a stop or restart.** Run the same command again (it already has `--resume`);
the cell continues from its last 100-draw checkpoint in the csv.gz. Check that the log shows the
resumed draw count.

## When both cells finish

1. Check that each process exited 0 and its log has no traceback, and that both cells now hold
   2,000 draws (rows that raised count as draws). The other three cells must still hold 1,000.
2. Print the readings:

   ```bash
   .venv/bin/python - <<'EOF'
   from tests.studies import continuous_survival_variance_pilot as p
   rows = p.read()
   print("draws", {cell: p.draws(rows, cell) for cell in rows["label"].unique()})
   print("count", p.primary_count(rows))
   print("failure shares", p.failure_shares(rows))
   print("confirmed departures", p.confirmed_departures(rows, 6000))
   print(p.plug_in_checks(rows, 6000, first=True).to_string())
   print(rows.groupby("label")["seconds"].median())
   EOF
   ```

3. A row listed under "confirmed departures" needs a diagnosis, which is design work: do not
   write it, do not diagnose it, report it.
4. Check that `git status -s` lists only `tests/studies/continuous_survival_variance_pilot.csv.gz`,
   then commit only that file, message "Extend the continuous-survival-variance pilot's V1 and V4
   to 2,000 draws (at 9512940b)" with the session's trailer lines, and push to
   `claude/x6-part-a`. If `git push` fails server-side ("commit_refs"), push the file with the
   GitHub `push_files` tool.
5. Do not change code, seeds, thresholds, tests, `PRIMARY_REPLICATES`, `QUADRATIC` or `V7_GATED`.
   Do not rerun to change a result. Do not open a PR. Do not write
   `tests/canonical/continuous_survival_variance/pilot-diagnosis.md`.
6. Report to the X6 thread: the pushed commit, wall time, every printed reading of step 2, and the
   output of `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_variance_design.py`.
   With no confirmed departure and a count of 6,000, every test should pass or skip (the run
   test skips until the study runs). Two failures are expected and are reported, not fixed:
   with a confirmed departure, `test_a_declared_run_waits_for_the_pilot` fails and its
   assertion names the row's missing diagnosis; with a count other than 6,000,
   `test_the_count_is_the_shared_rule_on_the_committed_pilot` fails and prints the count. A
   failure of `test_a_declared_run_waits_for_the_pilot` that names the pilot's failure share
   (V1 lost 8 of its first 1,000 fits) is a stop-and-report: commit the rows anyway and report
   V1's failure count over all 2,000 draws. Any other failure is a stop-and-report.
