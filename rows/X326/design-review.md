# Design review 1 of ovb-limit-plain (X326, Part B)

Code: cleverly-tmle bee12be0. Design: plan rev 7. First pass, before the pilot ended.

**Verdict: queue after fixes.** No blocker, three should-fix findings, five nits. No fix invalidates the running pilot. The final joint pass probability is still open: it needs the six fits that the pilot has not reached.

## Cells

There are 210 gated cells a level, 200 level controls, 2 controls of the old rule and 100 primary rows.
"Miss" is the summed probability that a coverage cell of the fit misses its gate, from the design test's own functions on the finished pilot blocks (`an.py`, `an.txt`).
For the other fits only the small planning pilot (`evidence/pilot.csv`) exists, so the column gives the lowest coverage that its bias and SE ratio predict (`ev.py`, normal reading, no pooling, so it errs low).
At 24,000 draws a cell passes when at least .9245 (at .95) and .9585 (at .975) of its draws cover. At 20,000 draws the two values are .9250 and .9588.
Each level control has power above .999: the .85 limit covers at most .877 where at most .915 is needed, and the .995 limit at least .991 where at least .983 is needed. LB0 has no draw yet, so its control power is not measured.

| fit | pilot draws | default_level_coverage | upper_level_coverage | level controls, power | old rule, power | smallest event count (arm size) |
| --- | ---: | --- | --- | --- | --- | --- |
| C5 | 4,000 | miss .036, lowest .931 | miss .037, lowest .963 | > .999 | | none (756) |
| C10 | 4,000 | miss < .0001 | miss < .0001 | > .999 | | none (756) |
| B5 | 4,000 | miss < .0001 | miss < .0001 | > .999 | > .999 | 263 (756) |
| B10 | 2,500 | miss .0005 | miss .0013 | > .999 | > .999 | 263 (756) |
| B0 | 608, planning | lowest .931 | lowest .962 | > .999 | | 264 (756) |
| LC10 | 448, planning | lowest .940 | lowest .969 | > .999 | | none (3,133) |
| LB10 | 448, planning | lowest .936 | lowest .967 | > .999 | | about 1,170 (3,133) |
| LB0 | none | open | open | open | | 1,171 (3,133) |
| AC10 | 520, planning | lowest .935 | lowest .967 | > .999 | | none (756) |
| AB10 | 520, planning | lowest .935 | lowest .965 | > .999 | | 278 (756) |

The refusal, in-scope, paired-level and primary gates miss with probability under .0001 in the four piloted fits. No draw refused, and at least 99.7% were in scope.

## Findings

### 1. Should-fix: C5 alone spends .073 of the .10 that the whole study may miss

- Evidence: cell `C5_atc_lower__measured` is expected to cover .9311 at .95 and .9633 at .975. Its misses are .036 and .037 at 24,000 draws. The four fits so far sum to .075, and six fits are still to come.
- Cause: all of the miss is the pilot's own error, .0033. With the pilot's mean taken as exact, the miss is under .0001.
- The sum is conservative. A joint simulation over the shared draws and both levels gives .061 for C5 where the sum gives .094 (`pp.py`, normal approximation).
- Fix: raise C5 to 60,000 draws (`ovb_limit_plain_properties.py:75-86`). The miss of C5 falls to .016, for about 5 CPU-hours. Extending the pilot of C5 to 12,000 draws would bring it to about .009 if the mean stays, for about 1 CPU-hour (`c5.py`). The plan puts more draws first. Decide after the last pilot block.
- It changes the declaration, not the pilot.

### 2. Should-fix: the design test predicts the old rule's control with an expansion that does not hold there

- Evidence: the expansion gives .828 for B5 and .834 for B10. The plain shares are .876 and .880, a gap of about 9 Monte Carlo errors. The gap of the old limit is far from normal.
- `test_the_expected_coverage_agrees_with_the_shares` lists .95, .975, .85 and .995 and leaves "old" out without saying so. So the test never sees this.
- Effect: the predicted power is too favourable. The control still passes with power above .999 when it is read from the plain share, so the verdict does not move.
- Fix: read the plain share and its binomial error for `OLD_FAMILY` in `miss_probabilities`, and say in the docstring why.
- It changes the design test only, not the declared gates and not the pilot.

