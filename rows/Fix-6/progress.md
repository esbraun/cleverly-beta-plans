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
