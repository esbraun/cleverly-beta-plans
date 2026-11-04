# X59 main run brief (Study queue row 51, local laptop)

Owner thread: "Add R comparators to X39 long-horizon studies" (X59). Results go back to that thread
through the coordinator. This row is the declared comparator run, reference-only: it reuses the
committed Python rows and runs only R ltmle 1.3-0 and lmtp 9996b04. Design reviewed twice
(`reviews/x59/prequeue-review-1.md` and a delta re-review); Eric said "Review, then queue it"
(2026-11-04 15:38Z). Smoke was row 50.

**Cores and time.** 12 cores (`--jobs 12 --reference-jobs 12`), predicted 14.8 h wall at
contention 1.3. A hard deadline of 21 h after the start is built into the run, inside Eric's 24 h
cap. Docker memory: `CLEVERLY_DOCKER_MEMORY=20000m` (VM 24 GB). Run it beside nothing else heavy.

## 0. Set up

- Worktree of esbraun/cleverly-tmle at branch `claude/project-thread-70tw4k`, commit `9f881a30`,
  clean tree (`git status --porcelain` prints nothing). Before you pull, delete any untracked
  copies of `tests/canonical/x59_sizing/*.csv` left from the smoke. Move every existing
  `runs/` folder out of the worktree (for example to `$SMOKE=C:/Users/erics/Documents/x59-smoke`);
  untracked files in the worktree change the run key.
- Own venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; check
  `python -c "import cleverly; print(cleverly.__file__)"` points into the worktree.
- In git-bash, from the worktree root:
  `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BUILDX_NO_DEFAULT_ATTESTATIONS=1 PYTHONPATH=. CLEVERLY_DOCKER_MEMORY=20000m`
- `OUT` is a folder **outside** the worktree, for example `C:/Users/erics/Documents/x59-main`.
  `mkdir -p $OUT/logs`.
- Fix the deadline once and keep it in a file. Every shell, including any resume, reads it from
  the file and never recomputes it:
  `[ -f $OUT/deadline.txt ] || python -c "import datetime as d;print((d.datetime.now(d.UTC)+d.timedelta(hours=21)).isoformat(timespec='seconds'))" > $OUT/deadline.txt`
  then `DEADLINE=$(cat $OUT/deadline.txt)`.
- Log every step as `<command> > $OUT/logs/<step>.log 2>&1; echo "exit=$?" >> $OUT/logs/<step>.log`.
  Do not pipe a run into `tee`, `tail` or `head`.

## 1. Subject-mutation controls (smoke outputs, cheap)

At the attempt-5 smoke outputs (moved under `$SMOKE`), each must print PASS:

- `python -m tests.canonical.x59_smoke subject-mutation categorical --out $SMOKE/x59/categorical`
- `python -m tests.canonical.x59_smoke subject-mutation lmtp-parity --out $SMOKE/x59/lmtp-parity`

A FAIL or error here does not stop the row; report it.

## 2. Parity subjects (Python), then commit

- `python tests/canonical/long_horizon_ltmle_parity/regenerate.py --jobs 12 --output $OUT/subject/ltmle-parity --cache $OUT/cache/ltmle-parity-subject`
- `python tests/canonical/long_horizon_lmtp_parity/regenerate.py --jobs 12 --output $OUT/subject/lmtp-parity --cache $OUT/cache/lmtp-parity-subject`

Copy each output's artifacts into its `tests/canonical/<dir>/` (LF), commit only those files with
message `X59: parity subject rows`, and push (`git push -u origin claude/project-thread-70tw4k`).
Record the commit; every later step runs at it.

## 3. Reference-only runs, in this order

For each `<dir>` / `<study>` pair, in order:

1. `long_horizon_ltmle_parity` / `ltmle-parity`
2. `long_horizon_ltmle` / `ltmle`
3. `long_horizon_lmtp_parity` / `lmtp-parity`, then the guard below
4. `long_horizon_categorical_ltmle` / `categorical`, then the guard below
5. `long_horizon_sdr` / `sdr` (its crossfit scenario runs last by itself)

Command:
`python tests/canonical/<dir>/regenerate.py --reference-only --jobs 12 --reference-jobs 12 --reference-deadline "$DEADLINE" --output $OUT/ref/<study> --cache $OUT/cache/<study>`

Guards:

- after 3: `python -m tests.canonical.x59_smoke guard lmtp-parity --out $OUT/ref/lmtp-parity`
- after 4: `python -m tests.canonical.x59_smoke guard categorical --out $OUT/ref/categorical`

A guard exit 1 means **stop the row** and report (fluctuation divergence above the declared
allowance). Otherwise, if a study errors (traceback, R error, or `unexpected ltmle warning`),
save its log, go on to the next study, and report it. Do not edit code, thresholds, seeds or
tests; do not rerun a study to change its result.

**The cap.** Each scenario is charged against the deadline once, when it first starts, and the
decision is kept in `$OUT/cache/<study>/cap.json`. A scenario that does not fit is cut to a
shorter prefix automatically; that is expected and needs no action. Never rerun a cut scenario.
**Resume** after an interruption (power, Docker restart) only: rerun the identical command with
the same `DEADLINE` and `--cache`; say so in the report.

## 4. Hand back

1. Copy each `$OUT/ref/<study>` output's artifacts into its `tests/canonical/<dir>/` (LF), commit
   them with message `X59: reference-only comparator runs` and push. Do not change
   `pending_reference`; the X59 thread registers.
2. Zip `$OUT/logs`, `$OUT/deadline.txt`, every `$OUT/cache/*/cap.json` and the step 1 outputs
   (skip files over 20 MB) and push it to esbraun/cleverly-beta-plans branch `x59-smoke` as
   `_x59/main-logs.zip` (`git add -f`). Do not open a PR. List the zip's contents before pushing.
3. Tell the coordinator, for the X59 thread: the subject commit, the results commit, each step's
   exit and PASS/FAIL, each study's wall time, any cut scenario (from `cap.json`), the guard
   counts, and the plans commit of the zip.
4. Mark Study queue row 51 done in TRACKER.md through a plans PR as usual.
