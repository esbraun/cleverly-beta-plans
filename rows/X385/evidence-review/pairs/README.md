# The pair rule at 36abfc21: review and registered readings

Independent review, 2027-01-01. **Clear, with one minor for the build.** The rule is sound, and every gate of both registered studies holds. It is too wide where the plans part at an earlier visit, which row X430 took up (closed for its small gain).

## Review

- My own screens through the public API ([screen_pub.py](screen_pub.py), draws 0 to 999 with fresh seeds) meet all lines. Examples: differences that the rule gives back cover 138 of 138 on the event route and 129 of 129 at the last visit.
- **Withdrawn major.** I read the visit-1 group and the full level as one error counted twice, and asked for the larger of the two. The [counterexample](../../ratios-pairs-repair-report.md) shows why that is wrong: the same follower can stand for two groups of people. I ran both of its scripts here with the same numbers. The sum always covers the union, the maximum does not. The amounts of `36abfc21` stay.
- **Minor.** A median over splits keeps the mark of a restored pair only when all splits were restored. It must keep it when any was, so that a later transform is withheld. This changes no amount and no reading below, since each fit there has one split.
- **Limit, safe.** A pair stays withheld when the whole last visit of one mean shows one value.

## Registered draws of differences

[compare.py](compare.py) sets 1,953 pairs of `correlated-contrast-interval` on `91b14ccb` against `36abfc21` ([every moved interval](moved.out)). No interval is lost and none is shorter. `policy_pair/1955`, the one that December's rule withheld, is back and covers. All 107 checks across the study's 144 rows hold on the frozen table, on December's and on this one. Against the recorded run, where this pair had an interval, it is 23.4% longer.

| cell | pairs | moved | largest length ratio |
| --- | ---: | ---: | ---: |
| `subset_pair` | 26 | 16 | 1.0001 |
| `empty_side` | 38 | 19 | 1.0003 |
| `two_ways` | 290 | 75 | 1.009 |
| `low_correlation` | 770 | 735 | 1.004 |
| `half_hidden` | 828 | 828 | 2.19 (median 1.71) |

`half_hidden` is the price of the sum: the full level holds about the same amount as the visit-1 groups that stay outside it. Its intervals already covered .9998. It has no gate on length.

Hazard draw 772 keeps its bands and its members. The interval of `rule vs never` at visit 3 goes from [-.511, -.237] to [-.516, -.233].

## Registered draws of ratios

All 22,935 remaining keys of `policy-ratio-interval` were read on `36abfc21` with [runner.py](../../evidence/ratios-pairs-build/runner.py), and no fit failed. A lost interval counts as a miss. Every gate of the ten laws holds ([all numbers](ratio-gates.out)).

| law | level hits read | newly withheld | coverage before | coverage now | mean log length before | mean log length now | median length ratio of the hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `empty_shared` | 2,407 | 0 | .975 | .985 | .919 | 1.023 | 1.23 |
| `shared_event` | 2,114 | 2 | .982 | .981 | 4.350 | 5.070 | 1.31 |
| `natural` | 1,458 | 0 | .970 | .970 | 1.820 | 1.820 | 1.00 |
| `shared_rare` | 605 | 0 | .983 | .983 | 2.548 | 2.548 | 1.00 |
| `two_ways` | 295 | 0 | .957 | .957 | .353 | .353 | 1.00 |
| `empty_side` | 91 | 0 | .993 | .993 | .074 | .074 | 1.00 |
| `early_event` | 55 | 24 | .973 | .967 | 2.760 | 2.733 | 1.01 |
| `two_parts`, `hidden_side`, `regimens` | 0 | 0 | | unchanged | | | |

The 24 and the 2 intervals all covered. In the draws that I opened, nobody left at risk at the last visit of `adapt` had the event, which is the limit above.

`prior` in the output is the committed table. Without the exception for pairs this row would have withheld 7,025 of these intervals, and with it 26.

## For the ledger and the two study pages

Both studies predate X385. Their verdicts stand on the numbers above, so neither reruns.
