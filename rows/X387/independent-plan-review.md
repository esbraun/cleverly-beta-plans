# X387: independent review of plan rev 1 and its study design

2027-01-01. Plan at plans `7207b49c`, library at `ce2f794c`. Scripts and how to run them: [independent-plan-review/](independent-plan-review/README.md).

**Verdict: amend, then one reading of the amendment. Do not start the study.** 0 blockers, 3 majors, 4 minors. Giving the interval back is right, and the list of fits that stay closed is right. The size of the allowance is not: it ignores how many followers were seen. A rule that reads the count covers at least .979 in every one-visit law below and is much narrower wherever there are many followers.

## 1. The two questions

**Does "the larger of two bounds" hold?** At one visit, yes. At two visits the plan drops the second bound, and then it falls short (M2).

In X385 the maximum failed because an early group and a last-visit group stood for different people. Here both bounds describe the same people. Let P be the share of people whose plan gives them the level at the last visit, counted with the weights that the estimate itself uses. When every scored follower there shows 0, targeting forces their fitted risk to 0, so the error of the mean is at most P times the hidden risk, whatever the treatment model says. The scored followers, whose coefficients make the first bound B, are a part of those people. With a right treatment model B and P estimate the same number. With a wrong one P is the right one. So the larger of the two is enough, and no third group is left out.

X385's own counterexample, read as one mean, has one hit and would be given back. Its truth is .258 or .275. The plan's interval is [.002, .638] and holds it ([pairlaw.py](independent-plan-review/pairlaw.py)).

**Is a mean length of .97 useful?** No, and withholding is not the answer either. The length comes from the rule and not from the data (M1). With about 78 followers and no event, the hidden risk is at most .046 at the usual limit. The plan prices it at 1. Priced by the count, the same intervals have a mean length of .125 and cover 146 of 146.

## 2. Findings

### M1 (major). The allowance ignores the number of followers, so it never shrinks

The plan adds (B/z)², where B is the full mass of the level. That supposes a hidden risk of 1 behind any number of zeros. Half treated, with the event rarer as the study grows so that the level stays constant ([large.py](independent-plan-review/large.py)):

| people | hidden interval today | plan | limit by count |
| ---: | ---: | ---: | ---: |
| 400 | .074 | **.967** | .124 |
| 2,000 | .033 | **.966** | .043 |
| 10,000 | .015 | **.965** | .017 |

Why the plan went this way: its first candidate used the usual limit h and covered .911 in the law with four followers. The fault there was not h. It was adding squares. A hidden risk moves the estimate by a fixed amount, and the noise comes on top of it. Its square must not be added to a variance. The review of X426 found the same fault.

**Repair, tried** (`limit` in [own.py](independent-plan-review/own.py)). Use

    SE = sqrt(V) + D/z,   D = max( worst(c), P (1 - (alpha/2)^(1/m)) )

with m the scored followers of the level, c their coefficients, and worst(c) the largest sum of |c_i| p_i over all risks with prod(1 - p_i) >= alpha/2. It has a closed form: p_i = max(0, 1 - lambda/|c_i|), with lambda set so that the product is alpha/2. With equal coefficients every p_i is the usual limit h. So unlike risks and unequal weights are covered without a further assumption on the scored rows. The P term does assume that the unscored people have risks like those seen, as the library's other limits do. The quarter-variance term goes: with one follower D/z is .4975 times the coefficient against .5, and from two on it is the larger. Stored as `_hidden = _added = SE² - V`, nothing else in section 3 has to change.

*Derivation.* If the product is below alpha/2, a constant level had probability below alpha/2. Otherwise the error splits into a shift of at most D and the noise that V measures. |error| <= D + z sqrt(V) then fails with probability at most alpha + alpha/2, before the approximation of V and of the logit scale. Root of a sum of squares has no such bound.

Coverage and mean length on the same fits, given a constant level:

