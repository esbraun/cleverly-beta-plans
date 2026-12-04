# X135 (3) runner brief: the `npcausal` comparator of `longitudinal-incremental` (queue item 69)

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

**Placement.** Local, on the laptop: R packages cannot be installed in the cloud. Blocks nothing
(R comparator runs never block a row); queued behind any other local work. Estimated cost about 47
local CPU-h of R at the brief's first estimate (85 s per call); the smoke (2026-12-03, ckpt 15a6c56e)
measured about 154 s per scenario-replicate (209 s at five folds), about 86 CPU-h, about 6 h wall on
14 workers. **Stop rule: 180 local CPU-h** (raised from 80 to 120 after the smoke, then to 180 at stage 2's
10% check: the memory bound gave W = 10, and `ipsi_folds_5` costs about 2.1 times `ipsi_folds_2`,
so the realistic total is about 150 CPU-h, about 15 h wall; every declared replicate is paired
rather than stopping short). Under the 24 h laptop cap.

**What it is.** A reference-only run (X59 machinery): it keeps the committed Python rows of
`tests/canonical/npcausal_longitudinal_incremental/`, re-draws each replicate of `ipsi_folds_2` and
`ipsi_folds_5` (n = 96,000) from its seed, hands R the subject's fold assignment, and runs only R
`npcausal` 0.1.0 in the `cleverly-npcausal:0.1.0-56a5ac1` image. The gate is G1 in `parity.csv`
(estimate and SE within 1e-6 on every paired replicate); the record also declares that a G1
maximum above 1e-10 reads as a red paired row for the X135 thread to diagnose. Design and review:
`rows/X135/longitudinal-incremental-design.md`, `longitudinal-incremental-design-review.md`.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-nybilo`, the commit named in TRACKER
  item 69. `git fetch origin && git checkout claude/project-thread-nybilo && git reset --hard
  origin/claude/project-thread-nybilo`, then confirm HEAD is that commit.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`
  (`.venv\Scripts\python` on Windows).
- Docker running, at least 20 GB free disk (the n = 96,000 archives).
- Jobs: `J=$(( $(nproc --all) - 2 ))`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Every `--output` is a new empty directory outside the repo; logs go beside it, never into it.
- Never pass `--reference-deadline`.
- Read every exit code with `echo $?` straight after the command.

## Keepalive

Start each long command in the background with output to a log outside the repo, and poll in the
foreground every few minutes with one short status line (process alive, last log line, and during
R the `docker stats --no-stream` memory of the running container). Never end your turn mid-run.
After a restart, resume as described under each stage.

## Stage 1: smoke (three short runs, the plain one first)

```
O=<a new directory outside the repo>; mkdir -p $O
CLEVERLY_X19_MUTATION=none .venv/bin/python tests/canonical/npcausal_longitudinal_incremental/regenerate.py --reference-only --reference-prefix 2 --jobs $J --reference-jobs $J --output $O/smoke-none > $O/smoke-none.log 2>&1; echo $?
CLEVERLY_X19_MUTATION=moved_folds .venv/bin/python tests/canonical/npcausal_longitudinal_incremental/regenerate.py --reference-only --reference-prefix 2 --jobs $J --reference-jobs $J --output $O/smoke-moved > $O/smoke-moved.log 2>&1; echo $?
CLEVERLY_X19_MUTATION=swapped_history .venv/bin/python tests/canonical/npcausal_longitudinal_incremental/regenerate.py --reference-only --reference-prefix 2 --jobs $J --reference-jobs $J --output $O/smoke-swapped > $O/smoke-swapped.log 2>&1; echo $?
```

During the plain smoke, record the peak `docker stats` memory of the container, and read how many R
workers it ran from the log's `calibration:` and `fitting N samples on W cores` lines. If the build or the R source fails, stop and report the log tail; edit nothing. A
mutation smoke is expected to exit non-zero with failed parity rows. Read from each `parity.csv`
(columns `quantity`, `scenario`, `estimand`, `max_abs_difference`), estimate rows only:

- **none**: every G1 row's `max_abs_difference` at or below 1e-6. The exit code is 1 at a
  two-replicate prefix (the performance, paired-similarity and reference-validity gates cannot pass
  on two replicates); only the G1 rows are read. Report the largest per
  quantity; any above 1e-10 is reported too (the record reads it as a red row) but does not stop
  stage 2. Any above 1e-6: stop and report the rows and the log tail.
