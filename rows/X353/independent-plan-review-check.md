# X353: check of the independent plan challenge

Checked: plan rev 5 at `af877fed`, against the library at `e5b8b2c1`. The challenge is [independent-plan-review.md](independent-plan-review.md) (`fa50c2e8`). "Today" is the shipped code. "Rule" is the plan's rule in [evidence-review/proto5.py](evidence-review/proto5.py), a **prototype and not a reviewed change**: the plan's prototype brought to the text of rev 5, with the repairs named below. [run.sh](evidence-review/run.sh) lists every run.

**Recommendation: amend, then implement. No stop, no split and no hold.** Every number in the challenge that was rerun is right. No finding makes an interval worse than today's, so none is a blocker. The rule itself held in every probe with independent rows.

| finding | their rating | verdict | checked severity | new with the plan or older | must close before code |
| --- | --- | --- | --- | --- | --- |
| B1 the cuts count rows, not clusters | blocker | confirmed | **major** | the interval is older, the claim is new | **yes** |
| B2 the mass of the iterated mean | blocker | partly confirmed: a gap in the wording | minor | older | no |
| B3 empty paths remove the covariance matrix and leave the band | blocker | confirmed | **major** | new | **yes** |
| M1 static plans: cost shown, benefit not gated | major | partly confirmed: the law is inside a stated limit, the gap in the study is real | **major** | new | **yes** |
| M2 a wrong order passes the study | major | confirmed | **major** | new | **yes** (T1) |
| M3 paths with no mass counted as empty | major | confirmed in the prototype | minor | new | no |
| M4 prototype, pass probability, order of work | major | confirmed, with no effect on a pilot | minor | new | no |
| m1 one unit against an even spread | minor | confirmed | minor | new | no |
| **E1** (this check) a valid fit crashes | not in the report | | **major** | new | **yes** |

"No" means a sentence or a test in the same amendment.

## B1. The cuts count rows, not clusters

The numbers are right (`exact.py`): no event with probability .0718, hidden error .0513, reach .0176.

Whole fits show the same (`cluster.py`: 25 treated sites of 20 patients, 475 single patients, all risk of visit 2 in the large sites, 400 samples):

| flagged samples (22) | covers | standard error |
| --- | ---: | ---: |
| today | 0 of 22 | .013 |
| plan | 0 of 22 | .013 |
| plan with cuts by cluster total | 22 of 22 | .034 |

**Why major and not blocker.** The plan's interval equals today's, so nothing gets worse. The case needs sites in which nearly all patients share one fate. This is the largest probability of a miss over all hazards of the large sites. The allowance is .025:

| correlation within a site | plan | with cuts by cluster total |
| ---: | ---: | ---: |
| 1 | .396 | .025 |
| .5 | .037 | .000 |
| .2 | .001 | .000 |
| .1 | .000 | .000 |

But section 2.2 claims the bound "for any hazards", and its argument counts rows. That claim is false with clusters.

**Options.**

- **(a) Recommended.** With `id=`, add the cuts by the cluster's total $|C_u|$ in the cell. R is the larger of the two sets of cuts. The argument of 2.2 then holds with the cluster as the unit: a cluster shows no event with probability at most $1-d_u$, and its share of the error is its total times $d_u$. It is one more call of `cell_reach`. Fits without clusters do not change. Clusters of unequal size pay with width, also where outcomes inside a cluster are independent.
- (b) Keep the rule and limit the claim with clusters to a hazard that all rows of the cell share.

T5 takes the example, with cuts by rows only as the mutation. Under (a), `few-cluster-longitudinal-designs` stays "stands", because coverage can only rise, but its ratios in results section 8 need new numbers.

## B2. The mass of the iterated mean

The .0360 is right (.0359 here). It is the chance that the hidden error **at the true mass** exceeds R. The interval also holds the variance of visit 1, which is where the wrong mass comes from. In 1,000,000 draws of the same law (`iterated.py`, worked by hand and not through the package):

| coverage | today | plan | true mass |
| --- | ---: | ---: | ---: |
| all samples | .943 | .944 | .945 |
| flagged samples (4.9%) | .910 | .927 | .952 |

Over seven such laws all samples cover .942 to .951 with the plan and .941 to .951 today. The plan is never lower. The claim in 2.2 is for a cell "beside a known rest", and limit (b) says that the mass reads fitted hazards. The hazard walk has the same randomness, so this is not special to the iterated mean.

**Plan change.** The claim says "with a known mass". Limit (b) adds that on both algorithms the mass is estimated from the followers of earlier nodes, with this law as the example.

