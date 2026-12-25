# X329: check of the [second independent review](independent-review-2.md)

Code: cleverly-tmle `d73cb5bb5ea3`, the change since `6c2842cc481a`. Plan: rev 5.
Method: refits of stored draws, small fits through the public API, mutations and trial fixes in a scratch copy. No registered study and no full suite was run. "Caution" means the draft warning `one_sided_rule` and note `one_treatment_rule`. Intervals in brackets are 99% Clopper-Pearson.

| # | finding | count fix or caution | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | the coverage readings use the wrong interval | caution, and the evidence page | confirmed; no figure moves by more than 1.3 points | blocker | **minor**, numbers | no |
| 2 | the 46 draws mix two events | caution, and the evidence page | partly confirmed: the events differ and 0.67 is wrong; the 34 draws are not a biased sample | blocker | **major** | no; the plan states the two sources but not the two events |
| 3 | both texts describe assignments, not followers | caution | confirmed | major | **major** | no |
| 4 | copies of the estimate lose the caution | caution | confirmed, and visible in one printed report | major | **minor** | no |
| 5 | the tests miss broken versions | one gap in the count fix, the rest caution | partly confirmed | major | **minor** | no |
| 6 | a truncation plot can omit the warning | caution | the code reading is right; not reached in 70 curves | minor | **nit** | no |
| 7 | rounding can label a count of exactly 20 | count fix, older than the change | confirmed | minor | **nit** | no |

**Must be fixed before the merge.** The count fix has no finding that holds it. The evidence page must lose the 0.67 (finding 2) whether or not a caution ships, and its other figures should be corrected with it (finding 1). If the caution ships, findings 2 and 3 must be fixed first, and the short fix of finding 4 should go with them. One cluster test (finding 5) is worth adding to the count fix.

## 1. The coverage readings use the wrong interval

**Confirmed. Minor.** The readers use estimate ± 1.96 standard errors. The library's interval is on the range-logit scale in S5. In S4 it is a skewness-corrected t interval, not a logit one, because the outcome is bounded and not binary.

I refitted all 4,000 S5 draws of the limit study. From the larger study I refitted the 3,088 S5 and 913 S4 draws that the plan used. Then I read each fit's own `ci`. The estimates equal the stored ones, and the old recipe gives the published figures again.

| group | draws | old | library's interval |
| --- | ---: | ---: | ---: |
| limit study, S5 z = 1, all | 4,000 | .953 | .953 (.943 to .961) |
| limit study, small arm count | 80 | .850 | .863 (.736 to .944) |
| limit study, at most 59 treated followers | 408 | .900 | .904 (.861 to .938) |
| larger study, small arm count | 476 | .876 | .882 (.839 to .917) |
| larger study, random others | 1,500 | .947 | .947 (.931 to .961) |
| both studies, small arm count | 556 | .872 | .879 (.840 to .913) |
| S4 stratum 2, one treatment for all | 885 | .951 | .958 (.938 to .974) |
| S4 stratum 2, small arm count | 27 | .852 | .852 (.603 to .974) |
| treating nobody, on the 80 draws | 80 | .813 | .825 |
| treating nobody, on the 476 draws | 476 | .805 | .821 |
| frozen rules on fresh samples, 1 to 20 treated followers | 896 | .959 | .959 |

**Reading.** No claim changes. The shortfall on such samples remains, nearly all misses are still too high (11.9% against .2%), and the frozen rules still cover. The one-sided .79 and .996 were already right: they come from the stored limits of the library.

**Smallest fix.** Read `ci` in the readers. Change the figures: page .85 to .86 (.74 to .94), .81 to .83, .876 to .882 (.839 to .917), .951 to .958; the support entry's .85 to .86; the pull request's .87 and the warning's 87% to 88%. The page's .90, .953, .947, .959, .79 and .996 stand.
**Test.** None in the suite, because these are readings after the run. The reader can assert that its estimate and `ci` come from the same fit.

## 2. The 46 draws mix two events

**Partly confirmed. Major.**

- **The events differ: right.** The 12 draws of the limit study have no treated follower in the sample. The 34 of the larger study have a rule that treats no one in the population. The note fires on the first event. The second is a narrower and worse part of it.
- **The 34 come from a biased sample: wrong.** All 34 are in the low-gain group, but that group holds every one of the 1,200 unmarked draws with the smallest gain. A rule that treats no one has gain 0, so all such draws of the 20,000 are among them. The stored rows show the same number: 34.

**The full count.** No treated follower at z = 1 occurs only at a very small gain. The largest gain seen with none is .0005, and the low-gain group reaches .0065. Beyond it, every refitted unmarked draw has a rule that treats at least 8% of people, where no treated follower among about 2,000 rows is practically impossible. So the 1,200 refits already hold them all.

