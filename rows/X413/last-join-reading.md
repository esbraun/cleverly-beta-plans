# X413: reading of the long texts and of the last join

The repairs are in the library branch `codex/x413-texts`.

| Commit | What |
|---|---|
| `888600cb85` | the long texts |
| `4a4ef54be6` | the four majors and three minors of the last join |
| `b3e2845d9b` | a fifth fault, found while testing the repair |
| `b00451381a` | four findings of the reading of `b3e2845d9b` |

The fifth fault: with two or more splits the report counts the rows of an arm or a plan after pooling, and no single split holds that `few_rows` finding. `contrast()`, `ratio()` and the restricted means, computed in each split, lost it. They now read it from the reported means. No figure moves.

Two checks asked for before the merge. A restored ratio keeps the counts of both means in either order. A longitudinal fit always reports its means, so finding 2 has no route there.

The reading of `b3e2845d9b` found 0 blockers, 2 majors and 2 minors. All are repaired in `b00451381a`.

- Major: any finding read after pooling passed to the contrast, so a `few_events` of one split in three went past the half rule. Only row counts pass now.
- Major, older: a withheld point-treatment mean got no arm count, so its contrasts had none either.
- Minor, older: a restored difference could show one count twice, by the order of its inputs.
- Minor: the longitudinal test accepted a wrong count.

No figure changed: 1,068 records are equal to the byte with the commit before.

Near tests at `b00451381a`: 5,186 passed, 2 failed on absent study files. Static tests: 12,549 passed, 15 failed on absent files of a lean checkout.

One thing is left as it is. A contrast that names a mean and gives it slope zero still inherits the findings of that mean.

## The last join, read at `380891defd`

**0 blockers · 4 majors · 3 minors**

I would hold the pull request for the four incorrect caution paths. I found no regression in the numerical estimates against PR 1423.

| Severity | Finding |
|---|---|
| Major 1 | A derived contrast involving the natural course can report hidden variance solely because of the missing-outcome allowance. |
| Major 2 | Requesting contrasts without their component means changes which cautions they carry. |
| Major 3 | A single split can produce a hidden-variance caution even when the pooled multiplier is below its threshold. |
| Major 4 | A restored ratio or odds ratio can lose findings and assumptions from its reported inputs. |
| Minor 1 | Two levels with the same observed outcome can be printed as one finding despite different counts. |
| Minor 2 | The evidence page miscounts overlapping cautions and overstates what the committed rows establish. |
| Minor 3 | The study integrity test accepts an incorrect total sample count. |

Some defects already existed at `476e41faca`. I have distinguished those from regressions in the join below.

I used the three requested worktrees, the pinned plans, Python 3.13.5 and the locked development environment. I checked that each run imported its own worktree’s `src/cleverly/__init__.py`. I inspected the three remerge diffs and the two subsequent commits. The remerge diff for `fc2ec769d6` was empty.

### 1. Interval annotation and missing outcomes

**The new order is correct for the ordinary reported levels.** It removes cautions that were calculated using the standard error before the missing-outcome allowance. It also leaves two important exceptions, Majors 1 and 3, and exposes the unreported-parent discrepancy in Major 2.

The relevant lines are `influence.py:3198–3217,3306,3368,7328`.

I extended the seed-4 example in `test_cautions.py:2256` to `ey0`, `ey1`, `ey_obs`, `ate`, `rr`, `or`, `par` and `paf`, with one and three repetitions of five folds. I included rare outcomes, 100 and eight clusters, weights, overlap and missing outcomes.

| Comparison against `5fa1994133` | Result |
|---|---:|
| Point, SE, limits and availability | 128/128 equal |
| Saved and reloaded estimates, each repetition setting | 8/8 equal |
| Cached retarget | 8/8 equal |
| Additional derived contrasts, bootstrap, split and withheld checks | 37/37 numerical comparisons equal |

The bootstrap comparison included the four draws, standard errors and limits. I also compared the findings against `476e41faca`.

The differences in the main matrix were 56 losses of `limits_bind` on arm 1 and 20 losses of `few_events` at `hidden variance` for PAR/PAF. There were no new code/location pairs in that matrix.

Both losses have a reason.

