# X391 independent review of plan rev 1

**Verdict: amend, then implement.** Withholding the interval, the equal-weight line of eight rows, the two statuses and
the routes are right. The way the rule reads unequal weights and unequal folds is not: it hides sound intervals, for many
weight laws at every sample size. One formula fixes both majors, and then no primary study draw loses an interval.

Counts: 0 blockers, 2 majors, 4 minors. Read at plans `41a15fce`; cleverly-tmle `f692d5fe`, which is also main today.
No build before Eric answers the card on hiding these intervals.

Scripts and output are in [probes/independent](probes/independent/output.txt). Run them from cleverly-tmle with its root and
`src` on the path. I had read the row's notes before I ran them.

## My derivation, before the plan's

In fold v with m_v counting rows and shares h, the plug-in part of the squared curve keeps `1 - (2h_i - sum h²)` of row i's
variance. Equal shares lose 1/m_v. Averaged over folds with equal row variance the loss is `sum 1/m_v² / sum 1/m_v`. The ratio
bias satisfies `bias² <= cv² var(T_v)/m_v`, with cv² the squared coefficient of variation of the weights, so over V folds
bias² relative to the variance is at most `cv² sum 1/m_v`. This agrees with the plan's steps 1, 4 and 6. The plan then replaces
cv² and the largest share by their worst values given only max/min. That step causes finding 1.

## Verified

| plan claim | verdict |
| --- | --- |
| single.py: 3 (3, 3) against stacked (1.687, 4.313); 54 of 1,000 splits | reproduced |
| step 1 loss, step 4 bias bound, step 6 loss of a separate update | derived independently, right |
| equal weights: 7 fails, 8 passes at V = 5, 10, 20 | right |
| the count for ratio 4 is 67, 86 at V = 5, 10; ratio 2.5 at V = 5 is 35 | right |
| 1,194 and 1,199 of 2,000 weighted primary draws lose stratum 0 and the marginal | reproduced from the recorded seeds |
| code locators | about 35 opened, each shows what the plan says; every caller of `_average_over_folds` and `cross_validated_variance` is on the plan's list or reads the parent's status |
| the line .93² | defensible. It is the project's own lower calibration edge, fixed before the tests. If all the variance sits in the lost part, a Wald interval at the line still covers .932 |
| section 2a, stop rule, no rerun | adequate |

## Findings

### 1. Major. The max/min weight ratio hides sound intervals, for many weight laws at every sample size

The rule needs about 30 rows per fold for each unit of max/min at V = 10 (need.py): 2,972 per fold at ratio 100, 30,063 at
1,000. The ratio grows with n when weights are unbounded or can come near 0, so more data does not help. One row decides it.
In 10,000 equal rows a single weight of .001 hides the interval, while a weight of exactly 0 there shows it.

Coverage of today's fold interval (weights.py; 4,000 draws, 1,500 at n = 10,000; V = 10; outcome tied to the weight):

| weights | n | today, fold | stacked | plan shows | amended rule shows |
| --- | ---: | ---: | ---: | ---: | ---: |
| equal, one row at .001 | 1,000 | .949 | .950 | 0 | 1.000 |
| equal, one row at .001 | 10,000 | .950 | .951 | 0 | 1.000 |
| inverse probability, 1 to 10 | 2,000 | .946 | .950 | 0 | 1.000 |
| lognormal, sd .5 | 2,000 | .944 | .945 | 0 | 1.000 |
| exponential | 10,000 | .948 | .949 | 0 | 1.000 |
| lognormal, sd 1 | 10,000 | .948 | .947 | 0 | .983 |
| lognormal, sd 1 | 500 | .887 | .935 | 0 | 0 |

750 real fits for each of two weight laws at n = 2,000 (full.py) agree: the fold ATE covers .956 and .960, the fold mean .948
and .944, and the plan shows none. These fits are `experimental` today. A declared known score in ATT enters as a mass too, so
scores from .05 to .95 (ratio 19) need 534 rows per fold without any weights.

