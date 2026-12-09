# X151 progress

## Current state

- State (2026-12-07 05:xx Z): X151-F2 fixed and merged (cleverly-tmle #1012). X151-F1: D1 ran
  (no candidate passed), Fable proposal reviewed, plan rev 5.1 adopted with fixes (plan-review-3),
  D2 built (61 cells, 207,600 fits) and design-reviewed (d2/design-review-1.md, fixes applied).
  Runner brief `fixes/F1/d2/brief.md` (commit 5e35eaa3, RUN f66e5f82); two Sonnet runners
  requested from the coordinator, results on `claude/x151-f1-d2-results-shard1` and `-shard2`.
- Open decisions: Eric's card on D2's reading rules (a), (b), (c) ("Decisions for Eric" in
  plan.md); answers go in `fixes/F1/d2/decisions.json` before anyone runs `d2_select.py` on `d2:`
  units (it refuses until then; run it from the branch head). Eric chose to decide label changes
  after D2: bring each with measured coverage and widths.
- Filed: X151-F3 (small-n SE inflation, minor), F4 (clustered ATT, major), F5 (row-sparse arm,
  blocker, in fix table with F1; coordinator: X151 owns it, note in X146 progress via plans #1410),
  F6 (conservative variance at 40 clusters, minor).
- Next for F1: merge D2 shards, record decisions, select, plan rev 6, implementation, registered
  study.
- Audit: C3 (p08), C4 (p10, fuzzer at /tmp/audit-X151/fuzz), C5 (p07, fuzzer labels), C6 (R0,
  ladders, `rows/X136/audit-evidence-X151.md` draft: RETIME the 100k/300k rungs of weights and
  two-phase on a quiet machine), C7 (p10), C2 extra (p11: ATT/ATC under case-control and two-phase
  unbiased, mean z within 0.3, no alarm), tutorials sampling-weights and survey-nonresponse
  reproduce their stored outputs and their text matches.
- Routed, not refiled: case-control/two-phase availability mismatch appended to X147-F8; the C-TMLE
  crash on rr/or/mean1 is X147-F2; point `result.plot()` leaves its figure registered with pyplot
  (all five designs, p10) is for X181 (tell the coordinator).
- Minors filed 2026-12-07 (coverage.md written): X151-F7 (text weights cast silently), F8
  (classifier as `phase_one_learner`), F9 (docs: `replicates=` with `strata=` changes the
  cross-fitted split), F10 (case-control + `cluster=` refusal text); the text case-control outcome
  is X147-F6 (also-seen line added). All for the X151 minors PR.
- Branches: plans `claude/project-thread-04a0pn` (PR #1404 open), `claude/project-thread-04a0pn-x146-note` (#1410).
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
- 2026-12-07: coverage.md written (C1 to C7, T1; probe outputs rerun at 7fec4e78 in probes/out, p12
  to p15 added, support cross-check run on the fuzz output); minors filed as X151-F7 to F10, the
  text case-control outcome added to X147-F6.
