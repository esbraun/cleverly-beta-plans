# Design review: clustered-site-composition (X238), declared at 1289c406

**Verdict: queue after fixes.** 0 blockers, 3 should-fix, 5 nits. S1 and S2 are about the
declared reading of a red cell, S3 about a flag with no declared meaning. All three change the declaration. No law, cell, gate or
replication count has to change.

Basis: a read of the modules, 17,500 real fits on a separate `review` stream (`/tmp/dr/fits.py`), a
run of the driver's whole property step at the declared counts on synthetic rows
(`/tmp/dr/scale.py`), a primary smoke of 20 draws, the property smoke, and the design test (28
passed). No declared seed was drawn.

## Gated cells

Pass probability is for the positive and its control together, from the committed pilots with their
own error counted (the design test's `miss_probability`, rerun). 0.9999 means at least that.

| cell | declared | pass probability | control | size |
| --- | --- | --- | --- | --- |
| in_sample rare equal 26, ate | not predictable | 0.9169 | power >0.9999 (pilot ratio 0.499, ceiling .80) | 1092 rows, 26 clusters, 2.6 responding expected |
| in_sample rare equal 26, ey1 | red | 0.0505 | power >0.9999 (pilot ratio 0.410, ceiling .80) | 1092 rows, 26 clusters, 2.6 responding expected |
| in_sample rare equal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 2.6 responding expected |
| in_sample common equal 26, ate | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.375, ceiling .80) | 1092 rows, 26 clusters, 13 responding expected |
| in_sample common equal 26, ey1 | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.325, ceiling .80) | 1092 rows, 26 clusters, 13 responding expected |
| in_sample common equal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 13 responding expected |
| in_sample constant equal 26, ate | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| in_sample constant equal 26, ey1 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| in_sample constant equal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| in_sample rare unequal 26, ate | red | 0.0073 | power >0.9999 (pilot ratio 0.446, ceiling .80) | 1092 rows, 26 clusters, 2.6 responding expected |
| in_sample rare unequal 26, ey1 | red | 0.0000 | power >0.9999 (pilot ratio 0.364, ceiling .80) | 1092 rows, 26 clusters, 2.6 responding expected |
| in_sample rare unequal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 2.6 responding expected |
| in_sample common unequal 26, ate | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.304, ceiling .80) | 1092 rows, 26 clusters, 13 responding expected |
| in_sample common unequal 26, ey1 | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.262, ceiling .80) | 1092 rows, 26 clusters, 13 responding expected |
| in_sample common unequal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 13 responding expected |
| in_sample constant unequal 26, ate | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| in_sample constant unequal 26, ey1 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| in_sample constant unequal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| in_sample rare equal 52, ate | green | 0.9996 | power >0.9999 (pilot ratio 0.500, ceiling .80) | 2184 rows, 52 clusters, 5.2 responding expected |
| in_sample rare equal 52, ey1 | green | 0.9941 | power >0.9999 (pilot ratio 0.408, ceiling .80) | 2184 rows, 52 clusters, 5.2 responding expected |
| in_sample rare equal 52, ey0 | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 5.2 responding expected |
| in_sample common equal 52, ate | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.382, ceiling .80) | 2184 rows, 52 clusters, 26 responding expected |
| in_sample common equal 52, ey1 | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.332, ceiling .80) | 2184 rows, 52 clusters, 26 responding expected |
| in_sample common equal 52, ey0 | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 26 responding expected |
| in_sample constant equal 52, ate | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 52 responding expected |
| in_sample constant equal 52, ey1 | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 52 responding expected |
| in_sample constant equal 52, ey0 | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 52 responding expected |
| in_sample rare unequal 52, ate | red | 0.0675 | power >0.9999 (pilot ratio 0.435, ceiling .80) | 2184 rows, 52 clusters, 5.2 responding expected |
| in_sample rare unequal 52, ey1 | red | 0.0062 | power >0.9999 (pilot ratio 0.352, ceiling .80) | 2184 rows, 52 clusters, 5.2 responding expected |
| in_sample rare unequal 52, ey0 | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 5.2 responding expected |
| in_sample common unequal 52, ate | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.312, ceiling .80) | 2184 rows, 52 clusters, 26 responding expected |
| in_sample common unequal 52, ey1 | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.270, ceiling .80) | 2184 rows, 52 clusters, 26 responding expected |
| in_sample common unequal 52, ey0 | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 26 responding expected |
| in_sample constant unequal 52, ate | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 52 responding expected |
| in_sample constant unequal 52, ey1 | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 52 responding expected |
| in_sample constant unequal 52, ey0 | green (default) | 0.9999 | none, by design | 2184 rows, 52 clusters, 52 responding expected |
| in_sample rare equal 104, ate | green | 0.9998 | power >0.9999 (pilot ratio 0.501, ceiling .80) | 4368 rows, 104 clusters, 10.4 responding expected |
| in_sample rare equal 104, ey1 | green | 0.9956 | power >0.9999 (pilot ratio 0.409, ceiling .80) | 4368 rows, 104 clusters, 10.4 responding expected |
| in_sample rare equal 104, ey0 | green (default) | 0.9999 | none, by design | 4368 rows, 104 clusters, 10.4 responding expected |
| in_sample common equal 104, ate | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.386, ceiling .80) | 4368 rows, 104 clusters, 52 responding expected |
| in_sample common equal 104, ey1 | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.336, ceiling .80) | 4368 rows, 104 clusters, 52 responding expected |
| in_sample common equal 104, ey0 | green (default) | 0.9999 | none, by design | 4368 rows, 104 clusters, 52 responding expected |
| in_sample constant equal 104, ate | green (default) | 0.9998 | none, by design | 4368 rows, 104 clusters, 104 responding expected |
| in_sample constant equal 104, ey1 | green (default) | 0.9999 | none, by design | 4368 rows, 104 clusters, 104 responding expected |
| in_sample constant equal 104, ey0 | green (default) | 0.9568 | none, by design | 4368 rows, 104 clusters, 104 responding expected |
| in_sample rare unequal 104, ate | green | 0.9998 | power >0.9999 (pilot ratio 0.432, ceiling .80) | 4368 rows, 104 clusters, 10.4 responding expected |
| in_sample rare unequal 104, ey1 | not predictable | 0.9211 | power >0.9999 (pilot ratio 0.348, ceiling .80) | 4368 rows, 104 clusters, 10.4 responding expected |
| in_sample rare unequal 104, ey0 | green (default) | 0.9999 | none, by design | 4368 rows, 104 clusters, 10.4 responding expected |
| in_sample common unequal 104, ate | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.318, ceiling .80) | 4368 rows, 104 clusters, 52 responding expected |
| in_sample common unequal 104, ey1 | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.275, ceiling .80) | 4368 rows, 104 clusters, 52 responding expected |
| in_sample common unequal 104, ey0 | green (default) | 0.9999 | none, by design | 4368 rows, 104 clusters, 52 responding expected |
| in_sample constant unequal 104, ate | green (default) | 0.9999 | none, by design | 4368 rows, 104 clusters, 104 responding expected |
| in_sample constant unequal 104, ey1 | green (default) | 0.9999 | none, by design | 4368 rows, 104 clusters, 104 responding expected |
| in_sample constant unequal 104, ey0 | green (default) | 0.9999 | none, by design | 4368 rows, 104 clusters, 104 responding expected |
| stacked rare equal 26, ate | not predictable | 0.5948 | power >0.9999 (pilot ratio 0.508, ceiling .80) | 1092 rows, 26 clusters, 2.6 responding expected |
| stacked rare equal 26, ey1 | red | 0.0591 | power >0.9999 (pilot ratio 0.417, ceiling .80) | 1092 rows, 26 clusters, 2.6 responding expected |
| stacked rare equal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 2.6 responding expected |
| stacked common equal 26, ate | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.378, ceiling .80) | 1092 rows, 26 clusters, 13 responding expected |
| stacked common equal 26, ey1 | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.328, ceiling .80) | 1092 rows, 26 clusters, 13 responding expected |
| stacked common equal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 13 responding expected |
| stacked constant equal 26, ate | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| stacked constant equal 26, ey1 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| stacked constant equal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| stacked rare unequal 26, ate | red | 0.0012 | power >0.9999 (pilot ratio 0.443, ceiling .80) | 1092 rows, 26 clusters, 2.6 responding expected |
| stacked rare unequal 26, ey1 | red | 0.0000 | power >0.9999 (pilot ratio 0.361, ceiling .80) | 1092 rows, 26 clusters, 2.6 responding expected |
| stacked rare unequal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 2.6 responding expected |
| stacked common unequal 26, ate | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.308, ceiling .80) | 1092 rows, 26 clusters, 13 responding expected |
| stacked common unequal 26, ey1 | green (default) | 0.9999 | power >0.9999 (pilot ratio 0.266, ceiling .80) | 1092 rows, 26 clusters, 13 responding expected |
| stacked common unequal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 13 responding expected |
| stacked constant unequal 26, ate | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| stacked constant unequal 26, ey1 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| stacked constant unequal 26, ey0 | green (default) | 0.9999 | none, by design | 1092 rows, 26 clusters, 26 responding expected |
| primary, common unequal 52, all three estimands | green | above .999 each (coverage) | none | 2,184 rows, 2,000 draws |