| law | fits | median m | today, hidden | plan | limit by count |
| --- | ---: | ---: | --- | --- | --- |
| a tenth treated, n = 400 | 257 | 15 | .965, .098 | 1.000, .233 | 1.000, **.144** |
| 2%, risk .1 against .2 | 233 | 7 | .940, .064 | .979, .076 | .991, .081 |
| 2%, risk .005 against .4 | 235 | 8 | .936, .078 | .966, .090 | .987, .095 |
| 5% treated | 188 | 19 | .941, .073 | 1.000, .127 | .979, **.091** |
| half treated | 146 | 78 | .938, .076 | 1.000, **.963** | 1.000, **.125** |
| five folds, 2% | 478 | 8 | .958, .079 | .987, .090 | .992, .095 |
| six rows of weight 30, risk .5 | 70 | 13 | .514, .134 | 1.000, .479 | 1.000, **.341** |
| wrong treatment model | 184 | 1 | .810, .070 | 1.000, .298 | 1.000, .326 |
| a tenth treated, n = 4,000, risk .01 | 82 | 158 | .927, .031 | 1.000, **.207** | .988, **.036** |
| four followers, exact (plan's 2a) | | 4 | .622, .012 | .984, .024 | **.992**, .025 |

With very few followers the two are close, and the count rule is 2% to 9% longer. With many it is almost eight times shorter at 400 people and 57 times at 10,000.

### M2 (major). At two visits the plan leaves out the share of people

The plan raises B to the policy mass "at one visit" only. At two visits a fitted chance that is too high makes B too small in the same way. Law: 15% of people get treatment at the second visit, their true chance is .03, the logistic model is linear in W, n = 1,000 ([attack2.py](independent-plan-review/attack2.py)).

| law | fits | today, hidden | plan | limit, B only | limit with P |
| --- | ---: | --- | --- | --- | --- |
| two visits, wrong model | 130 | .869 | **.869** | .915 | **1.000** |
| two visits, right model, 2% treated | 582 | .950 | .957 | .967 | .981 |

**Repair, tried.** Define P at both: the weighted share of people whose plan takes the level at the last visit, each multiplied by the cumulative follower ratio of the visits before it (`prefix` in the script). At one visit the ratio is 1 and P is the plan's policy mass. Censoring before the last treatment belongs in the ratio.

### M3 (major). The study cannot fail for the faults above

- Cells 0 to 2 are ordinary fits. A constant level appears there with probability .0017, so about 5 of 2,800 draws a cell touch the new rule. They test the old interval again, at 8,400 of 24,400 draws.
- Cells 3 to 5 gate only the lower limit of coverage. An interval of [0, 1] passes each of them.
- No cell has many followers, two visits with a wrong treatment model, or unequal weights.

**Repair.** All cells are conditional on a constant level, with the ordinary interval of the same draws beside them:

| cell | law | gates |
| --- | --- | --- |
| 1 | thin law three, one visit, point route | coverage |
| 2 | the same, longitudinal, five folds | coverage |
| 3 | half treated, n = 400 | coverage, and mean length at most 2.5 times the ordinary one (1.66 here, 12.7 under the plan) |
| 4 | two visits with the wrong treatment model | coverage. Control: P left out |
| 5 | six heavy rows | coverage |
| 6 | four followers | coverage. Control: the ordinary interval, as in the plan |

Keep one small ordinary cell only as a check that fits without a hit are bit-identical to `ce2f794c`'s successor. That is an equality and needs tens of draws, not 2,800. Compute the sizes and the pass probabilities again. Cell 4's control covers .915, so it must be powered against the line of .92 or read as a paired difference with cell 4. Cell 5 needs about 85 samples for each that counts, so draw the six outcomes given that they agree, or price it.

### Minors

1. **Other levels.** A is fixed at the fit's alpha. For a 99% interval from a 95% fit D should grow by up to 1.44 and grows by 1.31. Compute D at the level asked for, or say so in the docs.
2. **Order of the tests.** The expected numbers in section 4 (`.372029-.462919`, `.286744-.506999`, the forced coefficients) belong to the old rule. Replace them. Add as mutations: squares added in place of the sum, h set to 1, P left out at the second visit.
3. **Section 2, item 0** (the cap for fewer than six units) changes the diagnostic standard error of other fits. Keep it, as its own commit with its own line in the release note.
4. **Section 9** asks Eric's question and answers it. With M1 repaired no question is left: no user loses an interval, and none gets a useless one.

## 3. X385's repair

It does not touch this plan. The last commit, `ce2f794c`, is the one that the plan is written against, and no amount moved in it. X385's pair payments and the allowance of a mean share only the mask that `_full_levels` returns. The plan reads that and not its amounts, and the repaired rule does the same. Check the anchors again when PR 1392 has merged. Differences and ratios must stay bit-identical, as the plan says.

## 4. Event curves where everyone at a level had the event

X385 hides 7% to 24% of the intervals in four thin laws for this reason ([reading](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/evidence-review/event-draws/README.md)). **The plan should not cover it, but must say so and name the follow-up row.** It is the same kind of gap, and the repaired rule is a good start. On 250 fresh draws a law, with X353's supplement kept in V and D added for the levels that it does not pay ([events.py](independent-plan-review/events.py)), at the gated visit 3:

| law | hidden | ordinary interval covers, length | with D |
| --- | ---: | --- | --- |
| `light` | 17 | .82, .058 | 1.00, .087 |
| `rare` | 50 | .86, .179 | 1.00, .300 |
| `rare_mid` | 18 | .50, .140 | **.78**, .235 |
| `rare_high` | 59 | .95, .132 | .98, .217 |

`rare_mid` still falls short, so something else is missing there. The likely part is the hidden share at earlier visits, which X353 pays for paths without an event only. That needs its own derivation and its own study on another engine, and would hold up a simple repair. It is a mirror of X353, and belongs in a row of its own after X387: [X431](../X431/scope.md).

## 5. Claims checked

| claim | verdict |
| --- | --- |
| seven zero followers give .416767 without an interval, the difference keeps its own | reproduced |
| .622 to .984 in the exact check | reproduced |
| trigger shares .449, .449, .960 | reproduced |
| pass probabilities of the sizes 2,400, 2,800 and 4,000 | reproduced, for the gates as written |
| weights times 100, rows in reverse, complement of the outcome, a row of weight 0 | reproduced |
| cost, empty level, one value everywhere, truncation, two repeats, jackknife stay closed | reproduced |
| code anchors | the main ones read (the level screens, the mean and pair assembly, `_full_levels`, later differences), they say what the plan says. The builder checks the rest after the merge |
| no registered study needs a rerun | agreed, with the plan's own check of the stored masks before the merge |

Inputs of my own beyond the plan's: 10,000 people, two visits with a wrong model, a mean of .86 with a level of zeros (122 fits, .852 to 1.000), its mirror with a level of ones (182, .896 to 1.000), X385's counterexample as one mean, and event curves.
