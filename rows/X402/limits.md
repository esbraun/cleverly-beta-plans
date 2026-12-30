# X402: limits for the final test of the candidate rule

Written on 2026-12-30, before any draw of the final test. The trial draws used seeds under 20,000. The final test uses seeds from 500,000, 1,000 fits a cell, on the cells of [cells-final.txt](probes/cells-final.txt).

**Candidate G** (`G` in [pieces.py](probes/pieces.py)). The variance of the fold-centred curve times a factor of each arm, `(1 + B) rho / kappa`, combined by the residual shares; never less than main's variance; Student t with at most `kappa * count` degrees of freedom. The interval is withheld when an arm has fewer than 5 such degrees of freedom.

| limit | cells | passes when |
| --- | --- | --- |
| 1. Repairs the fault | the first 12 cells, each estimand | the shown G intervals cover at least .93, and the mean G variance is .85 to 1.35 times the simulated variance |
| 2. Does not hurt supported fits | the four `bin` cells with fold evaluation, supported fits only | no supported interval is withheld; mean width at most 1.10 times main's; coverage at least .93 |
| 3. Does not widen sound fits | the last 4 cells (20 rows or more of each arm in a fold; 15 clusters or more) | mean width at most 1.03 times main's, coverage at least .93 |
| 4. Does not withhold sound fits | every cell where main covers at least .94 | at most 1% of main's intervals withheld |
| 5. Never narrower | every fit | G's variance is at least main's |

The `wrong` cell and the ratio cell are read but not gated: the first has a biased estimate at this size that no interval can repair, and the second repeats a gated cell on the log scale.

**What the result decides.** All limits met: plan the change. Limit 1 fails only in cells with fewer than 2 rows of an arm in a fold on average: withhold there, and test that form on new seeds. Limit 2, 3 or 4 fails, or limit 1 fails elsewhere: no change of any interval, and the row closes with a documented limit.
