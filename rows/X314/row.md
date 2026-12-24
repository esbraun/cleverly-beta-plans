---
priority: S3
title: [Give DR-TMLE a variance that holds in sparse regions](scope.md)
status: waiting for independent review of plan rev 4 at `codex/x314-extension-read` @ 0f799471d689.
hold: no registered run until the plan is amended and reviewed again, see [the review](independent-plan-review.md)
owner: Codex X314
next: Repeat [outside review](independent-plan-review.md) on [plan](plan.md), [solver scope](solver-scope.md), [bound analysis](bound-analysis.md) and [boundary design](boundary-design.md). Keep hold until reviewer clearance.
---

## Log

- 2026-12-22: opened from X151-F18's review and the refit of its `DRTMLE_scale` cell.
- 2026-12-23: Codex X314 claimed the row for planning.
- 2026-12-23: Claim merged in #2369. Planning compares a single mechanism in the curve and correction with changing only the sparse-arm diagnostic.
- 2026-12-23: Shared inference, support, tier and evidence files with X237, X313, X315, X316, X319 and X321. First ready lands first subject to prior dependencies. X314 takes earlier merges. [Pins](coordination.md).
- 2026-12-23: Plan rev 1 proposes a warning without changing numerical inference. Review the merged revision before coding.
- 2026-12-23: Review of #2380 at e7c5ca3307ca found one major and three minors. Rev 2 preserves warning reasons, specifies the bounded control, corrects a tail bound and adds user guidance.
- 2026-12-23: Plan rev 2 (#2391, db2688185e5c) passed repeat review. Start on `codex/x314-sparse` @ b8da26d12e79.
- 2026-12-23: All 54 exact-law module tests passed on `codex/x314-sparse` @ 3a02210cf23. The [existing evidence audit](evidence-audit.md) identifies eleven standing studies and excludes both t-reference studies.
- 2026-12-23: `codex/x314-sparse` @ 9fe68653ab3. The warning reads the final corrected coefficients and calibrated initial weights. The 131 exact-law and propensity tests passed at 9fe68653ab3.
- 2026-12-24: Runtime reviewed through ae56aed0b2f and evidence through bf9f8f81ce6. One blocker and three majors in total. All eleven historical manifest hashes match.
- 2026-12-24: All four findings resolved on `codex/x314-sparse` @ db64d09b1447. Repeat review clean. Begin study design.
- 2026-12-24: Declared ten smoke and pilot settings on `codex/x314-sparse` @ 970ca1e5a8fa. Static checks only. See [mechanical brief](pilot-brief.md).
- 2026-12-24: Integrated X237 (#1303), [review clean](x237-review.md). [Pilot design](pilot-review.md) and [operations](operations-review.md) cleared after repeat reviews 2 through 4. All three slots occupied. No launch.
- 2026-12-24: Run-only runner monitoring capacity under [the brief](pilot-brief.md) at plans b3648179b6e4. No reservation. Separate registration preparation on `codex/x314-harness` @ 4ba220db5b9 keeps the pilot pin unchanged.
- 2026-12-24: Adapters passed [repeat review](adapter-review-2.md) through 4bfd1be26ce. Pre-registration [PR body](pr-body.md) records affected studies and waivers. Docs at 9228e567b4f. No pilot launch yet.
- 2026-12-24: Integrated X321 (#1307) on `codex/x314-harness` @ 42e467df5ab. No change to the reviewed two-sided pilot. Still waiting for one VM.
- 2026-12-24: One Spot VM launched at 13:37:58 UTC on the approved x314-pilot-a wave. Two hours reserved at up to USD 0.26. No certification draws. X317 and X325 order confirmed in both logs.
- 2026-12-24: All 19 driver and design tests passed. Smoke files on `codex/x314-pilot-ckpt` @ cdf106bfe2de. The 4,000-draw pilot started at 13:40:43 UTC.
- 2026-12-24: All 4,024 files verified on `codex/x314-pilot-ckpt` @ 11b74042d4ff. VM and disk gone. Estimated USD 0.0685. Pilot requires D and W extension. Preserve all exits.
- 2026-12-24: Extension implementation and operations cleared for D and W only. Three slots occupied at last check, no reservation. The three-hour preview estimated USD 0.39.
- 2026-12-24: Predeclared [predictive sizing](sizing.md) before examining extension outcomes. A run-only agent monitors capacity for the brief at 966146db7188. No launch yet.
- 2026-12-24: Same order with X317 and X325 on support, fold code and docs. [Coordination log](coordination.md).
- 2026-12-24: Sizing rev 2 answers [three minor findings](sizing-review.md). No changes to binding gates.
- 2026-12-24: [Sizing repeat](sizing-review-2.md) cleared rev 2. Initial tests and tail calculations pushed through 3009995923e. Extension runner monitoring capacity.
- 2026-12-24: One Spot VM confirmed at 14:50:40 UTC for x314-ext-a, USD 0.39 reservation. [Forecast review](projection-review.md) found one minor. [Next brief](forecast-brief.md) pending clearance.
- 2026-12-24: Three extension tests passed. Six smoke files verified at f5d768ff432b. Pilot started 15:02:28 UTC. [Forecast code](projection-review-2.md) and [operator repeat](forecast-ops-review-2.md) resolved through fc4b3f216c0 and c56f1a14dd9e. Draft registered backup tooling through 57d7b9b602e3 awaits review.
- 2026-12-24: At 20.28 minutes, 132.6 draws/min projected 96.6 minutes for fits. Snapshot at 4cc146de9889. Registered [backup](backup-review-2.md), [wrapper](wrapper-review-2.md) and [push](push-review.md) through 2fafcb308287. Linux fixture pending.
- 2026-12-24: Eric asked for an independent review of this row's plan now, and of its change before the cleverly-tmle PR merges, by a session from outside the row. Running pilots go on. Before a registered run starts, read `independent-plan-review.md` here. When the change is ready, set the status to "waiting for independent review" with the commit, and merge only once a clean one is in this folder.
- 2026-12-24: At 42 minutes, 126 draws/min projected 101.6 minutes for fits, within reservation. Snapshot at 793fd557da60. [Provisional shard instructions](shard-brief.md) passed [repeat review](shard-ops-review-2.md) through f75e70700c4e. No dispatch.
- 2026-12-24: X326 #1310 (`claude/project-thread-r5yci1` @ e9bc7c70f880) before X314 (`codex/x314-predictive` @ fc4b3f216c0) on inference.md, recorded-before.md and tests/tiers.py. X314 takes the earlier merge and preserves X326 entries.
- 2026-12-24: [Independent review of plan rev 2](independent-plan-review.md) found a blocker: on law S the default propensity bound causes much of the shortfall. The running extension may finish and be read. On [hold](../../guide/process.md#holds) otherwise.
- 2026-12-24: Hold acknowledged at 404f2aaeeedf. X314 owns diagnosis and fixes. The forecast on `codex/x314-predictive` @ fc4b3f216c0 is suspended. 8,410 extension draws on `codex/x314-extend-ckpt` @ 590d10f3f5d7.
- 2026-12-24: Rev 3 responds to all six findings at 189005790790. Endpoint objective repair first. Keep warning identity on the same solver and disclose solver-induced movements separately. Waiting for outside review.
- 2026-12-24: Rev 4 addresses the [early return and L findings](plan-review-3.md) at 0f799471d689. [Extension](extension-results.md) verified on `codex/x314-extend-ckpt` @ a153ba6c72fd, 12,808 files. VM and disk absent. Estimated USD 0.2398. Operator cleanup denied. Hold remains.
