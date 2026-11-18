# X54 PR C runner brief: `few-cluster-fold-variance` (S-e), cloud

Row X54 part (e). Design review `rows/X54/design-review-c.md` (Confirmation: every finding fixed;
c-M1 closed as written at declaration `76d8b965`). Declared readings: `rows/X54/plan.md` rev 3.5
sections 5.3, 5.8 and 5.9, and the docstrings of
`tests/canonical/few_cluster_fold_variance/regenerate.py`.

This brief is mechanical. Do not change code, thresholds, seeds, tests or artifacts, and do not
rerun the study to change a result. Report every result, green or red, to the row thread
"Add few-cluster intervals for TMLE".

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/x54-part-c`, declaration commit
  `76d8b965b704daaab03646865fd78d402480dce1`. HEAD must equal the pushed upstream.
- Build a venv: `uv venv --python 3.13 && uv pip install -e ".[dev]"`, and check that
  `cleverly.__file__` points into the checkout. `git status -s` must be empty before the run.

## Environment and command

Run `nproc --all` and use its value for `--jobs`. From the repo root:

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    .venv/bin/python -m tests.canonical.few_cluster_fold_variance.regenerate --output /tmp/x54-se-out --jobs <nproc>
```

`/tmp/x54-se-out` must not exist or be empty. Declared runs accept only `--output`, `--jobs` and
`--fresh`. Expected: about 1.5 to 2 CPU-h, so about 35 to 60 minutes wall on 4 cores (the summary
and bootstrap phase is serial). Declared ceiling 20 CPU-h.

Run it in the background with output redirected to a log
(`> /tmp/x54-se.log 2>&1; echo "exit $?" >> /tmp/x54-se.log`).

## Keep the session alive

Cloud runner machines restart when the session sits idle, which kills background jobs. Keep the
session active for the whole run: foreground `sleep 240`, then check the log, repeated, never
ending the turn mid-run. Check the exit status line, not only the tail.

## Stops and relaunch

- If the machine restarts or the run dies, move any untracked files it wrote under
  `tests/canonical/few_cluster_fold_variance/` out of the tree, check `git status -s` is empty,
  and relaunch the same command with a new empty `--output`. Reuse of completed checkpoints, if
  the driver has them, shows in the log.
- If the run fails with an error (not a red verdict), stop and report the traceback to the row
  thread. Do not retry with changed settings.

## Commit and report

After a clean exit, commit exactly the files the run wrote into the tree (artifacts under
`tests/canonical/few_cluster_fold_variance/` and any generated pages it rewrites), with the
message `X54: run few-cluster-fold-variance (declared run, rev 3.5)` and the trailers the session
gives you, and push to `claude/x54-part-c`. If `git push` fails server-side ("commit_refs"), use
the GitHub `push_files` tool. Do not open a PR.

Report to the row thread: start commit, artifact commit, wall time, failed or lost replications,
and the verdict lines the run prints (passed and failed cells, the declared route for each
configuration, and any red rows by owner and reading).
