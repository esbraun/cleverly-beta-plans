# X327 plan review 1

**Verdict: amend, then implement.** The correction and the deciding df are right. The silent-row rule, the study's silent gates and controls, and three code routes need changes first.

- Plan: rev 1. I was given plans main `5863c558`; the clone's head is `eff46397`, the commit that adds the plan. I read the files at that head.
- Code: cleverly-tmle `36e56a91`, read only.
- Counts: **2 blockers, 5 majors, 7 minors, 1 nit.**
- My scripts ran from scratch with the plan's `evidence/` folder on the path. The inputs are described with each result so that they can be rebuilt.

## Verified claims

| claim | verdict |
| --- | --- |
| Ω_i is the covariance of the fitted residual (2.2) | **right.** On random weighted designs with 2 and 3 nodes and correlated Σ, it matches the brute-force covariance to 5e-15 |
| the new root gives the exact variance, for several nodes and for clusters | **right for blips.** The corrected sum equals the truth to 2e-15 on rows (2 and 3 nodes) and 8e-15 on 4-row clusters. The score-space form gives 1.3e-15 |
| the root is stable when the node residuals almost coincide | **right in the cases tried.** At a correlation of about .9998 and no weights, new over today is .996 to 1.008. With weights of log SD 1 it is .969 to 1.074 |
| levels and regimen contrasts are covered by the correction | **partly.** Their own term is not corrected (minor 9). `deciding_df` does count it (`structural.py:962-984`) |
| `_unit_roots` accepts a non-symmetric pull | right (`_projection_leverage.py:1095`) |
| today's root is `(I − H)^(-1/2)`, an equal-weight case | right (`_structural_leverage.py:213`; the docs call it "partial") |
| "every residual there is 0" in a silent cell (2.4) | **not in general.** The residual subtracts the cross-fitted outcome mean. With risk that depends on W, the thin rows had a residual SD of .17 against .36 overall. Withholding is still the right answer |
| "the model mean is linear in [φ, coding ⊗ φ]" | **not as stated.** An SNMM leaves the outcome mean given history free. The design is a proxy for the blip directions |
| "only outcomes with ties can trigger it", "it cannot miss a cell" | **wrong** (blocker 1, minor 8) |
| silent fits have coverage near 0, kept fits about .997 | right. My draws: all fits .829 (12 rows) and .919 to .921 (40 rows); kept fits .994 to .998 |
| repeats read the smallest d, and one withheld split withholds | right (`influence.py:5146`, `5494-5497`) |
| a support kind of `wald` with `reference_df=None` | right (`_support.py:4446`) |
| the band is refused only when it asks for the normal | **wrong for this estimator** (major 4) |
| the call sites of 2.7 | complete. `replicate.py:833` asks whether any row is nonzero, which a relative rule does not change |
| dropping rounding rows can only narrow an interval | right: the df is `2K / (1 − K/m)`, and m falls |
| pass probabilities in 5.1 | right. I recomputed every entry to .001 |
| budget of about 19 CPU-hours | right: about 380,000 attempts at .17 s |
| linear remainder not affected | right. No regression on an estimated index is added |
| cited lines | they open on the named code. `with_precedent_status` is called just above `structural.py:2136`, and `constant_cells` starts above `_projection_leverage.py:1454` |

## Blockers

### 1. The silent-row rule misses exact fits and flags fits that are not exact

`constant_cells` was built for a model of cell means that may have a log or logit link. The SNMM equations are linear. This breaks the borrowed test in two directions. I fitted n = 2,000 with 12 rare treated rows and the node-2 features A1, L2 and A1 × L2, where L2 is continuous.

| outcome in the 12 rows | residual SD, thin rows and all | plan's share, `blip[A2:1:A1]` | should be |
| --- | --- | --- | --- |
| zero-inflated cost, all 0 | .020, .789 | **0: shown, SE .081** | withheld |
| binary, all 0 | .029, .460 | .927 | withheld |
| binary, 1 when L2 > 0 (separated, not constant) | .311, .462 | **.927: withheld** | shown |

- *Missed.* With a continuous feature each row is its own cell. When the outcome has more than two values, `_silent_directions` skips `_separated` and flags only cells of leverage 1 (`_projection_leverage.py:1506-1515`). So the 12 zeros pass, and the row's main defect ships for costs, counts and scores with many ties.
- *Over-withheld.* Separation means no finite logit solution. A linear fit does not pass through separated points, so their residuals carry variance. With few rows and a continuous feature, separation is common by chance.

**Remediation.** Test the linear fit itself. Fit weighted least squares of Y on [φ, coding ⊗ φ]. A row is silent when its residual there is 0 (I used 1e-8 of the range of Y) and it reads a direction that only such rows set (`_null_space`). In a trial this flagged the 12 rows in both all-0 cases and none in the separated case. It gave the same flags as the plan's rule on all 112 node designs from the plan's `silent` laws, 19 of them with a flag. Add all three rows of the table as tests, plus an outcome with values 0, 1 and 2 and additive features. Correct the bullet "Only outcomes with ties can trigger it".

