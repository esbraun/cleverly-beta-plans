# X319 implementation review 1b: what a user reads

**Verdict: merge after fixes.** Reviewed at `f59f8347` against plan rev 7. A short recheck of B1 to B3 and M1 to M3 is enough; the design needs no change.

Counts: 3 blockers, 4 majors, 9 minors, 3 nits.

The statistical core was not reviewed here. "Run" below means I ran it on this branch, on simulated data of 600 rows with a modifier `V` that is 1 on the stated number of rows.

## Verified, no finding

- Matrix of fits: 2, 6, 12, 30 and 60 thin rows, cross-fitted and in sample, rows and 150 clusters, difference and log ratio (40 fits). In every one the `ci`, `pvalue`, `stamped_df`, status, `to_frame()` and the main `summary()` table agree, and a dense coefficient keeps its reference beside a thin one.
- Thresholds: withheld at 2 rows. The t starts below 40 units. The label starts below 24 rows cross-fitted and below 40 in sample.
- `contrast()`, the curve point and the coefficient near the thresholds (24 to 44 rows, `repeats=3`, clusters): the same standard error, df, status and label. For the interval see m5.
- Joint test: p-values, the named reference, the bound printed as `p <`, the Hotelling case at 4 clusters, and one test at 8 terms on 2,000 rows (0.7 CPU-seconds) and at 20 terms on 5,000 rows (6.0), inside the documented times.
- `band_reference="t"`, `n_bootstrap=20`, weights, 12 and 30 clusters, the truncation sweep, the score check, `assess()`, omitted-variable bounds on a thin and on a withheld coefficient: right numbers and right words.
- `save()` and `load()`: frame and curve summary equal. The deciding records take 30 kB of a 166 kB pickle at 600 rows and 3 terms.
- The working-model plot and `forest()` name the reason of a withheld level or coefficient, and their marks are hollow as the docs say.
- Notebooks: the prose of `conditional-effects`, `subgroup-effects` and `msm-projections` matches the stored outputs, apart from n1 and n2.
- `docs_impact` passes. The two page waivers and the `few_deciding` waiver are true.
- Compatibility: no alias, backfill or migration code. The status is renamed everywhere in `src/`.
- Exemptions: `test_sweep_coverage.py` and `test_plotting_result_matrix.py` are not edited. The diff adds one entry to a list of allowed uses: `("inference/_joint_reference.py", "default_rng(_SEED)")` in `test_assessment_cache_budget.py`. The seed is a module constant, so the entry is right. Three score-assessment tests now replace `deciding_reference` by a stub to isolate another code, and a new test covers the code they switch off.

Tests I ran: see "Test runs" at the end.

## Blockers

### B1. `effect_curve(grid=...).summary()` raises `KeyError` when a grid point is thin

`src/cleverly/_summary/_effect_curve.py:142`. `note("curve_no_band", ...)` looks the code up in `vocabulary.NOTE_CODES`, which has no such entry. Run: `V` on in 6 rows, `result.effect_curve(grid={"V": [0, 0, 1], "X": [0, .5, 0]}).summary()` gives `KeyError: 'curve_no_band'`. This is every curve whose `band_reason` is set, short and full, so the one place where the user should read the reason crashes. No test prints a curve summary with a thin grid.

Fix: add the code to `NOTE_CODES` (and to any code list the vocabulary tests check), and test `str(curve.summary())` for a thin grid. No other `note(...)` code in the diff is new.

### B2. A curve that holds a withheld coefficient reads `supported` and says nothing about it

`src/cleverly/estimators/base.py:2377` (`support = combine_support(...)`) and `src/cleverly/_summary/_effect_curve.py:99`. Run on the configuration of row `T50.pooled` (log ratio, binary outcome, cross-fitted) with `V` on in 2 rows, no grid:

- `curve.status` is `"supported"`. A withheld coefficient keeps the label of its *point* estimate (`support_for` reads the kind `point`), and the curve combines those labels as if they covered its intervals.
- `curve.summary()` prints `V  -0.710  1.985` under "std err", without a mark. `estimate.std_error` refuses that number, and the main summary shows it only as "plug-in SE (diagnostic)".
- No note names the withheld coefficient.
- With one thin point in the frame, `curve.predict(..., interval=True)` labels it `experimental`, so the curve and its own point disagree.

Fix: in `effect_curve`, make the combined support experimental with the status's reason when a coefficient is withheld. In the summary, print `-` for the standard error of a withheld coefficient and add a note with the record's `plain_reason`. Test on a supported row.

### B3. The renamed anchor of an unrelated study breaks its evidence page, and nine tests fail

