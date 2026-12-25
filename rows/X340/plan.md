# X340 plan: withhold an interval by what the bound leaves out of it, not by the rows it clips

Rev 4, 2026-12-25

Code is cited at cleverly-tmle `36e56a91` (main, after PR 1316). `estimator` is `src/cleverly/longitudinal/estimator.py`, `sequential`, `sdr`, `msm`, `hazard`, `hazard_backward`, `separable` and `blip` are its neighbours. `results` and `influence` are the modules of those names in `src/cleverly/inference/`.

**In short.** Today an `LTMLE` or `SDR` estimate loses its interval when the cumulative bound clips more than 5% of a visit's scored rows. This row replaces that count with a ratio $R$ that the fit can compute: its standard error, over the error that the same residuals give at the unclipped weights. An estimate with $R<.95$ is withheld. The estimate, its curve and every interval that is still shown keep their values. A contrast that a user derives from the estimates reads its own ratio too. X338 reads the same ratio for coefficients.

## 0. What was checked, and sources

Numbers, laws and scripts are in [results.md](evidence/results.md).

| # | finding | section there |
| --- | --- | --- |
| 1 | The finding is real, and worse than reported. With 1.8% clipped and a wrong outcome model, a plan mean covers .39 at 16,000 rows (.94 with no clipping), and the 5% line shows every such interval | 2 |
| 2 | The share of rows fails in both directions: .1% clipped covers .78, and 61% clipped covers .95 | 2 |
| 3 | Over 71 estimates of 30 configurations, intervals with $R \ge .95$ cover .949, and the unclipped fit covers .950 on the same draws. The intervals that the 5% line shows cover .909 (.948) | 1 |
| 4 | Where the 5% line withholds although $R \ge .95$, 788 intervals cover .951 (.956) | 1 |
| 5 | Under `g_bounds="auto"` the ratio withholds at most .03 of the fits that today's rule shows | 3 |
| 6 | For a working-model coefficient $R$ needs no count of rows read and no loading, and it separates the cases that X338 needed two shares for | 4 |
| 7 | Where a clipped cell holds under about ten followers, $R$ can read near 1 and the interval misses. The unclipped fit misses on the same draws | 5 |
| 8 | Two levels can both have $R\ge.95$ while their contrast does not, when a covariate drives both. There a derived contrast that only inherits statuses covers .82 (.955 unclipped) | 5 |
| 9 | Near the cut, where the estimated ratio picks among draws, 1,128 shown intervals cover .942 and the unclipped fit covers .948 on the same draws | 5 |

Sources: Tango (1998), Statistics in Medicine 17:891-908, gives the paired interval of the study; the implementer checks the formula against the paper before use. The status, the omitted term and the second trigger are the library's own (`docs/technical-reference/longitudinal-tmle.md`, "Finite-sample choices"; study `cumulative-bound-rate`). No paper was read for this plan. The ratio is a diagnostic derived below from the library's own curve, and the plan claims no published result for it.

## 1. Scope

**Ships.** The first trigger (T1) of `truncated_cumulative_plugin` becomes $R<.95$, for every plan mean, risk and incidence, and every contrast, of `LTMLE`, `SDR`, `RieszLTMLE` and `SurvivalDRTMLE(guard=())`, with separable effects and learned rules. It also holds for what a user derives from these estimates: `result.contrast()`, `ratio()` and restricted means. It holds on both survival models, with or without folds, fold-average plans, repeats, clusters and weights, under `variance="policy_weighted"`, and in the truncation replay. `bound_ratio` on each of these estimates holds its own $R$. An estimate can also be withheld with its own $R\ge.95$: a contrast or a derived estimate when a level that it reads is withheld, and any estimate by T2. A new warning names each estimate that the ratio withholds, with its $R$, or with the level that caused it.

**Unchanged.** Estimates, curves and standard errors. The second trigger (T2, `"auto"` only). The `PositivityWarning` at 5% of rows, which speaks of the mechanism. Estimators whose mode is `"off"`. The `experimental` label of a raised fixed bound.

**Out of scope.** Coefficients of `msm=` and `BlipProjection`: X338 applies the ratio to them (section 8). An interval that stays valid when the bound binds: F33.

## 2. Theory

For a plan at a bound $b$, let $g_t$ be the fitted cumulative probability, $g_{b,t}=\max(g_t,b)$, and $e_t=Q^*_{t+1}-Q^*_t$ the residual at visit $t$. The curve that ships is $D_b=\sum_t I_t\,e_t/g_{b,t}+Q^*_1-\psi$. The **omitted curve** is what the bound removes from it, on the clipped rows alone:

$$O=\sum_t I_t\,e_t\left(\frac1{g_t}-\frac1{g_{b,t}}\right).$$

$D_b+O$ is the curve at the raw weights with the same residuals. Two facts make it the right yardstick.

- **Its mean is the omitted term.** When $g$ is right, $E[O]=E\sum_t\frac{I_{t-1}}{g_{t-1}}(1-g_t/g_{b,t})\,E[e_t\mid H_t, \text{followed}]$, and the last factor is $Q_0-Q^*$. So $\bar O$ estimates minus the term $(1-g/g_b)(Q^*-Q_0)$ of the status text, that is, minus the bias that the clipping leaves. The targeted score is solved at the bound, so $\hat\psi_b+\bar O$ is exactly the one-step estimate at the raw weights with the same residuals. A shown interval is therefore centred within .329 of its standard error of that estimate, with a standard error of at least .95 of its own. This is the main argument for the rule: a shown interval can miss much more often only where the unclipped fit misses too.
- **Its variance is the missing variance.** In a cell with probability $g$ and a correct cell mean as the outcome model, the estimate spreads by $\sigma^2/g$ per row of the cell, and $D_b$ reports $\sigma^2 g/g_b^2$. On the followers $D_b+O$ gives $\sigma^2/g$. A parametric outcome model borrows from other rows, so there $D_b+O$ is too wide and the rule errs toward withholding.

**The ratio.** For an estimate with the curve $D_b$ and the omitted curve $O$, both linear in the estimate's gradient over plans,

$$R=\frac{\widehat{SE}(D_b)}{\sqrt{\widehat{SE}(D_b+O)^2+\bar O^{\,2}}},$$

with $\widehat{SE}$ the square root of `influence_variance`, over cluster sums when the fit has clusters. $R=1$ when no scored row is clipped. A clipped follower whose raw probability is 0 and whose residual is not 0 gives $R=0$ for the estimates that read that row, and for no others.

**Derived estimates.** The omitted curve combines by the gradient, as the influence curve does. So a contrast, a ratio or a transformed estimate has its own $R$, and a change of scale does not move it.

**Tuned caps.** On a plan with a cap tuned to the population, the curve also holds `tuning_term`, whose derivative reads the clever covariate of the visit before. The omitted curve holds that term at the bound. A tuner at the first visit is not affected. The docs state this limit.

**The cut is .95.** If the shortfall is all variance, an interval with ratio $R$ covers $2\Phi(1.96R)-1$. At $R=.95$ that is .9374. If it is all bias, the same $R$ means a bias of .329 standard errors, which also covers .937. The library already requires .935 of the default bound (`cumulative-bound-rate`, absolute line), and .95 is the smallest two-decimal cut that meets it (.94 gives .9346). It was derived from that line, and the pilots agree with it. It does not move after the study's pilot.

**The linear-remainder check.** The omitted term is linear in the error of the outcome regressions and does not vanish where the bound binds. So no valid interval is claimed for a binding bound. Today's rule tolerates the term on up to 5% of the rows and does not measure it. The new rule estimates the term and tolerates it up to about a third of a standard error. That is a stricter condition on the quantity that matters. The estimate needs a consistent mechanism. With the mechanism and the outcome model both wrong, no reading helps, and the unclipped fit is biased too.

**What the ratio cannot see.** It reads followers. If a clipped cell holds almost none, $O$ is near 0 although the cell matters (finding 7). The unclipped fit fails on those draws as well. T2 covers part of that under `"auto"`. The docs state it, and the study reports one such cell.

### Rejected alternatives

- **A lower share, such as 1%.** A cell with .1% clipped misses, and one with 4.5% covers.
- **The ratio beside the 5% line.** It would keep withholding intervals that cover (finding 4), and X338 would need its counts of read rows, its loadings and its two shares for nothing.
- **A cut at .91**, which asks for .925. Fits whose true ratio is a little under the cut then show their luckiest draws: on `law5` at the bound .01, the .19 that it shows cover .79. The user's remedy, a lower bound, costs one refit, so the stricter cut is the better one.
- **Let a derived contrast inherit the statuses of its levels only**, as today. Finding 8.
- **Report the wider interval** from $D_b+O$. The point estimate keeps the bias $\bar O$, and with flexible learners no theory covers the pair. F33 holds it.
- **Refit at a tiny bound and compare.** It doubles the cost, and the difference of the two estimates has the noise of the raw weights that $O$ already has.
- **Average the missing variance over rows at risk** in place of followers. It would see empty cells, but it needs a model of the outcome variance and loses the bias part.

