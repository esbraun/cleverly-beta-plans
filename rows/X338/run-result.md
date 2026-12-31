# X338: result of the declared run

Run at cleverly-tmle ba043e62 on 2026-12-31, 8 shards on cloud machines. Read by the gates and the red-cell rules that were fixed before the run. **All 58 gates pass, the stop on ordinary losses is clear, and no conflict arises.** The tables are in `tests/canonical/msm_cumulative_bound/` of cleverly-tmle, and the study's page there reads them.

## The run

| Shard | Draws | Failed draws, all of Rare | CPU-hours | Hours |
| --- | ---: | --- | ---: | ---: |
| 1 | 52,000 | 150, 352 | 14.55 | 3.67 |
| 2 | 52,000 | 501, 858 | 19.41 | 4.90 |
| 3 | 52,000 | 1195, 1323 | 15.91 | 4.02 |
| 4 | 52,000 | 1667, 1690, 1764, 1864, 1901 | 16.80 | 4.43 |
| 5 | 52,000 | none | 13.50 | 3.40 |
| 6 | 52,000 | 2516, 2517, 2639, 2805 | 15.15 | 3.82 |
| 7 | 52,000 | 3024, 3112, 3382, 3387, 3485, 3498 | 15.53 | 3.91 |
| 8 | 52,400 | none | 21.94 | 6.21 |

In all 132.8 of at most 200 CPU-hours. Shard 8 used the second allowance. The final check read every record of every shard: the failures are exactly the 21 draws of the [list](rare-failures.md), and each listed draw failed. The archive of shard 8 held the `shard.json` of its start. The finished one, pushed beside the archives, took its place for the merge.

## The numbers

| Streams | Withheld | Coverage at the bound | Coverage at the small bound |
| --- | --- | --- | --- |
| C1 to C9, I8 | .9984 to 1 | .175 to .866 | .944 to .955 |
| S1 to S4, N1, N2, O | 0 | .942 to .953 | .942 to .953 |
| E1 | .579 | shown .932, withheld .926 | shown .940, withheld .949 |
| E2 | .383 | shown .945, withheld .937 | shown .951, withheld .949 |
| Mix | .625 | shown .917, withheld .892 | shown .959, withheld .966 |
| Rare (no gate, 3,979 fits) | .979 | shown .412 (85 fits), all .808 | shown .400, all .899 |

O loses 1 of 80,000 intervals over its five coefficients, against a stop at 1%.

## What needed a judgement

- **Shown intervals of the controls.** 31 of 160,000 are shown: 4 in C1, 1 in C2, 26 in I8. 12 of them miss (3, 1 and 8). At the small bound 10 of the 31 miss, so most are thin draws and not the bound's doing. The pilot showed the same (3 of 6 in C1, 5 of 13 in I8). The page states the counts.
- **Rare.** The 85 shown intervals cover .41, and as badly without the bound. Few followers give a standard error about a third of the real spread. The rule compares two spreads that are both too small, so it can't see this. It is outside this row's claim. The page names it as a limit.
- **The cost near the cuts** is as expected by the owner's decision.

## Since the run

Main moved by 68 commits. At the merge (cleverly-tmle 3988e27d) the first 10 draws of each stream, both arms, give the committed values.
