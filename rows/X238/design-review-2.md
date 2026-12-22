# Design review 2: clustered-site-composition (X238), declared at 83ef0f87

**Verdict: queue after fixes.** 0 blockers, 1 should-fix, 4 nits. The should-fix (S1) is the rest of
the first review's S1: the run checks the reported `reference_df`, not the critical value the interval
uses, and the rule is checked against itself. No law, cell, gate or replication count has to change.

Basis: a read of the modules and the `ce09f4da` diff; 24,000 real fits on a private stream (2,500 per
rare design, 250 per common and constant design; no declared seed drawn); a bootstrap of those fits
through the study's own `cell_reading`; in-process mutations; the design test (39 passed); and the
property smoke at 6 draws (exit 0, both tables written). The full-scale synthetic run of review 1 was
not repeated.

## Gated cells

Pass probability is for the positive and its control together, from the committed pilots with their
own error counted (`miss_probability`, rerun). 0.9999 means at least that. The control column is the
pilot IID ratio against the .80 ceiling, and its power.

| cell | declared | pass probability | control | size |
| --- | --- | --- | --- | --- |
| in_sample rare equal 26, ate | not predictable | 0.9169 | 0.499 power >.9999 | 1092 rows, 2.6 responding, about 55 control events |
| in_sample rare equal 26, ey1 | red | 0.0505 | 0.410 power >.9999 | 1092 rows, 2.6 responding, about 55 control events |
| in_sample rare equal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 2.6 responding, about 55 control events |
| in_sample common equal 26, ate | green (default) | 0.9999 | 0.375 power >.9999 | 1092 rows, 13 responding, about 55 control events |
| in_sample common equal 26, ey1 | green (default) | 0.9999 | 0.325 power >.9999 | 1092 rows, 13 responding, about 55 control events |
| in_sample common equal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 13 responding, about 55 control events |
| in_sample constant equal 26, ate | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| in_sample constant equal 26, ey1 | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| in_sample constant equal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| in_sample rare unequal 26, ate | red | 0.0073 | 0.446 power >.9999 | 1092 rows, 2.6 responding, about 55 control events |
| in_sample rare unequal 26, ey1 | red | 0.0000 | 0.364 power >.9999 | 1092 rows, 2.6 responding, about 55 control events |
| in_sample rare unequal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 2.6 responding, about 55 control events |
| in_sample common unequal 26, ate | green (default) | 0.9999 | 0.304 power >.9999 | 1092 rows, 13 responding, about 55 control events |
| in_sample common unequal 26, ey1 | green (default) | 0.9999 | 0.262 power >.9999 | 1092 rows, 13 responding, about 55 control events |
| in_sample common unequal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 13 responding, about 55 control events |
| in_sample constant unequal 26, ate | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| in_sample constant unequal 26, ey1 | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| in_sample constant unequal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| in_sample rare equal 52, ate | green | 0.9996 | 0.500 power >.9999 | 2184 rows, 5.2 responding, about 109 control events |
| in_sample rare equal 52, ey1 | green | 0.9941 | 0.408 power >.9999 | 2184 rows, 5.2 responding, about 109 control events |
| in_sample rare equal 52, ey0 | green (default) | 0.9999 | none | 2184 rows, 5.2 responding, about 109 control events |
| in_sample common equal 52, ate | green (default) | 0.9999 | 0.382 power >.9999 | 2184 rows, 26 responding, about 109 control events |
| in_sample common equal 52, ey1 | green (default) | 0.9999 | 0.332 power >.9999 | 2184 rows, 26 responding, about 109 control events |
| in_sample common equal 52, ey0 | green (default) | 0.9999 | none | 2184 rows, 26 responding, about 109 control events |
| in_sample constant equal 52, ate | green (default) | 0.9999 | none | 2184 rows, 52 responding, about 109 control events |
| in_sample constant equal 52, ey1 | green (default) | 0.9999 | none | 2184 rows, 52 responding, about 109 control events |
| in_sample constant equal 52, ey0 | green (default) | 0.9999 | none | 2184 rows, 52 responding, about 109 control events |
| in_sample rare unequal 52, ate | red | 0.0675 | 0.435 power >.9999 | 2184 rows, 5.2 responding, about 109 control events |
| in_sample rare unequal 52, ey1 | red | 0.0062 | 0.352 power >.9999 | 2184 rows, 5.2 responding, about 109 control events |
| in_sample rare unequal 52, ey0 | green (default) | 0.9999 | none | 2184 rows, 5.2 responding, about 109 control events |
| in_sample common unequal 52, ate | green (default) | 0.9999 | 0.312 power >.9999 | 2184 rows, 26 responding, about 109 control events |
| in_sample common unequal 52, ey1 | green (default) | 0.9999 | 0.270 power >.9999 | 2184 rows, 26 responding, about 109 control events |
| in_sample common unequal 52, ey0 | green (default) | 0.9999 | none | 2184 rows, 26 responding, about 109 control events |
| in_sample constant unequal 52, ate | green (default) | 0.9999 | none | 2184 rows, 52 responding, about 109 control events |
| in_sample constant unequal 52, ey1 | green (default) | 0.9999 | none | 2184 rows, 52 responding, about 109 control events |
| in_sample constant unequal 52, ey0 | green (default) | 0.9999 | none | 2184 rows, 52 responding, about 109 control events |
| in_sample rare equal 104, ate | green | 0.9998 | 0.501 power >.9999 | 4368 rows, 10.4 responding, about 218 control events |
| in_sample rare equal 104, ey1 | green | 0.9956 | 0.409 power >.9999 | 4368 rows, 10.4 responding, about 218 control events |
| in_sample rare equal 104, ey0 | green (default) | 0.9999 | none | 4368 rows, 10.4 responding, about 218 control events |
| in_sample common equal 104, ate | green (default) | 0.9999 | 0.386 power >.9999 | 4368 rows, 52 responding, about 218 control events |
| in_sample common equal 104, ey1 | green (default) | 0.9999 | 0.336 power >.9999 | 4368 rows, 52 responding, about 218 control events |
| in_sample common equal 104, ey0 | green (default) | 0.9999 | none | 4368 rows, 52 responding, about 218 control events |
| in_sample constant equal 104, ate | green (default) | 0.9998 | none | 4368 rows, 104 responding, about 218 control events |
| in_sample constant equal 104, ey1 | green (default) | 0.9999 | none | 4368 rows, 104 responding, about 218 control events |
| in_sample constant equal 104, ey0 | green (default) | 0.9568 | none | 4368 rows, 104 responding, about 218 control events |
| in_sample rare unequal 104, ate | green | 0.9998 | 0.432 power >.9999 | 4368 rows, 10.4 responding, about 218 control events |
| in_sample rare unequal 104, ey1 | not predictable | 0.9211 | 0.348 power >.9999 | 4368 rows, 10.4 responding, about 218 control events |
| in_sample rare unequal 104, ey0 | green (default) | 0.9999 | none | 4368 rows, 10.4 responding, about 218 control events |
| in_sample common unequal 104, ate | green (default) | 0.9999 | 0.318 power >.9999 | 4368 rows, 52 responding, about 218 control events |
| in_sample common unequal 104, ey1 | green (default) | 0.9999 | 0.275 power >.9999 | 4368 rows, 52 responding, about 218 control events |
| in_sample common unequal 104, ey0 | green (default) | 0.9999 | none | 4368 rows, 52 responding, about 218 control events |
| in_sample constant unequal 104, ate | green (default) | 0.9999 | none | 4368 rows, 104 responding, about 218 control events |
| in_sample constant unequal 104, ey1 | green (default) | 0.9999 | none | 4368 rows, 104 responding, about 218 control events |
| in_sample constant unequal 104, ey0 | green (default) | 0.9999 | none | 4368 rows, 104 responding, about 218 control events |
| stacked rare equal 26, ate | not predictable | 0.5948 | 0.508 power >.9999 | 1092 rows, 2.6 responding, about 55 control events |
| stacked rare equal 26, ey1 | red | 0.0591 | 0.417 power >.9999 | 1092 rows, 2.6 responding, about 55 control events |
| stacked rare equal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 2.6 responding, about 55 control events |
| stacked common equal 26, ate | green (default) | 0.9999 | 0.378 power >.9999 | 1092 rows, 13 responding, about 55 control events |
| stacked common equal 26, ey1 | green (default) | 0.9999 | 0.328 power >.9999 | 1092 rows, 13 responding, about 55 control events |
| stacked common equal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 13 responding, about 55 control events |
| stacked constant equal 26, ate | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| stacked constant equal 26, ey1 | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| stacked constant equal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| stacked rare unequal 26, ate | red | 0.0012 | 0.443 power >.9999 | 1092 rows, 2.6 responding, about 55 control events |
| stacked rare unequal 26, ey1 | red | 0.0000 | 0.361 power >.9999 | 1092 rows, 2.6 responding, about 55 control events |
| stacked rare unequal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 2.6 responding, about 55 control events |
| stacked common unequal 26, ate | green (default) | 0.9999 | 0.308 power >.9999 | 1092 rows, 13 responding, about 55 control events |
| stacked common unequal 26, ey1 | green (default) | 0.9999 | 0.266 power >.9999 | 1092 rows, 13 responding, about 55 control events |
| stacked common unequal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 13 responding, about 55 control events |
| stacked constant unequal 26, ate | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| stacked constant unequal 26, ey1 | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| stacked constant unequal 26, ey0 | green (default) | 0.9999 | none | 1092 rows, 26 responding, about 55 control events |
| primary, common unequal 52, all three estimands | green | above .999 each (coverage) | none | 2,184 rows, 2,000 draws |

