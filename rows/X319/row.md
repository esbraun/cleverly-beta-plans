---
order: 214.6
priority: S1
title: [Correct projection and working-model intervals that rest on few rows or clusters](scope.md)
status: done; cleverly-tmle [1316](https://github.com/esbraun/cleverly-tmle/pull/1316) merged as `36e56a91`
owner: Claude thread "Implement few-row interval correction [X319]"
next: none
---

## Log

- 2026-12-23: X319 opened, found by the X318 plan.
- 2026-12-23: Claimed for the plan phase.
- 2026-12-24: Plan phase finished after six reviews. Released for the implementation phase.
- 2026-12-24: Claimed for the implementation phase.
- 2026-12-23: X299 (`codex/x299-wald` @ 06d43aef940), X237 #1303 and X319 share estimators/base.py. Trial merges clean. First ready lands first between X237 and X299, then X319 builds on both. Keep the single getter read and check test_projection_wald.py against the new X319 joint reference, especially the chi-square witness.
- 2026-12-23: X315 and X319 (`claude/project-thread-95tudv` @ 410c9018558) may share tmle.py, roadmap and inference docs. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X319 (`claude/project-thread-95tudv` @ 410c9018558) may share tmle.py, influence.py and inference docs. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-24: X319 #1316 at a35d6dd102e6 goes before X314 at 26a892ca2a3 on _support_rows.py, tmle.py and inference under the agreed order. X314 takes earlier merges.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X319 (`claude/project-thread-95tudv` @ 410c9018558) on tmle.py and inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-23: X315 (`codex/x315-variance` @ 868a7ec526b) and X319 (`claude/project-thread-95tudv` @ 7afc3a49d78) also share tests/tiers.py. First ready lands first subject to existing dependencies. X315 takes earlier merges and checks the combined tier list before PR. No hold requested.
- 2026-12-24: X316 (`codex/x316-risks` @ 3ad68fdb34a), X237 #1303, X313 @ d8cb83cba73 and X319 @ 7afc3a49d78 share tests/tiers.py. X316 and X237 also touch tests/docs_map.py. First ready lands first within existing dependencies. X316 takes earlier merges and preserves the other entries before PR. No hold requested.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X319 (`claude/project-thread-95tudv` @ 7afc3a49d78) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: X315 (`codex/x315-variance` @ 4acf85dd4e6) shares _arm_leverage.py with X319 (`claude/project-thread-95tudv` @ d36fd988253). First ready lands first. X315 takes earlier merges and checks pooled weights and labels before PR.
- 2026-12-25: study read and registered, all 261 gates pass. PR 1316 opened. X333 opened for the fold-targeting error.
- 2026-12-25: Second independent review, of the fixes in `f419db36...b5268477`, and its check landed ([check](independent-review-2-check.md)). No blocker. Three majors to fix before the merge: a coefficient or joint test that reads an empty cell is still shown below the 1% share (1, 2), and separated cells of bounded outcomes that touch an end of the link's range are shown (7). The study stands.
- 2026-12-25: Third independent review, of the fix `1652ab22`, and its check landed ([check](independent-review-3-check.md)). One major, found by the check: a working model still shows an empty cell when the modifier is far from 0. It is fixed before the merge together with two minor findings (a supported level withheld by rounding, and a real loading that passes) by one rule. The study stands. A last repeat reads that fix only.
- 2026-12-25: Fourth independent review, of `a35d6dd1..91e82a0d`, and its check landed ([check](independent-review-4-check.md)). One major to fix before the merge: a point working model can still show an empty cell, with coverage 0. The tried patch reads the empty directions from the scored rows, which ends the tolerance question. The study stands. No further independent repeat is needed.
- 2026-12-24: X319 #1316 91e82a0d1f24 precedes X316 (codex/x316-risks @ 42b6aabcc3b) on shared files. X316 takes the merge before its PR. No action for X319.
- 2026-12-25: The fourth check's fix is in `92c4b048`. A fresh check of it found two gaps beside it (calibration at an empty arm, and a blip projection that withheld every node), fixed in `482e8188` and checked again. X336 opened for two older gaps. No further review is needed.
- 2026-12-25: PR 1316 took main with X313 and X137. The combined code refits 420 committed samples of the study to the bit, so the study needs no `recorded-before.md` row. Merged after green CI, with the full suite.
