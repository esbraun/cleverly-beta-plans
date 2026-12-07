# X158 progress

## Current state

- State: fixing. F1 label fix is cleverly-tmle #1030 (CI; merge when green, merge commit). Minors F3-F5 are cleverly-tmle #1043 (`claude/x158-minors`, CI; study moved: none). F2 part A on cleverly-tmle `claude/x158-f2` (head f0cb4d3d): implementation review done, every finding fixed (MINOR 3 needs no code: a continuous MSM refuses `treatment_support=`); 1,053 targeted tests pass, mypy and ruff clean; its PR waits on the regenerated study cells and needs `Docs-waiver:` lines or fixes for what `tests.docs_impact` lists.
- F2 study: `fixes/F2/study.md` Rev 3 in design review 2. The pilots (`fixes/F2/pilots/`) replaced the sieve hazard with `cell_hazard_learner()` (per-cell cubic), which removes the V = 2 SE inflation; licence on the n = 8,000 cells at R = 3,200.
- Alarm A1: declared (`studies/A1-plan.md` Rev 9, 8 design reviews). Driver `studies/a1/` (smoke passed, about 21 core-hours). Runner brief `studies/a1/brief.md` on plans branch `claude/x158-a1-run`, sent to the coordinator for a Sonnet runner. Pin: cleverly-tmle 192fddd6. A 400-fit dial pilot suggests the TMLE gap is general to low-Kish pairs, not specific to heavy tails.
- A1 contrast pilot (1,000 fits, `claude/x158-a1-run` d8749e9, `results/pilot-reading.txt`): G4 general reads "general" at Kish 32 (designed chance 0.991) and "mixed" at Kish 175 (0.962). Watch item for the full run: on the **registered** contrast law, with oracle nuisances, (0.5, 0.25) reads `supported` in 100% of fits yet TMLE covers 0.903 (gap 0.051), and (1.0, 0.1) 0.888 (99% supported). Below the 3,000-draw rule, so not a finding yet; the 4,000-replicate contrast cell decides whether the registered dose study's edge-pair claim needs a finding.
- Branches: plans `claude/x158-f2-plan` (PR #1440), `claude/x158-a1-run` (runner results); cleverly-tmle `claude/x158-f1` (#1030), `claude/x158-minors` (#1043), `claude/x158-f2`.
- Known red on `claude/x158-f2`: `test_method_evidence.py::TestPropertyTruthsAreTheDeclaredLawsOwn[canonical-stratified-incremental-msm]` until the declared regeneration.
- Scratch: /tmp/audit-X158 (delete when the row closes). The L0 scale cell n = 10k ran loaded; rerun quietly.
- Open decisions: none.
- Next step: F2 study review 2 fixes, then the study code (cubic hazard, calibration family, wrong-outcome cells) and the F2 runner brief; merge #1030 and #1043 when green; scale ladder; findings review.

## Log

- 2026-12-07: F2 part A implemented and tested; A1 Rev 3-4 after design reviews 2-3 found the TMLE substitution, not the Kish statistic, drives the shortfall; F2 study declaration Rev 1.

- 2026-12-07: F2 plan Rev 1 written; F2 finding gains the 41-dose-grid control (SE ratio 0.97 to 1.01).

- 2026-12-07: row claimed.
- 2026-12-07: promises.md; probes p01-p10; F1 blocker (T16.dose_identity supported vs registered coverage 0.83-0.86) sent to the coordinator; F2 major (continuous-dose MSM trapezoid vs integral).
