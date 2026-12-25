# X327 plan review 2 (repeat review)

**Verdict: amend, then implement.** The correction, the deciding df, the solve and the routes of rev 2 hold. The silent rule still shows intervals with almost no width in two ordinary designs, and it hides many good intervals in a third. One gate has a target that does not exist.

- Plan: rev 2 at plans commit `3cff4f0167b4e475f846867f4d3bd1bda9b24fae`, compared with `eff4639705dfdaa248288fd6d08a47f9d347cfe5`. Only the changed sections were reviewed.
- Code: cleverly-tmle `36e56a91`, read only.
- Counts: **1 blocker, 2 majors, 6 minors, 1 nit.**
- Scripts ran in `/tmp/x327/review2` with the plan's `evidence/` on the path. They use the plan's `one_value`, its silent share with the cross-node covariance, its new root and its d. The command is given with each result. Each law is described so that it can be rebuilt.

## Do the fixes of review 1 hold?

| # | holds? | check |
| --- | --- | --- |
| 1 silent rule | **no.** The inputs of the finding are right now. Other inputs give the same defect | finding 1 |
| 2 decision gate | **yes on four of five cells.** On `silent0`, `silent1` and `silent40` the withheld fits are exactly the constant ones: 387 of 1,200, 143 of 923 and 102 of 1,200, with no mismatch on either thin target (`b.py`). `silent_continuous` is not fully defined | finding 3 |
| 3 `contrast()` | **yes.** With the change patched in on a clustered fit, the difference of two withheld blips stays withheld and their sum is shown. The support label stays `experimental` and no df of an input leaks (`d.py`) | no finding |
| 4 t band | **yes.** `bars_default_band` stops only the normal band for a `deciding_df`. A `reference_df` still stops both, so clustered fits do not change | no finding |
| 5 uncorrected control | **yes** | no finding |
| 6 `snmm-near-floor` | **yes in substance.** The rule allows "stands", because every declared reading passes in projection. The edit is in the wrong function, and the probe is too small | findings 4 and 5 |
| 7 rounding | **yes.** Blips clear, and regimen contrasts give the same df in four row orders | finding 6 for a thin margin |
| 8 earlier nodes | **yes**, named as a miss with a test | |
| 9 "exact" limited to blips | **yes** | |
| 10 share with covariance | **yes** | |
| 11 binary floor | **yes** for binary. The new weighted cell has the same gap | finding 7 |
| 12 model check | **partly.** The direction is right, the size of the shortfall is not supported | finding 8 |
| 13, 14, 15 | **yes**, but one more test pins the old behaviour | finding 4 |

## Blocker

### 1. The silent rule still shows intervals of almost zero width, and its list of misses is not complete

The rule asks whether *any* row with another outcome value reads the direction, up to 1e-10. It does not ask how much such rows contribute. A row can read the direction and still carry almost no information. Then the interval rests on rows with one outcome value, its SE is close to 0, and the rule reports a share of exactly 0. Neither case below is in "What it misses". Both use n = 2,000, a binary outcome, five folds and an intercept-only blip.

- **Dose.** A2 is a continuous dose. 1,988 rows have a dose near 0 (0 to .02, or 0 to .1; half of them exactly 0). 12 rows have a dose of .9 to 1.1. Event risk is .05 + .05 × dose. All learners are the plan's GLMs.
- **Small group in equipoise.** 970 rows are never treated at node 2, 970 always, and 60 are randomised. The adjustment set holds the group, the blip features do not. Event risk is .01 or .04 in the group and about .3 elsewhere. The propensity and outcome learners are penalised logistic regressions.

`python a.py dose02 400`, `python a.py dose 400`, `python a.py equi 600`:

| law | fits | deciding rows have one outcome value | withheld by the plan's rule | coverage on those fits, new interval | coverage, all fits | oracle SD, all fits |
| --- | --- | --- | --- | --- | --- | --- |
| dose, others 0 to .02 | 400 | 99 | **0** | **.000** | .750 | .975 |
| dose, others 0 to .1 | 400 | 99 | **0** | **.121** | .780 | .965 |
| equipoise group of 60 | 600 | 127 | **0** | **.000** | .783 | .943 |

One dose fit reports −.046 with the interval −.063 to −.029. The truth is +.050. The fit gives no warning and reads `experimental`, d = 11.2 (`f.py`). On the equipoise law d is about 49, so the label of too few rows does not appear either.

This is the row's main defect, at the same rate as in the table of 2.4. The sentence "the data hold no variation of the outcome that could show the noise along that direction" is the right idea. The test in 2.4 is only a sufficient case of it. No cell of 5.1 can turn red on it, because every silent cell is an exact cell.

