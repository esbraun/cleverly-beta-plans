# X338 plan: a working-model or blip coefficient takes the truncation status of the rows it reads

Rev 4, 2026-12-25

> **Superseded in part by row X340. Do not implement this revision.** X340 decided that the first trigger of the status is no longer the clipped share of rows. A coefficient is withheld when its own ratio $R$ is under .95. See [progress.md](progress.md), "Decision from X340". This plan needs a revision and a repeat review first.

Code is cited at cleverly-tmle `482e8188`, the head of PR 1316 (X319), which this row builds on. `estimator` is `src/cleverly/longitudinal/estimator.py`, `msm` is `src/cleverly/longitudinal/msm.py`, `blip` is `src/cleverly/longitudinal/blip.py`.

**In short.** A plan mean withholds its interval when the cumulative bound clips more than 5% of a visit's scored rows. A coefficient of a working model never reads that rule, and its interval then covers about .80. This row gives each coefficient the same rule, read over the plans and rows that the coefficient uses and no others. The estimate does not change. No new interval is proposed.

## 0. What was checked, and sources

Numbers, laws and scripts are in [results.md](evidence/results.md).

| # | finding | section there |
| --- | --- | --- |
| 1 | The finding is real, on independent rows and at 40 clusters: coverage .76 to .83, SE/SD .62 to .66. The bias is near 0 with right outcome models, so the SE is what fails | 1 |
| 2 | The contrast of the same two plans, fitted without `msm=` on the same data, withholds its interval in every fit checked | 1 |
| 3 | `LTMLE` in sample and with five folds, and `SDR`, miss alike (.78 to .80). With no clipping they cover .97 | 2 |
| 4 | The default bound reaches the gap when a plan is rare: .83 | 2 |
| 5 | `BlipProjection` misses too: .83 against .95 | 4 |
| 6 | A coefficient that reads no clipped plan keeps its coverage (.95 to .98) beside one that covers .55 | 5 |
| 7 | How much a coefficient reads a clipped plan does not tell which intervals miss | 5 |
| 8 | A share taken over a whole plan is wrong for a stratum term: it keeps an interval that covers .73, and in another law it withholds one that covers .94. So the share counts the rows that the coefficient reads | 7 |
| 9 | Where the loading varies smoothly, the plain share keeps intervals that cover .77 and the loading-weighted share keeps intervals that cover .61. The larger of the two withholds both | 7 |
| 10 | A blip coefficient also divides by the retention before its visit. With 16% of that clipped, it covers .82 while the visit's own cells show no clipping | 8 |
| 11 | The gap needs no wrong outcome model: with cell means for every nuisance, a clipped coefficient covers .84, and .94 with no clipping | 7 |
| 12 | The 5% line itself is too loose for some laws, for plan means as much as for coefficients: with 4% clipped, a contrast of means that the rule keeps covers .76 at 16,000 rows. That is row X340, not this row | 9 |
| 13 | No replayed fit of `hazard-msm`, `blip-projection` or `projection-thin-cells` meets the rule | 6 |

Sources: Tango (1998), Statistics in Medicine 17:891-908, gives the paired interval of the study; the implementer checks the formula against the paper before use. The withheld status and its reason are the library's own ([longitudinal-tmle.md, "Finite-sample choices"](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/longitudinal-tmle.md)), measured by the registered study `cumulative-bound-rate`. The curve of a coefficient is Petersen et al. (2014), Appendix B, Corollary 1, as `msm:1117-1134` cites it. No paper was read for this plan, and it claims no result beyond those pages.

## 1. Scope

**Ships.** The status `truncated_cumulative_plugin` on each coefficient of `LTMLE(msm=)`, `SDR(msm=)` and `BlipProjection` that reads rows meeting the rule. It applies on every outcome type, on both survival models, with or without folds, repeats, clusters and weights, and in the truncation replay.

**Unchanged.** The estimates, the curves, the rule and its two constants for plan means, `IPSI` (its mode is `"off"`), `SurvivalCTMLE`, `SurvivalDRTMLE` with its drift correction, and point-treatment `TMLE(msm=)`.

**Out of scope.** The 5% constant, which plan means share: X340 holds it, and a coefficient follows whatever that row changes. An interval that stays valid when the bound binds. F33 in the roadmap holds it, and the status already names F33.

