# X151 progress

## Current state

- STOPGAP CHOSEN 2026-12-10 (Eric: "Ship F5 as experimental stopgap"): 0.2.11 ships the arm
  leverage correction as provisional. Below its floors the label is experimental
  (`sparse_arm_plugin`). The registered validation (X151-F5; F15-F17) follows in 0.2.12.
  - Docs: cleverly-tmle e6dc31285f. `technical-reference/inference.md`, roadmap F44 and the new
    user-guide section "Treatment groups with few effective rows" say the constants (b=0, F=20,
    F_is=160, kappa, `ATT_ARM_FLOOR`=40) came from exploratory development runs (D5/D6), not
    registered validation. They also say no interval near a floor carries a validated claim.
    No code or registry entry claimed validation: `_inference_status.py` already says provisional.
  - Release note for the 0.2.11 release PR (release notes are written there): "The arm leverage
    correction for sparse treatment groups ships provisional: estimates below its floors are
    labelled experimental, and its registered validation (X151-F5) follows in 0.2.12."
  - `docs_impact --worktree` still lists branch-wide pages from F1+F5 (notebooks,
    `reading-output.md`, waivers such as `api/plotting.md`, `collaborative-tmle.md`). Fix or waive
    them in the row PR.
  - Joint F1+F5 regeneration brief: `fixes/regen/runner-brief.md` and `inventory.md`. It covers
    80 directories + 5 F1-only + `few-cluster-confirm`, about 2,063-2,301 core-h on 27 runners.
    It supersedes F1 Part 2 and `fixes/F1/property-brief.md`. `RUN`=9029c60edc, to be re-pinned
    after any tmle commit. Draft, awaiting the Opus design review.
  - Ctmle per-arm status RESOLVED (cleverly-tmle be3d6cce): the `ctmle_oat_per_arm_parametric*`
    studies admit `sparse_arm_plugin`, record a per-row flag, and report the labelled count and
    coverage per cell beside the supported coverage. The gates still read every shown interval:
    excluding labelled fits would empty cells and void the unit sizing and accounting, and the
    unconditional gate is stricter. Thresholds and seeds are unchanged.
  - Open before launch: a Docker-capable runner for 15 directories (about 333 core-h); the OVB
    replay; final constants (a D7 or registered-study change moves every row again).
  - Open for release sequencing: if 0.2.11 ships before the regeneration, every moved record
    needs a `tests/canonical/reruns-pending.md` row and its page notes. Otherwise 0.2.11 waits
    for the regeneration.
- F5 D7 DECLARED AND AMENDED 2026-12-10 (`fixes/F5/d7/`, plan rev 5.5), RUN unset: an ATT/ATC
  label floor selected monotonically from {20, 24, 28, 32, 40} on stream `x151-f5-d7`. 16 cells
  (12 gated, 4 reported), 49,600 fits, 2.9 CPU-h, 2 shards of 62 units. Pooled bar `POOL_NULL` =
  0.945, pending Eric's E4 card answer. The raw fit is the negative control; the verdict is invalid
  if it passes, if an in-sample flag fires or if errors exceed 0.005. ATC by symmetry (tmle
  9029c60e). Library: provisional `ATT_ARM_FLOOR` = 40, so the registered study is re-pinned after
  D7 ("After the run"). Precheck at `BASE_R` 2400: plausible truth F=28; predictive P(pass) at
  20/24/28/32/40 is .26/.41/.70/.85/.80, rule 6' .21; the raw control fails in >= 0.998 of draws.
  Under 0.95, rule 6' rises to 0.65. Next: a confirming review, and Eric's card.
