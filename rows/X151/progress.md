# X151 progress

## Current state

- State (2026-12-07): X151-F2 fix in review-approved PR cleverly-tmle #1012 (branch
  `claude/x151-f2-replicate-type`), waiting on CI, then admin-merge (merge commit). X151-F1 fix
  plan rev 3 at `fixes/F1/plan.md` (reviews 1 and 2 with remediation tables); narrow rev-3 check
  running. A decision card asks Eric to accept three support-label changes (few treated clusters
  or one dominant cluster lose `supported`; uniform 2-18 sizes at J = 9 to 11 lose it;
  `simultaneous_bands()` refused below floor(K + 0.5) = 40); working assumption: accept.
- Next for F1: rev-3 check verdict, then D1 development study (about 13 core-hours: runner brief),
  then implementation, then the registered `cluster-mass-concentration` study (about 15 core-hours).
- Audit: C3 (p08), C4 (p10, fuzzer at /tmp/audit-X151/fuzz), C5 (p07, fuzzer labels), C6 (R0,
  ladders, `rows/X136/audit-evidence-X151.md` draft: RETIME the 100k/300k rungs of weights and
  two-phase on a quiet machine), C7 (p10), C2 extra (p11: ATT/ATC under case-control and two-phase
  unbiased, mean z within 0.3, no alarm), tutorials sampling-weights and survey-nonresponse
  reproduce their stored outputs and their text matches.
- Routed, not refiled: case-control/two-phase availability mismatch appended to X147-F8; the C-TMLE
  crash on rr/or/mean1 is X147-F2; point `result.plot()` leaves its figure registered with pyplot
  (all five designs, p10) is for X181 (tell the coordinator).
- Candidate minors (findings review): string weights silently coerced (p08); string case-control
  outcome raw ValueError (check X147-F6); classifier as `phase_one_learner` gives scikit-learn's raw
  error (p01); cross-fitted point estimate moves with `replicates=` + `strata=` though docs say
  "unchanged" (p02, docs); case-control + `cluster=` refusal text says "Two-phase sampling" (p10).
- Branches: plans `claude/project-thread-04a0pn`; cleverly-tmle `claude/x151-f2-replicate-type`.
- Running jobs: none in the background besides reviews. Scratch: /tmp/audit-X151, /tmp/claude-0/x151-s1,
  /tmp/claude-0/x151-f1-plan, /tmp/claude-0/x151-f2.
- Pinned cleverly-tmle commit: 7fec4e78. Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost psutil`.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: thread started; S1 declared (alarm X150-F5); X150-F2 reproduced (dominant weight).
- 2026-12-06: S1 design reviews 1 and 2 (run as is); S1 run, blocker confirmed: X151-F1.
- 2026-12-06: X151-F2 fixed (structural check per replicate type), impl review approve with fixes,
  remediated, re-review approve; PR #1012 opened.
- 2026-12-06: F1 plan rev 2 (Opus high), review 2 approve with fixes; rev 3 written.
- 2026-12-06: fuzzer on point-cluster, point-weights, point-case-control; p10, p11; ladders done;
  tutorials re-executed.