## 2a. The four questions of the early challenge

The row is outside the trial. The questions are answered because they are cheap.

1. **Can it work at all?** Yes: finding 3, and neither these runs nor the review's own search found a configuration where many intervals with $R\ge.95$ miss while the unclipped fit covers.
2. **Which routes reach the code?** The table of section 3.
3. **Which input would break it?** Few followers in the clipped cells (law D at 16,000 rows): the .21 of fits that it shows cover .65, and so does the unclipped fit on those draws. No fit works there. A law at the cut: finding 9, and the pool of the review, where cells that show .10 to .35 of their fits cover .944 (.946 unclipped, 425 fits). Pruned trees with five folds: noisy raw weights withhold every fit. Boosted trees with five folds were run on one law only (results, section 6a): under `"auto"` the two rules withhold the same share, .05 of 40 contrasts. A nearly right parametric model: an estimate that covers .955 is withheld in .56 of the draws (law G, a0 1.0, `always`), and a lower bound gives it an interval.
4. **What ends the row?** A "rule keeps" gate fails, or the census finds a gated cell of a registered study that the ratio withholds and the 5% line shows. The plan then reopens. If no cut separates, the row ends as a documented limit with these numbers.

## 3. Code

| where | change |
| --- | --- |
| `sequential`, `RegimenFit` (`:1186`) | a field `omitted_curve_scaled`, `(n,)`, or `None` when no scored row is clipped. `None` never means "not filed": when the mode is not `"off"`, a scored row is clipped and the field is `None`, `_estimates` raises an `AssertionError` that names the engine. It carries the factors of `influence_curve_scaled`: the weights, and on a fold-average plan $n w/(V W_k)$ |
| `sequential`, a new `omitted_curve(steps, unbounded, bounded, factor)` | $\sum_t$ `factor * clever * (bounded/unbounded - 1) * (pseudo_outcome - targeted)` on the clipped followers. Called by `_finish_regimen_fit` (`:5271`), `_finish_fold_average` (`:5420`), `sdr._finish` (`:869`), `sdr._fold_average_sdr` and `msm._cell_fit` (`:1301`). `clever` holds a policy's numerator, so the same line serves policies. A raw 0 with a nonzero residual gives `inf`. Learned rules (`learned.py:1065`) and `RieszLTMLE` end in `_finish_regimen_fit` and inherit it |
| `hazard`, `HazardInputs` (`:647`) | a field `excess` with the shape of `inverse`, `None` when no scored row is clipped. The score terms are linear in `inverse`, so the omitted curve is `_score_terms` at the inputs with `inverse` replaced by `excess`, times the weights |
| the `excess` of each builder | held design (`:2049`) and path slots (`:2088`): $1/g-1/g_b$. A policy's own walk (`:2307`): the numerator times that. The backward panels (`hazard_backward:715`): the excess clever weight on sub-node 0, and that weight times `rho` on the later ones. On the policy walk and the backward panels it is 0 wherever the numerator is 0, because `q_observed()` is all ones there. **Raw zeros.** `excess` has no regimen axis, and `_score_block` sums before it multiplies by `q`. An infinite entry there would reach every regimen, also from a row past its event. So `excess` is 0 where the raw probability is 0, and `_score_terms` runs a second time, only if there is such an entry, at an array that is 0 elsewhere and on those entries holds the builder's own numerator, or 1 on a held design, times `rho` on the later sub-nodes. A term of that pass above $10^{-12}$ in absolute value marks a row, regimen and horizon that read a raw 0 with a residual, and the omitted curve is `inf` there and nowhere else. The array and the residuals are of order 1, and rounding leaves about $10^{-17}$ where a cause has an empty cell. Separable fits check their two factor terms one by one, not their sum |
| `hazard`, `_Report` (`:4799`) | a third array, the omitted curves. They are computed beside each call of `influence` that fills a report: once for `one_step` (`:4770`), and once **per horizon** for the default `per_horizon` algorithm (`:4790`), which deletes each horizon's state. `_cell_fits` (`:4919`), `target_hazard_msm` (`:5177`), and `_assemble` and `_regimen_fits` of `hazard_backward` file them |
| trimmed hazard fits (`HazardInputs.weight`) | a trim that moves a ratio already withholds (`trimmed_ratio_plugin`), so no ratio decides there. The omitted curve comes from the trimmed weight at the raw mechanism, so that the assertion holds |
| `separable:1511` | the same in its own classes: `SeparableInputs` gets `excess`, $1/g-1/g_b$ at each level, and the omitted curves are its `_terms` at that array, for every target |
| `influence`, `ParameterEstimate` (`:2241`) | a field `omitted_curve`, on the scale of `influence_curve`, `None` when nothing was clipped, and a stored field `bound_ratio: float` or `None`. It is set where the status is decided, with the cluster codes, which the estimate does not hold. It is `None` where the rule does not run (another estimator, a mode of `"off"`, a coefficient until X338) and 1 where it runs and nothing is clipped. A repeated fit takes the omitted curve of the draw or draws that supply its influence curve (`median_estimates`, `:5339`), and the **smallest** `bound_ratio` over the draws, because the worst draw decides the status. The docstring says that this is the estimate's own $R$, and that a level or T2 can withhold it too |
| `results:952` `smooth_contrast` | combines the inputs' omitted curves with the slopes and the outer factor, as it does the score offset, sets `bound_ratio` from the result and applies the cut. This happens **before** `_derived_support` and `_decided`, which read the status. `ratio_contrast` (`:1897`) does the same in the same order. `linear_functional` (`:2403`) goes through `smooth_contrast`, and `transform_estimate` (`:1256`) scales the curve and copies the ratio. On a repeated fit each draw is judged and the status passes to the median, as now. No other estimator files the field, so their contrasts do not change |
| `estimator:5898` `_cumulative_truncation` | returns the second flag only (a scored row under .01) |
| `influence`, a new function `omitted_ratio(curve, omitted, cluster)` | $R$. `_truncation_status` and `smooth_contrast` call it. It returns 1 when `omitted` is `None` and 0 when it is not finite. The cut is `BOUND_RATIO_CUT = 0.95`, beside it. `_TRUNCATION_WARN_FRACTION` stays for the warning of `estimator:11440` |
| `estimator:5932` `_truncation_status` | takes the omitted curve of the estimate in place of the first flags |
| `estimator:6145`, `:6377` and the two status calls of each | a mean passes its fit's omitted curve, a contrast the difference of the two. A contrast still takes the status of a withheld level, because its bounded interval is built from the intervals of its levels (`with_components`) |
| `estimator:11440` `_warn_on_truncation` | the sentence that the estimates take the status goes |
| `estimator`, a new warning after `_estimates` in the fit | one `PositivityWarning` that lists each estimate withheld by the ratio, with $R$, or with the level that is withheld when its own $R$ is .95 or more, and says to lower `g_bounds`. It fires under 5% clipped too, where today nothing is said. A replay does not warn, as today |
| `_inference_status.py:1400`, `:1424`, `:2196`, `:2329` and `_support_rows.py:10571` | the reason, the comments and the `cumulative-bound-rate` note say the new rule, and the reason names `bound_ratio` and the two other ways to the status. The note's study predates the rule |
| `estimator:12256` | the `g_bounds` docstring |