### 2. The silent cells' gates pass for the wrong reason

The only gate on `silent0`, `silent1` and `silent40` is a 99% lower limit of at least .94 on the *shown* intervals. Kept coverage is .994 to .998, because the remaining fits are the ones far from the truth. A rule that withholds far too much passes as well. Nothing gates what was withheld, and the size of the shown set is not declared.

**Remediation.** The simulation knows the outcomes in the rare cell, so gate the decision itself:

- every returned fit whose rare cell has one outcome value is withheld for the two thin targets;
- every fit whose rare cell has both values is shown for them;
- report the withheld share, and declare the number of shown intervals.

Add one `silent` cell with a continuous blip feature and a zero-inflated outcome, so that the study sees blocker 1.

## Majors

### 3. `contrast()` cannot show a combination of withheld inputs

Section 4 tests that a contrast whose silent loadings cancel is shown. The code in section 3 cannot do it. `smooth_contrast` takes the inputs' status first. `_status_before_deciding` (`results.py:931`) lifts `few_deciding_units_plugin` only when every input has a `deciding` record, and SNMM estimates have none. Then `reference_of` is read only if that status supplies inference (`results.py:1091`).

Check: I set the modifier's status to withheld and passed a `reference_of` that returns "shown". The contrast came back as `few_deciding_units_plugin`.

**Remediation.** Name the change in `results.py`: with `reference_of`, start from each input's `design_status`. Set `design_status` where `_estimates` withholds. `DerivedReference` must also return the label, because a derived estimate can be thin when no input is. State the effect on clustered fits, which share this path, and test it there.

### 4. `band_reference="t"` loses its band

Section 2a says the band is left out when "the band asks for the normal", and cites `influence.py:1498`. That line is `bars_default_band`. The SNMM's `_bands` calls `has_t_reference` instead (`structural.py:3199`), which is true for any `deciding_df` (`influence.py:1473`). So a thin unclustered fit with `band_reference="t"` loses the band it has today. The docs recommend that option for this case (`structural-dynamic-effects.md:274`).

**Remediation.** Add `_bands` to section 3 and use `bars_default_band(chosen, self.band_reference)`. The t band already caps at `deciding_df` (`multiplier.py:1339`). Test a normal band (absent) and a t band (present, capped), for one split and for repeats.

### 5. The "no correction" control fails under the new reference

The plan does not say which reference this control reads, and `evidence/` does not measure it. The sibling's helper keeps `deciding_df` (`snmm_near_floor.py:492-513` uses `dataclasses.replace`). The wider t then hides most of the missing correction. My draws, at about 3,000 and 2,500 returned fits, with a binomial standard error of about .004:

| law, target | uncorrected, today's df | uncorrected, new df |
| --- | --- | --- |
| `rare0`, first | .930 | .942 |
| `rare0`, modifier | .926 | .942 |
| `r04b`, first | .938 | .952 |
| `r04b`, modifier | .937 | .948 |

The control needs an upper limit below .95. At 30,000 fits it passes with probability .90 at a true .945, and it fails at .95.

**Remediation.** Declare the control as the first-order curve with the curve's own moment df and no `deciding_df`. Or gate the SE ratio of the first-order curve, which no reference can hide. Compute its power from the pilot for all six targets.

### 6. The judgement on `snmm-near-floor` does not follow the rerun rule

"The new study gates its thin claims" is not a reason in `method-benchmarking.md`. The plan itself says the shift (+.01) is comparable to the margins (.010 to .022), which is one of the rule's reasons to rerun. The rule's test is the projected verdict. I added my paired shifts, and those of `run4.py` for `rare1`, to the committed values in `gates.csv`:

- *Coverage gates pass.* The projected 99% intervals run from .951 to .962 at the most, inside [.94, .97].
- *Mutation gates fail.* The four I projected (`rare0`, `r04b`) become .943 to .950. Their intervals lie inside [.94, .97], and the gate needs them outside it.

So the result that supports the label is safe, but the study's declared reading is not.

**Remediation.** Put this projection in 5.2. Then either rerun the three rare laws with the control of major 5, or argue in the `recorded-before` row that a control which reads the new df does not make the positive verdicts false. The second is acceptable to me, because the new study repeats those laws with a control that works. The implementation review must confirm it. Say in the page's note which study supports today's thin intervals.

### 7. The 1e-12 threshold does not meet the row's acceptance

The rounding error grows with the conditioning of the features, not only with the largest term. I fitted n = 2,000 with the node-2 features M (binary), X and M × X. The intercept's curve is 0 by algebra on M = 1.

| X | largest such row over the top | still counted at 1e-12 |
| --- | --- | --- |
| mean 0, SD 1 | 6e-17 | 0 of 972 |
| mean 60, SD 10 | 8e-15 | 0 of 956 |
| mean 2,020, SD 1 (a calendar year) | 2.5e-10 | 934 of 1,039 |
| mean 2,020, SD 5 | 5e-11 | 694 of 1,033 |

