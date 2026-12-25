**Verdict: needs another review**, limited to the fixes of findings 1 to 5 and their tests.

Reviewed: `36006ebb...f94d0682`, against plan rev 4. Counts: 1 blocker, 4 major, 6 minor, 2 nit.

## Verified, no finding

- **Exact root (10a).** A dense computation written for this review (unit outcomes through the shipped `corrected_scores`, V built directly) gives the working variance to 1e-11 or better. It covers two and three nodes, blips of 2 to 3 columns, log SD 1 weights, weight-0 rows and a weight-0 cluster, singular Sigma (a zero node, rank 1), and rows and clusters of 2, 4 and mixed size, including clusters with fewer rows than coefficients. The shipped curve also equals a dense `sqrtm` definition for one to four nodes and for features scaled 1e-3 to 1e4, except where my reference itself was ill-conditioned or singular; the first check covers those cases. Exception: finding 6.
- **Blocks.** One unit a block against the default moves curves by at most 2e-14 relative.
- **Leverage-one rows.** The correction drops the direction and gives no nan. The fit refuses first (`_refuse_sole_unit`).
- **`carrying_rows` / `cleared_sum` (10b), by reading.** Relative thresholds; nan and inf fall back to `!= 0`. `cleared_sum` runs only in the SNMM and in `smooth_contrast` with `reference_of`, so no other estimator's curve changes. A dropped real row holds at most 1e-24 of the largest squared term. In the replicate and PSU counts it could only drop a PSU with no visible contribution. No sibling count in `inference/` still reads `curve != 0` (`replicate.py:835` is an `any`). Untested, see finding 5.
- **Events and silent share (10c).** Right on rows, clusters, weights, weights plus clusters, 1 and 3 repeats, `n_folds=1`, a constant non-binary cell (5.0) and an outcome that is constant everywhere. Weight scales 1, 1e-6 and 1e-10 give the same label.
- **Slopes with zeros (10d).** A withheld input with slope 0 or 1e-9 leaves the dense function shown. A constant function and a repeated name return without error. A nonlinear function of a withheld input stays withheld. The label is finding 3.
- **Statuses (7).** Summary, forest plot, warning, `check_model` refusal, t band and normal band are right on the withheld path.
- **Memory section (4).** `structural_fit` on the committed records reproduces every constant, margin 1.55, share 3.2, factor 2.5 and the held-out range 1.22 to 2.34. One sentence is finding 9.
- **Study code.** No gate found that passes for the wrong reason. The decision gate counts each returned attempt once, the `former` control reads the first returned attempt whatever its status, and `uncorrected` drops `deciding_df`.
- **Nuisance standard (9).** No breach. The label reads the outcome family, the weights and the folds, never a learner.
- **Tests run, all passing.** The structural, near-floor design, few-rows design, status registry and reach, summary, docs-map and memory-guard modules. Mutants that failed as they should: no label, derived rule without outcomes, clusters without outcomes, contrast not cleared, unweighted Sigma, floor without weights, weight-0 rows in the scan.

## Findings

### 1. Blocker: `contrast()` on clusters of one row reports a narrower interval than the same named estimate
`src/cleverly/longitudinal/structural.py:5136-5139`

- **Input:** a Gaussian outcome, 12 thin rows, `id=np.arange(n)`. `ate_regimen[always vs never]` reads (.7675, 1.6023). `contrast()` of the two levels reads (.7753, 1.5764).
- **Cause:** `own` carries the row count in `ClusterReference.deciding_df`, so `own.reference_df` returns it (11.6) and the stamp stores `reference_df`. That selects the plain t and drops the skew widening. The named estimate stores `deciding_df=11.6`. Without `id=` the two agree.
- **Rule broken:** the docs say that such a fit "is a fit without clusters" and that the two agree "in every number" (`structural-dynamic-effects.md:327`). Before this change the path returned `None`, so this is new.
- **Fix:** put `deciding_df` into the `ClusterReference` only when `clustered`. On singletons read the fit-level reference alone and return `deciding_df=df`, as `_sized` does. Test equality of `ci`, `reference_df` and `deciding_df` on singletons with a skewed or normal outcome. The projection sibling (`influence.py`, `derived_deciding`) handles this correctly.

### 2. Major: `contrast()` of a repeated fit raises `ValueError` when another shown status outranks the label
`src/cleverly/inference/results.py:1435` (with `:1118-1119`)

- **Input:** `repeats=3`, a binary outcome and 12 clusters (`few_cluster_plugin`): 6 of 70 contrasts raised "carries different support records across repeats". `weights_estimated=True` (`estimated_weight_plugin`) did it on 1 of 27.
- **Cause:** each split appends its own note ("About 12 rows", "About 13 rows", or none), but the status keeps the higher precedence. `_with_fewest_rows_support` harmonizes only results whose status is `sparse_arm_plugin`.
- **Fix:** harmonize whenever a note was added, over every result that supplies inference, as the projection branch above it does. Test both statuses with splits whose rounded counts differ.

### 3. Major: a dense function of labelled inputs keeps the label and states a false count
`src/cleverly/inference/results.py:949-963`, `:1112-1119`

