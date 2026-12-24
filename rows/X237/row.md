---
order: 220
priority: S1
title: [Protect in-sample ATE inference with many covariates](scope.md)
status: S1 EFA-054 fix confirmed; Part A of [plan](plan.md) rev 6 merged (cleverly-tmle #1280, in #1285); Part B in PR #1303
owner: Claude project thread "Implement longitudinal width limit [X237]" (Part B)
next: Part B, merge cleverly-tmle #1303 once CI is green, then finish the row. See [progress](progress.md).
---

## Log

- 2026-12-22: claimed by the Claude project thread "X237"; plan phase.
- 2026-12-22: confirmed on cleverly-tmle 4940e26b, 1,000 fresh draws a cell ([pilot](pilot/pilot1.txt)). A binary outcome with 500 rows and 125 covariates covers .858 (SE/SD .745), all supported. The audited unbounded continuous fit is now experimental for its undeclared bounds (X185), but its reason does not name the width.
- 2026-12-22: plan rev 1 written after four pilots. The ratio of fitted columns to effective rows governs the loss.
- 2026-12-22: [plan review 1](plan-review.md): 4 blockers, 5 majors, 5 minors. All adopted in rev 2. It found that in-sample learned rules (`T43`) read supported at .589 coverage with 19 covariates; the fix is in this row.
- 2026-12-22: [plan review 2](plan-review-2.md): 2 blockers, 2 majors, 7 minors. All adopted in rev 3. The .02 tolerance is on a decision card to Eric.
- 2026-12-22: [plan review 3](plan-review-3.md): no blocker, 2 majors, 5 minors. All adopted in rev 4.
- 2026-12-22: [plan review 4](plan-review-4.md): no blocker, 1 major (splines counted one column too many per input), 5 minors. All adopted in rev 5.
- 2026-12-22: [plan review 5](plan-review-5.md): ready, 3 minors and a nit, fixed in rev 6. The plan phase is done.
- 2026-12-22: Eric chose 1 column per 50 units (.02) on the decision card "How wide may an in-sample fit be and still read 'supported'?". Plan rev 6 stands.
- 2026-12-22: Part A's code and tests are on cleverly-tmle branch `claude/project-thread-ci8r2m`. No docs, study or PR yet.
- 2026-12-23: the study `in-sample-design-width` passed all 73 gated cells and 3 primary tests. Registered, and the final review's findings are fixed.
- 2026-12-23: Part B claimed by the thread "Limit wide-data longitudinal intervals [X237]"; plan phase.
- 2026-12-23: Part B planned in [plan-b.md](plan-b.md), rev 1 to 7. Seven reviews: rev 1 to 3 had blockers or majors on rare events, closing sites and pairs; rev 4 to 6 on how labels combine. [Review 7](plan-b-review-7.md): implement, one nit, which the handoff carries. Whether events count is on a decision card to Eric.
- 2026-12-23: Part B coded on cleverly-tmle `claude/project-thread-2p7gdd`. [Implementation review 1](impl-review-b1.md): no blocker, 5 majors. [Review 2](impl-review-b2.md): 4 minors. All fixed. The first 1,000 draws of every registered cell near a limit keep its label.
- 2026-12-23: Part A merged into cleverly-tmle main as #1280, inside batch PR #1285 (`6a08da3d`).
- 2026-12-23: Eric chose "Yes, point and longitudinal fits" on the card "Should rare events also count toward the 2% column limit?". Point fits of a binary outcome now need 12.5 events per column too, with a small study of their own ([plan-b.md](plan-b.md), section 11).
- 2026-12-23: X301 and X237 (`claude/project-thread-2p7gdd` @ 2afa15ba4ea) touch separate sections of _support.py and inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: X210 edits only the default-band evidence paragraph in docs/technical-reference/inference.md. X237, X288, X301, X313, X318, X321 and X323 have separate sections. First ready lands first subject to existing dependencies. X210 will incorporate earlier merges before PR and resolve any conflict on its side. No hold requested.
- 2026-12-23: The same first-ready order covers tests/unit/test_method_evidence.py. X210 adds a survival check near the joint controls, separate from X318 #1300 (`claude/project-thread-hp3eyb` @ 0c2d8b794b6), X313 and X237. X210 takes earlier merges before PR.
- 2026-12-23: X237 #1303 (`claude/project-thread-2p7gdd` @ a758cbf7182c) and X323 (`codex/x323-cluster` @ 4388c36da84c) share inference/results.py and the inference reference. First green and ready lands first. The second builds on the first through the combined merge, preserving both the early cluster checks and later width support. Trial merge clean. No refresh of an open PR unless conflicted or needed for failing CI.
- 2026-12-23: X299 (`codex/x299-wald` @ 06d43aef940), X237 #1303 and X319 share estimators/base.py. Trial merges clean. First ready lands first between X237 and X299, then X319 builds on both. Keep the single getter read and check test_projection_wald.py against the new X319 joint reference, especially the chi-square witness.
- 2026-12-24: Part B: both studies passed every gated cell and are registered, the final review is fixed, and cleverly-tmle #1303 is open.
- 2026-12-23: X237 #1303 (`claude/project-thread-2p7gdd` @ a758cbf7182c) lands first in `_summary/vocabulary.py`. X311 (`codex/x311-band` @ 90c893ccf2d) will take that merge before its PR and check both the width and targeting notes.
- 2026-12-23: X237 #1303 has capability sweep failures. X311 (`codex/x311-band` @ 6205f72bc7d) and X237 (`claude/project-thread-2p7gdd` @ a758cbf7182c) now follow first green and ready in `_summary/vocabulary.py`. Trial merge clean. The later merge preserves both note keys. Take the first merge before opening if available. No refresh of an open PR except a conflict or failing check.
- 2026-12-23: X311 and X237. The same first-green order applies to `docs/user-guide/reading-output.md`. X237 changes width near line 165 and X311 adds the targeting band to the inventory near line 320.
- 2026-12-23: X315 and X237 (`claude/project-thread-2p7gdd` @ f2bc91d981e (#1303)) may share _support_rows.py, inference docs and method evidence tests. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-24: X316 (`codex/x316-risks` @ b8da26d12e79) will add measured targets in `_support_rows.py`. X237 #1303 @ f2bc91d981e4, X310 @ feec0717c49 and X313 @ 03b22e46480 may land ahead of X316. First ready lands first. X316 takes earlier merges before its PR and checks width, fold and exemption changes. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X237 (`claude/project-thread-2p7gdd` @ f2bc91d981e (#1303)) may share inference docs and evidence registry. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-24: X317 (`codex/x317-targets` @ b8da26d12e79) covers G42 targets. First ready lands first subject to existing dependencies. X317 takes earlier merges and checks shared support labels, inventory and tutorial output before PR.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X237 #1303 (`claude/project-thread-2p7gdd` @ f2bc91d981e) on inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-23: X314 (`codex/x314-sparse` @ b8da26d12e79) and X237 (#1303 @ f2bc91d981e) also share _support.py. First ready lands first under #2375. X314 will preserve the width checks when taking earlier merges.
- 2026-12-23: X315 (`codex/x315-variance` @ 868a7ec526b) and X237 (`claude/project-thread-2p7gdd` @ f2bc91d981e) also share tests/tiers.py. First ready lands first subject to existing dependencies. X315 takes earlier merges and checks the combined tier list before PR. No hold requested.
- 2026-12-24: X316 (`codex/x316-risks` @ 3ad68fdb34a), X237 #1303, X313 @ d8cb83cba73 and X319 @ 7afc3a49d78 share tests/tiers.py. X316 and X237 also touch tests/docs_map.py. First ready lands first within existing dependencies. X316 takes earlier merges and preserves the other entries before PR. No hold requested.
