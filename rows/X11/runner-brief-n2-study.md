# X11 (n2) runner brief: learned-rule-ovb-limits pilot, then the declared run

Stage 1 is cleared to run: the fourth design review found no blocker and its major is fixed at the
stage 1 commit below. The study branch has the frozen limits head (`claude/x11-n2-limits` @
`1600256`) merged in. Stage 2 runs only after the X11 thread reads the pilot and names its commit.

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

## Placement

- Work, measured single-thread on the cloud container (6 timed draws per cell, truth harness and
  rule refits included), re-timed on the merged frozen head on a shared machine: 3.83 CPU-s
  per index over the ten cells. Pilot (400 draws x 10 cells) about 0.43 CPU-h; declared run
  about 4.4 CPU-h property phase + 2.9 CPU-h primary phase (4,000 x 6 gated cells; S5 has no
  primary phase) = about 7.3 CPU-h, budget 10 CPU-h with overhead.
- Cloud estimate: one runner on 4 cores. Pilot about 10 min wall; run about 2 to 2.5 h wall;
  plus about 1 h to set up, commit and push. About 3 h to a pushed result in total, not counting
  the design-review wait between stages.
- Local estimate: item 62 finishes about 2026-11-28 19:00 to 21:00Z, then item 63 (about 446
  CPU-h) holds the one local slot for about a day or more; this run would start after it.
- Choice: **cloud**, one runner. The driver has no `--shard` and needs none at this size.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/x11-n2-study`, commit
  `3cc5126e05c0b6718ae2457457f3e7e6d5a31bf6` for stage 1 (the frozen limits head `1600256`
  merged in, and the second to fourth design reviews' fixes on top). Stage 2 uses the commit the X11 thread
  names when it hands back after the pilot.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]" "scikit-learn<1.10"`; use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- The run guard needs a clean tree with HEAD equal to its pushed upstream; it refuses to start
  otherwise.
- Seeds are declared in the code (`SEED` and `RESAMPLING_SEED` in
  `tests/studies/learned_rule_ovb_limits.py`); pass no seed.
- Smoke (guide step 3), run by the X11 thread on the merged head: `regenerate --replicates 2
  --jobs 2 --allow-failures --property-harness-check 2 --output <scratch>` exited 0 in 37 s
  (property harness check over every cell), and a 4-draw pilot block per cell summarized
  cleanly; re-smoked on the committed head `3cc5126` (exit 0 in 36 s: 7 artefacts and a
  manifest, the property harness check over 272 rows in 4.9 s wall, rows equal to the previous
  smoke's to 1e-12; log in the X11 thread's scratchpad `smoke8.log`). The smoke size skips the
  property summary; the design tests summarize and account synthetic rows instead.

## Keepalive (cloud)

Start each command in the background, with output redirected to a log file outside the repo.
Keep the session active for the whole run by polling in the foreground every few minutes: check
the process and the log, and report one short status line per check: the process is alive,
done out of total (finished cells of 10 in stage 1; finished replicates of 66,000 in stage 2,
24,000 primary and 42,000 property, from the log's progress line or the checkpoint count), and
the last progress line of the log. Never the whole tail. Never end your turn mid-run. After a
restart, relaunch as below.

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
- A row whose bound refuses its limits on a draw is recorded with its refusal key in the raw
  file, and the summary publishes each row's `refusal_rate` (S5's `z0` rows near 0.05 and
  its `z1` rows near 0.01 are expected; every other cell near 0). That is expected output, not a failure.
- On an exception: stop, report the log, and do not delete or rerun anything.
- Commit that one CSV with the message "learned-rule-ovb-limits pilot" and the session trailers,
  and push to `claude/x11-n2-study`. If the push fails with "commit_refs", use GitHub
  `push_files` instead (the CSV is text, so it can carry it).
- Report to the X11 thread: the commit, the wall time, the design-test result (every failing
  test's message in full; `test_no_gated_row_is_flagged_at_its_pilot_se_ratio` names the cells
  to extend, and `test_no_gated_row_refuses_its_limits_beyond_its_bound` the rows whose
  refusal gate is at risk), every nonzero `refusal_rate` of the CSV, and the log tail. Keep `$HOME/lrovb-pilot`
  until the X11 thread has read the pilot.
