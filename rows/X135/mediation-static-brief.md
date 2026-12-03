# X135 (4) runner brief: the `medoutcon` comparator of `mediation-static` (queue item 70)

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

**Placement.** Local, on the laptop: R packages cannot be installed in the cloud. Blocks nothing
(R comparator runs never block a row); queued behind any other local work, items 68 and 69 first.
Estimated cost 7 to 27 local CPU-h (three `medoutcon` TMLE calls with ten folds per
scenario-replicate, 2,400 scenario-replicates at n = 2,000); the smoke measures it. **Stop rule: 60
local CPU-h.**

**What it is.** A reference-only run (X59 machinery): it keeps the committed Python rows of
`tests/canonical/mediation_static/`, re-draws each primary replicate of laws `S` and `S0`
(n = 2,000, 1,200 replicates each) from its seed, and runs only R `medoutcon` 0.2.5 (commit
307b5767, sl3 1.4.5 at 4bb008e6) with learners matched to the truth cell, in the
`cleverly-medoutcon:307b576` image built from `tests/canonical/medoutcon/Dockerfile`. The reading is
`equivalence.csv` under the record's margins (no exact gate). Design and review:
`rows/X135/mediation-static-design.md`, `mediation-static-design-review.md`.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-nybilo`, the commit named in TRACKER
  item 70. `git fetch origin && git checkout claude/project-thread-nybilo && git reset --hard
  origin/claude/project-thread-nybilo`, then confirm HEAD is that commit. (Items 68 and 69 share this
  branch: if one of them is still running from it, use a second worktree at the item 70 commit and
  never reset the running tree.)
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`
  (`.venv\Scripts\python` on Windows).
- Docker running. The first run builds the image; it downloads two GitHub archives and prints a
  `sha256sum` line for each. Copy both lines from the build log into your report.
- Jobs: `J=$(( $(nproc --all) - 2 ))`, less the workers items 68 and 69 hold while they run.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Every `--output` and `--cache` is a new empty directory outside the repo; logs go beside it, never
  into it.
- Never pass `--reference-deadline`.
- Read every exit code with `echo $?` straight after the command.

## Keepalive

Start each long command in the background with output to a log outside the repo, and poll in the
foreground every few minutes with one short status line (process alive, last log line, and during
R the `docker stats --no-stream` memory of the running container). Never end your turn mid-run.
After a restart, resume as described under each stage.

## Stage 1: smoke (four short runs, ten replicates per law, the plain one first)

```
O=<a new directory outside the repo>; mkdir -p $O
D=tests/canonical/mediation_static/regenerate.py
CLEVERLY_X5_MUTATION=none CLEVERLY_X135_EXPORT_FOLDS=1 .venv/bin/python $D --reference-only --reference-prefix 10 --jobs $J --reference-jobs $J --output $O/smoke-none --cache $O/cache-none > $O/smoke-none.log 2>&1; echo $?
.venv/bin/python -m tests.studies.mediation_static_reference $O/cache-none > $O/parity-none.log 2>&1; echo $?
CLEVERLY_X5_MUTATION=flipped_treatment .venv/bin/python $D --reference-only --reference-prefix 10 --jobs $J --reference-jobs $J --output $O/smoke-flipped --cache $O/cache-flipped > $O/smoke-flipped.log 2>&1; echo $?
CLEVERLY_X5_MUTATION=permuted_mediators .venv/bin/python $D --reference-only --reference-prefix 10 --jobs $J --reference-jobs $J --output $O/smoke-permuted --cache $O/cache-permuted > $O/smoke-permuted.log 2>&1; echo $?
CLEVERLY_X5_MUTATION=natural_order CLEVERLY_X135_EXPORT_FOLDS=1 .venv/bin/python $D --reference-only --reference-prefix 10 --jobs $J --reference-jobs $J --output $O/smoke-natural --cache $O/cache-natural > $O/smoke-natural.log 2>&1; echo $?
.venv/bin/python -m tests.studies.mediation_static_reference $O/cache-natural --expect-swaps > $O/parity-natural.log 2>&1; echo $?
```

If the image build or the R source fails, stop and report the log tail; edit nothing. Every smoke
run may exit 1 at a ten-replicate prefix (the performance and validity gates cannot pass on ten
replicates), or 0 (the reporting policy prints failures and exits 0). Read only what follows. From
each smoke's `equivalence.csv` read the columns `scenario`, `estimand` and `margin_utilization`:

- **none**: the fold-parity command exits 0 (every contrast row of R within 1e-6 of the mirror
  refitted on `medoutcon`'s own folds, SE and estimate). Report its two `largest differences`
  values, the SE first (it involves no tilt and should be near 1e-10). A non-zero exit: stop and
  report `parity-none.log` and the log tail, and say whether the SE parity was clean while only
  the estimate missed (a tolerance question for the X135 thread, not an R defect).
- **flipped_treatment**: every effect row (`S` ide, iie, ite; `S0` nde, nie, nte) has
  `margin_utilization` at or above 1 (mirror probe 70 to 150).
- **permuted_mediators**: the `iie` and `nie` rows have `margin_utilization` at or above 1 (probe 38
  and 56).
- **natural_order**: the fold-parity command exits 0: parity holds on the rows as drawn and at least
  one contrast fit has a swapped fold (the mirror restates `medoutcon`'s label swap and the swap
  fired). Report its `swapped folds` line and the two `largest differences` values. A non-zero exit:
  stop and report `parity-natural.log` (it shows whether parity failed or no fold swapped).

**Ruling after the 6cc330f7 smoke (2026-12-03):** both mutation controls stopped at the
driver's coverage join screen (`medoutcon` `S` ide coverage 0) before writing `equivalence.csv`.
That counts as detection, as for items 69, X91 and X7: flipping `A` reverses every effect, and
permuting the mediators moves the whole effect into the direct part. Fold parity passed on both
arms (3.7e-9; 210 swapped folds matched on `natural_order`). Stage 2 runs at 6cc330f7.

A reading not reached: stop and report. Also report the R seconds per scenario-replicate from the
plain smoke log, the peak `docker stats` memory per R worker, and the projected stage 2 CPU-h
(seconds times 2,400 / 3600). If the projection exceeds 60 CPU-h, stop and report.

**Workers for stage 2.** `W = min(J, floor(22000 / peak MB per worker))`. Report `W`.

Push the four smoke output directories, the two parity logs and all logs (skip files over 20 MB) to
cleverly-tmle branch `claude/project-thread-nybilo-ckpt` under `x135-medoutcon-smoke/`, from a
second worktree, never a running tree. Report to the X135 thread ("Prepare pending R comparator
runs") through the coordinator: the commit of that push, the two `sha256sum` lines, the four
verdicts with their values, the timing, the memory and `W`. If every reading is reached, go on to
stage 2 without waiting.

## Stage 2: declared reference-only run

Clean tree, HEAD equal to the pushed upstream, `CLEVERLY_X5_MUTATION` and
`CLEVERLY_X135_EXPORT_FOLDS` unset.

```
.venv/bin/python tests/canonical/mediation_static/regenerate.py --reference-only --jobs $J --reference-jobs $W --output $O/ref --cache $O/cache > $O/ref.log 2>&1; echo $?
```

- **Budget.** At the first progress line past 10% of the 2,400 scenario-replicates, project the
  total as elapsed CPU-h (wall hours times `W`) divided by the completed share. Above 60 CPU-h:
  stop the run (Ctrl-C, then `docker ps -q --filter ancestor=cleverly-medoutcon:307b576 | xargs -r
  docker rm -f`) and report the projection and the log tail. Do not relaunch without the X135
  thread.
- **A stop** leaves the declared 1,200 replicates per law unchanged: no prefix enters the record.
  Report and wait.
- **Memory.** If a container dies for memory (exit 137 or an OOM line), stop, report, and wait; do
  not lower `W` on your own.
- **Resume.** Checkpoints live in `$O/cache`. After a stop, move any untracked files the run wrote
  under `tests/canonical/mediation_static/` out of the tree, check `git status -s` is empty, and
  rerun the same command with a new empty `--output` and the same `--cache`. Push `$O/cache`
  checkpoints (files under 50 MB) to `claude/project-thread-nybilo-ckpt` under
  `x135-medoutcon-ckpt/` at least hourly, from the second worktree.
- **On exit 0**: copy every file in `$O/ref` into `tests/canonical/mediation_static/`, commit them
  with message "X135: medoutcon reference-only comparator run of mediation-static" and the session
  trailers, and push to `claude/project-thread-nybilo`. If the push fails with "commit_refs", use
  the GitHub REST git data API. Do not change `pending_reference`; the X135 thread registers.
- **On a non-zero exit**: this run may refuse on a declared condition (`medoutcon`'s own `S` iie
  coverage). Commit nothing; push `$O/ref.log`, `$O/ref` and `$O/cache` (files under 50 MB) to the
  ckpt branch under `x135-medoutcon-failed/` and report the log tail. No rerun: the X135 thread
  decides, and a rerun to finalize reuses the same `--cache`.

Report to the X135 thread through the coordinator: the results commit (or the failed push), the
wall time, `J`, `W`, every row of `equivalence.csv` (`scenario`, `estimand`, `passed`,
`margin_utilization`, `comparison_conclusion`), the reference failure count, and the exit code.
Then run the docker hygiene from a `main` checkout (`python -m tests.canonical.docker_hygiene`, read
the plan, then `--apply`), and keep `$O` until the X135 thread has read it.