**All together.** The 61 positives declared green, with their controls, pass together with probability
at least 0.945 (union bound). The chance that all 104 cells are green is about 0, as declared. At SE
ratio 1 and coverage .95 the misses sum to below .001 (plan section 5, not recomputed here).

**Expected reds: diagnosis approved.** On my fits, coverage falls short only where few clusters
respond, and the point estimates are unbiased (largest .031 SD, Monte Carlo SE .016).

| rare cell | committed pilots | my draws | pooled | pass probability, pooled |
| --- | --- | --- | --- | --- |
| in-sample unequal 26 `ate` | .8972 (9,000) | .9035 (4,000) | .8992 | .01 |
| in-sample unequal 26 `ey1` | .8792 (8,000) | .8802 (4,000) | .8796 | .00 |
| in-sample equal 26 `ate` | .9146 (5,000) | .9210 (4,000) | .9174 | .99 |
| in-sample equal 26 `ey1` | .8994 (5,000) | .9083 (4,000) | .9033 | .15 |
| in-sample unequal 52 `ate` | .8970 (2,000) | .9095 (4,000) | .9053 | .31 |
| in-sample unequal 52 `ey1` | .8895 (2,000) | .8980 (4,000) | .8952 | .01 |
| stacked unequal 26 `ate` | .8855 (2,000) | .9070 (2,000) | .8962 | .02 |
| stacked unequal 26 `ey1` | .8660 (2,000) | .8770 (2,000) | .8715 | .00 |

