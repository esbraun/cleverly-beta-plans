---
priority: S3
title: [Report the tilted bounds that are withheld with few responders](scope.md)
status: built and reviewed, study read, pull request 1417 open; statistical
owner: local builds (build)
next: merge cleverly-tmle PR 1417 when its checks are green, then close
---

## Log

- 2026-12-30: X399 opened from the closing read of X352's plan rev 10.
- 2026-12-31: merged into [X352](https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/row.md) by the owner's choice of [cautions](../../guide/cautions.md).
- 2027-01-01: open again as its own row. X352 merged without this scope, which its build never held.
- 2027-01-01: [plan rev 1](plan.md) written ([report](plan-report.md)). It needs a study of .6 CPU-hours before release, which starts after the review.
- 2027-01-01: [independent plan review](independent-plan-review.md): 1 blocker, 2 majors, 5 minors. Restored PAF intervals cover .451 at a law with few responders in the reference arm; a tested repair is given. X424 and X425 opened.
- 2027-01-01: Plan rev 3 stopped: with the rule of X424, tilted attributable fractions still miss, 174 of 386 restored intervals in the law ref_p2, 35 of 247 where the reference group has no responder. Rev 2's wider rule covered 386 of 386 with intervals about three times as long. Chosen for now: restore PAR only (385 of 387 restored, 1,998 of 2,000 overall) and keep the PAF withheld, as today.
- 2027-01-01: [reading of rev 3](independent-plan-review-rev3.md): the misses come from removing the initial prediction in place of the targeted one. The corrected formula covers 77 of 77 restored PAF intervals in `ref_p2`.
- 2027-01-01: [Plan rev 4](plan.md) gives back both the PAR and the PAF with the rule of X424 rev 3: in ref_p2 the PAF covers 299 of 300 (main 273) and all 58 intervals given back.
- 2027-01-01: Plan rev 4 and its study design are cleared, 0 blockers, 0 majors, 3 minors.
- 2027-01-02: [Built](build-report.md), branch codex/x399 at 77aa2aa2, joined with cleverly-tmle PR 1414.
- 2027-01-02: [independent build review](independent-build-review.md): clear, no findings. 480 pairs of limits agree with an independent calculation. The study was handed over on 77aa2aa2.
- 2027-01-02: [reading of the study](study-reading.md): every check clear.
- 2027-01-02: The study clears every check. PR 1417 is open, with X424's release note.
