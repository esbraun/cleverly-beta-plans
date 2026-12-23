---
order: 132
title: Point sampling designs (wave 3)
status: method work done: #1152, #1154 (0.2.11) and #1257 (0.2.12) merged. Open for the study re-run only, which Eric put after 0.2.12, so the row does not hold that release
owner: X151
next: merge cleverly-tmle #1288 (six more re-run studies). Then register `adaptive_iptw_pairing` when the laptop run lands, give the paired `ate[V=2]` leg of `canonical-stratified-drtmle` a last owner, and close. `few_cluster_point_estimands` waits for X187 part B and is X313's. X313 owns the 0.2.12 exception, the df hold and the few-cluster width, X314 DR-TMLE in sparse regions, X315 the calibrated-variance reds.
fix: 1b | X151-F1, F5, F6 | blockers: short `supported` CIs (`findings/X151-F*`), X151; F2 fixed (#1012) | merged | none
fix: 5 | X151-F11 | major: `keep_learners` crashes designs, X151; fixed (#1024) | tests, merged | none
---

## Log

- 2026-12-22: F18 step 7 recorded as FAIL (#1983); Eric chose to ship with a stated exception; X313 opened for the df hold.
- 2026-12-22: the pre-merge review found DR-TMLE's calibrated SE wrong; it ships without it, X314 opened. Library PR 1257 opened.
- 2026-12-22: cleverly-tmle PR 1257 merged at `4940e26bc9f`. The row stays open for the re-run alone.
- 2026-12-22: first three re-run studies read; estimates unchanged and every new red too wide. X315 opened to own the calibration's 1% to 2%; X313 owns `kappa_cubic` EY0, which is the held factor. The ledger move is on cleverly-tmle branch `claude/x151-rerun-ledger`, waiting for the 0.2.12 merge.
- 2026-12-22: registration plan. All re-run studies go into one cleverly-tmle PR from `claude/x151-rerun-ledger` once 0.2.12 is on main. Three pending studies are gated: `multi_arm_tmle3` and `ctmle_oat_per_arm_parametric` have new over-wide reds (four truth rows, `kappa_cubic` EY0), and `two_phase_tmle` is not read yet. A red in a gated study needs Eric's named exception (`AcceptedRow` in `red_cells.py`), so ask him once, on one card, when the third is read.
- 2026-12-22: `multi_arm_tmle3`, `omitted_variable_bound_plugin` and `ctmle_oat_per_arm_parametric` are registered on `claude/x151-rerun-ledger` (`b901f6481b2`): tables, ledger, roadmap owners, dispositions, support limits, prose, audit screen and seed pin. Only the exception tests for the two gated studies still fail there, and they wait for Eric. The branch edits `src/`, so its PR waits for the 0.2.12 release runs.
- 2026-12-22: Eric, on a decision card: "Accept them, owners named". The four over-wide contrasts of `multi_arm_tmle3` (X315) and `kappa_cubic` EY0 of `ctmle_oat_per_arm_parametric` (X313) stay in gated studies, shown as failing. cleverly-tmle PR 1267 opened. `two_phase_tmle` is the one gated study not read yet; a red there needs its own card.
- 2026-12-23: PR 1267 widened to nine studies, because it needed a new CI run anyway (two clause witnesses of `property_differential` had to be rebound; run that check before each registration push). Added: `clustered_unequal_cvtmle`, `few_cluster_fold_variance`, `learner_assessment_reassignment`, `few_cluster_floor_stacked` and both `case_control_known_prevalence` studies. No point estimate moved. The only new reds are three design-I cells of the case-control study, too wide and owned by X315.
- 2026-12-23: two declared rules read differently in the rerun, and no shipped floor moved. Fold variance: one deflated control per configuration passes at 2 training clusters, so the rule licenses no floor below the shipped 4. Stacked: the pooled jackknife cells fail non-inferiority because the default interval covers above nominal, so the option rests on the first run and on its own coverage (0.939 to 0.957).
- 2026-12-23: the few-cluster reds that stay keep the owner `X151-F5` until `few_cluster_floor_tmle` and `few_cluster_arm_means` are in. They then move to one new ledger owner under X313, so that this row can close.
- 2026-12-23: Eric, on a decision card: "Accept them, X315 owns the fix". The three augmented case-cohort calibration cells of `two_phase_tmle` read slightly too wide (SE/SD 1.038 to 1.039, 99% upper ends to 1.072 against 1.07); the study stays gated and shows them as failing.
- 2026-12-23: cleverly-tmle PR 1288 registers six more studies: `two_phase_tmle`, `learner_assessment_point`, `ltmle_few_cluster`, `tmle_mar_arm_indexed_cvtmle`, `few_cluster_floor_tmle` and `few_cluster_arm_means` (reds 443 to 246). No point estimate moved and no shipped floor moved. The few-cluster reds that stay too wide move from `X151-F5` to the new ledger owner `X313-few-cluster-width`, so `X151-F5` keeps two rows: the `adaptive_iptw_pairing` hook and the `canonical-stratified-drtmle` leg.