## B3. Empty paths remove the covariance matrix and leave the band

Reproduced to every digit (`routes.py`). At visit 2 the standard error goes from .0181 to .0738, the band from nine members to five, and `result.covariance()` raises for the whole result, not only for the affected risk. `contrast()` still works.

- **The refusal is right.** Today's matrix and band leave out the whole hidden share of .14. The added part is not a quadratic form, so no matrix can carry it. The library already refuses for this reason beside every event-free cell.
- **It is not frequent.** In the pilots 0% to 6.0% of samples are newly affected at horizon 3. Today 65% to 100% of the samples of those six cells are refused there already.
- **The plan says the opposite.** Section 1 says "No estimate, label, status or refusal changes" and "Refused. Nothing new". The table of 2a calls the band and the bootstrap unchanged.

**Recommended: accept the new refusal and say so.** The other option, a standard error that `covariance()` contradicts, is worse. Change sections 1 and 2a, the release note and the docs of the band. T9 asserts four things: the matrix refuses and names the estimate, the band leaves it out, the bootstrap interval reads as a diagnostic, and `contrast()` works.

## M1. Static plans

**The law.** Confirmed: a miss of .074 with the rule and .078 today (`exact.py`). About .24 treated patients are expected in the risky stratum, so this is limit "a heavy group of few units" in 2.2. No rule that reads the sample can see that stratum. In the median miss the error is 1.4 times the reach. The plan should add this law to its limits, because "0 of 1,256" reads as if static plans had no such case.

**The study.** The gap is real. Static plans are the most common use and they pay for the rule (SE ratio 1.36 to 1.75 in `boundary-node-ltmle`), yet no gated cell shows what they gain. The plan says that a gate would read X357's subject. That holds for the law of `static`, whose risk is the same at each visit. It does not hold when the thin stratum has little risk at visit 1 (`laws5.py`, 300 samples, horizon 2, all reported estimates):

| hazard of the treated by visit, W = 1 / W = 0 (30% and .4% treated) | flagged | today | rule | not flagged |
| --- | ---: | ---: | ---: | ---: |
| .15, 0, 0 / .15, .4, .4 | 81 | .531 | .914 | .890 |
| .15, 0, 0 / .02, .4, .4 | 74 | .257 | **.973** | .881 |

**Plan change.** Gate the second law at horizon 2 like `swapped`: the coverage floor, the paired gain and today's form as the control. It needs a pilot of 1,000 first. Most of its flagged estimates read `experimental` (62 of 74), which the page must say. A gate on static width is not needed: the SE ratios are published, and the bound is wide by design.

## M2. A wrong order passes the study

Confirmed. In `unequal` and `swapped` the order by $1/g$ equals the order by $q/g$, and the other gated cells have one order. On known chances (`exact.py`) both orders miss 0 in both laws. T1 as written has the same blind spot, because it does not fix the treatment chances of its two groups.

A law that separates them has 10% of rows with share .5, chance .05 and a treated hazard, and the rest with share .003, chance .03 and hazard 0. Flagged samples at horizon 1:

| hazard | flagged | today | order $q/g$ | order $1/g$ |
| ---: | ---: | ---: | ---: | ---: |
| .25 | 22 of 300 | .727 | 1.000 | .773 |
| .2 | 54 of 400 | .833 | .981 | .870 |

**Plan change.** T1 gains the challenge's witness (9,800 rows with g .01 and q .001; 200 with g .02 and q .2; 98 and 4 followers; hazard .4): R is .0024 and the hidden error .0016. The mutation "order by $1/g$" gives .0007 and must fail. That closes the finding. A study cell is optional, because samples there are flagged in only 7% to 14%.

The second half, that an inflated reach would pass the study, is true but closed: T1 asserts that the reach **equals** the hidden error wherever $\kappa > 1$. Extend that equality to the cases with two groups.

## M3. Paths with no mass counted as empty

Confirmed (`held_one.py`). The extra record has reach 0, and the standard errors agree to the last digit with and without it. Such a sample is flagged through the cell held at 1 anyway, so no gated number moves.

Only the table "Samples with an empty path" in results section 5 is wrong. Horizon 3, 1,000 fits, true empty paths only:

| cell | samples, was | samples, now | today | rule |
| --- | ---: | ---: | ---: | ---: |
| `primary` | 70 | 36 | .972 | .972 |
| `rare` | 189 | 59 | .627 | .864 |
| `rare_high` | 352 | 81 | .864 | .951 |
| `rare_mid` | 73 | 32 | .656 | .875 |
| `rare_low` | 23 | 17 | .882 | 1.000 |

