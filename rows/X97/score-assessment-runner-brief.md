# X97 runner brief: `score-assessment` declared run (cloud)

Run-only brief for a runner thread. Follow it exactly. Make no design judgment: do not change code,
thresholds, seeds, tests or artifacts, and do not rerun to change a result. Report back to the
thread "Add paired risk comparison of CATE scores" (the X97 row thread), which reads and
registers the result.

Not a fix study (no PRIORITY header). Budget: about 4.1 CPU-hours, about 1.0 to 1.2 h wall on
4 cores, plus a few minutes of bootstrap after the last fit.

## 1. Setup

```bash
cd /home/user/cleverly-tmle      # or wherever the repo is cloned
git fetch origin claude/x97-score-assessment-run
git checkout -B claude/x97-score-assessment-run origin/claude/x97-score-assessment-run
git branch --set-upstream-to=origin/claude/x97-score-assessment-run
git rev-parse HEAD               # must print 804cfea970f9c8b7d48a71952d2354f0cd79ef6d
git status -s                    # must print nothing
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"
```

The run guard refuses unless HEAD equals the pushed upstream of the same branch name and the tree is
clean. If either check fails, stop and report.

## 2. Run

```bash
mkdir -p /tmp/x97-sa-out-1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nohup .venv/bin/python -m tests.canonical.score_assessment.regenerate \
    --output /tmp/x97-sa-out-1 --jobs $(nproc --all) > /tmp/x97-sa-stdout-1.log 2>&1 &
echo $! > /tmp/x97-sa.pid
```

Do not pass `--replicates` or `--fresh`. Record the "run scratch: ..." line from the stdout log
(the run cache, under `~/.cache/cleverly/runs/score-assessment/<key>/`).

**Keepalive (required).** Cloud runner machines restart when a session sits idle, which kills
background jobs. Keep the session active for the whole run with foreground sleep-and-check polling
every few minutes (for example, check the PID, `tail -n 5 /tmp/x97-sa-stdout-1.log` as its own
command, and the checkpoint count). Never end your turn while the run is going.

## 3. Relaunch after a stop or restart

1. A run writes primary artifacts into `tests/canonical/score_assessment/` before its property
   phase ends, and the run key hashes the tree. Move every untracked or modified file under
   `tests/canonical/score_assessment/` out of the repo (for example to `/tmp/x97-sa-moved-N/`),
   then confirm `git status -s` prints nothing.
2. Relaunch the same command with a NEW empty output dir (`/tmp/x97-sa-out-2`, then `-3`, ...) and
   a new stdout log (`/tmp/x97-sa-stdout-2.log`, ...). Never `--fresh`.
3. Confirm reuse: `run.log` must say "resumed from <scratch>, reused the Python phase", and the
   stdout log must show "reusing the cached Python phase in <scratch>" and
   "cleverly-score-assessment-tmle/properties: reusing N checkpointed replicates". If the scratch
   is refused as written under a different key, stop and report.

## 4. Read the outcome

- **Pass:** exit 0, with "wrote N artefacts and a manifest to ..." and "copied N files ...".
- **Fail:** non-zero exit with `RuntimeError: <name> gates failed:` and a table per gate. The
  artifacts are still copied. Do not interpret or classify the reds; report them.

Either way, list the red cells: rows of `tests/canonical/score_assessment/properties.csv` with
`passed` or `property_passed` False, and rows of `performance-tests.csv` with `passed` False.

## 5. Commit and push the results

The run copies these into `tests/canonical/score_assessment/`: `replicates.parquet`,
`summary.csv`, `equivalence.csv`, `performance-tests.csv`, `property-replicates.parquet`,
`properties.csv`, `comparison.csv`, `manifest.json`, `run.log`.

`declared_run.publish_run` does not copy `property-failures.csv`,
`property-failure-accounting.csv` or `property-failure-witnesses.parquet`, which exist only if a
property fit failed but are hashed in the manifest. If any of them is in the final `--output`
dir, copy it into `tests/canonical/score_assessment/` by hand.

```bash
git ls-files --eol tests/canonical/score_assessment/   # text files must be LF
git add tests/canonical/score_assessment/
git commit -m "Register the score-assessment declared run (X97)"   # plus your harness trailers
git push -u origin claude/x97-score-assessment-run
```

Commit exactly the files in `tests/canonical/score_assessment/`. Never commit the output dir, the
run cache, checkpoints or anything outside that directory, and never hand-edit `manifest.json`.
If `git push` fails server-side ("commit_refs"), push the same files with the GitHub `push_files`
tool to `claude/x97-score-assessment-run`. Do not open a PR. Keep the run cache and output dirs.

## 6. Report

Message the X97 row thread with: the result commit SHA, pass or fail, the exit code, the wall time,
every red cell (study, group, row, value, threshold), the run-scratch path, and whether any
relaunch happened (with the reuse lines).
