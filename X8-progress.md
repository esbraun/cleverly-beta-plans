# X8 progress log

- 2026-10-03: merged origin/main (X20 e681bdc0) into agent/beta-x8 -> c8bc4c52; resolved docs/references.md conflict (kept both drtmle blocks).
- A3: W-B golden values committed e06bb743 (tests/unit/_stratified_alternating_golden.py; fixed learners at tol 1e-12, rtol 1e-8 cross-platform). Exact pre-edit arrays at _x8_bitid/before.pkl (script _x8_bitid.py, run with PYTHONPATH=. from the worktree; `... compare` prints MAX ABS DIFF).
- B1-B4 done (WIP commit, to be squashed): _strata.py helpers (stratum_probabilities, absent_arm_error, refuse_absent_tilt_arms, check_stratified_msm_design, unscale_block, embed_stratum_curve, stratum_source); submodel.stratify/stratify_columns/stratum_multipliers; solve_with_mechanism injected builders; solve_with_projection project=/submodel_at=; solve_with_stratified_projection; Fluctuation.stratified; score_check "msm (strata)" row. Bit identity MAX ABS DIFF 0.0 after B1-B4.
- Tests: test_stratified_incremental_exact.py (W-I1..I4b, W-ID, 4 replacement mutations), test_stratified_msm_exact.py (W-M1, W-M2, W-M3 complex-step on weighted 36-point support, W-M4, 2 mutations), test_stratified_continuous_msm_exact.py (W-C1 identity+logit vs expanded design, marginal-column mutation). All pass.
- Deviation: W-I3 "mechanism epsilon 0 at delta=1" is false under a perturbed g (the delta=1 mechanism equation is not inert); W-I3 asserts the stratum-mean identity and its curve instead.
- Commit 47c0ee7b "Add stratified incremental, MSM, natural-course and DR-TMLE targeting" (engine + unit/e2e tests; WIP squashed). Bit identity 0.0. Mutation proofs (_x8_mutations.py, backups in _x8_backup/): M1-M9 all KILLED, hashes restored.
- Deviations: (a) no dead RuntimeError backstop added (every group now has a stratified solver); (b) cv_evaluation strata refusal cites a NEW roadmap id X28 (X27 taken by X25, F28 by F1) -> roadmap row must be added after X18 lands; test_documentation_links fails until then; (c) DR subset-identity tests run max_outer=1 (the global stop rule makes multi-round paths differ; fixed points agree only up to path); (d) ey_obs replay not added (surface does not cover it).
- Pre-existing reds (not X8): artefact gates of multi-arm-mar-drtmle, composite-missing-drtmle, mar-attributable-tmle (undeclared runs of F4/X23/F20).
- Studies harness written (uncommitted until the declaration):
  - S1 canonical-stratified-incremental-msm (tests/studies/canonical_stratified_incremental_msm.py, stratified_incremental_msm_properties.py, tests/canonical/npcausal_stratified_incremental/{run_study.R,regenerate.py,README.md}); reuses the cleverly-npcausal:0.1.0-56a5ac1 image; gated; calibration_efficiency_ratio=False (dose fits use the binned density, so no efficiency claim).
  - S1b canonical-stratified-msm-identity (own study: StudyRecord has one reference) vs tmle3 Param_MSM per stratum; bounded-outcome L1 (Beta(24Q,24(1-Q))); calibration of 12 identity coefficients with exact beta-law efficiency bounds; gated.
  - S2 canonical-stratified-drtmle vs R drtmle per stratum (shared Qn/gn/folds); stratified paper law (V shifts intercepts and the effect); reporting; calibration v<s>_ate (R=2000, shared with DR both_correct) + double_robustness 4 configs (800 others).
  - tests/studies/stratified_alternating_law.py: L1 exact truths/EIFs (complex step), L2 dose law truths + reported-curve SD by quadrature, bounded L1, stratified paper law.
  - Design test tests/unit/test_stratified_alternating_design.py (24 tests, ~45 s): truth separation, overlap, grid percentiles, every declared control's displacement from a population limit, declared cells == published cells with truths (all three studies), stream collision.
  - Band gate: canonical-stratified-incremental-msm/ipsi_strata exact (p0 0.6416, c 2.809) and continuous_strata design estimate (p0 0.7228) in tests/unit/test_simultaneous_cell_design.py.
