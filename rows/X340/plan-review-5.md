# X340 plan review 5

**Verdict: amend, then a repeat review of the raw-zero rule and its study cells.** The ratio, its routes, the laws and the numbers of section 5a stand. The number that replaces a raw 0 still fails: with an ordinary classification tree, rev 6 shows 284 of 300 intervals, which cover .824 against .972 for the reference. The three study cells for raw zeros cannot detect this or the defect of rev 5.

Plan read: rev 6 at plans commit `405138a5e`. Prototype: branch `claude/project-thread-qairtg` at `9ff6f06c`, against `467d1647`. Date: 2026-12-25. Only the changes of rev 6 and what they touch were reviewed.

**Counts: 1 blocker, 1 major, 5 minor, 1 nit.**

Compute: about 21 minutes, single-threaded. For some minutes two of my processes ran at once. Scripts were scratch under `/tmp/x340-review5`. Every setting needed to repeat a number is given with it. The missing `results.md` of the census is known and is not a finding.

## Was review 4 closed?

| finding of review 4 | verdict |
| --- | --- |
| 1, blocker: the share hides a thin cell | closed for cell means: on a law close to that of review 4 the new rule shows 2 of 300 draws, the share 17. Open for trees (finding 1) |
| 2, major: Z1 blind and underpowered | not closed. The new cells have pass probabilities, but a wrong rule passes them (finding 2) |
| 3, major: numbers against the share | closed. One table, all readings, reference on the same draws |
| 4, major: evidence for the model check | corrected in words. The added measurement has no clipping bias (finding 5), and the code differs from the condition that the plan states (finding 4) |
| 5, minor: what "withheld" counts | closed |
| 6, minor: study modules that raise | closed for the modules listed. The parametric g-formula module still reads `.ci`, and its census run was not finished when I looked |
| 7, minor: missing tests | closed for the iterated-mean route. Open on the hazard route (finding 7) |

## Verified claims

| claim | verdict |
| --- | --- |
| Section 5a, registered table, all eight rows | reproduced with `regtable.py` |
| "916 of the 1,190", ".5% to 2.5%", "five rows and three" | reproduced |
| Section 5a, thin-cell table, all 16 rows | reproduced with `advr.py` |
| "394 shown draws cover .888 against .865, 15 gained and 6 lost"; "26 of 940 cover .46 against .42"; "61 for the share" | reproduced |
| "The omission can stay hidden ... .08 of one law at most" | true of the laws tried, and not a limit: .95 on the law of finding 1 |
| Finding 11: .069, .061 of 819, .087 of 381, 25 of 211, 58 of 989, 7 of 760, 1 of 136, 0 of 53 | reproduced |
| Finding 11: "the harmful case was measured too" | not supported (finding 5) |
| Truths of the study laws | agree with inverse-probability means of 4,000,000 rows on every law and parameter set except `law5_nv`, 22 values, largest \|z\| 1.9 |
| Z1a power, .98 and .60 | .98 and .57 by simulation. Agrees |
| Z1b power, .97 at a loss of .005 | .94 by simulation with .02 discordant pairs. Close |
| Z1b probe, .960 against .980 | noise: 1,049 new draws give .941 and .941 on 356 shown raw-0 draws, 1 gained and 1 lost |
| Cells, laws, bounds, rows, draws, estimates and gate lines in the study module | agree with section 5, except finding 6 |
| Estimates and curves do not read the stand-in | true by the code and by the shipped test. The 11 raw-zero tests of the iterated-mean file pass |

## Findings

### 1. Blocker. With a tree, both stand-ins are too large at once, and nearly every interval is shown

Section 2 names this weak point and calls it small: "at most .08 of one law". It is not small. The plan's *tree* laws have two visits, and there other terms withhold the draws. With one visit nothing else does.

**Law.** W uniform on (0, 1). The region W < .15 is thin. One visit, treatment probability .02 in the thin region and .4 elsewhere. P(Y=1) = .25 + .3 (thin) + .1 A. Treatment model: a scikit-learn classification tree with `min_samples_leaf=10`. Outcome model: logistic in W and A, which is wrong. `LTMLE`, five folds, bound .05, estimate `always`. The reference is the one that the plan uses for its *tree* laws: in sample, at $10^{-6}$, with a two-leaf tree.

| setting | all draws | shown by rev 6 | shown if a 0 is read as the true probability | 5% line shows |
| --- | --- | --- | --- | --- |
| 4,000 rows | .813, .973 (300) | **.824, .972 (284)** | .04 | 1.00 |
| 12,000 rows | .390, .930 (100) | **.385, .927 (96)** | 0 | 1.00 |
| 4,000 rows, ten folds | .783, .950 (60) | .789, .947 (57) | .03 | 1.00 |
| thin region .25 at .03, leaves of 8, 4,000 rows | .735, .950 (200) | **.724, .948 (192)** | .18 | .04 |