**All together.** The 61 positives declared green pass together, with their controls, with probability
at least .945 (the misses sum to .0549). The largest term, .043, is the band of `ey0` at 104 equal
clusters under the constant law. The chance that all 104 cells are green is about 0, as declared.

## The declared reading

**A correct estimator.** Chance that each clause fails, for the 11 `rare` cells not declared green:

| clause | chance of a false failure | basis |
| --- | --- | --- |
| `split` | none in 60 resampled studies per cell | bootstrap of my fits |
| `se_not_short` | at most .0009 in a cell, .0013 summed | RMS ratio 1.02 to 1.08, pilots and my fits pooled |
| `as_predicted` | .005 a cell by construction, .055 summed. Pooled with my fits: at most .0035, .010 summed | beta-binomial |
| `control` | below .0001 | pilot ratios |
| `bias_small` | below 1e-12 a cell | true bias is 0: with the arm means of the same draws as control variate (exactly unbiased here), it is .000 to .001 SD, SE at most .0006 |
| `se_corrected` | about 0 | mean factor within .0052 of the formula on 2,500 fits, SE at most .00015, against .012 |
| `other_laws` | .00015 summed | `miss_probability` |

The summed chance of a false `defect suspect` in these cells is about .011 on pooled draws and .057 on
the pilots alone. With the 61 green cells, a correct estimator ends with no suspect with probability
at least .93 (pooled reading clauses) or .89 (pilots only). Both are union bounds.

