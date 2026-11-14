# X54 PR B runner brief: `boundary-node-ltmle` (S-i), cloud

Row X54 part (i). Design review `rows/X54/design-review-b.md` (verdict after its Confirmation
section: run). Declared readings: `rows/X54/plan.md` rev 3.1 section 5.5 and 5.8, and the
docstrings of `tests/canonical/boundary_node_ltmle/regenerate.py`.

This brief is mechanical. Do not change code, thresholds, seeds, tests or artifacts, and do not
rerun the study to change a result. Report every result, green or red, to the row thread
"Add few-cluster intervals for TMLE".

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/x54-part-b`, declaration commit
  `6c94eeab0365f207c565dde5cb9d23d440fc5039`. Check out that commit on the branch (HEAD must equal
  the pushed upstream). Build a venv: `uv venv --python 3.13 && uv pip install -e ".[dev]"`, and
  check that `cleverly.__file__` points into the checkout.
- `git status -s` must be empty before the run.

## Environment and command

Earlier runs are superseded: 03e75140 stopped on an IRLS error; 91cb39ae ran (artifacts cbbd634c) and was redeclared after its control clause compared the wrong groups. This run overwrites those artifacts. Run `nproc --all` and use its value for `--jobs`. From the repo root:

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    .venv/bin/python -m tests.canonical.boundary_node_ltmle.regenerate --output /tmp/x54-si-out --jobs <nproc>
```

`/tmp/x54-si-out` must not exist or be empty. Declared runs accept only `--output`, `--jobs` and
`--fresh`. Expected: about 0.5 CPU-h of fitting plus analysis bootstraps; roughly 15 to 45 minutes
wall on 4 cores. Declared budget 6 CPU-h.

Run it in the background with output redirected to a log (`> /tmp/x54-si.log 2>&1; echo "exit $?" >> /tmp/x54-si.log`).

## Keep the session alive

Cloud runner machines restart when the session sits idle, which kills background jobs. Keep the
session active for the whole run: foreground `sleep 240` then check the log, repeated, never ending
the turn mid-run. Check the exit status line, not only the tail.

## Stops and relaunch

- If the machine restarts or the run dies, move any untracked files it wrote under
  `tests/canonical/boundary_node_ltmle/` out of the tree, check `git status -s` is empty, and
  relaunch the same command with a new empty `--output`. Completed checkpoints are reused; confirm
  that in the log.
- If the run fails with an error (not a red verdict), stop and report the traceback to the row
  thread. Do not retry with changed settings.

## Commit and report

After a clean exit, commit exactly the files the run wrote into the tree (artifacts under
`tests/canonical/boundary_node_ltmle/` and any generated pages it rewrites), with the message
`X54: run boundary-node-ltmle (declared rerun, rev 3.3)` and the trailers the session gives you, and push to
`claude/x54-part-b`. If `git push` fails server-side ("commit_refs"), use the GitHub `push_files`
tool. Do not open a PR.

Report to the row thread: start commit, artifact commit, wall time, failed or lost replications,
and the verdict lines the run prints (passed and failed cells, and any red rows by owner).