- **Input:** 12 rare rows at the reference level, four events. `contrast(sum, [blip[A1:1:intercept], blip[A2:1:A1]])` rests on 1,016 rows. It reads `sparse_arm_plugin` with "About 13 rows decide it (floor 24)". The same sum of two *withheld* inputs reads `influence_curve`.
- **Also:** in 7 of 35 repeated fits with 12 to 25 thin rows the named regimen contrast was `influence_curve` and the derived one was labelled. A thin function of labelled inputs prints the sentence twice with two counts (13, then 12).
- **Rule broken:** `docs/architecture-invariants.md:342`: "never the statuses of its inputs".
- **Fix:** with `reference_of`, drop the sparse label and its note from the inputs before they are combined (the split's own records are unlabelled), then add the label from the derived estimate's own record. By reading, `_decided` with `derived_deciding` (X319) inherits labels the same way; either fix it too or narrow the invariant's sentence.

### 4. Major: public docstrings describe the old correction and the old rule
`src/cleverly/longitudinal/structural.py:2079-2087`, `:5060-5067`

- The class Notes still give `(I - M_i)^{-1/2}`, which this change replaces. They say that only fits with `id=` count deciding units, and that a binary outcome without clusters reads the curve's degrees of freedom. They name neither withholding for rare events nor the label.
- `contrast()` says that only a clustered fit counts, and that withholding needs fewer than 3 clusters.
- **Fix:** rewrite both from the technical page.

### 5. Major: shipped lines with no test that fails without them
Each edit below left all 333 tests of `test_structural_few_rows`, `_leverage`, `_deciding_clusters`, `_repeats` and `test_results_cluster` green.

| component | edit that survives |
| --- | --- |
| `carrying_rows` in `influence.py`, `effect_curves.py`, `cluster_reads`, `estimate_df`, `concentrated_psus` | back to `curve != 0.0`. No other changed test covers these sites |
| `cleared_sum` in `_reference_curve` (`structural.py:827`), `_level_curve` (`:969`), the regimen contrast (`:3412`) | removed. The plan asks for the permutation test on `contrast()` with calendar-year features too; only one node's blips have it |
| repeats: fewest rows and largest silent share in `_label_note` | `min` and `max` swapped |
| repeats: `_with_fewest_rows_support` new branch, `as_reported` line 1411 | removed. Finding 2 sits in this gap |

**Fix:** one curve with 1e-17 noise through each of the five count sites; a permutation test on levels, regimen contrasts and `contrast()` with a calendar year; a three-split record test with different counts and shares; a repeated `contrast()` of withheld inputs that cancel.

### 6. Minor: the cluster root is not scaled by node
`src/cleverly/longitudinal/_structural_leverage.py:322`

The row form puts the nodes on one scale; the cluster form does not. `_unit_roots` drops directions below 1e-10 of the unit's largest variance. With node-1 residuals 1e5 times the SD of node 2, the expected corrected variance of the node-2 blips is .37 to .92 of the truth. It is .96 to .99 at 3e4 and right to .2% at 1e4. The row form is exact at every ratio tried with two nodes. Such data are rare. **Fix:** divide `variance`, `reach` and `total` by the node scales as the row branch does, and scale back.

### 7. Minor: the user guide says that one case can be too short, and the technical page lists three
`docs/user-guide/longitudinal-estimators.md:295`. **Fix:** "The most likely case", with the link to the full list.

### 8. Minor: simulation numbers with no artifact in the repository
`structural-dynamic-effects.md`, "Rare events" and the model check: 35% (two modifiers, risk .01), 9% to 40%, .89 (common events at low doses), and the check's .062 to .068, .055 and .033. The new study measures only the three-modifier and some weighted laws. **Fix:** cite the study's cells where they exist, and state the design and number of fits for the others.

### 9. Minor: "exceeds the measured peaks by at most 2.5 times" is false for two records
`structural-dynamic-effects.md:860`. `c50-n20000` and `giant-n20000` read 2.61. They are under 16 MiB, which the fit excludes from the factor. The old text had the same gap (3.01 against 2.25). **Fix:** add "for peaks of at least 16 MiB".

### 10. Minor: tests of plan section 6 that are absent
No test draws the t band on rows, and none checks that a sensitivity operation refuses a withheld SNMM estimate. **Fix:** add one of each.

### 11. Minor: deviation from the plan, `BLOCK_BYTES` from 64 to 16 MiB
Not in the plan. Results do not move and the memory guard was refitted. **Fix:** name it in the PR body.

### 12. Nit: cost of the scan over tied values
`_structural_leverage.py:402` runs an `eigh` for every shared outcome value: 7.9 s a node and split at n = 300,000, 24 columns and 89,000 tied values. Skip a value when the trace of `own.T @ own` is below `1 - _ALONE`.

### 13. Nit: two lines with no visible effect in tests
The `read` mask of the cluster branch, and `min(df, estimate.reference_df)` in `_sized` (singleton clusters with a fit-level t). Test or remove them.

## Remediation

Fixed in 7996c4de01a5 unless the row says otherwise.

| finding | answer |
| --- | --- |
| 1 | Fixed. The derived estimate on clusters of one row stamps the fields that `_sized` stamps. `test_clusters_of_one_row_read_the_fields_of_the_fit_without_clusters` |
| 2, 3 | Fixed together by one change: `contrast()` reads the splits' estimates without the label (`_draw_estimates`), and takes its own label after the splits are combined, from the record at its own gradient in each split. `DerivedStamp.note` and the branch in `_with_fewest_rows_support` are gone. The inherited label of a projection combination (`_decided`) is older code of another row and is not changed here |
| 4 | Fixed: both docstrings rewritten |
| 5 | Fixed. 15 deliberate breaks, one per site, each fail a named test |
| 6 | Fixed: the cluster root puts the nodes on one scale. `test_the_correction_does_not_read_the_units_of_a_node` |
| 7, 9 | Fixed |
| 8 | Fixed by a sentence that gives the source and says that no committed artifact holds the numbers |
| 10 | Rejected. No plot draws a band of this result class, and every sensitivity operation refuses it before it reads a status, so both tests would be empty |
| 11 | Named in the PR body |
| 12 | Fixed: a value whose rows have too small a trace skips the eigenvalues |
| 13 | Both lines are kept, each with a test that fails without it |
