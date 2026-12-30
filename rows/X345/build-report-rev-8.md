# X345 build report, revision 8

## Open questions

1. **T1. Which plug-in standard error should a withheld ATT report?** The raw influence-curve errors agree with the check on and off. The final public errors do not. On the same point estimate of 5.016406697055218 the withheld fit reports 0.19594057732180897. Disabling the check gives 0.19660817651218823 because the existing leverage correction skips withheld estimates. I left leverage unchanged. The equality test isolates the builder before that correction.
2. **T18. Should simulated confounding refuse an identified ATT that lacks an interval?** The qualitative surface has no interval or inference-status field. It returned four cells and zero failures. Section 6 expects refusal or withholding, and section 3 specifies no change to this consumer. I left it unchanged.

Run this in `tmle` with the new tests on the import path. The saved version and output are `questions.py` and `questions.txt` under `plans/rows/X345/evidence/build/`.

```python
from importlib import import_module
from unittest.mock import patch
import cleverly as c
from cleverly.sensitivity import ConfounderStrengthGrid
from tests.unit.test_constant_arm_any_outcome import frame, point, study, settings

d = frame(0.)
a = point(d, ("att",))["att"]
with patch.object(import_module("cleverly.estimators.tmle"),
                  "constant_outcome_cells", return_value=frozenset()):
    b = point(d, ("att",))["att"]
for e in (a, b):
    print(e.inference, e.psi, e.plugin_std_error)
r = study(d).identify(c.ATT()).estimate(**settings())
s = r.sensitivity.simulated_confounding(
    estimand="att",
    grid=ConfounderStrengthGrid(treatment=(0., .1), outcome=(0., .5)))
print(r["att"].inference, len(s.cells), len(s.failures))
```

## Implementation and departures

The point check uses observed, positive-weight rows at the fixed intermediate level and within the relevant stratum. Equality uses eight times binary64 machine epsilon times the largest absolute scored outcome in original units. Conditional effects record their own arm and reference separately from reads of means. The score verdict excludes only the equations attributable to withheld estimates or constant arms.

The longitudinal check reads the observed outcome at the reported horizon among contributing followers. The pooled g-formula uses all contributing rows of the outcome regression. The earlier-node, event, hazard and separation definitions stay in place. I added no check of individual levels in a mixed regimen.

- Both baselines already pass through the common parameter-status builder. This avoided duplicating the check in `baselines.py`. C-TMLE and variance-calibration calls forward the fixed intermediate level.
- I updated eight additional pages required by the documentation map. The offline build disabled external inventories.
- I used the first 20 registered keys of one relevant stream per study. The sample checks paired draws, not the full count. I did not rerun coverage or generate study rows.
- The two questions above limit T1 and T18. Existing refusals remain in force, including a Riesz endpoint with no root and an endpoint working model. Case-control data have binary outcomes.

## Files

Under `tmle/src/cleverly/` the shared edits were as follows.

| File | Local changes |
|---|---|
| `longitudinal/estimator.py` | Import the horizon check. Pass data at five status calls. Apply precedence in `_parameter_status`. Check coefficient read sets outside the measured-term branch and carry the status into support. Give the warning the prepared data, name constant regimens, restrict grid advice to survival, update the parameter documentation. |
| `inference/influence.py` | Add `one_value` and use the scored scale in `constant_outcome_cells`. |
| `_support.py` | Compare absolute scores and include the worst retained equation in the reason. |
| `_inference_status.py` | Update both existing status records, the alternative for known costs and the band note. |
| `inference/results.py` | Unchanged. |

Other source edits were `effect_curves.py`, `targeting_curves.py`, `estimators/{_outcome_floor,atmle_result,ctmle,iptw,mediation,tmle}.py`, `longitudinal/{gformula,sequential}.py` and `targets/{base,builtin}.py`.

