# X11 (n2) runner brief: learned-rule-ovb-limits pilot, then the declared run

DRAFT: run nothing until the design review of the study is clean, the limits code is frozen
and merged into the study branch, and the X11 thread names the commit for each stage. The
commit below predates the design-review fixes; the X11 thread replaces it.

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

## Placement

- Work, measured single-thread on the cloud container (6 timed draws per cell, truth harness and
  rule refits included): 3.35 CPU-s per index over the ten cells, measured on the pre-review
  code (to be re-timed on the frozen head). Pilot (400 draws x 10 cells) about 0.4 CPU-h;
  declared run about 3.9 CPU-h property phase + 2.9 CPU-h primary phase (4,000 x 7 gated
  cells) = about 6.8 CPU-h, budget 9 CPU-h with overhead.
- Cloud estimate: one runner on 4 cores. Pilot about 10 min wall; run about 2 to 2.5 h wall;
  plus about 1 h to set up, commit and push. About 3 h to a pushed result in total, not counting
  the design-review wait between stages.
- Local estimate: item 62 finishes about 2026-11-28 19:00 to 21:00Z, then item 63 (about 446
  CPU-h) holds the one local slot for about a day or more; this run would start after it.
- Choice: **cloud**, one runner. The driver has no `--shard` and needs none at this size.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/x11-n2-study`, commit
  `640abbc142e93d918f0d6d97b4e0cb418fb76c41` for stage 1. Stage 2 uses the commit the X11 thread
  names when it hands back after the pilot.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- The run guard needs a clean tree with HEAD equal to its pushed upstream; it refuses to start
  otherwise.
- Seeds are declared in the code (`SEED` and `RESAMPLING_SEED` in
  `tests/studies/learned_rule_ovb_limits.py`); pass no seed.
- Smoke (guide step 3): the X11 thread re-smokes the driver on the frozen head before naming the
  stage 1 commit, and records the command, commit and log here.

## Keepalive (cloud)

Start each command in the background, with output redirected to a log file outside the repo.
Keep the session active for the whole run by polling in the foreground every few minutes: check
the process and the log tail. Never end your turn mid-run. After a restart, relaunch as below.

## Stage 1: sizing pilot (about 0.4 CPU-h)

```
.venv/bin/python -u -m tests.studies.learned_rule_ovb_limits_pilot --raw $HOME/lrovb-pilot --jobs $J > $HOME/lrovb-pilot.log 2>&1
.venv/bin/python -m tests.studies.learned_rule_ovb_limits_pilot --raw $HOME/lrovb-pilot --summarize
```

- Both paths are under `$HOME`, so the pilot's finished cells survive a machine restart.
- The first command writes one `<cell>-0.json` per cell (S1 to S10) into `$HOME/lrovb-pilot`. After
  a stop, rerun the same command: finished cells print "exists; skipped". Delete a cell's file
  only if it is truncated (it fails to parse).
- The second writes `tests/studies/learned_rule_ovb_limits_pilot.csv`.
- Then run `.venv/bin/python -m pytest -q tests/unit/test_learned_rule_ovb_limits_design.py`
  and record the result (the seven pilot checks now run instead of skipping).
- A draw on which a bound refuses its limits is recorded by its refusal keys in the raw file; the
  summary publishes each cell's `refusal_rate`. That is expected output, not a failure.
- On an exception: stop, report the log, and do not delete or rerun anything.
- Commit that one CSV with the message "learned-rule-ovb-limits pilot" and the session trailers,
  and push to `claude/x11-n2-study`. If the push fails with "commit_refs", use GitHub
  `push_files` instead.
- Report to the X11 thread: the commit, the wall time, the design-test result (every failing
  test's message in full; `test_no_gated_row_is_flagged_at_its_pilot_se_ratio` names the cells
  to extend, and `test_no_gated_cell_refuses_its_limits_in_the_pilot_beyond_the_bound` the
  cells that refuse), the `refusal` rows of the CSV, and the log tail. Keep `$HOME/lrovb-pilot`
  until the X11 thread has read the pilot.
- Then wait. Do not extend the pilot on your own: if the thread asks for an extension it gives
  the exact `--scenarios <cells> --start 400` command.

## Stage 2: declared run (about 6.8 CPU-h, budget 9)

After the X11 thread names the commit: `git fetch origin && git checkout claude/x11-n2-study &&
git pull --ff-only`, and check that `git rev-parse HEAD` prints that commit and `git status -s`
is empty (HEAD must equal upstream). If it does not, stop and ask the X11 thread. Then

```
.venv/bin/python -u -m tests.canonical.learned_rule_ovb_limits.regenerate --output $HOME/lrovb-run-1 --jobs $J > $HOME/lrovb-run.log 2>&1
```

- Pass only `--output` and `--jobs`. Never pass `--replicates`, `--allow-failures` or `--fresh`.
- Checkpoints: one per finished replicate under `~/.cache/cleverly/runs/<resume key>/checkpoints`.
  The driver prints both paths; record them in your report.
- The run stops by design (an exception in the log) when a limit read at its own SE, clamped at
  its point end where the package clamps it, misses the reported one by more than 1e-10
  (`HarnessMismatch ... not the reported`), when a fold rule refit differs from the stored one,
  when a scale ordering `nu_n <= nu_bar_n` or `nu2_sup <= M` fails, when a cell's estimate reads
  an unexpected support label, or when every leading replicate of a cell fails
  (`SystematicFailure`). Report it as a failure below; do not relaunch.
- A limit refusal does not stop the run: it is recorded (`LimitRefused` in
  `property-failures.csv` or the primary `failures.csv`, with the refusal key, for example
  `fold_norm`, `fold_norm_mechanism` or `fold_norm_precision`). A cell over the failure bound is
  red under "failure accounting" and the run then ends with "gates failed"; commit the files and
  report, as for any red gate.
- To relaunch after a machine stop: move any untracked files the run wrote in
  `tests/canonical/learned_rule_ovb_limits/` out of the tree, check that `git status -s` is
  empty, and run the same command with a new empty `--output` (`$HOME/lrovb-run-2`, and so on).
  Confirm that `run.log` reports the reused checkpoints.
- On success, commit every file the run wrote in `tests/canonical/learned_rule_ovb_limits/`:
  `manifest.json`, `run.log`, `replicates.parquet`, `property-replicates.parquet`,
  `summary.csv`, `properties.csv`, `performance-tests.csv`, `equivalence.csv`,
  `harness.csv.gz`, and `failures.csv`, `property-failures.csv`,
  `property-failure-accounting.csv` and `property-failure-witnesses.parquet` if present. Message "learned-rule-ovb-limits declared
  run" with the session trailers. Push to `claude/x11-n2-study` (fallback: `push_files`).
- Verdict checks, after the commit, to quote in the report (read only):
  - `properties.csv`: every row with its `property`, `cell` and `passed`; count the failed rows
    of the gated families `interval_calibration` (positives and `inflated_se_control`, S1 to S7)
    and `rule_bound_necessity`; and quote every `clamp_rate` above 0.
  - `performance-tests.csv`: the failed rows, if any.
  - `.venv/bin/python -m pytest -q tests/unit/test_learned_rule_ovb_limits_design.py` and
    `.venv/bin/python -m pytest -q tests/unit/test_learned_rule_study_harness.py`.
- Report to the X11 thread: the commit, the wall time, the failure count, and the lines above.
- Do not open a PR, do not add a registry row, and do not interpret red cells.
- On failure: stop, report the error and the log path, and edit nothing by hand.
