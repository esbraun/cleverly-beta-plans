---
priority: S3
title: [Give DR-TMLE a variance that holds in sparse regions](scope.md)
status: [Extension reviewed](extension-design-review.md), waiting for one GCP slot on `codex/x314-harness` @ e8935ffeb594
owner: Codex X314
next: Recheck overlap, capacity and budget. Dispatch the [extension brief](extension-brief.md) on GCP, then read once at completion.
---

## Log

- 2026-12-22: opened from X151-F18's review and the refit of its `DRTMLE_scale` cell.
- 2026-12-23: Codex X314 claimed the row for planning.
- 2026-12-23: Claim merged in #2369. Planning compares a single mechanism in the curve and correction with changing only the sparse-arm diagnostic.
- 2026-12-23: X315 and X314 (planning at b8da26d12e79) may share the F44 roadmap, variance calibration and inference docs. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X237 (`claude/project-thread-2p7gdd` @ f2bc91d981e (#1303)) may share inference docs and evidence registry. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X313 (`claude/project-thread-751ciw` @ 03b22e46480) may share arm counts, tmle.py, influence.py, evidence registry and inference docs. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X319 (`claude/project-thread-95tudv` @ 410c9018558) may share tmle.py, influence.py and inference docs. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) may share influence.py and inference docs. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X316 (`codex/x316-risks` @ b8da26d12e79) may share study registration and evidence pages. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-23: Plan rev 1 proposes a warning without changing numerical inference. Review the merged revision before coding.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X314 on inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-23: Review of #2380 at e7c5ca3307ca found one major and three minors. Rev 2 preserves warning reasons, specifies the bounded control, corrects a tail bound and adds user guidance.
- 2026-12-23: Plan rev 2 (#2391, db2688185e5c) passed repeat review. Start on `codex/x314-sparse` @ b8da26d12e79.
- 2026-12-23: X314 (`codex/x314-sparse` @ b8da26d12e79) and X237 (#1303 @ f2bc91d981e) also share _support.py. First ready lands first under #2375. X314 will preserve the width checks when taking earlier merges.
- 2026-12-23: All 54 exact-law module tests passed on `codex/x314-sparse` @ 3a02210cf23. The [existing evidence audit](evidence-audit.md) identifies eleven standing studies and excludes both t-reference studies.
- 2026-12-23: `codex/x314-sparse` @ 9fe68653ab3. The warning reads the final corrected coefficients and calibrated initial weights. The 131 exact-law and propensity tests passed at 9fe68653ab3.
- 2026-12-24: Runtime reviewed through ae56aed0b2f and evidence through bf9f8f81ce6. One blocker and three majors in total. All eleven historical manifest hashes match.
- 2026-12-24: All four findings resolved on `codex/x314-sparse` @ db64d09b1447. Repeat review clean. Begin study design.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X315 (`codex/x315-variance` @ 11729a2a8d0) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X316 (`codex/x316-risks` @ d895409fdc6) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X237 (`claude/project-thread-2p7gdd` @ f2bc91d981e) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X313 (`claude/project-thread-751ciw` @ d8cb83cba73) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X319 (`claude/project-thread-95tudv` @ 7afc3a49d78) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: Declared ten smoke and pilot settings on `codex/x314-sparse` @ 970ca1e5a8fa. Static checks only. See [mechanical brief](pilot-brief.md).
- 2026-12-24: Integrated X237 (#1303), [review clean](x237-review.md). [Pilot design](pilot-review.md) and [operations](operations-review.md) cleared after repeat reviews 2 through 4. All three slots occupied. No launch.
- 2026-12-24: Run-only runner monitoring capacity under [the brief](pilot-brief.md) at plans b3648179b6e4. No reservation. Separate registration preparation on `codex/x314-harness` @ 4ba220db5b9 keeps the pilot pin unchanged.
- 2026-12-24: Adapters passed [repeat review](adapter-review-2.md) through 4bfd1be26ce. Pre-registration [PR body](pr-body.md) records affected studies and waivers. Docs at 9228e567b4f. No pilot launch yet.
- 2026-12-24: X315 (`codex/x315-variance` @ 4acf85dd4e6) shares _arm_leverage.py with X314 (`codex/x314-harness` @ 9228e567b4f). First ready lands first. X315 takes earlier merges and checks pooled weights and labels before PR.
- 2026-12-24: Integrated X321 (#1307) on `codex/x314-harness` @ 42e467df5ab. No change to the reviewed two-sided pilot. Still waiting for one VM.
- 2026-12-24: X314 (`codex/x314-harness` @ 42e467df5ab) shares tmle.py, summary vocabulary and inference docs with X325 (#1308 @ 7a1953686b86). Existing first-ready order applies. X314 takes earlier merges and preserves clustered refusals.
- 2026-12-24: One Spot VM launched at 13:37:58 UTC on the approved x314-pilot-a wave. Two hours reserved at up to USD 0.26. No certification draws. X317 and X325 order confirmed in both logs.
- 2026-12-24: All 19 driver and design tests passed. Smoke files on `codex/x314-pilot-ckpt` @ cdf106bfe2de. The 4,000-draw pilot started at 13:40:43 UTC.
- 2026-12-24: All 4,024 files verified on `codex/x314-pilot-ckpt` @ 11b74042d4ff. VM and disk gone. Estimated USD 0.0685. Pilot requires D and W extension. Preserve all exits.
- 2026-12-24: Extension implementation and operations cleared for D and W only. Three slots occupied at last check, no reservation. The three-hour preview estimated USD 0.39.
- 2026-12-24: Predeclared [predictive sizing](sizing.md) before examining extension outcomes. A run-only agent monitors capacity for the brief at 966146db7188. No launch yet.
