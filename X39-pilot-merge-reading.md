# X39 pilot merge reading (cloud, 2026-10-21)

Run: `python -m tests.long_horizon_pilots merge` at cleverly-tmle 67ac67df into root
`5d027b5d30711c10cb22`. Sources: row 41 (`636895db5b5d6b0ea621`), `c66e0eb60813e687347c`,
`9c961e090d2b7c4c41e0` and `5e36a688467681c81277`. Each foreign kind passed `check --rtol 1e-9` at
this head first (`_x39/impl/equiv_local2.log`, `_x39/impl/equiv_old_roots.log`). Full reading:
`_x39/impl/merge2.log`. No replicate failed in any kind, and no bootstrap refit dropped.

## Declaration

| family | S1 | S2 | S3 | source |
| --- | --- | --- | --- | --- |
| interval calibration (F2 with the C1 cells) | 6,000 | 14,000 | 16,000, declared family pass probability 0.85 | `_x39/impl/f2_by_R.log` |
| primary truth rows (Wald and BCa) | 1,200 | 2,000 | 1,200 | `_x39/impl/truth_pooled.log` |
| truth_msm rows | 1,200 | n/a | n/a | merge2.log |
| simultaneous band | 4,000 (Wald curve) | 2,000 (bootstrap band) | n/a | merge2.log |
| bias families | 2,000 (declared; the ladder reads 1,000) | 2,000 | 2,000 | merge2.log |
| overfitting, root-n, reporting | as declared | as declared | as declared | merge2.log |

## Stops and how each was read

| stop in merge2.log | reading |
| --- | --- |
| S2 `truth` (Wald, 26 rows), lowest row 0.9175 at 400 replicates | The `truth` and `truth_boot` pilots draw independent replicates of the same Wald rows. Pooled, each S2 Wald row has 800 replicates and the S2 ladder reads 2,000. The lowest pooled S2 row is 0.935. The pooled reading also gives S1 1,200 and S3 1,200. |
| S2 `truth_boot` (36 rows) | Resolved earlier by the 800-replicate categorical_k5 extension (`X39-truth-boot-reading.md`). The pooled reading includes it. |
| S2 `band` (influence-curve band, 0.920) | Superseded by plan rev 4.4: S2 gates the bootstrap band. `band_boot` reads joint coverage 0.9600 and R 2,000. The influence-curve band reports at 0.9122. |
| S2 `f2` alone, S3 `f2_c1` alone | Superseded by the combined F2 reading over the current cells. |
| S3 combined F2 (k 32) | No R up to 16,000 reaches 0.95. Under the sizing rule (largest feasible R, declare the probability), S3 takes R 16,000 at family pass probability 0.851. The four low arms are categorical SDR contrasts at k 4 and k 5 (coverage 0.931 to 0.937, SE ratio 0.954 to 0.972). The mean S3 coverage is about 0.945. |

The pooled truth reading was made after the `truth` stop. It sizes R only and is disclosed here.
The primary study gates.

## Budget

Cloud CPU-h from the cost model (`_x39/impl/budget.py`, `_x39/impl/budget_declared.log`):

| item | S1 | S2 | S3 | total |
| --- | ---: | ---: | ---: | ---: |
| calibration cells | 23.0 | 239.6 | 345.5 | 608.1 |
| primary | 20.5 | 200.3 | 156.2 | 377.0 |
| band (S1 Wald curve at 4,000, S2 bootstrap at 2,000) | 5.9 | 86.7 | n/a | 92.6 |
| other property cells (rev 4.4 provisional) | | | | 113.7 |
| **total** | | | | **about 1,191** |

On one 4-core cloud container this is about 300 h. Parts can run in several cloud threads at once.
