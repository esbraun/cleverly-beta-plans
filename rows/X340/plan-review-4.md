# X340 plan review 4

**Verdict: amend then implement, after a repeat review of the raw-zero rule.** The hazard code, the warning and the ratio itself stand. The number that replaces a raw 0 does not: there is an input where it shows intervals that cover .39 while the unclipped in-sample fit covers .81 on the same draws.

Plan read: rev 5 at commit `4b8b205e2`, with its diff from `9e7cd5bd6`. Prototype: branch `x340-dev` at `4134cf61`. Date: 2026-12-25. Only the changes of rev 5 and what they touch were reviewed.

**Counts: 1 blocker, 3 major, 3 minor, 0 nits.**

Compute: one process at a time, about 14 minutes. Scripts were scratch under `/tmp/x340-review4`; every setting needed to repeat a number is given with it. The missing `law_s` row, `results.md` and per-study table are known and are not findings.

## Verified claims

| claim | verdict |
| --- | --- |
| Table of section 5a: coverages and counts of all six rows | reproduced from the raw output with `ev4read.py`. Committed and refitted estimates agree to 2e-16 |
| Z1 row, "shown .991 and .967, withheld .855 and .928" | reproduced, pooled over estimates: .991 (428), .967 (429), .855 (152), .928 (125) |
| Finding 11: .069 of 1,200; .061 of 819 and .087 of 381; .12 of 211 below .6; SD .0116, mean SE .0121 | reproduced with `spread.py` |
| Finding 11: the ratio "does not mark the draws on which it errs" | not supported below .6 (finding 4) |
| "In the thin-cell laws its shown intervals cover .895 to .916, against .905 to .923 for the share" | incomplete (finding 3) |
| The followers among the pooled rows carry a total weight equal to the mass of those rows | true at one node for the pool as a whole. False for a cell in the pool, and false for the product over visits (finding 1) |
| "what the bounded weight 1/b restores only in part" | false when the share is above the bound: the omitted weight is then negative (finding 1) |
| One share $g_b/g-1$ is linear on every hazard builder | true. The score terms are linear in the clever weight, and each builder puts the bounded cumulative probability in it once per row and node. The 14 hazard tests pass. Their witness uses a second fit's raw weights and not the share, on held, per-horizon, two causes, paths, policy, separable and both backward routes |
| Backward pass: the share of node $k$ applies to its whole panel | true by the code (`hazard_backward._omitted`) and by the two backward witnesses |
| Trimmed fits: the share comes from the implied mechanism | true by reading (`_fit_share`, `_trimmed_observed`). No witness route has a trim. No status depends on it, because a moved ratio already withholds |
| Estimates, curves and standard errors do not read the filled number | true. `zero_filled` feeds only the `reference` argument and the share |
| One filled array serves every plan | true for the followers of static, dynamic and modified policies. An estimated odds tilt would differ, but `LTMLE` and `SDR` refuse it |

## Findings

### 1. Blocker. The pooled share can hide a thin cell, and the interval that is then shown misses

Section 2 pools every at-risk row that reads a 0 for an arm at a node, across all cells. This has three weak points, and the plan states none of them.

- **Dilution.** Small cells with an ordinary probability also read zeros in cross-fitting. Their followers dominate the pool. The follower of a cell with probability .01 then gets their large share.
- **The fold factor.** A cell reads 0 in one fold because all its followers are in that fold. Its rows in the other folds have no follower and read a positive number, so they are not in the pool. With one such cell and $K$ folds the share is about $K$ times the cell's own rate, and the omitted weight is about $K$ times too small.
- **The sign.** Where the share exceeds $b$, $g_b/g-1$ is negative. The fill then says that the row had too much weight, and can cancel omissions of other rows.

**Law.** 4,000 rows. A stratum code W: 8 thin strata hold .30 of the rows, .02 of the rows sit in 26 small strata (about 3 rows each), the rest is one stratum. Two visits, no time-varying covariate, treatment probability at each visit $\sqrt{.0067}=.082$ in thin, .35 in small, .6 in the large stratum. P(Y=1) is .25 + .3 (thin) + .1 A1 + .1 A2. Treatment model: cell means. Outcome models: logistic (linear for the pseudo-outcome) in W and the arms, which is wrong. Five folds, bound .02, estimate `always`. The thin strata together hold about 8 followers. Each cell shows coverage of the clipped fit, then of the in-sample fit at $10^{-6}$, on the same draws.

