# X336 plan rev 2: review 2

**Verdict: amend then implement.** Plans commit read: `cf68270f`. Code read at cleverly-tmle `36e56a91`. "Prototype" is the rev 2 prototype.

Counts: **2 blockers, 3 majors, 4 minors, 1 nit.**

The new variance rule is right. An independent calculation gives its expectation, its degrees of freedom and its joint law, and no dense coefficient gets worse. Both blockers are in the rules for when an interval is shown. Each has a local fix, and neither needs a new design.

The scratch scripts are in `/tmp/x336rev2`. They run with `PYTHONPATH` set to the `src` of the prototype or of main.

## Earlier findings

| finding | closed? |
| --- | --- |
| B1 corrected curve biased in a replicate form | closed. See check 1 |
| B2 dense-width gate red by construction | closed. In the dense pilot cell the SE over SD is .938 and .963 against main's .937 and .962 on the same samples |
| M1 degrees of freedom ignore the strata | closed |
| M2 no cell sees filled strata, and an ungated fallback | closed. `proj_fill` is gated, and the fallback is gone |
| M3 joint test on a stratified design | the law is right, but its scale is not stated: N4 |
| M4 cell rule of the risk rows | the three named cases are closed. The limit opens a new hole and the rule withholds sound rows: N2, N3 |
| M5 one coefficient withholds the fit | closed for the case it named. The replacement shows a zero-width interval in another: N1 |
| M6 refits counted as failed | closed for few units. A constant cell can now be hidden: N5 |
| m1, m2, m3, m4, m5, m6, m7, n1 | closed |

## Blockers

**N1. Without the nonzero-row count, a coefficient with no design variance is shown with a zero-width interval.** (Section 2, "Degrees of freedom"; section 3, line 5; T6b.)

A JKn design may declare certainty PSUs with `id=` and `rscales=`. No replicate deletes them, so their $A_{gg}$ is 0. For a level that only such units hold, $V_A=0$, the form is 0, and $\nu_c = 0/0$. The prototype returns infinity there, so the design's own count applies. The direction does not join `lost`, because $V_A$ is 0 in it too.

`cert.py` fits an in-sample `TMLE(msm=)` with an indicator-coded model. The level sits in 8 certainty units, and 36 pairs hold the rest:

| coefficient | main | prototype |
| --- | --- | --- |
| `c01`, `c11` | `no_cluster_variance_plugin`, no interval | **shown, SE 0, df 36, interval [.2021, .2021] and [1.3256, 1.3256]** |
| `c00`, `c10` | withheld with them | shown, SE .037 and .052, which is right |

Main withholds because the nonzero-row count is 0, so this is a regression. (With zero `rscales=` on complete pairs, main shows the zero-width interval already.) PSU-balanced cross-fitting refuses a stratum with one PSU, so the first case is limited to fits without it.

*Remediation.* Withhold a coefficient whose $c^\top V_A c$ is 0 against $c^\top V c$ beyond rounding, under its own status, and leave the other coefficients alone. Define $\nu_c$ as 0 there, not infinity. Do not withhold for a partial certainty share: that is the variance the design declares. Say so in the docs. Add this design to T6b, with "return infinity for a zero trace" as its mutation, and add a pair design with zero `rscales`.

**N2. The limit of 10 joint patterns is read per call, so comparing with a continuous score shows an interval that covers 0%.** (Section 2, "How many values".)

The plan says that beyond 10 patterns an empty cell "says nothing". That is true of a continuous score, but not of a binary score in the same call. `cells.py compare` has 1,000 of 2,000 rows at S = 1, all treated, and compares S with a continuous score. On main, `risk_difference` of S covers **0 of 300** samples (bias .330, SE .037). The call has far more than 10 joint patterns and no arm with one outcome value, so the plan's rule still shows it. Without `compare=` the same row is withheld.

The joint reading also errs the other way. A one-score row would be withheld for an empty joint cell although its own score's cells are full. The same number would then change its status when a second score is added.

*Remediation.* Apply the rule per row and per score.
- The risk row of one score reads that score's own patterns, up to 10.
- The paired row reads the joint patterns when there are at most 10. It also reads the patterns of each single score that has at most 10 values, and it is withheld where such a cell is empty (or constant) and its loading is not 0 on some row of the cell.