- For `ey1`, the estimate was `0.03451941846`. The SE increased from `0.01129996496` to `0.11375899184` with the allowance. The relevant bias/SE reading fell from `1.161984` to `0.115423`, below `0.65`. The `poor_overlap` reading of `11.69373` survived.
- The PAR/PAF additions were missing-outcome allowances. They do not establish sparse policy outcomes.
- In the rare-outcome case, the count of three events and the overlap reading of `33.33756` both survived.
- A withheld diagnostic had zero added variance. Its measurable findings were retained in the exported object and suppressed in the printed summary.

The PR’s generic experimental classification for configurations outside its coverage does not have a one-for-one replacement. I found the underlying measurable warnings retained in the ordinary comparison cases.

**Major 3 — pooled hidden variance.** `influence.py:7328` uses `any(part._policy_added ...)`. This bypasses the pooled decision already represented by `_inherited_flag`.

A short reproduction uses the helpers in `test_hidden_flag.py`.

```python
low = _two(1.2175)
high = _two(1.347)
item = _median(low, high, low)
```

The pooled variance and base variance are both `0.0013650722420273`. The median multiplier is `1.2175`, below `1.3`. `_inherited_flag` is empty. Nevertheless, HEAD reports `few_events` at `hidden variance` and says “Variance for unseen outcomes was added.”

This behavior predates the join through `_split_added`. The replacement retained the same problem.

For the ordinary binding-limits finding, I separately forced one crossing by removing the allowance in one draw. One of two retained the finding and one of three dropped it. That aggregation worked.

I followed X413 §2a and `user-guide/inference.md:378–381` for the correction. Several decisions use the median multiplier, other split findings use the half rule. The patch changes the existing low/high test expectation because its median is `1.28225`. It leaves the numerical variance calculation untouched.

### 2. Ratio and attributable joins

Ordinary ratios passed the independent input checks. Findings were inherited in numerator-then-denominator order, repeated code/location findings occupied one position, and the more severe reading won. For example, readings 7 and 4 yielded one reading of 4 in the first position. Duplicate assumptions appeared once. An unrelated tagged estimate did not contribute.

Native PAR and PAF read the reference and observed means in the arm-specific tests. I found three exceptions affecting these paths or their inputs.

**Major 1 — natural-course derived contrasts.** `results.py:1298` constructs `_PolicyInterval` without identifying the missing-outcome addition. `_hidden.py:1016–1020` selects `observed_variance` when exactly one input has a response. Native `attributable` already distinguishes this case at `results.py:1219,1257`.

Using the extended missing-outcome example,

```python
derived = fit.contrast(
    lambda x: x[0] - x[1],
    ["ey_obs", "ey0"],
    gradient=lambda x: np.array([1., -1.]),
)
native = fit["par"]
```

Both have point `−0.00760465536`, SE `0.04540165176` and addition `0.002045633117`. Only the derived result invents a `few_events` finding with count zero at `hidden variance`.

I reproduced this for ratios and odds ratios in both directions, too. The repeated-fit path at `results.py:2327` independently mistakes a dropped missing-outcome addition for a dropped policy supplement.

The patch reduced 18 such false findings to zero without changing the figures. It preserves the internal dropped-supplement reason.

For clustered generic contrasts, the documented exclusion of the grouped adjustment matters. The generic SE was `0.004028754` against native `0.045395104` in the example. Each matched its own PR counterpart. I have not treated that existing distinction as a join regression.

**Major 2 — unreported inputs.** `tmle.py:14955–14969` uses a raw curve for an unreported parent. The unreported natural course also begins with SE zero.

Requesting just `("ate", "rr", "or", "par", "paf")` instead of also requesting their means changes the following readings on the same data.

| Reading | Means requested | Contrasts alone |
|---|---:|---:|
| ATE/RR/OR `limits_bind`, one repetition | absent | 1.93298 |
| ATE/RR/OR `limits_bind`, three repetitions | absent | 5.91528 |
| Overlap, one repetition | 11.69373 | 19.45273 |
| PAR/PAF observed limits, one repetition | 1.06085 | not checked |
| PAR/PAF observed limits, three repetitions | 3.29733 | not checked |

