# X319 implementation review 2: the fixes of round 1

**Verdict: merge after fixes.** The statistical core is right. What remains is in the plot, one label with its test, and the text.

Read at cleverly-tmle `f419db36`, as the diff from `f59f8347`. Counts: 0 blockers, 3 majors, 3 minors, 2 nits.

"Mutation" below means a copy of the tree in `/tmp` with one line changed, run on the test files that should see it.

## Previous findings

| finding | verdict |
| --- | --- |
| 1a-1, cluster across strata | **fixed.** Own dense residual maker, 19 weighted clusters over 3 crossed blocks: expected variance over the truth is 1 within 3e-13 for each coefficient. The clusters' working variances equal the explicit sums within 3e-15. The curve does not depend on the tile size. A whole stratified, clustered, weighted MSM fit keeps its SE and df when its rows are permuted. Two mutations (first row's block, non-repeating add) fail. The page text still describes the old unit: finding 5 |
| 1a-2, pull factors | **fixed.** All eight mutations of the finding now fail, each run alone |
| 1a-3, red tests | **fixed.** Bit-identity file passes. Removing `__getstate__` fails the memo test |
| 1a-4, rank cut | **fixed.** Mutation fails |
| 1a-5, empty block | **fixed.** Mutation fails |
| 1b-B1, `curve_no_band` | **fixed** |
| 1b-B2, withheld coefficient | **fixed.** Status, `-` and note agree on rows and on 100 clusters. Mutation fails |
| 1b-B3, anchor | **fixed** by reading: the anchor matches the page's title again. The run of `test_method_evidence.py` was stopped by the time limit |
| 1b-M1, plot reasons | **partly fixed**: findings 1 and 2 |
| 1b-M2, longitudinal warning | **fixed.** Every withheld parameter status has a reason and an alternative that the text can use |
| 1b-M3, wrong reason of a thin coefficient | **fixed** where some coefficient is dense. Finding 6 for the rest |
| 1b-M4, documented limits | **fixed.** The numbers equal those of plan section 2 |
| 1b-m1, m2 | **fixed** |
| 1b-m3, lines by reason | **fixed** |
| 1b-m4 | **fixed** |
| 1b-m5, curve point and `contrast()` | **not fixed**: the stated size is wrong, finding 4 |
| 1b-m6, restamp | **partly fixed, and its test cannot fail**: finding 3 |
| 1b-m7, m9 | **fixed** |
| 1b-m8, short note | **fixed**, without a test: finding 7 |
| 1b nits | **fixed** |

## Findings

### 1. Major: the plot says that few rows decide a range whose middle they do not decide

`src/cleverly/plotting/_curves.py:2448`, `_few_units_notes`: `low, high = float(grid[marked].min()), float(grid[marked].max())`.

A curve on a continuous modifier with heavy tails is thin at both ends and dense in the middle. The note joins the two ends into one range. Run: `fit(draw(rows=n), ("X",))` with `X` from a t distribution.

| law of X, rows | thin points of 101 | dense part | the note says |
| --- | --- | --- | --- |
| t(3), 200 | 83 | -1.77 to 1.11 | "decide the curve at X from -5.66 to 11.3" |
| t(3), 400 | 73 | -4.21 to 2.16 | "from -11.1 to 12.5" |
| t(3), 600 | 96 | -0.42 to 0.86 | "from -20.4 to 11.3" |

The dense part holds most of the data. The same line makes "No interval is drawn at X from -6.25 to 14.8" (t(1.5), 100 rows, seed 4), while the ribbon is drawn at 36 grid points inside that range. A normal `X` gave no thin point at 300 to 5,000 rows, so the tests do not see it.

*Fix.* Split `marked` into runs of consecutive grid points and name each run ("X from -5.66 to -1.8 and from 1.3 to 11.3"). Test a grid that is thin at both ends, for the thin note and for the withheld one.

### 2. Major: the plot draws no interval where `predict(interval=True)` returns one

`src/cleverly/plotting/_curves.py:2544`, `_effect_curve`: `drawn_interval = projection and supplies_inference(result.inference_status)`.

`reported_status` skips parameter statuses only when some estimate has a fit status. When one coefficient is withheld and every other one is labelled `sparse_arm_plugin`, no fit status is left, and the fit's status becomes `few_deciding_units_plugin`. Run: 100 rows, `X` from t(3), seed 1, model on `X` alone.

- `curve.predict({"X": [0.0]}, interval=True)` gives 0.332 [-0.874, 1.331].
- `curve.model.inference` is `influence_curve`, and 13 of the 101 grid points inside the withheld range have an interval.
- `curve.plot(modifier="X")` draws no ribbon and says "No interval is drawn. Fewer than 3 clusters (rows, on data without clusters) decide this estimate".

The line predates this diff. It belongs to 1b-M1, which judged this branch fine.

