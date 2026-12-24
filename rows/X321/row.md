---
order: 269.5
priority: S1
title: [Bind the sensitivity limits of the bounds and the E-value to the measured confidence level and model width](scope.md)
status: done, merged in cleverly-tmle PR 1307
owner: Claude thread "Implement sensitivity limit levels [X321]"
next: none
---

## Log

- 2026-12-23: X321 opened, found by the X286 plan.
- 2026-12-23: Width of an in-sample outcome model added to the scope, from the review of cleverly-tmle PR 1285. That PR must merge first.
- 2026-12-23: Claimed for the plan phase by Claude thread "Plan fix for audit follow-up [X321]", which starts when a cloud session frees up.
- 2026-12-23: Plan review 1 ([plan-review.md](plan-review.md)): 1 blocker and 5 majors, all fixed in plan rev 2. X326 opened for the level of the plain bound.
- 2026-12-23: Plan review 2 ([plan-review-2.md](plan-review-2.md)): no blocker or major, 8 minors fixed in plan rev 3. The plan phase is done.
- 2026-12-23: Claimed for the implementation phase by Claude thread "Implement sensitivity limit levels [X321]", on cleverly-tmle branch `claude/project-thread-h6frex`.
- 2026-12-23: Code implemented and reviewed twice. Study D declared at cleverly-tmle `3c19a0c6` and its design review closed.
- 2026-12-23: X301 and X321 (`claude/project-thread-h6frex` @ 3c19a0c6840) touch separate sections of inference.md. First ready lands first. X301 will take earlier merges before opening its PR and handle any conflict on its side. No hold requested.
- 2026-12-23: X210 edits only the default-band evidence paragraph in docs/technical-reference/inference.md. X237, X288, X301, X313, X318, X321 and X323 have separate sections. First ready lands first subject to existing dependencies. X210 will incorporate earlier merges before PR and resolve any conflict on its side. No hold requested.
- 2026-12-23: X315 and X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) may share inference docs and evidence for omitted-variable bounds. First ready lands first, subject to existing dependencies. X315 takes prior merges before its PR and preserves the other route and its evidence. No hold requested.
- 2026-12-23: X314 (planning at b8da26d12e79) and X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) may share influence.py and inference docs. First ready lands first within existing dependencies. X314 takes prior merges and rechecks the DR-TMLE diagnostic before its PR. No hold requested.
- 2026-12-24: X325 (fold variance and known ATT mass at b8da26d12e79) may overlap X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) on omitted_variable.py and inference docs. First ready lands first within existing dependencies. X325 takes earlier merges and checks the affected routes before PR. No hold requested.
- 2026-12-23: X315 (`codex/x315-variance` @ 868a7ec526b) and X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) also share tests/tiers.py. First ready lands first subject to existing dependencies. X315 takes earlier merges and checks the combined tier list before PR. No hold requested.
- 2026-12-24: X314 (`codex/x314-sparse` @ db64d09b1447) and X321 (`claude/project-thread-h6frex` @ 856bc1a3cd1) also share tests/tiers.py. First ready lands first within existing dependencies. X314 takes prior merges and preserves each study entry.
- 2026-12-24: Study D ran at `3c19a0c6` and every gated cell passes. All 13 `ovb_limit` rows cover 95% and 97.5%. Reviews 3 and 4 ([implementation-review-3.md](implementation-review-3.md)) closed. cleverly-tmle PR 1307 opened.
- 2026-12-24: X317 (`codex/x317-targets` @ 3562ff265eb) and X321 #1307 @ 3e210da1897 share _support_rows.py. First ready lands first, X317 takes earlier merges before PR and preserves sensitivity changes. No hold requested.
- 2026-12-24: cleverly-tmle PR 1307 merged as b10cc1be with every CI job green.
