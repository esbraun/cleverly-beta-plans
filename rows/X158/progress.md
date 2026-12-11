# X158 progress

## Current state

- 2026-12-10 (thread "Finish X158-F6 and X159 scale cells"): **F6 plan Rev 4, plan phase done.** Pilot 2 read; node-Kish floor measured by a per-law band rule (`fixes/F6/floor/band.py`): **provisional floor 60**, decided by the acceptance study (A1 rejects 45, cannot accept 60: bands 60-120 are sparse on several laws). Remaining shortfall is the one-step's one-sided Wald skew under heavy-tailed weights (lower-tail misses); V3 rejected. MSM residual probe (`fixes/F6/msm-resid/`): continuous MSM IC switches to the initial-Q residual after a library-path check; F2's study (`tests/canonical/npcausal_stratified_incremental`) regenerates with part A. Plan review 2 (`fixes/F6/review2.md`) folded in. **Next: implementation phase** (part A code + tests on a cleverly-tmle branch from main a38fe65f, library-path MSM check, then the acceptance-study declaration with its Opus design review, then runner briefs). No running jobs.
- (prior) 2026-12-10 13:0x: **F2 merged** (cleverly-tmle #1122, 639297e9): `T16.dose_identity` and `T16.dose_logit` licensed "calibrated at n = 8,000"; `canonical-stratified-incremental-msm` recorded in `band_rerun.REGENERATED` at bdd6024. F1 (#1030) and minors F3-F5 (#1043) were already merged. Idle cleverly-tmle branches `claude/x158-f2-ckpt` and `claude/x158-f2-mapfix` are for branch hygiene to prune; local scratch b3ec8ad93c94 deletion asked of the local queue. Open: F6 (major, fix table 9d): targeting plug-in at low Kish; it should revisit the residual (F2 keeps targeted Y - Q*). Then scale cells and the findings review.
- (superseded) 2026-12-10: **F2 results in.** The declared run (cloud parts at cleverly-tmle bdd6024e, assembled locally after the Windows map-release fix, declared result-neutral in `tests/canonical/provenance-revisions.md`) passed: dose MSM Wald interval calibrated at n = 8,000 on both links (identity SE ratio 0.984-1.023, coverage 0.948-0.957; logit 0.987-1.022, 0.944-0.955); wrong outcome model gates the dose slopes at n = 2,000; n = 2,000 calibration cells are diagnostic (identity v2 slope and logit marginal and v2 slopes read `defect_suspect`). Study page 192/194. `T16.dose_identity` and `T16.dose_logit` licensed "calibrated at n = 8,000" in cleverly-tmle PR #1122 (branch `claude/x158-f2-pr`; Opus implementation review: no blockers, minors fixed). Next: merge #1122 when CI is green, then delete cleverly-tmle `claude/x158-f2-ckpt`, `claude/x158-f2-mapfix` and the local scratch, and close F2 on TRACKER. F6 should revisit the residual (F2 keeps targeted Y - Q*).

Older notes:

- State: fixing. F1 merged (#1030). Minors F3-F5: cleverly-tmle #1043 (`claude/x158-minors`, CI running; merge when green). F2 part A + study code on cleverly-tmle `claude/x158-f2` (head 66c91ff6, main merged after #1030); its PR waits on the declared regeneration.
- F2 study: `fixes/F2/study.md` Rev 7, declared; runner brief `fixes/F2/brief.md` (parts continuous, calibration_n2000, calibration_n8000, wrong_outcome at 66c91ff6) sent to the coordinator for a Sonnet runner. After the parts: `--into-scratch` + the declared `regenerate` with the R phase (local queue), read, set the T16 licence in `_support_rows.py`, open the F2 PR.
- A1 alarm: ran (plans `claude/x158-a1-run` `b24c3715`, `studies/a1/results/reading.txt`). Filed **X158-F6** (major): TMLE covers 0.76-0.90 at `supported` alarm pairs (n = 2,000 and 4,000) and 0.887-0.921 at registered-law pairs of Kish about 73; the one-step covers 0.925-0.953. Route: fix the estimator (targeting plug-in); the label must also answer the one-step shortfall at dose 4.0. Node-Kish label not accepted. Gap is general at low Kish and tail-amplified.
- F6 MSM probe met its rule: the weighted fluctuation joins F2 part A (being implemented on `claude/x158-f2`); the F2 runner was asked to stop; F2 study gets Rev 8 re-pinned after the change. Pilot 2 (`fixes/F6/pilots/p02/`, fitted density, misspecified Q, B arm, linear, n = 1,000) running.
- F6 (older note): remediation plan `fixes/F6/plan.md` (candidate: weighted fluctuation with bounded covariate `w(a)` and weights `1/g`, which solves the same score; also a one-step / interval centring option), Opus review, acceptance on the A1 cells and seeds.
- Branches: plans `claude/x158-f2-plan` (PR #1440), `claude/x158-a1-run` (A1 results, to fold into #1440); cleverly-tmle `claude/x158-minors` (#1043), `claude/x158-f2`.
- Known red on `claude/x158-f2`: `TestPropertyTruthsAreTheDeclaredLawsOwn[canonical-stratified-incremental-msm]` and the recomputed paper-property verdicts until the declared regeneration.
- Scratch: /tmp/audit-X158 (delete when the row closes).
- Open decisions: none.

## Log

- 2026-12-07: A1 read; X158-F6 filed (major, estimator).

- 2026-12-07: F2 part A implemented and tested; A1 Rev 3-4 after design reviews 2-3 found the TMLE substitution, not the Kish statistic, drives the shortfall; F2 study declaration Rev 1.

- 2026-12-07: F2 plan Rev 1 written; F2 finding gains the 41-dose-grid control (SE ratio 0.97 to 1.01).

- 2026-12-07: row claimed.
- 2026-12-07: promises.md; probes p01-p10; F1 blocker (T16.dose_identity supported vs registered coverage 0.83-0.86) sent to the coordinator; F2 major (continuous-dose MSM trapezoid vs integral).
