# X334: what the new interval does to the registered studies

Read at `d68f6ab2`, 2026-12-29. 40 of the 85 studies with a contrast that could change are scanned. The scan goes on, so the table of studies is not final.

## Result

**Blocker, in the rule.** The added variance is much too large at registered laws where the interval without it is right. In `hazard-time-varying-multinode` the calibration cells turn red, and its rows G63.multinode are `supported`. Plan section 2a.4: a confirmed red verdict at a `supported` row stops the merge.

First 200 replicates of three calibration cells, 2,000 rows, three nodes, risk at the last visit about .54 under the rule and .86 under "never" ([contrast_probe.py](evidence/contrast_probe.py)):

| cell | SE over SD, nothing added | SE over SD, new rule | limit | coverage, normal interval on the curve | coverage, new rule | draws with an added part |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `multinode_rule` | 1.00 | 1.44 | 1.07 | .94 | .99 | 99.5% |
| `multinode_policy` | .99 | 1.27 | 1.07 | .96 | .99 | 95% |
| `crossfit_policy` | .96 | 1.24 | 1.07 | .94 | .99 | 97% |

The Monte Carlo error of the mean factor (1.46, 1.31 and 1.32) is .02, so more replicates cannot save the verdict. The interval is not wrong in coverage. It is about 1.3 to 1.5 times as long as it should be. The code does what plan rev 15 says.

Two primary rows of the same study are over their limit of 1.20 too on 20 replicates: `rule vs never` at t = 3 with a factor of 1.41 and `policy vs never` at t = 3 with 1.30. The factor falls slowly with the sample: 1.14 at 8,000 rows for `multinode_policy`.

## Which part causes it

The added part with one piece of the rule left out, first 40 replicates ([ablate_added.py](evidence/ablate_added.py)). The figure is the mean of the new SE over the SE of the curve.

| left out | `multinode_rule` | `multinode_policy` |
| --- | ---: | ---: |
| nothing | 1.51 | 1.34 |
| the cuts over full weights | 1.16 | 1.04 |
| the sum of the nodes as SEs (summed as variances) | 1.24 | 1.20 |
| both of these | 1.10 | 1.02 |
| the cuts by prediction | 1.50 | 1.34 |
| the cuts in which every follower has the event | 1.00 | 1.00 |

With a risk of .86, the 3 to 11 followers with the largest full weights often all have the event by chance. The rule then reads a hidden part at the exact limit for m rows, on the largest weights of the sample. With three nodes, two levels and two signs there are many such cuts, the largest counts, and the nodes add as SEs. A rare outcome is the mirror case: a high risk of no event.

This is not a proposal to drop a piece. The cuts over full weights and the sum as SEs each repaired a coverage failure (plan section 2a.3, and the cell `two_stochastic`). A repair must keep those.

## Why no earlier check saw it

- The searches of the plan looked for coverage under .93. They had no limit on length at a law without a hidden part.
- The length cells of the new study have one node (`hidden_side`, `two_ways`). `policy_pair` has two nodes and a rare outcome.
- The audit of plan section 5 found the cells that can turn, and left the reading to the refits.

## Other studies scanned

[registered-margins.csv](evidence/registered-margins.csv) gives, for each contrast on the new rule, the mean factor that turns its verdict and the factor on 20 replicates ([contrast_margins.py](evidence/contrast_margins.py)). 154 groups in 12 studies take the new rule. Outside the study above:

- Open, too close to call on 20 replicates: `long-horizon-categorical-ltmle` `mix vs mixlast` at k = 5, in sample and cross-fitted (1.15, turns at 1.17), `hazard-mtp` `gaussian_classifier` at t = 1 (1.07, turns at 1.16), `hazard-time-varying` `up vs natural` at t = 1 (1.05, turns at 1.17).
- The full refits of `canonical-ltmle`, `canonical-ltmle-crossfit` and `deterministic-regimes` moved no verdict.
- The other groups have a factor far below the one that turns them.

A full refit of every listed group would take about 157 core-hours for the first 12 studies. Only a draw that misses under the normal interval can change a coverage verdict, because the new interval contains it. So after a repair: refit those draws for the coverage gates, and use the factor of a prefix of the draws for the gates on the SE.

## What a repair must show

1. The three cells above back in the band of .93 to 1.07, and the primary rows under 1.20.
2. Every law of the searches in section 2a.3 and all 15 cells of `correlated-contrast-interval` as good as now. The seven floor cells are the ones at risk.
3. A length limit at laws without a hidden part, with several nodes and with a high and a low risk. It belongs in the plan's search and as a cell of the study.
4. `correlated-contrast-interval` runs again, since its result would describe a rule that no longer ships. Its run at `d68f6ab2` passed all 15 cells and the four primary gates. It is registered on the branch of this thread, not in PR 1361.
