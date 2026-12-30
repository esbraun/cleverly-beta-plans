# X402: the interval of a fold-targeted arm estimate when folds are thin

Rev 1, 2026-12-30. Rejected: limit 3 was missed, see [the review](independent-plan-review.md)

Row: [row.md](row.md), scope: [scope.md](scope.md). Library read and run at `ef521ad4`. Limits, written and pushed before the final draws: [limits.md](limits.md) (plans `fafb9c18`). Results: [final-test.txt](final-test.txt), [hard-inputs.txt](hard-inputs.txt), [trial-att.txt](trial-att.txt).

**One declared limit was missed.** The candidate widened one clustered cell by 3.1% (1.0309, Monte Carlo error .0003), and the limit was 3%. By the rule in `limits.md` the row then closes with no change. This plan proposes the change all the same, for the reason in section 2a, point 4. The independent reviewer is asked to judge that first. If the answer is no, the row closes with a documented limit. Eric can still decide otherwise, and no code is written before the review is checked.

## 0. Sources read

No paper was used. The rule follows from the algebra in section 2 and from the shipped derivation in cleverly-tmle `docs/technical-reference/inference.md`, "Arm leverage correction". Zheng and van der Laan (2010), which the library cites for the fold update, was not read for this plan, and nothing here is attributed to it.

## 1. Scope

**Ships.** A point-treatment `TMLE` fit with `targeting_scheme="fold"`, stacked or with `cv_evaluation=True`, gets a leverage factor that reads each fold's own update. It covers arm means, differences, risk and odds ratios, attributable risks and fractions, and the values and contrasts of known regimes that already take the arm factor. It covers fits with weights, missing outcomes and clusters.

**Withheld.** The interval, when an arm keeps fewer than 5 residual degrees of freedom after the fold updates. Text: "Too few rows of a treatment arm are left in each validation fold to read the variance of this estimate, because each fold fits its own update. Use targeting_scheme='pooled', which is the default, or fewer folds."

**Unchanged.** Every estimate; every fit with pooled targeting; the ATT and the ATC; working models and effect modification (their own rule, X397); learned rules, policies and the other targets that take only a label.

The ATT and ATC stay because their fold update is one equation for both arms, so little is lost, and their intervals were wide enough in the trial draws: today's variance is 1.2 to 1.8 times the simulated one and coverage .940 to .996 in five of six cells. In the sixth, 1,000 rows and 2 folds, they are .99 and .940. That is up to 300 fits a cell, enough to leave them alone and not enough to call them validated.

## 2. Theory

**Cause.** Arm `a` has covariate `h` and weights `w`. Fold `v` solves `eps_v = sum_v w h e / sum_v w h^2` on its own rows of the arm. Two things follow, and today's factor sees neither, because it reads the arm over all folds together:

1. The residuals shrink by the leverage inside the fold. With `l = w h^2 / S_v` and `q = w^2 h^2 / T_v`, where `S_v = sum_v w h^2` and `T_v = sum_v w^2 h^2`, and errors of equal variance `s2`, the fold's part of the plug-in variance has mean `s2 T_v (1 - 2 A_v + B_v)`, with `A_v = sum l q` and `B_v = sum l^2`. This is the shipped identity, used fold by fold. With `m` rows of equal weight it is `1 - 1/m`.
2. The estimate moves by `eps_v` times `K_v = sum over all rows of fold v of w h_a(W)`. So its true variance from this fold is `s2 T_v r_v^2` with `r_v = K_v / S_v`, and the influence curve takes `r_v = 1`. Folds are drawn without looking at the treatment, so `r_v` varies, and the mean of `r_v^2` exceeds 1 by about `1/m`.

**Factor of an arm.**

    kappa = sum_v T_v (1 - 2 A_v + B_v) / sum_v T_v
    rho   = sum_v T_v r_v^2 / sum_v T_v / (1 - u)^2
    m_a   = (1 + B) rho / kappa

`B` is the shipped one over the whole arm. With one fold `rho` is close to 1 and `m_a` is the shipped factor. `u` is the share of the averaged mass in folds that hold no row of the arm. Such a fold keeps its initial fit, which was trained on the rows of the other folds, so those rows carry its mass too. That last step is an approximation. It is exact when the initial fit is the arm's mean over the other folds.