The ATE remains `−0.01908753282`, SE `0.11396259867`.

The patch computes the unreported parent readings on the same variance mechanism as the reported means. All ten paired configurations agreed after the change.

**Major 4 — restored ratios.** `results.py:2990–3014` recurses through `_before_level`. Those private estimates precede the findings attached to the reported means.

The reproduction in the patch uses `test_level_mean.data`, seed 43, 100 observations, a known rule `W > 0.7` and static zero.

Both RR and OR retain the control `few_rows` reading `56.196863` and lose the rule reading `45.115146`. Tagged assumptions were also lost on the point and longitudinal paths I checked. The correction inherits the annotations of both reported inputs before incorporating the candidate’s findings.

I did observe fit-wide floor diagnostics on estimates other than the arm that triggered them. They were present before the join and are separate from the part-inheritance logic tested here.

### 3. Restored means and withheld coefficients

**X387 succeeds on the eligible routes checked.** At `tmle.py:12790–12805,12884–12942`, restoration precedes the reading of findings.

The `test_level_mean.example` fixture gave `few_events=0`, `level_outcome=(0, 7)` and, with the outcome reversed, `(1, 7)`. The point example was `0.416089113`, SE `0.024880195`.

I checked in-sample and five-fold fits. Three repetitions in the constant-arm case were deliberately ineligible for restoration and retained `constant_arm_cell_plugin`. The 52 route comparisons matched the PR to nine decimal places.

**X401 is correct for the withholding reason itself.** With `test_msm_event_visits.fit(sample(6), ...)`, SDR and IPSI, tilted fits, one or five folds and three repetitions, the intercept was shown and the coefficient withheld with `constant_node_plugin`. The event veto did not itself produce a finding. I checked the `event_free_visits` export.

The stronger statement that every withheld coefficient has an empty findings tuple is false. For `sample(6, n=80, rare=0, share=.2)`, five folds and three repetitions, SDR retains an independently measured `few_rows` reading of `14.851727` on the withheld coefficient. Its summary has no dagger, consistent with `reading-output.md:320–321`. I would preserve that distinction.

### 4. Advice and level text

The recorded-outcome advice at `_cautions.py:369,441,657` correctly distinguishes the chance of having an outcome recorded from the treatment chance. I checked both first- and later-line readings and their combined presentation.

“Counted for” is accurate for an individual single-outcome level.

**Minor 1 — grouping loses a count.** `_cautions.py:670` groups these findings by the binary outcome alone. Two known rules with `W > .98` and `W > .99` on the longitudinal example produced outcome zero with counts seven and three. The combined presentation retained only the wider rule’s seven.

The patch includes location and level outcome in the grouping key.

### 5. Tests and deliberate breakage

The allowance test is meaningful. I moved `_annotate_interval()` ahead of the missing-outcome addition. `test_cautions.py:2304` failed as intended. The observed codes included `few_rows`, `limits_bind` and `poor_overlap` where `limits_bind` was forbidden.

The test does leave gaps in HEAD. It requests the component means, omits OR, and does not exercise the derived natural-course contrasts. The patch extends it.

The five corrected test areas gave 17 passing selected cases, including parameterizations.

| Test area | Assessment |
|---|---|
| `test_hidden_flag.py:206` | Checks both public sentences. Meaningful, although the separate pooled expectation needs the correction in Major 3. |
| `e2e/test_ltmle.py:552` | Explicit band schema remains useful. The base-column comparison derives from the same `to_dict` output, so that part is not independent. This was already true. |
| `test_constant_target_in_fold.py:325,350` | Still requires typed rejection. The prose match is less specific for an unreported ATE. |
| `test_method_engine_options.py:585` | Still checks the rejection rather than merely accepting completion. |
| `test_clustered_site_composition_design.py:151` | Removing `pytest.warns(Warning)` does remove a check. The retired `OutcomeTailWarning` explains the change. Independent numerical checks remain. |

The tests on untouched HEAD passed in batches of 247 and 110. The final patched six-file regression run passed **294 tests**. Ruff and mypy passed on the changed source. I repeated the numerical matrix and the 37 additional comparisons after patching.

