# Derived estimates and clustered fold covariance

Independent static preflight against library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No execution. No required implementation changes.

## GO for derived-review

Plans `d39911d5f5c526d6ae8e4cd163270ec8a75b5501`. The sparse paths contain all five requested CSVs with the named headers and ordinary_binary cells. The binary generator supplies W1, W2, W3, A and Y. The specified public in-sample method, arm names, ratio, contrast, joint covariance, support fields and band reference are consistent with the pin. Expect 16 records including five inventories and three warning records.

For two independent draws the risk under one intervention is one minus the square of its non-event probability. Subtracting gives (a−b)(2−a−b), with gradient (2−2a, −2+2b). The two equal-difference witnesses give .28 and .16. Check subtraction and division separately. The gradient SE checks propagation using the same public joint covariance. It does not independently validate that covariance or interval coverage.

The binary tmle3 summary includes both arm risks, ATE and RR. It has no two-draw event target. Compare the actual cited studies and limits before assigning severity. The simulation language in reading-output.md lines 257–262 and the derived-kind rule at 289–295 both matter. A shared label can follow that rule while giving an overly broad impression of what the cited simulations measured. A successful arithmetic check alone cannot establish the proposed finding.

The ordinary binary row lists the Mammen logit t option. Rademacher changes only the multiplier. Require the expected separate band status, stable point labels and matching limits by estimand before interpreting missing frame metadata. The band object and a frame row have distinct scopes. The script stops on an uncaught refusal, so missing later records remain open.

## GO for r-cluster-fold

Plans `cf92cb82320e713d6950d8f5bf884b74cd15d152`. The historical B2 entry identifies scratch p4. The current driver reproduces the pinned clustered_report input order, adaptive candidates, preprocessing and FAST_KWARGS. V=5 changes only the requested outer count relative to V=4. Preserve the reconstruction label. Neither rounded historical discrepancy is a required result.

The stored curves already incorporate fold weights. For J cluster sums the unordered pair outer products total J times the centered sum of squares and cross-products. Dividing by J−1 therefore gives J times the sample covariance. Summing within validation folds and dividing by 400 squared matches the declared clustered rule. Pooling all 40 equal-size clusters reproduces the old equal-share calculation. Both old-error controls may track each other because the difference curve equals the ATE curve. They check two outputs of one failure mechanism.

Check two ordered records, 40 cluster vectors each, intact validation groups, each partition including the derived estimate, complete matrix and diagonal agreements, point and curve identities and both quadratic forms. Require both retired errors above 0.1% separately in each case. A weak control or discrepancy can exit zero. Read warnings, support and inference independently. No current support or coverage conclusion follows from the historical label.

Both arms have distinct output paths, isolated interpreter calls, 180-second limits, process-group cleanup, memory guard and snapshot capture. The R output directory already exists. The C arm passes the library root and checks library cleanliness. Retain environment, status, stderr, timing and all records including partials.