- **The cause is the stand-in.** A tree splits until it finds pure leaves, so rows with probability .4 also read a 0, and their followers dominate the pool. In sample, a leaf of 10 rows with one follower reads .1. Both numbers lie near or above the bound. The omission then reads as about 0 or negative, and the median ratio is 1.05. With the true probability in place of each 0, and nothing else changed, the ratio withholds .96 to 1.00 of the draws in the first two settings. The one-step estimate at those weights covers .967 and .910.
- **It gets worse with more rows.** The bias stays at -.033 while the standard error shrinks.
- **It can be worse than today.** In the last setting the 5% line shows .04 of the draws and rev 6 shows .96. Rev 4 ($R=0$) shows none in any setting.
- **A limit of this evidence.** The same tree fitted in sample at $10^{-6}$ covers only .32 (4,000 rows), because it overfits. So this is not a case where the same learner without a bound would have been fine. But the plan rejects "the learner fitted on every row alone" on this same reference (.755 against .927). By that standard the smaller of the two fails as well.
- **Not every learner fails.** A random forest (30 trees, leaves of 3) showed none of 40 draws. Fifteen nearest neighbours showed 3 of 40. Trees with leaves of 30 showed none of 60.

**Remediation.** The stand-in must not turn a 0 into "not clipped" on the word of an overfitted learner. Options, in the order I would try them:

1. $R=0$ when a stand-in is at or above the bound. The mechanism said 0 and the stand-in says that nothing is missing, so the two disagree and the omission is unknown. By reasoning, this withholds many of the shown draws of Z1a, whose thin cell sits near its bound, and gives back fewer registered intervals. I did not measure it.
2. Go back to $R=0$ at every raw 0 (rev 4). Its cost is known: 1,190 estimates in the registered cells instead of 274.
3. Keep the rule only for learners whose fitted values are rates of fixed cells, and use $R=0$ for the rest.

Measure the choice on this law and on the three registered cells. Add this law to the tests as a mutation control and to the study in place of Z2. Remove ".08 of one law at most" as a description of the size of the risk.

### 2. Major. No raw-zero gate can fail for the reason it claims

The declared reading says that a red Z1a, Z1b or Z2 means that the stand-in is wrong. I put wrong rules through the gates. The rates come from the plan's own draws and from my 1,049 draws of Z1b.

| cell | wrong rule | what the gate reads | probability that the gate passes |
| --- | --- | --- | --- |
| Z1a | no rule at all: every raw-0 draw shown | 9 gained, 3 lost of 156 | above .99 |
| Z1a | the pooled share of rev 5 | 7 gained, 1 lost of 132 | above .99 |
| Z1b | no rule at all | 3 gained, 5 lost of 729 (147 of the plan, 582 new) | above .99 |
| Z1b | the pooled share | 2 gained, 3 lost of 621 | above .99 |
| Z2 | the pooled share | withheld .903 of 300; review 4 had 325 of 356 | .79 to above .99, against the line of .90 |

- In Z1a and Z1b the clipped fit is as good as the unclipped one on **all** raw-0 draws. So there is nothing to hide, and any stand-in passes.
- Z2 was added to catch the pooled share. The pooled share withholds .90 to .94 there, so it passes. Z2 has no line on the draws that it shows.
- The study can therefore pass with the defect of review 4 in place, and it says nothing on finding 1.

**Remediation.** Each raw-zero cell needs a law where a wrong stand-in shows many bad intervals. The law of finding 1 at 12,000 rows does this: the share and the smaller of the two both show .96 of the draws. Gate it on the share withheld (at least .95) and, if enough draws are shown, on the paired loss. Store the ratio under the rejected readings in each row, and state in the design test that the gate is red for them. Keep Z1a and Z1b as checks that good intervals are given back, with a gate on that: for example, at least a declared share of the raw-0 draws shown. Do not claim that they test the stand-in for hidden omissions.

### 3. Minor. Z2 is not the law of review 4

The plan calls Z2 "the law of review 4". Review 4 reports .489 against .868. Z2 in the plan and in the module gives .703 against .767. The outcome model is linear in the stratum code, so the order of the codes matters, and review 4 did not state it. With the large stratum coded between the thin and the small ones I get .533 against .883 (60 draws). With the large one first and the small ones last I get .423 against .863 (300 draws).

This matters because the module's order makes the reference itself fail (.767). A lost interval is then hard to tell from a bad law.

**Remediation.** Use an order in which the reference covers, or say that Z2 is a variant. State the order in the plan.

### 4. Minor. The model check now lets a second withholding status through

Section 3 says that `check_model` still refuses on "a status other than this one". The code tests `status == "truncated_cumulative_plugin" and not clipped` and goes on. An estimate has one status, and this one comes before twelve other withholding ones in the table, among them `constant_node_plugin`, `few_deciding_units_plugin` and `no_cluster_variance_plugin`. So a contrast with $R<.95$ and a constant node is no longer refused.

