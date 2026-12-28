# X340 check of the repeat of the independent challenge (rev 14)

Checked: [the repeat](independent-plan-review-repeat.md), plan rev 14 (its changes only) and the library at `ad6f53f6`. "Main" is the line of 5% clipped rows. "The ratio alone" is $R<.95$ with no reach. "Rev 14" is $R<.95$ with a reach of at least .65.

**Result.** One blocker is left, so the hold stays. It is the report's B4 in a wider and more ordinary form: with folds and a few thin groups, one follower with a raw 0 hides the error of all the other clipped followers. A change to one definition closes both forms. I measured it. **Shipping the ratio alone is not the better end**, as long as the owner accepts coverage near .90 for the added intervals.

| finding | their rating | verdict | severity here | new or older | close before |
| --- | --- | --- | --- | --- | --- |
| B4, one quiet follower hides the others | blocker | confirmed, and wider than reported | **blocker**, in the form with a raw 0. The reported form alone would be a major | main shows these intervals too. The ratio alone withholds them, and the reach brings them back | code |
| M1, the variance bound | major | confirmed; it can be repaired and need not be deleted | major, text only | new in rev 14 | code, text |
| M6, pooled retention | major | partly confirmed | minor | new in rev 14 | code, one sentence and one test |
| Minor, B1 in pilot rule (c) | minor | confirmed | minor | new in rev 14 | the declaration |

The report's list of the earlier findings agrees with what I read, except that its M1 is now answered below.

In the tables an entry is the share of draws shown, then the coverage of the shown clipped intervals and of the unclipped fit on the same draws. The unclipped fit is in sample. Laws have 200 to 250 draws unless stated. A coverage of .75 from half of them has a Monte Carlo error of about .04.

## B4. One quiet follower: confirmed, blocker

**The reported frame** reproduces to every digit ([witness.py](evidence-review/witness.py)): ratio .183, reach .343, and 5.37 with the empirical probability. With random strata, treatments and outcomes (300 draws) rev 14 shows .583 of the `always` intervals and .643 of the contrasts. They cover 0, and the unclipped fit covers all. This form needs a treatment model that is wrong by a factor of about 2,500 in a group that is quiet. On ten laws with a logistic model that misses a floor of the true probability, it did not hide a harmful interval. By itself I would rate it a major.

**The form that the report missed needs no wrong treatment model.** Section 2 reads the error size "over those with a raw 0 alone when there is one". So one follower with a raw 0 and an ordinary residual replaces all other clipped followers. With folds, a thin group often has no follower in some training rows, and its held-out follower then reads a raw 0. The engine's default is ten folds.

The laws have one visit, empirical cell probabilities, a constant outcome model, a clipped group whose mean is off by $D$, and a few thin groups that are not off ([quiet_laws.py](evidence-review/quiet_laws.py), law `groups`). The contrast of `always` and `never`:

| rows, bound, folds, $D$, thin groups | draws with a raw 0 | main | ratio alone | rev 14 | the repair |
| --- | --- | --- | --- | --- | --- |
| 20,000, .1, 5, 4 sd, one | .38 | 1.00: .740 / .996 | 0 | **.348: .736 / 1.00** | .008 |
| 20,000, .1, 5, 4 sd, four | .86 | 1.00: .756 / .996 | 0 | **.640: .800 / .994** | 0 |
| 20,000, .1, 10, 4 sd, four | .84 | 1.00: .755 / 1.00 | 0 | **.640: .797 / 1.00** | 0 |
| 40,000, .1, 5, 4 sd, four | .82 | 1.00: .630 / .990 | 0 | **.525: .714 / .990** | 0 |
| 40,000, .05, 5, 4 sd, two | .53 | 1.00: .505 / 1.00 | 0 | **.300: .683 / 1.00** | 0 |
| 20,000, .1, 5, 2 sd, four | .86 | 1.00: .868 / .964 | .004 | .612: .902 / .954 | .080: .950 / 1.00 |
| 20,000, .1, 5, binary, .05 against .75, four | .86 | 1.00: .855 / .980 | 0 | **.685: .825 / .978** | 0 |
| 8,000, .1, 5, binary, .05 against .75, four | .85 | 1.00: .808 / .996 | 0 | **.448: .804 / 1.00** | .008 |
| **100,000, .2, 5, 4 sd, four** (100 draws) | .85 | 1.00: .720 / .950 | 0 | **.730: .712 / .959** | 0 |
| 4,000, .1, 5, 4 sd, four | .84 | 1.00: .872 / .984 | .004 | .580: .931 / .979 | .056: .929 / .929 |