**Remediation.** Measure what the other rows contribute, not whether they exist.

- *A candidate that worked here.* Scale each row of d_i by the size of its own residual design Z̃_{t,t,i}, then take orthonormal columns. Call a direction silent when rows with other outcome values hold less than 1e-3 of it, in place of 1e-10. It withheld 99 of 99, 99 of 99 and all of the constant equipoise fits (48 of 48 in 200 fits). It added no fit on the dose laws. It matched the known rare cell in every fit of `silent0`, `silent1`, `silent40` (400 draws each) and a `silent_continuous` law (300 draws), and gave the plan's withheld rate on a two-modifier law (.315).
- *What to settle.* In the equipoise law it also withheld .796 of the fits where the group's outcome varies. I read these as fits with one arm without an event, which 2.4 would withhold as a cell of its own; confirm that. A tolerance of 1e-2 is too large: one event in a cell of 250 rows is then flagged. Choose the tolerance on declared grounds, and test one event in 40, 150 and 1,000 rows.
- Add both laws as tests, and one as a study cell with the decision gate. If a class is left out on purpose, name it in 2.4 and in the docs with its coverage of 0. Do not call the list complete.

## Majors

### 2. With several modifiers the 1% cut hides most intervals of a dense effect that cover well

The plan says that dense coefficients read a silent cell with a share below 1%. That is true of one cell of 12 rows. It is false for a saturated blip with rare events, where several cells of 100 to 250 rows have no event. Law: n = 2,000, balanced binary treatments, binary modifiers with all interactions at node 2. The estimate is `ate_regimen[01 vs 00]`, the average effect of A2 (`python a.py sat2 700`, `python a.py sat3 700`).

| modifiers, base risk | fits | withheld | today's coverage, withheld fits | today's coverage, all fits | median d |
| --- | --- | --- | --- | --- | --- |
| 2, .01 | 699 | .332 | .927 | .959 | 1,966 |
| 3, .02 | 700 | **.576** | .938 (standard error .012) | .951 | 1,966 |

The median share in the second law is .057. Leaving out a share s of the variance shortens the SE by √(1 − s). At s = .057 that costs about .007 in coverage. The same happens in the plan's `silent_continuous` design: the modifier of the dense L2 has a median share of .040 in fits with a constant cell. It is withheld in all 200 such fits of 800, and today's interval covered it in .988 of 81 such fits.

So the rule takes away the main result of a dense trial-like fit in more than half of the samples, for a small shortfall. The plan does not say so, and no study cell measures it.

**Remediation.** Either set the cut by the coverage it costs (a share of .10 costs about .013, .05 about .006), or show the interval with a label between 1% and that cut. If 1% stays for the sake of X319, say why in 2.4, state this cost in section 1 and the docs, and report the withheld rate in a dense cell with several modifiers. In every case correct the bullet "A share, and not any loading".

### 3. `silent_continuous` has a target that the estimator refuses

5.1 declares two thin targets for each law, "the modifier and the contrast" when the treated level is rare. This cell has the blip feature L2, a time-varying covariate. `StructuralNestedMean.fit` refuses regimens with such a feature (`structural.py:2065-2067`, `_COVARIATE_FEATURE_REFUSAL`), so there is no contrast. `silent2.py` and `silent3.py` fit it with no regimens. The gate "withheld for the two thin targets" cannot be computed.

The decision gate itself holds on the modifier `blip[A2:1:A1]`: 200 constant cells in 800 fits, 200 withheld, no mismatch (`e.py`). The modifier of L2 is also withheld in those fits, as finding 2 says.

**Remediation.** Declare one gated target for this cell, `blip[A2:1:A1]`. Say what is expected of `blip[A2:1:L2]`. Or make the continuous feature a baseline covariate, which keeps the contrast, and measure the gate again.

## Minors

4. **The edit belongs in `uncorrected`, not in `rebuilt`.** `test_the_mutation_changes_the_curve_and_nothing_else` (`tests/unit/test_snmm_near_floor_design.py:281-303`) rebuilds the *reported* curve and asserts the reported interval to 1e-12, on `rare0` among others. When `rebuilt` clears `deciding_df`, it fails: with a df of 5.4 the first blip reads 1.726 to 3.493 as shipped and 1.757 to 3.462 as rebuilt. Clear the field in `uncorrected` (`snmm_near_floor.py:492`), and add this test to section 4. Correct the docstring that says "nothing else" changes. The study also has a `recorded-before` row already (`recorded-before.md:161`). It says that every gated cell "keeps its numbers", which this row makes false. Rewrite it, do not only add to it.

