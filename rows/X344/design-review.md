# Design review of `calibration-columns` (X344) at e75d2025

**Verdict: queue after fixes.** 0 blockers, 4 should-fix, 3 nits. Findings 1 to 3 change the declaration, so make them before the run. No cell, law, size, seed, count or threshold needs to move.

## Gated cells

"At pilot": exact binomial chance of the gate at the nearest pilot's rate. "Predictive": the same, averaged over the noise of that pilot. For size it uses a Beta prior fitted to the spread of the 600-fit pilots (mean .028, SD .013), for power and controls a flat Jeffreys prior.
"Smallest" is the lowest count of rows in one arm with one event code up to the target time, in two smoke draws per cell; "followed" is the lowest count of one arm followed past it. A test fold holds about a tenth.

| cell | reading | pilot | at pilot | predictive | smallest / followed |
| --- | --- | --- | ---: | ---: | --- |
| S1 | surv; cens | 27/600; 20/600 (C, products, 20 columns) | 1; 1 | .9959; .9999 | 333 / 148 |
| S2 | surv; cens | 19/600; 24/600 (Cc, main, 20) | 1; 1 | >.9999; .9991 | 174 / 145 |
| S3 | surv; cens | 21/600; 7/600 (Ch, products, 16) | 1; 1 | .9999; 1 | 206 / 150 |
| S4 | surv; cens | 19/600; 13/600 (C, functions, 20) | 1; 1 | >.9999; 1 | 340 / 147 |
| S5 | surv; cens | 6/160; 5/160 (C, main, 32, n = 8,000) | 1; 1 | .9952; .9979 | 1,364 / 600 |
| D1 | surv; cens | 13/600; 8/600 (C, default, 6) | 1; 1 | 1; 1 | 351 / 138 |
| D2 | surv; cens | as S2 | 1; 1 | >.9999; .9991 | 178 / 149 |
| D3 | surv; cens | as S3 | 1; 1 | .9999; 1 | 185 / 157 |
| P1 | surv, power | 380/400 | 1 | 1 | 272 / 108 |
| P2 | surv, power | 371/400 | 1 | 1 | 130 / 116 |
| P3 | cens, power | 359/400 | 1 | 1 | 323 / 155 |
| P4 | cens, power | 354/400 | 1 | 1 | 127 / 153 |
| T1 | surv; cens | 1/200; 3/200 (CT, products, 16) | 1; 1 | 1; >.9999 | 102 / 568 |
| T2 | surv, power | 59/60 | 1 | 1 | 220 / 1,143 |
| T3 | cens, power | 31/32 | 1 | .9988 | 414 / 2,077 |
| T4 | surv; cens | 2/100; 0/100 (CT, default) | 1; 1 | .9987; .9999 | 113 / 571 |
| K1 | surv; cens, control | 58/387; 71/387 | control power 1; 1 | .9989; 1 | 357 / 139 |
| K2 | surv; cens, control | 33/100; 45/100 | control power 1; 1 | 1; 1 | 113 / 565 |

**All together:** above .9999 at the pilot rates; **.983** allowing for pilot noise (Bonferroni .983); .998 at the module's declared rates (size .05, power .85, K1 .15, K2 .33), which reproduces `joint_pass_probability`. All are above .90.
With a flat prior on every size cell the figure is .84. That comes almost wholly from the 160 fits behind S5 (.929 and .968) and S1's 27/600 (.975), and ignores that all other pilots at 16 to 20 columns read .012 to .045. It is no finding.

Gate boundaries: size passes at up to 196 of 3,000 (.0653); power from 777 of 1,000; control from 92 of 1,000. A control passes .998 at a true rate of .12, .81 at .10, .43 at .09 and .026 at .075. A size cell passes with probability .02 at a true rate of .075.

## Findings

### 1. Should-fix: the `gated` policy contradicts the declared red-cell reading. Changes the declaration.

`tests/studies/calibration_columns.py:68-74` declares that a failed cell is a result, that nothing reruns, and that the row takes the committed caps. The plan adds that the page prints every failed cell. The record declares `publication_policy="gated"` (in `STUDY`). A run with one red cell could not be registered as declared:

- `tests/canonical/regenerate.py:2816` stops with an error. The artifacts are still copied (`declared_run.py` docstring).
- `tests/unit/test_method_evidence.py:1270` requires every property row of a gated study to pass, and `tests/unit/test_red_cell_ledger.py:84` requires a study with a red row to be `reporting`.
- Changing the policy after the run fails `test_method_evidence.py:724`, because the manifest records the policy of the run.

The remaining routes are a rerun, which the declaration forbids, or a named exception. `docs/development/method-benchmarking.md`, "Registration and acceptance", asks for `reporting` "when a red scientific result is part of the declared evidence", which is this case.
**Fix:** `publication_policy="reporting"`, asserted in the design test. State that a red cell then takes an owner row, as `reporting` requires. `outcome()` still decides the caps, so no gate becomes weaker.

### 2. Should-fix: three red patterns have no declared outcome. Changes the declaration.

`outcome()` agrees with the plan's table on 60,000 random patterns of the 30 gated readings (0 mismatches), and no cap rises when a default-library partner fails. But the study can also turn red in ways that `outcome()` and the docstring do not name:

- **Defect suspect.** An ungated reading of a correct model with a lower limit above .075 fails its row (`reading_verdict`; `calibration_columns_properties.py`, `summarize_properties`). Planted rows with P3's survival curve at .15 gave `passed=False` and "defect suspect", while `outcome()` reads only gated readings and would return the new caps. That reading is the size of a correct 16-column model, so it bears on the cap of the other curve.
- **A red primary.** The sibling study declares that nothing is registered until the fit is diagnosed. This one says nothing.
- **Lost fits.** A cell above the 1% failure bound, or one whose worst case fails, is red in the accounting while `gates.csv` may read "pass". The docstring does not say which of the two feeds `passed`, and no function builds that mapping.

The chance is small (3e-8 per defect suspect at a true rate of .05), but the reading must be fixed before the run.
**Fix:** state that `passed` is the final verdict after the failure accounting; that a defect suspect on a curve gives that curve's row the committed caps until it is diagnosed; and that a red primary stops registration. Add a small function from the published tables to `passed`, and one planted test for each pattern.

### 3. Should-fix: the record cannot give the share of folds that chose each member. Changes the record, so the declaration.

Plan section 5: "The study publishes, per cell, the share of folds that chose each member." `CLOCK_FIELDS` keeps `wide_models` and `models` only, and `gates.csv` publishes `wide_share`. The default library has three members, so "treatment only" and "main" cannot be told apart, and the rows cannot recover them later.
This matters in T4. In 10 smoke fits at the declared size, **23 of 100 censoring models and 6 of 200 survival models were treatment only**, with 0 columns. Those models are misspecified, since the censoring intensity of CT depends on `L`. The table of the docstring gives T4 `d` as "7, 14". The gate stays sound for what users run, and a pass is conservative. But a red T4 could not be told apart between crowding, which the cap is about, and a wrong choice, which it is not. D1 and D3 chose no treatment-only model in 8 fits each.
**Fix:** add `treatment_models` to `CLOCK_FIELDS`, publish the three shares in `gates.csv`, and write T4 (and R and D where it occurs) as 0, 7 or 14.

### 4. Should-fix: the equality test is empty for the censoring clock of `path_pit`. Test only, no change to the declaration.

`tests/unit/test_calibration_columns_design.py`, `test_the_nuisance_phase_gives_the_reading_of_the_full_fit`, compares T1 at 150 units. There the censoring test is withheld in **19 of the 20** samples, so the comparison is `None == None`. That clock carries the caps of a registry row (T1, T3, T4, K2). The other clocks and both curves of D2 at 300 rows are read in 20 of 20.
The shortcut itself looks right: at 600 units the censoring p-value exists in 6 of 6 samples, and the one full fit compared there was bit-equal (p = .837).
**Fix:** use about 600 units for T1, with fewer samples if time matters, and assert that no compared p-value is `None`.