**Base variance.** `V0 = sum_g (sum_{i in g} c_i)^2 / n^2`, where `c` is the influence curve centred inside each validation fold and `g` a row or a cluster. A stacked curve is centred once, so the noise of `eps_v` comes back as spread between folds. It replaces about half of what the residuals lose, and multiplying it by the factor would count it twice. For a fold-evaluated fit on independent rows `V0` is today's variance.

**Interval.** `V = max(today's variance, V0 (1 + sum_a s_a (m_a - 1)))`, with the shipped residual shares `s_a` (equal shares when every residual is 0). Student t with the smaller of today's degrees of freedom and `kappa_a c_a` over the arms, floored at 5 as today. For equal weights `kappa c` is the number of rows less the number of folds that hold the arm. On clusters every `l` and `q` is a cluster total.

**What is approximate.** Equal error variance inside an arm, one linear step for a logistic update, the factor applied to the whole variance and not only to its residual part (conservative), and `u`. As folds grow, `kappa` and `rho` tend to 1 and the interval to today's, so no asymptotic claim changes. The remainder of the estimator is untouched, so the linear-remainder check does not apply.

## 2a. Early challenge

**1. Can it work at all?** Yes. An interval that knows the simulated variance covers .939 to .954 in the twelve repair cells, so the estimate is sound there and only its variance is wrong. In the final test (seeds from 500,000, 1,000 fits a cell, Monte Carlo error about .007):

| law | rows, folds | report | today covers | new covers | new variance over simulated | width over today | withheld |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| scope's law, difference | 100, 10 | stacked | .940 | .962 | 1.06 | 1.09 | 0 |
| same, one mean | 100, 10 | stacked | .928 | .941 | 1.02 | 1.09 | 0 |
| same, difference | 100, 10 | fold | .920 | .962 | 1.06 | 1.16 | 0 |
| same, one mean | 100, 10 | fold | .913 | .941 | 1.02 | 1.16 | 0 |
| same | 60, 15 | fold | .835 | .957 | 1.04 | 1.44 | 0 |
| same | 40, 20 | stacked | .904 | .981 | 1.12 | 1.30 | .360 |
| same | 40, 20 | fold | .702 | .975 | 1.11 | 2.00 | .360 |
| confounded | 100, 10 | stacked | .925 | .979 | 1.20 | 1.22 | .051 |
| confounded | 60, 10 | fold | .883 | .972 | 1.24 | 1.54 | .217 |
| skewed errors | 60, 10 | fold | .888 | .955 | 1.06 | 1.29 | 0 |
| unequal weights | 100, 10 | stacked | .937 | .971 | 1.11 | 1.15 | .002 |
| tree outcome model | 120, 10 | fold | .924 | .954 | .99 | 1.15 | .001 |
| 50 clusters of 3 | 150, 10 | stacked | .913 | .959 | .99 | 1.19 | 0 |
| 50 clusters of 3 | 150, 10 | fold | .905 | .959 | .98 | 1.24 | 0 |

"New covers" counts the intervals that are shown. The two ratio columns read every fit.

**2. Which routes reach the code?**

| route | what happens | test |
| --- | --- | --- |
| stacked and fold-evaluated | covered | T1, T2, T5 |
| unequal weights, weighted form of the update | covered | T1; a trial cell covers .977 |
| missing outcomes | covered: `h` divides by the observation probability, `K_v` runs over all rows of the fold | T1 |
| clusters | covered, on cluster totals | T1, T5 |
| `repeats` above 1 | each split has its own record; the shipped rule takes the largest factor and the smallest df | T6 |
| ratios, attributable risks, three arms | covered through the shipped gradients and shares | T3 |
| known regimes | covered: a regime is an arm indicator over a propensity. Argued, not simulated | T3 |
| `contrast()` after the fit, joint covariance, bands | the record keeps the fold codes, so a new contrast is computed again from the combined curve; the covariance scales by the stored multiplier | T4 |
| jackknife and replicate variances | keep their variance and take only the df, as today | T6 |
| a fold with no row of an arm | covered by `u` | T1 |
| a fold with weight 0 | gives no `T_v`, no mass and no loss | T1 |
| an update that did not converge | keeps today's status, which comes first | T6 |
| saved results | no compatibility code | none |

**3. Which input would break the rule?** 500 fits each, fold evaluation, 60 rows and 10 folds, against pooled targeting on the same draws:

| errors | today | new | pooled targeting |
| --- | ---: | ---: | ---: |
| one row in five is five units higher | .870 | .954 | .970 |
| lognormal, `sigma` 1.2 | .888 | .946 | .979 |

