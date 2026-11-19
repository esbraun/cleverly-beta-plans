# X54 PR D cloud runner brief: `few-cluster-floor-tmle` (S-a) and `few-cluster-floor-ltmle` (S-b)

This brief is the cloud form of `rows/X54/runner-brief-d.md`. Same declaration, same commands.
Use two runner threads, one per study, so the two run in parallel:

| study | runner | projected CPU-h | stop above | wall on 4 cores |
| --- | --- | --- | --- | --- |
| S-a `few-cluster-floor-tmle` | 1 | 42.9 | 75 | about 11 h |
| S-b `few-cluster-floor-ltmle` | 2 | 13.3 | 27.5 | about 3.5 h |

The design review re-confirmed the declaration (`rows/X54/design-review-d.md`, bdb5155). Its
pre-run notes are fixed in `8799b746` and `a28732b7`.

This brief is mechanical. Do not change code, thresholds, seeds, tests or artifacts. Do not
rerun a study to change its result. Report every result, green or red, to the row thread
"Add few-cluster intervals for TMLE".

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/x54-part-d`, declaration commit `a28732b7`.
  HEAD must equal the pushed upstream when you start. If the branch holds another runner's
  result commit on top of `a28732b7`, that is fine. Check it with `git diff --stat a28732b7 HEAD`:
  it must touch only the other study's `tests/canonical/few_cluster_floor_*/` directory.
- Build a venv with `uv venv --python 3.13 && uv pip install -e ".[dev]"`. Check that
  `cleverly.__file__` points into the checkout. `git status -s` must be empty.

## Command

Run `nproc --all` and pass its value as `--jobs`. From the repo root, for your study only:

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    .venv/bin/python -m tests.canonical.few_cluster_floor_tmle.regenerate --output /tmp/x54-sa-out --jobs <nproc>
```

For S-b, use `few_cluster_floor_ltmle` and `/tmp/x54-sb-out`. On the first launch the output
directory must be new or empty. Declared runs accept only `--output`, `--jobs` and `--fresh`.
Run it in the background and redirect its output to a log:
`> /tmp/x54-run.log 2>&1; echo "exit $?" >> /tmp/x54-run.log`.

## Keep the session alive

A cloud runner machine restarts when its session sits idle, and the restart kills background
jobs. Keep the session active for the whole run:

- Run a foreground `sleep 240`, then check the log, and repeat. Never end the turn mid-run.
- Check the exit status line, not only the tail of the log.
- Every 3 hours, send the row thread one line with progress and the projected total.

If the projected total passes your study's stop, halt the run and report.

## Stops and relaunch

- If the machine restarts or the run dies, relaunch the same command with the same `--output`
  and without `--fresh`. The driver reuses its checkpoints when the container kept them, and
  `run.log` records what it reused. If the checkpoints are gone, the run starts over. Say which
  happened in your report.
- If the run fails with an error (not a red verdict), stop and report the traceback. Do not
  retry with changed settings.

## Commit and report

After a clean exit:

1. Commit exactly the files your study wrote into the tree: its
   `tests/canonical/few_cluster_floor_*/` artifacts and any generated pages it rewrites.
   Message: `X54: run <slug> (declared run)`, with your session's trailers.
2. Run `git pull --rebase origin claude/x54-part-d`, since the other runner may have pushed.
   Then push to `claude/x54-part-d`.
3. If `git push` fails server-side ("commit_refs"), use the GitHub `push_files` tool. Do not
   open a PR.

Report to the row thread:

- the start commit and the artifact commit;
- wall time and CPU-h;
- lost replications by cause;
- the verdict lines the run prints: passed and failed cells, the declared route for each
  family (floor, defect suspect, redeclaration), and each red row with its reading.
