# Fix-4 runner brief: five regenerations on the local queue

PRIORITY: fix study

Queue item 57. Row Fix-4 (X54 parts (d), (f), (g); owner F28). Design review:
`rows/Fix-4/design-review.md` (queue after fixes; fixes applied at the commit below). Declared
readings: `rows/Fix-4/plan.md` rev 2, section 5, and the study modules' docstrings.

This brief is mechanical. Do not change code, thresholds, seeds, tests or artifacts, and do not
rerun a study to change a result. Report every result, green or red, to the row thread "Fix
clustered intervals".

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-91h5zs`, declaration commit
  `2d70b571cb99950dadfbbd520937c85cff8f023b`. Use a fresh worktree with its own `.venv`
  (`uv venv --python 3.13` and `uv sync --locked --extra dev`), and check that `cleverly.__file__`
  points into that worktree.
- Check `git status -s` is empty, HEAD equals the pushed upstream, and `git ls-files --eol` shows
  LF for `tests/` inputs.
- Docker must be running with the image `cleverly-ltmle-reference:1.3-0` available (S2 runs its R
  `ltmle` phase in the same invocation).

## Environment

Set in the shell for every run:

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

Jobs: `nproc --all` (16 on this machine). Declared runs accept only `--output`, `--jobs` and
`--fresh`; do not pass `--cache` or `--reference-jobs`.

## Runs, one at a time, in this order

Run from the worktree root. Give each run a new empty `--output` directory outside the repo. After
each run finishes, commit exactly the files that run wrote into the tree (artifacts under
`tests/canonical/<dir>/` and generated pages it rewrites), with the message
`Fix-4: regenerate <study> (declared run)` and the usual trailers, push to
`claude/project-thread-91h5zs`, and only then start the next run from the new HEAD. Record the
commit each run started from.

| order | study | command | expected wall (16 cores) |
| ---: | --- | --- | --- |
| 1 | S1 `clustered-unequal-cvtmle` | `python -m tests.canonical.clustered_unequal_cvtmle.regenerate --output <scratch>/s1 --jobs 16` | 8 to 12 min |
| 2 | S3 `learned-rule-compositions` (gated) | `python -m tests.canonical.learned_rule_compositions.regenerate --output <scratch>/s3 --jobs 16` | 12 to 15 min |
| 3 | S4 `learned-rule-stacked` (gated) | `python -m tests.canonical.learned_rule_stacked.regenerate --output <scratch>/s4 --jobs 16` | 20 to 25 min |
| 4 | S5 `few-cluster-cross-fitted-ltmle` | `python -m tests.canonical.few_cluster_crossfit_ltmle.regenerate --output <scratch>/s5 --jobs 16` | 3 to 6 min |
| 5 | S2 `clustered-few-cluster-tmle` (Python then R) | `python -m tests.canonical.ltmle_few_cluster.regenerate --output <scratch>/s2 --jobs 16` | 40 to 50 min |

Budget: about 25 CPU-hours, roughly 1.5 to 2 hours wall in total. Run each in the background with
its output redirected to a log, and poll the log every few minutes until it exits; check the exit
status, not a tail of the log.

## Stops and relaunch

- If a run stops (machine sleep, crash), relaunch the same command with a new empty `--output`.
  Before relaunching, move any untracked files the run wrote into `tests/canonical/<dir>/` out of
  the tree, check `git status -s` is empty, and confirm in the log that completed phases are
  reused.
- If a run fails with an error (not a red verdict), stop the queue item and report the traceback to
  the row thread. Do not retry with changed settings.
- If `git push` fails server-side ("commit_refs"), push the files with the GitHub `push_files`
  tool.

## Report

For each study: the start commit, the artifact commit, wall time, failed replications, and the
verdict line the run prints (passed and failed cells). Send it to the row thread when all five are
done, or at the first error.