The first is the kind of law that broke X397's rule. The weakest group found is its 48 fits with `kappa` under .6: .938. The rule is too wide, not too narrow, for a confounded law with few rows (variance 1.2 to 1.3 times the simulated one). Without outcome model, confounded, 100 rows and 10 folds, the estimate itself is biased: an interval with the simulated variance covers .828. Today covers .849 and the new interval .957, by excess width and not by a better estimate, so no claim rests on that cell.

One row of each arm in every fold gives `kappa = 0` and no degrees of freedom, so the interval is withheld. No factor can help there.

**4. What ends the row?** The limits in `limits.md`:

| limit | result |
| --- | --- |
| 1. repair: coverage at least .93, variance ratio .85 to 1.35 | met in all 12 cells: least .941, ratios .98 to 1.24 |
| 2. supported fits: width at most 1.10, coverage at least .93, none withheld | met: widths 1.04, 1.08, 1.09, 1.00, coverage .961, .945, .960, .943 |
| 3. sound fits: width at most 1.03, coverage at least .93 | **missed in one of 4 cells**: clusters, 900 rows, width 1.031. The others: 1.026, 1.022, 1.001. Coverage .943 or more in all |
| 4. at most 1% withheld where today covers .94 | met: at most .1% |
| 5. never narrower | met by construction, 0 of 23,986 fits |

**Why the plan goes on after the miss.** The limit stays as it was written, and it was missed: 1.031 against 1.03. The reason below was given after the result was seen, so the reviewer should judge it first.

The cell has 15 clusters of each arm in a fold. Section 2 asks there for a variance factor of about `1 / (1 - 1/15)`, or 3.5% of width. I set 3% without working that out. The question is then whether today's interval is too narrow there, and 1,000 fits do not settle it. So 8,000 more were drawn on new seeds ([missed-limit.txt](missed-limit.txt), [ratio.py](probes/ratio.py)):

| draws | mean variance over simulated, today | new | covers, today | new | width new over today |
| --- | --- | --- | --- | --- | --- |
| final test, 1,000 | .941 (error .046) | 1.000 (.048) | .937 (.008) | .944 (.007) | 1.0309 (.0003) |
| added after the miss, 8,000 | .937 (error .014) | .996 (.015) | .9435 (.0026) | .9506 (.0024) | 1.0312 (.0001) |

Today's variance is 6% too small there, by more than four errors, and the new one agrees with the simulation. The added width is what the cell needs, so the change does not hurt it. The added draws miss the limit by the same amount.

The row ends with no change if the review finds that going on after the miss is not justified, if Eric chooses so, or if a review finds a class of fits that are sound today and lose their interval or gain more width than section 2 asks for.

**The question of the scope about `supported` rows.** One row covers a fold-targeted arm estimate: T04 (`_support_families/_tmle.py`), the difference of two arms, yes/no outcome, `cv_evaluation=True`, any number of folds. The scope's 14 fits did not show it; the ones it keeps a script for use the stacked report. It is not urgent. With a yes/no outcome and thin folds, an arm often has one outcome value in a fold, and another check then marks the fit experimental. The supported fits of the final test cover .953 (100 rows, 5 folds), .934 (200, 10), .946 (400, 20) and .943 (1,000, 2). Their variance is .85 to 1.03 times the simulated one, so the second is a little short.

**Why not another form.** Trial draws compared four. X397's rule reads a lost share on a scale that is itself lost, so it was not tried. Reading the residuals of one pooled update (`F` in `pieces.py`) is as good at two rows or more of an arm in a fold, needs a second solve, and falls short when folds miss an arm (.919 at 40 rows, 20 folds). The factor on the residual part only (`D`) covers .880 there. Withholding alone would take away the intervals of the whole table above, most of which can be repaired.

## 3. Code

All in cleverly-tmle, anchors at `ef521ad4`.