## Checks

1. **Law: no finding.** Truths recomputed by hand for all three laws and agree. Propensity is 1/2.
   About 55 control events per fit at 26 clusters. No efficiency bound is claimed.
2. **Controls: no finding.** Largest pilot ratio .508 against .80, dozens of Monte Carlo SDs. Leaving
   out `constant` and `ey0` is right: their ratios are .94 to 1.00.
3. **Ladder: no finding.** No failed fit in 17,500.
4. **Pass probability: no finding** on the total. See N1 for two labels. No sequential rule is used.
5. **Something to measure: no finding.** `W` is continuous. SEs, references and responding counts vary.
6. **Comparator:** skipped, none.
7. **Declaration:** S1, S2 and S3.
8. **Nuisances: no finding.** Both regressions are correctly specified, and no cell gates a learner.

## Extra checks

**(a) Does `readings` classify a real defect correctly? Not always (S1, S2).** I imposed defects on the
real fits and resampled each cell to 10,000 draws, 60 times. Share read as `predicted shortfall`; the
rest is `defect suspect` unless marked green. Bias is in empirical SDs.

| cell (rare law) | no defect | normal in place of t | SE x .95 | SE x .90 | bias -.1 | bias -.2 |
| --- | --- | --- | --- | --- | --- | --- |
| in-sample unequal 26 `ate` | .93, rest green | .07 | 1.00 | .02 | .13 | .00 |
| in-sample unequal 26 `ey1` | 1.00 | .00 | 1.00 | .05 | .72 | .00 |
| in-sample equal 26 `ey1` | .43, rest green | 1.00 | 1.00 | .00 | 1.00 | .52 |
| in-sample unequal 52 `ate` | .20, rest green | 1.00 | .98, rest green | .00 | 1.00 | .28 |
| in-sample unequal 52 `ey1` | 1.00 | .95 | 1.00 | .00 | 1.00 | .02 |
| stacked unequal 26 `ate` | .72, rest green | 1.00 | 1.00 | .00 | 1.00 | .70 |
| stacked unequal 26 `ey1` | 1.00 | .97 | 1.00 | .00 | 1.00 | .50 |

An SE short by 10% is caught, also when it is short only in the rare law, because `se_not_short` reads
the cell itself. `other_laws` was taken as passing. That is realistic for a wrong reference: `ey0`
keeps coverage .945 to .950 under the normal one, far above the floor.

**(b) Can the run crash late? None found.** The synthetic run drew every declared count (270,000 keys,
1.17 million rows) through the real `fit_properties`, `descriptive_tables`, summary, band verdicts,
failure accounting, corrections and writers, with six injected failures in three designs, two of them
band designs. It finished, all six losses were accounted, and `readings.csv` agreed with the corrected
`properties.csv` on every cell. Not exercised at full scale: worker processes, checkpoint resume, and
the declared-run guard and copy. An `AssertionError` from `_checked_se` stops the run by design. None
fired in 17,500 fits.

**(c) Memory and time.** Peak 1.73 GB in the parent process, one job. The summary took 296 s and runs
twice; the accounting took 93 s with six failures. About 12 minutes in all on this loaded machine. The
row file is 16.6 MB, below the 90 MB split. No finding.

**(d) Primary.** The shared driver ran it end to end at 20 draws and wrote its manifest. At 2,000
draws it passes with high probability. No finding.