In `tmle/tests/unit/` I added `test_constant_arm_any_outcome.py`, added plot and summary checks to `test_plotting_result_matrix.py` and replaced the obsolete X337 ATT expectation in `test_outcome_floor_witnesses.py`. Its original assertion required the very interval this change withholds. It now requires the constant-arm status, no interval and no few-event explanation for that arm.

I also updated `test_conditional_contrast.py`. Its globally constant cost now triggers the arm refusal before the rank check. I retained that fixture and the rank-zero assertion in separate cases. A tree predicts a varying cost exactly in the rank case.

Under `tmle/docs/` I changed `architecture-invariants.md`, `roadmap.md`, `development/releases.md` and these Markdown pages.

- `technical-reference/` — adaptive-iptw, adaptive-tmle, collaborative-tmle, conditional-effects, hard-stop-review, index, inference, longitudinal-tmle, mediation, parametric-gformula, point-treatment-tmle, scope-and-refusals, sequential-baselines, validation-methods.
- `user-guide/` — capabilities, conditional-effects, inference, longitudinal, longitudinal-estimators, longitudinal-plans, mediation, reading-output, trial-with-external-data.

The report and evidence are in `plans/rows/X345/build-report-rev-8.md` and `plans/rows/X345/evidence/build/`. The previous report is unchanged.

## Section 4 tests and mutations

`mutations.py` runs the control, replaces one function body in memory, repeats the test and restores the original in `finally`. All 57 applied changes failed their checks. The log is `mutations.txt`. The tests use costs 0 and 5 where defined. Mutations use a discriminating case, generally 5.

| Test | Change that made it fail | Result |
|---|---|---|
| T1 | Restore the binary restriction or bounds guard | Both failed. Public error question above. |
| T2 | Exact equality, wide tolerance, within-arm scale, scaled longitudinal target | All four failed. |
| T3 | Read every arm for ATT and ATC | Failed. The unaffected pair also accepts a band and refit variance. |
| T4 | Check the reference only | Failed. |
| T5 | Ignore the fixed level | Failed. |
| T6 | Include zero weights or missing outcomes | Both failed. |
| T7 | Drop the carried status | Failed. |
| T8 | Bypass cell checks on costs | Failed. Additional cases cover regimes, tilts, discrete policies, projections and heterogeneity. |
| T9 | Keep withheld jackknife or replicate refits, discard draw zero on either bootstrap path | All four failed. |
| T10 | Bypass declared-mechanism check or omit inference in reconstruction | Both failed. |
| T11 | Withhold every block, use the mediator arm, always exempt the natural block | All three failed. |
| T12 | Include external rows in the trial check | Failed. Trial replay also checked. |
| T13 | Restore the binary guard | Failed. Two-valued calibration checked separately. |
| T14 | Disable the continuous check, skip repeated outcomes, skip working models or restrict their terms, flag hazards, flag a varying pooled model | All six failed. |
| T14a | Drop the clever-covariate mask, require one level, inspect level zero alone | All three failed. |
| T14b | Insert the time into constant nodes or skip replicate designs | Both failed. Also checked another truncation bound. |
| T15 | Inspect earlier carried predictions | Failed. |
| T16 | Skip everything, skip nothing, use the displayed bar, pool fold records, keep signed scores, drop a stratum or mechanism column | All seven failed. |
| T17 | Restore the binary exemption condition in the floor or separation check | Both failed. |
| T18 | Replace the status with ordinary inference for saved results, contrast, band, omitted-variable bound, marginal bound and E-value | All six failed. Tilt, truncation, refutation, validation and assessment ran separately. Simulated confounding remains open. |
| T19 | Lower the pattern limit by one | Failed. Random designs also matched the unlimited scan. |
| T20 | Remove checks, check only the whole sample, omit the bottom set, change the anchor reason, invalidate a constant half-sample | All five failed. Checked split ties, paired scores and both entry points. |

## Bit comparisons

Against `3447345d2c14550a38615519bbf6ad4a63f2a50f`, `bits.py` and `compare.py` found **zero point differences in 92 values from 26 fits**. The 40 varying-arm records, eight hazard records, fixed binary example and mixed-level dynamic and stochastic examples matched. Comparisons use hexadecimal floating-point values, public standard errors and limits where available, status, support label and row. Curve rows use their own status and limits.