- `inference/influence.py:2011` `arm_leverage`: a `folds` argument and the mass of the averaged rows; it returns `kappa`, `rho` and the residual count beside the shipped pieces. `ArmLeverage` (2081) gets `kept`, `spread` and `residual_count`, with defaults that give the shipped factor bit for bit.
- `ArmLeverage.factor`: `(1 + (1 + b) B) spread / kept` when `kept` is set. The hold at a count of 2 stays for fits without fold updates.
- `LeverageCorrection` (2169): `base_ratio`, which is `V0` over the raw variance, and the fold codes. `multiplier` is the larger of today's and `base_ratio` times the share-weighted factor. `df` takes `residual_count`.
- `estimators/_arm_leverage.py`: `arm_counts` (354), `_piece` (523) and `regime_counts` (749) pass the folds only when the fit targets by fold. `_record` (993) and `_clustered_record` (963) fill `base_ratio` from the curve. `with_arm_leverage` (1058) stamps the new status when `residual_count` is under 5. ATT and ATC blocks pass no folds.
- `estimators/tmle.py`: `_arm_draw_counts` (5818), `_regime_draw_counts` (5841), and the replay in `estimators/base.py:1720`.
- `inference/influence.py:4444` `_merged_arm` and the contrast at 4577: keep the new fields when both inputs name the same arm of one fit.
- `_inference_status.py`: a constant for the 5, and a status `thin_fold_update_plugin` that shows no interval, with the text of section 1.

## 4. Tests

- **T1, exact expectation.** Fixed design, linear update, the expectation of the residual part as a matrix trace. It equals `kappa` times the full variance for equal and unequal weights, missing outcomes, an empty fold, a weight-0 fold and clusters. Mutations that must fail: the leverage over all folds; `rho` set to 1.
- **T2, replacement.** For a stacked fit the between-fold part of the curve is removed: exact on the design of T1. Mutation: `V0` from the curve centred once.
- **T3.** Log risk ratio, odds ratio, attributable fraction, three arms and a known regime equal the formula by hand.
- **T4.** `contrast()` of the two means gives the stored difference; the diagonal of the covariance is each stored variance.
- **T5, numbers.** Six fixed seeds of `pieces.py`, two of them clustered: the variance of the library equals the probe's `G`.
- **T6, unchanged.** Pooled fits, ATT, ATC, working models and learned rules give the same bits as `ef521ad4`; jackknife variances keep their value; an unconverged fit keeps its status.
- **T7, withheld.** One row of each arm in every fold: the new status, estimate unchanged. Beside it a fit just above 5 that keeps its interval.

## 5. Study

`fold-targeted-thin-folds`: the 12 repair cells above through the public interface, 14 estimands, 4,000 fits each, new seeds.

- **Gate.** The 99% lower end of coverage, over the shown intervals, is at least .925, and the mean variance is .85 to 1.35 times the simulated one. A cell with true coverage .941, the lowest measured, passes the first with probability .965. All 14 together pass with probability .93, computed at the measured coverages and as if independent. Withheld shares are reported, not gated.
- **Control.** The shipped factor on the same draws must fall below .925 in the three fold-evaluated cells where it covers .70, .84 and .88.
- **Comparator.** None is needed. The study measures an interval against a known truth.
- **Red cell.** The interval of that kind of fit is withheld, or the row returns to the plan. No threshold moves.
- **Cost.** About 2 CPU-hours.

The registered `fold-targeted-cvtmle` study has two folds and 500 rows or more, so its widths move by under 1%. It is not run again and gets a row in `recorded-before.md`.

## 6. Plots and assessment

No estimator, engine, target or option is added. The new status joins the status table and the sweep's list of withheld statuses. Plots of a withheld estimate follow the rule of the other withheld statuses. `sensitivity/omitted_variable.py:4026` and `sensitivity/marginal.py:1826` read the stored multiplier and need no change; T4 covers one of each.

## 7. Docs

`inference.md`, "Arm leverage correction" (the rule, its approximations, the status table); `cv-tmle.md` (the row of `targeting_scheme="fold"`: thin folds, and pooled targeting as the default choice); the `n_folds` limit in the text of row T04; the study's page; `recorded-before.md`. No roadmap entry exists.

## 8. Order of work

1. The independent review of this plan, which first judges the missed limit. 2. `influence.py` with T1 to T3. 3. The routes with T4 to T7. 4. Independent review of the finished change. 5. The study, docs and the PR. X397's documentation work touches `cv-tmle.md` and the status texts too; whichever lands second merges main.

## 9. Open questions

1. **Go on after the missed limit?** Recommended: yes, for the reason in section 2a. The independent reviewer judges it first, and Eric can overrule.
2. **Withhold under 5 degrees of freedom, or show?** Recommended: withhold. In the final test the intervals under 5 covered no worse than the others, so showing them can be defended on those laws. With so few residuals I would not rely on it for laws nobody has drawn.
