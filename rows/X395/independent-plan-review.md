# X395: independent review of plan rev 1

**Verdict: amend, then implement.** 0 blockers, 1 major, 6 minors. The defect is real, the rank S1 stands, and the switch holds. The major removes a part of the rule that costs users length and power and is not needed for the coverage.

Read: [plan.md](plan.md) rev 1 (`f8eeb809`, the same bytes on plans main `74d91740`), cleverly-tmle `fcae02df`. The verdict was formed on my own derivation and draws.

Every number below comes from [evidence-review/](evidence-review/). Seeds are `[3950042, law, draw]` ([sim.py](evidence-review/sim.py)) and `[3950043, law, draw]` ([own.py](evidence-review/own.py)), used nowhere in the plan. The laws are listed in the scripts, and [short.txt](evidence-review/short.txt) holds the full tables. "Shown" means that the fit gives an interval. In "all" a withheld interval counts as a miss.

## Verified

| claim of the plan | result |
| --- | --- |
| Seed 2 of the reproduction: 2 non-events of 102, `supported`, [.966482, 1.019329], p .578643 | the same digits |
| `supported` coverage under .90 at 50 of 4,000 treated, risks .99 and .936, 15 folds | 2,576 of 2,897 = .889, 99% interval .873 to .904, on fresh draws |
| .911 at the scope's law (8,000 rows, 1.25% by chance) | 2,743 of 2,977 = .921, 99% interval .908 to .934. The plan's .911 lies inside |
| The rule contains today's interval and swaps with the reciprocal | holds in the algebra and on all draws |
| The code anchors of sections 1 to 3 | about 25 opened, all at the place and with the meaning the plan gives |
| Every analytic builder of a binary point risk ratio is named | a search for `"ratio"` builders and `skew_interval=` copies finds no other. `missingness.py:1120` forms a point only |
| The remainder: no new linear term | agreed, the estimate and its curve do not change |

## 1. Severity: S1 stands

The plan's design is no lucky draw. Four neighbours, all `supported` fits, one split:

| 50 of 4,000 treated, control risk .99 | `supported` coverage | 99% interval |
| --- | ---: | --- |
| treated risk .936, 5 folds | .911 | .890 to .929 |
| .936, 10 folds | .891 | .868 to .911 |
| .932, 15 folds | .875 | .845 to .901 |
| .940, 15 folds | .917 | .897 to .935 |

My .936 run and the plan's confirmation stream, neither used to find the law, give 5,282 of 5,957 = .887 together, 99% interval .876 to .897. That meets the scope's criterion.

**How ordinary is it?** Not very.

- With the 50 treated drawn by chance and not fixed, 15 folds cover .918 (949 fits).
- With 50 treated among 2,000, 1,000 and 500 rows the `supported` fits cover .925, .958 and .989. The interval is as bad there (.90 to .92 of all shown), but the worst samples read `experimental`.
- So it takes a very uneven split, thousands of rows, about three to five expected non-events in the small arm, and for under .90 a fixed count with 10 or more folds. A rare exposure in a large cohort meets all but the last and covers about .92.

## 2. The major

### M1. The wider t is not needed, and it is what costs the most

When the switch is on, the plan makes two changes. It moves the limit on the harmful side by `|a| K s`, and it replaces today's t by the t at `max(5, d)` degrees of freedom on **both** sides. Only the first repairs the defect: the misses lie on one side. The second lengthens the good side as well.

Keep the switch, the side and `|a| K s`, and read today's t:

| law | `supported` coverage today, plan, M1 | added log length: plan, M1 | rejects a ratio of 1: today, plan, M1 |
| --- | --- | --- | --- |
| scope's law, 8,000 rows | .921, .982, .970 | 30%, 17% | .317, .224, .317 |
| 50 of 4,000, .936, 15 folds | .889, .998, .998 | 37%, 20% | .127, .091, .127 |
| same, .932 | .875, .998, .998 | 37%, 19% | .139, .108, .139 |
| same, .904 | .916, .984, .953 | 27%, 15% | .383, .307, .383 |
| arms exchanged (2% controls) | .918, .985, .972 | 29%, 16% | .403, .293, .403 |
| missing outcomes, mine | .925, .983, .974 | 28%, 15% | .433, .310, .433 |
| confounded treatment, mine | .902, .966, .947 | 29%, 16% | .473, .322, .473 |
| 500 rows, 5%, risks .8 and .8 | .961, .988, .984 | 10%, 6% | .050, .015, .024 |

