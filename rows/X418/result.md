# X418: result of the confirming study
**The line for panel fits is 20 effective clusters.** None of the 804 targets failed at 20, 30 or 40, and the rule of [plan](plan.md) section 5 takes the smallest. 2027-01-02. Run on cleverly-tmle `c3d7e472` and plans `b4db0c09`, 120,000 fits, 7.2 CPU-hours ([record](evidence/confirm/README.md)). The report was recounted here from the 100 parts by a second script: every count of all 804 targets is equal.

| | intervals without any other caution | coverage |
| --- | --- | --- |
| at 20 or more clusters, all | 699,600 | 0.948 |
| of them marked by today's table and no longer at 20 | 544,484 | 0.949 |
| of them unmarked by both | 155,116 | 0.942 |
| under 20 clusters, marked from now on | 148,291 | 0.950 |

**What the last line means.** In these panels coverage does not fall under 20 clusters. The line is a safeguard, kept equal to the one for point fits, where coverage did fall (0.880 at 10 clusters). The evidence page says so, and does not present 20 as the number at which panel intervals start to fail.

## The targets that were not judged, by name

[targets.md](evidence/confirm/targets.md) lists them. "Not judged" means that another caution stood on every interval of that target ([causes](evidence/confirm/causes.txt)).

| design | fits | targets | what hides them |
| --- | --- | --- | --- |
| 0, 4, 5, 8 (means and projections, two or three levels) | in sample | 81 | `same_rows` on every fit |
| 12 and 20 (survival and competing risks) | in sample | 105 | `same_rows` on every fit |
| 10 and 11 (three visits, three levels) | in sample | 66 | `same_rows` on every fit, with `poor_overlap` on 81 to 86% |
| 10 and 11 | five folds | 51 | `poor_overlap` on every fit. 52 to 62% of these intervals are withheld |

**In-sample fits: judged a second time.** A user with other learners can have an in-sample fit without `same_rows`, and then the line would be untested. So I left that one caution aside and applied the same gate. This reading was not declared, so it supports the line and does not select it. 352 in-sample targets have such intervals, 486,517 in all. They cover 0.947, and none fails at 20, 30 or 40. The lowest with 200 intervals or more is 0.914 ([table](evidence/confirm/in_sample_alone.txt)).

**Designs 10 and 11 stay unstudied** for 101 targets: the means of `never`, `always` and `adverse`, all contrasts with `never`, and five cells of `rule` and `middle`. Between 46 and 67% of their requests are withheld, and every interval that they show from 20 clusters up carries a caution besides `same_rows`, mostly `poor_overlap`. The shown ones cover 0.75 to 0.85, so that caution is needed. A line of clusters would not mend that. The evidence page names them as not studied.

## Sparse targets

56 targets have under 200 such intervals, 2,970 together, and cover 0.937. The low ones are second-visit risks of survival fits, design 12: 75 misses in 760. A table of 40 leaves the same intervals unmarked, so the line is not the cause. Those intervals are silent in a few percent of samples, and the same targets cover 0.953 to 0.959 over all shown intervals.

## Lowest judged target

In-sample mean under `always`, design 8, 30 clusters: 0.892 of 316. Its lower limit is under 0.87, and it passes by the first part of the gate (34 misses, 47 allowed). In the second reading the same target covers 0.936 of 1,887. It is a small in-sample shortfall that the caution `same_rows` names in 84% of its samples.

## Next

X414's last pull request removes the 628 entries and puts in the one line of 20, with the tests of plan section 4. The branch x418-confirm-ckpt with the parts stays until that pull request merges.
