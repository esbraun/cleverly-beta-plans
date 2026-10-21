# X39 study runners: briefs for two run-only threads

Owner: the X39 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9R15osTMZjXaQYj4PZf8Y4Z). Runners only run
and hand back. They make no code change, no commit to cleverly-tmle, and no judgment call. On any
error not listed below, the runner stops and reports it to the X39 thread through the coordinator.

| runner | studies, in order | CPU-h (cost model) |
| --- | --- | --- |
| A | S2 `long_horizon_categorical_ltmle` | about 570 |
| B | S3 `long_horizon_sdr`, then S1 `long_horizon_ltmle` | about 480 (S3 calibration R 8,000) |

Each study runs whole in one container. The primary phase cannot be split, and one container per
study needs no checkpoint merge.

## Setup (both runners)

```bash
cd /home/claude/cleverly-tmle
git fetch origin claude/project-thread-qy2g99
git checkout --detach 7c656fc1   # never any other commit
git status -s                    # must print nothing; the run key hashes the tree
uv pip install -e ".[dev]"       # or the repo's documented install, once
mkdir -p /home/claude/x39-run
```

`7c656fc1` is the declaration commit on cleverly-tmle branch `claude/project-thread-qy2g99`.

## Run command (one per study)

`STUDY` is `long_horizon_categorical_ltmle` (S2), `long_horizon_sdr` (S3) or `long_horizon_ltmle` (S1).

```bash
cd /home/claude/cleverly-tmle && OMP_NUM_THREADS=1 PYTHONPATH=. \
  python -m tests.canonical.STUDY.regenerate \
  --jobs 4 --keep-cache \
  --cache /home/claude/x39-run/cache-STUDY \
  --output /home/claude/x39-run/out-STUDY \
  >> /home/claude/x39-run/STUDY.log 2>&1
```

- Run it as a tracked Bash `run_in_background` task with the 2-hour timeout (7200000 ms). Do not
  use `setsid`, `nohup` or `&`.
- When the task ends with a non-zero exit, or at the 2-hour limit, relaunch the same command. The
  run resumes from its checkpoints. Before each relaunch, check `git status -s` prints nothing.
  The output goes outside the tree, so it should stay clean.
- After a relaunch, check that the log reuses the same scratch path. If the log names a new
  scratch path, stop and report.
- Keep a `send_later` check-in of about 35 minutes. At each check-in, relaunch the run if it is
  not running, then re-arm the check-in.
- Never pass `--fresh`, `--replicates`, `--skip-properties` or `--allow-failures`.
- At each check-in, refresh the thread status with the last progress line of the log. Do not reply
  to the user for progress.

A study is done when the command exits 0 and `/home/claude/x39-run/out-STUDY` holds the study
files (`manifest.json` among them).

## Hand-back

When a study is done:

```bash
cd /home/claude/x39-run && zip -qr out-STUDY.zip out-STUDY STUDY.log
cd /home/claude/cleverly-beta-plans && git fetch origin main
git checkout -B BRANCH origin/main   # BRANCH is your session's designated plans branch
mkdir -p _x39/results && cp /home/claude/x39-run/out-STUDY.zip _x39/results/
git add -f _x39/results/out-STUDY.zip
git commit -m "X39 results: STUDY at 7c656fc1"
git push -u origin BRANCH
```

Then send the X39 thread, through the coordinator, one line: the study, the branch name, the exit
code and the last 20 lines of the log. A zip above 90 MB goes up in parts (`zip -s 90m`).

Runner B starts S1 with the same setup after S3 is handed back. Keep both caches until the X39
thread says the results are registered.

## Stop and report (no retry)

- The same error ends two runs in a row.
- The log says the declared failure bound is exceeded.
- `git status -s` is not empty and the cause is not under `/home/claude/x39-run`.
- The disk is full. Delete nothing under `/home/claude/x39-run/cache-*`.
