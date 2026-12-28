# X334 plan review, seventh pass

Date: 2026-12-28

Reviewed: [plan.md](plan.md) rev 7 at plans commit `0c524fea537b25e1e26015a76d5174c6ead65458`, against cleverly-tmle `0c2e4d0b`. Only the changes since rev 6 and what they touched were reviewed: the third set of cuts in section 2, the rule for means of different outcomes or populations, the definition of shared rows, the changed tables of section 2a.3, section 3 item 6, T3, T11, the cell `tied_parts`, and the evidence scripts.

**Verdict: ready for implementation, after three small corrections of the text.** There is no blocker and no major. There are three minors and one nit. All five findings of the sixth pass are closed in the rule itself. The third set of cuts repairs the fault, and it also holds with outcome models that are not saturated, with wrong outcome models and with cross-fitting. No realistic law was found that reads `supported`, covers under .92 and is worse than today's interval.

The commands use `P=/home/user/cleverly-tmle/.venv/bin/python`, with `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`, and run from `/tmp/x334-review7/`. "Nothing added" is the skew-widened t without the added variance.

## Minors

### 1. The predictions for several nodes are described in three ways, and no test reads the over-followers part

**Severity:** minor. The formula in section 2 is clear, but the other places do not agree with it.

- Section 2 needs two predictions when nodes remain. The third set orders the units by the sequential regression at node k. The followers are ordered by the prediction of their last node. `group` in `hidden_variance.py`, which the plan calls the reference implementation, takes one prediction `Q` and uses it for both.
- `pilot_follow.py` passes the stratum mean at "treat at node 2" for both. That is neither the regression at node 1 under the stochastic policy nor the prediction at the treatment that the follower took.
- Item 6 of section 3 puts "the predicted outcome of every unit at every level" in the one shared copy. With several nodes the regression at node k depends on the policy that is followed afterwards, so two means cannot share it.
- T11 has no case and no mutation for the order of the followers by prediction. An implementer who copies the reference would pass every test.

**Evidence.** `$P follow7.py 300` adds the literal reading of section 2 (column "by the text") to `pilot_follow.py`.

| node 2 | nothing added | as scripted | by the text | added variance, by the text over scripted |
| --- | ---: | ---: | ---: | ---: |
| treat with chance .99, observed chance .10 | .910 | .993 | .997 | 1.27 |
| treat with chance .95, observed chance .10 | .897 | .997 | .997 | 1.34 |
| treat with chance .90, observed chance .50 | .790 | .997 | .997 | .99 |
| always treat, two parts with chances .60 and .05 | .846 | .971 | .971 | 1.00 |

The coverage does not suffer, and these fits read `experimental` or are withheld. So this is not a major. But two implementers would get different standard errors.

**Fix.** Keep section 2 as it is. Give `group` two predictions, one at node k and one at the last node; `gp` in `follow7.py` is that change. Rerun the four laws of `pilot_follow.py`. In item 6, move the predictions out of the shared copy when there are several nodes: each mean's record holds its own regression at each node, at the levels that its policy can give. A point fit can share them. Add to T11 a stochastic node 2 with equal full weights, where only the last node's prediction sets the followers apart, and a mutation that uses the node k prediction there.

### 2. The stratum pair in T3 cannot fail for the reason it names

**Severity:** minor. T3 now says that "an overall mean and a stratum's share rows by their index". The witness is the scale `skew_t`. But such a pair often has r above .3, and then it reads `skew_t` whether or not the shared rows are found.

**Evidence.** `$P strat7.py` prints the median r of `ey[1]` less `ey[1][S=1]` over 20 fits of 3,000 rows with a higher risk in the stratum: .607 for a stratum of 30% of the rows, .380 for 10% and .331 for 5%. With no difference in risk (`strat7b.py`), r still runs from .20 to .35 at 5%. A code that never finds a shared row passes the test whenever r is above .3.

There is also no case for the opposite error, which is to compare rows by their place inside the stratum. Two separate strata, `ey[1][S=0]` less `ey[1][S=1]`, have r of .001 and share no row. They must stay on `mover`.

**Fix.** Use a fixed fixture whose r is asserted to be at most .3, for example a stratum of 5% with a seed that gives r near .2. Add the pair of two separate strata, which must read `mover`. Add the mutation "compare rows by position".

### 3. The limits do not say what happens when the policies differ on a handful of rows