### 3. Should-fix: no code runs the declared diagnosis of a red adaptive cell

- Evidence: the reading says that every draw of the cell is refitted and judged by the same gates (`ovb_limit_plain.py:309-315`). `fit` and `measured` take `diagnosis=True`, but `_replicate` (`ovb_limit_plain_properties.py`) never passes it, and nothing builds the refit rows or their verdict. A script would have to be written after the red is seen.
- Fix: add a function that refits the keys of one adaptive cell with `diagnosis=True` under the same sample and fold seeds, and passes the rows to the same summary. Test it on a few draws. Cost at run time is nothing unless a cell is red.
- It changes the study modules, so do it before the declaration. The pilot is not affected, but the edit must wait until the pilot has left that checkout.

### Nits

1. The brief splits the runners by fit. The driver splits every fit into blocks, and the last shard also takes the whole primary phase. The driver's docstring gives the reason, so the code is sound, but the runner table must be rewritten. The primary phase costs roughly 13 CPU-hours, so three equal shards would end hours apart. More, smaller shards balance it.
2. Reading the limits takes most of the time of a parametric fit: .39 of .49 CPU-seconds for B5 (`prof.py`). About 60% of that is the robustness values, which `omitted_variable_bounds` solves again at every level and which the study does not read. Skipping them would save about 10 to 15 CPU-hours. It needs a change in the package or a patch in the harness, so I would not do it for this run.
3. The plan asks for the joint probability with and without an approved adaptive shortfall. The test gives only the first. This matters only if the pilot shows such a shortfall.
4. `test_each_cell_is_the_fit_its_row_will_name` does not check nodes, procedures, targets or treatment kind, which the drafted rows fix. The containment test of the rows will.
5. The first learner of the adaptive outcome regression also puts splines on the binary treatment. The quantile knots collapse, and one 0/1 column is left. This is correct but looks like an error, so a comment would help.

## What was checked and holds

1. **Law.** All truths of C5, B5, LB0, AC10 and AB10 agree with an independent quadrature to 1e-12 (`truth.py`). The propensity lies in .11 to .78 for 99.8% of the parametric law, and in .16 to .70 for the adaptive one. The event floor of 275 follows its rule: the 5th percentile is 294 and the minimum 263 and 264.
2. **Controls.** The .85 limit fails low, the .995 limit fails high and the old rule fails low, each by many errors. The limit that ships covers .945 of the B5 draws where the old rule covers .876.
3. **Harness.** The coverage flags of 568 readings agree with a direct call to the package (`ind.py`). `old_limit` is the same call that `_clamped_limit` made before Part A; the stopping margin that it leaves out is zero in these fits. The mismatch check stops on a wrong level, side or rule. It shares the package's half-width function, so an error in that function is caught by the coverage gates and not by this check.
4. **Shards.** For 1, 3 and 7 shards every key appears once. Rows of three shards equal those of one run exactly (`shard.py`, C5, B10 and LB0, 5 draws each). I did not run the driver's own merge. Sample seeds of the pilot, the property phase and the primary phase are disjoint by construction, and the planning pilot seeds with a list under another root.
5. **Pass probability.** The sum of misses is a valid bound under any dependence. The bootstrap error is integrated over, which is right. The pooled difference between shares and expansion is within 1.3 errors in most fits and 2.7 at the most (C10), at .95, .975, .85 and .995.
6. **Vacuous checks.** None. The paired check passes by construction for a sound harness, and it is there to catch one that reads a single level twice.
7. **Declaration.** The bands, the red-cell readings, the refusal and in-scope gates and the gated policy are in code. The study's scope gate reads the same event floor, strengths, folds, sizes and covariate cap as the drafted rows, and the same cap by the estimate's label.
8. **Nuisances.** The correct parametric arm carries the license. The adaptive learners tune inside each training fold. Only the spline knots are set before the inner split, from covariates alone, so no outcome leaks. No gate or label reads a learner.
9. **Cost.** My single-process timings add up to about 105 CPU-hours, near the plan's figure. The two adaptive fits take more than half.

## For the second pass

Read the joint probability again when all ten fits are done, above all for LB0, which no draw has measured, and for the adaptive nuisance errors at n = 8,000.

The scripts named here lie beside this file. `pp.py` and `c5.py` read `s.pkl`, which `an.py` writes.