### 6. `caution_counts`

I reconstructed the gates and evidence independently from the committed rows, sorting each law and estimate by sample number, excluding unavailable intervals from coverage, and taking the first 2,000 silent intervals where available. I counted firing over the full corresponding records and recomputed the stopping and control conditions.

| Quantity | Independent result |
|---|---:|
| Rows | 596,036 |
| Samples | 198,696 |
| Laws | 37 |
| Shown intervals | 579,582 |
| Refused fits | 26, all `level` |
| Verdict records agreeing | 111/111 |
| Gated laws passing | 36/36 |
| Always-off controls failing | 9/9 |
| Always-on sound controls failing | 45/45 |

The exact binomial lower bounds at 1,765 and 1,766 hits were `0.86998833` and `0.87050961`. The short-cell miss criterion was also reproduced.

**Minor 2 — evidence-page claims.**

| Claim | Recomputed result |
|---|---|
| 21 thin laws | 43 affected cells. Firing `0.144568–1`, coverage `0.3669–0.9984`. |
| Thin silent coverage outside G1 | Minimum `0.951429` where available. Eleven affected cells have no silent interval. |
| 15 sound laws, 45 cells | Maximum `21/2021 = 1.0391%`. The strict “at most 1%” claim is false. |
| Sound silent coverage | `0.9375–0.9665`. The printed `0.938–0.966` uses rounding at the ties. |
| G1 | `499/562 = 0.888` and `503/562 = 0.895` at the printed precision. |
| G1 other cautions | 551 limits only, 4 few-rows only, 7 both. Accordingly **558 limits and 11 few-rows**, not four few-rows in total. |
| F16 | `18/2000 = 0.009` and `141/2000 = 0.0705`. No fires. The control has `1910/2000` hits. |
| No caution outside F16 | `214055/224759 = 0.952376`, agreeing with `0.952`. |

The first hundred samples per law give 11,100 estimate records, including 183 null coverage records. The 52 relevant `rule` means have `poor_overlap` in the archive. The rows cannot establish the later refit’s same-flag claim, the coverage of the newly shown intervals, or the cause of the 26 refusals. I restricted the proposed evidence text to claims supported directly by these rows.

**Minor 3 — integrity test.** I changed an individual parquet row, including a trial with a refreshed recorded digest, a verdict, hits/misses, a no-caution hit count and a law sample count. The original test rejected those changes. It accepted `run.json.samples_total` decreased by one. The additional assertion in the patch rejects it.

I made no registered draw and did not rerun the study.

### Limits of the review

I did not run the entire repository suite or exhaust every estimator/configuration combination. One extreme IPSI trial with `n=120` and `share=.1` encountered an empty training fold before it could exercise the intended route. I did not count that as a join finding. I also did not independently reproduce the later 11,100-reading refit described on the evidence page.

The workspace was read-only, so I used a temporary in-memory working directory. An attempted archive verification exhausted temporary space while materializing excluded blobs. I removed that incomplete materialization and verified the seven patched files directly against `380891defd`. The final patch passed `git apply --check` on clean HEAD and reproduced the tested files byte for byte.

## The long texts

### Review against 35cd5d74f6

Point 1 needed a repair. Weighted ATT and ATC with strata gave shares of 2.8%, 5.5% and 5.3%. The single grouped percentage now names the estimate behind the largest standardized shift unless all rows share that finding. Reversing the names on a tilt no longer assigns its shared finding to the first name. Individual exports retain each share. “All intervals” requires multiple shown intervals and matching owners. No existing assertion changed. The recorded-outcome wording and tilt name list are already in the base.

### X438 findings

| Place and new text | Caution and reason |
|---|---|
| inference.md 436, signed difference and squared variance scale | Existing few_events for restored constant levels. Units and sign add none. |
| Same page, unequal weights, undeclared scale, disagreement on variance or leverage, prior refusal | None. These determine eligibility. Withheld intervals give their reason. |
| Same page, direct and later transforms agree | None from timing. The same input findings apply. |
| results-assessment.md 46, 2 to 5 days lost becomes −5 to −2 survival | None for reversal. Retain the original findings. |
| survival.md 227, changing weights may change or remove limits | None for changing the estimand. Recheck the resulting difference. |
| inference/results.py | No new public message, warning, label, reason or status. |