The fixed examples lost 24 intervals across point cost (4), direct effect (2), adaptive IPTW (2), mediation (3), score assessment (3), targeting curve (7), longitudinal means and contrast (2) and ATMLE (1). Two longitudinal coefficients changed status with no availability change. Two three-arm binary comparisons gained intervals. The four additional hazard working-model coefficients matched exactly in `hazard.py`, including plug-in errors, `few_deciding_units_plugin` and `experimental`.

`options.py` crossed strata, clusters, weights and missing outcomes with fixed and varying costs. All 128 points in 32 pairs matched. Only the 32 ATT records reading the constant control changed. Saved results matched their originals. Twelve bootstrap configurations per checkout returned zero failed draws.

The outcomes agree with the direction of the recorded probes. Coverage was 0/190 for cost ATT and ATC, 0/27 for the affected direct-effect control mean, and zero for the affected longitudinal contrast, mediation direct and total effects, ATMLE and calibration intercept. The other regimen (.946) and indirect effect (.935) keep intervals. The score slope (.989) still follows the plan's whole-arm rule. These are prior coverage figures. No coverage run was repeated.

## Before-code map

| Rev 8 place | Checkout place before editing | Difference |
|---|---|---|
| 1–3 TMLE 11840–11962, TargetContext 578, builtin 1078 | _estimates_for 11657, checks_cells 11840, guard 11878, _modifier_cells 11962, reads 585, _conditional 1078 | targeted_rows at direct_effect 365 needs the level at the call site |
| reads consumers | _unsolved_codes 12655, _with_arm_components 12702, _arms_read_by_code 12755, _carry_cell_status 13000, CTMLE 2463 | Keep reads separate |
| 4–5 influence 1871, TMLE 12925/12966 | constant_outcome_cells, distinct_rows call, _pattern_has_constant_cell | Same |
| 6–7 score verdict 1507, reason 4997, separation 1580, floor 134 | Same, validation/score 685–842 and 1160, targeting 2988 | Separation delegates the family check to constant_arm_rows |
| 8–11 IPTW, mediation, ATMLE, score | _targets 1998, _assemble 2015, blocks 1396/1445, trial 1203 and refit 1337, constant_arm/calibration 3020/3026 | Trial refit copies the original |
| 12–14 sequential 5257, estimator 7116/7471, baselines 666, gformula 2606 | constant_nodes, _parameter_status at 6433/6490/6506/6758/6806, _msm_estimates, IPW constant terms, _constant_nodes | Same |
| 16 targeting curves | WITHHELD, targeting_fit 1334, _TargetingRows 1591, study 7945, _curve_assessment 1178 | Same |
| 17–18 statuses and warning | _inference_status 1186/1979/2198, estimator 7325/7448 | Line offsets only |
| §4 and §6 | test_outcome_floor_witnesses.py 175, test_plotting_result_matrix.py, effect_curves 308/877/925, marginal 597, assessment 5510 | T1–T20 new |
| §7 status and support tables | inference 274/1796/1802, architecture 317–363, point-treatment-tmle 989/1228/1570 | Support row at 1228 on the point page |
| §7 other rows | roadmap 211/220, scope-and-refusals 68/164/170, sequential-baselines 110, parametric-gformula 204–211, hard-stop-review 130, validation-methods 4041, longitudinal-tmle 1597/1666 | ATMLE page is adaptive-tmle |

## Study count and paired refits

The supplied count screened 2,198,157 attempts in 71 studies, with zero hits, zero identified gains and zero identified losses. It covered 310,600 primary and 1,771,650 property keys, including retries for the few-event draws. There were no flagged cells to refit.

`refit.py` used the registered drivers for 20 draws in each of 19 studies on both trees. Across 380 pairs and 9,051 captured records there were **zero gains, zero losses, zero changed labels or rows and zero different driver digests** after excluding timing. CPU times were 375.1875 and 406.515625 seconds. No sampled gate loss or uncomputable cell was found.