## Findings

### S1, should-fix, changes the declaration: a wrong reference or a lost SE correction reads as the predicted shortfall

`_checked_se` (`clustered_site_composition_properties.py`) takes the leverage multiplier from the
estimate it is checking, and nothing checks `reference_df`. The sibling
`clustered_in_sample_properties.py:289-297` does check it. The rows store neither value.

- With the normal reference in place of t, five of the seven red cells above read `predicted
  shortfall` in 95% to 100% of runs.
- Dropping the multiplier shortens the SE to .961 (equal) or .942 (unequal) of its value at 26
  clusters. `se_not_short` misses this because the correct ratio in real fits is 1.05 to 1.08 there,
  not 1 (it is 1.01 at stacked equal 26, where a 5% short SE is caught). The design test's "five percent short" case passes only because its simulated SE has no
  multiplier.
- Today's library is right: all 17,500 fits had the expected `reference_df`, and every multiplier was
  within 2.5% of the hand value below. The gap is in the evidence. After the run, the rows alone could
  not settle the question, and refitting would be needed.

Smallest fix:
1. In `_cell_rows`, stop on `reference_df` different from
   `cluster_reference_df(effective_clusters(cluster, curve=curve, arms=arms))`, as the sibling does.
   This catches a fit that does not use the rule. It does not test the rule itself.
2. Stop when the multiplier is more than 5% from `1 / (1 - 2 * sum(s_g^2))`, with `s_g` the cluster's
   share of the rows. Measured range of the ratio: .975 to 1.025. I did not measure 52 equal, 104
   equal, or the common and constant laws; check them in the smoke.
3. Write `reference_df` and `leverage_multiplier` to the rows.
4. Add a mutation test for each: the normal reference, and a multiplier of 1.

### S2, should-fix, changes the declaration: the reading accepts a bias large enough to cause the red

Clause `bias_and_control` uses the registered margin, .25 SD. A bias of -.1 SD lowers coverage by 1 to
2 points and reads `predicted shortfall` in all but the in-sample unequal 26 cells. A bias of -.2 SD
does so in up to 70% of runs.

Smallest fix: add a clause to the reading only, not to the gate: the absolute standardized bias plus
2.576 / sqrt(R) is at most .10. A correct cell at the largest bias I saw (.031) passes with
probability above .999, and a bias of .10 always fails in expectation (.126). Add the -.1 SD case to
the design test.

### S3, should-fix, changes the declaration: `convergence_hold` will be set in many cells, and nothing says what it means

`composition.csv` sets `convergence_hold` when any one draw of a cell raises `ConvergenceWarning`. In my
fits the solver stopped on `ABNORMAL` in 3 of 2,000 stacked equal-26 draws and 1 of 4,000 in-sample
equal-26 draws, and in none of the other 11,500. At those rates the flag comes up in 10,000 draws
with probability above .999 and about .92. The scope and plan use "convergence hold" to mean no
conclusion on bias, so the page would hold cells for a harmless warning, or the rule would be chosen
after the run. The four fits are converged in fact: refitted with another solver, the estimates and
SEs differ by at most 1.4e-10.

Smallest fix, either one: declare that the warning count is published and holds nothing below a stated
share of draws, such as 1%; or use `solver="newton-cholesky"`, which raised no such warning on these
four draws, and repeat the smoke.

### Nits

- **N1.** On pooled draws, `red` is too strong for in-sample equal 26 `ey1` (.15) and in-sample unequal
  52 `ate` (.31): both are "not predictable" by the declared rule. The outcome is the same, because
  both labels take the same reading. If the declaration is edited for S1 and S2, relabel them from an
  added pilot. My draws were 1.1 to 2.2 SEs above the pilots in the four `ate` cells. I ran the same
  law and settings and found no cause, so I read it as chance. Changes the declaration.
- **N2.** `readings.csv` is built before the failure accounting, so a cell that the accounting turns red
  would still read `green` there. Say in the docstring that such a cell is a defect suspect. Changes
  the declaration's text only.
- **N3.** The docstring says a non-finite estimate is a failed replication, but `_checked_se` runs first
  and raises `AssertionError` on NaN, which stops the run. Return the row to the validator when the
  estimate or SE is not finite. No fit came near this. No change to the declaration.
- **N4.** "At 26 and 52 clusters the t reference is conservative": 52 equal clusters use the normal
  reference. Also, where `reference_df` is `None` the control uses 1.9600 and the reported interval
  1.9611 to 1.9622, so "the same reference" is not exact. No gate reads it. Text only.
- **N5.** In `composition.csv` the `supported` count needs `issued`, and the `supported` coverage row does
  not. They agree unless an interval is withheld. Use one mask. No change to the declaration.