**Severity:** minor. Rev 7 rightly deletes the sentence that no `supported` law under .92 was found. It puts nothing in its place. Section 2a.3 says that at 15 of the 27 weak laws the policies differ mostly on 5 to 26 rows, but it does not say which label they read, and the four limits of section 2 leave this case out.

**Evidence.** `$P reach_package.py 1500 "(2,724)"` fits seed 2, law 724 through the package with a fitted mechanism. There are 1,000 rows. The policies differ mainly by a gap of .2 on 9 expected rows. 1,388 of the 1,500 fits read `supported`. Over those, the new rule covers .856, MOVER .632 and nothing added .344. `$P d724.py` shows the cause. The number of these rows varies from sample to sample, and with no untreated row among them the outcome model sees no effect there. The curve then leaves out that variation too, and the reach reads the sample's own mass, which is too small when few rows were drawn.

The new interval is much better than today's here, and a contrast that rests on 9 rows is not a realistic use. So the rule does not need to change. The statement does.

**Fix.** Add a fifth limit: "When the policies differ on fewer than about 25 rows, the number of those rows is itself uncertain, and the interval can be too short although the label is `supported`." State the package numbers above beside the paragraph on the 27 laws, and repeat the limit in the user guide.

## Nit

### 4. The reason for unlike records is given to pairs that need no check

Section 2 says that two means of different outcomes or populations read `experimental` "with the reason that the check could not be made". Two separate strata, or an overall mean of one arm less a stratum's mean of the other arm, also have unlike populations. They share no row and keep MOVER, so there is nothing to check. Give the reason only when the pair takes the new rule. The label is `experimental` either way (`$P routes2.py`).

## Checks

1. **Findings of the sixth pass.** Finding 1 is closed: see checks 2 to 5. Finding 2 is closed, with the nit above. Finding 3 is closed in the definition; its test is finding 2 here. Finding 4 is closed, and `pilot_nearstatic.py` gives 1.467, 1.376 and 1.016 times MOVER's length. Finding 5 is closed: the commands stand in the text and give the stated counts.
2. **The third set for one node.** The definition is complete. Units without the level take part through their mass, a cut without a follower has q of 1, and ties are read together. With equal weights its reach is about that of 3.7 events or fewer, so it can hardly add to a group that shows several events of each kind. Reading the predictions before or after the library's own limit of .0005 to .9995 makes no difference that matters. No finding.
3. **Outcome models that are not saturated.** The evidence scripts order by the saturated stratum means and not by the fit's own model, so this was tested anew. `gen.py` orders by the learner that the fit uses. At law `h` over 200 fits a law, all `supported`:

   | outcome learner | MOVER | nothing added | without the third set | new rule |
   | --- | ---: | ---: | ---: | ---: |
   | logistic, main terms only | .990 | .840 | .860 | 1.000 |
   | logistic with interactions | 1.000 | .820 | .835 | 1.000 |
   | L1 logistic, C .1 | .985 | .980 | .995 | .995 |

   No finding.
4. **Cross-fitting.** With 5 folds and the predictions taken from the package's own out-of-fold fit (`CF=1 $P gen.py 200 ...`), the new rule covers 1.000, 1.000 and .990 at `h` with interactions, `h` with main terms and `k` with interactions. MOVER covers .995, .990 and .965, and nothing added .830, .835 and .855. These fits read `experimental`. No finding.
5. **A search for laws where the predictions mislead.** `oracle.py` orders by the true risk, as a correct unsaturated model would. `missp.py` draws risks with interactions and orders by the limit of a wrong model, either main terms or a line in the stratum's number. S holds two or three parts with equal or unequal chances, and each law has 4,000 draws. Laws under .93, and the lowest coverage:

   | search | laws | MOVER | nothing added | without the third set | new rule |
   | --- | ---: | --- | --- | --- | --- |
   | correct model, seed 1 | 3,359 | 226, .549 | 547, .545 | 18, .810 | 0, .943 |
   | correct model, seed 2 | 3,322 | 242, .624 | 526, .459 | 18, .832 | 0, .944 |
   | main terms, wrong, seed 1 | 3,341 | 223, .592 | 416, .357 | 12, .797 | 0, .940 |
   | main terms, wrong, seed 3 | 2,514 | 161, .617 | 317, .308 | 9, .839 | 0, .938 |
   | line in the stratum's number, seed 2 | 3,337 | 196, .530 | 400, .353 | 5, .877 | 0, .942 |

   A wrong model leaves residuals, so the curve shows variance where the order fails. In these searches the outcome model is fixed and not estimated. No finding.
