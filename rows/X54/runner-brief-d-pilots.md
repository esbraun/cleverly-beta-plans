# X54 PR D runner brief: pilots of `few-cluster-floor-tmle` (S-a) and `few-cluster-floor-cross-fitted-ltmle` (S-b), cloud

Row X54 parts (a), (b) and (c). Design review `rows/X54/design-review-d.md` (Confirmation: run
pilots; its minors fixed at `efb652fa`). Declared readings: `rows/X54/plan.md` rev 3.6 sections 5.1,
5.2, 5.7 to 5.9.

This brief is mechanical. Do not change code, seeds, tests or artifacts. Report every result to
the row thread "Add few-cluster intervals for TMLE".

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/x54-part-d`, commit `efb652fa`. HEAD must equal the
  pushed upstream. Build a venv: `uv venv --python 3.13 && uv pip install -e ".[dev]"`, and check
  that `cleverly.__file__` points into the checkout. `git status -s` must be empty before each
  pilot.

## Commands

Run `nproc --all` and use its value for `--jobs`. From the repo root, one after the other (LTMLE
first, it is shorter):

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    .venv/bin/python -m tests.studies.few_cluster_floor_pilot ltmle --jobs <nproc>
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    .venv/bin/python -m tests.studies.few_cluster_floor_pilot tmle --jobs <nproc>
```

Run each in the background with output redirected to a log
(`> /tmp/x54-pilot-<name>.log 2>&1; echo "exit $?" >> /tmp/x54-pilot-<name>.log`).
Expected: LTMLE about 2.4 CPU-h (about 40 min on 4 cores), TMLE about 4.5 CPU-h (about 70 min).
Each writes seven files into `tests/canonical/few_cluster_floor_ltmle/` or
`tests/canonical/few_cluster_floor_tmle/`: `pilot.csv.gz`, `pilot-failures.csv`,
`pilot-summary.csv`, `pilot-cells.csv`, `pilot-sizing.csv`, `pilot-candidates.csv`,
`pilot-timing.csv`.

## Keep the session alive

Cloud runner machines restart when the session sits idle, which kills background jobs. Keep the
session active for the whole run: foreground `sleep 240`, then check the log, repeated, never
ending the turn mid-run. Check the exit status line, not only the tail.

## Stops and relaunch

- If the machine restarts or a pilot dies, remove the partial files it wrote, check
  `git status -s` is empty, and relaunch the same command.
- If a pilot fails with an error, stop and report the traceback to the row thread. Do not retry
  with changed settings.

## Commit and report

After each clean exit, commit exactly the seven files that pilot wrote, with the message
`X54: pilot of few-cluster-floor-<tmle|ltmle>` and the trailers the session gives you, and push to
`claude/x54-part-d`. If `git push` fails server-side ("commit_refs"), use the GitHub `push_files`
tool. Do not open a PR.

Report to the row thread for each pilot: start commit, pilot commit, wall time, the totals rows of
`pilot-timing.csv`, the number of rows in `pilot-failures.csv` by exception class, and each
family's R and predicted reds from `pilot-sizing.csv`.