Add to T11: a binary score with an empty arm compared with a continuous one (both risk rows withheld), and two binary scores with only a joint cell empty (the two single rows shown). Mutation: count the patterns of the whole call.

## Majors

**N3. A risk row is withheld for a cell that cannot matter.** (Section 2, last paragraph of the cell rule.)

X319's principle is about a saturated coefficient, whose loading on a cell does not shrink with the cell. A risk difference weights a cell by its share of the rows, so a tail value with a few rows has almost no effect on it. `cells.py rare` has a randomized arm and a score with 7 values, the top one held by 3 of 2,000 rows. That cell lacks an arm in 504 of 2,000 samples:

| samples | main's coverage | bias | SE |
| --- | --- | --- | --- |
| the top cell has both arms | .952 | .003 | .019 |
| the top cell lacks an arm | .966 | .001 | .019 |

The plan withholds the interval in the second row, a quarter of all samples. For a binary outcome it withholds far more, since 2 or 3 rows of one arm often share one outcome value. In this law the largest possible bias of that cell is about .001 for each unit of outcome, a twentieth of the SE.

*Remediation.* For the risk rows only, withhold when the cell can move the estimate. Bound its bias by $P_n[w\,|\omega|\,1_c]$ times the outcome's range (its standard deviation for an unbounded outcome), sum the bound over empty and constant cells, and withhold above a declared fraction of the SE, such as .1. Report the rule in the docs. The calibration keeps X319's rule. Test one cell on each side of the bound, and a rare constant cell. If the plan keeps the strict rule instead, it must state this loss and show that it is wanted.

**N4. The joint law and the lost share must be scaled by $V_A$, and the plan does not say so.** (Section 3, line 7; T8.)

The plan lists how $S$ is drawn and not how the coefficients are. X319's code scales them by the units' total working variance, which is $V$ (`_joint_reference.py`, `_whitened`). $C$ makes the form estimate $V_A$. The two differ under a finite-population correction. `joint.py` gives the size of the planned test (the largest of three p-values) for V and X, with 8 thin units filling 4 pairs, 20,000 draws:

| design | scaled by $V_A$: at .05, .01 | scaled by $V$ |
| --- | --- | --- |
| no correction, equal weights | .0502, .0101 | the same |
| no correction, lognormal weights | .0492, .0092 | the same |
| correction of .7 (`rscales` times .3) | .0492, .0092 | **.0016, .0001** |

With $V_A$ the law is right, also for two filled levels (.0512, .0106), where Hotelling at the design's 40 rejects .129. With $V$ the test has almost no power. T8 has no such design, so it would pass.

`unestimable_shares` has the same mismatch. It divides a `lost` form by `units.total`, which is $V$. The form's new entry is on the scale of $V_A$, so its 1% limit is too loose under a correction.

*Remediation.* State that $b \sim N(0, V_A)$ in the working law, that `_whitened` reads $V_A$ on replicates, and that the share of the new `lost` entry divides by $c^\top V_A c$. Say also how units under `SMALL_UNIT` enter: by their expectation under the form, cross terms included. Add an `fpc` design to T8, with "whiten by $V$" as its mutation.

**N5. Under the new refit rule, `few_deciding_units_plugin` can hide a constant cell.** (Section 2, "Jackknife and refit"; section 3, line 9; T6.)

A refit takes one status. `bounded_status` leaves a withheld status alone, and `_with_deciding_rows` keeps the earlier one in `design_status`. `mask.py` fits a binary outcome with 2 thin clusters and one constant arm, which is what a half-sample often leaves. `msm[av]` has the status `few_deciding_units_plugin` with `design_status = constant_arm_cell_plugin`, and its `unread` record is empty. The rule as written, "reads the estimate" and counts only an empty or unread direction, would accept this refit. The plan says that "a constant cell still counts, as now". Today it counts because either status fails the refit.

*Remediation.* Count a `few_deciding_units_plugin` refit as failed when the estimate's combination loads on an `unread` entry, or when `design_status` is itself a status that `refit_withheld` counts. Do the same in the jackknife. Read the loading of this combination, not only whether the record is empty. Add the masked case to T6, with "ignore `design_status`" as its mutation.

## Minors