6. **Length in ordinary laws.** `gen.py` fits randomized trials with a chance of .5 and a strong normal covariate, 200 to 300 fits each. The mean factor on the length is 1.000 to 1.001 for the ATE with 63 to 99 events and a slope of 2 to 4, and for "treat all" against "treat all below V of 1". With 28 events and a slope of 4 it is 1.037, and 1.034 without the third set. With 41 events and a slope of 6 it is 1.060, and 1.055 without it. With a chance of .2 and 68 events, "treat all" against "treat all below V of 1" has 1.050, and 1.000 without it. For tilts of x2 it is 1.000, and 1.035 with 14 events. For "treat all" against "treat only when V is above -1", where the differing rows have a low risk, it falls with the events there: 1.46 with about 2.5 events an arm (1.12 without the third set), 1.11 with 5 (1.01 without it) and 1.006 with 10. That is the size that the third consequence of section 2 predicts. A random forest as outcome model gives 1.00 to 1.10. No finding.
7. **Realistic laws under .92.** Eight of the 27 weak laws were fitted through the package with a fitted mechanism, 300 fits each. Four never read `supported`, and one does in 4 of 300 fits. The other three are seed 2, law 724 (finding 3); seed 2, law 2084, `supported` in 58 of 300 fits, where the new rule and MOVER both cover .862; and seed 1, law 4282, where the new rule covers .950 and MOVER .788. In no case is the new interval clearly worse than today's among `supported` fits. No finding beyond 3.
8. **The rule for unlike records.** `routes.py` and `routes2.py` were rerun. All such contrasts read `experimental` today, so no label changes. No finding beyond 4.
9. **The search tables.** `reach.py 4900 1` and `2` were rerun in four parts. They give 362 and 365 laws with r at most .3 and 4,517 and 4,505 above. All counts agree, and the lowest values agree to within .001. The factors on the SE are 1.006, 1.21 and 3.24. `reach_ties.py 0 5000` gives 4,729 laws, none under .93 for the new rule, 57 for MOVER and 637 for nothing added. `reach_small.py` gives .937, 300 and 61. `reach_static.py` gives 27 laws, 15 with 5 to 26 rows and 12 others, 11 of which are under .93 for the static contrast too, with a lowest value of .886. No finding.
10. **The package tables.** `pilot_ties.py` with 700 fits gives .996, .996 and .999 for the new rule and .791, .806 and .819 without the third set, at `h` with a constant, `h` with L1 and `l`. `k` was run with 150 fits: .987 and .853. All fits read `supported`. `pilot_reach.py` was rerun with 250 to 2,500 fits a law, `reach_package.py` with 200 and `pilot_reach_covariates.py` with 800. Everything agrees within its error. `reach_cost.py` agrees exactly. No finding.
11. **The scripts against section 2.** For one node, `hidden_variance.py` does what section 2 says. `reach.py` reads the strata that show one value together, which is what the third set does with a saturated model. For several nodes see finding 1.
12. **The cell `tied_parts`.** It fails for the reason it names: without the third set the coverage is about .79, far under the floor of .92. The right rule passes with a chance over .999, since it covers .996 and every fit is `supported`. The main-terms and interaction models both pass. No finding.
13. **The gates that the third set moves.** `two_ways` has a length ratio of 1.0183 over 2,500 fits, under the limit of 1.03, and `hidden_side` has 1.435, under the limit of 1.5. Both agree with the predictions. No finding.
14. **T11.** The case with one part of events and its mirror read the two directions apart, and the mutations drop each. The case of different times is there. No finding beyond 1.
15. **T3.** The regimens (1, 1) and (1, 0) are a good witness, because their r is about .14 in the sixth pass. No finding beyond 2.
16. **Not run.** Observation weights, missing outcomes, three levels, continuous treatments, two-phase fits and tilt sensitivity were read and not simulated. Longitudinal fits with a constant treatment learner were not run either.

## Remediation, plan rev 8

| finding | answer | where in the plan |
| --- | --- | --- |
| 1 | adopted: the reference implementation takes both predictions, `pilot_follow.py` was run again, each mean's record holds its own predictions, and T11 has the case and the mutation | 2a.3, 3 item 6, T11 |
| 2 | adopted: the fixture asserts its r, two separate strata read `mover`, and the mutation is named | T3 |
| 3 | adopted: a fifth limit, with the package numbers, and a sentence in the user guide | 2, 2a.3, 7 |
| 4 | adopted | 2 |

No fix changes the theory, the scope or a study, so no repeat of this review is due.