`tests/studies/snmm_clustered_thin.py:644`. The rename of the status also changed `anchor="structural-nested-mean-model-with-few-deciding-clusters"` to `...-units`. The page `method-evidence/snmm-clustered-thin.md` still has the title "... with few deciding clusters", as do the record's own `name` and the committed manifest. Run: `pytest tests/unit/test_method_evidence.py tests/unit/test_recorded_before.py -k "snmm_clustered or snmm-clustered or clustered_thin or few_deciding or recorded"` gives 9 failures, all `has no level-one section 'structural-nested-mean-model-with-few-deciding-units'`. This contradicts progress.md, which says that every failure was fixed.

Fix: restore the anchor. The same rename touched the comment at `tests/studies/support_cases.py:2009`, which names that study: restore it too. No other study file has the pattern.

## Majors

### M1. The effect-curve plot leaves out an interval or a band without saying why

`src/cleverly/plotting/_curves.py:2421-2665`. Run: `V` on in 2 rows, `curve.plot(modifier="X", at={"V": 1})` draws the line with no ribbon, and `notes(fig)` has no word on the missing interval. The branch `elif not drawn_interval` reads the status of the *fit*, which is fine here. A curve whose declared grid is thin has no brackets, and `band_reason` is read nowhere under `plotting/`. Plan section 6 asks for "the band is left out with its reason", and `docs/api/plotting.md` and `docs/user-guide/plots.md` (both edited by this diff) promise that the notes say why an interval is missing. On a thin but shown curve (6 or 30 rows) the notes do not say that few rows decide it either.

Fix: when a drawn point has no finite limit, add the withheld status's `plain_reason` with the levels or range it covers; when `result.band_reason` is set, add it. `test_the_effect_curve_draws_a_thin_and_a_withheld_point` checks the artists and not the notes: extend it. The working-model plot (`_curves.py:2021`) already does this, and `forest` and `influence` read the estimates, so this is the only instance.

### M2. The warning of a longitudinal fit gives the wrong cause and the wrong advice for a thin coefficient

`src/cleverly/longitudinal/estimator.py:6667-6677`, `_warn_parameter_statuses`. Run: `LTMLE(msm=)` with `V` on in 6 rows. The `DataWarning`, which `summary()` repeats, says "2 reported parameter(s) take the 'few_deciding_units_plugin' status: ... (constant_node_parameters(result) lists them)" and ends "Report horizons at which the followers of every regimen hold both outcome values, or declare a coarser grid, for intervals there". `constant_node_parameters` returns only `constant_node_plugin` names, so it lists none of them. More horizons or a coarser grid cannot help: the cause is the feature. The user should drop the feature or merge its levels.

Fix: use the function's own `TRUNCATED_CUMULATIVE_STATUS` form (reason plus the record's `alternative`) for every status but `CONSTANT_NODE_STATUS`. That also corrects the other withheld parameter statuses that reach this function. Test the text.

### M3. The curve summary and its plot give a wrong reason for a thin coefficient

`src/cleverly/_summary/_effect_curve.py:112` and `plotting/_curves.py:2639`, through `reason_kind` (`_summary/_estimates.py:87`). Run on `T50.pooled` with `V` on in 30 rows: the curve is experimental because few rows decide one coefficient. Its summary and plot say "The validation study of this kind of fit covers other outcome types or another kind of interval ... Its intervals are computed as for a validated fit". The study does cover the outcome type, and the interval is not computed as for a validated fit: it carries the thin coefficient's t. `reason_kind` stops at the first sentence ("Row T50.pooled licenses no Student t interval"). The main summary handles this through `plain_status_reason`, and the curve does not.

Fix: when `SPARSE_ROWS_REASON` is in `result.status_reason`, use `vocabulary.SPARSE_ROWS` with the names of the thin coefficients. The combined reason of a declared grid needs the same.

### M4. Two parts of the documented limits that the plan requires are missing

Plan section 2 says that "the docs state" the following, and `docs/technical-reference/inference.md` ("Leverage of a projection coefficient", "Joint test of projection coefficients") does not:

- the closed form of the df is up to 7% high where several directions decide, which is 0.5% to 2% of width;
- the size of the joint test under unequal weights. The page says only that "the test is conservative". The plan gives 3.8% and 1.5% for lognormal row weights at log SD 0.5 and 1, and 4.1% and 2.2% for cluster-level weights;
- the extra draws can take a test to about 4.5 minutes at 20 terms on 5,000 rows. The page gives "up to 17" seconds and mentions the doublings in another bullet without the time.

Without its numbers, "conservative" is a claim whose size the reader cannot judge. A power loss of this size matters to a user with survey weights.

Fix: one sentence each, with the source of the numbers.

## Minors

