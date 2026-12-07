# X158 progress

## Current state

- State: fixing. F1 label fix is cleverly-tmle #1030 (CI queued; merge when green, merge commit). F2 part A implemented on cleverly-tmle `claude/x158-f2` (integral rule, shift check, memory guard with `TMLE(max_memory_bytes=)`, density-edge check, 31 new tests in `tests/unit/test_continuous_msm_integral.py`, docs); its PR waits on the regenerated study cells. F2 study declaration `fixes/F2/study.md` Rev 1.
- Branches: plans `claude/x158-f2-plan` (PR #1440, CI queued); cleverly-tmle `claude/x158-f1` (#1030), `claude/x158-f2`.
- Pinned cleverly-tmle commit for the audit: main 4e57880a.
- Running jobs: F2 implementation review, F2 study design review 1, A1 design review 4 (all subagents of this thread).
- Known red on `claude/x158-f2`: `test_method_evidence.py::TestPropertyTruthsAreTheDeclaredLawsOwn[canonical-stratified-incremental-msm]` (committed continuous_logit truths) until the declared regeneration.
- Scratch: /tmp/audit-X158 (delete when the row closes). The L0 scale cell n = 10k ran loaded; rerun quietly.
- Open decisions: none.
- Alarm A1: under heavy-tailed weights the dose curve's TMLE intervals cover 0.77-0.91 at `supported` pairs (including pairs at population Kish 160-175) while the paired one-step covers 0.91-0.94, at n = 2,000 and 4,000 with oracle nuisances. Study plan `studies/A1-plan.md` Rev 4 awaits design review 4. Expected outcome: a major finding routed to the estimator (and the label).
- Next step: remediate the three reviews; F2 runner brief to the coordinator after the study review is clean; A1 declaration and runner brief; scale ladder; minors F3-F5; findings review.

## Log

- 2026-12-07: F2 part A implemented and tested; A1 Rev 3-4 after design reviews 2-3 found the TMLE substitution, not the Kish statistic, drives the shortfall; F2 study declaration Rev 1.

- 2026-12-07: F2 plan Rev 1 written; F2 finding gains the 41-dose-grid control (SE ratio 0.97 to 1.01).

- 2026-12-07: row claimed.
- 2026-12-07: promises.md; probes p01-p10; F1 blocker (T16.dose_identity supported vs registered coverage 0.83-0.86) sent to the coordinator; F2 major (continuous-dose MSM trapezoid vs integral).