| event | larger study | limit study | both |
| --- | ---: | ---: | ---: |
| no treated follower (the note's trigger) | 42 of 57, .737 (.562 to .871) | 11 of 12, .917 (.523 to 1.000) | **53 of 69, .768 (.614 to .884)** |
| rule treats no one in the population | 20 of 34, .588 (.357 to .794) | 5 of 5 | 25 of 39, .641 (.423 to .824) |
| no treated follower, but the rule treats someone | 22 of 23, .957 | 6 of 7, .857 | 28 of 30, .933 |

The published mixture left out the 23 draws of the last row, which cover well. The trigger's rate is .29% of draws.

**What to print.** The .67 is not fit to print in the library or on the page. The shortfall is real: the upper end is .884. But the interval is wide and the law is one. Print no number in the library's note. On the page: "The sample can also hold no treated follower at that level. This happened in 69 of the 24,000 draws of the two studies, and the value then covers 0.77 (99% interval 0.61 to 0.88)." The S4 sentence can stay, with .958.

Reading the rule of every one of the 20,000 draws directly would need about 17,000 more fits, some 35 minutes on three cores. I did not run it, and the argument above makes it unnecessary.

**Why major.** A printed number is 10 points off and describes another event than the one that prints it. It is not a blocker: the direction and the existence of the shortfall stand.

**Test.** An assertion that the note holds no coverage figure is not needed. The reader should select on `one_treatment_rule` itself.

## 3. Both texts describe assignments, not followers

**Confirmed. Major.** The texts are false in states that users meet.

| state | rule assigns treatment to | what is counted | text shown | label |
| --- | --- | --- | --- | --- |
| propensity near .05 where the rule treats, n = 1,000 | 319 of 1,000 rows | 26 treated followers, effective count under 20 | "gives one treatment to very few of the rows" | `supported` |
| one treated follower with weight 40, the others 1 | 268 of 1,000 rows | 134 treated followers | the same | `experimental` |
| three repeats, treated followers 2, 0 and 10 | 6, 0 and 19 of 300 rows | one split has one arm only | the same; the note is suppressed | `supported` |
| S5, replicate 629 | 1 row, at the other level | no treated follower | "gives the same treatment to every row" | `supported` |

- The first state is common. In 40 samples of that law the warning fired in all 40, and 26 of these read `supported`. In the 26 the rule treats 23% to 39% of the rows, with 14 to 62 treated followers. The cause is poor overlap. No evidence in the row says that selection makes such values too high.
- In S5 itself the texts are close to true. The 80 marked rules treat a median of 2.6% of rows. In 22 of the 69 draws with the note the rule does treat someone, at most 11 rows of 2,000.
- With repeats, in 60 samples of a weak-benefit law, 7 mixed a split without treated followers and a split with some. All 7 show the warning only.
- I did not meet the case of 100 assigned rows and no follower.
- The optimal rule's value takes the same texts. The simulations measured the learned rule's value and not that one, so the text has to say what was simulated.
- `inference.md` says "although the standard error is right". The evidence is a ratio of 1.02 and 1.08 in one law. Write "although the standard error was not short in the simulations".

**Proposed texts.**

`one_sided_rule`:
> In at least one sample split, one treatment has fewer than 20 effective rows among the counted rows that follow the rule learned from this sample. If the sample led to such a rule by overrating the other treatment, the value can be too high: in one simulation of a learned rule's value, 95% intervals covered about 88% on such samples.

`one_treatment_rule`:
> In at least one sample split, all counted rows that follow the rule learned from this sample took the same treatment. This is expected when one treatment is best for nearly everyone; if the best treatment differs between people, the value can be too high.

Both hold in each state of the table. "Counted rows" are those of the estimate's stratum or intermediate level. The floor is always 20 here, because the caution is only on cross-fitted fits. The documentation should use the same words, and say that the warning replaces the note when splits differ.

**Why major.** An ordinary fit prints a false statement about its own rule. It touches the caution only, and no number or label.
**Test.** A poor-overlap fit whose rule treats about 30% of rows and carries the warning, with an assertion on the words "follow the rule"; and a repeated fit with a mixed pair of splits.

## 4. Copies of the estimate lose the caution

**Confirmed. Minor.**

**Reproduced** on S5 replicates 1 and 629. The reported value has the caution. The single split's copy and the fold-averaged cross-validation record are the same estimate, read `supported` and have no caution. Saving and loading keeps the difference. A copy that takes its whole record from an experimental estimate does carry it.

**Is it visible?** Yes, in two places:

- `result.cv_targeting.summary()` prints the same value with its notes, and neither code is among them.
- `result.repeats[0].estimates[name].summary()` likewise.

The main summary and the reported estimate's own record are right. So a user misses the caution only by reading a secondary report alone. That is minor.

**Smallest fix.** In `carry_support`, when the reported reason holds one of `RULE_CONDITIONS`, add that text to the copy with `with_rule_condition`, whatever the labels are. Tried: both replicates then show the caution in every copy and in the printed report, also after saving, and 202 tests of the affected files pass. With repeats a copy then carries the report's caution, which "in at least one sample split" keeps true. A condition for each split is optional.
**Test.** On replicates 1 and 629, the codes of `result.cv_targeting.summary()` and of the first copy contain the code of the result.

## 5. The tests miss broken versions

**Partly confirmed. Minor.** I ran each mutation against the two changed test files (125 tests, all pass unchanged).

| mutation | concerns | result |
| --- | --- | --- |
| no fold weights in a stratum | count fix | **caught** by the parity test, case `strata` |
| no fold weights at all | count fix | **caught**, cases `weights` and `strata` |
| clusters ignored on the fitted path, kept in the helper | count fix | **survives**; also in 371 tests of five further files on clusters and learned rules |
| no caution at all | caution | **caught** by the S5 test |
| trigger on assignments (at most 5% of rows, or none) | caution | **survives** |
| no caution with repeats | caution | **survives** |
| only the last split read | caution | **survives** |
| caution also on a known rule beside the learned one | caution | **survives** |
| no caution on the optimal rule | caution | **survives** |
| no caution in a stratum | caution | **survives** |
| no caution on stored copies | caution | **survives**: it is the present code (finding 4) |

The reviewer is right that the 6.28 test does not reach the fit, but the parity test does, so the fold weights are protected. A test that does not catch a mutation which another test catches is not a gap. The cluster count is a real gap in the count fix.

**Smallest fix.** Add a `clusters` case to the parity test, whose expected count is the smaller of the row and cluster counts and differs from the row count. If the caution ships: one repeated fit, one stratum, one optimal rule, one known rule beside a marked learned rule, and the poor-overlap fit of finding 3, which separates assignments from followers.

## 6. A truncation plot can omit the warning

**The code reading is right. Nit.** The plot reads the first point's reason, or the first experimental one.

I could not reach the omission. In 70 curves at seven bounds (35 with uneven weights), 46 carry the warning at some bound, and the plot prints it on all 46. In no curve did the warning start at a higher bound: a higher bound evens out the weights and raises the count, so the warning is present from the lowest bound or not at all. This is not a proof.

What is true is that the note does not say at which bounds the warning holds. In several curves it ends at .2 or .3.

**Smallest fix.** Collect the conditions over all displayed points. It need not hold the merge.
**Test.** A curve frame whose second row alone holds the condition.

## 7. Rounding can label a count of exactly 20

**Confirmed. Nit.** 40 equal weights 1/.45, two in each of 20 clusters, give 19.999999999999996. So do 20 equal rows at 29 of 95 propensities from .05 to .99, and 20 equal clusters at 24 of 95. The estimate is then labelled, and the note reads "about 19.999999999999996 (floor 20)".

It needs exactly 20 equal weights. The comparison is older than the change, and the error is on the cautious side. The cluster count adds one more place where it can happen.

**Smallest fix.** Compare with `floor * (1 - 1e-9)` in the label and in the caution. Tried together with the fix of finding 4: the same 202 tests pass.
**Test.** 20 equal clusters at weight 1/.45 are not labelled; 19 are.

## Limits of this check

- The conditional figures come from one law (S5) and one stratum of S4.
- I did not measure the coverage of learned-rule values under poor overlap, where the warning also fires.
- The completeness argument of finding 2 is by the size of the gain, not by reading all 20,000 rules.

## After this check: head `d2b6c42e`

The caution was rewritten while this check ran. It now reads the share of rows the rule assigns, not the followers. I read that diff; no fit was run on it.

- **Finding 3** is answered: the trigger and the texts now both speak of assignments. One case remains. With repeated splits the warning fires when one split is at or under 5%, so the text should say "in at least one sample split". The optimal rule's value still takes a text about the learned rule.
- **Finding 2** is partly answered: one trigger now selects all draws, and the page gives the number. The library's note still prints 66% from 41 samples. Drop the number there, and give its interval on the page (if 27 of 41 cover, .446 to .833 at 99%).
- **Finding 1** still holds: `coverage_by_share.py` uses estimate ± 1.96 standard errors. Read `ci`, and update .858, .66, .924, .947 and the 86% in the warning.
- **Findings 4 to 7** still hold. The count on clustered fits is now over clusters alone. That is right, because grouping rows never raises the count. It still needs a test on a fitted result.
- `inference.md` still says that the standard error "was right"; the evidence is that it was not short in the simulations.
