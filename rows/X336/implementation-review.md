# X336 implementation review

**Verdict: merge after fixes.** The variance rule, the degrees of freedom, the joint law and the score's bound are right. One ordinary fit now raises, one public call raises, one stated bound does not hold for a declared bounded outcome, and several rules of the plan have no test that fails without them.

Reviewed: `git diff 36006ebb...ad5d5bb2` against plan rev 5. 1 blocker, 3 majors, 4 minors, 1 nit. The study of section 5 is not written yet and is not counted.

## Verified, no finding

- **Theory, by an independent brute force.** I built the map from every true error to the shipped curve column by column, and formed A, V_A, E1 and the moments from explicit unit by replicate matrices. JKn (4 units a stratum), BRR and a realized bootstrap, `mse` both ways, unequal weights and unit sizes, unequal `rscales`, two fold blocks, a piece that solves nothing: C E1 C' = V_A to 3e-15, and the degrees of freedom agree to 4 decimals in all 24 cases. With a level held by one unit the other directions stay exact (at most 1e-6) and the level reads an unseen share of .93 to .99.
- **All routes against the clustered fit.** Under JK1 the standard error equals the clustered one to 1e-4 on the projection, `TMLE(msm=)`, `DRTMLE`, `LTMLE`, hazard, SDR, IPSI and the blip, and in sample under `strata=`, for the marginal and each stratum. Continuous-dose `msm=` runs, with an SE within 4% of the clustered fit. Point estimates are identical.
- **Nothing else moved.** Clustered fits on the eight routes are bit-identical to main (value, SE, reference, status), with a level in eight units and in one. Calibration rows equal main's to 1e-14. A cluster jackknife changes only its reference and status.
- **The score's bound B.** On real fits with both scales, weights, missing outcomes, three arms, cross-fitting on and off, and empty, constant and all-missing cells, no move within the shipped room exceeds B, and the largest reaches 98% to 100% of it. Risk loadings, plug-in and point values match the risk computed directly. Finding 3 is about the room, not the formula.
- A declared `degf=5` caps every coefficient, contrast, curve point and Hotelling's reference. Results and score assessments pickle and load with the same intervals.
- **Cost.** 100,000 rows, 1,000 units, 500 bootstrap columns: a projection takes 1.7 s (main 1.1), `LTMLE(msm=)` with three nodes and eight regimens 5.9 s (main 5.4), with no higher peak memory. Finding 6 has the exceptions.
- Ruff passes. The three new test modules pass (138), as do `test_replicate_weights`, `test_conditional_contrast`, `test_arm_leverage` and `test_score_assessment_tmle` (390). `tests.docs_impact` passes.
- Not run: the 900-row replay and the paired probes that the PR body cites, the `verification` gate table, mypy, `nox -s docs`, and Python 3.11 and 3.12.

## Findings

### 1. Blocker: a repeated fit raises `ValueError` when a coefficient's count straddles 15

`src/cleverly/inference/replicate.py:890`. `with_linearized` passes the reference of the deciding units to `support_of`. `support_for` adds a reason when that is below `REPLICATE_DF_FLOOR` (15). The units' degrees of freedom differ from split to split, so with `repeats` above 1 one draw can carry the reason and another not. `median_estimates` (`influence.py:5477`) then refuses the fit:

> msm_regimen[v] carries different support records across repeats

Reproduced with the helpers of `test_replicate_projection_fits.py`:

- `longitudinal(LTMLE, tuple(range(12)), n_folds=2, repeats=3, random_state=s)`, and the same with 14 units: 1 of 2 seeds raises for each.
- A projection with `strata=`, 40 units, V in 12 of them, `repeats=3`: 2 of 6 samples raise. The draws read 15.3, 14.4 and 12.9, on a design with 39.

Main fits all of them. The other callers of `median_estimates` that read replicate estimates take the same path: the truncation replay (`longitudinal/estimator.py:15104`), `estimators/base.py:1698` and `sensitivity/positivity.py:1782`. The reason text is also wrong there, because the design has 39 degrees of freedom.

Fix: give `support_of` the design's own count, `None if reference is None else _reference(df)`. I tried it in a copy, and every case above fits. Add a repeated fit whose draws lie on both sides of 15.

