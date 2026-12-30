---
order: 109
title: Few-cluster intervals: part (l), cells for the other estimates below the default floors
status: claimed 2026-11-29 after parts (j) and (k) closed (cleverly-tmle #921, plans #1077); roadmap X54 part (l): ATT, ATC, `rr`/`or`, a second `LTMLE` contrast, dynamic regime mean, survival and competing-risk curves, working-model coefficients, other panel designs. Plan `rows/X54/plan.md` (studies S-l1 `few-cluster-point-estimands`, S-l2 `few-cluster-longitudinal-designs`, S-l3 `few-cluster-longitudinal-msm`; three PRs). Progress `rows/X54/progress.md`
owner: cloud thread "Register X54 S-l3 minimum cluster counts"
next: S-l1 (#1001), S-l2 (#1318) and S-l3 (#1324) merged, so part (l) is delivered. The rerun of S-l3's low counts is on cleverly-tmle `claude/x54-l3-rerun-register`, not merged. Open: X380 merged (#1371); it waits for one main that also has X353 and X385, then reruns what they move and registers ([cost](rerun-l3-cost.md)). Part (h) stays. State in progress.md "Current state".
hold: no merge of the registration of S-l3's rerun until the second rerun is in it and a repeat of the independent review is clean (independent-review-l3-rerun-check.md). The second rerun itself may launch
---

## Log

- 2026-12-24: X54 #1318 at d378e9b13337 goes first on _support_rows.py, inference, evidence registry and tiers. X314 at 26a892ca2a3 takes prior merges.
- 2026-12-25: Independent review of the S-l2 change (`eccc61e2...3b61fe58`) and its check landed ([check](independent-review-l2-check.md)). No blocker. Two majors to fix before the merge: equal plans get different floors (B1), and a stochastic plan near "always" reads the measured density's floor (M5). No measured floor moves. The repeat reads that fix only.
- 2026-12-25: Repeat of the independent review, on the fix `b3233f21...72155316`, and its check landed ([check](independent-review-l2-2-check.md)). One major to fix before the merge: a constant rule on a continuous dose crashes `ParametricGFormula`. The cap stays. No further repeat is needed after a fix of that kind.
- 2026-12-24: X54 #1318 d378e9b13337 precedes X316 (codex/x316-risks @ 42b6aabcc3b) on shared files. X316 takes the merge before its PR. No action for X54.
- 2026-12-25: Independent review of the S-l3 change (`48012281...ba354396`) and its check at `25364f4d` landed ([check](independent-review-l3-check.md)). Two blockers to fix before the merge: a coefficient that few clusters decide (B1) and a saturated model with few followers (B3) lose their few-cluster label. No recorded floor moves and no study reruns.
- 2026-12-25: S-l2 merged (cleverly-tmle #1318, `4bf8bdd7`): 367 of 448 estimate kinds have a measured floor below 40 clusters, 81 read 40. The reviews are closed. Follow-ups are in progress.md.
- 2026-12-25: S-l3 merged (cleverly-tmle #1324, `8d4b2260`). 65 entries are raised until the rerun of the low counts is registered.
- 2026-12-28: The first rerun of S-l3's low counts finished: 8,398 of 8,806 cells pass and 38 floors rise. The implementation review of its registration found three floors that were not rerun and fail on the changed code ([review](implementation-review-l3-rerun.md)). A second rerun reads every remaining count that a floor rests on.
- 2026-12-28: The independent review of the rerun's registration (`7780ae27...3bfad3c2`) and its check landed ([check](independent-review-l3-rerun-check.md)): 1 blocker, 0 majors, 3 minors, all found by the review of the finished change. The blocker, that floors which were not rerun can fail on the changed code, is also finding 1 of the implementation review. The second rerun is needed, and 654 of its 2,896 configurations settle it. Hold set for the merge only. A repeat is due after it.
- 2026-12-29: The second rerun (runners V0 to V7) is almost done: of 13,998 cells read so far 5 fail, all on the three floors of 20 that the review found. Main moved under it. On `15be3f69` (X337) rare standard errors are up to 60 times their mean, and a count of 11 clusters that passed now fails. The cause is a defect of X319's correction, opened as X380 (closed, cleverly-tmle #1371). The registration waits for its fix, then reruns the counts the fix moves.
- 2026-12-30: X380 merged (cleverly-tmle #1371, `ef521ad4`). About 700 CPU-hours are expected for the pending rerun ([cost](rerun-l3-cost.md)). One campaign after X353 and X385 merge serves all three.