- The plan's own committed draws say the same ([codexrows.txt](evidence-review/codexrows.txt)): its primary goes from .902 to .958 of all attempts, against .973, for 17% and not 31% more length. Its three-split law goes from .909 to .963, and its confirmation stream from .846 to .957, exactly as with the wider t.
- In exact sums the lowest coverage of the 222 laws where the switch is mostly on goes from .882 to .951 ([onmin.txt](evidence-review/onmin.txt)).
- The price: the lowest `supported` value I find is .947 (confounded, 999 fits, standard error .007), where the plan has .966. With unequal weights all attempts cover .940 against .949, and .898 today. Those fits read `experimental`.
- The power lost in section 2a.1 (.321 to .223) comes back in full in these laws, because the limit that meets 1 is the one that was right already. Where the harmful side is the side of 1, the loss stays, and it is owed there.

**Smallest fix.** In section 2 `t` is today's critical value in both limits, and `d`, `max(5, d)` and the cap leave the rule. The condition on `small_sample_df` in item 2 goes too. In section 3, item 4, `effective_df` does not change for a marked ratio, so the reading through `_curve_df` that avoids a recursion is not needed. T3 loses its cases on df below 5 and gains one: `effective_df` equals today's when the switch is on. Section 5's sizes, lengths and rescues are computed again. By the plan's own draws the primary expects about 223 rescues of 4,000 and the median about 215, against a floor of 150, so the gates can stay.

If the author wants to keep the wider t, the plan has to show a law where the rule without it fails and today's label is `supported`.

## 3. The four other questions of the brief

**The switch `2|a| > s`.** Keep it. I derived the rule from the start. For relative errors `u1`, `u0` of the two means the studentized log ratio is `T + (s1² − s0²) T² / (2s)`, with `T` the studentized difference `u1 − u0`, so the second-order shift of a limit is

    c = a (2z² + 1) − z² (s1² − s0²) / (2s)

in units of `s`, with `s1²` and `s0²` the variances of the two relative errors. It holds with correlated means too. The plan's `aK` is its first term. The second is the curvature of the logarithm. Rules built on `c`, all with today's t:

| rule | lowest `supported` coverage, failing laws | added length at risks .7 and .8 (1,000 rows, 10%) | rejects 1 there (today .617) |
| --- | ---: | ---: | ---: |
| M1 | .947 | .4% | .617 |
| switch, then `c` | .947 | .5% | .617 |
| `c` faded in between `6\|a\|/s` of 1 and 3, no jump | .947 | 3.5% | .576 |

The smooth rule covers no better where it matters and costs ordinary users power. Without any screen `c` adds 6% at risks of .10 and .05, where today's interval covers .959. So the jump is the cheaper fault. The plan's oracle gives no reason against this: it widens more than either.

**Lowering the label instead** is not open: a right interval exists, and the order of preference then takes it.

**Too wide (.884 to .998)?** That is the fixed count and not a wrong formula. With 50 treated and a risk of .936, a fit with one non-event has 13% of the shown samples, and 314 of the 321 misses are such fits (coverage .13 there, and .997 from two non-events on). An interval either holds the truth at one non-event or does not, so nothing lies between about .87 and 1. The exact curve is a saw ([saw.txt](evidence-review/saw.txt)): .867 at .936, .991 at .944. Withheld fits, with no non-event, bring all attempts back to .966. The length was too wide, and M1 is the reason.

**X352 and X334.** The row cannot be one more case of X352's rule. That rule has no switch, and on static arms it takes the rejection at risks of .10 and .05 from .23 to 0 (the plan's `low`, which I accept). One private bit is the least that tells the two apart. With M1 the bit is simpler: it changes one shift and no degrees of freedom. X352's plan leaves out the second term of `c` and argues that it is small when policies share rows. That is right there and needs no change. X334's added variance does not enter: a constant side of a static arm withholds the interval already.

**Studies.** Each positive cell at a high risk fails under today's interval: the floor is 3,724 of 4,000 = .931, and today gives .86 to .91. Each control fails when the correction is left out, and the ordinary control fails when the screen is lost. Add one gate, since nothing in the study can see the fault of M1: the mean added log length at the primary at most .25 (plan .31, M1 .17).

## 4. Minors

