# X158 A1 runner brief

Study: `external-review/library-audit-2026-12-06/evidence/X158/studies/A1-plan.md` (Rev 9, declared after 8 design reviews). Driver and
commands: `external-review/library-audit-2026-12-06/evidence/X158/studies/a1/README.md` (follow it exactly). Runner model: Sonnet 5.5,
medium effort. The runner only runs: it must not change code, thresholds, seeds, tests or the
declaration, and must not rerun anything to change a result.

## Setup

- cleverly-tmle: clone, `git checkout --detach 192fddd6` (on branch `claude/x158-f2`), make the
  venv as the repo's README says (`pip install -e ".[dev]" "scikit-learn<1.10"`). The driver refuses any other commit
  or a modified `src/`.
- cleverly-beta-plans: `git checkout -B claude/x158-a1-run origin/claude/x158-a1-run`. Results go
  to `external-review/library-audit-2026-12-06/evidence/X158/studies/a1/results/` on that branch. Push nowhere else; open no PR.
- Set the thread environment variables in the README (one BLAS thread per process) and run
  `nproc` processes at once.

## Steps

0. Design test and smoke (README step 0). The smoke must print `smoke PASSED`.
1. The contrast pilot (README step 1, 5 chunks), then `read.py --pilot` into
   `results/pilot-reading.txt`. Commit, push, and send the reading to the row thread "Audit
   dose-response curves (X158)". Go on to step 2 without waiting.
2. The cells (README step 2, 132 chunks, gated cells first). About 21 core-hours on free cores.
3. The reading (README step 3) into `results/reading.txt`; commit, push, report to the row
   thread with the reading attached.

## Keeping the run alive and handoff-ready

- The cloud machine restarts when the session sits idle and kills background jobs. Keep the
  session active for the whole run: foreground check-and-wait polling every few minutes (for
  example a loop that waits until the chunk count changes), never ending the turn mid-run.
- After any restart, restore `results/` from the last push and rerun the same `run_chunks`
  command: finished chunks exit at once and partial chunks resume from their checkpoints.
- Commit and push `results/` at least hourly and after each finished cell
  (`git add external-review/library-audit-2026-12-06/evidence/X158/studies/a1/results && git commit -m "X158 A1 results: <what>" && git push origin claude/x158-a1-run`).
- A `FAILED` line in the failures log, an exit 3 or a `STOP:` line ends the run: do not relaunch,
  push what exists, and report the log lines to the row thread.
