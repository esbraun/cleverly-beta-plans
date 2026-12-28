# X334 plan review, sixth pass

Date: 2026-12-28

Reviewed: [plan.md](plan.md) rev 6 at plans commit `f17a8e26ebdb04c284e0787ad31d8abbc97d6aac`, against cleverly-tmle `0c2e4d0b`. Only the changes since rev 5 and what they touched were reviewed: the rewritten added variance of section 2, the new choice between the two rules, sections 2a.3 and 2a.4, section 3 items 2, 4 and 6, T3, T5, T8, T11 and T12, the changed study cells and their gates, and the evidence scripts.

**Verdict: revise the plan before implementation starts.** There is one blocker, three minors and one nit. Rev 6 closes all six findings of the fifth pass, its tables reproduce, and with unequal weights the rule holds up very well. But units with exactly equal weights are still read together, and the plan's reason for accepting that is wrong. It says that a fitted mechanism breaks the ties and that no `supported` law under .92 was found. A constant or an L1-penalized treatment learner keeps the ties, the label is then `supported`, and the new interval covers .80 at a law where today's covers .99. A small change to the order repairs it.

The commands use `P=/home/user/cleverly-tmle/.venv/bin/python`, with `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`, and run from `/tmp/x334-review6/`. "Nothing added" is the skew-widened t without the added variance.

## Blocker

### 1. Equal weights with a fitted mechanism hide a constant part, and the interval reads `supported`

**Severity:** blocker, because a shipped `supported` interval would be clearly wrong and clearly worse than today's. The laws are narrow: S must hold two parts with very unlike risks, and few treated rows.

**Cause.** The first set of cuts keeps units of equal weight together. If one part of S shows only events and another shows none, the tied cut holds both values. It is then not hidden. A saturated outcome model leaves no residual in either part, so V is about 0 as well, and nothing is added. Section 2 states this limit for "a known mechanism that is equal over two strata". Section 2a.3 says that "with a fitted one the strata get their own weights and are read apart", and leaves the label alone "because through the package no `supported` law was found under .92". Both statements were checked only with a saturated logistic mechanism. A known mechanism does read `experimental` for a policy. A fitted mechanism that does not separate the two parts reads `supported`. A constant learner does this, which is a natural choice in a randomized trial, and so does a penalized one that drops the covariate.

**Package fits.** `$P tie2.py 1000 0 h:dummy` (and `l:dummy`, `k:dummy`; `$P tie2.py 600 0 h:lasso h:fitted`) compares "treat all" with "treat all except in S". The treatment chance is .1 for everybody, and the risk outside S is .20. The outcome model is a saturated logistic regression. Part A has the high risk and part B the low one, the same for treated and untreated.

| law | rows | part A: share, risk | part B: share, risk | treatment learner | label `supported` | MOVER (today) | nothing added | rev 6 | repaired order |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `h` | 6,000 | .33%, .95 | 5%, .04 | `DummyClassifier` | 1,000 of 1,000 | .989 | .750 | **.797** | .994 |
| `h` | 6,000 | .33%, .95 | 5%, .04 | L1 logistic, C .02 | 600 of 600 | .987 | .750 | **.797** | .993 |
| `h` | 6,000 | .33%, .95 | 5%, .04 | saturated logistic | 600 of 600 | .975 | .750 | .993 | .993 |
| `l` | 10,000 | .2%, .95 | 3%, .04 | `DummyClassifier` | 1,000 of 1,000 | .991 | .778 | **.818** | .998 |
| `k` | 6,000 | .33%, .80 | 5%, .04 | `DummyClassifier` | 1,000 of 1,000 | .976 | .836 | **.911** | .994 |

The standard error is at most .016. A static contrast of the rows of S covers .775, .803 and .887 at `h`, `l` and `k` (first 200 fits). So it has the same weakness, as the plan says. But it warns: it reads `experimental` with the status `sparse_arm_plugin` in 186 to 193 of 200 fits, and the rest are withheld. The policy contrast does not warn.

**How common it is.** `$P dtie.py 0 5000` draws laws with two or three parts in S and one common chance of .1, .2, .3 or .5 (numpy with `reach.draw`, 4,000 draws a law). Of 4,729 laws, rev 6 is under .92 at 149, with a lowest coverage of .704. MOVER covers .93 or more at 139 of these 149. MOVER itself is under .92 at 32 laws. With no risk in S above .5, 6 of 954 laws are under .92, the lowest at .867, and MOVER covers over .94 at all six. The plan's own search shows the same: at 12 of its 90 weak laws rev 6 is under .92 and MOVER at .93 or more, for example .732 against .946 at seed 2, law 334. Section 2a.3 compares these laws only with the static contrast, not with today's interval.

