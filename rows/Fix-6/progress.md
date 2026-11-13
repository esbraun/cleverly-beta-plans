# Fix-6 progress

One dated entry per step, newest last.

- 2026-11-12: row claimed by the cloud thread "Fix DR-TMLE single-nuisance bias". Planning call
  made in `plan.md` rev 1: the seven pooled owner cells stay as standing records; a new study
  measures the foldwise default (binary at n = 1,500 on the RM18 draws, stratified
  `treatment_correct` ladder). Plan review next.
- 2026-11-12: coordinator added the default multi-arm and stratified support rows to the row (D6).
  Plan review: implement after fixes; rev 2 and 2.1 remediate both passes (`plan-review.md`).
  Implementation next.
- 2026-11-12/13: phase 1 implemented (cleverly-tmle `787f2506`, declaration; `5ccba0ba`). Pilot
  200 then 1,000 draws (`pilot/`); plan rev 2.2 to 2.6 rulings (three gated records, sizing,
  design review). Design review: queue after fixes; fixes in progress.
- 2026-11-13: design-review fixes committed (cleverly-tmle `9ace1a3c`; 96 targeted tests pass;
  smoke of the displacement table and one ladder rung). Runner briefs `runner-brief-A.md` and
  `runner-brief-B.md` written at that commit; runners requested from the coordinator.
- 2026-11-13: runs done (multi-arm 81627119, n1500 67dadd41, stratified 888f42e9). RM18 and X8
  acceptances met; both owners move to LIMIT_OWNERS as standing records of the pooled option.
  Stratified `ey[1][V=2]` red (coverage 0.907, SE ratio 0.882): defect suspect held by
  `X8-drtmle-small-stratum` (Fix-3) through an owned named exception (Eric, 2026-11-13). Support
  rows D12 (supported) and D13 (points supported, intervals experimental). Merged as
  cleverly-tmle #643 (main 210fb8a6).