Across 45 signed or transformed contrasts, surfaces.py attached four caution kinds and an assumption to fitted risks and both private draws where present. Shown results carried them through summaries, forest notes, dictionaries, frames and save/load. Ordinary bands inherited them. Restored and withheld pairs were excluded. Native fits in native.py separately produced few events, estimated weights, separation and learned-rule findings. All four survived asinh.

A direct median with two withheld splits keeps assumptions but has no shown split from which to aggregate a caution. Transforming an annotated estimate retains its records. The reviewed split rule stands. Withheld intervals print the refusal only.

_cautions.py 741 identifies the share owner. inference/influence.py 3113 preserves source constant-level records on withholding, six on the hazard difference. inference/_summaries.py 181, estimators/_point_summary.py 636 and plotting/_diagnostics.py 1364 suppress interval advice for a withheld estimate’s diagnostic bootstrap. No threshold or calculation changed.

### Coverage and comparisons

The original 90 minutes and 37 more minutes of reader execution covered 514 complete modules of 526 outstanding. Torch was absent. Three stopped partway and eight never started. The three exclusions held and no notebook ran. See evidence/main-join/follow/combined.txt. Of 38,414 completed cases, 35,139 passed, 915 skipped and 2,360 failed or errored.

Partial modules were continuous_survival_early_interval_design, method_evidence and separable_effects_law. Unstarted modules were capability_row_sweep, continuous_survival_memory, documentation_runtime, interval_audit, observed_law_natural_course, riesz_memory_guard, snmm_cell_floor_design and summary_contract.

Missing study data accounted for 2,322 cases, including 2,208 in method_evidence. File names below omit tests/unit/test_ and .py.

- asymmetric_audit, band_scale, clustered_site_composition_design, composite_high_arm_reading, ctmle_oat_per_arm_strata_missing_study_design, cumulative_bound_omission_design
- evidence_framework, failure_accounting, family_regen, few_cluster_fold_variance_design, few_cluster_point_estimands_design, few_cluster_point_estimands_record, g14_width, hazard_msm_study_design
- heavy_ratio_probes, learned_rule_in_sample_harness, learner_assessment_dose_design, learner_assessment_reassignment_run, ltmle_bootstrap, method_evidence, msm_cumulative_bound_design
- outcome_floor_targeting_design, parametric_gformula_design, projection_thin_cells_design, property_failures, replicate_thin_projections_design, replicate_weight_design, rm18_learner_weight_se_diagnostic
- score_assessment_tmle, separable_effects_design, snmm_clustered_thin_design, snmm_few_rows_design, thin_node_supplement_design, underflow_rerun, working_model_few_events_design, x26_red_cells_reading, x399_design

The first 53 comparisons gave 46 failures and 7 errors on a6093fe6aa. MAIN b325bfca had 33 passes, 13 failures and 7 errors. Twenty common failures came from missing study files. Of the remaining 33, two coefficient_bound stand-ins lack has_tilt and clustered_site_composition_design expects a warning the fit no longer emits. The other 30 are listed with one additional legacy check by ID in evidence/main-join/follow/old-ids.txt.

The 40-minute extension included comparison time. Both comparison processes timed out after 154 seconds. refute_checkpoint failed on both parents because its subprocess replaces PYTHONPATH and the library is not installed. two_phase failed on BASE too. Its default learner changes the last digits of an effective-row count between fills and the test compares serialized text. MAIN did not finish that case. Two method_evidence summaries lack declared few_cluster_reference cells for longitudinal designs and longitudinal MSM. Neither parent reached those two cases or the additional legacy check. I left all inherited and unresolved tests unchanged.

On 36cc96030 the focused pytest run passed 352 cases in 148.91s. CLEVERLY_TEST_TIER=static pytest -q tests/unit gave 2 failed, 12507 passed, 1 skipped in 336.97s. Both test_red_cell_ledger failures lack continuous_time_longitudinal/longitudinal-rows.csv.gz. Ruff check passed, ruff format --check . found 4177 formatted files and mypy src found no issues in 416 files.
