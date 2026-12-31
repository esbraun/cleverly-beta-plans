# X413: replace the support label by named cautions

The second of three rows for [cautions](../../guide/cautions.md), which holds the rule (owner, 2026-12-31). Statistical. It can be planned beside X412 and merges after it. Its build starts from a main that has the builds now under way: X352, X385, X392.

## Work

1. Add the cautions with their reason codes and counts, and print them once each. Remove the label from results, summaries, plots, exports, README, guides and notebooks.
2. Carry over every reason in [mapping.md](mapping.md). Check that list against the code again first.
3. Change the text on DR-TMLE, on costs without bounds and on adjusted p-values as the rule says.
4. Update the library's development pages: `method-benchmarking.md` ("Adding a method row", point 6, and "When a study reruns"), `architecture-invariants.md` ("Support labels do not track nuisance learners") and `testing-strategy.md`.

## The numbers

**[The plan](plan.md), section 2, sets the final numbers.** It replaces the count of 20 followers for one visit, and solves the small groups below. This section is the starting point it was given.

Simpler than today where the evidence allows it, and unchanged elsewhere. The user sees the count and, in the detailed view, the threshold.

| count | today | proposed |
| --- | --- | --- |
| clusters, point estimates | 117 floors, 8 to 40 | 20 |
| clusters, longitudinal | 628 floors, 5 to 40 | none of their own, if the next line is confirmed. Until then 40 |
| followers expected among the people who hold half of the weight | none | 20, for one visit and for several |
| people least likely to be treated, up to one expected treated person in all: their share times the outcome range, over the standard error | none | 1 |
| design degrees of freedom, replicate weights | 15 | 15 |
| rows in a cross-fitted arm or level | 20; 24 for ATT, ATC | the same |
| rows in an in-sample arm | 160 | the same, until committed data show that a lower one holds |
| deciding rows of a coefficient or of a policy contrast | several rules; none for `AdaptiveIPTW` contrasts | 24 |
| rows in a dose window; followers in continuous time | 60; 49 | the same |
| events or non-events | 10, near a limit of the outcome model only | 10 in each place that `thin_data` counts |
| rows of an arm, or of the group that centers the estimate, in a fold corrected on its own | none | 10 |
| effective rows that hold the variance (`heavy_tail`) | 64, as a Python warning of longitudinal fits only | 10, continuous outcomes of every estimator |
| largest bias a limit can leave, over the standard error | a limit narrower than studied | a quarter, which costs at most 1 point of coverage |
| columns without cross-fitting | one per 50 rows or 12.5 events | the same, also in longitudinal fits, and four coefficients for the reduced regressions of DR-TMLE (X361) |

The new counts on fits of one visit, 400 draws each:

| law | covers | fires |
| --- | ---: | ---: |
| 4% of people rarely treated, limit of 0.05 set by the user, 6,000 rows | 0.36 | 100% |
| 8% of people rarely treated, declared probabilities, 1,200 rows | 0.64 | 100% |
| the same law reads `supported` today in 36% of samples, and covers 0.10 in those (second review) | | |
| good or fair overlap, 200 and 1,000 rows | 0.95 to 0.97 | 0 to 2% |
| poor overlap, 1,000 rows | 0.98 | 100% |

The last line is the price: poor overlap is marked also where the models happen to be right. These runs used 10 for the expected followers. X413 sets the final numbers.

**Smaller groups.** The closing read found groups that pass the count of 20, because the rest of the sample hides them. The line on one expected treated person was added for them ([small_groups.py](evidence/small_groups.py), 300 draws each):

| law | covers | fires without that line | with it | covers where silent |
| --- | ---: | ---: | ---: | ---: |
| 2.1% of 4,000 people treated with chance 0.015 | 0.72 | 0 | 95% | 16 of 16 |
| 0.4% of 6,000 people, chance 0.003, limit 0.05 | 0.75 | 10% | 96% | 12 of 12 |
| 1% of 4,000 people, chance 0.02 | 0.83 | 0 | 91% | 28 of 28 |
| 5% of 2,000 people, chance 0.03 | 0.83 | 16% | 54% | 0.99 of 138 |
| yes/no outcome, good or fair overlap, 200 and 1,000 rows | 0.95 to 0.97 | 0 to 4% | 0 to 4% | 0.95 to 0.97 |
| normal outcome, 200 rows | 0.95 | 4% | 24% | 0.95 |

It is a candidate and not a rule yet. It was built on these laws, no reviewer has read it, and it fires too often for a continuous outcome in small samples.
Two cases stay silent and go on the evidence page: clusters of a kind too rare to be drawn (0.87 to 0.89 at 26 unequal clusters), which no count can see, and shortfalls above 0.90.
[mapping.md](mapping.md) gives a home to every reason that the code can print today.

## Rows merged into this one

Each law below must fire a caution. The files stay readable at the commit of the links.

| row | what it found | what it needs here |
| --- | --- | --- |
| [X357](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X357/scope.md) | a policy whose followers are counted as one group covers 0.87, though a part of it rests on four rows | the count by treatment level or part of the estimate |
| [X391](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X391/scope.md) | with one to five rows of an arm in each fold a fold-evaluated estimate covers 0.60, and its interval can have width 0 | the interval stays and carries `thin_data` (owner, 2026-12-31). [Its cleared plan](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X391/plan.md) has the count of independent rows per fold, for weights, clusters and centring groups |
| [X406](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X406/scope.md) | fold-targeted arm estimates on thin folds cover 0.70 to 0.94 | `thin_data` by the rows of the arm in the fold. A repaired interval is a new row, only if ordinary data gain from it |
| [X395](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X395/scope.md) | the risk ratio of two arms with a risk near 1 covers 0.89 in an unbalanced design | `few_events` counted on the rarer outcome of each arm. [Its reviewed plan](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X395/plan.md) repairs the interval instead. Take it up if the caution misses the law |

The failing laws of the reviews are in [binary.py](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X411/evidence/independent-review/binary.py), [cost.py](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X411/evidence/independent-review/cost.py), [milder.py](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X411/evidence/independent-review/milder.py) and the [closing read](https://github.com/esbraun/cleverly-beta-plans/blob/933699c65a17cb9054ff94151423a9930bf87dce/rows/X411/independent-review-2.md).

## Gate

- An independent challenge of the plan. The count for small groups gets a hard look, because no reviewer has read it.
- Every estimate, standard error, interval and p-value is bit-identical before and after, by the A/B replay. Refusals, warnings and assessment verdicts are compared too: some read a status, as the marginal sensitivity bounds do (`sensitivity/marginal.py:534`), which are refused at 8 clusters and given at 9.
- Each law named above fires. The two counts of `poor_overlap` are confirmed on laws that did not suggest them: coverage where silent, and how often they fire on sound fits, contrasts apart from means. Until both hold, today's floors and today's text on a narrowed limit stay.
- A threshold may rest on a declared reanalysis of committed study rows.
- [mapping.md](mapping.md) has no reason without a home.
