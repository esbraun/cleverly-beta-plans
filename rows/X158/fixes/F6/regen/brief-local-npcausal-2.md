# X158-F6 local brief: regenerate `dose-response-npcausal`, rerun 2

**Supersedes `brief-local-dose-response.md` (12-11).** The first run (results `04455efb` on
`claude/x158-f6-regen-results`) found 2 red SE cells; the fix is the score-weight cap
(`../npcausal-triage/README.md`). The local queue runs only `dose-response-npcausal`, at the new
pinned commit below. `dose-response` runs in the cloud per `brief-cloud-dose-response-2.md`: skip
the first command under Runs. Results go to `claude/x158-f6-regen2-results`; fetch it first if
the cloud run already pushed, and add your commit on top. Delete the old run's scratch and its
`~/.cache/cleverly/runs/dose-response-npcausal*` cache before starting (the commit is in the key,
so nothing would be reused).

PRIORITY: fix study, gates release 0.2.11 (audit fix X158-F6).

**Placement (guide "Where a study runs"): local Study queue.**

- `dose-response`: about 110 cloud core-hours, measured one fit at a time on a 4-core cloud
  container at this commit. Per replicate: primary 48 s, band 12 s, calibration 9 s. Work: primary
  4,000 reps, band and calibration families 8,000 each, robustness 800 per cell.
  - Cloud estimate: at least 27 hours on one 4-core runner. The declared run has no shard flag, so
    one runner would be over 24 hours.
  - Local estimate: about 8 to 12 hours at 14 workers.
  - Local wins.
- `dose-response-npcausal`: about 50 R CPU-hours plus 3 Python CPU-hours. The R reference has to
  run locally (cloud R is blocked), and the declared run's reference cache key includes the
  commit, so R reruns. The last run took 11.7 hours wall at 8 workers. Expect about 7 to 9 hours
  at 14 workers.
- The runs need about 0.7 GB per worker (measured peak for an n = 8,000 fit), so memory does not
  bind.

Run them one after the other, `dose-response` first. If the queue must split them, `dose-response`
gates the release PR and `dose-response-npcausal` may follow.

Scratch (delete at job end): `<scratch>/f6-dr`, `<scratch>/f6-drnp` (outside the repository) and
`~/.cache/cleverly/runs/dose-response*`.

Do not change code, thresholds, seeds, tests or declarations. Do not rerun to change a result.

## Commit

Use cleverly-tmle `d04af48c35f5f27587d864a1c52791e950df2aec` on the pinned branch
`claude/x158-f6-regen2`. It stays at this commit, so never commit into it during the runs. This is
not the MSM pin `claude/x158-f6-run` (dd485959). This commit adds the score-weight cap and the
window-row guard.

Setup:

1. `git fetch origin claude/x158-f6-regen2 && git checkout -B claude/x158-f6-regen2 origin/claude/x158-f6-regen2`.
2. Confirm `git rev-parse HEAD` is the commit above. If it is not, stop and ask the row thread.
3. Refresh the venv: `uv pip install -e ".[dev]"`. This commit carries the scikit-learn 1.10 port,
   so there is no `<1.10` cap.
4. Set every thread variable to 1, because the declared run refuses otherwise: `OMP_NUM_THREADS`,
   `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and `NUMEXPR_NUM_THREADS`.
5. Record the versions in the report:

```bash
python -c "import platform,numpy,scipy,pandas,sklearn; print(platform.python_version(), numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
```

## Runs

The declared form takes only `--output`, `--jobs` and `--fresh`. The tree must be clean, with
`HEAD` equal to its pushed upstream. Never pass `--fresh`: a restart resumes from
`~/.cache/cleverly/runs/<slug>/`.

```bash
python -m tests.canonical.dose_response.regenerate --output <scratch>/f6-dr --jobs 14
python -m tests.canonical.dose_response_npcausal.regenerate --output <scratch>/f6-drnp --jobs 14
```

The second command builds or uses the npcausal docker image from
`tests/canonical/npcausal_incremental`, as in the last local run.

Exit 0 means every gate passed. A non-zero exit can still be a complete run with red cells:
`dose-response` declares its red-cell readings in `regenerate.py`. Either way, keep the outputs and
report.

After any restart (machine, session or queue), rerun the same command. It prints that it reused
checkpointed replicates.

## Results

For each run that completes:

1. Copy everything the run wrote in its output folder over `tests/canonical/dose_response/` or
   `tests/canonical/dose_response_npcausal/`. That includes `run.log`, the manifest, the CSVs and
   the parquet files.
2. Commit them on a new branch `claude/x158-f6-regen2-results` from the commit above. Use
   `git add -f` for any ignored file. Push.
3. Do not open a PR. The row thread merges the results into its branch and opens the PR.

## Report

Send one report per finished run to the row thread "Implement X158-F6 dose-curve fix". Include:

- the exit code and wall time;
- the `run.log` tail (gate lines and any red cells);
- the results branch commit;
- the five recorded versions.

A run that fails twice at the same point: push what exists and report the `run.log` tail. Do not
relaunch it with other options.
