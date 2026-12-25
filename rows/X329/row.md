---
priority: S3
title: [Let the learned-rule limit study run again on its S5 cell](scope.md)
status: independent review done; cleverly-tmle PR 1315 in CI
owner: project thread "Fix learned-rule limits study rerun [X329]"
next: cleverly-tmle PR 1315: CI, then merge.
---

## Log

- 2026-12-24: X329 opened.
- 2026-12-24: claimed; triage started.
- 2026-12-24: triage done. The label is wrong, not the study: PR 1257 counts the followers of a learned rule arm by arm. [plan.md](plan.md) rev 1.
- 2026-12-24: [plan review](plan-review.md): 0 blockers, 2 majors, both adopted in rev 2 (in-sample fits keep the by-arm count; `ovb-limit-default-level` gets a recorded-before row).
- 2026-12-24: repeat plan review: 1 major (the S4 cell is affected too), adopted in rev 3. Implemented on cleverly-tmle `claude/project-thread-eez8b3`.
- 2026-12-24: all 4,000 S4 and 4,000 S5 property draws read `supported` on the branch; main stops on 11 S4 draws and 82 S5 estimates. [Implementation review](implementation-review.md): no blocker or major; minors fixed.
- 2026-12-24: plan rev 4 measures the old label as a warning: marked S5 draws cover 0.872 over 556 draws against 0.95, from selection and not from the small arm. The choice is put to Eric.
- 2026-12-24: [independent review](independent-review.md) of `e280f271` [checked](independent-review-check.md): no blocker, one major. The one-block count must use the fold-by-stratum weights of a fold-evaluated report. Follower clusters (3) and the one-sided numbers (5) go with it.
- 2026-12-24: independent answer on the old label as a warning ([question and check](independent-label-question.md)): keep `supported` with a caution; selection explains S5; the caution should also cover a rule that treats no one.
- 2026-12-24: independent review: 1 major, 3 minor, 1 nit, all fixed on the branch; the caution is drafted there. All S4 and S5 draws still read `supported`.
- 2026-12-24: [review of the fixes and the caution](caution-review.md): 2 majors, fixed. The caution now reads the share the rule gives each treatment (plan rev 6).
- 2026-12-24: [second independent review](independent-review-2.md) of `d73cb5bb` [checked](independent-review-2-check.md): no blocker and nothing holds the count fix. In the draft caution: read coverage from the library interval, print no 66% in the note, carry the caution to stored copies, and add a fitted cluster test.
- 2026-12-24: second independent review: no blocker; its findings are fixed on the branch (cluster test, coverage read with the library's interval, texts, copies of the estimate). Plan rev 7.
- 2026-12-24: Eric chose `supported` plus a caution that gives the true reason.
- 2026-12-24: [third independent review](independent-review-3.md) of `701d4410`, on the caution only, [checked](independent-review-3-check.md): no blocker or major. The texts must say that the 5% is by weight. Independent review is done.
- 2026-12-24: X329 #1315 at 8edc2e2b2456 goes first on _support_rows.py, arm leverage, TMLE, inference, summaries and docs. X314 at 68579f9b8f0 will take that merge before editing shared files and preserve the learned-rule caution. No action for X329.
- 2026-12-25: the wording and the exact 5% edge are fixed at `8edc2e2b`. PR 1315 opened.
- 2026-12-24: X329 #1315 (claude/project-thread-eez8b3 @ 8edc2e2b2456) goes first on _support_rows.py. X316 (codex/x316-risks @ 4332c5dfc772) takes that merge before touching shared support again. No action for X329.