- **N6. T1's first tolerance cannot hold as stated.** `joint.py` compares the JK1 form with the clustered variance. With equal thin units and unequal dense ones, the relative difference is 6e-7 for the intercept and 4e-8 for V. With a continuous term and all units equal it is up to 4e-7. It is 1e-15 only when all units are equal and the terms are constant in each unit. Ask for 1e-10 in that case, and 1e-4 otherwise.
- **N7. T3's mutation can survive.** A triangular root follows every triangular recoding, and $(1, V)$ to the two cell means is one. State a recoding that is not triangular, such as a rotation or a new order of the terms.
- **N8. The pilot evidence has gaps.** `score_brr` and the joint test of `proj_fill` have no pilot of the new rule, and the 20,000 BRR fits are of rev 1. `proj_fill` was piloted with V alone in the basis, while its joint test needs V and X. The sizing pilot closes these before the declaration, but section 2a should say so. State also that the joint test is read at the true coefficients, as X319 does. The figures .928 and .942 (section 5, "Not in the study") and the ".5% or less" of the score studies have no stored output in `probes/`.
- **N9. A sizing pilot between .940 and .943 has no reading.** Section 5 sends it to section 2a, question 4, which stops the row only outside [.94, .97]. At .943 the gate passes with probability .705 at 60,000 fits. Say that a pilot below .943 returns the row to its plan, and that a failed joint-test pilot does too.

## Nit

- **N10.** "$C$ ... is 1 in a dense fit" is approximate. The dense eigenvalues of $E$ are 1.008 to 1.016 with 80 units, so $C$ is about .99 there.

## The checks

| check | result |
| --- | --- |
| 1. theory | **right.** `ex.py` builds the form from explicit matrices. The covariance of all coefficients equals $V_A$ to 7e-15 or better on JK1, JKn (2 and 4 a stratum), BRR and a bootstrap, with lognormal weights, unequal units, two overlapping thin terms, two nearly collinear thin terms, `mse` both ways, and an `fpc` that differs by stratum. $\nu_c$ equals the two moments in each |
| can $C$ hurt a dense coefficient? | **no finding.** In the same fits the dense coefficients cover .949 to .952 (main .944 to .950) with SE over SD .995 to 1.006, also where a direction is held by one unit, and where a dense term is correlated with a thin one that fills its pairs. A thin direction held by one unit and one more row has 1 degree of freedom, and only its own coefficient is withheld |
| two thin units in one pair | withheld, $\nu_c = 1.08$. Three apart are shown at 2.15 (coverage .964), and three with two in one pair are withheld at 1.73 |
| several pieces and folds | read in the prototype's code, not recomputed: a unit with rows in two folds enters as two independent parts and the cross terms sum over the whole solve, which is right |
| 2. nonzero-row count | N1 |
| 3. joint law | right once scaled by $V_A$: N4 |
| 4. refit rule, cell rule, refusals | N5, N2, N3. The refusals of `assess_score`: no finding |
| 5. tests | N6, N7, and the additions of N1 to N5. The 2% bound for multipliers that differ inside a unit holds: .9989 to 1.0013 with replicates calibrated to three totals. The other mutations fail their tests, by reading |
| 6. studies | N8, N9. The table of section 2a agrees with `pilot-results.txt`. The controls fail as claimed: the pilots of main give .879 to .911 |
| 7. consistency | N9, N10. No other sentence of rev 1 is left false |

## Limits of this review

`ex.py` and `joint.py` use Gaussian rows and a weighted least-squares projection, not full TMLE fits. The score, the joint test and the refit rule are not in the prototype, so N2 to N5 rest on main's code and fits and on the rule as written.

## Remediation

Plan rev 3, written by the row's session.

| finding | answer |
| --- | --- |
| N1 | Fixed. A coefficient without design variance has 0 degrees of freedom and is withheld alone; T6b has both designs |
| N2 | Fixed. Patterns are read per row and per score; T11 |
| N3 | Fixed with a bound at .25 of the SE and not .1: that caps the loss at .7 points of coverage. In the review's rare-value law the bound is about .13 of the SE for an outcome SD near 1.2, so .1 would withhold it |
| N4 | Fixed. New section "The joint test" and the share of `lost`; T8 has the correction of .7 |
| N5 | Fixed. The rule reads the loading on `unread` and `design_status`; T6 |
| N6, N7, N9, N10 | Fixed in T1, T3, section 5 and section 2 |
| N8 | Fixed. Section 5 names the two unpiloted readings. `probes/score.txt` holds the score figures, and the claim of .5% is withdrawn |
