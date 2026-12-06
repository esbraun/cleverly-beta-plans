# X151 progress

## Current state

- State: S1 read 2026-12-06: blocker confirmed, filed X151-F1 (fix table rank 1b, owner X151
  thread), sent to the coordinator. Fix plan comes next for it (needs first-hand theory reads via
  the local research thread); audit C2-C7 continues in parallel.
- The X163 dominant-weight crash is X150-F2 (filed, not refiled). X147-F3 is X147's.
- promises.md first pass and probes p01 to p07 done. Scale route `probes/sampling_route.py`
  smoked on the X145 harness; R0 specs and `run_r0.sh` in Scratch /tmp/audit-X151 (to run next).
- Branches: plans `claude/project-thread-04a0pn`. cleverly-tmle: none yet.
- Open PRs: the plans PR of this branch.
- Running jobs: none. Scratch: /tmp/claude-0/x151-s1 (S1 outputs; delete once the PR merges), /tmp/audit-X151.
- Open decisions: none.
- X151-F2 (blocker) filed 2026-12-06: JK1 columns declared BRR read supported with an SE 5.5x too
  small (probe p09). Fix not started.
- X151-F1 fix plan rev 1 at `fixes/F1/plan.md`; plan review 1 (Opus medium) running.
- R0 cells done (all usable, overhead 2 to 12 s, peak about 1 design copy above data); L0 n and p
  ladders running (`/tmp/audit-X151/run_ladder.sh`, log `/tmp/audit-X151/ladder.log`, resumable).
- Candidate minors (for the findings review): string weights silently coerced (p08); a string
  case-control outcome gives a raw ValueError (check X147-F6); a classifier as `phase_one_learner`
  gives scikit-learn's raw error (p01); cross-fitted point estimate moves with `replicates=` +
  `strata=` though docs say "unchanged" (p02, docs).
- Next step: X151-F1 plan review remediation; X151-F2 fix plan; ladders to evidence file; C2-C7.
- Pinned cleverly-tmle commit: 7fec4e78. Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost psutil`.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: thread started; S1 declared (alarm X150-F5); X150-F2 reproduced (dominant weight).
- 2026-12-06: S1 design reviews 1 and 2 (run as is); S1 run, blocker confirmed: X151-F1.