5. **The probe of 200 fits cannot decide the projection.** The shift is about .010, so about 1 fit in 100 changes. The standard error of a paired shift is then about √(.01 / 200) = .007. The margin left is .008 (.962 against .97). Use at least 2,000 fits for each rare law, with the study's own seeds as the rerun rule asks. That is about 11 CPU-minutes a law at .17 s a fit, both versions. The rest of 5.2 follows the rule: module hashes are not gated, and the edit changes no committed number.

6. **Rounding in `contrast()` is close to the threshold.** Clearing acts on the blips, but a linear combination cancels again. With the calendar-year feature, the effect of A2 at A1 = 1 and X = 2,020 through `contrast()` leaves rows at up to 8.3e-13 of the top. The threshold is 1e-12. No row was counted in four row orders (df 734.3115 each time; `y.py`), so the criterion holds here with almost no margin. Apply the clearing rule to derived curves too, or build them from the orthonormal basis. Add `contrast()` to the permutation test.

7. **`weighted50` does not support a floor of 24 rows.** I measured it: 4,000 fits, coverage .954 and .959, SE ratio .996 and 1.000, d of 35.2 and 35.1 (`run3.py` with K = 50 and log SD .5). The gates would pass, but the cell sits at 35 deciding rows. Weighted fits between 24 and 35 would lose the label without evidence. Use fewer rare rows so that d is about 24, as `binary0` does. The plan also has no Gaussian measurement of this cell: `run4.py` fits it with a binary outcome. Add it to the table that says each gate passes with probability .99.

8. **"Up to 12% too small" in 2.5 is mostly search noise.** I refitted the 2,400 fits of `oracle.py` and got the same eigenvalues, .88 to 1.06. The true covariance is estimated from the same 2,400 draws. If the check's mean covariance were exactly right, the smallest eigenvalue would still average .921, with a 1% point of .881. The worst direction found on one half of the fits has a ratio of .956 on the other half. The mean eigenvalue is .965 against 1.004 under the null (SD .011), so a shortfall of about 3% to 5% is real. The size with the other half's covariance is .057, against .062 shipped; the paired difference with the plan's covariance is .0075, standard error .0038 (`orc.py`). State "about 4% too small on average", drop the 12%, and call the cause likely. The size of the cell, .062 to .068, is supported. The decision to leave the check alone stands. Say plainly that this cell does not meet the criterion "holds its level", so that its acceptance is a choice.

9. **Weights and the count of values.** 2.4 scans "each outcome value that at least two rows share". `one_value.py` also scans single rows when the outcome has few values. Pick one and test it, because the study's decision gate reads the code and not the text.

## Nit

10. Citations and one sentence. `_status_before_deciding` starts at `results.py:935`, not 931. The comment on the first-order covariance is at `structural.py:5034`, not 5020. "At least .995 up to a coverage of .940 at 10,000 or more fits (.964 at 10,000 for .940 itself)" contradicts itself: at 10,000 fits it is .9957 at .938 and .964 at .940.

## Checks with no finding

- The orthonormal solve and the clearing at 1e-9: reviewed against `round2.py`. Real rows sit five orders above the cut in all five feature scales. The per-node basis leaves the estimate unchanged.
- The decision gate under weights: no silent cell is weighted, so the 1% share is never near its cut there. The smallest share of a thin target with a constant cell was .825.
- The controls on `silent0`, `silent1`, `silent40`: today's coverage is .68, .84 and .91 on both targets, so each can fail as declared.
- Pass probabilities: I recomputed the entries of 5.1 for .955 to .965 at 20,000 and 30,000 fits and the control entries. They are right to .001.
- The other changed citations open on the named code.

## Remediation (plan rev 3)

| # | answer |
| --- | --- |
| 1 | Fixed with a second part of the rule that counts the events behind the estimate itself (2.4). It withholds 99 of 99, 99 of 99 and 127 of 127 of the constant fits. The candidate of this finding was not used: the varying fits of the randomised group that it withholds cover .994, so they should be shown. Both laws are tests, and the dose law is a study cell with the decision gate. The list of misses no longer claims to be complete, and gains the group that both parts can miss. |
| 2 | Fixed: withheld above 10%, labelled from 1% to 10%. The cut comes from the coverage it costs. The saturated law is a reported study cell. |
| 3 | Fixed: one gated target. |
| 4, 5 | Fixed in 5.2. |
| 6 | Fixed in 2.7: derived curves clear their own cancelled terms. |
| 7 | Fixed: 34 rare rows, d about 24. |
| 8 | Fixed in 2.5. The cell is accepted as a stated exception. |
| 9 | Fixed: the text and a test say which values are scanned. |
| 10 | Fixed. |