In the third case four row orders inside `GLM.fit` give 116.54, 116.66, 116.52 and 117.34 df with the new threshold. The effect on an interval is small, but the acceptance criterion says the df do not move. Raising the threshold is not the fix.

**Remediation.** Keep 1e-12 as the general helper, which is safe at every named site. In `_solve`, remove the rounding where it arises: solve in a centred or orthonormal basis of the features and map back, or set a row to 0 when its terms cancel to rounding relative to the sum of their absolute values. Add the calendar-year case to the permutation test.

## Minors

8. **Earlier nodes.** "It cannot miss a cell" is false. If A2 = 1 always gives Y = 1 and A2 = 0 always gives Y = 0 among A1 = 1, then Y varies in the node-1 cell while the blipped-down outcome is constant. The node-2 flags catch most such fits through the loading of the first blip. Correct the sentence and add this case as a test.
9. **Levels.** The own term of `ey_reference` and `ey_regimen` also reads the fitted blips and stays uncorrected. The docs say so today. Limit "exact" to the blips and to contrasts with no own term, and keep that docs row.
10. **Silent share.** The formula leaves out the covariance between nodes, and node residuals can correlate at .999. On one fit the first blip's share is .9405 by the formula and .9692 with the covariance. Use the drop in working variance when the silent residuals are set to 0, or say why the diagonal is enough at 1%.
11. **The label's floor for binary outcomes is not gated.** `binary0` and `binary1` have d of 34 to 39, but the label stops at 24. Use about 22 rare rows instead of 30. I measured .9465 and .9453 there (d of 23.7 and 26.2, 4,000 fits), so 60,000 fits still suffice.
12. **Model check.** The binary cell with 7 contrasts rejects .068 and .063, or .064 over 3,500 draws, about 4 standard errors above .05. The acceptance criterion says the check holds its level. State that this cell exceeds it by about .014, and find which side causes it (for example with the oracle covariance) before the docs explain it.
13. **Tests to update.** The definition test of `test_structural_leverage.py` (`test_the_corrected_curve_is_the_inverse_root...`) pins `(I − M)^(-1/2)` for rows and clusters on three nodes, so it must be replaced and not only re-pinned. `test_a_zero_score_stays_an_exact_zero...` asserts exact zeros on clusters, which a dense P × P root may not keep.
14. **Docs.** `structural-dynamic-effects.md` lines 230 to 276 hold the derivation, the "several nodes" and "unequal weights" rows and the 0.90, 0.91 and 0.93 probe of a binary outcome. All become wrong. The `G42.weighted` limit that quotes .940 and .941 also describes the old interval.

## Nit

15. `few_deciding_units_plugin` already names the structural nested mean model in its reason. Only the case of silent rows needs new text.

## Checks with no finding

Scope and refusals, sources (the plan says which it did not re-read), nuisances (GLM only, no learner tracked), the plot and assessment answers other than the band, and the early-challenge section apart from the band route and the inputs in blocker 1.

## Open questions of section 9

| question | answer |
| --- | --- |
| Rerun `snmm-near-floor`? | Not necessarily. A new study is acceptable once 5.2 holds the projection of major 6 and the reading of the mutation gates is settled. |
| Keep today's reference for unweighted continuous fits? | No. Agree with the plan. The new rule covers .956 to .964 in my draws, against .946 to .956 today, and one rule for rows and clusters is worth that. |
| Add a support row for binary outcomes? | No. Agree. But move the binary cells to the label's floor (minor 11). |

## Remediation (plan rev 2)

| # | answer |
| --- | --- |
| 1 | Fixed with a different rule. The exact-fit rule fails on the additive input this finding asks to test: the residual SD of the 12 constant rows is .016 against .821, not 0, and the interval would be shown. Rev 2 flags a row that reads a direction which only rows of its own outcome value read (2.4, `evidence/silent3.py`). It gets all inputs of the finding right and gives the flags of rev 1 on the same 112 designs. |
| 2 | Fixed. The decision itself is gated against the known rare cell, the number of shown intervals has a floor, and `silent_continuous` is added (5.1). |
| 3 | Fixed in section 3 (`results.py`), with the effect on clusters named and tested. |
| 4 | Fixed: `_bands` reads `bars_default_band`. Tests for both bands. |
| 5 | Fixed: the control reads its own moment df and no `deciding_df`. |
| 6 | Fixed: the projection is in 5.2. The committed study's mutation helper would carry the new df along, so it clears that field and keeps the control it declared. Every declared reading then passes in projection. |
| 7 | Fixed: `_solve` works in an orthonormal basis of each node and clears entries whose terms cancel (2.7, `evidence/round2.py`). Four row orders give 121.0675. |
| 8 | Fixed: named as a miss, with a test that pins it. |
| 9 | Fixed in 2.2. |
| 10 | Fixed: the share is the drop in working variance, covariance included. |
| 11 | Fixed: 22 rare rows. |
| 12 | Answered in 2.5 with `evidence/oracle.py`: the covariance side causes it, and the docs state the size. |
| 13 | Fixed in section 4. |
| 14 | Fixed in section 7. |
| 15 | Fixed in section 3. |