The wrong group has 4 to 20 followers in these rows, and about 50 in the one with 100,000 rows. So the failure is not confined to the "dozen or fewer" that section 2 names, and the coverage falls under the stated .80. It is a blocker for the same reason as B1 of the first challenge: the row exists to stop these intervals, the ratio stops them, and the reach shows them again.

**The repair.** $s_t$ becomes the largest of **four** root mean squares of $e_t$:

1. over the followers, by their bounded weight (as now);
2. over the clipped followers with a positive raw probability, by the omitted weight (as now, but also when a raw 0 exists);
3. over the followers with a raw 0 (as now, but it no longer replaces the second);
4. over all clipped followers, by the row's weight and the policy's numerator without $1/g$ (new).

It only adds terms to a maximum. So the reach can only rise, and the repair can only withhold more. It moves no estimate, curve, error or ratio.

- **It is not the rejected alternative** of an unweighted second root mean square. That one *replaced* the weighted reading. Here both are read.
- **The report's fix does not work.** Refusing the exemption when one unit holds over half of the omitted weight still shows .270 of the random draws of its own law, covering 0, because two quiet followers share the weight. It also ends the exemption where it is needed: 23 of 39 registered readings then lose over 5%, the same as with the ratio alone.
- **The report's other suggestion**, only the fourth term, closes its frame but not the form with a raw 0 (.640: .800 / .994 on the second row).
- **Cost on the registered few-cluster study** (250 draws each of `k2_l3_censored_end` at 30 clusters, `k3_l3_none_end` at 39 and `k3_l3_censored_end` at 39 with equal and unequal sizes, both fits, 39 readings at or above a floor):

| rule | readings that lose over 5% (lower limit) | mean loss | largest loss |
| --- | --- | --- | --- |
| ratio alone | 23 | .149 | .604 |
| rev 14 | 2 | .017 | .224 |
| **the repair** | **2** | **.018** | **.244** |
| the report's concentration rule | 23 | .133 | .432 |

Both readings are `stochastic_mean` on `k3_l3_censored_end`, which the plan already excepts. The study cell B1 is unmoved (.370 shown before and after, 400 draws), and so are the laws *Stay* and *tail*.

**Tests.** Test 13 gets the frame of the report, and one draw with five folds from the second row above. Each must be withheld. The mutants are the maximum without the fourth term, and the second term dropped when a raw 0 exists. The study needs no new cell for this if test 13 holds both, because the definition is exact. The design review may still ask for one.

## M1. The variance bound: confirmed, and repairable

The example reproduces: 104 clipped followers, a reach of .524, and a true ratio of the errors of 1.250 against the stated limit of 1.051. In random laws the stated limit fails in .10 to .75 of the draws that have a clipped follower ([random_laws.py](evidence-review/random_laws.py)).

The error is in $k$. With the omitted weights $o_i=1/g_i-1/g_{b,i}$, Cauchy-Schwarz gives $\sum o_i^2e_i^2\le\max_i o_i\sum o_ie_i^2$. So the limit $1+C/\sqrt k$ holds with the **effective** count
$$k=\frac{\sum_i o_i}{\max_i o_i},$$
over followers, or over the cluster sums of $o$ in a clustered fit. In the example $k=4.40$, and the limit is 1.250, which the example attains. In 70,000 random laws it never failed on a draw whose mass is at least the followers' own. This was derived and checked for one visit. With several visits the mass uses the bounded weight of the visit before, so it can be under the followers' own when that visit is clipped too.

**Smallest change.** Define $k$ as above, say "for one visit", and keep the four coverages, which are functions of $k$. Section 7 and the scope say "followers or clusters that carry the clipped weight" in place of a plain count. No rule reads this bound, so it needs no gate.

## M6. Pooled retention: partly confirmed, minor

The facts are right. With `hazard_pooling="pooled"` the fit never calls `_retention_factor`, so nothing predicts at each arm. The observed-arm record is the same on both routes (.2 on 800 rows, 1 on 39,200, ratio .328).

