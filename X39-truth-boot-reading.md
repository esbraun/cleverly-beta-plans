# X39 truth_boot pilot reading (cloud, 2026-10-16)

Run: all 92 `truth_boot` parts (3453 to 3544) at cleverly-tmle 67ac67df, key `5d027b5d30711c10cb22`,
400 replicates per scenario, B = 199. Parts: `_x39/cloud-truth-boot-parts.zip`. Full reading:
`_x39/impl/truth_boot_reading.txt`. No replicate failed and no refit dropped.

## Verdict

| study | gated bootstrapped truth rows | R from the ladder |
| --- | --- | --- |
| S3 (SDR) | 42 | 1,200 |
| S1 (binary LTMLE) | 26 | 1,200 |
| S2 (categorical LTMLE) | 36 | none, stop |

## The S2 stop

Gated rows under 0.935 at 400 replicates:

| scenario, n | row | coverage | Wald, same replicates | lower miss | upper miss |
| --- | --- | --- | --- | --- | --- |
| categorical_k5, 116,000 | ate[mix vs mixlast] BCa | 0.9150 | 0.9350 | 0.0475 | 0.0375 |
| categorical_k5, 116,000 | ey[mixlast] BCa | 0.9225 | 0.9350 | 0.0350 | 0.0425 |
| categorical_k5_static, 124,000 | ate[high vs low] BCa | 0.9325 | 0.9125 | 0.0425 | 0.0250 |

Diagnosis (scratch scripts tb2.py and tb3.py, numbers in SE units of the IC SE):

| quantity | categorical_k5 mix rows (S2) | same rows, SDR (S3) |
| --- | --- | --- |
| sd of (estimate − truth)/SE | 1.06 to 1.11 | 1.07 |
| BCa half-width / SE, mean | 2.07 to 2.09 | 2.06 to 2.08 |
| BCa centre shift / SE, sd | 0.28 to 0.31 | 0.25 to 0.32 |

1. The true sampling sd is 6 to 11% above the IC SE on the rows that differ only at the last node.
   The bootstrap spread follows the IC SE. The BCa half-width is 2.07 SE, and 1.96 × 1.11 = 2.18
   would be needed.
2. At B = 199 the BCa endpoints are order statistics near the 5th of 199. Their Monte Carlo noise
   moves the interval centre with sd ≈ 0.28 SE. With t sd 1.11, the predicted coverage is
   Φ-based 0.930, against 0.938 without the centre noise.
3. The two causes add. Both tails miss, so skew is not the cause.

S1 and S3 pass, so no code defect is indicated. The S3 SDR fits of the same law show the same
pattern, smaller.

## Options (for Eric)

| option | what changes | cost |
| --- | --- | --- |
| bootstrap-t | add a studentized (bootstrap-t) interval; its t* spread carries the variance gap (research part 1, rank 2) | code change in an experimental option, then rerun the truth_boot pilots (~92 CPU-h cloud) |
| label shortfall | keep BCa, report the categorical_k5 mix rows as measured shortfall (RM42b rule), gate the rest | none |
| raise B | B = 999 removes most centre noise; not the variance gap | about 5 times the bootstrap study cost |