The plan's reason for the range is selection: its first test read each fold's own largest share. Reading the weights of all
folds together removes that without the worst case.

**Smallest fix tried.** For each block let q be the positive masses over their mean **across all folds**, c = mean(q²) - 1,
A = sum 1/m_v and B = sum 1/m_v². Show the interval if every m_v is at least 2 and

`1 - (2 max q - 1 - c) B/A >= .8649 (1 + c A)`.

With equal weights and equal folds this is again eight rows. At ratio 4, half and half, it asks for 37 rows per fold at V = 10,
where the plan asks for 86 (at 48 rows all are shown and cover .947). It hides the plan's two failures, 15 rows at V = 10 and
48 at V = 50 (alt.py), and one row, counts 1 and 2, seven rows and one thin fold (final_rule.py). Zero weights stay out.

What this does to section 5: on the recorded draws of `fold-evaluated-strata` **no** interval is hidden, instead of 1,194 and
1,199 of 2,000. The two weighted T40 interval claims then stay, and so does their evidence. Drop their withdrawal, and count
the property draws again: the line there is about 19 rows, so of 17,600 calibration draws a handful (about 2) should fall below it.

### 2. Major. The smallest fold decides, so most ATT intervals of ordinary unweighted fits go

These are supported, unweighted fits. Folds are random, so rows in different folds share one variance, and the loss is the
average B/A, not the loss of the thinnest fold. equal.py takes the worst case, all variance in the lost part (20,000 splits,
coverage from 5,000):

| rows, treated share, folds | plan shows | amended rule shows | coverage today of the fits only the plan hides |
| --- | ---: | ---: | ---: |
| 1,000, 10%, 10 | .099 | .754 | .922 |
| 500, 20%, 10 | .121 | .803 | .931 |
| 1,000, 12%, 10 | .451 | .970 | .927 |
| 1,000, 15%, 10 | .883 | .999 | .932 |

Fits the plan keeps cover .932, .937, .937 and .925, so the stricter reading buys almost nothing.

**Fix.** The formula of finding 1 already holds the average. For an update refitted in each fold the allocation test of step 6
is already an average, so drop the extra "smallest arm count at least eight" there and keep `k_v >= 2`
(fuse_average.py: at 200 rows and ten folds .224 are shown instead of .048, and cover .933). For a partition the
user supplies, folds may differ by design: keep the smallest count there.

Even so, about a quarter of ATT intervals at 1,000 rows with 10% treated and ten folds are hidden. Eric's card gives no such
number, and the rule takes supported intervals from ordinary users. He should see it.

### 3. Minor. The screen of the 55 studies: one more study moves, `learned-rule-strata`

This checkout holds the tables of all 60. I read which fits ask for fold evaluation, their folds, weights and clusters, and
regenerated the designs where the count could be near the line (studies_recorded.py).

| group | result under the plan | under the amended rule |
| --- | --- | --- |
| `learned-rule-strata`, weighted, n = 1,000, V = 5 | **1,177 and 1,203 of 2,000 primary draws lose stratum 0 and the marginal**; the calibration cells share the law and size | none |
| `fold-targeted-cvtmle` | none of 1,600; fewest arm rows in a fold 32 | none |
| `learned-rule-compositions`, `-fold-covariance`, `-optimal-compositions`, weighted | none: ratio 2 to 2.5 with 200 rows per fold, need 29 to 43 | none |
| other learned-rule and limit studies with fold evaluation, `missingness-tilt-inference` | none: unweighted, 14 rows in the thinnest fold regenerated (a stratum), 50 to 200 elsewhere by design | none |
| clustered fits with fold evaluation | none: equal clusters, at least two per fold | none |
| the rest | import a shared module, and report no fold interval | the same |

The last four rows are read from the declarations, not refitted draw by draw. `learned-rule-strata` licenses no support row, so no
label is lost, but the plan's "one study moves" is wrong for the plan's own rule. With the amended rule no primary draw of either study moves.

