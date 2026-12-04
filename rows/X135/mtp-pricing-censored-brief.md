# X135 (2) runner brief: the `lmtp` comparator of `mtp-pricing-censored` (queue item 68)

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

**Placement.** Local, on the laptop: R packages cannot be installed in the cloud. Blocks nothing
(R comparator runs never block a row); starts when the laptop has a free slot. Estimated cost about
1 to 1.5 local CPU-h for 2,000 scenario-replicates plus about 20 CPU-min of Python input building.
**Stop rule: 10 local CPU-h.**

**What it is.** A reference-only run (X59 machinery): it keeps the committed Python rows of
`tests/canonical/mtp_pricing_censored/`, re-draws each replicate of `censored_ltmle_tau3` and
`censored_sdr_tau3` from its seed, refits the subject only to read its joint ratio, and runs only R
`lmtp` 1.5.4 in the `cleverly-lmtp-crossfit:1.5.4` image (built from `tests/canonical/lmtp_crossfit`).
The gate is G1 in `parity.csv`: estimate and standard error within 1e-6 of the committed subject on
every paired replicate. Design and review: `rows/X135/mtp-pricing-censored-design.md`,
`mtp-pricing-censored-design-review.md`.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-nybilo`, the commit named in TRACKER
  item 68. `git fetch origin && git checkout claude/project-thread-nybilo && git reset --hard
  origin/claude/project-thread-nybilo`, then confirm HEAD is that commit.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`
  (`.venv\Scripts\python` on Windows).
- Docker running, at least 8 GB free disk.
- Jobs: `J=$(( $(nproc --all) - 2 ))`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Every `--output` is a new empty directory outside the repo; logs go beside it, never into it.
- Never pass `--reference-deadline` (this study declares no sizing inputs, and the driver refuses it).
- Read every exit code with `echo $?` straight after the command (a pipe or redirect wrapper can
  report 0 after a traceback).

## Keepalive

Start each long command in the background with output to a log outside the repo, and poll in the
foreground every few minutes with one short status line (process alive, last log line). Never end
your turn mid-run. After a restart, resume as described under each stage.

## Stage 0: the cloud-built inputs (added after the first attempt)

The first attempt (2026-12-03, ckpt f5fd1650) stopped on `RefitDrift`: the laptop's subject refit
of `censored_ltmle_tau3` replicate 2 differs from the committed row by 6.1e-9 (guard 1e-9). The
inputs (re-drawn samples with the subject's ratios) are therefore built in the cloud, where every
one of the 2,000 refits reproduces the committed row, and the laptop only runs R on them. The
driver reuses a cache's inputs when its `reference-inputs.json` names the same paired keys and
mutation; it writes no refit then.

```
CK=<a second worktree of cleverly-tmle on branch claude/project-thread-nybilo-ckpt at 93790af9 or later>
for c in cache-none cache-drop_censoring_factor cache-swap_censoring_factors cache-full; do .venv/bin/python $CK/x135-mtp-inputs/assemble.py $CK/x135-mtp-inputs/$c $O/$c; echo $c $?; done
```

Each must print `rebuilt N files` and exit 0 (a sha256 mismatch exits 1: stop and report).

Then write each cache's resume key (the first attempt at stage 1 was refused: a rebuilt cache holds
inputs under no key). `write_key.py` (ckpt 93790af9 or later) computes the key with the driver's own
functions from the run's exact arguments, so each line repeats its run's arguments and mutation:

```
CLEVERLY_X77_MUTATION=none .venv/bin/python $CK/x135-mtp-inputs/write_key.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-none --cache $O/cache-none; echo $?
CLEVERLY_X77_MUTATION=drop_censoring_factor .venv/bin/python $CK/x135-mtp-inputs/write_key.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-drop --cache $O/cache-drop_censoring_factor; echo $?
CLEVERLY_X77_MUTATION=swap_censoring_factors .venv/bin/python $CK/x135-mtp-inputs/write_key.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-swap --cache $O/cache-swap_censoring_factors; echo $?
CLEVERLY_X77_MUTATION=none .venv/bin/python $CK/x135-mtp-inputs/write_key.py --reference-only --jobs $J --reference-jobs $J --output $O/ref --cache $O/cache-full; echo $?
```

Each prints `wrote .../_key.json` and exits 0. The existing caches at `C:\Users\erics\x135-mtp2`
can be used as they are (no rebuild): run these four lines with `O` pointing there, after a clean
tree at the brief's commit. Run them with HEAD at the brief's commit (the key records it). Never
reuse one of these caches for another mutation or run than its name says, and never pass `--fresh`.

## Stage 1: smoke (three short runs, the plain one first)