1. **The audit can run now.** Section 5 says that thirty candidate studies lack replicate files. All thirty have `replicates.parquet` and `property-replicates.parquet` in git at `fcae02df`. The checkout was sparse. `git sparse-checkout add 'tests/canonical/<study>/**'` brings them. They hold no acceleration, so the refit from seeds is still needed. Run it before the build, not before the merge. The conclusion of no rerun is likely, since no interval gets shorter, but it is not shown yet.
2. **Limit to state.** The switch stays off at 25 against 475 rows with risks of .60 and .99. Exact sums give .928 there, today and with the rule, and 11 of 571 laws where the switch is mostly off stay under .94. My package fits at .60 and .98 cover .954, so it is no defect of the package that I can show. Name it in section 2a.3 and in the docs. The plan's lowest value (.9351) comes from a grid without a risk of .60.
3. **Reason given for the cutoff.** Section 2 should name the second term of `c` and say that the rule leaves it out because it changes no result (table above). The docs must not say that the rule removes the second-order error.
4. **Severity text.** Section 1 should give the neighbours and the chance allocation of part 1, so that a reader does not take .888 for the usual size.
5. **Test of the side.** T1 should assert that the limit on the good side equals today's bit for bit. That fails for a widened t and for a reversed `a`.
6. **Wording.** The summary should name the cause in words a user can check: few rows of one arm without the outcome.

## 5. Inputs of my own

| input | result |
| --- | --- |
| missing outcomes, 10% and 30% by stratum | .925 to .974 (`supported`) |
| treatment and risk both depend on the covariate | .902 to .947 (`supported`) |
| observation weights .5, 1 and 2 | all read `experimental`, .898 to .940 of all attempts |
| three arms, the ratio of two small arms (80 rows each) | all read `experimental`, a quarter withheld, .734 to .739 of all attempts |
| 100 against 100 rows, risks .97 and .92 | .973 to .974 (`supported`), 4% longer |
| exchanged arms, 2% controls | .918 to .972 (`supported`) |

Zero weights, singleton clusters, a constant arm and a changed unit are in the plan's routes, and I read their output there without a run of my own. A contrast of two ratios goes through `contrast()`, which the plan leaves alone.

## 6. The plan's open questions

1. Does it work? Yes, and M1 works at about half the length.
2. Which ratios? The magnitude switch, as proposed.
3. Which registered cells? Open until minor 1 is done.
4. Repeats? Include them. The three-split law goes from .916 to .970 (`supported`) with M1.
5. Sparse strata? A row of its own, agreed.

## Not checked

The library has no code for this rule yet, so all rules were computed from the fits' own numbers. The p-value inversion was checked by reasoning alone: both parts of each limit grow with the level, so the limits are nested. I did not refit any registered study.

# Second round: rev 2

**Verdict: cleared, ready to build** once X334 and X352 are on main. 0 blockers, 0 majors, 1 minor. Read: the changes from rev 1 to rev 2 at `c1261f63`, the [check](independent-plan-review-check.md) and the [replay](probes/audit2.md).

| finding | answer in rev 2 | checked |
| --- | --- | --- |
| M1 wider t | gone. Both limits read today's critical value and only the harmful side moves | section 2 and section 3, item 4 agree. The examples of seed 2, the zero weights and the cutoff follow from the formula to the last digit given. [revision.py](probes/revision.py) run again gives the same file |
| 1 audit | thirty studies counted, three replayed in full or in part, 4 of 283,630 readings move | six saved batches of three studies refitted on another machine: reads, eligible reads and peaks equal to 8 digits. The four moved intervals come out the same |
| 2 limit at .60 and .99 | in sections 2a.3 and 7 | yes |
| 3 curvature | named in section 2, with the reason to leave it out | the derivation agrees with mine |
| 4 severity | neighbours and the chance allocation in section 1 | yes |
| 5 the good side | T1 asks for equality bit for bit | yes |
| 6 words | "few rows of one arm without the outcome" | yes |

- **Studies.** The new length gate (.25) passes at the pilot's .167 and fails rev 1's .307. Today's interval fails the coverage gate at the three laws with a high risk. The expected counts in section 5 match the pilot rates.
- **Shared policies.** The check compares today's t on X352's laws too. It does not settle X352 and changes nothing there. Agreed.

**Minor, for the builder.** Section 2, item 1 asks that the report supplies inference. Several studies of the replay (the collaborative and design-generated ones) read `plugin_interval` of ratios whose interval is withheld. Those keep today's limits. T6 should assert that.

**What is left of the replay.** 76,274 keys of 28 studies. [audit_shard.py](audit-run/audit_shard.py) splits them into eight equal parts and calls the plan's own `tasks` unchanged. One key of each of its groups was run: every group is read and none fails. By those timings the rest costs about 27 CPU-hours on a cloud machine, 42 by the plan's. The [brief](audit-run/runner-brief.md) is for two runners. A moved reading with a `supported` label is read against its study's judge before the build. The final code repeats only the moved cells.
