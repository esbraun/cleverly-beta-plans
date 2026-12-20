# X148-F7 challenge of the clustered fold discrepancy

Hold for coordinator release. This is a fixed arithmetic challenge to the two
[original records](../runs/R/cluster-fold.jsonl). Keep the original probe, records
and decisions intact. Pin cleverly-tmle `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
No study, sampling inference, pilot, new law, seed search, or coverage claim.

## Runs and readout, locked before the challenge

1. Literally repeat [cluster_fold.py](../probes/R/cluster_fold.py), V=4 then V=5,
   using [the original brief](R-cluster-fold.md). Expect two discrepancies if the
   original calculation omitted a real variance correction. It is a reconstruction
   of the promoted finding and its V-only variant. Historical scratch p4 remains unavailable.
2. In another isolated interpreter run [fold_challenge.py](../probes/R/fold_challenge.py).
   It reads both packets, compares all literal fields and numbers, and reuses only
   the original fixture for two fresh fits. Same frame seed 3, fit seed 0, 40
   clusters of ten rows, arm means and ATE, four then five folds. Compare saved
   cluster labels, sums, points, variances and covariance with the first run. Read
   all warnings and both packets’ support and inference fields.

The primary test checks the pin’s two-stage variance convention. Compute the raw
3×3 matrix B with centered outer products of stored cluster sums within folds,
multiplied by J_v/(J_v−1), summed and divided by 400². For each arm a use the
untruncated fitted out-of-fold treatment probabilities, clip the treated column
at the fit's g bounds and form the control complement. Put h=1/g_a in arm a and
zero elsewhere. Check unit weights and treatment variation within clusters. Sum
h² by cluster to t_j. Compute C=(Σt_j)²/Σt_j² and R=(Σt_j)²/Σh⁴. ATE and the
exact-gradient difference each take the smaller of the two C and the smaller
of the two R. Use b=2.4207294103470627 (`src/cleverly/_inference_status.py:204–209`)
and m=1+(2+b)/max(C,1.01) for each estimate. Verify records and counts separately.
No reported variance or leverage field supplies the oracle.

Require the public matrix to equal B_ij √(m_i m_j) in all entries, with its
diagonal equal to each stored variance. Verify the two-name selection too. Require
the difference variance to equal m_diff times the raw arm submatrix quadratic
form with d=(1,−1), and equal the fitted ATE variance. Check the difference point,
row curves and raw zero identity. All numerical comparisons retain absolute error
≤ 1e−15 + 1e−12 times the absolute reference. Require both retired global centering
controls to miss by >0.1% even after correction. Removing all scaling or just
the within-cluster allowance must move each applicable variance by >0.1%.

Assess the documentation separately. Compare dᵀ covariance(arm means) d to the
reported difference variance at the same tolerance. Also record (1,−1,1) as a
quadratic form on B and the public three-name matrix. An unequal two-name result
despite agreement with the two-stage calculation challenges the wording “read
from the same matrix” in `docs/technical-reference/inference.md:445–446`.
It cannot by itself show a regression of the original diagonal and direct
contrast identities or a coverage defect. Do not assume a derived support label
from the fitted ATE. Compare the three fitted labels and the derived label separately.

Require two records per part in V order, the same three original negative checks
and no new failures in the literal repeat. Require all challenge checks and controls
true for arithmetic clearance. A failed comparison, failed control, unexpected status,
warning, missing row or other exception requires adjudication. Keep both V decisions
separate. No retry to change a result.

## Mechanical release

On one unused private 8 vCPU, 32 GiB GCP Linux worker, one-hour lease, after
coordinator budget, prior-start and namespace checks, run from the audit directory
at the approved full detached plans SHA in REV. Require the original records, both
drivers, this brief and the following dispatcher entries in that checkout.

```bash
r-fold-challenge)
    one r-fold-repeat runs/R/fold-repeat 180 -I probes/R/cluster_fold.py
    test "$(cat runs/R/fold-repeat.status)" = 0
    one r-fold-challenge runs/R/fold-challenge 180 -I probes/R/fold_challenge.py
    test "$(cat runs/R/fold-challenge.status)" = 0
    ;;
```

```bash
bash briefs/short.sh r-fold-challenge "$REV"
```

Locked Python 3.13 dev environment, src only, one thread per native pool.
Expect about six seconds per part from the original timing. Cap each part at
180 seconds, with the supervisor's 3 GiB host availability floor. Keep the
session active with foreground polling every few minutes until completion.
Verify private per-host backups and SHA-256 sidecars for environment and both
parts. Retain `runs/wave-r-fold-challenge.txt` and
`runs/R/{fold-repeat,fold-challenge}.{jsonl,status,stderr,time}`.
Require both pins, both statuses zero, wrapper exit zero and
`finished r-fold-challenge`. The coordinator receives, verifies and pushes
checkpoints and partials to the assigned plans branch as they arrive. After
interruption inventory uploads and recover partials from the last verified
checkpoint. Only the coordinator may dispatch a proven never-started part on
an unused worker. Preserve started or ambiguous parts, timeouts, memory stops
and incomplete packets on hold. No overwrite, library edits or runner judgment.