| engine | all draws | shown by rev 5 | shown if a zero is read as the true probability |
| --- | --- | --- | --- |
| `LTMLE` | .489, .868 (356) | **.387, .806 (31)** | 1 draw |
| `SDR` | .359, .861 (209) | **.278, .944 (18)** | none |

Every shown draw holds a raw 0, so rev 4 showed none of them. The rule still withholds .91 of the draws, and the 5% line shows every one (97 of 97 in a rerun), so rev 5 is better than what ships today. But the loss on the shown draws is .42 and .67, against the .015 that the plan allows. It also contradicts the main argument of section 2, that a shown interval misses much more often only where the unclipped fit misses too. The substitution of the true probability shows that the share is the cause, and not finding 7 (few followers).

A smaller probe on the hazard engine (single treatment node, two folds, bound .02, 2 followers a stratum, no small strata) showed 5 of 75 draws, .400 against 1.000. That is too few to conclude from, but it has no dilution and points the same way.

**Remediation.** Read a zero from the row's own cell and not from a pool. The candidate that I tried: the same treatment (or retention) learner fitted on all rows, read at the row, used only where the out-of-fold value is 0 and only for the omitted curve. The row is then in its own training set, so a cell mean is positive there, it has no fold factor and nothing is pooled. On the law above it showed none of 97 draws, where the share showed 14 (.500 against .929). On law D (4,000 rows, p .05, g .2, bound .08, five folds) it still showed 7 of 34 raw-0 draws, where the share showed 16. It costs one extra mechanism fit, and only when a scored row reads a 0. A learner that still gives 0 keeps $R=0$. Measure it on the three registered cells and on `rz.py` before choosing. If it withholds too many good intervals there, $R=0$ is the safe rule, because the change to gated cells is only in which intervals are shown. Whatever is chosen, state its weak points in section 2 and in the docs, remove the "only in part" sentence, limit the mass claim to one node, and add this law to the tests as a mutation control (pooled share against the chosen reading).

### 2. Major. Z1 cannot see finding 1, and it is underpowered

- **Blind by design.** Law D has one thin cell and no small cells, so its pool cannot be diluted. The gate would pass with the defect present.
- **Power.** The sizing paragraph was not extended to Z1. At 6,000 draws, .10 to .30 with a raw 0 and half of them shown, the gate reads 300 to 900 intervals. The probability that the lower 99% limit reaches .925 (exact binomial):

| shown raw-0 draws | true .945 | true .95 | true .96 |
| --- | --- | --- | --- |
| 300 | .10 | .18 | .46 |
| 600 | .21 | .40 | .83 |
| 900 | .39 | .66 | .97 |
| 1,800 | .78 | .96 | above .99 |

  This cannot meet the joint .90 of the design test.
- **The share line sits on its limit.** A quick law D draw in the declared range (settings above, 110 draws, .31 with a raw 0) showed 16 of 34 raw-0 draws, and the gate asks for half.
- **Picked by the pilot.** p and g come "from the pilot", while the census laws of the same family give shown raw-0 intervals from .42 to .94 (finding 3). The plan does not say that the choice may not read the shown coverage, as it does for E1 and E2.
- **No reference.** The gate has no paired comparison, so a thin law and a bad share look alike in a red cell. The declared reading blames the share for both.

**Remediation.** Add a second cell, Z2, on the law of finding 1 (thin strata beside small strata, wrong outcome model), with the gate that the shown intervals lose at most .015 to the in-sample unclipped fit on the same draws, or that at least .99 is withheld. Give Z1 the same paired line. Size both by the number of shown raw-0 draws (about 1,800 or more for the absolute line). Fix p and g by the raw-0 rate and the unclipped fit's coverage only, and say so. Report every pilot.

### 3. Major. Section 2 leaves out the census numbers that speak against the share

The sentence on "leave the rows out" gives .905 to .923 for the share. Rerunning `rzread.py` and adding the in-sample fit on the same draws gives, for `always`:

- The range omits configurations. n 2,000, p .2 gives .699 and .570; n 4,000, p .1 gives .823; n 8,000, p .01 gives .934.
- Rev 4's $R=0$ covers more in the same family. In 10 of the 12 configurations its shown intervals cover more than those of the share, for example .941 against .921, .932 against .905, .855 against .823. The plan names it only as the rule that withholds good intervals.
- On the raw-0 draws that the share shows, pooled over the 12 configurations, `always` covers .839 (1,536, with draws shared between bounds) and the in-sample fit covers .824. The contrast covers .915 and .915.

