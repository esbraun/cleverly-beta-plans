# X352 plan review, rev 6: one unit in two groups

**Verdict: implement, after the text edits below.** The rule is right on the log scale and I could not break it. Five minor findings, one of them on how the limit is stated. No repeat review is needed.

Read: `git diff ed3bb843 11d7672c -- rows/X352/`, plan rev 6 at plans commit `11d7672c`, X334's plan rev 8 and its checked challenge (`8269e88d63:rows/X334/independent-plan-review-check.md`). X334's rev 9 is not on main, so I could not compare the text with it.
Counts: 0 blockers, 0 majors, 5 minors, 2 nits. My scripts are in `/tmp/x352-review`: `own.py`, `confirm.py`, `law.py`, `second.py`, `pack.py`, `few.py`.

## The rule on the log scale

| check | verdict |
| --- | --- |
| The factor `min(1, t_i^2 / sum_g e_ig^2)` | right. The scripts form `t_i` from the slopes times the path weights, and the groups' signed weights add up to it. No covariate enters these laws, so weights stand for whole residual amounts |
| The shared group counts with the last node | right. It holds only rows without a gap at the last node, so no row is in it and in a last-node gap group. Within that node the parts belong to different rows and add as variances. A shared row can sit in an early gap group too, and then the two totals add as standard errors |
| A unit at the last node with a gap and both chances positive | right. It carries `abs(l1 p1 - l0 p0)`, which includes its shared part, and it is not in the shared group |
| `ratio_nodes_search.py`, `ratio_nodes_package.py` | compute the text |
| `nodes.py` | adds the two totals as standard errors. It has no factor and needs none: each unit is in one group there |

**My own laws.** The search does not try odds ratios, two policies that share a stochastic chance at the last node, policies within .08 of each other, or treatment chances of .1 beside stochastic policies. I ran 10,476 such laws at 1,000 draws and drew the 27 that came out under .93 again at 20,000. The chosen rule stayed under .93 at 9 (7 distinct laws, the odds and the risk ratio counted once), the factor alone at 11. In 31,972 further laws whose rarest path has a chance of .03 or more, the chosen rule was under .93 at 17 on 1,000 draws, not drawn again. All the confirmed shortfalls are the limit of finding 1, not a wrong group.

## Numbers and the new cell

All eight rows of "Several nodes", the 53 of 585 and 235, the 1.4%, and the rates and length of `two_stochastic` (.657, .735, .999, 4.04, control .826) match the committed outputs. `size.txt` gives the cell's gates and its control a chance of 1.0000. The control is the right one: it is the rule before the repair, and it must fail the floor. My run of the fifth row's laws on other draws gives 51 laws under .93, none of them with 10 or more expected outcomes.

## X334's findings

| finding | reaches X352 | state |
| --- | --- | --- |
| B3 two groups | yes | answered |
| B1 policies that agree on every row | yes, `ratio()` | answered in section 2, no test: finding 3 |
| M4 audit of registered studies | yes | answered in section 5, order unclear: finding 4 |
| B2 reach exact for equal weights only | yes, through X334's formula | comes with it. Section 0 still says "exact": finding 5 |
| m2 equality of weights and predictions | yes, through X334's formula | comes with it, no change here |

## Findings

**1. Minor. The limit names the wrong count (section 2a.3, section 7).** The plan says that the rule falls short where a mean rests on fewer than 10 events. That holds for the search's laws, where one policy always treats. With two stochastic policies a mean can expect many events and still rest on a few heavy ones.

- Law: 1,000 rows, treatment chances .3 and .1, policies (.914, .891) and (.934, .834), risks .0796, .2148, .0077 and .0436 for paths 00, 01, 10 and 11.
- Each mean expects 68 or more outcomes of each kind. Path 11 carries most of the weight and expects 1.3 events.
- Each mean's own interval, skew-widened on the logit scale, covers .71. The chosen ratio covers .92 in the search, and .910 in 1,500 package fits (standard error .007) against .647 today.

A reader who counts 68 events would think the limit does not apply. Fix: say that the limit is a mean whose weight rests on few outcomes, or on few rows, whatever the total. Say that "fewer than 10" describes the search. Also write "we know no rule on this curve that repairs it": the plan shows no attempt. Give the 3-node laws without the condition, which the table leaves out: 15 of 272 under .93, lowest .885.

**2. Minor. No cell tests the second half of the repair (sections 2a.3, 5).** The text credits "the two answers" with the step from .826 to .999. The factor alone gives .9990 there, and in every row of the search the factor alone and the chosen rule give the same count and minimum. Adding the nodes as standard errors rests on the argument, on X334's search (.918 to .937 at three nodes) and on one mutation in T9. Of my laws one shows it clearly on the ratio scale: .907 to .985, at 1,000 rows, three nodes and a rarest path with chance .003. It is no candidate for a cell, because that chance is under the package's default bound of .01. Fix: say that the cell tests the factor, and that T9 alone tests the sum. No new cell is needed.

**3. Minor. B1 has no test (section 4).** Section 2 promises (1, 1), `experimental` and X334's reason when the policies agree on every row. No row of the test table builds that fit, and section 3 item 4 names only the curve of 0 *with* an added part. Fix: add it to T9 or T11 with the reason as the expected text, beside the curve of 0 where the policies differ.

**4. Minor. The audit has two dates.** Section 5 lists the registered cells "before code". Section 8 puts "the check of the registered studies" after code and tests, in step 3. Fix: make the list its own step before step 3, and keep the refits after the code.

**5. Minor. What was read, and what was left out.** Section 0 marks X334's rev 9 as read, but main has rev 8. Say that it is announced, and compare section 2 with it when it lands. Section 0 also calls the limit behind the added variance "exact"; by B2 that holds for equal weights only. The table does not say that the search drops samples with an empty path that a policy needs, or a mean of 0 or 1, and drops laws that lose over 20% of samples. Keeping the empty paths, with the pooled risk in their place, changed nothing in 1,901 laws of two nodes. At three nodes, coverage within such samples fell to .74 in a law where they are 34% of all, and to .19 in another. Name the exclusion.

**Nits.** The weights add up to 2e-15 at worst, not 1e-15. The first paragraph of section 1 ends in a comma.

## Remediation

| finding | answer |
| --- | --- |
| 1 | taken: section 2a.3 names weight that rests on few outcomes or rows, with this law, and "we know no rule". The 15 of 272 laws are in section 2a.1 |
| 2 | taken: section 2a.3 says that the cell tests the factor, and that the sum rests on the argument, X334's search and T9 |
| 3 | taken: T9 has the pair that agrees on every row, with a mutation that drops the label |
| 4 | taken: the list is step 3 of section 8, the refits follow the code in step 4 |
| 5 | taken: the plan is compared with X334's rev 9 at `189f025f`. The rule is the same. Three details are now stated: the order reads the chance before the bound, ties and gaps have relative tolerances, and a curve of 0 takes n - 1 df. Section 0 no longer says "exact" for all weights. Section 2a.1 names the exclusions and the samples with an empty path |
| nits | 2e-15 corrected. The comma is not in the text: that paragraph ends in a full stop |