- F5 REGISTERED STUDY REVIEWED, RUN SET 2026-12-10: `RUN` = cleverly-tmle
  d1832abbdbe16e06644e904b5b48c9d3c5aacfcd (claude/project-thread-rnoq4v). The design review's
  M1-M7 were answered there and in the brief:
  - Rule 4' tests against 0.95 over every cell-estimand (whole cell and per band, gated and
    reported) and over the pooled bands, in one Holm family. Filing is reporting.
  - D6's stratum rules (per cell: Holm 0.01 against 0.935, n >= 200; pooled: Holm against 0.95
    and CP99) are read and reported. The docstring names each deviation from plan section 7 and D6.
  - Every coverage reading reports its SE ratio. The claim says near-floor unclustered half
    widths are not calibrated (L0.02_noid ATE r 0.922, EY1 0.917).
  - Safety counts fits whose status outranks the sparse label as labelled, and reports them.
  - The brief's rates now come from `COST`, and progress is checked against `plan`.
  - Family forecast unchanged at 0.9507. Next: start shards core 1/4-4/4 and sl 1/3-3/3.
- FINDINGS FILED 2026-12-10, owner X151, pending Eric's acceptance (residuals the registered study
  reports but does not claim; development numbers from the study's inputs):
  - X151-F15, the ATT/ATC near the floor, c_lab in [F,2F), the F14 residual. Pooled dev
    mix6_noid + ATT6_0.9_noid + SATT0.02_4 ATT: 2546/2732 = 0.932. Forecast pass at a 0.935 gate:
    0.009 at the run's 2384 fits (0.017 at 2x, 0.034 at 4x); 0.36 at 0.92. Not gated; the claim
    says ATT/ATC below 2F is not claimed.
  - X151-F16, the steep-tail families (D5 group C). S0.01_4 ATE: 1195/2000 supported, 0.931,
    r 0.875. S0.01_4 EY1: 0.924, r 0.872. SATT0.01_3 ATT: 0.924, r 0.912.
  - X151-F16 addendum (D7 declaration), the ATT15 residual. At c_lab >= 40, ATT15_0.8 covers
    1832/1948 = 0.9405 and ATT15_0.85 1430/1519 = 0.9414, about 0.005 under 0.945. It is a
    law-specific finding, not a floor effect.
  - X151-F17, the floor cells (D5 group E). L0.01_id ATE/EY1: 89/4000 supported, 0.899.
    L0.01_noid ATE: 69 supported, 0.942.
- F5 REGISTERED STUDY DECLARED 2026-12-10 (reviewed and amended, see above). cleverly-tmle
  claude/project-thread-rnoq4v 15518d45bc: `tests/studies/sparse_arm_support.py` (+ laws, inputs,
  `tests/unit/test_sparse_arm_support.py`, once tier). Pins b=0, F=20, F_is=160, kappa (z^2+1)/2,
  transfer/label off. 34 cells, 140k replicates: 17 gated (R 4000-10400 by the Jeffreys predictive,
  multiples of 400, primaries' expected supported >= 1000), 17 reported at 2000. Gates: 12
  calibration + 17 coverage readings, bands on c_lab (boundary [F,2F), near-floor [F,4F/3)) and the
  clustered stratum c_fac < F gated at 0.935, rule 3' a/b; family-wise forecast 0.9507 (lowest row
  0.986, stratum arm). Mutation controls raw / wrong_arm / att_weight / A0 power >= 0.9998;
  weights_ignored on C4 is a fixed-threshold control. Not claimed: small clustered ATT stratum,
  clustered bands under 200 fits (L0.01_id ATE/EY1). Seeds `sparse-arm-support` (crc32 per cell).
  Cost about 6.5 core-h (core, 4 shards) + 63 core-h (SL, 3 shards). Brief:
  `fixes/F5/registered/runner-brief.md`.