The last line is good evidence for the plan's main argument in this family: 15 intervals lost and 38 gained. It belongs in the plan. The absolute .839 belongs there too, because Z1 asks these same intervals for .925.

**Remediation.** Put a table in section 5a with all 12 configurations: shown coverage under each reading of a zero, the in-sample fit on the same draws, and the shown raw-0 draws alone. Add the shown raw-0 column to the registered table as well (.991, .991, .958, .969, .980, .971).

### 4. Major. The evidence for keeping the 5% line in the model check says less than the plan claims

Keeping today's condition in this row is a sound choice, because it changes nothing. The reason given is not supported.

- The ratio does mark errors where the omission is large. Below $R=.6$ the check rejects 25 of 211, and elsewhere 58 of 989 (.118 against .059, Fisher p .004). The cut at .95 averages that away, because rejection falls to about .03 between .7 and .95. The prototype's docstring of `clips_materially` states the unsupported claim as a fact.
- `sp_f10` has contrasts with almost no bias (.0002, against an SE of .012), so it cannot show the case that matters. The check compares an `LTMLE` contrast with the structural fit. A clipping bias in the contrast enters the statistic in full, so a true structural model is rejected. Finding 1 of the plan has 1.8% clipped with coverage .39. The condition that is kept lets that case through.
- "A row of its own" names no row, and the science rules say that a defect is not deferred to a new item.

**Remediation.** Correct the claim in finding 11, in the table of section 3 and in the docstring: the size was measured on one law without clipping bias, and it is about .12 where $R<.6$. Say in the docs page that a bound that biases the contrast can reject a true model, and tell the user to lower the bound. Measure one biased law (wrong outcome model, under 5% clipped). If the check rejects well above its ceiling there, refuse on the bias part of the ratio ($|\bar O|$ over the standard error) in this row.

### 5. Minor. The table's "withheld by the ratio" counts status and not the ratio

For the arm contrasts of `point-treatment-survival-crossfit` most of the count is their own ratio, but not all: 29 of 41 and 25 of 42. The rest take the status from a level. For the contrast of `eliminated-competing-events` it is 75 of 76. The sentence "five of the six rows" also counts dependent rows: the first two rest on the same 76 draws.

**Remediation.** Name the column "withheld (own ratio, or a level)" and give both counts. Say that the rows are not independent.

### 6. Minor. The list of study modules that would raise is short

The text cites `longitudinal_repeated_crossfit.py:519` and `:532` only. `tests/studies/eliminated_competing_events.py:316` and `:328` read `.ci` and `.std_error` too, and its pilot at `:78` and `:88`. The census log records `CapabilityError` from the primary loops of `eliminated-competing-events` and `point-treatment-survival-crossfit`.

**Remediation.** List every module that raised in the census logs and change each in this row.

### 7. Minor. The tests of section 4 miss parts of the new raw-zero code

Tests 3 and 8 are stricter in the plan than in the prototype. The zero tests cover one treatment node and one retention node at visit 1. None has two pooled cells with different probabilities, a zero at a second visit after a nonzero first factor, or the off-plan cases of test 8 (a zero at node 3 after an event at node 1). No witness route has a trimmed fit, and no test covers the mixed-node density route that keeps $R=0$.

**Remediation.** Add these cases with the reading chosen for finding 1. Two cells with different probabilities are the case that would have shown the dilution.

## Checks with no finding

- **Hazard simplification.** One share for four builders is right and simpler than rev 4. A regimen that does not read the row multiplies the share by its own 0, so the second pass is not needed.
- **Prototype against plan.** Apart from finding 7, no contradiction. The names, the order of the status in `smooth_contrast`, the smallest ratio over repeats, the assertion and the single warning are as the plan says.
- **Registered studies.** The estimates, errors and coverage of the committed records do not move, so a **Recorded before** note is the right consequence. The claim that the 5% to 20% of the withheld draws of rev 4 were good intervals holds in the two registered cells that were read.
- **Scope, docs, section 8.** The changes agree with sections 1 and 3.

## What the running jobs could change

- `law_s`: if its shown raw-0 intervals cover less than the in-sample fit on the same draws by more than .015, or less than .925 with a tight interval, that is a second ground for finding 1 in a registered cell. A good result does not close finding 1.
- The per-study table: a gated cell where the ratio withholds more than a few percent of draws that cover at the nominal level would reopen the cut, or the reading of a zero. A study with clipping on a hazard route would be the first coverage evidence there; today there is none.