- Positive expectations — adaptive-iptw, adaptive-iptw-pairing, band-t-reference, cde-tmle, default-simultaneous-bands, known-score-att, projection-thin-cells, replicate-thin-projections, targeting-curves.
- Additional counted P studies — categorical-incremental, learner-assessment-families, learner-assessment-longitudinal, learner-assessment-point, learner-assessment-reassignment, longitudinal-incremental-dropout, longitudinal-repeated-crossfit, option-stopping-point, ovb-limit-plain, sequential-baselines.
- The three uncounted drivers use continuous treatments. None of mtp-pricing, mtp-tuning or mtp-tuning-extensions has a discrete treatment arm to check. This does not exclude the pooled longitudinal horizon check.

The sample does not settle the registry-wide freeze. All unresolved studies follow, grouped by the count's flags. F denotes an incomplete freeze, R missing replicate comparisons, P a draw or mask gap and D a historical refit discrepancy.

- **F** — adaptive-iptw, adaptive-iptw-pairing, adaptive-iptw-regime-missing-crossfit, adaptive-iptw-repeats, adaptive-tmle-trial, asymmetric-wald, canonical-stratified-msm-identity, canonical-tmle, cde-tmle, default-simultaneous-bands, ep-outcome-types, in-sample-design-width-longitudinal, inverse-weight-calibration-longitudinal, known-score-att, learned-rule-intermediate, longitudinal-incremental, longitudinal-repeated-ipsi, longitudinal-repeated-outcome, longitudinal-repeated-sdr, mediation-incremental, mediation-incremental-slow-g, mediation-static, omitted-variable-bound-plugin-se, outcome-floor-targeting, parametric-gformula, point-msm, refuter-calibration-longitudinal, repeated-crossfit-tmle, replicate-weight-tmle, score-assessment, score-assessment-compositions, small-sample-wald, targeting-curves.
- **FD** — adaptive-tmle-selective, working-model-few-events.
- **FR** — band-t-reference, canonical-cvtmle, conditional-projection, cumulative-bound-omission, fold-evaluated-cvtmle, fold-evaluated-strata, fold-targeted-cvtmle, inverse-weight-calibration-families, learned-rule-fold-covariance, learned-rule-optimal-compositions, learned-rule-optimal-regret, learned-rule-ovb-limits, learned-rule-strata, learned-weighted-tmle, mar-attributable-tmle, mar-natural-course-tmle, marginal-bound-limit-coverage, omitted-variable-bound-se, ovb-limit-coverage, ovb-limit-default-level, projection-evidence, refuter-calibration-point, refuter-sampled, stacked-mar-arm-indexed-cvtmle.
- **FP** — categorical-incremental, learner-assessment-longitudinal, longitudinal-incremental-dropout, longitudinal-repeated-crossfit, sequential-baselines, mtp-pricing, mtp-tuning, mtp-tuning-extensions.
- **FRP** — learner-assessment-families, learner-assessment-point, learner-assessment-reassignment, option-stopping-point, ovb-limit-plain, projection-thin-cells, replicate-thin-projections.

## Commands and last lines

Runs used `env/Scripts/python.exe`, the selected tree's `src` and root first on `PYTHONPATH`, bytecode disabled, and a check of `cleverly.__file__`. Test runs used fresh temporary directories and disabled the pytest cache. The search manifests are in the evidence directory.