The ratio reads the first-order curve, not the reported SE, for the reason T2 does: an enlarged SE (policy-weighted, node supplement, leverage) is not evidence that the bound left nothing out.

**Routes.**

| route | why it could differ | test |
| --- | --- | --- |
| `LTMLE` in sample, five folds, `SDR` | the out-of-fold mechanism; `SDR` has no fluctuation | 1, 2 |
| fold-average plan | its own row factor | 2 |
| hazard: held design, path slots, a policy, the backward pass, competing causes; per horizon and one-step | four builders of `inverse`, and a state for each horizon | 3 |
| separable effects | its own inputs, walk and records | 3 |
| learned rules, `RieszLTMLE` | they share `_finish_regimen_fit` | 2 |
| tuned caps | the tuning term is held at the bound | 2 |
| `ratio_trim=` | the raw mechanism is the trimmed one, so only `g_bounds` counts | 3 |
| stochastic and modified policies | the numerator | 2 |
| several horizons | each has its own steps | 2 |
| weights, clusters | the factor, and cluster sums | 4 |
| repeats | the status that comes first over the draws | 5 |
| jackknife, replicate weights | they drop a refit whose estimate has the status (`cluster_jackknife.py`, `replicate.py`). An estimate near the cut can lose its refit variance, as one near 5% does today | 5 |
| truncation curve, `refit`, bootstrap | the curve is rebuilt at each bound; the mode is as today | 6 |
| `policy_weighted` | a second body of the same code | 2 |
| `msm=` cells | the field is filed; no coefficient reads it before X338 | 7 |
| `result.contrast()`, `ratio()`, restricted means, transforms | they combine curves outside `estimator` | 11 |
| joint tests, bands, exports | they read the status, unchanged | 1 |

