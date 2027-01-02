# X418 independent plan review
**Verdict: do not close. Replan as one line for all clustered fits.** 2027-01-01. Plan rev 1 at `b1f6b45f`, library `d78172a3` (the repair of X413).

One number, 20 effective clusters, does as well as the 628, and it is the line that point estimates already have. In code it is one expression: `_readings.py:229` reads `(estimate.estimand_floor or 40) if longitudinal else 20` and becomes `20`.

## Why the plan's comparison misleads

The plan counts misses without a caution: 49 today, 139 with a line of 20, 190 with none. Those counts have different denominators. A correct 95% interval misses one time in 20, so 955, 2,116 and 2,823 unmarked rows would miss about 48, 106 and 141 times with nothing wrong. As coverage, its own screen reads 0.949, 0.934 and 0.933. X413's line for a caution is an interval that could cover under 0.90.

An "oracle" that marks only the misses, and single draws that miss, say nothing about a rule. Every rule misses in 5% of draws.

## What 6,380 fits show

The plan's screen was run again with other seeds: its 8 designs, both fold schemes, equal and unequal clusters, 8 to 39 clusters, 40 draws per cell ([script](evidence/plan-review/screen2.py), [counts](evidence/plan-review/lines.py), [output](evidence/plan-review/lines.txt)). Rows with any other caution are left out.

| effective clusters | rows | coverage |
| --- | --- | --- |
| under 9 | 4,593 | 0.956 |
| 9 to 15 | 7,378 | 0.946 |
| 15 to 20 | 5,043 | 0.950 |
| 20 to 30 | 11,249 | 0.944 |
| 30 to 39.5 | 14,606 | 0.939 |

| rule | rows it leaves unmarked | their coverage | rows marked for clusters alone | their coverage |
| --- | --- | --- | --- | --- |
| 628 floors | 1,830 | 0.950 | 41,039 | 0.944 |
| one line at 20 | 25,855 | 0.941 | 17,014 | 0.950 |
| no line | 42,869 | 0.945 | 0 | |

- Today the caution sits on 96% of the otherwise clean rows, and those cover 0.944. Under the owner's rule these are false alarms.
- Once few followers and the other reasons are marked, the number of clusters adds nothing in these designs. This answers question 1 of the scope for every kind it names: arm means, static and rule contrasts, stochastic means (0.947), competing risks (0.940), cross-fitting, and the identity projection (0.968).
- Of 148 targets with 60 rows or more, 4 read under 0.90, the lowest 0.868 in 76 rows and the largest group 0.895 in 200. Reads like these are expected from that many small groups, but 40 draws cannot rule out a weak cell.
- Nothing else hangs on the floors. With every floor set to 3, all estimates, intervals, reference distributions, other cautions and bootstrap limits of five fits are equal ([floorless.txt](evidence/plan-review/floorless.txt)).

Why the floors came out so high: their study counted a withheld interval as a loss (28 of 81 floors of 40 rest on that alone), and it ran before few followers had a caution. Both are now told to the user directly.

**Why 20 and not none.** These laws show no need for a line. Point estimates do: their committed cells fall to 0.88 at 10 clusters. One sentence for every clustered fit is simpler than an exception for panels.

## What the amended plan holds

1. **Rule.** `few_clusters` fires under 20 effective clusters, or under 15 design degrees of freedom, for every clustered fit. The bootstrap column of a panel fit uses the line of a point fit ([X413, answer 7](../X413/build-answers-3.md)). Estimates, intervals, withheld intervals and reference distributions stay.
2. **One confirming study**, because a new threshold needs one (guide/cautions.md, section 4) and the committed rows hold no cautions. On Google, with the declaration reviewed before the first draw:
   - the 8 designs, plus three visits with three levels and stochastic plans, and the log and logit projections; both fold schemes; equal and unequal clusters; 20, 30 and 40 clusters; 1,000 draws per cell. About 10 CPU-hours at 0.28 seconds per fit. Time the projections first.
   - The gate is X413's for protection: in each target with 1,000 unmarked draws or more, pooled over the two size laws, the one-sided exact 95% lower limit of coverage is at least 0.87. With fewer, unmarked misses are at most 0.04 of all draws. State the chance that all targets pass.
   - Declared in advance: if targets fail at 20 clusters and pass at 30, the line for panels is 30. If they fail at 30 too, it is 40. In no case does a table return.
3. **Code.** The change and the deletion of the tables go into [X414](../X414/independent-plan-review.md) (finding 3). The historical floors stay with their studies.
4. **Tests.** A panel fit at 19, 20 and 21 effective clusters. Unequal clusters with 25 in number and under 20 effective: marked. A median over splits inherits the caution of its splits. A fit that misses only its overlap reading still prints "not checked".

The plan is right that a missing overlap reading must not clear anything, that the degrees-of-freedom check stays separate, and that the raw effective count is compared.

Not checked here: log and logit projections, three visits with three levels, continuous shifts and learned rules.