### Nits

5. `joint_pass_probability` leaves out the primary, which `guide/studies.md` "Sizing" counts among the gates. Its coverage gate passes with probability .9997 at coverage .95 and .978 at .94, so the joint figure stays above .95. Name it in the design test. No change to the declaration.
6. The design test takes T3's power as .85 by assumption, not from its pilot (31 of 32). The predictive chance is .9988, so nothing follows. A comment would do.
7. `columns_min` and `columns_max` are published but not checked after the run. For S, P, T1 to T3 and K the width is fixed by the one-member library, and the design test proves it. The registry test should read the published columns when it computes the caps.

## Checks

1. **Law: no finding beyond 3.** Recomputed with separate code on 4,000,000 draws: target times NPH 1.1463, NPHc .8864, CW 1.0394, CWc .8315, against 1.1462, .8863, 1.0392, .8314 declared; the four knots agree to 2e-4. Raised switches are log-hazard slopes of a continuous-time law, so no hazard has an upper bound to pass, and the treatment law does not change. The correct models nest the law in S1 to S5, T1, K1 and K2. The longitudinal designs have full rank (15 of 15 and 46 of 46 columns).
2. **Controls: no finding.** Both target over-rejection of a correct model and fail there: K1 at .15 and .18, K2 at .33 and .45, against a needed .092. The width control (a default library must fail the width test) fails as it should.
3. **Pilot: no finding.** The code is the plan's rule: start at the registered switch, 400 new fits per step, stop at .85, at most ten raises. The four chosen switches follow from the file. The 17,600 possible pilot seeds and 46,000 study seeds share none. Refitting the first 40 pilot keys of the last CW and CWc steps gave 37 and 39 rejections, consistent with .8975 and .885. A switch with true power .80 passes one step with probability .006.
4. **Pass probability: no finding.** See the table.
5. **Something to measure: no finding.** A smoke fit of each cell outside R recorded 16, 32, 14 or 45 columns on every fold where claimed, and withheld no reading. The caps are .128, .049 and .0245, from the cells' own n and columns.
6. **Nuisance phase:** finding 4.
7. **Declaration:** findings 1 and 2.
8. **Primary: no finding.** Truth recomputed as -.12505 (Monte Carlo error 1.3e-5) against -.125039. The sibling's primary, with 3 covariates and main terms, read coverage .947 and SE ratio .990, inside margins of .90 and .80 to 1.20. D1's own fit has no pilot of the estimate.
9. **Cost and shards: no finding.** My timings give about 41 core-hours, against 45. A two-shard smoke completed, a second launch of shard 1 reused all 26 keys, and the merge wrote every artifact; it then stopped on the primary gate, as two replicates must. Rows do not depend on the order of the keys, and `gates.csv` regenerates from the stored rows.
10. **Learners: no finding.** No gate, key or label reads a learner's name. The default-library cells gate the test's size on the fits users run.

The design test passes in full (50 passed, 146 s).

## Limits of this review

S5 has no pilot with products at 8,000 rows; its figure rests on 160 main-terms fits and the pooled prior. S1 and S2 borrow pilots at 20 columns, and S2's are main terms. The pilot file holds totals only, so I checked 80 of its keys and not all.

## Remediation at 78f40089

| finding | fix |
| --- | --- |
| 1 | `publication_policy="reporting"`, asserted in the design test |
| 2 | `final_outcome` reads the published `passed` after the failure accounting: a defect suspect gives its row the committed caps, a red primary stops every change. Two more accounting clauses, so that a lost fit is judged on an ungated reading too. Planted tests for each pattern |
| 3 | the record counts the fold models of each member, and `gates.csv` publishes the three shares |
| 4 | T1 at 600 units on 6 samples, and no compared p-value is missing |
| 5, 6 | stated beside the joint probability in the design test |
| 7 | for the registry test after the study |

The [repeat of both reviews](reviews-repeat.md) found that lost fits did not reach the ungated readings. Fixed and clean at `fcc4c4cb`.