## 4. Tests

In `tests/unit/test_longitudinal_bounds.py`. Each control patches the named piece and must fail.

1. A law with .1% clipped and a ratio near .65 is withheld, for `LTMLE` in sample, with folds, and `SDR`. One with 60% clipped and a ratio near .98 is shown. Control: the 5% count. These replace the two frames of `TestClippedShare`.
2. **The omitted curve is the difference of two curves.** `influence_curve_scaled + omitted_curve_scaled` equals the curve rebuilt by hand from the retained steps at the raw weights, for each iterated-mean and `SDR` route of the table, with a weighted fit, a policy node, a learned rule and `RieszLTMLE`. With a tuned cap at the second visit it equals the curve with the tuning term held at the bound. Controls: drop the weights, the numerator, the fold factor, or one visit.
3. The same on each hazard route and on a separable fit, against a direct sum over nodes written in the test: `targeting="iterative"` with two horizons, one-step, a policy, and the backward pass with two treatment nodes. Controls: the bounded `inverse` in place of the excess, the last state for every horizon, the numerator dropped, `rho` dropped.
   **Cells of a working model.** The cells of an `msm=` fit that clips file the curve of the hand sum, on an iterated-mean and on a hazard fit. The mode is `"off"` there, so the assertion does not guard them. Control: `_cell_fit` or `_cell_fits` without the field.
   **Filed everywhere.** For every engine whose mode is not `"off"`, a fit that clips files the field: the test lists each `RegimenFit(` constructor in `src/` with the fit that reaches it, or the reason that none does, and fails on a new one. Control: the separable builder without the field raises the assertion.
4. **Bias part.** A wrong outcome model where $\widehat{SE}(D_b+O)$ alone gives $R\ge.95$ and the bias term takes it under. Control: drop $\bar O$. **Variance part:** a right model where $\bar O$ is near 0. Control: drop the variance of $O$. **Clusters:** a frame where row sums and cluster sums fall on two sides of the cut. `bound_ratio` of the estimate is the one from cluster sums. Control: row sums.
5. Repeats: one draw under the cut withholds, and `bound_ratio` of the median is that draw's. Control: the ratio of the median curve. On an `msm=` fit that clips, a coefficient has `bound_ratio` `None`. A jackknife fit at a clipping bound keeps the status.
6. A replay at the fitted bound equals the fit, and the curve moves the status with the bound. `save()` and `load()` keep it.
7. With no scored row clipped, every status, estimate and interval equals that of main, bit for bit, on one fit of each engine.
8. A raw probability of 0 on a clipped follower gives $R=0$ and no warning from numpy. On a row that does not follow `always` it leaves the ratio of `always` as it was, on a hazard fit and on an iterated-mean fit. The same for a raw 0 at node 3 on a row that follows and whose event was at node 1: no regimen reads it, and every ratio is finite and as it was. The off-plan case runs on the held design, a policy walk and the backward pass, the last with a stratum that is never treated. A cause with an empty cell keeps its ratio on the fit where another cause reads the raw 0. Controls: `inf` left in `excess`, the numerator dropped from the second pass, a tolerance of 0. A residual of 0 there gives no contribution.
9. The contrast: withheld by its own ratio when both levels are shown, and withheld when a level is. T2 is unchanged: on the frames of `TestSparseAdmittedWeights` (`test_longitudinal_bounds.py:585-660`) the statuses under the new rule are computed first, and a frame whose status rested on the 5% line gets a bound that keeps T2 the only trigger.
10. The warning names the estimate and $R$, fires at 2% clipped, and does not fire when nothing is withheld. `summary()` prints $R$ beside the status. For a contrast with $R\ge.95$ whose level is withheld, both name the level. Also, and the line of `assess()` says that it grades support.
11. **Derived estimates.** On the law of `shared.py`, where a covariate drives both levels, a draw with both levels at $R\ge.95$ and the difference under it: `ate_regimen`, `result.contrast()` and `ratio()` are all withheld, and the first two have the same $R$, support record and `reference_df`. `ratio()` agrees in the same way with `result.contrast(..., scale="ratio")`. Control: the status decided after `_derived_support`. A restricted mean and a transformed contrast read the combined curve. Control: the derived omitted curve dropped. A contrast of a `TMLE` fit is unchanged.

