---
order: 193
priority: S3.2
title: [Check that the joint band control can distinguish zero gain](scope.md)
status: S3 cleverly-tmle #1302 merged, verified on main at 4c0ee924831
owner: Codex X210
next: None for the audit. Local runner scratch cleanup was denied and reported.
---

## Log

- 2026-12-23 Codex X210 claimed the standalone EFA-027 fix for planning against cleverly-tmle main e4fbbc29054e.
- 2026-12-23 Plan rev 1 on `codex/x210-plan` @ c0fa1d57b296 preserves the registered criteria and adds a descriptive paired check. X210 edits only the default-band evidence paragraph in docs/technical-reference/inference.md. X237, X288, X301, X313, X318, X321 and X323 have separate sections. First ready lands first subject to existing dependencies. X210 will incorporate earlier merges before PR and resolve any conflict on its side. No hold requested.
- 2026-12-23 Review 30a6759e2379 found two more attribution claims. Adopted finding 1 in plan rev 2. The same first-ready order covers tests/unit/test_method_evidence.py. X210 adds a survival check near the joint controls, separate from X318 #1300 (`claude/project-thread-hp3eyb` @ 0c2d8b794b6), X313 and X237. X210 takes earlier merges before PR.
- 2026-12-23 Independent repeat review cleared finding 1. No new rule, study or rerun. Implementation follows plan 7ee81a72d380.
- 2026-12-23 Ten targeted checks passed at f3029692767. No changes to the registered predicates. All three shared VM slots occupied. No X210 launch.
- 2026-12-23 At 2167189dc89 the 13 focused tests, changed-file Ruff and docs impact passed. Statistical review found stale stacked quantile figures. Implementation review found a pandas warning and PR wording nit. GCP shared slots still occupied.
- 2026-12-23 Fixed all review findings. Three targeted tests passed without warnings. No change to a registered rule. All three VM slots occupied, check brief ready.
- 2026-12-23 Merged X318 into the branch with identical X210 patch. Both repeat reviews clean. Docs impact passed. Launched x210-check-a after preview and capacity check, one hour maximum at USD 0.13.
- 2026-12-23 GCP gates passed. Verified VM and disk cleanup, estimated USD 0.027. Opened cleverly-tmle #1302 at 016e63cc159 with full-ci after docs impact and overlap checks. X318 merged first.
- 2026-12-23 Docs impact and verification workflows passed. The runner reported a policy denial deleting its private local verification scratch. No retry under guide/process.md. No cloud resources remain running for X210.
- 2026-12-23 Merged cleverly-tmle #1302 at d233f593b7d after 52 passing jobs. Only two main-only reports were skipped. X301 and X288 preserved, identical patch ID 0692dd4a1dd7. Main run 51513637977 pending.
- 2026-12-23 GitHub batched queued main run 51513637977 into 51515207248 per ci.yml. Verified d233f593b7d is its parent and all X210 changes are intact. No unfinished PR CI. Removed clean library worktree.
- 2026-12-23 Closed EFA-027. Main run 51519313998 passed at 4c0ee924831 containing d233f593b7d after GitHub batched the queued pushes. Both registered criteria remain unchanged. Matched survival counts distinguish positive, zero and reversed differences without claiming a cutoff effect.