1. **Advice that cannot work.** `effect_curves.py:656` (`band_refusal`) ends "Leave such points out of the grid to get a band over the others" when *every* point is thin, as on any fit below 40 clusters (run: 12 and 30 clusters, points 0, 1 and 2 of 3). Say it only when a dense point remains. The message also numbers grid points from 0 and does not show their values.
2. **The refusal of the joint test does not name the coefficient.** `effect_curves.py:288` passes only the status, so the user reads twelve lines of general text ("heterogeneity_test() is not defined here. A coefficient of a projection, a marginal structural model or ...") and must guess which term to drop. Name `selected` coefficients that are withheld.
3. **Contradictory lines in the full blip summary.** `longitudinal/_blip_summary.py:246` prints "Why the rows are experimental: ..." once per distinct reason. With thin and dense coefficients the reasons now differ by row, and three lines in a row claim to hold for "the rows" (run: the `_fit()` of `test_blip_projection_record.py`). Name the rows, as `_point_summary.py` does. Same pattern: `longitudinal/_structural_summary.py:319`, where it predates this row. `estimators/_atmle_summary.py:111` has one reason a fit and is fine.
4. **`SPARSE_ROWS_REASON` points to measurements that do not exist.** `_inference_status.py:2243` says "F44 in docs/roadmap.md holds the measurements by count". F44 holds measurements for arm estimates and none for a coefficient's row count. Until the study is registered, say that F44 holds the open question.
5. **Curve point and `contrast()` differ in the interval on repeated unclustered fits.** Run: 44 thin rows, `repeats=3`, continuous outcome: `contrast` gives [1.2645, 3.0510] and the curve point [1.2647, 3.0508]. The standard error and df agree. Plan section 4 asks for agreement of the interval on 3 splits, and `test_a_contrast_a_point_and_a_hand_combination_agree` compares only the standard error and the df. The two read the skewness of different curves. Align them, or state the difference and test its size.
6. **One stamp still skips `deciding_df`.** `longitudinal/estimator.py:6443`: when a longitudinal fit leaves a score unsolved, `restamped` recomputes the support from `estimate.reference_df` and without `shown_reasons`. A thin `msm=` coefficient of an unclustered fit then loses its "Few rows decide" text and reads the arm text of `sparse_arm_plugin` in its place, and its kind is `wald`. Pass `stamped_df` and the reason. I read this and did not run it. The other readers of `.reference_df` (`_tilt_targeting.py`, `two_phase.py`, `survival/result.py`, `cluster_jackknife.py`, `replicate.py`) take no estimate with a deciding record.
7. **The thin label disappears below the cluster floors.** Run: 12 clusters, `V` decided by 6.8 rows. The status is `unmeasured_estimand_plugin`, which outranks `sparse_arm_plugin`, so no note of the short summary says that few rows decide `V`. The interval and df are right. `inference.md` says that such an estimate "takes `sparse_arm_plugin`". Add the precedence to that sentence.
8. **The note on the t reference is about clusters on data without clusters.** `vocabulary.py`, `t_reference`: on an unclustered fit the user reads eight lines on effective clusters, strata and "a row marked normal", and the relevant clause is in the middle. The full summary already has `DECIDING_ROWS_NOTE` for this case: use it for the short note too.
9. **Bell and McCaffrey (2002) is described and was not read.** Plan section 0 says that the text cites it "for no more than the name". `docs/references.md` and `inference.md` state its construction ("a matrix root for each cluster", "also unbiased but depends on the coding"), and `index.md` lists it as a theory source. Read it first-hand, or attribute the statements to this package's own derivation and `exact.py`.

## Nits

- n1. `conditional-effects.ipynb` cell 35 and `subgroup-effects.ipynb` cell 16 print `chi-square {test.statistic}`. The object now calls it a Wald statistic, and the reference need not be a chi-square. Print `test.reference` or "Wald statistic".
- n2. `msm-projections.ipynb` cell 39: "0.0056 predicted". The output is now 0.00565, which sits on the rounding edge. Check the unrounded value.
- n3. `docs/api/plotting.md` line 16 and `conditional-effects.md` ("`curve.band()` refuses a grid ...") have lines far beyond the wrap of their paragraphs.

## Test runs

- `test_sweep_coverage`, `test_plotting_result_matrix`, `test_plotting_curves`, `test_projection_deciding_outputs`, `test_projection_deciding_units`, `test_joint_reference`, `test_inference_status_registry`, `test_support_label`, `test_band_exports` and `test_score_assessment_tmle`: 2,186 passed.
- `test_method_evidence` and `test_recorded_before`, with the `-k` of B3: 9 failed, 880 passed, 15 skipped. All 9 are B3.
- `python -m tests.docs_impact` with the draft body: pass.
- Not run: the fast suite, the docs build, the notebooks, `tests/unit/test_projection_leverage.py` and `test_longitudinal_projection_pieces.py` (the other reviewer's part). The score assessment of a thin score was read in code and tests, and not run by hand. Not exercised by hand: `SDR` and `IPSI` coefficients, a continuous dose, strata, and `DRTMLE`.
