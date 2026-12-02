# X7 study S3 runner brief: the `txshift` comparator of `two-phase-tmle` (queue item 67)

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no design judgment, and
no code, threshold, seed, test or artifact edits. Never rerun to change a result.

**Placement.** Local, on the laptop: R package downloads are blocked in the cloud (guide/studies.md, "Where a study
runs"). It blocks nothing and queues behind other local work. Cost: GLM fits only, 2,400 `txshift` fits at
n = 4,000, under 1 local CPU-h plus about 10 min to build the image. Budget cap: 5 local CPU-h.

**What it is.** A reference-only run (X59 machinery, as X91 part A): it keeps the committed Python rows of
`tests/canonical/two_phase_tmle/`, re-draws each of the 1,200 shift-family replicates from its seed, and runs only R
`txshift` 0.4.0 in the `cleverly-txshift:0.4.0` image (built from `tests/canonical/txshift`) on the
`augmented_declared` and `augmented_parametric` cells. Design and review: `rows/X7/S3-txshift-design.md` and
`rows/X7/S3-txshift-design-review.md`.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-id4q1z-x7`, commit `d444f8ce` (also in TRACKER item 67;
  use a later commit only if item 67 names one). `git fetch origin && git checkout claude/project-thread-id4q1z-x7
  && git reset --hard origin/claude/project-thread-id4q1z-x7`, then confirm HEAD is that commit.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`.
- Docker running, at least 8 GB free disk.
- Jobs: `J=$(( $(nproc --all) - 2 ))`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Every `--output` is a new empty directory outside the repo; logs go beside it, never into it.
- Read every exit code with `echo $?` straight after the command.

## Keepalive

Start each long command in the background with output to a log outside the repo, and poll in the foreground every few
minutes with one short status line (process alive, last log line). Never end your turn mid-run. After a restart,
resume as described under each stage.

## Stage 1: smoke (four short runs, the plain one first)

```
O=/tmp/x7-txshift; mkdir -p $O
CLEVERLY_X7_MUTATION=none .venv/bin/python tests/canonical/two_phase_tmle/regenerate.py --reference-only --reference-prefix 20 --jobs $J --reference-jobs $J --output $O/smoke-none > $O/smoke-none.log 2>&1; echo $?
CLEVERLY_X7_MUTATION=complete_case .venv/bin/python tests/canonical/two_phase_tmle/regenerate.py --reference-only --reference-prefix 20 --jobs $J --reference-jobs $J --output $O/smoke-cc > $O/smoke-cc.log 2>&1; echo $?
CLEVERLY_X7_MUTATION=no_augmentation .venv/bin/python tests/canonical/two_phase_tmle/regenerate.py --reference-only --reference-prefix 20 --jobs $J --reference-jobs $J --output $O/smoke-noaug > $O/smoke-noaug.log 2>&1; echo $?
CLEVERLY_X7_MUTATION=reversed_ratio .venv/bin/python tests/canonical/two_phase_tmle/regenerate.py --reference-only --reference-prefix 20 --jobs $J --reference-jobs $J --output $O/smoke-rev > $O/smoke-rev.log 2>&1; echo $?
```

The prefix stays at 20: the reversed-ratio control leaves the agreement on about half the draws,
so a shorter prefix could miss it.

A smoke may exit non-zero from the margins or performance gates at 20 replicates; that is not a failure of the
smoke. If the image build or `txshift` itself errors (an R traceback, "txshift returned", "truth join"), stop and
report the log tail; do not edit anything. Read each smoke with the same mutation variable set as its run (the mirror re-draws the inputs):

```
CLEVERLY_X7_MUTATION=none .venv/bin/python -m tests.studies.two_phase_txshift_reference $O/smoke-none/replicates.parquet
```

(and the same for `smoke-cc`, `smoke-noaug`, `smoke-rev` with their variables). It prints two tables per smoke. The
first gives, per cell, the paired draws, the largest and smallest `|txshift - cleverly| / SE`, and the SE ratio range.
The second gives the R rows against the NumPy mirror of `txshift` (`mirror_estimate_gap`, `mirror_se_gap`, in subject
SEs) and `corrected_ratio_min`. Rules:

- **every smoke**: `mirror_estimate_gap` and `mirror_se_gap` at or below 1e-3 in both cells (R computed what the
  mirror computes; expected about 1e-6 or less).
- **none**: 20 paired draws per cell, `largest_standardized` at or below 0.5 and `ratio_min`, `ratio_max` within
  [0.9, 1.1]. Expected about 0.1 and 0.96 to 1.04.
- **complete_case**: `smallest_standardized` at or above 5 in both cells (expected about 13).
- **no_augmentation**: `corrected_ratio_min` at or above 1.3 in both cells (expected about 1.66).
- **reversed_ratio**: in each cell, `largest_standardized` above 0.5 or the SE ratio range outside [0.9, 1.1]
  (expected ratio max about 1.3).

Any reading outside its rule: stop and report the printed table and the log tail. Push the four smoke output
directories and logs to cleverly-tmle branch `claude/project-thread-id4q1z-x7-ckpt` under `x7-smoke/`, from a second
worktree, never the running tree. Report to the X7 thread through the coordinator: the push commit, the three tables
and the plain smoke's wall time. If all four pass, go on to stage 2 without waiting.

## Stage 2: declared reference-only run

Clean tree, HEAD equal to the pushed upstream, `CLEVERLY_X7_MUTATION` unset (or `none`).

```
.venv/bin/python tests/canonical/two_phase_tmle/regenerate.py --reference-only --jobs $J --reference-jobs $J --output $O/ref --cache $O/cache > $O/ref.log 2>&1; echo $?
```

- **Budget.** Above 5 local CPU-h projected at the first progress line past 10%: stop the run (Ctrl-C, then
  `docker ps -q --filter ancestor=cleverly-txshift:0.4.0 | xargs -r docker rm -f`) and report.
- **Resume.** After a stop, move any untracked files the run wrote under `tests/canonical/two_phase_tmle/` out of the
  tree, check `git status -s` is empty, and rerun the same command with a new empty `--output` and the same `--cache`.
- **On success** (exit 0): run the reading above on `$O/ref/replicates.parquet` (variable `none`) and keep both
  tables; copy every file in
  `$O/ref` into `tests/canonical/two_phase_tmle/`, commit with message "X7 S3: txshift reference-only comparator run"
  and the session trailers, and push to `claude/project-thread-id4q1z-x7`. If the push fails with "commit_refs", use
  the GitHub REST git data API. Do not change `pending_reference`; the X7 thread registers.
- **On failure** (non-zero exit): commit nothing; push `$O/ref.log` and `$O/ref` to the ckpt branch under
  `x7-failed/` and report the log tail. No rerun except to resume an interruption.

Report to the X7 thread through the coordinator: the results commit, the wall time, `J` and the worker count, the
agreement table, the `equivalence.csv` rows, the reference failure count and the exit code. Then run the docker
hygiene from a `main` checkout (`python -m tests.canonical.docker_hygiene`, read the plan, then `--apply`), and keep
`$O` until the X7 thread has read it.