**Plan change.** Replace that table. T9 uses three nodes, and adds a predecessor held at 1 (no second cell) and a mixed dose. By reading, the prototype has no empty-path branch for slot keys of a held mixed dose. The implementation needs one.

## M4. Prototype, pass probability, order of work

- **Prototype.** The differences are real. With weights $10^{12}$, 100 and 10 its rounding gives a reach of .004 where rev 5 gives .106 (`small.py`). None acts in the pilots: on 540 estimates of three pilot laws the two prototypes agree to the last bit (`identical.py`), and all eight pilots repeat results section 7 at the gated horizon.
- **Pass probability.** `joint.py` resamples the eight pilots with every leg: **.94** for the whole study, where the plan says .97. The weakest legs are the SE ratio of `primary` (.946) and the control of `rare_mid` (.996). The SE-ratio leg uses a normal approximation of its Monte Carlo error. The size of 2,400 stands.
- **Order of work.** Section 8 says "T3 to T8". It must say T9. The study after the implementation is the project's normal order, and the pilots are the early signal.

## m1. One unit against an even spread

Confirmed: 4 against 3.41. The rule does not need the sentence. Say only that the even loading reaches R alone and never subtracts.

## E1. A valid fit crashes

Code item 2 drops every shipped cell without a follower and adds a joint cell only for keys with positive mass. `constant_nodes` stays. If the only rows that the policy sends to a level have observation weight 0, the cell is dropped and nothing replaces it. `sequential.boundary_cells` then raises `AssertionError: the hazard fit of 'q' at t=1 flags the nodes (1,) but carries no boundary cell`.

`weight0.py` does this with a subset analysis through `weights=`: a policy that treats only when W is 1, and weight 0 for those rows. Today the fit works (risk .1035, standard error .0112).

**Smallest repair, tried.** Keep the shipped cell, with loading 0, when no other cell remains. The fit returns today's numbers, and the 540 pilot estimates stay bit-identical. T5 gains the case.

## Also probed, nothing wrong

A policy that draws treatment at each of six visits, 800 rows, 99 samples (`long.py`). Such fits hold up to 38 flagged cells on average, so the rule could have become very wide. At visit 6 the SE ratio goes from 1.05 to 1.19 and coverage from .938 to .979. At visit 5 it goes from 1.00 to 1.03. No sample is newly refused.

Not run: competing causes, cross-fitting, replicate weights, the jackknife and replays with the repairs.

## Repeat challenge

**One short repeat is due** under [early-challenge.md](../../guide/early-challenge.md): the amendments of B1 (theory, standard errors), B3 (scope) and M1 (study) change what that page names. It reads only those three and E1, before the library code. M2 closes with its test. B2, M3, M4 and m1 close with text. The count of flagged fits (section 8, first step) can start now.

## What rev 6 of the plan does with each finding

Written by the plan's author, not by the check.

| finding | rev 6 |
| --- | --- |
| B1 major | option (a): with `id=`, cuts by the cluster total beside the cuts by weight, with their argument (2.2). On 12,075 random laws of clusters that fail together the cuts by row miss more than .03 of the time in 502, and with the cluster cuts none does. One condition is new: the cluster cuts need a cluster with two rows in the cell, so that `id=` with one row for each value changes nothing. T5 has the example and the mutations. The ratios of `few-cluster-longitudinal-designs` are read again |
| B2 minor | the claim says "with a known mass"; limit (b) has the law; T3 has the case of 8 survivors |
| B3 major | the refusal of the matrix, the loss of the band and the diagnostic bootstrap are accepted and stated: sections 1, 2a.2 and 7. T9 asserts the four outcomes |
| M1 major | gated cell `static_late` at horizon 2 with the floor, the paired gain and today's form as control, after a pilot of 1,000 fits (.255 today, 1.000 with the rule). The adverse static law is in 2.2 |
| M2 major | T1 has the witness and the mutation "order 1/g"; the reach equals a hand-computed R in the cases with two groups |
| M3 minor | the table of empty paths and the held example are read again; T9 has three nodes, a node held at 1 and a held mixed dose; the code item names the missing branch |
| M4 minor | section 3 points to the prototype that matches the text; pass probability .94 over nine cells; section 8 says T9 |
| m1 minor | the sentence is gone |
| E1 major | the shipped cells stay with reach 0 when a regimen would have none left (2.2, code item 2). T5 has the case |
