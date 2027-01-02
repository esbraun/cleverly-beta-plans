# X436: rows of weight 0 still change a longitudinal fit and its checks in five places

Found on 2027-01-02 by a reading of [X432](../X432/scope.md)'s ratio trim repair. Same rule as X421, X422, X423 and X432: nothing that a fit tunes, counts or refuses may read a row of weight 0. Line numbers are those of cleverly-tmle branch codex/x432 at `54e84aa8` plus that repair. The examples were run once and not repeated.

1. **Ratios beside 1** (`longitudinal/sequential.py:3679-3694`, `longitudinal/estimator.py:6284`). A plan that equals the observed law of a mixed column gets ratios one rounding step above or below 1. Extra rows change which of them count as trimmed: in the example 2.1% trimmed and the interval withheld, or none and the interval shown. Likely repair: keep the ratio exactly 1 there.
2. **The finite-sample factor of the SE** (`inference/cluster.py:478-495`, `inference/influence.py:1411-1416`, `longitudinal/estimator.py:7063-7069`) counts rows and clusters of weight 0. In the example the SE moves from .05884 to .05880, and with clusters from .05365 to .05352.
3. **A refusal** (`longitudinal/sequential.py:2974-2983`). With declared treatment chances, 80 excluded followers alone make the fit refuse on its bounds.
4. **Counts** (`validation/longitudinal.py:1009-1046, 1158-1164`, `longitudinal/sequential.py:1181-1200`, `longitudinal/estimator.py:6447`): followers, the range of SDR targets and the overlap shares.
5. **The refutation on a sample** (`validation/_sampled_refute.py:384-390, 420-428`, and its preview at `_planned_refits.py:865`, found in cleverly-tmle PR 1413). It counts levels held only by rows of weight 0 and refuses without need. It also misses a lost combination of two columns whose single levels survive, and then it runs. Likely repair: compare the combinations held by rows with weight.

**Severity.** S3, as X421.

**To settle in the plan**

- Point 2 touches every fit with weights of 0, clustered or not, on the point routes too. Settle first what the factor should count, and which registered studies use weights of 0.
- Say for the point routes whether points 1, 3, 4 and 5 have a counterpart.
- A list of every remaining count, quantile, range, equality test and refusal that reads rows of weight 0, so that this is the last row of its kind.