**A wrong one.** Share of 60 resampled studies in which the cell reads `predicted shortfall`. The rest
read `defect suspect` unless marked green. `J - 2` is t with the raw cluster count.

| cell (rare law) | right | no leverage factor | bias -.1 SD | normal reference | t(J - 2) |
| --- | --- | --- | --- | --- | --- |
| in-sample equal 26 `ate` | .03, rest green | .00 (.37 green) | .00 | .67 (.07 green) | same as right |
| in-sample equal 26 `ey1` | 1.00 | .00 | .02 | .98 | same as right |
| in-sample unequal 26 `ate` | 1.00 | .00 | .00 | .42 | 1.00 |
| in-sample unequal 26 `ey1` | 1.00 | .00 | .00 | .00 | .72 |
| in-sample unequal 52 `ate` | .77, rest green | .00 (.02 green) | .00 | 1.00 | 1.00 |
| in-sample unequal 52 `ey1` | 1.00 | .00 | .00 | 1.00 | 1.00 |
| stacked equal 26 `ate` | .35, rest green | .00 | .00 | .93 | same as right |
| stacked equal 26 `ey1` | 1.00 | .00 | .03 | 1.00 | same as right |
| stacked unequal 26 `ate` | .98, rest green | .00 | .02 | 1.00 | 1.00 |
| stacked unequal 26 `ey1` | 1.00 | .00 | .00 | .58 | 1.00 |

A lost leverage factor is always caught in a red cell, and so is a bias of -.1 SD, nearly always. A
wrong reference is not (S1).

## Fixes of the first review

| item | state |
| --- | --- |
| S1, correction | fixed: `se_corrected` works (table above) |
| S1, reference | partly fixed: see S1 below |
| S2, bias | fixed |
| S3, convergence hold | fixed: 5 of 2,750 stacked equal-26 fits warned and none of the other 21,250, so the 1% limit is not reached by chance |
| N1 | accepted, not re-raised. On all draws (pilots, review 1, mine) in-sample unequal 52 `ate` covers .907 and passes with chance .41 |
| N2, N3, N5 | fixed. A NaN estimate or SE is recorded as a failed replication, checked by mutation |
| N4 | text fixed |