- **moved_folds**: in each scenario, at least one `estimate` row at or above 1e-5 (probe 3.0e-5 to
  1.3e-4 on the tilted estimands; the natural course does not move).
- **swapped_history**: stopping at the driver's join-guard screen (coverage 0 on a tilted row)
  counts as detection, as it does for X91 and X7; otherwise every `estimate` row of `ey_regimen[odds x0.5]`, `ey_regimen[odds x2]` and
  both `ate_regimen` estimands at or above 1e-5 (probe 0.080 to 0.094).

A mutation that does not reach its reading, or stops on a screen instead of writing `parity.csv`:
stop and report. Also report the R seconds per scenario-replicate from the plain smoke log, the
peak memory per R worker (container peak / workers), and the projected stage 2 CPU-h (seconds times
2,000 / 3600). If the projection exceeds 120 CPU-h, stop and report.

**Workers for stage 2.** `W = min(J, floor(22000 / peak MB per worker))` (the 24 GB Docker VM less
2 GB). Report `W`.

Push the three smoke output directories and logs (skip files over 20 MB) to cleverly-tmle branch
`claude/project-thread-nybilo-ckpt` under `x135-npcausal-smoke/`, from a second worktree, never the
running tree. Report to the X135 thread ("Prepare pending R comparator runs") through the
coordinator: the commit of that push, the three verdicts with their largest values, the timing, the
memory and `W`. If all three pass, go on to stage 2 without waiting.

## Stage 2: declared reference-only run

The smoke passed under these readings (ckpt 15a6c56e; `W` = 14 from 778 MiB per worker): start
stage 2 with `W=14`.

Clean tree, HEAD equal to the pushed upstream, `CLEVERLY_X19_MUTATION` unset (or `none`).

```
.venv/bin/python tests/canonical/npcausal_longitudinal_incremental/regenerate.py --reference-only --jobs $J --reference-jobs $W --output $O/ref --cache $O/cache > $O/ref.log 2>&1; echo $?
```

- **Budget.** At the first progress line past 10% of the 2,000 scenario-replicates, project the
  total as elapsed CPU-h (wall hours times `W`) divided by the completed share, weighting each
  `ipsi_folds_5` sample 2.1 times an `ipsi_folds_2` one. Above 180 CPU-h:
  stop the run (Ctrl-C, then `docker ps -q --filter ancestor=cleverly-npcausal:0.1.0-56a5ac1 |
  xargs -r docker rm -f`) and report the projection and the log tail. Do not relaunch without the
  X135 thread.
- **A stop** leaves the declared 1,000 replicates per scenario unchanged: no prefix enters the
  record. Report and wait.
- **Memory.** If a container dies for memory (exit 137 or an OOM line), stop, report, and wait for
  the X135 thread; do not lower `W` on your own.
- **Resume.** Checkpoints live in `$O/cache`. After a stop, move any untracked files the run wrote
  under `tests/canonical/npcausal_longitudinal_incremental/` out of the tree, check `git status -s`
  is empty, and rerun the same command with a new empty `--output` and the same `--cache`. Push
  `$O/cache` checkpoints (files under 50 MB) to `claude/project-thread-nybilo-ckpt` under
  `x135-npcausal-ckpt/` at least hourly, from the second worktree.
- **On success** (exit 0): copy every file in `$O/ref` into
  `tests/canonical/npcausal_longitudinal_incremental/` (the updated `manifest.json`, `run.log`,
  `parity.csv`, `equivalence.csv`, `replicates.parquet` and the other artifacts it lists), commit
  them with message "X135: npcausal reference-only comparator run of longitudinal-incremental" and
  the session trailers, and push to `claude/project-thread-nybilo`. If the push fails with
  "commit_refs", use the GitHub REST git data API. Do not change `pending_reference`; the X135
  thread registers.
- **On failure** (non-zero exit): commit nothing; push `$O/ref.log` and `$O/ref` to the ckpt branch
  under `x135-npcausal-failed/` and report the log tail. No rerun except to resume an interruption.

Report to the X135 thread through the coordinator: the results commit, the wall time, `J`, `W`, the
G1 rows of `parity.csv` (largest `max_abs_difference` per quantity and scenario), the reference
failure count, and the exit code. Then run the docker hygiene from a `main` checkout (`python -m
tests.canonical.docker_hygiene`, read the plan, then `--apply`), and keep `$O` until the X135 thread
has read it.
