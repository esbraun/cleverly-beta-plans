# X54 PR D runner brief: `few-cluster-floor-tmle` (S-a) and `few-cluster-floor-ltmle` (S-b)

This brief covers roadmap row X54 parts (a), (b) and (c).

- Design review: `rows/X54/design-review-d.md`. The re-confirmation of `5d9688b3` (bdb5155)
  came back "confirm". Its two pre-run notes are fixed in `8799b746` and `a28732b7`.
- Declared readings: `rows/X54/plan.md` rev 3.7, `rows/X54/postpilot-d.md`, and the docstrings
  of both `regenerate.py` files.

This brief is mechanical. Do not change code, thresholds, seeds, tests or artifacts. Do not
rerun a study to change its result. Report every result, green or red, to the row thread
"Add few-cluster intervals for TMLE".

## Where and how much

Run both studies on the local queue, one after the other: S-a first, then S-b.

| study | projected CPU-h | declared CPU-h | stop above (1.25x) | wall on 16 cores |
| --- | --- | --- | --- | --- |
| S-a | 42.9 | 60 | 75 | about 3 h |
| S-b | 13.3 | 22 | 27.5 | about 1 h |

If a study's projected total, measured from its own progress, passes its stop, halt it and
report to the row thread.

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/x54-part-d`, declaration commit `a28732b7`.
- HEAD must equal the pushed upstream (the queue's run guard), and `git status -s` must be
  empty before each study.
- Use the queue's usual environment, with single-thread BLAS (`OMP_NUM_THREADS`,
  `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and
  `NUMEXPR_NUM_THREADS` all set to 1).

## Commands

Run from the repo root. Each `--output` must name a new, empty directory. Declared runs
accept only `--output`, `--jobs` and `--fresh`.

```text
python -m tests.canonical.few_cluster_floor_tmle.regenerate --output <out-a> --jobs 16
python -m tests.canonical.few_cluster_floor_ltmle.regenerate --output <out-b> --jobs 16
```

## Stops and relaunch

- If the run dies or the machine restarts, relaunch the same command with the same `--output`
  and without `--fresh`. The driver reuses its checkpoints.
- If the run fails with an error (not a red verdict), stop and report the traceback. Do not
  retry with changed settings.

## Commit and report

After each clean exit, commit exactly the files that study wrote into the tree: the artifacts
under its `tests/canonical/few_cluster_floor_*/` directory and any generated pages it
rewrites. Use the message `X54: run <slug> (declared run)` with your session's trailers, and
push to `claude/x54-part-d`. Do not open a PR.

Report to the row thread:

- the start commit and the artifact commit;
- the wall time and CPU-h;
- the lost replications, by cause;
- the verdict lines the run prints: passed and failed cells, the declared route for each
  family (floor, defect suspect, redeclaration), and each red row with its reading.
