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

## Design review (Opus medium, 2026-10-21) and changes

| finding | change |
| --- | --- |
| The `truth` kind alone read S1 R 3,000. Pooling lowered it to 1,200 after the S2 stop. | S1 primary is declared at 3,000 (about 31 CPU-h more), so no R was lowered after a reading. S2 keeps the pooled 2,000, disclosed above. |
| `pool.py` did not filter the `truth` kind to the declared n | Fixed. The stale S1 `binary_k5_msm` stream at 48,000 is dropped. R is unchanged (S1 26 rows, 1,200). |
| The bias families keep 2,000 with no stated reason | The ladder reads 1,000. The declared 2,000 stays because it was fixed before the reading. It costs about 19 CPU-h more. |
| Docstrings said "provisional", and no test pinned R | Fixed on cleverly-tmle `claude/project-thread-qy2g99` (83e4e508). |
| S3 calibration takes R 16,000 without the diagnosis that plan section 5.3 requires | Diagnosis below. The R is Eric's decision. |

With S1 primary at 3,000 the total budget is about 1,222 CPU-h.

## S3 calibration diagnosis

Plan section 5.3 says that raising R to pass a miscalibrated arm "would buy a pass". Such an arm
reads red. Without the four low arms, the S3 family passes 0.963 at R 8,000.

| cell | LTMLE (S2) SE ratio, coverage | SDR (S3) SE ratio, coverage |
| --- | --- | --- |
| respond_vs_ref__k4 | 0.998, 0.946 | 0.961, 0.931 |
| policy_vs_ref__k4 | 0.980, 0.944 | 0.972, 0.937 |
| policy_vs_ref__k5 | 0.982, 0.942 | 0.964, 0.936 |
| static_contrast__k5 | 0.949, 0.935 | 0.954, 0.936 |

Source: merge2.log lines 425 to 494. Each cell has 3,200 replicates, and the SE-ratio SD is about 0.012.

1. `static_contrast__k5` is low under both estimators. The plan predicts this coverage loss at
   2 n_kappa (about 3 × 0.0043). It is a property of the law, not of SDR.
2. The other three arms are lower under SDR by 0.008 to 0.037 in ratio, which is 1 to 2.2 SDs. The
   SDR influence-curve SE is slightly short on categorical contrasts at k 4 and k 5.
3. Every low arm's SE ratio and coverage lie inside the gate margins [0.93, 1.07] and [0.92, 0.98].

| option | R | CPU-h | effect |
| --- | --- | --- | --- |
| plan rule | 8,000 | about 173 | A low arm that fails reads red and is diagnosed under section 5.6. |
| largest feasible | 16,000 | about 345 | Declared family pass probability 0.851. |
