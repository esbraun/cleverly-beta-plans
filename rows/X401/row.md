---
priority: S2
title: [Withhold the interval of a working-model coefficient that reads a visit without an event](scope.md)
status: built, reviewed and repaired; statistical
owner: local builds (build)
next: merge cleverly-tmle PR 1422 when its full CI run is green, then close
---

## Log

- 2026-12-30: X401 opened by the independent plan review of X382.
- 2026-12-31: takes in the earlier visits without an event from X386, now closed.
- 2027-01-01: claimed for the plan.
- 2027-01-01: [First turn](plan-report.md): X385 leaves this open. In 105 samples with an event-free visit, all 105 intervals of a working-model coefficient were shown without a warning and 29 covered. Chosen: withhold the interval of a coefficient that reads such a visit, as the direct difference does, and keep the others. Changeable until the merge. Ranked S2, from S3, by that law.
- 2027-01-01: [Plan rev 1](plan.md): withhold only the interval of an SDR or IPSI working-model coefficient that reads a visit without an event. It costs 17 and 16 of 200 intervals in an ordinary law, all of which covered.
- 2027-01-01: [independent plan review](independent-plan-review.md): 0 blockers, 0 majors, 5 minors. The rule stays: withhold every coefficient that reads the visit. A narrower rule, sized against the reported variance, passed every law with correct models, but with a wrong treatment model 40 intervals were shown without a caution and 31 covered. The price is larger than the plan says: with five visits the rule reaches 23% of ordinary panels.
- 2027-01-02: [Built](build-report.md), branch codex/x401 at 457edcfb. 49 paired fits: no estimate changed, 28 newly withheld.
- 2027-01-02: [independent review](independent-review.md) of 457edcfb: 0 blockers, 0 majors, 2 minors, repaired at b403ec48: a note that was false at an early visit, and no test of the second withholding under replicate weights. The 3,000-panel check ran in the review (105 exposed, none shown), so its Google run is dropped.
- 2027-01-02: independent reading of b403ec48: 1 major and 2 minors, in wording and one test, repaired at 910388d7. The IPSI note named everyone at risk where it meant people still following the plan. No status or number changes.
- 2027-01-02: this row's pull request also carries the release paragraph of X439 (cleverly-tmle PR 1418), already on the branch, which was left out to save a CI run.
- 2027-01-02: joined with main 902f7b9c (X385) at 97714186: one conflict, in `smooth_contrast`. An independent reading of the join is clear, with one minor: no test guarded that line. Added at d0b9abc6.
- 2027-01-02: cleverly-tmle PR 1422 opened at 6a0156fb, joined with main 23fa09e1 (X417, X439, X403).