- Design revisions BEFORE declaration (plan conditions failed on L1, population limits): mechanism_requirement dropped (stratum mechanism tilt saturates the 3 W cells: <=0.09 SD); MSM DR both_wrong only in stratum 2 (0.47 SD; 0.0/0.22 elsewhere); projection_necessity replaced by targeting_necessity targeted vs untargeted in strata 0,1 (1.77, 1.09 SD; marginal-fluctuation control <=0.54 SD). S2: no per-stratum contraction ladder (summarize_contraction_properties is written for one marginal cell); DR family at n=2000 instead. Recorded in module docstrings + design tests that pin why.
- Docs edited: point-treatment-tmle.md (strata section + incremental note), msm-projections.md (Baseline strata subsection), dr-tmle/supported-estimands.md (Baseline strata section), scope-and-refusals.md, validation-methods.md, evidence.md, references.md, user-guide data-design/results-assessment, stratified-point-treatment-tmle.md refusal table. Prose ledger clean. sphinx -W: only the X28 anchor (pending roadmap row).
- Draft roadmap text for after X18 lands (E1-E5):
  - New row X28 "Fold-evaluated CV-TMLE with baseline strata" (main grid, after beta): "cv_evaluation=True refuses strata=: the fold-evaluated estimate needs stratum shares P_n(S=s) and a stratum-indexed fold average inside every validation fold. No theory gap: the pooled update is unchanged. Acceptance: a fold-evaluated stratified fit whose stratum estimates equal the fold average of per-fold stratum plug-ins, with an exact-law curve test and a registered calibration cell." Anchor must be #x28-fold-evaluated-cv-tmle-with-baseline-strata (src/tmle.py, point-treatment-tmle.md, scope-and-refusals.md cite it).
  - F21 gains: "the stacked natural-course mean with baseline strata: its second-moment variance term has no stratum form" (the refusal sentence cites F21).
  - Delete X8 grid row + section; renumber priority 1; add X8 to the delivered-rows record sentence with the pre-deletion commit; X18 verdict page part (i) owning-row column -> the shipped contracts (point-treatment-tmle.md#weights-strata-and-clusters), and add the Kennedy Section 6 quote/reading.
- W-B study replay (_x8_replay.py, first 5 primary replications vs committed replicates.csv.gz): multi_arm_drtmle, mar_drtmle, stratified_tmle 0.0; incremental 9.9e-17, point_msm 2.5e-16, drtmle 9.7e-17, mar_natural_course 5.6e-17 — the SAME numbers on the pre-change tree c8bc4c52 on this machine, so the gap is the machine, not X8. No registered study regenerates.
- Smoke (C2): S1 40 reps utilization <=0.70; S1b 40 reps <=0.13; S2 20 reps strata <=0.76, marginal ATE 1.46 -> S2 pairs only the 9 stratum names (declared). Smoke outputs in _x8_smoke/.
- Commits: 47c0ee7b engine; a3082e60 docs; a5731cf9 declaration.
- 846f2453: merged origin/main (X18) into agent/beta-x8; conflicts resolved (kept F4/X23/F20 text, added X18 verdict-page sentences).
- f9d5475e: roadmap. X8 row 1.4 + section deleted (no renumber, following F4's 5a2e400e); X28 row 3.7 + section added; F21 gains a 4th follow-up (stacked natural course with strata); verdict page part (i) -> shipped, owning row point-treatment-tmle.md#weights-strata-and-clusters, Kennedy Section 6 quote; "Part (j) is the only part that ships now" -> "The verdict column marks each part that ships now." Prose ledger unchanged (3 findings, 0 undecided); sphinx -W clean.
- Related unit tests (-n 2, 8m41s): 6533 passed. Every failure is an artifact gate of a study with no artifacts yet: the 3 X8 studies and F4/X23 (method_evidence, study_provenance, runner_parity), plus 2 link failures on the F20/X23 evidence pages.

## READY FOR MERGE/STUDY. Remaining steps, in order
1. Merge siblings: agent/beta-f4 (5a2e400e, 8b859995) and agent/beta-x23 (73f4d851) have commits not yet in agent/beta-f20. Once agent/beta-f20 absorbs them, `git merge agent/beta-f20`. Expect conflicts in docs/roadmap.md (grid rows 1.1/1.2/1.4 deleted on both sides) and natural-extension-verdicts.md (intro sentence, parts (d) and (i)). Keep both deletions.
2. Run the full studies once and last, one at a time, with the machine otherwise idle (from the worktree, with its .venv):
   - `python -m tests.canonical.npcausal_stratified_incremental.regenerate --jobs 16 --reference-jobs 8` (S1, ~6 CPU-h + ~1 h R)
   - `python -m tests.canonical.tmle3_stratified_msm.regenerate --jobs 16 --reference-jobs 8` (S1b, small)
   - `python -m tests.canonical.drtmle_stratified.regenerate --jobs 16 --reference-jobs 8` (S2, ~25 CPU-h)
   Each regenerate runs the declared_cells()==published-cells check before the run. Verify every artifact is LF (autocrlf=true). If a cell is red, apply the red-cell route (reporting policy, declared before any re-run). Never buy a pass with budget or margins.
3. Write the method pages that the StudyRecords name: docs/technical-reference/method-evidence/{stratified-incremental-msm,stratified-msm-identity,stratified-dr-tmle}.md, with anchors stratified-incremental-msm / stratified-msm-identity / stratified-dr-tmle. Add their validation-grid rows (docs/technical-reference/index.md) and evidence.md rows. Then run prose --update and sphinx -W.
4. Run the full fast suite: `pytest -q -n auto --dist loadgroup`.
5. Open item: the Kennedy (2019) published JASA locator for the Section 6 quote is unverified (only arXiv v3 was read). The verdict page cites arXiv v3 explicitly.

## Implementation-review remediation (X8-impl-review.md), before any study run
- 8687a673 engine/tests/docs:
  - (1) Two docs had control characters (msm-projections.md, evidence.md). The escapes are restored, and a new test in test_documentation_prose.py rejects C0 controls in docs, src and tests.
  - (2) The cross-fitted ey_obs strata refusal is LIFTED, with stacked witnesses in test_stratified_natural_course_exact.py (blocks, analytic curve, raw-second-moment SE, subset fits, 2 mutations). Stacked PAR, PAF and joint fits keep the arm-indexed strata refusal; F21 row now names that case.
  - (6) X28 now has the readiness vocabulary, an objection-search row and a note on why it follows the beta. Verdict part (i) says X28 qualifies.
  - (7) A companion witness covers a reordered strata order and a strata subset; the raw-codes mutant is killed.
  - (8) Weighted subset identities added for ipsi, DR and NC. The DR unweighted-share mutation is killed at both modules. For ipsi and NC the share mutation cancels (block and un-scaling read one call), so they have no mutation control.
  - (10) A failure inside a stratum now carries a stratum-label prefix; the diagnostics order is documented.
  - (12) Kennedy locators are marked arXiv v3: tandfonline returned 403 and Europe PMC has no copy.
  - _stratum_estimates now calls stratum_probabilities. Bit identity MAX ABS DIFF 0.0.
- 808349c9 declarations:
  - (3) The S1 DR family now fits the logit MSM (1,a), labels v<s>_a_arm. Both_wrong is in all 3 strata: limit >= 0.45 positive SD, and a 300-rep smoke gave own-SD displacement 1.37/0.83/0.53.
  - (4) Dose cells moved to double_robustness __outcome_correct. A 400-rep smoke gave SE ratios 0.63-1.52 and |bias| <= 0.13 SD. The continuous_strata band and its RM36 gate entry are removed.
  - (2) New S1 interval_calibration natural_<scope> cells: L1 + MAR, exact truths and bounds. A 200-rep smoke gave SE ratios 1.00-1.05.
  - (5) S2 gains marginal_ate cells in both families from the same fits. The exact bound is 1.040. The design test shows the marginal both_wrong displaced >= 1 SD.
  - (9) The S2 CONFIGURATION declares the stop-rule difference.
  - (11) The "saturated" wording is fixed.
- Checks: prose 3 findings, 0 undecided; sphinx -W clean. Related unit tests at -n 2: 6107 passed. All failures are artifact gates of the unrun studies (3 X8 studies + F4/X23 + mar-attributable runner) plus 2 known F20/X23 link pages.

## READY FOR MERGE/STUDY (updated). Remaining steps
1. F4 is on main (f16e5b7d). Run `git merge origin/main`, and `git merge agent/beta-f20` once it carries X23/F20. Expect conflicts in roadmap.md and natural-extension-verdicts.md (parts (d) and (i), and the intro sentence); keep both deletions.
2. Run the studies once, last, one at a time, on an idle machine:
   - `python -m tests.canonical.npcausal_stratified_incremental.regenerate --jobs 16 --reference-jobs 8` (S1: ~6 CPU-h, plus R, plus the NC cells, which are cheap)
   - `python -m tests.canonical.tmle3_stratified_msm.regenerate --jobs 16 --reference-jobs 8`
   - `python -m tests.canonical.drtmle_stratified.regenerate --jobs 16 --reference-jobs 8` (S2 ~25 CPU-h)

   After the runs, verify LF artifacts. Apply the red-cell route if needed. Known risk: the S1 v2_a_arm__outcome_correct smoke bias was 0.15 own SD (the margin is 0.25).
3. Write the method pages (stratified-incremental-msm.md, stratified-msm-identity.md, stratified-dr-tmle.md) and their grid and evidence rows. The S2 page must state the stop-rule difference and the marginal cells. Then run prose --update and sphinx -W.
4. Run the full fast suite (`pytest -q -n auto --dist loadgroup`) once the CPU is free.

## v2_a_arm__outcome_correct bias diagnosis (before any S1 run)
- Probe `_x8_oc_probe.py`: the declared outcome_correct fit on independent seeds, single process.
  - n=2000, R=1500: V=2 bias +0.041 = +0.098 own SD (99% CI [0.031, 0.164]). V=0 and V=1 bias is within ±0.035 SD.
  - n=8000, R=1000: V=2 bias +0.012 = +0.064 SD (CI [-0.018, 0.145]).
- Reading: (b), a small-sample O(1/n) bias. The absolute bias falls 3.3x when n is 4x, and the population limit equals the truth exactly (design test). It is not a defect. The 300-rep smoke's 0.148 was Monte Carlo noise around ~0.10.
- At the declared R=1200 the expected interval upper limit is ~0.17, below the 0.25 margin, so the design stays unchanged. The reading is recorded in the S1 properties docstring (docstring-only commit).
- Cross-platform pin audit (after X23's Linux CI failure):
  - The golden-fit test already uses rtol 1e-8 and atol 1e-9; the band constants use abs 5e-4 and 2e-3.
  - Every exact `==` in the X8 tests compares two values from one run (a save/load round trip, a fit with and without a companion, stratified vs marginal); none compares against a literal float.
  - The only tight literal-free tolerance was the natural-course truth identity at 1e-14, now 1e-12.

## Merge of agent/beta-f20 and push
- fcd7f68b merges agent/beta-f20 (3d40d123: F4, X23, F20, main f16e5b7d). Conflict resolution:
  - roadmap.md and the verdict page: both sides' deletions kept.
  - F5's composite-strata sentence (formerly "stays with X8") now points at dr-tmle/supported-estimands.md#baseline-strata.
  - The F20 evidence page now says only stacked strata are refused.
- Checks: prose 0 undecided. Affected tests at -n auto: 7092 passed; every failure is an artifact or manifest gate of the 3 unrun X8 studies.
- Pushed origin/agent/beta-x8 = fcd7f68b (upstream set; HEAD == @{u}).
- STOPPED before the study runs: the auto-mode permission classifier denied the next command (nproc / docker info / `regenerate --help`) as "Out-of-Place Publication". The S1/S1b/S2 runs, method pages, grid and evidence rows, full suite and nox docs are not started. They need the user's permission decision.

## Study runs (declared form)
- a1b01d5f: the 3 regenerate.py now use tests/canonical/declared_run.py, as F4/X23 do. The first plain-driver S1 attempt was stopped minutes in.
- S1 (canonical-stratified-incremental-msm), published ecb9654b:
  - Truth 40/40, paired with npcausal 20/20, properties 129/131.
  - Red: interval_calibration/logit_v1_a and logit_v2_a correctly_specified (SE-ratio CI ends 0.927 and 0.939 vs floor 0.93).
  - Diagnosis tests/diagnostics/x8_logit_small_stratum: the shipped unstratified logit MSM at n_s≈400 under-reports alike (0.896 vs 0.867), and both arms are calibrated at 4x n. Not a defect.
  - Moved to reporting (003448e7), re-run at the same seeds: byte-identical. Owner X8-logit-small-stratum.
- S1b (canonical-stratified-msm-identity), published 70005d5b:
  - Truth 18/18, paired 8/9, properties 35/36.
  - Red: msm[W][V=2] paired row, inconclusive only on the calibration leg (0.0523 vs 0.05); and identity_v2_a calibration (0.926 lower vs 0.93).
  - Diagnosis: estimates agree to 6e-6, and R's Gaussian Lrnr_glm inflates its own SE by 2.2%. Not a defect.
  - Moved to reporting (d92f7a21), re-run byte-identical. Owner X8-identity-small-stratum. Anchor renamed to stratified-identity-link-msm before the run.
- S2 (canonical-stratified-drtmle, declared reporting): running DETACHED via _x8_run_s2.cmd from HEAD 70005d5b (pushed). Log: _x8_s2_run.log; scratch output: _x8_runs/s2. The primary scenario finished (800/800 plus R); the property study was still running at handback.
- Page drafts are in cleverly-beta-plans/_x8_pages/. They need the {RED_CELLS}/{MEASURED} sections, then `python -m tests.studies.evidence.document`.

## Remaining steps
1. Wait for "EXIT" in _x8_s2_run.log. Do NOT edit the worktree before then; the manifest records git status.
2. Check the S2 artifacts are LF, then commit them ("Publish ..."). For any red, diagnose it, give it an owner in red_cells.py and the roadmap, and add a reading test. S2 is already under reporting, so no re-run is needed.
3. Copy the 3 page drafts into docs/technical-reference/method-evidence/:
   - Fill the measured table (copy the quantity rows from randomized-multi-arm-missing-outcome-dr-tmle.md) and the red-cell paragraphs.
   - Run `python -m tests.studies.evidence.document --slug <slug>` for each of the 3 slugs.
   - Add the toctree entry in method-evidence/index.md, the validation-grid.md rows, the evidence.md / technical-reference index links and the red-cells.md ledger rows (red_cells.report runs from document).
4. Run prose --update, `nox -s docs`, the full fast suite (`pytest -q -n auto --dist loadgroup`), then commit and push.
- S2 finished with EXIT 0. Artifacts are copied into tests/canonical/drtmle_stratified and are NOT committed.
  - Truth tests 8/9 for each implementation; paired 9/9.
  - Properties 23/28. Red: all four treatment_correct robustness cells (marginal, v0, v1, v2) and interval_calibration/v2_ate__correctly_specified.
  - The reds are undiagnosed. Next: diagnose them (DR treatment_correct bias pattern, as in RM18-one-sided-bias), give them owners and a reading test, then commit, then pages, suite and docs.

## S2 diagnosis and fixes (51c9a6ea), S1 republished (1b907b94)
- S2 treatment_correct reds (diagnostic tests/diagnostics/x8_drtmle_treatment_correct, 400 declared draws; the stratified refit reproduces the committed rows exactly):
  - Inside each stratum, the bias is shared: stratified 0.0121-0.0237, shipped unstratified subset fit 0.0133-0.0237, R drtmle with the same arrays 0.0099-0.0157. This is the RM18 one-sided bias at stratum size.
  - The marginal mixture inherits it: 0.0151 vs 0.0029 for the unstratified marginal. At n=8000 it falls to 0.0058, faster than its spread (0.0269 to 0.0135). Verdict: (b), not a defect. Owner X8-drtmle-one-sided-bias.
- ey[1][V=2] truth rows and v2_ate calibration: shared with R on the same draws (coverage 0.900 vs 0.8925; SE ratio 0.985 vs 0.973). Owner X8-drtmle-small-stratum.
- Defects found and fixed:
  - S2 calibration and both_correct robustness cells shared a stream. The robustness cells now have their own stream at the same budget; the calibration stream is unchanged.
  - S1 published efficiency columns despite declaring none. The bounds now go only to the calibration controls. S1 re-run: verdicts unchanged, rows byte-identical; republished as 1b907b94.
- Pages, grid, evidence, toctree and links are written. Prose: 0 undecided.
- S2 RE-RUN running DETACHED (_x8_run_s2.cmd) from pushed HEAD 1b907b94. Log: _x8_s2_run.log.

## Remaining
1. Wait for EXIT in _x8_s2_run.log. Then check the LF artifacts. Expect the same reds (only the robustness both_correct stream changed). Commit "Republish ..." and push.
2. Run `python -m tests.studies.evidence.document --slug canonical-stratified-drtmle` and update the S2 grid row counts if they change.
3. Run test_method_evidence, the ledger and band-reading tests; then the full fast suite at -n auto, prose, and `nox -s docs`. Commit and push.
- Handback forced while the S2 re-run was still running (detached, from 1b907b94). The remaining steps are unchanged:
  - Wait for EXIT, check LF, commit and push.
  - Run document --slug canonical-stratified-drtmle and update the grid row counts.
  - Run the gates, the full suite at -n auto, prose and nox -s docs; commit and push.
  - Write X8-pr-body.md, following F4-pr-body.md's structure.

## DONE (cf20f3f2, pushed)
- S2 re-run (951f1dbd): failed_replicates 0; complete counts. Only the 4 both_correct robustness cells moved, and all pass. The primary artifacts are byte-identical. 23/28 with the same 7 reds.
- Pages refreshed; sl3 pin added to the grid; the "coefficient" false positive in test_method_evidence is fixed, with point/longitudinal MSM grid wording corrected.
- Full suite 15,353 passed / 215 skipped. ruff, mypy, nox -s docs and prose are clean. PR body: X8-pr-body.md.
