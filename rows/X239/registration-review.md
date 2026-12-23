# X239 registration review

**Verdict: the registration is sound. Fix M1 before the PR opens.** The evidence supports every declared target, and no gate is weakened.
Reviewed: `422d181a`, `99aae42a`, the draft `pr-body.md`, against `e2978672`. HEAD `2a18caf5`.

Counts: 0 blocker, 1 major, 6 minor, 3 nit.

## Verified, no finding

- **Artifacts.** No file of `tests/canonical/composite_tmle_targets` changed after `719a5c9b`. All seven hashes in `run.log` match the files. The manifest and the log name commit `e92cafce`, a clean tree, n = 3,000, 2,000 primaries, 10,000 calibration and 1,600 corrected replications.
- **Declaration.** The law, properties, canonical module, pilot and `regenerate.py` are unchanged since `e92cafce`. Under `src/`, only `mediation.py` (from main) and `_support_rows.py` changed.
- **Verdicts, recomputed from the parquet.** Bias, spread, exact coverage limits and SE ratio agree on all 162 cells to rounding (bias limits to 1.3e-5). A bootstrap of my own agrees with the published SE-ratio limits within 0.002 on five cells. Over the 54 interval cells the SE-ratio limits run 0.970 to 1.032 and the coverage limits 0.939 to 0.960. The largest bias limit is 0.076 SD against 0.25. The 17 `drift` controls use 0.25 of the targeted SD, and all discriminate. 159 of 159 gated cells and 20 of 20 primaries pass, with no failed fit.
- **Declared targets.** Each of the 17 TMLE functionals has a passing primary, 3 calibration and 3 bias cells. Each of the 3 guarded functionals has a passing primary, calibration, bias and two one-wrong cells. All controls pass. Nothing unscored is declared.
- **The new limit is true.** In 60 fresh `mechanism_drift` fits, 57 read experimental, nearly all for the sparse arm. The page's "about 6%" is right: 17 of 300 fresh saturated three-arm fits.
- **Shared gates.** No other study has an `untargeted_control` cell in `interval_calibration`, or a `target_bias` or `common_error` family. So the four edits of `test_method_evidence.py` change the reading of no other study. The interval screen row recomputes exactly.
- **Changed point tests.** The two that needed an unmeasured target now patch the row, and still test what their names say. The mechanism and mutation tests were already patched.
- **Tests run.** The two target modules: 350 passed. `test_method_evidence.py -k composite-tmle-targets`: 61 passed, 13 skipped. `docs_impact` with the draft body: PASS. My run of the audit modules hit its time limit, so I have no result for them.

## Major

**M1. Three waivers in the PR body are false, and a label change is not disclosed.** `pr-body.md`, waivers for `longitudinal-estimators.md`, `longitudinal-plans.md` and `longitudinal.md`: "no longitudinal label moves".
- `MeasuredTarget.covers` (`src/cleverly/_support.py`) now accepts a reversed ratio on every row. On main it accepts only a reversed difference. `G11.nodes4` declares a risk ratio and a survival ratio at visit 4, so their reversals (never against always) move from experimental to supported. I confirmed that the row covers both. The plan says so too (section 1, "Changed output outside D10").
- A direct call of `smooth_contrast` and the others on a declaring longitudinal row also moves to experimental.
- "What a user sees change" does not list the reversed ratio.

Fix: add the reversed ratio to that list. Reword the three waivers, for example: "states no label of a reversed ratio; `longitudinal-tmle.md` and `reading-output.md` carry the rule". My search of the three pages found no such statement.

## Minor

**m1. Two user pages still say that some composite estimates are unmeasured.** `docs/user-guide/reading-output.md:255-257` says that with a missing treatment "the study may have measured some of the fit's estimates and not others". Lines 341-347 of the same page now say that studies measured each of them. `docs/user-guide/data-design.md`, after the missing-treatment paragraph, says "two estimates of one fit can differ". On these rows only `contrast()` differs now. Fix: drop "or with a treatment that is missing for some rows", and replace the second sentence by the `contrast()` rule or a link.

**m2. The study page does not comment on its weakest rows.** In "Accuracy against known truth", every `low` against `mid` primary has coverage 0.934 to 0.940 and an SE ratio of 0.952 to 0.959. For four of the six the 99% interval of the SE ratio excludes 1 (`ate[low vs mid]`: 0.915 to 0.993). They share draws, and the calibration cells on 10,000 separate draws read 0.995 to 1.000 for `tables` and `guarded`. The rows pass, but a statistician will ask. Fix: two sentences after the table with these numbers.

**m3. `evidence.md` overstates the TMLE settings.** The new row says "under exact, wrong and fitted nuisances". For `TMLE` only the outcome regression was wrong. A wrong treatment or recording mechanism ran only on the guarded pair. Fix: "exact nuisances, a wrong outcome regression, and fitted nuisances".

**m4. The TMLE rows carry no limit.** Plan section 3.7 says to add a limit that names the nuisances and the laws. `D10.tmle_outcome_treatment` and `D10.tmle_three_arm` have `limits=()` (`src/cleverly/_support_rows.py`), so a user sees no scope beside `supported`. Fix: add one short limit (two binary-outcome laws with a three-level covariate, n = 3,000), or record in the plan why not.

**m5. The parent page does not link the new study.** Plan section 7 asks for it. `method-evidence/observational-missing-data-dr-tmle.md` scores one composite TMLE difference on each law and does not say where the means and ratios are measured. Fix: one sentence with a link under "Limits".

**m6. The inventory test does not read the controls.** `regenerate.py` says that nothing on a law is declared while one of its controls is red. `_measured_arms` in `test_measured_target_inventory.py` reads positives only, so a red control would leave the declaration test green. All controls pass today. Fix: assert that every control of `composite-tmle-targets` passed.

## Nit

**n1. The limit of `D10.three_arm` is hard to read.** "that cell reads robustness only" is study vocabulary, and this text reaches `support_limits`. Suggested: "With a wrong treatment mechanism, most of the study's fits of arm codes 1 and 2 had an arm below the sparse-arm floor. That check shows robustness, and is not evidence for the label."

**n2. "Sizing" on the study page.** The probabilities 0.71 and 0.97 come from a union bound (`test_composite_tmle_targets_design.py:80`), so they are lower bounds. Say "at least 0.71" and "at least 0.97".

**n3. PR body details.** "The `D10` rows now declare every arm functional on that evidence" is not true of `D10.outcome` and `D10.outcome_treatment`, which rest on the first study. The docs list omits `longitudinal-tmle.md`, `option-outcome-by-arm.md` and `red-cells.md`. The test table omits `test_measured_targets.py`, and `test_option_outcome_by_arm_witness.py` changed for the label rule, not for the new study.

## Remediation

M1, m1 to m6 and n1 to n3 are all fixed in cleverly-tmle 20319a7f and in [pr-body.md](pr-body.md). A second review of the
fixes and of the merge with main (b9541fde) found no blocker or major, 1 minor and 2 nits: one sentence on the parent study
page, one waiver and one wording. All fixed.