**With unequal weights the fault is gone.** `$P dirs.py 0 6000` draws the same kind of S with weights that never tie. One of 5,671 laws is under .92, at .918.

**Fix.** Break ties in the weight by the fitted outcome risk Q_a at the group's level. For a cut that shows only zeros, order the tied units by Q_a upward. For a cut that shows only ones, order them downward. Nothing else in section 2 changes. `fixtie.py` is the change for one group, and its results are in the last column above. On the 4,729 tied laws no law is then under .93, and the lowest is .9305 (`$P dtiefix.py 0 5000`, which reads the strata that show one value together, as the tie order does with a saturated outcome model). The mean SE factor of the median law goes from 1.000 to 1.042, and of the 95% point from 1.90 to 2.71. Where S is one stratum, or the weights are all different, the rule does not change, so by reading it no predicted number of section 5 moves. Then:

- say in item 6 that the record of a mean holds Q_a at every level, for followers and for the other units;
- add law `h` as a study cell with the coverage floor, and with a constant treatment learner. The rule without the tie order fails it, so it can go red for this fault;
- add the case, and a mutation that reads ties together, to T11;
- correct the limit in section 2, and the sentences on ties and labels in section 2a.3.

## Minors

### 2. The added variance is not defined for two means of different outcomes or populations

**Severity:** minor. Section 1 says that the change reaches `result.contrast()`. Section 2 derives the sum for two policies, one outcome and one population. The library also records components for the difference of the risks of one regimen at two times, and for a mean over all rows less the same mean in a stratum. `$P routes.py` and `$P routes2.py` print r of .579 for the first and .594 for the second, both on `mover`. Both share rows, so they will take the new rule. In both the two policies are the same, so every gap is 0 and `hidden_variance` returns 0. The rows that decide the difference are never checked, and the plan does not say so. For two different regimens at two different times, "the outcome" of the shared record is not even one variable.

These contrasts read `experimental`, so no label is wrong. **Fix:** let the record name its outcome (time and cause) and its target population. When the two records differ in either, add nothing, keep `experimental`, and give the reason that item 6 gives for means without a record. Add one such pair to T11.

### 3. "Share rows" has two readings for regimens

**Severity:** minor. A row shares when it "has a positive weight in both" means. With several nodes a mean has a weight at each node. The regimens (1, 1) and (1, 0) share the node 1 weight of every row with treatment 1 there, but no row follows both to the end. On a survival outcome a row whose event comes before node 2 has a full weight in both. "Two static arms never do" and T3's "`mover` for the other static pairs" do not settle it.

The choice moves the interval. `$P routes3.py` fits this pair on 2,000 rows with two event times: r has a median of .14, MOVER covers .944 and the new rule .954, at 1.13 times the length (800 fits). **Fix:** say "a positive weight at any node", which is the reading that fits section 2 (`s_k` above 0 after node 1). Say too that a stratum's rows are compared by their index in the whole data and not by their place in the stratum. Add the pair to T3.

### 4. The cost for two nearly static policies is not reported

**Severity:** minor. One shared row moves a pair from MOVER to the new rule. `$P nearstatic.py` compares "treat all" with "treat only when V is above 2", which share about 2% of the rows. There is no effect, and r is .01. V also drives the treatment, with a log odds slope of 1.

| rows, risk | label `supported` | MOVER (today) | new rule | length over MOVER, nothing added | length over MOVER, new rule |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4,000, .02 | 366 of 400 | .948 | .992 | 1.01 | **1.47** |
| 1,000, .05 | 81 of 400 | .958 | .992 | 1.01 | 1.38 |
| 4,000, .10 | 365 of 400 | .930 | .935 | 1.01 | 1.02 |

At the first law today's interval is right, with about 80 events, and the new one is half as long again. The interval is not wrong, only long. Section 2a.3 gives such a cost for tilts and never against MOVER at a small r. **Fix:** report these numbers beside the cost of the tilts, and say in the docs and the changelog that two nearly static policies with rare events get longer intervals. No change of the rule is asked for.

## Nit

### 5. The number of laws of the search is not given

The table of section 2a.3 comes from 4,900 laws per seed. `reach.py 5000` gives 4,979 and 4,970 usable laws, and not the 4,879 and 4,870 of the table. With the first 4,900 laws all counts agree. Write the command, `reach.py 4900 1` and `2`, beside the table.

## Checks