- F5 D6 DONE 2026-12-10: SELECTED A2 (`fixes/F5/d6/result/result.md`, plans 71d1882a). 4 shards,
  0 errors/violations. A0 (D5 rule) and A1 fail the clustered stratum rules (pooled ~0.94); A2
  passes (contrast 0.950, arm mean 0.948); T fails controls. Shipped on cleverly-tmle
  claude/project-thread-rnoq4v 1fe9d85bfe: CLUSTER_ARM_ALLOWANCE = (z^2+1)/2, TRANSFER False,
  LABEL False; inference.md updated; D6 TODOs removed. Rule 4' files L0.01_id ATE/EY1 (82 fits,
  0.890; owner X151, scoped out like the small ATT stratum). Post-run twin-check fix (precedence of
  few_cluster_plugin on 1 mix6 row) does not move the selection. Next: registered
  `sparse-arm-support` declaration (pins b=0, F=20, F_is=160, kappa A2) + design review; joint
  F1+F5 regen brief (sklearn<1.10 pin+assert); Eric's ship-sooner card pending.
- F5 D6 AMENDED per the design review (2026-12-10; `fixes/F5/d6/design-review.md` applied; `RUN`
  unset until a confirming review). Five arms through the library's own rule (cleverly-tmle
  f07a51ada9, three constants at the D5 defaults), in selection order: A0 the null arm (D5 rule);
  A1 transfer kappa (1/c_fac - 1/r_fac), expected to fail; A2 bracket kappa / c_fac; A3 4 / c_fac
  (top of D5's b grid, clustered only); T twin label, measured, not expected selectable. Terms apply
  only where treatment varies within clusters. 26 cells, 188k fits on x151-f5-d6, 11.5 CPU-h
  budgeted (about 8 measured) in 4 shards. Rules 1-2 now gate only the c_fac < F bands (plus one
  pooled stratum band per group, "small" and untested below 400 fits, i.e. ATT); a guard fails an
  arm on any full-rule rejection outside the stratum that A0 does not show; the full rules are
  report-only and A0's outside rejections go to rule 4'. Per-law twin H0 d >= -0.015 (E4's
  0.95 - 0.935), Holm 0.01 over 34; control share 0.99; rule 6' when no arm passes. OC under the
  amended rules, conditional on D5: plug-in A2 0.70 / A3 0.18 / rule 6' 0.12; beta-binomial
  shrunk (tau^2 = 0, full pooling to family means; twins unshrunk, so pessimistic on rule 3) A3
  0.33 / A2 0.18 / rule 6' 0.48. Next: confirming review, then pin `RUN` in a one-line commit and
  launch.
- F5 D5 DONE (2026-12-10; `fixes/F5/d5/result/result.md`, plans 1126f4ec). SELECTED b = 0,
  F = 20, F_is = 160 (rung 16F; 20/40/80 fail). Rule 1' passes marginally (min p 2.12e-05 against
  Holm step 1.75e-05, L0.02_id EY1 [F, 4F/3)); rule 2' near-floor 0.9434 contrast / 0.9417 arm
  mean; 3'(a) shares at least 0.9956; rule 6' none; 0 errored. Calibration (key 45d84bab81): ATE
  0.9428, EY1 0.9520, no flag, b = 0 stands. Twin test pooled d -0.0063, upper bound +0.0007, no
  trigger. Rule 1' / rule 4' disagreement on L0.02_id is by design (0.935 at Holm 0.01 over 570
  tests against 0.95 at Holm 0.05 over 285): no bug. Rule 4' files 14 cells and 5 bands (all
  L0.02_id); rule 5 has no routed finding, residual families S0.01_4, SATT0.01_3, ATT30_0.8_id EY1,
  L0.01_id, W EY0 persist. Grouped responses in result.md: (A) L0.02_id clustered near-floor
  shortfall (c_fac < F stratum 0.906 / 0.918 against twin 0.934 / 0.942; per-law twin z -2.7) is a
  defect: recommend a declared D6 fresh run of the clustered L-ladder and ATT30 cells comparing a
  clustered-only allowance on vs_cl with the twin label, per-law twin test; (B) ATT30_0.8_id, L0.02_noid
  EY1 at the 0.935 tolerance; (C) steep-tail truncation documented limit, cross-ref X182-F5 (SL
  cell 0.945 against 0.931: partly learner-made); (D) ATT6_0.9/mix6_noid ATT, size the registered
  ATT control; (E) L0.01, n 33-46; (F) in-sample W EY0, n 1-3. Library constants set at
  cleverly-tmle 7850bdf692 (targeted tests pass; four TestAGoldenCopy failures in
  test_support_label.py and an unjudged prose finding on two untouched pages predate it; the full
  fast suite was not run). ERIC DECIDES: (1) register and ship with (A) as a filed blocker and
  documented limit, or hold for D6; (2) owners and acceptance for (B)-(F) in the Red-cell owners
  table. Next: D6 declaration if (1) holds; the registered `sparse-arm-support` declaration pinning
  (0, 20, 160) with the rule 4'-listed cells reported, not gated, under the filed findings (plan
  §7); the joint F1+F5 regeneration brief replacing F1 Part 2; then fold-in.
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
- 2026-12-10: F5 D5 ran (phase A, SL, phase B). Selected b = 0, F = 20, F_is = 160; calibration
  keeps b = 0; twin test no trigger. Rule 1'/4' reconciled (different null and level, no bug).
  Result write-up and exploratory per-law readings of the committed units (`d5/result/`, plans
  1126f4ec; nothing rerun). Constants set in cleverly-tmle 7850bdf692 with TODOs pointing to d5.
