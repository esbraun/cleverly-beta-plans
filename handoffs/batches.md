# Batches of S3 and S4 audit rows

Rules: [guide/process.md](../guide/process.md#batches-of-small-audit-rows). Order is priority: wrong
numbers, labels and refusals first, evidence pages last. S1 and S2 rows come before all of them.
Each row's scope is `rows/<ID>/scope.md`.

Each batch is one file, `handoffs/batches/<letter>.md`, which holds its rows, shared files, owner and
status. `python tools/tracker.py` prints them as a table, and `--free` the ones to claim. To claim
one, set `owner:` and `status:` in its file.

Batches that share a file, by their scopes, merge in letter order, and the later one builds on the
earlier one's branch: `_support_rows.py` and `support_dispositions.py` C, K, L; `_support.py` and
`inference/results.py` B, I, J; `study.py` D, E, J; `assessment.py` B, E, J; `methods.py` E, G;
`ctmle.py` and `crossfit.py` E, H; `causal_data.py` and `survival/engine.py` D, H;
`dose_response.py` B, H; `tmle.py` D, G; `estimators/base.py` A, I. A, B, D and F share none with
each other, so they can start together.

On their own, before the batches, because they may change a fitted result, a label's rule or a
statistical rule. Claim these in `rows/<ID>/row.md`.

1. X228 (critical value of repeated bands; X151 carries the fix).
2. X200 (order of the adjustment columns in exposure ranking).
3. X301 (Riesz sieve growth, which can change when an interval is withheld).
4. X210 (the joint band control).