### 2. Major: a curve point that the design cannot read raises `ZeroDivisionError`

`src/cleverly/inference/_projection_leverage.py:671`. When a combination lies wholly in a direction the form does not show, its matrix S is exactly 0 and the ratio of Python floats raises. `DecidingCombination` checks the unseen share first, but `ProjectionCurve._references` (`effect_curves.py:619`) always calls `deciding_dfs`.

Reproduce: JK1, `V` 1 in one unit, `UserBasis(lambda m: np.column_stack([1 - V, V]), terms=("z", "v"), columns=("V",), basis_kind="known")`, then `result.effect_curve().predict({"V": [0., 1.]}, interval=True)`. It raised in all 4 variants I tried. The clustered fit returns a withheld point. `references`, `std_error` and `band` read the same function. A basis with an intercept escapes only because rounding leaves about 1e-31, and then reports an arbitrary count of 35 to 38. The shared branch (line 692) has the same division in numpy, which gives `nan` and a warning.

Fix: in both branches of `ReplicateForm.dfs`, return 0 when the trace is 0 or below the unseen threshold. Test the cell-coded basis.

### 3. Major: for a continuous outcome with declared bounds, B is not a bound

`src/cleverly/effect_curves.py:2878` (`_limits`) and `_room`. The plan (section 2) and `docs/technical-reference/conditional-effects.md` say that r_a is the largest move within the outcome's range, and the standard deviation only "for an outcome without bounds". The code uses the standard deviation for every outcome that is not binary, and never reads `q_bounds`, which a cross-fitted continuous fit must declare.

Reproduce: a proportion with `q_bounds=(0, 1)`, 1,000 rows, a score of four values whose rarest has 5 rows, all treated. The risk row is shown with B at .20 of its SE. Moving that cell's untreated mean inside [0, 1] moves the row by 2.26 SE.

Fix, one of two: use the declared bounds as the range, or say in the docs, `outcome_room` and `_limits` that every outcome but a yes/no one uses the standard deviation, declared bounds or not. The first is stricter, and wide technical bounds would withhold more rows. The same page says that "an arm whose outcomes are all equal withholds every row". `constant_arm` checks that for a binary outcome only, so add the condition.

### 4. Major: rules of the plan that no test holds

I ran 29 mutations against the three new modules and `test_score_assessment_tmle.py`. 13 were caught and 16 survived. These 14 matter:

| mutation | place | what is missing |
| --- | --- | --- |
| leave a piece that solves nothing out of the form | `_projection_leverage.py`, `record_free` | continuous-dose `msm=` under replicates. Plan section 4 lists the route under T4, and `ROUTES` has none |
| leave that piece's curve out of C | `correct` | the same |
| cut the rank in the raw basis | `ReplicateForm.__init__` | T3's outcome and score times 1e4, whose named mutation this is |
| drop the design's degrees of freedom from the cap | `influence.py`, `replicate_reference` | a small declared `degf=`. "Never more than the design has" is untested |
| read the band at the design's count | `effect_curves.py`, `band` | T7 passes with either critical value. Compare with the value at the thin count |
| the plug-in terms of two scores as uncorrelated | `_corrected_scores` | T10's "two separate plug-in pieces" |
| drop the stored linearized variance of a refit | `replicate.py`, `_linearized` | section 3 line 10 and section 6: the refit record and the learner assessment |
| `LTMLE(msm=)` refit reads the corrected curve | `longitudinal/estimator.py:10612` | T6 runs the refit on the point fit only |
| rows with a missing outcome inform a cell | `effect_curves.py`, `informs` | a cell whose outcomes are all missing |
| ignore the weights in the unbounded room | `_room` | a weighted continuous outcome |
| no lower limit of 0 on the log-ratio scale | `_limits` | a continuous outcome on that scale |
| read a combination's unseen share as 0 | `unestimable_shares` | a direction only the design misses, such as a level whose units every replicate deletes together |
| take `_NO_DESIGN_VARIANCE` without the largest A_gg | `dfs` | a strong finite-population correction |
| centre over replicates with a zero `rscale` | `factor` | `mse=False` with a zero `rscale` |