**Tests that pin the old rule.** Each gets the status that the new rule gives, checked against its $R$, and none loses its control.

| test | what it reads now | change |
| --- | --- | --- |
| `test_longitudinal_repeats.py:1605` | the deleted sentence, and a status from one draw above 5% | the new warning; a frame with one draw under the cut |
| `test_survival_guard_support.py:242`, `:420`, `:540` | a clipping bound withholds every estimate | assert $R<.95$ first; a stronger bound where it is not |
| `test_riesz_longitudinal.py:178` | a clustered panel that clips 9.7% | its ratios are .992 and .994, so it is shown under the new rule. A stronger bound with $R<.95$, asserted first, so that the withheld branch still runs |
| `test_longitudinal_repeats.py:119`, `test_one_repeat_is_bit_for_bit_today[survival]` | a golden record | a follower with a raw 0 gives $R=0$, so `always` at t=3 leaves the simultaneous band and the critical value moves from 2.6617 to 2.6351. The record is regenerated, warning texts included, and the diff may hold only those changes |
| `test_longitudinal_bounds.py`, `TestWorkingModel` | an `msm=` fit that clips warns and withholds nothing | stays, X338 replaces it |
| `canonical_parametric_gformula.py`, `parametric_gformula_properties.py:710-729` | count withheld `LTMLE` replicates | the census reads this study by name |

The second review ran about 2,300 unit tests with the ratio in place of the 5% line, but without the new warning and with separable, backward and trimmed fits on the old rule. So the list can grow. The whole fast suite runs in CI on the finished change, new warning included, before the implementation review starts.

## 5. Study `cumulative-bound-omission`

A new registered Python study, **gated**, declared after a pilot and its design review.

**The claim it gates.** Where the ratio is under .95, the shown interval would miss because of the clipping, and it is withheld. Where the ratio is .95 or more, the interval is shown and covers as the unclipped fit does. The 5% line fails both. And where the ratio sits on the cut, so that its noise picks which draws are shown, the shown ones still cover, by themselves and as the unclipped fit does.

**Laws.** *Law D* (`cellp.py`): a binary covariate S with P(S=1)=p, both visits treated with probability g when S=1 and .6 when S=0, a binary covariate at visit 2, a binary outcome. *Law F* (`exactp.py`): W on -1, 0 and 1. On both, every nuisance is a cell mean, so each model is right. *Law G* (`probe.py`): normal covariates and GLM learners, with `q` times a squared covariate that the outcome model leaves out. The truth is a finite sum on D and F and an integral on G. The pilot adds *law K*, a two-visit survival version of D, for the hazard route.

Every configuration is fitted twice on the same draws, at its bound and at $10^{-6}$, with the same seeds. The second fit is its reference. Both read `plugin_interval`.

| cell | fit | estimate | probe: coverage, unclipped, withheld |
| --- | --- | --- | --- |
| C1, C2, C3 | law D, p .05, g .1, bound .05, 64,000 rows: `LTMLE` in sample, five folds, `SDR` | `always` | .783, .933, 1.00; .817, .933, 1.00; .825, .938, 1.00 |
| C4 | law F, bound .25, 4,000 rows | contrast | .833, .953, 1.00 |
| C5 | law G, q .5, a0 .4, slope .8, bound .04, 16,000 rows: bias | `never` | .388, .938, 1.00 |
| C6 | law K, hazard fit | `always` | to be piloted |
| K1 | law D, p .2, g .7, bound .37, 12,000 rows: the 5% line withholds | `always` | at 4,000 rows .947, .950, .09 (by the 5% line .95) |
| K2 | law F, bound .08, 4,000 rows | contrast | .955, .960, 0 |
| K3 | law K at a bound just above its largest cell | `always` | to be piloted |
| E1 | law F, bound .12, 4,000 rows: on the cut, right models | `never` | .940, .950, .59 |
| E2 | law G, a0 0, slope .3, q .3, bound .10, 8,000 rows: on the cut, wrong model | `always` | .933, .947, .46 |
| A1 | `law5_nv` of `cumulative-bound-rate`, `"auto"`, 8,000 and 32,000 rows | both of its estimates | at 32,000 rows .600, .800, 1.00 |
| D1 | the law of `shared.py`, bound .04, 16,000 rows | `result.contrast()` of the two levels | on the draws where both levels pass .818, .955 |

