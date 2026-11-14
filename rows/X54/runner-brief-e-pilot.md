# X54 PR E runner brief: 400-draw pilot of `few-cluster-adaptive-learners` (S-h), cloud

Row X54 part (h). Design review `rows/X54/design-review-e.md` (verdict: fix then run; finding B1
asked for this pilot before the declaration is fixed). Moved from the local queue to the cloud on
2026-11-14 because Fix-3 holds the local machine for about 30 h.

This brief is mechanical. Do not change code, seeds, tests or artifacts. Report every result to
the row thread "Add few-cluster intervals for TMLE".

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/x54-part-e`, commit
  `dd8ed2c7`. HEAD must equal the pushed upstream. Build a venv:
  `uv venv --python 3.13 && uv pip install -e ".[dev]"`, and check that `cleverly.__file__`
  points into the checkout. `git status -s` must be empty before the run.

## Environment and command

Run `nproc --all` and use its value for `--jobs`. From the repo root:

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    .venv/bin/python -m tests.studies.few_cluster_adaptive_pilot --output "$HOME/x54-pilot-out" --jobs <nproc>
```

Run it in the background with output redirected to a log
(`> "$HOME/x54-pilot.log" 2>&1; echo "exit $?" >> "$HOME/x54-pilot.log"`).

It fits 38 fits x 400 draws, writes one checkpoint per 20-draw chunk under
`$HOME/x54-pilot-out/chunks/`, and resumes from existing checkpoints when relaunched with the same
`--output`. Expected cost about 20 to 24 CPU-h, so about 5 to 6.5 h wall on 4 cores.

## Keep the session alive and back up checkpoints

Cloud runner machines restart when the session sits idle, which kills background jobs. Keep the
session active for the whole run: foreground `sleep 240`, then check the log, repeated, never
ending the turn mid-run. Check the exit status line, not only the tail.

About every 60 minutes, back up the checkpoints so a lost container does not lose them: copy
`$HOME/x54-pilot-out/chunks/` into a separate clone or worktree on branch
`claude/x54-part-e-pilot-chunks` (create it from `dd8ed2c7` the first time), commit with message
`X54: pilot checkpoints (backup)` and push to that branch only. Never commit checkpoints to
`claude/x54-part-e`.

## Stops and relaunch

- If the run dies or the machine restarts, restore `chunks/` from the backup branch if the output
  directory is gone, then relaunch the same command with the same `--output`. Confirm in the log
  that completed chunks were reused.
- If the run fails with an error (not a machine restart), stop and report the traceback to the
  row thread. Do not retry with changed settings.

## Commit and report

After a clean exit, copy `pilot.csv.gz` and `pilot.json` from the output directory into
`tests/canonical/few_cluster_adaptive_learners/` (overwriting any file of the same name there),
commit only those two files with the message
`X54: add the 400-draw pilot of few-cluster-adaptive-learners` and the trailers the session gives
you, and push to `claude/x54-part-e`. If `git push` fails server-side ("commit_refs"), use the
GitHub `push_files` tool. Do not open a PR. Leave the backup branch in place.

Report to the row thread: start commit, pilot commit, wall time, CPU seconds from `pilot.json`,
and any fit or draw that raised or was lost.