**Point-treatment fits.** `TMLE` withholds nothing for clipping, on a mean or on a coefficient, and marks a fixed bound above the studied one `experimental`. So a point coefficient has the treatment its mean has. Whether that is enough for both was not measured here.

## 2. Theory

A coefficient solves $\sum_c E[h_c \varphi_c \{\bar Q^c_1 - m(\varphi_c^\top\beta)\}] = 0$ over the cells $c$ (a plan, at a horizon on a curve). Its curve is $M^{-1}\sum_c h_c\varphi_c$ times each cell's bracket (`msm:1107-1150`), so it is a weighted sum of cell curves with the row weights

$$\ell_{jc,i} = \left[M^{-1} h_{c,i}\varphi_{c,i}\right]_j .$$

With a bound $b$ on the cumulative probability $g$, cell $c$ leaves out the term $(1 - g/g_b)(Q^* - Q_0)$ on its clipped rows, as the status text says. The coefficient leaves out the same terms, each multiplied by $\ell_{jc,i}$. Two facts follow.

- A row whose weight on cell $c$ is 0 adds nothing to the coefficient's omitted term. So a coefficient inherits the term only of the rows that it reads. The pooled fluctuation moves every cell's $Q^*$ together, but the term of a row that is read vanishes with its own $1 - g/g_b$, whatever moved its $Q^*$.
- A coefficient that is the contrast of two plans has the weights 1 and -1, so it leaves out exactly what the contrast leaves out.

**The linear-remainder check.** The term is linear in the error of the outcome regressions, and it does not vanish where the bound binds. So no interval ships there, and the coefficient takes the withholding status. Where nothing is clipped, nothing changes.

### The rule

Row $i$ of cell $c$ is *read* by coefficient $j$ when $|\ell_{jc,i}|$ exceeds $10^{-9}$ times the largest over all rows and cells. That is a test for an exact zero with room for rounding, not a materiality cut. The loading holds the working model's own weight $h$ and not the sampling weights, because the rule for means counts rows unweighted too.

The **clipped share** of coefficient $j$ at a scored visit of cell $c$ is the larger of two shares, over the scored rows that it reads:

$$\frac{\#\{i : \text{clipped}\}}{\#\{i\}} \quad\text{and}\quad \frac{\sum_i \ell_{jc,i}^2\,1\{\text{clipped}\}}{\sum_i \ell_{jc,i}^2}.$$

The coefficient then goes through `_truncation_status` (`estimator:5913`) with its own flags and its own first-order curve:

- **T1**, under any bound: a clipped share is above 5%;
- **T2**, under `g_bounds="auto"` only: a scored row that it reads admits a cumulative probability below .01, and the relative SD of the variance of the coefficient's curve is above .125.

For a contrast of two plans both shares equal the share of the plan mean, so the coefficient and the contrast agree. For a stratum term both equal the share that a fit of the stratum alone would read. They differ only where the loading varies within a plan, and there each one alone misses a case that the other catches (finding 9). The square is the natural weight, because the variance that the omitted term should add is a sum of $\ell^2$ times a per-row variance.

T2 reads the first-order curve, not X319's corrected one, because the constant was studied on first-order curves.

**The blip.** A coefficient at visit $t$ reads three sources, and any of them can meet the rule:

1. the cell of its level and the cell of the reference, at the visits $t$ and later, with the loading $G^{-1}\varphi_i w_i$, $G$ the feature Gram matrix that the coefficient inverts;
2. the retention $\hat{\bar\pi}_s$, $s<t$, on the rows followed to $t$, whose residuals it divides, with the same loading;
3. the retention at each $s<t$ on the rows that the stage before the visit scores there. The features are not known yet for a row lost before $t$, so this share is unweighted and every coefficient of the visit reads it.

The loading leaves out $\kappa$, the inverse retention, although the visit's curve carries it. $\kappa$ is an inverse probability like $1/g$: it is part of what the bound clips, and not of what the coefficient asks for. With $\kappa$ in it the squared share falls from .134 to .008 on a law where the interval covers .88 ([results](evidence/results.md), section 8), because a row with a small $g$ there has a large retention.

The **inner coefficients** of the visit's fit, which `node_fit(t)` shows, are the same numbers as the blip's in all but the averaging over lost rows. They take sources 1 and 2 with the same loading, without $\kappa$. Without that, the fit would show an interval that covers .91 for a number that the blip withholds, in .55 of the draws of the law above. They do not take source 3, because they average over the rows followed to $t$ only.

Source 3 can withhold a sound stratum coefficient when only the other stratum's retention clips. That errs on the safe side, and the docs say it.

### Rejected alternatives

- **Flag every coefficient when any plan of the model clips.** It would withhold a coefficient that covers .95 beside a clipped plan that it does not use (finding 6).
- **Take a plan's share over all its scored rows.** It is diluted by the rows that a stratum term does not use (finding 8).
- **Weigh one plan's clipped share against another's by how much the coefficient reads each.** The coverage does not follow that weight. With the plan's weight at .047 of the largest, one law covers .917. At .058 another covers .953. Two weighted shares were tried, and both kept intervals that cover .88. So any read plan counts, and the loading weighs rows only within a plan. The cost falls on log and logit models, where a coefficient usually reads every plan a little: one with a weight of .036 covers .955 and is withheld. The user can take the rare plan out of the model or lower the bound.
- **Repair the interval.** The full-refit bootstrap prices the variance at a fixed bound but centres on the truncated parameter, and there is no theory for flexible learners. The library decided this for means (the status record's bootstrap note).
- **An `experimental` label in place of withholding.** It shows an interval that covers .80, and gives a coefficient and the contrast that it equals different answers.

## 2a. The four questions of the early challenge

The row is outside the trial, whose fifth row is X337. The questions are answered because they are cheap.

1. **Can it work at all?** Yes. The rule was applied to the public fits (results, section 5). On the law where the default bound covers .829 it withholds every such coefficient and none of the two that cover .95 and .98. At the edge of the 5% rule the intervals that it keeps cover .942.
2. **Which routes reach the code?** Section 3 lists them, each with its test.
3. **Which input would break it?** (a) A plan that is read a little and is very rare: this ended the weighted rule. (b) Clipping under 5% on several plans at once: at the bound .12 three plans clip 2% to 7%, and the coefficients cover .93 to .94. Nearly all those fits are withheld, through the one plan above 5%. A law with every plan just under 5% was not found, and the study's reported cell at the bound .095 looks for it. (c) A smooth modifier with little clipping: at 2% clipped the slope term covers .83 and the plain contrast of means .90, and on another law with 4% clipped the contrast covers .76. The rule keeps both, as it keeps the mean today. That is X340. (d) A small sample under `"auto"`, where neither trigger fires: that is the few-row problem of X319.
4. **What ends the row?** A "rule keeps" gate of the study fails, so that good coefficients are withheld. Or a gated cell of a registered study turns out to be withheld (section 5), which the census did not find.

## 3. Code

| where | change |
| --- | --- |
| `msm`, a new method on `MSMRegimenFit` | `loadings()`: the $(n, \text{cells}, p)$ array $\ell$ from `projection.jacobian` and `model.weighted_design`, with entries under the tolerance set to 0. A cell is read when any of its entries is nonzero. It replaces `_plans_read` of X54's S-l3 branch (`src/cleverly/longitudinal/_estimand_kinds.py`), which assumes equal weights and the identity link. `FloorScope.read_model` then calls it |
| `estimator`, beside `_cumulative_truncation` | that function takes an optional `(n,)` loading and returns the two flags over the rows with a nonzero loading, with the larger share. With no loading it is today's function, bit for bit |
| `estimator:6873` `_msm_estimates` | a `truncation` argument, default `"off"`. Each coefficient's status is `_truncation_status(...)` of its floor status, before `make_estimate`, the deciding-units correction and the cluster restamp. `design_status` stays `None` on it, because that field is documented as the status before the deciding-units rule only (`influence.py:2416`). The floor statuses from before this step are kept per term in a new field of `MSMRegimenFit`, `floor_status`. The S-l3 branch reads a clipped coefficient as "outside the measured magnitudes": that code goes, because the status now says it at every count |
| `estimator:11141` `_truncation_mode` | drop the `self.msm is not None` branch and its docstring paragraph. The truncation warning then says that the estimates take the status |
| `estimator:10576` and `estimator:14909` | the fit and the replay pass `truncation`, the replay through `_replay_truncation_mode` (`estimator:14741`) as for means |
| `estimator:11421` `_warn_on_truncation` | the text says "The estimates that read these regimens take ...", which stays true for coefficients |
| `blip:651` `_read_node`, `blip:476` `_NodePieces` | the two flags of each coefficient over the three sources of section 2. A coefficient with the truncation status keeps the corrected curve of X319 for its plug-in standard error, as it had before. The clip flags come from the visit's working-model fit and from `PrefixRetention.factors` and `.cumulative` (`_prefix.py:235`). The loading is built here from `gram`, `phi` and `weight`, and not by `loadings()` of the visit's fit, whose weight is `weight * kappa` |
| `blip`, `_fit_node` | passes the inner fit `kappa` and the retention's flags of source 2 through private attributes. `loadings()` divides `kappa` out, and `_msm_estimates` adds the flags. Both are absent on a fit that no blip runs. The replay (`estimator:14909`) passes them too: without them the bound curve of `node_fit(t)` is refused with `fitted_bound_mismatch`. Test 13 runs that curve |
| `blip:1764` `_estimates` | `_truncation_status` for each coefficient, with its own first-order curve |
| `blip`, a new `_truncation_mode` | `"auto"` when the projection's own `g_bounds` is a string, else `"fixed"`. In `refit` at an explicit pair, `"auto"` when that pair is the fitted one and the fit was `"auto"`, as `_replay_truncation_mode` does. So a replay at the fitted bound equals the fit |
| `blip:2319` `_node_status` | when the visit's fit carries the truncation status, read `floor_status` of its working-model fits in its place. The visit's few-cluster status then survives, and one clipped visit does not withhold the coefficients of the others |
| `blip`, the fit | the truncation warning names the retention and the visit when source 2 or 3 clips. Today it is silent |

**Routes.** Each gets the test of section 4 that the last column names.

| route | why it could differ | test |
| --- | --- | --- |
| in sample, five folds | `_max_truncated` reads the out-of-fold mechanism | 1 |
| `SDR(msm=)` | `project_sdr_cells` (`msm:1344`) builds its own `MSMRegimenFit` | 1 |
| hazard survival, competing causes | one walk targets all causes, and `scored_nodes` differs | 5 |
| repeats | the median takes the status that comes first over the draws (`estimator:8641`) | 6 |
| clusters, at 39 and 40 | the floor status and the truncation status meet: the withholding one comes first | 7 |
| projection weights, log and logit links | the loading is not the design | 3 |
| cluster jackknife, replicate weights | both keep a parameter status, and both drop a refit whose estimate carries this one (`refit_withheld`, `cluster_jackknife.py:648`, `replicate.py:963`). So a coefficient near the 5% line can lose its refit variance, as a mean does today | 8 |
| `result.contrast()`, joint tests, bands, exports, forest plots | they read `supplies_inference` of each estimate | 9 |
| truncation curve, `refit`, bootstrap | the mode comes from the template and the resolved pair | 10 |
| `BlipProjection`, with and without censoring before the visit | the pre-visit stage builds another curve and divides by the retention | 4, 13 |
| competing events before the visit | the retention's factors include the competing factor | 13 |
| stratum terms and plan by modifier interactions | the loading is 0, or varies, within a plan | 12 |

## 4. Tests

In `tests/unit/test_longitudinal_bounds.py` and `tests/unit/test_blip_projection_*.py`. Each negative control patches the named piece and must fail.

1. A clipped fit withholds the coefficient, for `LTMLE` in sample, with folds, and `SDR`. This replaces `TestWorkingModel` (`test_longitudinal_bounds.py:551`), which pins today's gap. Control: a mode that is `"off"` with `msm=`.
2. **Equality with the contrast.** With one dummy per plan, the coefficient and `ate_regimen[...]` take the same status, at bounds on both sides of 5%.
3. **Only what is read.** With one clipped plan, the dummies of the other plans keep their intervals. Control: flags of all plans. With three plans scored -1, 0 and 1 the slope has the loading 0 on the middle plan, which shares the fluctuation: when only that plan clips, the slope is shown and equals its fit at $10^{-6}$ to .02 standard errors, also with a wrong outcome model. With the logit link and a covariate the same coefficient reads the clipped plan and is withheld. Control: loadings from the unweighted linear design.
4. Blip: at two visits where only the second clips, the first visit's coefficients keep their intervals. Control: `_node_status` unchanged. At 5 clusters the first visit's coefficients also keep the few-cluster status. Control: `_node_status` that drops the truncation status and reads `design_status`.
5. A hazard fit with two causes and a clipped plan.
6. Repeats: one draw above 5% withholds the reported coefficient.
7. 39 and 40 clusters, and no clusters: withheld at each, and the reason is the bound.
8. The jackknife and a replicate design keep the status. A coefficient that is shown on the full sample and withheld in one refit behaves as a plan mean does in the same fit.
9. A contrast of a withheld and a shown coefficient is withheld, also when the shown one is replaced by one that too few units decide. Control: the truncation status dropped from the first coefficient. A contrast of two dummies whose shared reference plan clips is withheld although it does not read that plan; the test pins this as the documented limit. The band leaves the withheld coefficient out, as it does for means. `summary()`, `to_frame()` and the forest plot run on a mixed fit.
10. The truncation curve equals the fit at the fitted bound and moves the status with the bound. `save()` and `load()` keep it.
11. T2 for a coefficient: the outlier frame that the mean's T2 test uses, with a control that drops T2.
12. **Only the rows that are read.** With the terms `S0, S1, always:S0, always:S1` and clipping in one stratum, `always:S1` is withheld and `always:S0` is shown, at a whole-plan share under 5%. Control: the share over the whole plan. With a linear modifier and with a soft stratum, one frame each where exactly one of the two shares is above 5%. Controls: drop either share.
13. Blip with censoring before the visit where only the retention clips: withheld, and the warning names the retention. Control: sources 2 and 3 dropped, each on a frame that only it catches. A frame of `kap.py` where the squared share is above 5% without $\kappa$ and under it with $\kappa$. Control: the loading of the visit's fit. On the same frame, and on one where source 2 clips, the inner coefficient is withheld too. Control: no `kappa` and no flags passed. One frame with a competing event. A replay of an `"auto"` fit at its fitted bound equals the fit under T2.
14. The assessment lines of section 6, on a withheld coefficient beside a shown one: `refute()`, simulated confounding, the refusals and the simulation report.
15. A term with rounding noise of $10^{-12}$ in a loading is not read, and one of $10^{-6}$ is.

## 5. Study `msm-cumulative-bound`

A new registered Python study, **gated**. Declared after a pilot and its design review.

**The claim it gates.** Where the bound clips the rows that a coefficient reads, today's interval misses because of the clipping, and the rule withholds it. Where it does not, the rule keeps the interval, which is then the interval of the unclipped fit up to rounding and fold noise. The controls use raised fixed bounds, .08 to .35. At the default bound no miss is gated: the 5% branch is the same code, law G's reported cell shows it, and test 11 holds the second trigger. The evidence page says so. The study does not gate how good the 5% line is: plan means share it, and X340 holds it.

**Law F** (`exact.py`, `four.py`). A stratum S with P(S=1) = .2, W uniform on -1, 0 and 1, a binary covariate at the second visit, a binary outcome, treatment log-odds `a0 + shift S + .6 W + .6 L`. Models: with a0 = -.15, shift .8 and 12,000 rows, two plans with the terms `S0, S1, always:S0, always:S1`; with a0 = .4, no shift and 6,000 rows, four plans with one dummy each and **no** intercept, so that no dummy reads a reference plan; and four plans with a dose.

**Law H** (`blip_exact.py`). W uniform on -1, 0 and 1, a fair coin at visit 1, stay log-odds `c0 + W`, a binary covariate, treatment at visit 2 with log-odds `a2 + .8 W` or a fair coin, 6,000 rows. The outcome's log-odds hold `.6 A2 W`. The coefficients are those of visit 2 on 1 and W, with the weight 1. The truth projects the effect given the history, over the law of the histories with censoring prevented and visit 1 as observed: (.0975, .1095), a finite sum.

On both laws every variable is discrete and every nuisance is a cell mean, so each model is correct. Empty history cells are counted and reported. **Law G** is that of `plans.py`, with a normal covariate and GLM learners that only approximate the outcome regressions. It reports and does not gate.

Every configuration is fitted twice on the same draws, with the same split and learner seeds, at its bound and at $10^{-6}$. The second fit is its reference. Both read `plugin_interval`, which a withheld coefficient still has, on the same corrected curve. A 99% limit of a coverage is an end of the two-sided exact interval. A paired 99% limit is an end of the two-sided score interval for a difference of paired proportions (Tango 1998), which holds with no discordant draw.

| cell | fit | terms | pilot: coverage clipped, unclipped, share withheld |
| --- | --- | --- | --- |
| C1, C2, C3 | law F, two plans, bound .08: `LTMLE` in sample, five folds, `SDR` | `always:S1` | in sample .840, .940 (at 8,000 rows), 1.000; folds .850, .970, 1.000; `SDR` .830, .960, 1.000 |
| C4 | law F, dummies, bound .12 | `never` | .860, .965, 1.000 |
| C5 | law F, dose, bound .12 | the dose | .840, .940, 1.000 |
| C6 | law H, a2 = -1, c0 = 1.5, bound .35: only the visit's own cells clip | W | .770, .910, 1.000 |
| C7 | law H, a fair coin, c0 = -1, bound .35: the retention clips | W | .680, .950, 1.000 |
| S1, S2, S3 | the fits of C1 to C3 | `always:S0` | in sample .943, .955 (at 8,000 rows), .003; folds and `SDR` .950, .950, 0 |
| S4 | the fit of C4 | `second`, `always`. `first` clips near 5%: it is reported, not gated, with X340 as owner (withheld .450, coverage .950) | .980 and .940, the same, 0 |
| N1, N2 | law F's two-plan model, and law H with a2 = -.5 and c0 = 1.5, default bound | all | law H: .945 and .955, the same, 0 |

| gate | on | statement |
| --- | --- | --- |
| reference | C, S, N | the unclipped fit covers at least .925 by its lower 99% limit |
| control | C | the clipped fit covers under .90 by its upper 99% limit, and at least .03 less than its reference by the paired 99% limit |
| rule withholds | C | the share withheld is at least .99 |
| rule keeps | S, N | the share shown is at least .99 |
| identity check | S, N | the coverage of the clipped fit, over all draws, is at most .015 under its reference by the paired 99% limit |

Reported and not gated, with X340 as owner of what they show: law F's stratum setting with four plans at the bound .095, where about 5% of a plan clips (the dose covers .907 where it is shown, the contrast of means .904, and .945 with no clipping); and law G at the bounds of the results, sections 1, 2 and 4, with the default bound and a rare plan (.829). The default bound has no gated control, because on law F it clips only histories that are nearly empty, and there the interval misses without clipping too (.830 at a0 = -2.5). Test 11 holds the `"auto"` branch.

The pilot, at 2,000 draws a cell, checks the references. A cell whose reference covers under .94 there gets more rows before the declaration. C6 is the likely one. No gate moves after the pilot.

**Reading a red cell, declared now.**

- **Reference:** the law is thin without clipping, and the cell says nothing about the rule. Its law gets more rows, and the pilot, its review and the declaration repeat before a new run with new seeds.
- **Control:** the cell cannot test the rule. The design goes back to its review.
- **Rule withholds:** the rule or its code is wrong. The change does not ship.
- **Rule keeps:** the rule withholds sound coefficients. The plan reopens (section 2a, question 4).
- **Identity check:** the two fits are the same up to rounding and fold noise on these terms (no discordant draw in 80), so this cell guards the code and is no evidence for section 2. That evidence is test 3's shared fluctuation. A red cell is a code defect.

**Sizing.** 6,000 draws a cell. A reference whose truth is .94 clears .925 with probability .98, and one at .935 with .66, so the pilot must show .94 or better. The controls pass with near certainty at .86 or less. The design test computes the joint pass probability from the pilot's values, which must reach .90. If it does not, the draws or the rows rise.

**Cost.** About 1 CPU-second a fit on law F in sample, and about the same for a blip fit on law H; folds and `SDR` cost more. Nine configurations, each fitted twice at 6,000 draws, is 30 to 45 CPU-hours with the pilot. It runs in a cloud session with checkpoints.

**Comparator.** None. R `ltmle` ships no such rule.

**Registered studies.** None is expected to rerun. The census found no fit of `hazard-msm`, `blip-projection` or `projection-thin-cells` that meets the whole-plan rule of rev 1. The rule now also counts rows and, for the blip, the retention, so the census of those three repeats. Before the first code change the implementer runs it with the final rule, at 20 draws a cell, on them and on every other study with a longitudinal `msm=` (`grep -rl "msm=" tests/studies`): `longitudinal_msm`, `crossfit_longitudinal_msm`, `longitudinal_sdr` and `few-cluster-longitudinal-msm`, whose clipped fits already leave their floors. A gated cell with a withheld fit comes back to this plan.

**Support rows.** No row or label is added. The rows of working models and blips (G19, G20, G24.msm, G44.law_m, G60, G62.msm and the blip rows) keep their keys, because a status withholds beside any label.

## 6. Plots and assessment

No estimator, engine, target or option is added, so no kind joins `KINDS` or the plot matrix. A withheld coefficient already exists there (`few_deciding_units_plugin` of X319). The answers below hold for a working-model coefficient and a blip coefficient that take the status, unless the line names one.

| operation | answer |
| --- | --- |
| forest plot and effect plots | supported: the point with no interval, as for a withheld mean (`plotting/_core.py:1835`). Test 9 |
| projection curve plot | supported: no band when the model's status withholds (`plotting/_curves.py:2557`). Test 9 |
| overlap, weight and nuisance plots | unchanged: they read the mechanism, not the status |
| influence and diagnostic plots | supported: the plug-in standard error, named as a diagnostic (`plotting/_diagnostics.py:1128`, `:1307`). Test 9 |
| `summary()`, `to_frame()`, `assess()` | supported: they print the status and its record's note. Test 9 |
| `refute()` | a blip coefficient is refused today, with a pointer to `node_fit(t).refute(...)`, and that does not change. The inner coefficients of `node_fit(t)` take sources 1 and 2 (section 2) and read as below, so they are withheld with the blip, except where source 3 alone withholds it, or at the 5% line itself, where the two Gram matrices differ by sampling noise. A working-model coefficient is supported where it is today: the bias reading stays, the SE-ratio and coverage readings go (`refute.py:4793`), and the spread is called a plug-in (`:4987`). A negative control on a refit that withholds has no Wald test and says so (`:7691`). Test 14, and `_refute_summary.py:352` in it |
| truncation curve | supported: point estimates with no interval at any bound. The blip's curve has an `inference_status` column (`blip.py`, `truncation_curve`), and only that column changes. The bound curve of `LTMLE` has no such column and does not change; `estimator:15427` is the ratio-trim curve. Test 10 reads the status from the replayed estimates |
| simulation-based validation | supported: `simulation.py:561` marks a cell whose status withholds as diagnostic. Unchanged code. Test 14 calls it once |
| simulated confounding | supported where it runs today: on a working-model coefficient of a panel with no time-varying covariate (`sc2.py`). It reads point estimates, and a plug-in spread is a diagnostic, as for a withheld mean. With time-varying covariates the panel refuses it, unchanged. For a blip coefficient the refusal is the blip's own, unchanged. Test 14 runs it on a withheld mean and a withheld coefficient, and requires the same columns and no interval in both |
| E-values and omitted-variable bounds | refused, unchanged: no longitudinal sensitivity derivation is registered, and the blip has its own text. The refusal does not read the status. Test 14 checks that a withheld and a shown coefficient get the same one |

The implementer confirms each line on a real fit before writing its test, and a line that is wrong comes back to this section.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md:168`: a fit with `msm=` now reads the status, and which plans count.
- `docs/technical-reference/blip-projections.md:398-404`: the paragraph that says a coefficient does not read it.
- `docs/technical-reference/inference.md:1424`: the row of the status.
- `docs/technical-reference/msm-projections.md`: the reference page of working models. The rule, the rows that count, and two limits: a contrast of two withheld coefficients is withheld even where it does not read the clipped plan (fit without `msm=`, or choose another reference plan), and a coefficient under the 5% line follows the plan means' rule and its limits (X340).
- `docs/user-guide/longitudinal-estimators.md:601`: the coefficient case, and what to do about a withheld coefficient: lower the bound, or take the rare plan out of the model.
- The status record's `plain_reason` and `reason` (`src/cleverly/_inference_status.py:1434`) say "a regimen's scored rows". They add "that the estimate reads".
- An evidence page for the study, and the release notes. `python -m tests.docs_impact` lists the rest.
- The roadmap: the X54 section names this gap if S-l3's page does. F33 is unchanged.

## 8. Order of work

1. Wait for PR 1316 (X319) and for X54's S-l3 PR: both edit `_msm_estimates`, and S-l3 holds the code that this row replaces.
2. Repeat the first table of the results on main, then the census.
3. Code and tests 1 to 15.
4. Implementation review, then one independent review of the finished change.
5. Pilot, design review, declaration, run, registration, docs review, PR.

X330 splits the support registry and may land first. This row adds no support row, so it conflicts only in the study's registration.

## 9. Open questions

None needs an answer before the code. One choice is worth stating: log and logit models lose more intervals than they must, because their coefficients read every plan a little. Recommended: accept it. The tried ways to spare them kept intervals that cover .88.