## Checks

1. **Law: no finding.** Truths recomputed by hand: .06, .16, .10 (rare, constant) and .30, .40, .10
   (common). Propensity is 1/2. No efficiency bound is claimed.
2. **Controls: no finding.** Largest pilot ratio .508 against .80.
3. **Ladder: no finding.** No failed fit in 24,000.
4. **Pass probability: no finding.** Above .90 without the declared reds. Their diagnosis stands: my
   coverages agree with the pilots, bias is 0 and the RMS SE is not short. No sequential rule.
5. **Something to measure: no finding.** SEs, factors, references and responding counts vary.
6. **Comparator:** none.
7. **Declaration:** S1 and N2.
8. **Nuisances: no finding.** Both regressions are correctly specified, and no cell gates a learner.

## Findings

### S1, should-fix, changes the declaration: a wrong reference still reads as the predicted shortfall

The module says the degrees of freedom "need no clause", because a row with a wrong reference stops
the run (`clustered_site_composition_properties.py:50-51`). `_checked_inference` (`:270`) does not
deliver that in two cases. I imposed each one, and `_cell_rows` accepted all three designs tried
(in-sample equal 26, in-sample unequal 52, stacked unequal 26).

- **The interval does not use the reported df.** `ParameterEstimate.ci` reads `_capped_reference()`,
  not `reference_df`. With that method returning `None`, the interval used 1.960 in place of 2.064
  (equal 26) and 2.194 (unequal 52, `ey1`), and `reference_df` still read 24 and 11.3.
- **The rule itself is wrong.** The expected value (`:289`) comes from the package's own
  `cluster_reference_df`. With the rule returning `None`, both sides agree. The rows then hold `inf`,
  and no clause reads the column. Plan section 5 promises "the design's reference degrees of freedom".

What this costs: in the table above, 8 of the 10 cells read a normal reference as the shortfall in 58%
or more of runs. A normal reference in every fit would still be caught by one cell, in-sample unequal
26 `ey1` (coverage .861, lowest predicted .866). One confined to the stacked route or to 52 clusters
could pass as the shortfall, and so could t(J - 2) everywhere: no cell catches it in more than 28% of
runs. The shipped library is right: in all 72,000 intervals the half-width over the SE equals
t(min(`reference_df`, `leverage.df`)) to 1.2e-15. The gap is in the evidence.

Smallest fix:
1. In `_checked_inference`, stop the run unless the half-width of `estimate.ci` over the SE equals the
   t quantile at the smaller of `expected` and `estimate.leverage.df`, within 1e-9. When `expected` is
   `None`, use `leverage.df` alone.
2. In the design test, pin the rule to numbers not taken from the package, on one fixed draw per
   design. The Kish count less 2 is 24 (equal 26), 15.15 (unequal 26) and 32.30 (unequal 52), and it
   is an upper limit there. In the unequal rare designs the within-cluster test lowers `ate` and `ey1`
   to medians of about 5 (26 clusters), 12 (52) and 25 (104). A hand Bell-McCaffrey df gives the value.
3. Add three mutations: the interval on the normal reference with `reference_df` kept, the rule
   returning `None`, and the rule returning J - 2.
4. Correct lines 50 and 51. Only items 1 and 4 change the declaration.

### Nits

- **N1.** No test exercises `se_corrected` inside `cell_reading`. I forced the clause to hold, and all
  39 design tests passed: `test_the_correction_clause_sees_a_dropped_factor` repeats the `isclose` call
  instead of calling the reading. Pass a factor of 1 through `read()` and assert that only this clause
  fails. No change to the declaration.
- **N2.** The declaration does not give the chance that a correct estimator ends with no suspect. State
  the .89 (pilots only) from the section above. Text only.
- **N3.** "The fits lie within 0.007" (`:215-216`) holds for a cell's mean. Single fits differ by up to
  about .02 at 26 unequal clusters. Say "cell means". Text only.
- **N4.** `cell_reading` ignores `convergence_hold`, so a held cell could read `predicted shortfall`
  while `composition.csv` says no conclusion is drawn. The observed warning rate makes this
  practically impossible. One sentence saying the hold wins is enough. Text only.
