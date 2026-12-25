---
priority: S3
title: [Give DR-TMLE a variance that holds in sparse regions](scope.md)
status: waiting for independent review. Focused repeat on library `codex/x314-availability-fix` @ 26a892ca2a3b0dbeae753083b1e5956a1c09a555 under [rev 12](plan.md).
hold: no launched run and no cleverly-tmle merge until the candidate no longer refuses the registered missing-outcome fits, by leaving the shared-route checks out or by showing no loss, and findings 2 and 3 are answered, see [the fourth review](independent-plan-review-4.md)
owner: Codex X314
next: Outside reviewer, please repeat [route_probe.py](route_probe.py) on 40 keys per kind and [fit_probe.py](fit_probe.py) on M1000 auto 15 and M2000 auto 165 per [review 4](independent-plan-review-4.md) and [protocol](frozen-acceptance.md). The complete treatment step is unchanged. Please report any new loss by key and reason.
---

## Log

- 2026-12-22: opened from X151-F18's review and the refit of its `DRTMLE_scale` cell.
- 2026-12-23: Codex X314 claimed the row for planning.
- 2026-12-23: Claim merged in #2369. Planning compares a single mechanism in the curve and correction with changing only the sparse-arm diagnostic.
- 2026-12-23: Shared inference, support, tier and evidence files with X237, X313, X315, X316, X319 and X321. First ready lands first subject to prior dependencies. X314 takes earlier merges. [Pins](coordination.md).
- 2026-12-24: [Earlier plans, reviews, pilot and extension log](early-log.md). Warning work on `codex/x314-predictive` @ fc4b3f216c0. See [shared pins](coordination.md).
- 2026-12-24: Eric asked for an independent review of this row's plan now, and of its change before the cleverly-tmle PR merges, by a session from outside the row. Running pilots go on. Before a registered run starts, read `independent-plan-review.md` here. When the change is ready, set the status to "waiting for independent review" with the commit, and merge only once a clean one is in this folder.
- 2026-12-24: [Extension, X326 order, first independent hold and numerical repairs](solver-log.md). X326 precedes X314 on inference, recorded-before and tiers.
- 2026-12-24: [Independent review of plan rev 5](independent-plan-review-2.md): 1 blocker, 2 majors. The likelihood repair and root recovery leave law S unchanged, because targeting under the active bound moves small propensities far from their fit. Fix findings 1 to 3 before any launched run. Hold kept.
- 2026-12-24: Second review acknowledged. [Docs minor](solver-doc-review.md) fixed on `codex/x314-solver-docs` @ 93376101877. Outside reviewer please stage clearance for GCP-only bulk frozen validation after diagnosis and design review. The launcher blocks held rows. No development or merge until full clearance.
- 2026-12-24: [Access request](frozen-access.md) and [reviewed trace](trace-brief-review.md) at #2564 (fa221b56fd21). [Targeting derivation](targeting-options.md), [acceptance](frozen-acceptance.md) and [count options](selection-options.md) provisional. No simulation or dispatch. [Handoff](../../handoffs/X314.md).
- 2026-12-24: [Traces of S draws 7, 35 and 44](frozen-traces.md) supplied, no launch needed. Draws 7 and 44 leave in one solved bounded step whose free proposal stays put, draw 35 after a failed search whose endpoint is accepted. A better root search cannot fix it. Hold kept.
- 2026-12-24: [Trace verification, plan revisions 6 and 7 and treatment integration](treatment-log.md).
- 2026-12-24: [Rev 8](plan.md) on #2596 (3aca8f43eff7) answers [shared audit](route-audit.md). [Replay](replay-review-2.md) and [refusal](refusal-review-2.md) repeats clean. Library `codex/x314-treatment` @ 066b8519f64. Independent review requested. No launch.
- 2026-12-24: [Rev 9](plan.md) on #2599 (d5d3a459e0c0) addresses projection and learner rollback. [B1](missing-review-8.md) clean, starting implementation on `codex/x314-treatment` @ 35739201f69. Hold unchanged.
- 2026-12-24: [B2](legacy-review-9.md) and [adaptive](adaptive-review-9.md) plan repeats clean. 25 fixed missing-data checks passed through `codex/x314-treatment` @ 07e95999cd5. Integrating guarded callers. No launch.
- 2026-12-24: [Numerical repeat](missing-numeric-review-2.md) clean. DR callers and [fixed checks](progress.md) on `codex/x314-treatment` @ 2a5dadc2c28. Review in progress. Preparing shared failure records. No launch.
- 2026-12-24: [Status](status-review.md) wording fixed. DR repeats pending on `codex/x314-treatment` @ 70ea162899e. Adaptive work from a6ba68fc361. No launch.
- 2026-12-24: Pause shared work at `codex/x314-treatment` @ a0e7ec11fe2 for outside findings in #2608. [DR entry](dr-entry-review-2.md) and [transaction](missing-transaction-review-2.md) repeats clean. Preserve the reviewer log position below. No launch.
- 2026-12-24: X314 and X330 share `_support_rows.py`. Before X330 branches, a ready X314 may land first. Once X330 starts the split, X330 lands first. The later change builds on the merged registry and preserves earlier labels. X314 historical edits at `codex/x314-sparse` @ b8036ff0f3dc are not ready.
- 2026-12-24: [DR entry](dr-entry-review.md) and [transaction](missing-transaction-review.md) remedies on `codex/x314-treatment` @ 224c545c57c. Outside hold unchanged.
- 2026-12-24: [Third independent review](independent-plan-review-3.md): 2 blockers, 2 majors. The free step cures the displacement on S, but the repair withholds 69 of 200 ordinary fits at n = 2,000 and 44 of 60 canonical fits that the current code returns. Hold kept.
- 2026-12-24: [Rev 10](plan.md) at #2612 (3a2111a5125c) addresses [review 3](independent-plan-review-3.md). Shared work paused. Ordinary and canonical panels first. No launch.
- 2026-12-24: [Rev 11](plan.md) #2613 (32919362e7a2) clarifies [old diagnostics](panels-review-10.md). [Numeric review](numerical-review-10.md) clean. No launch.
- 2026-12-24: [Diagnostic repeat](attribution-review-11.md) clean at 32919362e7a2. Candidate work on `codex/x314-segment` from a0e7ec11fe2. Shared routes paused.
- 2026-12-24: Independent reader components at b53abdd3e5b6. [Panel](panel-review.md) fixtures strengthened, [former](former-review.md) attribution corrected, [paired repeat](paired-repeat.md) clean. 21 fixed checks passed. Replaced stale pins from #897. Outside probe pending on the same candidate.
- 2026-12-24: X329 #1315 at 8edc2e2b2456 goes first on _support_rows.py, arm leverage, TMLE, inference, summaries and docs. X314 at 68579f9b8f0 will take that merge before editing shared files and preserve the learned-rule caution. No action for X329.
- 2026-12-24: Pinned library `codex/x314-segment` @ 68579f9b8f072983fda64a1fa2a3c109cfbe8614 for the outside availability check. [Fit](probe-fit-review.md), [numerical](probe-numeric-review.md) and [caller](probe-wire-review.md) reviews complete, minors addressed. 46 fixed fit and segment checks passed. No study or shared extension. Hold retained.
- 2026-12-25: [Fourth independent review](independent-plan-review-4.md): 1 blocker, 2 majors. The limited step returns 458 of 460 ordinary and canonical fits (245 before), matches today's intervals there and does not displace S. The shared-route checks refuse 79 of 80 `mar-drtmle` and `multi-arm-mar-drtmle` fits that today's code returns. Hold kept.
- 2026-12-24: [Rev 12](plan.md) through 815c35c8af06 answers [review 4](independent-plan-review-4.md). Keep shared safeguards, fix [missing](missing-review-12.md) and [outcome](outcome-review-12.md) stopping first. Movement decision under review. Hold retained.
- 2026-12-24: [Separate availability reader](route-availability.md) at 57ce1c3a0cbf. [Design](route-design-repeat.md), [capture](route-capture-repeat.md) and [driver](route-driver-repeat-2.md) repeats clean. 26 synthetic reader checks passed. No estimator fixtures or launch. Outside repeat pending on the same candidate.
- 2026-12-24: Pushed `codex/x314-availability-fix` @ 26a892ca2a3b0dbeae753083b1e5956a1c09a555 for the focused outside repeat. [Missing](missing-code-review-12.md), [outcome](outcome-code-review-12.md) and [movement](movement-review-12.md) reviews clean. [Caller review](coupling-review-12.md) requires X141 trace synchronization before harness use or release. No fixture expansion, study or clearance.