1. **Findings of the fifth pass.** Finding 1 is closed for unequal weights. What is left of it is finding 1 here. Finding 2 is closed: followers and the full weight are defined, survival events included. Finding 3 is closed: `e_i` is defined and is 0 at other levels. Finding 4 is closed: `variance`, `std_error` and the diagonal have one meaning each. Finding 5 is closed. Finding 6 is closed: `node_one` passes the full weight.
2. **The formula.** Mass, node weight, full weight, `s_k`, d, q and V agree with the identity of the fifth pass. The weights of the library are scaled to a mean of 1, so `n^-2` in V and `sum w` in R are on one scale. The first and third consequences hold: a hidden cut of equal weights raises the variance to that of (3.69 / 1.96)^2, or 3.5, events. No finding beyond 1.
3. **The reference implementation.** `hidden_variance.py` does what section 2 says for one group and a binary outcome (d of 1). `reach.py` uses the same formula with a known mechanism, with ties read together. No finding.
4. **Thin parts at a later node.** The second set of cuts sees followers only, so a part without any follower at node 2 cannot show there. `late_run.py` thins the second part of `late_parts` in three ways (300 fits each, set by the variables G2B, PB, RA and QB: .02, .3, .4, .3; .05, .2, .1, .5; .05, .1, .05, .6). The new rule covers .949, .952 and .972, and MOVER .718, .671 and .755. All fits read `experimental` or are withheld. No finding.
5. **Continuous covariates.** `$P cont.py 300 0 p q r s` puts the high risk at both ends of a normal covariate, with a main-terms mechanism. The new rule covers .973 to .997 and MOVER .963 to .997. No finding.
6. **The choice between the rules.** It is well defined for static arms, strata, policies, stochastic policies, continuous treatments (by densities) and two-phase fits (by the weights of the second phase). Tilt sensitivity keeps the rule of its arms. No finding beyond 2, 3 and 4.
7. **The search.** Seeds 1 and 2 with the first 4,900 laws give 362 and 365 laws at r of at most .3, 4,517 and 4,505 above, and every count and lowest value of the table to within .001. `$P reach_static.py` gives 90 laws, 17 with 4 to 26 rows (lowest .777) and 73 others, 71 of them under .93 for the static contrast, with a largest excess of .008. `$P reach_small.py` gives 796 laws, the lowest .937, with 300 and 61 under .93 for the other two rules. No finding beyond 5.
8. **The cost.** `$P reach_cost.py` agrees with the plan: 1.98, 1.13 and 1.00 at a risk of .01, and 1.31 for the 95% point at .05. No finding.
9. **The package tables.** They were rerun with fewer fits, through `pr6.py` (300 to 4,000 a law), and `pilot_follow.py` and `reach_package.py` with 150 to 300. For example `two_ways` .9593 and 1.0145 over 4,000 fits, `two_parts` .995 against .867 and .980, `low_corr` .996 against .908 and .863, and `hidden_side` .998 against .844 and .990. The static pair, `policy_pair` and `small_fitted` were not rerun. Everything agrees within its error. No finding.
10. **Study gates.** With the reach 1.25 times too large, `hidden_side` has a length ratio of 1.576, over the limit of 1.5. With 1.5 times, `two_ways` has 1.0448, over the limit of 1.03. So both gates can fail, and the right rule passes them with high chance. The floors of `two_parts` and `low_correlation` fail for the rule with nothing added, and the second one for MOVER too. No cell can fail for finding 1.
11. **T3, T5, T8 and T12.** Each can fail for the reason it names. T8 tests the shared row and the limit apart, and its mutations cover both. T3 needs the pair of finding 3. No other finding.
12. **T11.** Its mutations cover the order by gap, the second set of cuts, the ended follow-up and the plain V. It has no tied case (finding 1) and no pair of unlike outcomes (finding 2).
13. **Not run.** Observation weights, missing outcomes, three levels, continuous treatments, two-phase fits and tilt sensitivity were read and not simulated.

## Remediation, plan rev 7

| finding | answer | where in the plan |
| --- | --- | --- |
| 1 | adopted in a wider form. A third set of cuts orders the units by the predicted outcome over the whole group, and not only inside ties of the weight, because weights can also vary without telling the parts apart. The laws `h`, `k` and `l` cover .993 to .998. No law of the tied search is under .93, and the main search goes from 90 weak laws to 27. The cell `tied_parts` and a T11 case join, and the two statements are corrected | 2, 2a.3, 3 item 6, T11, 5 |
| 2 | adopted: a record names its outcome and population, and unlike records add nothing and keep `experimental` with the reason | 2, 3 item 6, T11 |
| 3 | adopted: a positive weight in both at any node, with rows compared by their index in the whole data | the head of the plan, T3 |
| 4 | adopted: the cost is reported, and goes in the docs and the changelog | 2a.3 |
| 5 | adopted | 2a.3 |