- Then wait. Do not extend the pilot on your own: if the thread asks for an extension it gives
  the exact `--scenarios <cells> --start 400` command.
- Declared in advance (r3 review m2): if `test_no_gated_row_refuses_its_limits_beyond_its_bound`
  fails only on rows of a cell off S5 that refused at most 2 of 400 draws, the X11 thread will
  ask for `--scenarios <cell> --start 400 --replicates 1200` (the cell to 1,600 draws) and leave
  the bounds unchanged. Report the failure and wait for that command as above.
- After any extension the thread gives: run it as given, then rerun the `--summarize` command and
  the design test, commit the CSV with the message "learned-rule-ovb-limits pilot extension" and
  the session trailers, push, and report as above. The pilot skips any existing
  `<cell>-<start>.json`: if a 400-draw extension of the same cell already wrote
  `<cell>-400.json`, a `--start 400` command prints "exists; skipped" and draws nothing. Then
  do not delete the file; report it, and the thread gives the next free start instead (for
  example `--start 800 --replicates 800`).

## Stage 2: declared run (about 7.3 CPU-h, budget 10)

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
- A limit refusal does not stop the run. In the property phase it is a withheld row
  (`refusal` = `fold_norm`, `fold_norm_mechanism`, `fold_norm_precision`, or
  `<control>_scale` for a necessity pair whose control scale refused), not a failure; in the
  primary phase (no S5) a recorded failure (`LimitRefused` in `failures.csv` and
  `failure-accounting.csv`). A cell over its
  refusal bound is red and the run then ends with "gates failed"; commit the files and report,
  as for any red gate. The same holds for any other red gate: a red gate is a result.
- To relaunch after a machine stop: move any untracked files the run wrote in
  `tests/canonical/learned_rule_ovb_limits/` out of the tree, check that `git status -s` is
  empty, and run the same command with a new empty `--output` (`$HOME/lrovb-run-2`, and so on).
  Confirm that `run.log` reports the reused checkpoints.
- Rate check (guide steps on the first checkpoint): at the first checkpoint, compare the measured
  rate with the plan of about 7.3 CPU-h, about 2 to 2.5 h of wall time on 4 cores. If it projects
  a finish more than 50% later (past about 3.75 h of wall time on 4 cores), tell the X11 thread
  the measured rate and the projection, and keep running.
- On success, commit every file the run wrote in `tests/canonical/learned_rule_ovb_limits/`,
  including `manifest.json`, `run.log`, `replicates.parquet`, `property-replicates.parquet`,
  `summary.csv`, `properties.csv`, `performance-tests.csv`, `equivalence.csv`,
  `harness.csv.gz`, and `failures.csv`, `failure-accounting.csv`, `property-failures.csv`,
  `property-failure-accounting.csv` and `property-failure-witnesses.parquet` if present. Message "learned-rule-ovb-limits declared
  run" with the session trailers. Push to `claude/x11-n2-study` with git; this push is
  required. `push_files` cannot carry the binary `*.parquet` and `harness.csv.gz` files: if git
  cannot push, stop and report, and do not commit or push a subset.
- Verdict checks, after the commit, to quote in the report (read only):
  - `properties.csv`: every row with its `property`, `cell` and `passed`; count the failed rows
    of the gated families `interval_calibration` (positives and `inflated_se_control`, S1 to S7)
    and `rule_bound_necessity`; and quote every `clamp_rate` above 0, every `refusal_rate` of
    a gated positive with its `refusal_rate_ci_upper`, and every gated positive whose
    `near_cutoff_suspect` is 1 with its `draws_t2_3`, `near_cutoff_specific`, the two 95% bounds
    the trigger read (`near_cutoff_coverage_upper95`, `near_cutoff_one_sided_upper95`) and the
    six `near_cutoff_*_difference*` columns.
  - `performance-tests.csv`: the failed rows, if any.
  - `.venv/bin/python -m pytest -q tests/unit/test_learned_rule_ovb_limits_design.py` and
    `.venv/bin/python -m pytest -q tests/unit/test_learned_rule_study_harness.py`.
- Report to the X11 thread: the commit, the wall time, the failure count, and the lines above.
- Do not open a PR, do not add a registry row, and do not interpret red cells.
- On failure: stop, report the error and the log path, and edit nothing by hand.
