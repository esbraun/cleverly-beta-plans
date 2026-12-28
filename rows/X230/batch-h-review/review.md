# Batch H independent review

Reviewed head `4503557d723b` against merge base `6c3037ae`.

| # | severity | row | finding | state |
| --- | --- | --- | --- | --- |
| 1 | major | X294 | When only the node pass exceeds the budget, the new refusal no longer names fewer density bins, although they shrink that pass. It also never names `n_jobs`, although parallel folds can set that peak. | fixed in the patch |
| 2 | minor | X308 | The guide covers CatBoost's prediction threads for a binary treatment only. `CatBoostRegressor.predict` in 1.2.10 also defaults to `thread_count=-1`, so an outcome regressor has the same problem. | fixed in the patch, one sentence |
| 3 | minor | X293 | Each candidate's note repeats the whole memory disclaimer. For 100 candidates the full-detail summary grows from 32,609 to 83,134 characters. The default summary keeps its length of 31,867. | open, does not block |
| 4 | minor | X309 | The cause of the two-fold cap is named for BRR only. From the code, any stratified replicate design with two sampling units per stratum has the same cap. Those designs now correctly lose the rare-level advice, but read only "Only two folds are available". | open, matches the plan |

There is no blocker.

## Finding 1 in detail

The quadrature splits at the edges and centres of the density's bins, so `density_bins` sets the node count.
On the study test frame, 8 bins give 720 nodes and a node pass of 40,924,800 bytes. Four bins give 432 nodes and 24,585,600 bytes.
With a budget of 30,000,000 bytes the fit is refused at 8 bins and admitted at 4.
The base message named fewer bins for either phase. The branch names them for the density alone.
Separately, at 20,000 rows, 720 nodes, 20 columns and five folds, the node count is 0.187 GiB with one job and 0.363 GiB with two.
The patch names bins for both phases. It names `n_jobs` for the node pass only where one job lowers the count.
It corrects the three documentation passages and adds two tests, which fail on the unpatched branch. It also changes one assertion of the branch's own remedy test, which required the omission.

## The rows

| row | real on the base | result |
| --- | --- | --- |
| X230 | yes | The encoder drops the first level. The planner gives 90 + 275 - 10 = 355 columns, 1,579,750 search fits and 1,579,775 in total. The small example gives 375 and 400. |
| X293 | yes | Three candidates of equal width gave one unlabelled note, and now give three named notes and one scope sentence. Fit counts and the absent peak are unchanged. |
| X294 | yes | Both failing phases are now listed. Finding 1 is the remaining gap. |
| X295 | yes | The printed formula gives 2,965,049,359 bytes at ten folds and 1,962,774,723 at three, equal to the guard. Without the fixed term, ten folds give 2,323,792,707. Serial and single-fold fits have no worker term. |
| X306 | yes | The default and the reduced learners both return `None` for the hours and give no learner-time warning. The separate search warnings remain described. |
| X307 | yes | With 20 tied times the price rises tenfold from 400 to 4,000 units (0.0208 to 0.208 core seconds). With distinct times it rises about 96 times (0.11232 to 10.7328). The conditional statement is correct. |
| X308 | yes | The adapter works with the real CatBoost 1.2.10, as described below. |
| X309 | yes | Paired BRR designs with 10 and 30 rows per unit are both refused with the two-fold explanation. The pooled preview counts 616 fits. A rare arm that sits in two of four folds still gets the advice to collect more observations. |

For X308, the documented class was run from the page in weighted three-fold fits with one and two jobs.
Prediction limits of one and the default gave identical estimates and standard errors.
On two cores, repeated large predictions used 1.83 effective cores by default and 1.00 with the explicit limit.

## Only words change

Base and branch were run on the same calls.

- **Estimates.** One point-treatment fit gave the same estimate, standard error and summary.
- **Predictions.** The survival prices, the longitudinal memory predictions, the candidate byte counts and the dose memory terms are equal.
- **Dose refusal.** It starts and stops at the same byte, checked one byte below and exactly at both phase limits, with one and two jobs. The patch keeps this.
- **Two-fold refusal.** Two folds were always refused on the base, because no row lies outside both. Three folds pass.
- **Survival warning.** Its trigger code is untouched, and the tests cover both sides of the line.

## Study text and provenance

- The manifests are unchanged and still record `cf63a669...`, the file before four earlier edits. That hash was already out of date on the base, and the new rows record this correctly.
- The current hash in both rows, `43461e76...`, matches the file. The hash before this batch is `4190c923...`, as stated.
- The four listed commits are exactly the edits between the recorded file and the base file.
- The batch changes only a docstring and a description there. The study sets one training thread and omits the prediction count, so both correction rows are true. They openly decline to judge the four earlier edits.

## Tests and checks

- **Mutation.** Restoring the base version of each main changed source or page makes the matching new test fail, for all eight rows. Removing the prediction limit from the adapter also fails its test.
- **Unit tests.** The changed test modules and the related ones pass, with one exception caused by the review setup. `test_with_no_count_the_witness_can_move` needs more than one OpenMP thread. It fails with `OMP_NUM_THREADS=1` and passes without it.
- **Reported failure.** `test_a_default_point_fit_is_priced` did not fail here with default threads, in three runs on the branch and one on the base. The reported failure was not reproduced.
- **Static checks.** Ruff passes on the whole tree, and mypy passes on the nine changed source files. Both also pass with the patch.
- **Documentation impact.** The check lists exactly the six expected pages. A keyword search of those pages and a reading of the relevant matches found no statement that the batch makes wrong, so the six waivers are true.
- **Not run.** The documentation site build and the full suite were not run. The checkout was lean, so CI must confirm both.

## Recommendation

Apply the patch, then open the pull request with the six waivers. Findings 3 and 4 can wait.
