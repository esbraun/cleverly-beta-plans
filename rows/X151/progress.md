# X151 progress

## Current state

- F5 D5 DECLARED, NOT LAUNCHED (2026-12-10): D4 ran (phase A, SL) and selected none: rule 6'
  (`fixes/F5/d4/result/`, commit 79cec5e2). At F = 20 rules 1', 2' and 3'(b) pass at every b;
  3'(a) fails on the ATT only (law average 0.9876 < 0.99); F = 15 fails rule 1' (L0.01_noid EY1,
  ATE near the floor). Phase B not run. Review `fixes/F5/d4/review-rule6.md` (fbfb2de5): rule 6'
  stands, F5 does not ship on D4; the ATT/ATC label count must read the one-ε contrast column
  pooled over both arms, (n_t + S_c)²/(n_t + Q_c); factor unchanged; no threshold moves; fresh
  stream. Done: plan rev 5.3 addendum (6b.3, 6b.7 item 3); `fixes/F5/d5/` (code, witness and
  mutation tests, outcome-blind precheck, declaration, runner brief, smoke). Precheck: ATT 3'(a)
  law average at F = 20 0.9869 -> 0.9961; OC P(rule 6') 0.000, P(F = 15) 0.015-0.035, expected
  selection F = 20 at b = 0-1. Clustered ATT label stays on the row pooled count (6b.3 lead rule),
  a deviation from the review's "cluster-sum analogue" wording: for the pre-run design review.
  Library: cleverly-tmle `db1ffa44cc` on `claude/project-thread-rnoq4v` (pooled label count,
  factor unchanged, TODO(X151-F5) pointing at D5). Next: design review of d5, then set `RUN=` in
  `fixes/F5/d5/runner-brief.md` and launch A (2 shards), SL (3), B (3) after selection; 60.3 CPU-h.
- SHIP-SOONER CARD PENDING WITH ERIC (F5 for 0.2.11): (i) ship the correction as a stopgap,
  explicitly experimental, no validation claim, release note citing D4's rule 6' (recommended by
  the row thread for users now; shipped ATT coverage 0.84-0.90 at low counts is exploratory
  evidence only); (ii) leave F5 out until D5 (the review's preference); (iii) hold the release for
  D5. No answer yet.
- FREEZE LIFTED (12-09 19:25Z): Eric chose E3 = correct and label and E4 = 0.935 per cell, 0.95 pooled
  (`fixes/F5/d3/decisions.json`). F1 Part 2 runners G1-G10 and R0-R11 never started and are held;
  G11 stopped after 7 h (idle checkpoint branch `claude/x151-f1-regen-few-cluster-adaptive-learners`
  e8e10e1a, SUPERSEDED, delete at row close). One joint F1+F5 regeneration brief replaces Part 2 after
  F5 code lands. d4 phase A (2 shards) and SL (3 shards) runners requested 19:20Z; phase B after
  selection sets RUN_B.
- F5 STATE (2026-12-09, latest): D3 selected none (no Kish floor passes: rule 1 rejects up to F=150,
  rule 3 fails from 120). Plan rev 5.2 (`fixes/F5/plan.md` section 6b) replaces label-only with an
  HC3-type 1/vs variance correction, t(vs-1) reference and a low label floor, chosen on a fresh run
  (seed stream `x151-f5-d4`, about 59 CPU-h). Confirmed ready at plans `e46d448c`
  (`fixes/F5/plan-review-1.md` "Confirmation of rev 5.2"). Cards waiting on Eric: E3 (change E1 to
  correct+label) and E4 (per-cell 0.935 null). If E3 option 1: record in `fixes/F5/d3/decisions.json`,
  ask the coordinator to hold the F1 Part 2 runners that overlap F5 (list in
  `fixes/F5/probes/out/r51_regen.txt`, about 1,419 core-h), write the d4 declaration and runner brief,
  then implement in cleverly-tmle after the FREEZE lifts and regenerate F1+F5 once (about 2,400 core-h).
- F5 d4 READY (2026-12-09): `fixes/F5/d4/` written, smoked and design-reviewed ("Design review of d4"
  in `fixes/F5/plan-review-1.md`; MOVER t fix and rule 3'(a) law-average amendment made before launch).
  Runner pin RUN=5bae430c623fc7603a253826cbde3374c2e3bf20, brief `fixes/F5/d4/runner-brief.md`
  (phase A 2 shards, SL 3 shards, B 3 shards; 60.3 CPU-h). Start only after Eric picks E3 option 1.
- F1 registered study `cluster-mass-concentration` PASSED (2026-12-09, RUN cleverly `a8e33bfe`, 4 shards,
  0 errors, units in `fixes/F1/cmc/result/units/`, `summary.json`/`summary.txt`): G0-G4 true, every
  mutation control fired, pooled safety 0.956. Routed reds, as declared: iid_mix6 ATE 0.947 and iid_mix30
  ATE/EY1/EY0 0.916/0.911/0.942 (F5); iid_mix30 ATT 0.935 (F4); conservative ct_equal40 ATE 1.118 and
  ctk12_equal40 1.175 SE ratio (F6, decision c); jk1 0.942 (F2). Next: Part 2 regenerations of
  `fixes/F1/runner-brief.md` (about 1,040 core-h; 7 validation tests stay red until then), then the
  cleverly-tmle PR. F5: D3 phase A and A-SL runners requested; Eric chose E1 = label floor (experimental), 14:35Z; recorded in `fixes/F5/d3/decisions.json`.
- State (2026-12-09 04:00Z, thread "Resolve X151 audit blockers"): Eric answered (a) i, (b) lead,
  (c) both (`fixes/F1/d2/decisions.json`). `d2_select.py` run at plans 60911f8c: SELECTED `lead`
  (0 rule-2 failures, score 56; today's rule 74 failures; F3 fails 4 at re_lnorm1_J30). Output in
  `fixes/F1/d2/result/d2_select-output.txt` and `.json`. F6's ct_equal40 EY0 passes under the lead
  (0.954); F5 stays red (mix30 ATE 0.918, EY1 0.910, SE ratio 0.88; mix6 ATE 0.946 at 0.90).
  Plan rev 6 (section 4a) written, review 4 approve-with-fixes, re-review and confirmation clean
  (`fixes/F1/plan-review-4.md`). Next: inventory (step 7) and F1 code; F5 (with F4) plan in `fixes/F5/`.
- F5/F4 plan rev 1 written (2026-12-09, `fixes/F5/plan.md`, probes in `fixes/F5/probes/`): root cause is
  too few effective rows under an arm's inverse-propensity weight (shrunk `g_n`, second-order
  remainder, noisy variance); fix is a per-estimate arm-Kish label floor `sparse_arm_plugin`
  (provisional 100, set by development study D3), then registered study `sparse-arm-support`.
  Unclustered mix6 ATT reads `supported` at 0.820 (to confirm in D3). Waiting on plan review and
  Eric's E1; TRACKER 1b/1f split proposed in the plan, not applied.
- F5/F4 plan rev 2 (2026-12-09, `fixes/F5/plan.md`) remediates plan review 1 (R1-R9, mapping in
  `fixes/F5/plan-review-1.md` "Remediation"): per-cell count-bin floor rule with no-floor and
  ample-support branches, bootstrap pilot, default-SuperLearner block (E2), smooth, ATT-ladder,
  weighted and 3-arm cells, estimator decisions, precedence table, band label. D3 about 22 CPU-h
  (60 with SuperLearner); registered study about 17 CPU-h core, up to 75. Real unclustered mix6 at
  `cd198b3d`, R = 2000: ATT 0.829 (0.806, 0.850), `supported`; ATE and EY1 0.930 also fail. Drafted
  as `fixes/F5/X151-F14-draft.md` (blocker, proposed; to be filed). Next: re-review of sections 6-7,
  file F14, Eric's E1 and E2.
- F5 D3 declared and smoked (2026-12-09, `fixes/F5/d3/`, plan rev 4.1 fixes confirmation 2's
  m1-m5): 43 `C=1` cells at R = 2000 plus the bootstrap pilot (phase A, plans `9c733212`, cleverly
  `a8e33bfe`), the SuperLearner pre-pilot and mix6 (A-SL, only if E2 funded, pin `RUN_SL`), the
  detector (B, pin `RUN_B`). Measured cost 22.4 CPU-h phase A, 62.8 with the SuperLearner block
  (plan said 31 / 70). Rule 3 finding: ct_equal100's ATT count (median 534) fails rule 3 at
  F = 200 and 300 and sits near the bar at 150. Next: launch phase A in 4 runner threads from
  `fixes/F5/d3/runner-brief.md`; Eric's E2 decides A-SL and B; then `d3_select.py select`.
- Open decisions (answered 12-09, kept for history): Eric's card on D2's reading rules (a), (b), (c) ("Decisions for Eric" in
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
- 2026-12-07: D2 shards 1 and 2 ran and merged.
- 2026-12-07: coverage.md written (C1 to C7, T1; probe outputs rerun at 7fec4e78 in probes/out, p12
  to p15 added, support cross-check run on the fuzz output); minors filed as X151-F7 to F10, the
  text case-control outcome added to X147-F6.
- 2026-12-09: decision cards (a), (b), (c) posted to Eric.
- 2026-12-09: Eric answered (a) i, (b) lead, (c) both; D2 selection run, `lead` selected.
- 2026-12-09: plan rev 6 written; review 4 + re-review remediated; confirmation clean.
- 2026-12-09: F5/F4 plan written (fixes/F5/plan.md): arm-Kish label floor, D3 then registered
  study; probes and outputs in fixes/F5/probes/ (about 4.5 CPU-hours).
- 2026-12-09: F5 plan rev 2 (review 1 remediated); R6 run: unclustered mix6 ATT 0.829 at R = 2000,
  drafted as X151-F14; rev 2 probes in fixes/F5/probes/ (about 0.3 CPU-hours, `cd198b3d`).
- 2026-12-09: F5 plan rev 3 (re-review items 1-11 remediated): Holm failure tests plus a pooled
  boundary bar, fixed routed set, safety gate on the not-`supported` share, registered rows at
  R >= 2000, SuperLearner detector block; probes `oc_floor.py` (no fits) and `lab_w3.py`
  (cleverly-tmle `f0ae0abd`, 7 CPU-seconds). D3 about 28 / 67 CPU-hours, registered about 20 core
  / 135 with both optional blocks.
- 2026-12-09: F5 plan rev 4 (confirmation items 1-6 remediated): boundary rows at 8000 supported
  replicates with an honest fallback; higher D3 rungs (43 cells) so calibration has readings at
  every regular candidate; control 4 re-tuned (w/g 0.59F, power 0.995 at 0.92); bootstrap-SE
  SE-ratio test (false fail 0.003-0.011 under t(5), against up to 0.32 for the fixed spread);
  F = 300 unresolved, rule 6 = return to review; detector on supported replicates. Probes
  `oc_floor2.py`, `se_sd_check.py`, `b2_holm.py` (no fits). D3 about 31 / 70 CPU-hours,
  registered about 24 core / 29 with fallback / 144 with both optional blocks.
- 2026-12-09: F5 D3 declaration, runner brief, code and tests (`fixes/F5/d3/`, run commit `9c733212`;
  15 tests pass); smoke at cleverly-tmle `a8e33bfe` (all cells, 0 errors; selection runs end to
  end, `review@60` at 20 replicates as expected). Measured `C=1` 0.24 s, bootstrap 4.7 / 29 s, one
  SuperLearner fit 155 s: D3 22.4 CPU-h (phase A, 4 shards of 5.6), 62.8 with E2. Plan rev 4.1:
  m1-m5 fixed, rule 3 statement corrected (ct_equal100), truths by quadrature. Probe
  `m1_boundary.py` (no fits).
