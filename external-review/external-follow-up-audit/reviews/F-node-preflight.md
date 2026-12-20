# F discrete response localization

**GO for one localization call** at plans `b54398c6f3ec8803b717f0910d611ab187f02194`, library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. I reviewed the brief, probe, dispatcher, saved output and library statically. This is a prediction to test. Preserve the original exit 1.

## Correction to my earlier preflight

I missed the difference between a retained targeted prediction and the value carried to the preceding node. Under the held baseline regimen all rows enter node 1. At nodes 2 and 3, entry requires survival through the preceding node and the assigned arm. A follower must also take the assigned arm through the current node, including rows failing at that node. See `longitudinal/data.py:4921–4950` and `longitudinal/sequential.py:6694–6716`.

The initial prediction uses a 0.5 filler outside the risk set. The pooled fluctuation fits its intercept on followers, but can move the stored prediction on every row (`longitudinal/sequential.py:4196,4687–4729,6517–6522`, `fluctuation/iterative.py:723–743`). At each backward step the recursion sets the carry back to 0.5 outside the next risk set. Its terminal seed is zero. The cause-specific cumulative event adds one for the requested cause, and either cause stops continuation (`longitudinal/sequential.py:3617–3630,5038–5052,6545`, `longitudinal/data.py:3498–3531`).

Thus on rows entering a node the original raw response can differ only before node 3, when the row survives that node and took the other arm. The predicted signed difference there is the next stored targeted value minus 0.5. Such rows have exactly zero clever covariate (`longitudinal/sequential.py:4553`). This predicts unchanged weighted residuals and influence curves. A discrepancy on a follower, after either event, or at the terminal node would contradict this explanation.

## Archive and decision rule

The original helper and JSONL have the same Git blobs at `a3c43851228` and the reviewed revision. Lines 63–66 and 75–78 have identical ordered records, including the controls. The four response maxima in control-first, control-other, treated-first, treated-other order are approximately 0.006061, 0.003820, 0.003272 and 0.007406. Weight, mean and influence errors are zero throughout. Lines 80–81 retain the failed path check and family verdict.

`node_check.py` imports the original fixture and default discrete fit once. It checks both masks from the raw clock and assignment, reproduces each archived error vector within the original 1e-10, and checks the corrected response on all rows. Each regimen must exhibit a discrepancy confined to eligible nonfollowers. The repeated denominator acts on later followers. Incorrect continuation past a competing cause acts on failures before the horizon. A 0.01 change on an actual follower must move a weighted residual. Each control must register per fit. This checks composition given the fitted predictions.

Use `bash briefs/short.sh f-node "$REV"` on the fresh worker. The arm isolates the probe, retains the 240-second limit, available-memory guard, process cleanup and separate backup, and checks status, stderr and source cleanliness. Inspect all 18 records, including every node's follower and full errors, and require all 12 `zero_weight_on_mismatch` values true. Exact zero is logged separately from the automated tolerance check. The start record comes after fitting, so a missing start record cannot establish that a call was never attempted. Any failed condition keeps the discrepancy open. No memory rerun or broader clearance is authorized by this review.
