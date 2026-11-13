# Fix-6 runner A: multi-arm and n=1,500 binary records (cloud)

PRIORITY: fix study

Row Fix-6 (DR-TMLE bias when only one nuisance is correct; TRACKER row 50). Design review:
`rows/Fix-6/design-review.md` (verdict: queue after fixes; the fixes are in the commit below).
Declared readings: `rows/Fix-6/plan.md` rev 2.6 and the study modules' docstrings.

This brief is mechanical. Do not change code, thresholds, budgets, seeds, tests or artifacts,
and do not rerun a study to change a result. Report every result, green or red, to the Fix-6 row
thread (the coordinator gives you its link).

## Checkout

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-f0dx8m`, declaration commit
  `9ace1a3c5f8192c5ebf232408b27e91fd5ef0b72`. Set up the environment as the repo's README says
  (`uv sync --locked --extra dev`) and check that `cleverly.__file__` points into this checkout.
- Check `git status -s` is empty and `git rev-parse HEAD @{u}` prints the same commit twice. The
  run guard refuses otherwise.
- No R comparator and no container: these runs are Python only.

## Environment

Set in the shell for every run (the run guard refuses if any is not 1):

```text
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

Jobs: `--jobs $(nproc --all)`. Declared runs accept only `--output`, `--jobs` and `--fresh`; do
not pass anything else, and do not pass `--fresh` unless this brief says so.

## Runs, one at a time, in this order

Run from the repo root. Give each run a new empty `--output` directory outside the repo.

| order | study | command | budget | expected wall (4 cores) |
| ---: | --- | --- | --- | --- |
| 1 | `multi-arm-drtmle-foldwise` (gated) | `python -m tests.canonical.multi_arm_drtmle_foldwise.regenerate --output <scratch>/ma --jobs $(nproc --all)` | 0.6 CPU-hours | 10 to 20 min |
| 2 | `drtmle-foldwise-n1500` (gated; RM18 acceptance) | `python -m tests.canonical.drtmle_foldwise_n1500.regenerate --output <scratch>/n1500 --jobs $(nproc --all)` | 7.9 CPU-hours | 2 to 2.5 h |

Run 2 starts from the commit that holds run 1's artifacts. It also writes the ungated
`pooled-displacement.csv` beside its artifacts; commit it with the rest.

## Keepalive

The cloud machine restarts when the session sits idle, which kills background jobs. Start each
run in the background with its output redirected to a log
(`nohup python -m ... > <scratch>/<name>.log 2>&1 &`, recording the PID), then keep the session
active for the whole run with foreground sleep-and-check polling every few minutes (for example
`sleep 240; tail -n 3 <log>; kill -0 <PID>`). Never end your turn while a run is going. When the
process exits, read its exit status (`wait`, or the last lines of `run.log`), not only a tail.

## Exit status 1 after a red gate is a verdict

A gated study whose verdict fails still writes every artifact, the manifest and `run.log`,
copies them into `tests/canonical/<dir>/`, and then exits 1 with the failing cells named. That
is a result, not an error: commit and push it like a green run and report the failing cells.
Only a traceback before the copy (no `manifest.json` written) is an error.

## Stops and relaunch (checkpoints)

A declared run keeps checkpoints in its scratch directory; the driver prints the scratch and
checkpoint paths at start, so put them in your report. If the machine restarts or the run dies:

1. The relaunch trap: the run may already have written primary artifacts into
   `tests/canonical/<dir>/` before its property phase ended, and the run key hashes the tree. Move
   those untracked or modified files out of the tree (`git status -s` lists them; `git stash -u`
   or move them to scratch; restore tracked files with `git checkout -- tests/canonical/<dir>`),
   and check `git status -s` is empty.
2. Relaunch the same command with a **new empty** `--output` and the same jobs.
3. Confirm in the new `run.log` that the completed phases and replicates are reused from
   checkpoints. If nothing is reused, stop and report rather than run again from scratch.

If a run fails with an error (not a red verdict), stop and report the traceback and log path to
the row thread. Do not retry with changed settings.

## Commit and push

After each run exits, commit exactly the files that run wrote into the tree (artifacts,
`manifest.json` and `run.log` under `tests/canonical/<dir>/`, and any generated page it rewrote)
with the message `Fix-6: regenerate <study> (declared run)` and the commit trailers your
harness gives you. Push to `claude/project-thread-f0dx8m` with
`git push -u origin claude/project-thread-f0dx8m` (retry network errors up to 4 times). If the
push fails server-side ("commit_refs"), push the same files with the GitHub `push_files` tool.
Do not open a pull request. If the branch moved upstream since your checkout (the row thread may
push code), fetch, rebase your artifact commit on top, and push; the artifacts are new files, so
there should be no conflict. Start the next run only from a clean tree whose HEAD equals the
pushed upstream.

## Report

For each study: the start commit, the artifact commit, wall time, scratch and checkpoint paths,
failed replications, and the verdict lines the run prints (passed and failed cells, exit status).
Send it to the row thread when everything in this brief is done, or at the first error.
