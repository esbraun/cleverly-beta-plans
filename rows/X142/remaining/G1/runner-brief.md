# Runner brief: regenerate the `learner-assessment-dose` supplement on X142 G1

Run-only. Sonnet 5.5, medium effort. Report back to the X142 thread (it interprets and registers).
Do not change code, thresholds, seeds, tests or artifacts, and do not rerun to change a result.

**Why.** X142 part G1 fixes the sign of the principal component that picks the coverage test's
three local points. The supplement's local-test readings move (README.md here); nothing else in
the study changes. Design review: Opus medium, READY WITH MINORS (all taken), 2026-12-18.

**Commit.** esbraun/cleverly-tmle, branch `claude/x142-g1`, commit `19aa228857` (or the branch
head if the X142 thread names a newer one in the thread that started you; nothing else).

**Steps.**
1. `git clone` (or fetch) cleverly-tmle; `git checkout claude/x142-g1`; check
   `git rev-parse --short=10 HEAD` is the commit above and `git status` is clean.
2. Make an environment with the dev extra: `uv sync --extra dev` (or
   `python -m venv .venv && .venv/bin/pip install -e '.[dev]'`).
3. Set `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
   NUMEXPR_NUM_THREADS=1`.
4. Run, from the repository root:
   `uv run --extra dev python -m tests.canonical.learner_assessment_dose.supplement --output /tmp/lad-supplement --jobs 4`
   It refuses to start unless the tree is clean, HEAD equals its upstream and cleverly comes
   from this tree's `src`. Expected wall time: about 8 minutes on 4 cores (1,200 keys).
5. Keep the session active for the whole run: run it in the foreground, or in the background
   with a foreground `sleep 240; tail -3 <log>` loop. Never end the turn while it runs; cloud
   machines restart idle sessions and kill background jobs. After a restart, start it again with
   a new empty `--output`: finished keys are checkpointed under
   `~/.cache/cleverly/runs/learner-assessment-dose-supplement/<commit>/checkpoints/` and reused.
6. On success it prints "copied 6 files ... to tests/canonical/learner_assessment_dose/supplement".
   Commit exactly those six files (`manifest.json`, `readings.parquet`, `replay.csv`,
   `rows.parquet`, `run.log`, `summary.csv`) with the message
   "Regenerate the learner-assessment-dose supplement on X142 G1" and push to
   `claude/x142-g1`. Push is short; there are no partial results to checkpoint.
7. If it writes `replay-miss.json` or `failures.json` and exits non-zero, commit nothing; report
   the file's content.

**Report** to the X142 thread: the commit you pushed, the wall seconds from `run.log`, and
`git diff HEAD~1 -- tests/canonical/learner_assessment_dose/supplement/summary.csv`.
Open no PR.
