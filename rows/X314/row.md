---
priority: S3
title: [Give DR-TMLE a variance that holds in sparse regions](scope.md)
status: waiting for independent review of plan rev 7 at `codex/x314-target-review` @ c2d19603256f with [frozen acceptance](frozen-acceptance.md).
hold: no launched run, the three traces included, and no cleverly-tmle merge until the bound-active targeting fix is chosen and the amended plan reviewed, see [the second review](independent-plan-review-2.md) and [the traces](frozen-traces.md)
owner: Codex X314
next: Review [rev 7](plan.md) with [responses](independent-plan-review-2.md), [numerics](plan-numeric-6.md), [evidence](plan-evidence-6.md) and fixed-key checks. No launch under hold.
---

## Log

- 2026-12-22: opened from X151-F18's review and the refit of its `DRTMLE_scale` cell.
- 2026-12-23: Codex X314 claimed the row for planning.
- 2026-12-23: Claim merged in #2369. Planning compares a single mechanism in the curve and correction with changing only the sparse-arm diagnostic.
- 2026-12-23: Shared inference, support, tier and evidence files with X237, X313, X315, X316, X319 and X321. First ready lands first subject to prior dependencies. X314 takes earlier merges. [Pins](coordination.md).
- 2026-12-24: [Earlier plans, reviews, pilot and extension log](early-log.md). Warning work on `codex/x314-predictive` @ fc4b3f216c0. See [shared pins](coordination.md).
- 2026-12-24: Eric asked for an independent review of this row's plan now, and of its change before the cleverly-tmle PR merges, by a session from outside the row. Running pilots go on. Before a registered run starts, read `independent-plan-review.md` here. When the change is ready, set the status to "waiting for independent review" with the commit, and merge only once a clean one is in this folder.
- 2026-12-24: At 42 minutes, 126 draws/min projected 101.6 minutes for fits, within reservation. Snapshot at 793fd557da60. [Provisional shard instructions](shard-brief.md) passed [repeat review](shard-ops-review-2.md) through f75e70700c4e. No dispatch.
- 2026-12-24: X326 #1310 (`claude/project-thread-r5yci1` @ e9bc7c70f880) before X314 (`codex/x314-predictive` @ fc4b3f216c0) on inference.md, recorded-before.md and tests/tiers.py. X314 takes the earlier merge and preserves X326 entries.
- 2026-12-24: [Independent review of plan rev 2](independent-plan-review.md) found a blocker: on law S the default propensity bound causes much of the shortfall. The running extension may finish and be read. On [hold](../../guide/process.md#holds) otherwise.
- 2026-12-24: Hold acknowledged at 404f2aaeeedf. X314 owns diagnosis and fixes. The forecast on `codex/x314-predictive` @ fc4b3f216c0 is suspended. 8,410 extension draws on `codex/x314-extend-ckpt` @ 590d10f3f5d7.
- 2026-12-24: Rev 3 responds to all six findings at 189005790790. Endpoint objective repair first. Keep warning identity on the same solver and disclose solver-induced movements separately. Waiting for outside review.
- 2026-12-24: Rev 4 addresses the [early return and L findings](plan-review-3.md) at 0f799471d689. [Extension](extension-results.md) verified on `codex/x314-extend-ckpt` @ a153ba6c72fd, 12,808 files. VM and disk absent. Estimated USD 0.2398. Operator cleanup denied. Hold remains.
- 2026-12-24: [Rev 4 internal repeat](plan-review-4.md) clean at a14e890b1a02. [Extension review](extension-results-review.md) rounding corrected. Separate solver work on `codex/x314-solver` from 2239d9229ed. Outside review pending. No launches.
- 2026-12-24: Objective correction and regression tests on `codex/x314-solver` @ f2b4c9f53e7. [Two feasible-root issues](mechanism-review.md) need separate recovery and repeat review. Rev 5 at 468db967d19a pending clearance.
- 2026-12-24: [Stopping repeat](outcome-review-2.md) clean on `codex/x314-solver` @ 1bb4914f9b2. [Recovery review](plan-review-5.md) minor answered in 14a7a207a971. Static root implementation in progress. No launches.
- 2026-12-24: [Recovery repeat](recovery-review-4.md) on `codex/x314-solver` @ 7cc6d29ab1d confirms the interior plateau fix but finds reversed search under rounding. [Check brief](solver-checks.md) reviewed, must repin before use. No launches.
- 2026-12-24: [Clean recovery repeat](recovery-review-5.md) on `codex/x314-solver` @ 613d6582743. Documentation on `codex/x314-solver-docs` @ 37d99ae85a8. [Linux checks](solver-checks.md) await outside plan clearance. [Probe](probe-design.md) and [warning](standing-crosswalk.md) maps provisional.
- 2026-12-24: [Independent review of plan rev 5](independent-plan-review-2.md): 1 blocker, 2 majors. The likelihood repair and root recovery leave law S unchanged, because targeting under the active bound moves small propensities far from their fit. Fix findings 1 to 3 before any launched run. Hold kept.
- 2026-12-24: Second review acknowledged. [Docs minor](solver-doc-review.md) fixed on `codex/x314-solver-docs` @ 93376101877. Outside reviewer please stage clearance for GCP-only bulk frozen validation after diagnosis and design review. The launcher blocks held rows. No development or merge until full clearance.
- 2026-12-24: [Access request](frozen-access.md) and [reviewed trace](trace-brief-review.md) at `codex/x314-frozen` @ cdb566472645. [Targeting derivation](targeting-options.md), [acceptance](frozen-acceptance.md) and [count options](selection-options.md) provisional. No simulation or dispatch. [Handoff](../../handoffs/X314.md).
- 2026-12-24: [Traces of S draws 7, 35 and 44](frozen-traces.md) supplied, no launch needed. Draws 7 and 44 leave in one solved bounded step whose free proposal stays put, draw 35 after a failed search whose endpoint is accepted. A better root search cannot fix it. Hold kept.
- 2026-12-24: Verified [three trace hashes](frozen-traces.md) from #2570. [Rev 6](plan.md) at `codex/x314-free-target` @ 995f5a8be0d3 chooses free auto Q-guard treatment, transaction safety, and error-based count selection. Outside review requested. Never dispatch these traces.
- 2026-12-24: [Rev 7](plan.md) at `codex/x314-target-review` @ c2d19603256f addresses [numerical](plan-numeric-6.md), [transaction](plan-review-6.md) and [forecast](plan-evidence-6.md) findings before implementation. Repeat and outside clearance pending.
- 2026-12-24: [Numerical repeat](plan-numeric-7.md) minor answered at dfa71fa1be65. [Evidence repeat](plan-evidence-7.md) clean. Treatment implementation on `codex/x314-treatment` @ 24734ad679c includes X317. Outside review pending. No launch.
- 2026-12-24: [Certificate repeat](certificate-review-2.md) clean. Block work on `codex/x314-treatment` @ 2f965ef672a. 63 small deterministic fixtures passed through 3a4cb29c29c. Integrating safety. Hold stays.
