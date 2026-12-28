# Batch K independent review

Reviewed at `242fd564` against its merge base with main, `6df40e37`. There are 0 blockers, 1 major and 3 minors. The attached patch fixes all four.

| row | real on the base | fixed | result of the check |
| --- | --- | --- | --- |
| X208 | yes | yes on the page, but the code breaks a test (major 1) | All 63 targets, tolerances and null flags on the page (42 accuracy, 21 paired) equal the committed files. Only relapse at visit 4 has a bias tolerance that includes zero. |
| X209 | yes | partly, minor 1 | The false sentence is gone from all four pages. Three pages still omitted other cells that use the bands. |
| X285 | yes | yes | The three captions match the study code: in-sample LTMLE for the arm-0 risk at visit 5, the five-fold longitudinal mean under doubled odds, and derivative C-TMLE0 with five folds. |
| X244 | yes | yes, with minor 2 | The study fits saturated cell proportions, an additive logistic model at node 2 and an additive linear model at node 1. The two exact witnesses, 16/17 and 0.001, reproduce. |
| X266 | yes | yes | The study code and the manifest both give logistic outcome, treatment and censoring models with `max_iter=1000`, and a linear pseudo-outcome model. |
| X275 | yes | pages yes, citation entries open | At 30 clusters, every estimated-propensity arm-mean cell under the t reference passes for the three TMLE fits in both studies. The floors are 15, 15 and 8. |
| X289 | yes | yes, with minor 3 | All six ratios agree with their source records at the printed precision. |
| X213 | no, repaired earlier | no change needed | The denial is gone from the inference reference, which cites the study with treatment assigned by cluster and by row. |

## Findings

**Major 1, X208: the new accuracy table breaks an existing test.** `test_the_accepted_row_reads_as_accepted_in_its_table_and_no_other_row_does` in `tests/unit/test_red_cell_ledger.py` passes on the base and fails on the branch with `KeyError: 'summary'`. That test calls `accuracy_table` with the verdict tables only, and the new code also needs `summary.csv`. The two lines added above the table header would break the same test next, because it skips exactly two header lines. The patch reads the committed summary when the caller does not supply it, and it moves the explanatory sentences into the page text just above the generated block. The words and the numbers on the page stay the same.

**Minor 1, X209: the new text names only one of the families that use the bands.** The pages said that the limits apply to positive interval-calibration cells. The verdict code also reads the coverage band for positive simultaneous-coverage cells on the ordinary, cross-fitted and hazard pages. On the ordinary page the clustered-inference cell reads both the coverage band and the SE-ratio band. The policy page was complete. The patch makes the generator name the families that each study declares. It also extends the test to move each limit and confirm that every named family then fails.

**Minor 2, X244: the setup row called every density ratio fitted.** The continuous nodes use an oracle density, so the ratio array supplied to R is estimated only at categorical nodes. The patch restores the words "the same ratio array".

**Minor 3, X289: the variance formula left out the centring.** The library at `a8e33bfe5456` subtracts the mean cluster total before squaring. The patch adds the word "centred". No number changes.

I found no overstated estimate, tolerance or verdict. The survival page says that a pass need not establish relative accuracy or the sign of a small effect, which is correct. The X289 text keeps the experimental ATT apart from the supported control mean and makes no coverage claim.

## What remains of X275

The three T11 rows built in `_t_rows` of `src/cleverly/_support_families/_tmle.py` (in-sample, stacked and fold-evaluated) still name only `clustered-few-cluster-tmle` and its `few_cluster_reference` cells, although their P1 family covers the two arm means as well as the ATE that those cells score. The owner of the support registry still has to point those entries to `few-cluster-arm-means` and `few-cluster-point-estimands` as auxiliary evidence for the arm means, without adding a support row or changing a label.

## Generated pages, records and tests

- The eight changed generated pages and `adaptive-iptw-pairing` are byte for byte what the generator writes from the complete study folders.
- The batch changes no file under `src/` or `tests/canonical/`, so no artifact, manifest, threshold, label or floor moved. The provenance tests pass. The survival failure at 1.076249 against 1.07 is still published as a failure.
- All ten new test cases fail when the old pages and generator are restored. They check values, constructor arguments, verdict functions and status functions. A few also check for words, such as "logistic", but each of those is paired with a check of the code.
- The X289 test compares the page with constants copied into the test, because the source records are in the planning repository. It protects the printed numbers but cannot detect a change in the source.
- With the patch, the method-evidence tests for the affected studies give 572 passed and 102 skipped. The four extended X209 cases fail on the unpatched branch.
- With the patch, the link, prose, provenance, ledger, framework and other generator tests give 9,001 passed and 1 failed. The failure is `test_the_committed_rows_label_their_inference` in the parametric g-formula tests. That test reads committed rows of a study whose folder I did not restore, so CI has to confirm it.
- On the unpatched branch, the documentation and provenance tests give 9,076 passed. Ruff, the format check and mypy pass with and without the patch. `python -m tests.docs_impact` passes on the branch.
- I did not build the documentation site or run the full suite. CI has to do both.

## Recommendation

Do not merge the branch as it stands, because the ledger test would fail in CI. Accept the batch once the patch is applied. Keep X275 open for the citation entries only, and close X213 as already repaired.
