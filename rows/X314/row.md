---
priority: S3
title: [Give DR-TMLE a variance that holds in sparse regions](scope.md)
status: fifth independent review of [plan rev 12](plan.md) done at library 26a892ca2a3b, hold kept. The three repairs work. Two registered studies still lose fits.
hold: no launched run and no cleverly-tmle merge until no registered property cell of the affected studies loses fits that today's code returns, and the movement-limit rule can be passed, see [the fifth review](independent-plan-review-5.md)
owner: Codex X314
next: Owner, make the missing-outcome ratio veto a diagnostic, accept an unfinished finite outcome step as a partial step, apply the exclusion zone to the accepted probability, and widen the held-fit definition. Check with [cell_probe.py](cell_probe.py) and [route_probe.py](route_probe.py), then ask for a repeat with the commit.
---

## Log

- 2026-12-22: opened from X151-F18's review and the refit of its `DRTMLE_scale` cell.
- 2026-12-23: Codex X314 claimed the row for planning.
- 2026-12-23: Claim merged in #2369. Planning compares a single mechanism in the curve and correction with changing only the sparse-arm diagnostic.
- 2026-12-23: Shared inference, support, tier and evidence files with X237, X313, X315, X316, X319 and X321. First ready lands first subject to prior dependencies. X314 takes earlier merges. [Pins](coordination.md).
- 2026-12-25: X337 plan 37a5b945b808 and X314 at 26a892ca2a3 share iterative.py and targeting.py. First ready lands first. The later change takes the merged solver and rechecks outcome floors, coupled stopping, carries and affected evidence.
- 2026-12-24: X54 #1318 at d378e9b13337 goes first on _support_rows.py, inference, registry and tiers. X137 #1319 at 4951a706ff27 goes first on recorded-before.md. X314 at 26a892ca2a3 takes prior merges.
- 2026-12-24: X313 #1317 at 069171ee71c0 and X319 #1316 at a35d6dd102e6 go before X314 at 26a892ca2a3 on _support_rows.py, tmle.py and inference under the agreed order. X314 takes earlier merges.
- 2026-12-24: [Earlier plans, reviews, pilot and extension log](early-log.md). Warning work on `codex/x314-predictive` @ fc4b3f216c0. See [shared pins](coordination.md).
- 2026-12-24: Eric asked for an independent review of this row's plan now, and of its change before the cleverly-tmle PR merges, by a session from outside the row. Running pilots go on. Before a registered run starts, read `independent-plan-review.md` here. When the change is ready, set the status to "waiting for independent review" with the commit, and merge only once a clean one is in this folder.
- 2026-12-24: [Extension, X326 order, first independent hold and numerical repairs](solver-log.md). X326 precedes X314 on inference, recorded-before and tiers.
- 2026-12-24: [Independent review of plan rev 5](independent-plan-review-2.md): 1 blocker, 2 majors. The likelihood repair and root recovery leave law S unchanged, because targeting under the active bound moves small propensities far from their fit. Fix findings 1 to 3 before any launched run. Hold kept.
- 2026-12-24: Second review acknowledged. [Docs minor](solver-doc-review.md) fixed on `codex/x314-solver-docs` @ 93376101877. Outside reviewer please stage clearance for GCP-only bulk frozen validation after diagnosis and design review. The launcher blocks held rows. No development or merge until full clearance.
- 2026-12-24: [Access request](frozen-access.md) and [reviewed trace](trace-brief-review.md) at #2564 (fa221b56fd21). [Targeting derivation](targeting-options.md), [acceptance](frozen-acceptance.md) and [count options](selection-options.md) provisional. No simulation or dispatch. [Handoff](../../handoffs/X314.md).
- 2026-12-24: [Traces of S draws 7, 35 and 44](frozen-traces.md) supplied, no launch needed. Draws 7 and 44 leave in one solved bounded step whose free proposal stays put, draw 35 after a failed search whose endpoint is accepted. A better root search cannot fix it. Hold kept.
- 2026-12-24: [Trace verification, plan revisions 6 and 7 and treatment integration](treatment-log.md).
- 2026-12-24: [Revisions 8 and 9 and shared-route work](treatment-log.md#shared-route-work-before-review-3) paused at a0e7ec11fe2.
- 2026-12-24: X314 and X330 share `_support_rows.py`. Before X330 branches, a ready X314 may land first. Once X330 starts the split, X330 lands first. The later change builds on the merged registry and preserves earlier labels. X314 historical edits at `codex/x314-sparse` @ b8036ff0f3dc are not ready.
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
- 2026-12-25: [Smoke brief](route-smoke-brief.md) at 12f744032977. [Operator](route-operator-repeat.md) and [VM](route-vm-repeat.md) repeats clean. [Handoff](../../handoffs/X314.md) updated. No launch. Outside repeat still pending.
- 2026-12-24: Pushed `codex/x314-availability-fix` @ 26a892ca2a3b0dbeae753083b1e5956a1c09a555 for the focused outside repeat. [Missing](missing-code-review-12.md), [outcome](outcome-code-review-12.md) and [movement](movement-review-12.md) reviews clean. [Caller review](coupling-review-12.md) requires X141 trace synchronization before harness use or release. No fixture expansion, study or clearance.
- 2026-12-25: X140 (cleverly-tmle #1320 at 38840381b4dd) goes first on `docs/roadmap.md`. X314 at 26a892ca2a3b remains held. Build its later F44(f) edit on the merged roadmap.
- 2026-12-25: [Fifth independent review](independent-plan-review-5.md): 2 blockers, 1 major. The repairs work: 0 of 360 route fits and 0 of 400 ordinary fits are lost. But the ratio veto refuses 33 of 40 `mechanism_drift` fits of `composite-missing-drtmle`, and the outcome step refuses 19 of 240 `projection-methods` fits. Today's code returns all of these. Hold kept.