### 4. Minor. X406 meets the update tests, and should be able to replace them

X391 goes first. It is S1, and X406's factor has no independent check. The two rows repair different losses: the lost
centring of a mean or ATT (X391 only), and residuals that a separate update absorbs (both). On X406's flat law (fuse.py) the
plan hides .95 of ATE intervals at n = 200 and V = 10, which cover .927, and .07 at n = 300. X402's factor covered .945 to .952 on
its yes/no law at n = 200. So once X391 ships, X406 has a visible effect only where it lifts this test.
Keep the update test a separate function with its own failure kind, and add to X406's scope that its plan must say when its
factor replaces that test. Never apply both corrections to one loss.

### 5. Minor. State what the rule cannot see

A rule that reads realized weights cannot know that heavy rows are missing from the sample. With 2% of rows at weight 20,
8 rows per fold and V = 10, no heavy row appears in .199 of draws; both rules then show the interval, and it covers 0. With lognormal weights
and an outcome equal to the weight, the few fits shown just inside the amended line cover .59 to .90, and the stacked interval
of the same draws covers .64 to .92 (select.py). So this is a fault of the sample and not of the folds, and the share of fits
shown and wrong is never above today's. Step 3 should not say that selection is avoided. Say this in the docs, and test one such law.

### 6. Minor. Two parts are heavier than the use needs

- Exact rational arithmetic on every mass is not needed once the ratio is gone. Use floats with a relative tolerance of
  1e-12 in favour of showing, and test that equal weights 7 and 8 fall on their sides and that rescaling changes nothing.
- Leave-one-out folds fail today with a ValueError. The plan threads a private one-row flag through the target context,
  the tilt and the strata to obtain a point whose interval is always withheld. A clear `CapabilityError` with "Use fewer folds" is
  enough, as the plan already does for custom targets. The stacked report is available without fold evaluation.

## Inputs of my own

Real fits, V = 5 unless named (own.py): half the rows at weight 0, one weight of 1e-6 and the same row at 0, sampling weights 1 to 5, an outcome
of one value, the unit times 1,000, and 8% treated at V = 5 and 10. Only the weight of 1e-6 separates the two rules. A one-value
outcome keeps today's (5, 5) for the observed mean at 200 rows per fold, as the plan says; that is a different defect.
Contrasts of two withheld estimates were read in the plan, not run, because the status does not exist yet.

## For the amendment

Change the inequality, the block minimum and section 5, correct step 3, and rerun count.py and cost.py. The rule changes, so I
read the amendment, and nothing else.

## Reading of rev 2, 2026-12-31

**Cleared: build from rev 2 (`87ba7d26`) once the owner has answered on withholding.** 0 blockers, 0 majors, 0 minors open. I read only the amendment.

- All six findings are closed. The inequality, the average over random folds, the smallest count for supplied folds, the floor of two
  rows and the separate update test are as asked. I worked tests B and G by hand (one fold of 1 beside 255 of 17, 9/11, 7/13), and they fall as stated.
- Correction to finding 3: my 32 for `fold-targeted-cvtmle` came from another study's ten folds. The plan's 209, from its own two folds, is right. The result, none hidden, is the same.
- **The lognormal limit is acceptable.** The .673 is at an outcome equal to the weight plus slight noise, among the 11% of fits just inside the line. The stacked
  interval fails there too (.731), so hiding the fold interval would not lead to a sound one. The wrong intervals shown are 4% of all fits, against 11%
  today. It fades with rows and with the tie: at correlation .3 the shown fits cover .901, at 80 rows per fold .938 (stacked .912 and .942; rev2_reading.py). Do not tune
  the line for it. The docs state the limit, as section 7 plans.
- ATT at 1,000 rows, 10% treated, ten folds: 24.5% hidden in the plan's count, 24.9% in mine. With five folds, 20% treated or 2,000 rows it is below .1%.