Reproduced on the draw of the shipped test (`_draw(1500, 1, 3.0)`, five folds) with the constant-node status added to the fits that read `r01`. With the ratio off, the check refuses, as main does. With the ratio on, it returns p = .98. I added the status by a patch. I did not find a natural data set for it in the time I had, which is why this is minor.

**Remediation.** Read the status that the contrast has without the ratio, for example by filing it beside `bound_ratio`, and refuse on that. Add this case to test 12.

### 5. Minor. The "harmful case" of finding 11 has no clipping bias

Finding 11 says that the check was measured on a biased contrast. On that law the contrast that the bound clips is not biased. Over 150 draws (2,000 rows, in sample) `r01` against `r00` averages .697, and the truth is .700, with an SE of .107. The mean of $\bar O$ over the standard error is .007. The 136 draws with $|\bar O|$ over .329 are therefore noise in $\bar O$, not bias. The check also rejects only .009 of true models there, so it is conservative on this law and not sensitive.

The script also replaced the condition by one that never refuses. Draws that the second trigger would refuse are counted among the 760, and their number was not recorded.

One try at a harder law (6,000 rows, stronger positivity, a strong interaction left out) was refused by the second trigger in every one of 40 draws. That suggests that the default bound limits the harm, but it does not measure it.

Keeping today's condition is still sound, because it changes nothing.

**Remediation.** Say that no biased case was measured, or measure one with the shipped condition and report the mean bias. The sentence for the docs page can stay. It should not cite this law as evidence on bias.

### 6. Minor. The pilot script decides less than the plan says

- `decisions` prints "declare" for a clipped, `auto`, strata or derived cell whatever its control or withheld share is, and for a kept cell whatever share it shows. C6 and K3 have never been probed, so this is where the pilot is needed most.
- For C1 to C3 the plan asks for more rows when the reference is under .943. The script uses .94 for every cell.
- The joint pass probability of .90 is promised for the design test. No design test exists yet.

The pilot does not leak the outcome into the choice of cells: a poor coverage of the shown intervals can only reopen the plan. It never picks a cell.

**Remediation.** Let `decisions` return "design review" when any gate of the cell is red in the pilot. Put .943 in the script for C1 to C3, or correct the plan.

### 7. Minor. Tests that section 4 promises and the prototype lacks

- **Test 8 on a hazard fit.** The plan asks that the omitted curve equals the hand sum at the smaller of the two numbers. `test_a_probability_of_zero_is_read_as_the_share_that_took_the_arm` only checks that the ratio lies between 0 and 1. Its one control leaves the 0 in place. Reading the share alone would pass, and so would the larger of the two.
- **`TestWorkingModel`.** The plan says that it "stays" and that no test loses its control. Its mutation control (`_mode_ignoring_msm`) was deleted.
- **The study module** has no test yet for its gates, its paired interval or its truths. I checked the truths by simulation (table above). A design test should hold that check.

**Remediation.** Add these. Give the hazard test the hand value and the mutants of the iterated-mean test.

### 8. Nit. The reference of the *tree* rows is another learner

Section 5a describes the reference as "the in-sample fit at $10^{-6}$". For the *tree* rows the script uses a tree with two leaves, not the tree of the clipped fit. The same tree in sample does much worse (finding 1). Say so in the table.

## Checks with no finding

- **Cell means.** I found no input with cell means where the smaller of the two hides an omission. On a cell, the prediction of the learner fitted on every row is the weight that the in-sample reference itself uses, so the two err together. The census laws agree.
- **Good intervals withheld.** In the registered cells the rule withholds .5% to 2.5% of the draws. On law D at bounds near the thin probability it withholds .58 to .65 of draws that cover about as the reference does. Most of these are the ratio at work and not the zeros.
- **Stand-in code.** The zero reads, the arm codes, the at-risk rows, the product over visits and the handling of rows that did not follow agree with section 3. A recomputation outside the fit gave the same ratio on every draw I ran.
- **Gates C, K, E, A1 and D1.** Each can fail for its stated reason, and their lines agree with the module.
- **Scope, docs and section 8.** The changes agree with sections 1 and 3.

Not checked: raw zeros with clusters or strongly unequal weights, zeros of the retention beyond the shipped tests, and coverage on a hazard fit with raw zeros.

## What the running census could change

- It cannot close finding 1 or 2. Its studies use the learners that they registered.
- A gated cell with tree learners and raw zeros would show whether finding 1 reaches a registered study.
- A gated cell where the ratio withholds more than a few percent of draws that cover at the nominal level reopens the cut, by the plan's own rule.
- It shows whether the parametric g-formula module, or another one, raises on a withheld draw and needs the change to the plug-in interval.