- 2026-12-10: F5 D6 declared (`fixes/F5/d6/`: code, 12 tests passing, declaration, smoke, precheck,
  runner brief with `RUN` unset). Library: cleverly-tmle 7985598c28 and 606979f13b
  (`CLUSTER_ARM_*` constants and `ArmCount`, with TODOs citing D6; test_arm_leverage passes 46). The
  smoke ran 1200 fits in 54 s with 0 errors and 0 violations. Nothing launched.
- 2026-12-10: F5 D6 amended per the design review (A: stratum-gated rules 1-2 with A0 guard; B: A3
  = allowance 4, no transfer; C: twin margin 0.015; D: OC re-run plain and shrunk; F: wording).
  cleverly-tmle f07a51ada9 (TODO comment names A3; test_arm_leverage parametrised over A1-A3, 47
  pass); `test_d6_select.py` 15 pass. Smoke re-run (1200 fits, 49 s, 0 errors, 0 violations,
  0.15 s a fit). About 0.4 CPU-h for OC and smoke. Nothing launched; `RUN` unset.
- 2026-12-10: F5 D6 run (4 runners, ~35-41 min each) and selection: SELECTED A2. tmle 94f84a48bb,
  1fe9d85bfe set the constants (test_arm_leverage 47 pass; cluster/summary targeted tests: same 16
  failures as the base, none new).
- 2026-12-10: F5 registered `sparse-arm-support` declared at cleverly-tmle 15518d45bc (design
  tests 9 pass; provenance, seed-roots, tiers and arm-leverage tests pass); smoke 4 reps a core
  cell and 1 SL fit, 0 errors, parity 0, safety 0 mismatches, C4 drop 0.5 / width 1.09. Runner
  brief written with `RUN` unset. Design review next.
- 2026-12-10: Regen brief design review fixed (B1-B3, M1-M8, m1-m6) in `fixes/regen/`: OVB, OVB-plugin
  and riesz_weak_overlap unconditional (OVB-plugin measured ~25 core-h, was 228); Docker rows local
  (cloud dockerd starts but R images fail to build: CRAN blocked); sklearn<1.10 pin and RUN checks
  in every set-up; env files, PID/done polling, scoped checkpoints, push retry, red-verdict rule,
  asymmetric refresh step. M6 dropped riesz_direct (reproduces; no Riesz label column). M7 V3-vs-V0
  byte check added lmtp_clustered_ltmle to S1. Total ~2,081 core-h; F5/regen-inventory.md historical.
  Nothing launched.