*Fix.* Read `result.model.inference` for a projection, as `std_error` and `band` do. `_few_units_notes` then names the gap. Add this fit to the plot test.

### 3. Major: the test of the longitudinal restamp cannot fail, and the restamp still gives a false reason

`tests/unit/test_projection_deciding_outputs.py:412`, `test_an_unsolved_node_score_keeps_the_label_of_few_rows`; `src/cleverly/longitudinal/estimator.py:6442-6453`, `_with_score_verdict`.

- *The test.* Its classification has no matched row, and `with_score_condition` gives such a fit no condition. So `updated == classification`, and the function returns its input: every estimate that comes back is the same object as the one that went in. Two mutations survive all 80 tests of the three relevant files: `stamped_df` put back to `reference_df`, and `label_sparse_rows` removed.
- *The code.* With `Classification(row.key, row=row)` for row `G01`, the thin coefficient reads: "... A score is unsolved. **The inverse-propensity weights of an arm this estimate reads sit on few effective rows, or mostly on one row or cluster** ... Few rows decide this estimate. ..." The bold sentence is false. `restamped` calls `support_for` with the status `sparse_arm_plugin` and no `shown_reasons`, so it writes the arm text, and `label_sparse_rows` only adds a sentence after it. 1b-m6 asked for the reason to be passed. The df and the kind (`wald_t`) are now right.

*Fix.* Call `label_sparse_rows(..., updated)`, whose `_sparse_support` passes the rows text as the shown reason, or pass `shown_reasons={SPARSE_ARM_STATUS: sparse_rows_note(estimate.deciding)}` through `_support_of`. Check that `policy` is kept and that a contrast's components are covered too. In the test use a classification with a registered row, assert that the unsolved score is named, and assert that "inverse-propensity" is absent.

### 4. Minor: the documented gap between a curve point and `contrast()` is wrong by up to three orders of magnitude

`docs/technical-reference/inference.md:702`: "can differ by a few ten-thousandths of a standard error". Run: `repeats=3`, 400 rows, about 45 rows with `V` = 1, `Y` with lognormal noise (log SD 1.3), 12 draws. The largest gap of a limit, in standard errors, is 0.198 (seed 9), 0.041, 0.031 and 0.019 in the four worst draws, and under 0.01 in the others. The normal draw gives 0.0007. The test reads one draw with normal noise, so it bounds nothing for a skewed outcome, which is the case the skew-widened interval is for.

*Fix.* Best: let both read the same curve. Otherwise state that the gap grows with skewness and give these numbers.

### 5. Minor: the text still gives a cluster one matrix

`docs/technical-reference/inference.md:670`: "On a clustered fit every row of a cluster takes the matrix of its cluster." Under `strata=` a cluster now has one matrix for each stratum it has rows in, and the centring factor and the df read the whole cluster. The definition of the unit $g$ above it has the same gap.

*Fix.* One sentence: within strata the unit of the correction is the cluster's part in a stratum, and the count $K$ still reads whole clusters.

### 6. Minor: when every coefficient is thin, the curve hides the reason of the configuration and claims a larger fit

`src/cleverly/_summary/_effect_curve.py:123`, `configuration_reason` returns `""` when every coefficient is thin or withheld. Run: 36 rows. `status_reason` begins "No registered study covers this configuration", but the summary has no `curve_experimental` note and the plot gives no such reason. The reader learns only that few rows decide the terms, and would think that more rows suffice. The note also says "although the fit holds more", which is false on fewer than 40 rows.

*Fix.* Read the reason that is left without the row-count sentence, or keep the configuration's sentence whenever a coefficient's support has no matched row. Leave out "although the fit holds more" when the fit holds fewer than 40 units.

### 7. Nit: no test sees which short t note is printed

`src/cleverly/_summary/_estimates.py:748-751`, the choice between `t_reference` and `DECIDING_ROWS_NOTE`. With the condition replaced by `True`, 3,923 tests pass (both deciding files and `test_summary_contract.py`). Assert the text for one unclustered and one clustered fit.

### 8. Nit: one line of `inference.md` is beyond the wrap

"and up to 17 with 20 terms on 5,000 rows, ... The extra draws for a small".

## Test runs

- `test_projection_pull_factors`, `test_projection_leverage`, `test_longitudinal_projection_pieces`: 88 passed. 12 mutations on them: all fail.
- `test_projection_deciding_outputs`, `test_projection_deciding_units`, `test_truncation_label`, `test_stratified_alternating_bit_identity`: 129 passed.
- `np.add.at` in `UnitVariances.add` takes 0.15 s for 1,000,000 rows and 15 columns, against 0.10 s before.
- Not run: the fast suite, the docs build, the notebooks, any study. `test_method_evidence.py` did not finish in the time limit. The notebook changes were read only.