The other two matter less: the offset in the point fit's centring warning (`replicate.py:570`, "both places" of trap 3), and the PSU floor of the blip. The present code is right wherever I checked these by hand (the brute force, `degf=5`, all-missing cells, continuous dose). This is a gap in evidence and not a known defect.

Fix: one test or parameter for each row.

### 5. Minor: the status text does not describe the new rule

`src/cleverly/_inference_status.py:1515`. Users see this text on each withheld estimate, and the diff does not change it. It says the count is "read from each unit's share of the working variance (`deciding_clusters_df`)", which is false under replicate weights. It says an estimate is withheld when it "reads" an empty cell, which is false for a risk row under the .25 limit. It does not name units that no replicate deletes. Fix: one clause for each.

### 6. Minor: curves are slow on designs with many replicates and units

`_projection_leverage.py:669`. Above 64 MiB for the shared table (8 terms or more at 500 columns), each point builds its own R by R matrix, and `predict` reads the references four times.

- 1,000 units, 500 columns, 8-term spline, 200 points: `predict` takes 28 s (main .1), and a band over 50 points 5 s.
- 20,000 units of one row, 2 modifiers, 200 points: 14 s (main .1), a band 10 s, and the pickled result doubles from 94 to 185 MB, because `ReplicateForm.columns` holds G by min(G, R) numbers for each split.

Part of this is X319's row count, which a clustered fit already pays. Fix: accumulate the traces and the Gram matrix of the pairs in tiles instead of falling back, and compute `references` once in `predict`.

### 7. Minor: one waiver gives a false reason

`pr-body.md` waives `point-treatment-tmle.md` because it "links the leverage section for coefficients". That page has no link to `#leverage-of-a-projection-coefficient`. It links the arm correction only. Drop the clause or add the link. The other five reasons are true.

### 8. Minor: the clause on design degrees of freedom in the support reason

After finding 1 is fixed, a coefficient with 8 degrees of freedom on a design of 39 no longer says that its reference is below the smallest one measured. Either accept that, because the label is `experimental` anyway, or add the clause after the median, from the final reference. The score route (`effect_curves.py:2676`) adds it after its own correction, so the routes would differ.

### 9. Nit: a comment that is not always true

`_joint_reference.py:225` says "A unit is in a block once". `correct` records a piece that solves nothing by unit and fold, so a unit can repeat there, and `totals[place] += ...` would keep one of its parts. No route reaches it today: only continuous-dose `msm=` has such a piece, and it has no joint test. Use `np.add.at`, or state the condition.

## Same pattern elsewhere

- Finding 1: one place sets the record, and the callers of `median_estimates` above inherit it. The clustered and unclustered routes do not raise, because their support does not read a split's count.
- Finding 2: `_dfs` (clusters and rows) handles a zero total. Both branches of `ReplicateForm.dfs` do not.
- Finding 3: `_limits` is the only place that sets an outcome's range for this rule.

## Remediation

In `afbc610f`. "Checked" means that the new test fails when the fix or the rule is taken out.

| finding | result |
| --- | --- |
| 1 | fixed. The support record reads the count of sampling units in the curve, as main does, and not the degrees of freedom of a split. Test: a repeated fit with splits on both sides of 15, checked |
| 2 | fixed. The degrees of freedom are 0 when the corrected totals do not show the combination. Test: the cell-coded basis, checked |
| 3 | fixed with the stricter choice. The range is the declared `q_bounds`, and the standard deviation serves only without them. The page says so, and says that the rule on equal outcomes is for a yes/no outcome. Checked |
| 4 | one test for each of the rows, checked, with one exception. The rule of a lower limit of 0 is gone: a log ratio of a continuous outcome is refused unless its declared range starts at 0, so the declared range covers it. The mask of rows with a missing outcome changed nothing, because such a row has no weight in the fluctuation, so it is gone too. A cell whose outcomes are all missing has a test |
| 5 | fixed: three clauses |
| 6 | fixed in the memory use: the moments of the pairs are read in tiles, kept for the next call, and not pickled. The size of `ReplicateForm.columns` stays |
| 7 | fixed |
| 8 | closed with finding 1. The clause speaks of the sampling units that the curve reads. A coefficient with few degrees of freedom on a wide design shows them in its `df` column |
| 9 | comment corrected |
