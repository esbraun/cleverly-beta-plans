# R regression of X148-F7, clustered fold evaluation

Hold for independent review and coordinator release. This is a fixed-input algebra check.
The clustered update at the end of
[the original finding](../../library-audit-2026-12-06/findings/X148-F7.md)
promoted this part to major. Its earlier minor repeated-fit and learned-rule questions
are outside this assignment.

## Historical reference and frozen inputs

At plans `3fc1353fc3cf4f8e45a870898e4ce3a24f758929`,
`rows/X148/fixes/F7/review-1.md:3–9` identifies p4 as a scratch probe on
library `5910890f`. B2 reports a 13% diagonal discrepancy and a contrast-to-ATE
variance ratio of 1.133. The same directory's `plan.md:46–63` gives the
diagonal range of −2% to +19% for 40 clusters and four folds and specifies
the within-fold covariance correction. The scratch source is unavailable here.
Use these numbers as historical context only. The four-fold case is a **labelled
reconstruction** using the related pinned regression fixture. Exact replay of
p4 remains unverified.

[Driver](../probes/R/cluster_fold.py) uses the data and estimator of library
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`,
`tests/unit/test_cv_targeting.py:879–948`, with the adaptive learners and
`FAST_KWARGS` from `tests/conftest.py:326–410` transcribed into the driver.
Generate 40 independent normal cluster effects, ten rows each, then W1 and W2,
treatment and outcome in that order from NumPy default_rng(3). Treatment probability
is expit(0.4 W1) and outcome probability expit(0.5 A + W1 + cluster effect).
The fit uses W1 and W2, id `cluster`, three-fold mean/GLM nuisance ensembles,
fit seed 0, simultaneous off, `cv_evaluation=True` and names `ate, ey1, ey0`
in that order. Each fresh fit uses the same frame construction. Run V=4 first,
then change only outer V to 5. No seed search, retries, simulation or coverage claim.

## Readout rules

Use the sole fitted `split_plan.assignments` and original cluster IDs. Require all
400 rows, exactly V folds, no split clusters and at least two clusters per fold.
Check each estimate's own partition against those assignments and require
`fold_evaluated` with form `second_moment`. The stored row influence curves
already include the fold weights. Sum the three columns within each cluster
to get vectors S. For every unordered pair j,k of clusters in fold v, add
`(S_j − S_k)(S_j − S_k)' / (J_v − 1)`, where J_v counts clusters in the fold.
Sum over folds and divide by 400². The pair sum before division by 400² equals
J_v times the within-fold sample covariance, since each centered outer product
occurs J_v times in the sum of pair differences. This avoids the library's
variance, grouping and covariance helpers. Save all 40 vectors and fold labels.

Compare the entire public `.covariance(names)` to this matrix and both diagonals
to the three reported variances. Take `.contrast(ey1 − ey0)` with exact gradient
[1, −1]. Compare points and curves, check the contrast variance against
`ate.variance` and against the oracle quadratic form on the two means, and
check that form against the oracle ATE diagonal. For all numerical agreements
use elementwise absolute error ≤ 1e−15 + 1e−12 × absolute reference.
For the retired calculation, put all 40 cluster sums in a single group.
Require both its ATE diagonal and its contrast quadratic form to miss the
within-fold ATE oracle by more than 0.1% in each case. Record every signed
diagonal error and the contrast ratio. A weak control holds the affected case
even if agreement checks pass. Never require the old rounded 1.133 to recur.

The pin stores the partition and weighted curves in
`src/cleverly/estimators/tmle.py:11152–11234`. See
`src/cleverly/inference/cluster.py:468–637` for the joint rule and the global
equal-share comparator, `inference/results.py:755–764,876–898` under the same
package for covariance and contrast dispatch, and
`inference/influence.py:3705–3713` for derived variance.

Read both records, including warnings, errors, individual checks and each estimate's
support label, row, evidence, reason, limits and inference status. Assess support
separately for the derived difference. A historical reference to a supported path
cannot establish current support. Withheld inference permits only arithmetic on
retained diagnostics. Experimental support cannot clear a supported claim.
`agreement` applies only to the reconstructed or variant arithmetic.
`discrepancy` requires review. Any hold, refusal, invalid assignment, malformed
output or unexplained warning needs adjudication before credit. Record the two
verdicts separately and explicitly retain the historical replay limitation.

## Mechanical release

One unused private GCP Linux worker, 8 vCPUs and 32 GiB, one-hour lease.
From the audit directory in a clean detached plans checkout use the coordinator's
approved full plans SHA as `REV`. The reviewed revision must contain the driver,
this brief and the following case arm in [short.sh](short.sh).

```bash
r-cluster-fold)
    one r-cluster-fold runs/R/cluster-fold 180 -I probes/R/cluster_fold.py
    test "$(cat runs/R/cluster-fold.status)" = 0
    ;;
```

Run once after budget, namespace and prior-start checks.

```bash
bash briefs/short.sh r-cluster-fold "$REV"
```

Use the existing src checkout and locked Python 3.13 dev environment with
NumPy, pandas and scikit-learn. No additional checkout, study extras or R.
One isolated interpreter, one native thread per pool, two serial fits.
Allow 180 seconds total for the probe, with setup and transfer inside the lease.
The common supervisor stops below 3 GiB host availability. Preserve timeouts,
memory stops, exceptions and incomplete packets as holds, without extending caps.

Keep the session active with foreground polling every few minutes until completion.
The supervisor uploads private per-host `environment` and `r-cluster-fold`
archives with SHA-256 sidecars, including `runs/wave-r-cluster-fold.txt` and
`runs/R/cluster-fold.{jsonl,status,stderr,time}`. Verify both backups, pins,
zero status and wrapper exit, `finished r-cluster-fold`, and two ordered records.
The coordinator receives, verifies and pushes checkpoints and partials to the
assigned plans branch as they arrive. After interruption inventory existing uploads,
recover partials, and resume from the last verified checkpoint. Only a proven
never-started part may be dispatched on a fresh worker by the coordinator.
An ambiguous or started part stays on hold. Never overwrite evidence or rerun
to improve an outcome. No library edits or runner interpretation.