```
O=<a new directory outside the repo, the same as in stage 0>
CLEVERLY_X77_MUTATION=none .venv/bin/python tests/canonical/mtp_pricing_censored/regenerate.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-none --cache $O/cache-none > $O/smoke-none.log 2>&1; echo $?
CLEVERLY_X77_MUTATION=drop_censoring_factor .venv/bin/python tests/canonical/mtp_pricing_censored/regenerate.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-drop --cache $O/cache-drop_censoring_factor > $O/smoke-drop.log 2>&1; echo $?
CLEVERLY_X77_MUTATION=swap_censoring_factors .venv/bin/python tests/canonical/mtp_pricing_censored/regenerate.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-swap --cache $O/cache-swap_censoring_factors > $O/smoke-swap.log 2>&1; echo $?
```

Each log must show `reusing the reference inputs`; if one instead shows `wrote .../... paired
samples`, the cache was not reused: stop and report.

The first builds the image. **If any log shows `RefitDrift`**, the cache was not reused: stop and
report the log tail. If the build or the R
source fails, stop and report the log tail; edit nothing. A mutation smoke is expected to exit
non-zero with failed parity rows: that is its purpose. Read from each `parity.csv` (columns
`quantity`, `estimand`, `max_abs_difference`):

- **none**: exit 0 and every G1 row's `max_abs_difference` at or below 1e-6 (expected at most about
  3e-9: R `glm`'s stopping rule against an exact solve). Any row above: stop and report the rows and
  the log tail; do not start stage 2.
- **drop_censoring_factor**: every `std_error` row at or above 1e-5 (the NumPy mirror's least move
  over all 1,000 replicates is 8.2e-4).
- **swap_censoring_factors**: every `estimate` row of an `ey_regimen[...]` estimand at or above
  1e-5 (least mirror move 1.15e-4).

A mutation that does not reach its threshold, or stops on an adapter screen instead of writing
`parity.csv`: stop and report (the gate cannot see that component). Also report the R seconds per
scenario-replicate from the plain smoke log and the projected stage 2 CPU-h (seconds times 2,000 /
3600). If the projection exceeds 10 CPU-h, stop and report.

Push the three smoke output directories and logs (skip files over 20 MB) to cleverly-tmle branch
`claude/project-thread-nybilo-ckpt` under `x135-mtp-smoke/`, from a second worktree, never the
running tree. Report to the X135 thread ("Prepare pending R comparator runs") through the
coordinator: the commit of that push, the three verdicts with their largest values, and the timing.
If all three pass, go on to stage 2 without waiting.

## Stage 2: declared reference-only run

Clean tree, HEAD equal to the pushed upstream, `CLEVERLY_X77_MUTATION` unset (or `none`).

```
.venv/bin/python tests/canonical/mtp_pricing_censored/regenerate.py --reference-only --jobs $J --reference-jobs $J --output $O/ref --cache $O/cache-full > $O/ref.log 2>&1; echo $?
```

- **Budget.** At the first progress line past 10% of the 2,000 scenario-replicates, project the
  total as elapsed CPU-h (wall hours times the worker count) divided by the completed share. Above 10
  CPU-h: stop the run (Ctrl-C, then `docker ps -q --filter ancestor=cleverly-lmtp-crossfit:1.5.4 |
  xargs -r docker rm -f`) and report the projection and the log tail. Do not relaunch without the
  X135 thread.
- **Inputs.** The log must show `reusing the reference inputs`; otherwise stop and report.
- **Resume.** Checkpoints live in `$O/cache-full`. After a stop, move any untracked files the run wrote
  under `tests/canonical/mtp_pricing_censored/` out of the tree, check `git status -s` is empty, and
  rerun the same command with a new empty `--output` and the same `--cache`. Push the checkpoint files of `$O/cache-full` (not its inputs)
  checkpoints (files under 50 MB) to `claude/project-thread-nybilo-ckpt` under `x135-mtp-ckpt/` at
  least hourly, from the second worktree.
- **On success** (exit 0): copy every file in `$O/ref` into `tests/canonical/mtp_pricing_censored/`
  (the updated `manifest.json`, `run.log`, `parity.csv`, `equivalence.csv`, `replicates.parquet` and
  the other artifacts it lists), commit them with message "X135: lmtp reference-only comparator run
  of mtp-pricing-censored" and the session trailers, and push to `claude/project-thread-nybilo`. If
  the push fails with "commit_refs", use the GitHub REST git data API. Do not change
  `pending_reference`; the X135 thread registers.
- **On failure** (non-zero exit): commit nothing; push `$O/ref.log` and `$O/ref` to the ckpt branch
  under `x135-mtp-failed/` and report the log tail. No rerun except to resume an interruption.

Report to the X135 thread through the coordinator: the results commit, the wall time, `J`, the G1
rows of `parity.csv` (largest `max_abs_difference` per quantity), the reference failure count, and
the exit code. Then run the docker hygiene from a `main` checkout (`python -m
tests.canonical.docker_hygiene`, read the plan, then `--apply`), and keep `$O` until the X135 thread
has read it.
