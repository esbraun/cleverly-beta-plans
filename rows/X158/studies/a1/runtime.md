# X158 A1 runtime

Measured 2026-12-07 on the 4-core dev machine (shared with other jobs), cleverly-tmle `192fddd6`,
one BLAS thread per process. Seconds per fit are wall-clock for the whole driver fit (library
fit plus the driver's records); "library" is the `DoseResponseTMLE.fit` call alone.

## Timed chunks: 20 fits per cell, 2 processes at once

Load average 8 to 10 on 4 cores during the run, so these are contended figures (the library
alone ran 2.3 to 2.5 times review 3's 1.5 to 1.9 s at n = 2,000). No fit refused.

| cell | fits | refused | s/fit | library s/fit | R | core-hours |
| --- | --- | --- | --- | --- | --- | --- |
| alarm-a-2000 | 20 | 0 | 6.61 | 4.50 | 4,000 | 7.34 |
| alarm-a-4000 | 20 | 0 | 14.99 | 9.82 | 4,000 | 16.65 |
| alarm-a-1000 | 20 | 0 | 1.79 | 1.31 | 1,600 | 0.79 |
| alarm-b | 20 | 0 | 7.09 | 5.25 | 1,600 | 3.15 |
| alarm-a-lin | 20 | 0 | 4.04 | 2.65 | 1,600 | 1.79 |
| twin | 20 | 0 | 6.52 | 4.38 | 1,600 | 2.90 |
| contrast | 20 | 0 | 7.93 | 6.03 | 4,000 | 8.81 |
| dial | 20 | 0 | 2.22 | 1.56 | 4,000 | 2.46 |
| contrast-pilot | (contrast's rate) | | 7.93 | 6.03 | 1,000 | 2.20 |
| **total** | | | | | 23,400 fits | **46.1** |

## Smoke step: 2 fits per cell, one process, lighter load

The library times here match review 3's (1.8 s at n = 2,000, 4.1 s at n = 4,000), so this is
close to an uncontended core.

| cell | s/fit | library s/fit | core-hours at R |
| --- | --- | --- | --- |
| alarm-a-2000 | 2.76 | 1.81 | 3.06 |
| alarm-a-4000 | 7.43 | 4.07 | 8.26 |
| alarm-a-1000 | 0.82 | 0.54 | 0.37 |
| alarm-b | 2.60 | 1.77 | 1.16 |
| alarm-a-lin | 1.56 | 1.01 | 0.69 |
| twin | 3.09 | 1.85 | 1.37 |
| contrast | 3.72 | 2.58 | 4.13 |
| dial | 1.01 | 0.71 | 1.12 |
| contrast-pilot | 3.72 | 2.58 | 1.03 |
| **total** | | | **21.2** |

## Budget

About 21 core-hours on uncontended cores (the declaration expected 25 to 28) and up to about 46
on a contended machine. The driver adds about 1 s per fit at n = 2,000 and 3.4 s at n = 4,000
(the true-`g` re-target and the node arrays). `alarm-a-4000` is the largest cell (39% of the
total). At 200-replicate chunks, the run is 132 chunks plus the pilot's 5; the slowest chunk
(`alarm-a-4000`) takes about 25 to 50 minutes.