| Command | Last line or result |
|---|---|
| `python refit.py 3100` in each tree | CPU 375.1875 and 406.515625 |
| `python bits.py`, `python options.py`, `python compare.py` | 26 fits. Options pairs 32, points 128, record changes 32. |
| `python mutations.py` | T20_half FAIL as expected |
| `python hazard.py`, `python questions.py` | Same Riesz endpoint refusal. Four surface cells, zero failures. |
| `python selection.py`, `python extra.py`, `python indirect.py` | 177 direct, 715 route and mention files, 251 indirect, nine covered by static |
| `python docs.py` | Prose 26 pages, 18 findings on each tree. Documentation impact PASS. Incremental Sphinx status 0. |
| `ruff check .`, `ruff format --check .` | All checks passed. 4,033 files formatted here, 4,032 on base. |
| `python -m mypy` | Success, no issues found in 412 source files on each tree |
| `git diff --check -- src tests/unit docs` | No output |

## Pytest comparison

The static command was `CLEVERLY_TEST_TIER=static pytest -q -n 4 --dist loadgroup tests/unit`. The file lists ran with `pytest -q -n 4 --dist loadgroup @<manifest>`. The indirect run also included `test_conditional_contrast.py`. The final two-file rerun used one process. The table gives the pytest counts in each last line. Runs overlap.

| Run | Base | X345 |
|---|---|---|
| Focused module, X337 witnesses and new plot case | New tests | 207 passed |
| Static | 12,111 passed, 13 failed, 1 skipped | 12,115 passed, 13 failed, 1 skipped |
| Direct and memory, 177 files | 16,555 passed, 154 failed, 21 errors, 5 skipped, 1 xfailed | 16,576 passed, 140 failed, 17 errors, 5 skipped, 1 xfailed |
| Routes and mentions, 715 files | 37,700 passed, 70 failed, 18 errors, 52 skipped, 1 xfailed | 37,716 passed, 59 failed, 13 errors, 52 skipped, 1 xfailed |
| Imported fixtures, 251 files plus conditional contrasts | 8,307 passed, 109 failed, 32 errors, 25 skipped | 8,321 passed, 98 failed, 32 errors, 23 skipped |
| Isolated survival preview and conditional contrasts | 147 passed | 148 passed |

**No changed-only failure remained on rerun.** The first direct run found the rank-zero fixture described above. The route run found one additional failure in `test_survival_ctmle_planned_work.py`. The preview required 5,001,878,866 bytes when 4,405,776,384 were available. The entire file passed after the parallel workers exited. No memory threshold changed.

**Absent data.** Pytest reported 14,699 absent study files on base and 14,669 here. Missing files prevent interval audits, reference and parity comparisons, and checks of committed studies, including band reruns, few-cluster designs, two-phase references and learner-assessment reassignment. In the direct batch all 156 remaining X345 failures and errors concerned unavailable artifacts. In the route batch 68 were missing-file or lean-checkout errors. The indirect batch also includes missing pilot and run files, missing copies of `L2-4000-P-ok3.jsonl`, `L1-1000-P-mis.jsonl` and `L1-1000-P-ok2.jsonl`, and a reassignment run whose hash is the empty-input hash. The per-run `test8*.txt` files list failed and error IDs and the study paths printed by pytest. `summaries.txt` gives paired differences. Differences in available data prevent treating extra passes as statistical improvements.

**Other shared failures.** These include the 13 Bash-dependent CI scope cases, the hazard walk golden comparison, the learned-rule arms assertion comparing infinity to `deprecated`, asymmetric audit bound flips, and two longitudinal few-cluster pilot-file assertions.

## Limits

I did not run the full suite, `test_method_evidence.py`, the original count, coverage, or any new study. The fresh offline Sphinx build could not resolve external inventory references. The final incremental build passed. The sampled and synthetic comparisons establish equality for the listed cases only. The design cross-product was exhaustive for the point ATT and treated-mean examples. Other routes have targeted first-fit, bootstrap, saved-result or replay checks, without a complete cross-product of all options and consumers. The frequency shortcut itself excludes clustered and weighted longitudinal fits. The mutation controls use representative cases, including injected failed draws and a forced pooled flag. No mutation was applied for the unresolved qualitative surface.

No commit or push was made.

The paired refit records (`<study>.base.jsonl` and `<study>.tmle.jsonl`) are packed in
[paired-refits.tar.gz](evidence/build/paired-refits.tar.gz).