It is minor because the rule itself is safe. Condition 1 of section 2 gives no exemption where the retention at each arm cannot be predicted, so this route takes the ratio alone. Only the code table leaves it open. In that table `None` means both "not needed" and "not available".

**Smallest change.** The table names pooled retention among the routes that file `inf`, and test 13 runs P1 with pooling. A new pooled prediction is not worth its code. The table also says that with eliminated competing events the retention at each arm is the **product** of the censoring and the competing factor, as the library multiplies them. The joint learner's supplied factors are no gap, because that route refuses random plans.

## Minor: B1 in the pilot rules

Confirmed. Section 5 gives B1 a pilot line of .90 "in rule (c)", and rule (c) names K and E cells only, at .92. Write B1 with .90 and K4 with its own line into rule (c).

## Is the ratio alone now the better end?

**No, if the owner accepts coverage near .90 for the added intervals.** This is the fourteenth round, and four rounds in a row (reviews 9 and 10, the challenge and its repeat) found a hole in the reach. Since rev 10 nobody found harmful intervals that the ratio alone shows, only good ones that it takes away. That is a fair reason to stop. So I searched for the next hole and did not rely on one more reading. Random laws have one visit and seven groups, three of them thin, with random sizes, probabilities, bounds, rows and outcome errors. The table pools two seeds of 6,000 laws for each number of folds, on the laws where the unclipped fit covers .92 ([random_folds.py](evidence-review/random_folds.py)). The formulas agree with the library's fits to 1e-4 in sample ([random_laws_check.py](evidence-review/random_laws_check.py)).

| folds, rule | draws shown | laws whose shown intervals cover under .90 | under .85 | laws that lose over 5% of draws, which cover .925 |
| --- | --- | --- | --- | --- |
| 5, main | .996 | .298 | .255 | .003 |
| 5, ratio alone | .145 | .004 | .000 | **.651** |
| 5, rev 14 | .485 | **.024** | .012 | .332 |
| 5, **the repair** | .452 | **.003** | .000 | **.360** |
| 10, main | .997 | .298 | .254 | .004 |
| 10, ratio alone | .162 | .003 | .000 | **.649** |
| 10, rev 14 | .500 | **.021** | .011 | .314 |
| 10, **the repair** | .469 | **.003** | .000 | **.340** |

- **The repaired rule lets through no more bad laws than the ratio alone** (.003 against .003 to .004), and it loses good intervals in just over half as many laws. In sample the two rules are also alike (.002 and .002).
- **On the registered study** the ratio alone takes over 5% of the draws from 23 of 39 readings, and 21 of them meet the plan's own stop condition. The repaired rule leaves the readings that are already named.
- **The coverage of the added intervals** is .978 on average over the laws with folds, .94 at the 5% point and .92 at the 1% point. In sample the 1% point is .89, and with a known mechanism it is .84 to .86.

**Where the repaired rule can still fail.** With a treatment model that is far too low in one group (10 to 1,000 times), .006 of the laws have shown intervals under .85, against .011 before the repair and none for the ratio alone (in sample, two seeds). In the worst ones that I looked at, one to three followers carry the weight. The search covers one visit only.

**When the ratio alone is the right end:**

1. The owner does not accept .90. Then the reach goes, as section 9 says.
2. One more blocker is found in the reach, in the plan or in the finished change. Then stop repairing it. Ship the ratio alone, state the losses of the few-cluster study, and open a separate row for the exemption. I recommend writing this into section 2a now, so that no fifteenth design is started.

**The open question to the owner** stays as it is asked. Its numbers for the added intervals (.89 to .92, and .80 to .87 with few followers or clusters) are right for the repaired rule and too good for rev 14.

## Is a repeat due?

Yes, a narrow one. The repair changes labels, and a blocker must be cleared. It should read only the new definition of $s_t$, the text of M1, and the row for pooled retention, and run `random_folds.py` with a new seed. No other part of the plan needs to be read again. If the text matches the definition measured here, that session deletes the hold. The independent review of the finished change then reads the code.

## Not checked

The repair on several visits was run only through the registered designs and the law *Stay*. The hazard route is not concerned, because its error size is 1. Upper bounds, separable effects, trims and the census rule were read and not simulated again.