| gate | on | statement |
| --- | --- | --- |
| reference | C, K, E | the unclipped fit covers at least .925 by its lower 99% limit |
| control | C | the clipped fit covers under .90 by its upper 99% limit, and at least .03 less than its reference by the paired 99% limit |
| rule withholds | C | the share withheld is at least .99 |
| the old line fails | C1, C2, C3, C5; K1 | the 5% line shows at least .99 of C; it withholds at least .90 of K1 |
| rule keeps | K | the share shown is at least .95 |
| shown intervals | K | they cover at least .925 by the lower 99% limit, and at most .015 less than the reference on the same draws by the paired 99% limit |
| **selection** | E | between .15 and .85 of the draws are shown, the shown intervals cover at least .925 by the lower 99% limit, and at most .015 less than the unclipped fit on the same draws by the paired 99% limit |
| rule withholds, `"auto"` | A1 | the share withheld is at least .90, the floor of `cumulative-bound-rate`, and so is the share with $R<.95$, because the second trigger alone withholds nearly every draw |
| derived | D1 | on the draws where both levels have $R\ge.95$, the clipped interval covers under .90 by its upper 99% limit, and the derived contrast is withheld in at least .99 |

A 99% limit of a coverage is an end of the two-sided exact interval. A paired limit is an end of Tango's score interval.

**Reported, not gated.** On E, the unclipped fit on the shown draws against the same fit on all draws, which shows whether $R$ picks draws on which both miss. Law F at .15, whose ratio lies under the cut; law D at 16,000 rows, with few followers, beside the unclipped fit on the shown draws; law G with q 0; `law5` under `auto` and .01.

**Reading a red cell, declared now.** *Reference:* the law is thin; it gets more rows, and the pilot, review and declaration repeat with new seeds. *Control:* the cell cannot test the rule; back to the design review. *Rule withholds*, *rule keeps* or *shown intervals:* the rule is wrong, the change does not ship and the plan reopens. *Selection:* a share outside its range means that the pilot misplaced the cell, and the cell goes back to the design review; a lost coverage, absolute or paired, means that the ratio picks bad draws, and the plan reopens. *Derived:* the derived route is wrong and the change does not ship. *Old line fails:* the cell does not show the difference, and its claim is dropped from the page. No gate moves after the pilot.

**Sizing.** 6,000 draws a cell, and 15,000 for E1 and E2. A true coverage of .945 clears .925 with probability above .999, .94 with .98, .935 with .66. The probes put the references of C1 to C3 at .933 to .938 on 60 to 120 draws, so the pilot of 2,000 draws decides their rows. A reference under .943 there gets more rows. The controls pass with near certainty at .86 or less.

E1 shows about 6,150 of 15,000 draws and E2 about 8,100. The absolute line on the shown draws then passes with these probabilities (exact binomial):

| true coverage of the shown intervals | E1 | E2 |
| --- | --- | --- |
| .938 | .92 | .98 |
| .940 | .98 | above .99 |
| .942 | above .99 | above .99 |

The paired gate passes a true loss of .005 with .013 discordant pairs with .99 at 4,100 pairs, by Tango's limit, so both cells clear it. In 1,128 shown probe draws near the cut 11 intervals were lost and 5 gained, a loss of .005. E2's shown intervals covered .926 in 81 probe fits, too few to place it. The pilot of E1 and E2 therefore takes 4,000 draws each. A cell is declared only if the unclipped fit covers at least .94 on all draws of the pilot, which concerns the law and not the rule. If it does not, the law gets more rows and a new pilot with new seeds, and every pilot is reported. The pilot's coverage of the shown intervals never moves a cell: a value under .925 in any pilot is reported and reopens the plan. The design test computes the joint pass probability, which must reach .90.

**Cost.** Law D at 64,000 rows takes about 3 CPU-seconds a pair in sample and more with folds, the others about .5 to 2. With the pilot about 85 CPU-hours, placed by `guide/studies.md`.

**Comparator.** None. No package ships such a rule.

