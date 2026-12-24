---
priority: S3
title: [Give DR-TMLE a variance that holds in sparse regions](scope.md)
status: independent review of plan rev 9 done, 2 blockers. Plan amendment needed.
hold: no launched run and no cleverly-tmle merge until the treatment step returns ordinary and canonical fits as reliably as the current default and the amended plan is reviewed, see [the third review](independent-plan-review-3.md)
owner: Codex X314
next: Answer [the third review](independent-plan-review-3.md), findings 1 to 4, before more work on shared routes. Name the pushed library commit in the status for the reviewer to probe.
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
- 2026-12-24: [Access request](frozen-access.md) and [reviewed trace](trace-brief-review.md) at `codex/x314-frozen` @ cdb566472645. [Targeting derivation](targeting-options.md), [acceptance](frozen-acceptance.md) and [count options](selection-options.md) provisional. No simulation or dispatch. [Handoff](../../handoffs/X314.md).
- 2026-12-24: [Traces of S draws 7, 35 and 44](frozen-traces.md) supplied, no launch needed. Draws 7 and 44 leave in one solved bounded step whose free proposal stays put, draw 35 after a failed search whose endpoint is accepted. A better root search cannot fix it. Hold kept.
- 2026-12-24: Verified [three trace hashes](frozen-traces.md) from #2570. [Rev 6](plan.md) at `codex/x314-free-target` @ 995f5a8be0d3 chooses free auto Q-guard treatment, transaction safety, and error-based count selection. Outside review requested. Never dispatch these traces.
- 2026-12-24: [Rev 7](plan.md) at `codex/x314-target-review` @ c2d19603256f addresses [numerical](plan-numeric-6.md), [transaction](plan-review-6.md) and [forecast](plan-evidence-6.md) findings before implementation. Repeat and outside clearance pending.
- 2026-12-24: [Numerical repeat](plan-numeric-7.md) minor answered at dfa71fa1be65. [Evidence repeat](plan-evidence-7.md) clean. Treatment implementation on `codex/x314-treatment` @ 24734ad679c includes X317. Outside review pending. No launch.
- 2026-12-24: [Certificate repeat](certificate-review-2.md) clean. Block work on `codex/x314-treatment` @ 2f965ef672a. 63 small deterministic fixtures passed through 3a4cb29c29c. Integrating safety. Hold stays.
- 2026-12-24: [Step and path repeat](step-review-2.md) clean. Policy fixtures passed after correction. [Integration](routing-notes.md) on `codex/x314-treatment` @ b1fc0f11f44. Outside hold remains.
- 2026-12-24: Library codex/x314-treatment @ 49ebfc76cc8 integrated X326. Remediating [transaction](transaction-review.md) and [correction](influence-review.md) blockers. See [checks and next steps](progress.md). Outside review still pending. No launch.
- 2026-12-24: Library `codex/x314-treatment` @ 7409961a85d. [Correction responses](influence-review.md) and [checks](progress.md). Public failure fixtures now pass. Finishing closing diagnostics, replay and downstream safeguards. Hold unchanged.
- 2026-12-24: [Transaction](transaction-review-2.md) and [correction](influence-review-2.md) repeats clean. Replay and refit work on `codex/x314-treatment` @ d41202d0d05. Outside review pending.
- 2026-12-24: [Entry findings](entry-review.md) on required training and evaluation predictions. Fixing batches on `codex/x314-treatment` from 939ede429e8. Replay and refusal reviews ongoing. Independent plan hold unchanged.
- 2026-12-24: [Entry repeat](entry-review-2.md) clean. [Replay](replay-review.md) and [refusal](refusal-review.md) remedies on `codex/x314-treatment` @ 1ec466eee88. No launch.
- 2026-12-24: [Shared route blockers](route-audit.md) require a separate repair plan. [Downstream checks](progress.md) passed through `codex/x314-treatment` @ 066b8519f64. Frozen proposal unchanged. No launch or merge.
- 2026-12-24: [Rev 8](plan.md) on `codex/x314-route-plan` @ 856e2937212a answers [shared audit](route-audit.md). [Replay](replay-review-2.md) and [refusal](refusal-review-2.md) repeats clean. Library `codex/x314-treatment` @ 066b8519f64. Independent review requested. No launch.
- 2026-12-24: [Rev 9](plan.md) on `codex/x314-route-reviews` @ bfadaa06f411 addresses projection and learner rollback. [B1](missing-review-8.md) clean, starting implementation on `codex/x314-treatment` @ 35739201f69. Hold unchanged.
- 2026-12-24: [B2](legacy-review-9.md) and [adaptive](adaptive-review-9.md) plan repeats clean. 25 fixed missing-data checks passed through `codex/x314-treatment` @ 07e95999cd5. Integrating guarded callers. No launch.
- 2026-12-24: [Numerical repeat](missing-numeric-review-2.md) clean. DR callers and [fixed checks](progress.md) on `codex/x314-treatment` @ 2a5dadc2c28. Review in progress. Preparing shared failure records. No launch.
- 2026-12-24: X314 and X330 share `_support_rows.py`. Before X330 branches, a ready X314 may land first. Once X330 starts the split, X330 lands first. The later change builds on the merged registry and preserves earlier labels. X314 historical edits at `codex/x314-sparse` @ b8036ff0f3dc are not ready.
- 2026-12-24: [DR entry](dr-entry-review.md) and [transaction](missing-transaction-review.md) remedies on `codex/x314-treatment` @ 224c545c57c. Outside hold unchanged.
- 2026-12-24: [Third independent review](independent-plan-review-3.md): 2 blockers, 2 majors. The free step cures the displacement on S, but the repair withholds 69 of 200 ordinary fits at n = 2,000 and 44 of 60 canonical fits that the current code returns. Hold kept.
