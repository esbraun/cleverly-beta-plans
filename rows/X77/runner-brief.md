# X77 runner brief: `mtp-pricing-censored`

Mechanical. Run exactly this; change no code, threshold, seed, test or artifact, and never rerun to change a result.

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-hkp7cr`, commit `f860021cd4b916ed21909c6af1c66e7997fd6c88`. The run guard needs HEAD equal to the pushed upstream and a clean tree: check out the branch, confirm `git rev-parse HEAD` equals the commit above and `git status -s` is empty. If the branch head has moved, report and stop.
- Budget: about 5.6 CPU-hours (calibration 2 x 10,800 cross-fitted fits at about 0.6 s (LTMLE) and 1.0 s (SDR); necessity 2 x 1,000 paired fits; primary 2 x 1,000 single-fold fits). About 1.5 hours on 4 cores.
- Environment, before every command:
  ```
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  JOBS=$(nproc --all)
  ```
- Command (declared run form; takes `--output`, `--jobs`, `--fresh` only):
  ```
  OUT=$(mktemp -d /tmp/x77-run-XXXX)
  nohup .venv/bin/python -m tests.canonical.mtp_pricing_censored.regenerate --output "$OUT" --jobs "$JOBS" > /tmp/x77-run.log 2>&1 &
  ```
  It writes the artifacts, `manifest.json` and `run.log` into `$OUT` and copies them into `tests/canonical/mtp_pricing_censored/` at the end. The R `lmtp` comparator is pending: no reference process runs.
- Keepalive: cloud runner machines restart when a session sits idle, killing background jobs. Keep the session active for the whole run with foreground sleep-and-check polling every few minutes (`tail -3 /tmp/x77-run.log; ps aux | grep regenerate`); never end the turn mid-run.
- Checkpoints and relaunch: the run keeps checkpoints in `~/.cache/cleverly/runs/mtp-pricing-censored/<key>`. After a stop, rerun the same command with a new empty `--output`; `run.log` records what it reused. Relaunch trap: the driver may have written primary artifacts into `tests/canonical/mtp_pricing_censored/` before the property phase ended, and the run key hashes the tree. Before relaunching, move any untracked files there out of the tree, check `git status -s` is empty, and confirm the log reuses the cached phase.
- Results: commit every file the run wrote under `tests/canonical/mtp_pricing_censored/` (artifacts, `manifest.json`, `run.log`) on the same branch with message "mtp-pricing-censored: declared run at f860021c", push to `claude/project-thread-hkp7cr`. If `git push` fails server-side ("commit_refs"), push the files with the GitHub `push_files` tool. Do not open a PR.
- Report to the X77 row thread: the commit, wall time, the scratch and checkpoint paths, the last 40 lines of the log, and whether the driver raised. A gated red row or a raised error is reported as is; the row thread reads it.