**Registered studies.** *Unaffected* where no scored row clips, by test 7. The implementer first runs a census: 20 draws of each cell of every study that fits `LTMLE`, `SDR` or `SurvivalDRTMLE(guard=())` or `RieszLTMLE` (`grep -l` for them under `tests/studies`), the parametric g-formula study included, listing the cells with a clipped scored row and the status under both rules. A gated cell that reads a shown interval and loses it comes back to this plan. `cumulative-bound-rate` stands: its gates on estimates, SE ratios and bias read numbers that do not move. Its gates on the status measured the 5% line, which no longer ships. The floor is measured again by A1. The `trigger` gates (every withheld status is explained by T1 or T2) are not repeated: on `law5` at the bound .01 the ratio withholds .26 to .30 of the draws at 5% clipped or less, which that module would call unexplained. Its page says all this in a **Recorded before** note, with a row in `recorded-before.md`. Its module keeps its own copy of the 5% line (`TAU_CLIP`).

**Support rows.** None is added and no label moves: a status withholds beside any label.

**Nuisances.** The rule reads no learner class or setting. The study's cell means and GLMs are study learners.

## 6. Plots and assessment

No estimator, engine, target, option or status is added, so no kind joins `KINDS` or the plot matrix. Every operation reads the status as it does today, and only which estimates carry it changes. So each line is *unchanged*, with one test on a fit that the ratio withholds at 2% clipped, to show that the operation takes the status without a 5% share behind it.

| operation | answer |
| --- | --- |
| forest, effect and curve plots | unchanged: the point with no interval |
| overlap, weight, nuisance, influence and diagnostic plots | unchanged: they read the mechanism or the plug-in SE |
| `result.contrast()`, `ratio()`, restricted means | supported: each reads its own ratio. Test 11 |
| `summary()`, `to_frame()`, `assess()` | `summary()` prints the ratio beside a withheld estimate's status (test 10). `to_frame()` is unchanged. `assess()` still grades the mechanism at 5% of rows, and its line says that this is about support, while the status is about the interval |
| `refute()`, simulation-based validation, simulated confounding | unchanged: a withheld estimate gets the point readings only |
| truncation curve | supported: the status moves with the bound by the new rule. Test 6 |
| E-values, omitted-variable bounds | unchanged: refused for these estimators |

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md:158-172`: the rule, the ratio, its derivation, the cut, and the limits of section 2 ("what the ratio cannot see", and the parametric model).
- `docs/technical-reference/inference.md:1511`: the row of the status.
- `docs/user-guide/longitudinal-estimators.md`: a withheld estimate can have few clipped rows; lower the bound.
- `docs/technical-reference/method-evidence/cumulative-bound-rate.md`: the note. A new evidence page, the validation grid and the index.
- `docs/technical-reference/riesz-tmle.md:422`.
- `docs/roadmap.md`, F33: its last row names the condition of the status.
- Release notes. `python -m tests.docs_impact` lists the rest. `blip-projections.md` and the `msm=` sentence change in X338.

## 8. Order of work, and X338

1. Wait for cleverly-tmle PR 1318 (X54), which edits `estimator.py`, `msm.py` and `hazard.py`. PRs 1320 (X140, `hazard.py`) and 1321 (X326, `estimator.py`) touch other functions of the same files. They need no wait, only a merge of main.
2. The census, before any library code.
3. Code and tests 1 to 11, the fast suite green in CI, the implementation review, then one independent review of the finished change.
4. Pilot, design review, declaration, run, registration, docs review, PR.

**X338 comes after this row.** The first trigger of its rule becomes: a coefficient is withheld when its own $R$ is under .95. By linearity its omitted curve is $M^{-1}\sum_c h_c\varphi_c O_c$ over the cells' `omitted_curve_scaled`. That replaces the clipped shares and the larger of the two. The second trigger still asks whether a row *that the coefficient reads* admits a probability under .01, so X338 keeps its exact-zero test of the loading for that flag. For a blip, $O$ is the curve at the raw retention and the raw cell probabilities minus the shown one, which covers its sources 2 and 3 and leaves no question about $\kappa$. A coefficient that equals a contrast has the contrast's own ratio. The two statuses can differ in one case: a contrast also takes the status of a withheld level. X338's plan needs a revision and a repeat review for this. Its laws and its study cells still serve.

## 9. Open questions

None needs an answer before the code. One choice is worth stating: replacing the 5% line shows some intervals that are withheld today. Recommended: accept it, because they cover as the unclipped fit does (finding 4) and K1 gates it.
