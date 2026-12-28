# X338 plan: withhold a working-model or blip coefficient by its own ratio of standard errors

Rev 8, 2026-12-25

Code is cited at cleverly-tmle `36e56a91` (main, after PR 1316). `estimator` is `src/cleverly/longitudinal/estimator.py`, and `msm`, `blip`, `_prefix`, `hazard` and `_estimand_kinds` are its neighbours. `influence` and `results` are in `src/cleverly/inference/`. This row builds on the code of X340, in main since cleverly-tmle PR 1329 (`0bee25ff`; [record](../../archive/closed/2026-12-28-X340.md)): `omitted_ratio`, `BOUND_RATIO_CUT`, the function `omitted_curve`, and the fields `omitted_curve_scaled`, `omitted_curve` and `bound_ratio` are defined there.

**In short.** X340 withholds a plan mean when its standard error is under .95 of the error at the unclipped weights. A coefficient of a working model reads no such rule, and its interval covers about .80 when the bound clips. This row gives each coefficient of `msm=` and of `BlipProjection` its own ratio and the same cut. The estimates and the shown intervals keep their values. No new interval is proposed.

## 0. What was checked, and sources

Numbers, laws and scripts are in [results.md](evidence/results.md).

| # | finding | section there |
| --- | --- | --- |
| 1 | The finding is real, on independent rows and at 40 clusters: coverage .76 to .83, SE/SD .62 to .66. The bias is near 0 with right outcome models | 1 |
| 2 | `LTMLE` in sample and with five folds, `SDR` and `BlipProjection` miss alike. With no clipping they cover .95 to .97 | 2, 4 |
| 3 | The default bound reaches the gap when a plan is rare: .83 | 2 |
| 4 | A coefficient that reads no clipped plan keeps its coverage beside one that covers .55 | 5 |
| 5 | A coefficient's curve is the sum of its cells' curves, each times the coefficient's loading, to rounding, for `LTMLE`, `SDR` and one-step hazard fits, with weights, folds and a logit link. So its omitted curve is the same sum | 11 |
| 6 | The ratio $R$ withholds every draw of the cells that miss (558 draws of 8 cells), and no draw of a stratum term whose rows do not clip | 11 |
| 7 | A blip also divides by the retention before its visit. When only that clips, $R$ from the cells alone reads 1.00 and the interval covers .75. With the retention in it $R$ is .49 | 11 |
| 8 | With a wrong outcome model, clipping .06 of the retention biases a blip coefficient by 3 standard deviations: it covers .19 (.97 unclipped). $R$ is .26, and withholds every draw | 11 |
| 9 | On the same law the coefficient that `node_fit(t)` shows for that number covers .56 of the blip's truth. So the retention must enter its ratio too | 11 |

Sources: Tango (1998), Statistics in Medicine 17:891-908, gives the paired interval of the study; the implementer checks the formula against the paper before use. The curve of a coefficient is Petersen et al. (2014), Appendix B, Corollary 1, as `msm:1118-1132` cites it. The status and the second trigger are the library's own ([longitudinal-tmle.md, "Finite-sample choices"](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/longitudinal-tmle.md)). No paper was read for this plan. The ratio is X340's diagnostic, derived there, and no published result is claimed for it.

## 1. Scope

**Ships.** The status `truncated_cumulative_plugin` on each coefficient of `LTMLE(msm=)`, `SDR(msm=)` and `BlipProjection` whose own $R$ is under .95, or that meets the second trigger. The fields `bound_ratio` and `omitted_curve` on each coefficient, so that `result.contrast()` of coefficients reads its own ratio through X340's `smooth_contrast`. It applies on every outcome type, on both survival models, with or without folds, repeats, clusters and weights, and in the truncation replay.

**Unchanged.** The estimates, curves and standard errors; plan means and their contrasts; the cut and the constants of the second trigger; `IPSI` (its mode is `"off"`), `SurvivalCTMLE`, `SurvivalDRTMLE` with its drift correction, and point-treatment `TMLE(msm=)`.

**Out of scope.** The cut, which X340 holds. An interval that stays valid when the bound binds: F33 in the roadmap, which the status names.

**Point-treatment fits.** `TMLE` withholds nothing for clipping, on a mean or on a coefficient, and marks a fixed bound above the studied one `experimental`. So a point coefficient has the treatment its mean has. Whether that is enough for both was not measured here.

## 2. Theory

A coefficient solves $\sum_c E[h_c \varphi_c \{\bar Q^c_1 - m(\varphi_c^\top\beta)\}] = 0$ over the cells $c$ (a plan, at a horizon on a curve). Its curve is $M^{-1}\sum_c h_c\varphi_c$ times each cell's bracket (`msm:1107-1150`), so it is a sum of cell curves with the row weights

$$\ell_{jc,i} = \left[M^{-1} h_{c,i}\varphi_{c,i}\right]_j .$$

**The omitted curve.** Let $O_c$ be the omitted curve of cell $c$ (X340, section 2): the same residuals, times the raw weight minus the bounded one, on the clipped rows. By linearity the coefficient's is

$$O_j=\sum_c \ell_{jc}\,O_c ,$$

on the outcome's own scale. $M$, $\beta$ and the residuals are held. So $\hat\beta_j+\bar O_j$ is the one-step estimate at the raw weights with the same residuals, and $D_j+O_j$ is its curve. X340's argument then holds for the coefficient as it stands, with

$$R_j=\frac{\widehat{SE}(D_j)}{\sqrt{\widehat{SE}(D_j+O_j)^2+\bar O_j^{\,2}}}.$$

$\widehat{SE}$ is the root of `influence_variance`, over cluster sums when the fit has clusters. $R=1$ when no row that the coefficient reads is clipped. $D_j$ is the **first-order** curve, not the leverage-corrected one of X319, because an enlarged error is no evidence that the bound left nothing out.

**What the coefficient reads.** A row with $|\ell_{jc,i}|$ under $10^{-9}$ times the coefficient's largest loading counts as a loading of 0. This is a test for an exact zero, with room for rounding. It serves two purposes only: a raw probability of 0, whose $O_c$ is infinite, does not reach a coefficient that does not read the row, and the second trigger counts only rows that are read.

**The rule.** A coefficient is withheld

- under any bound, when $R<.95$ (T1);
- under `g_bounds="auto"` only, when a scored row that it reads admits a cumulative probability below .01, and the relative SD of the variance of its first-order curve is above .125 (T2).

**A coefficient and the contrast that it equals** have the same $R$. The contrast can still be withheld alone, because it also takes the status of a withheld level (X340, section 3), and a coefficient has no levels. The docs say so.

### The blip

A coefficient at visit $t$ has the curve (`blip:651-777`)

$$D=G^{-1}w^{obs}\Big[D_{pre}(F_\beta)+\kappa\,w\varphi\,(D^a-D^r)\Big],\qquad D_{pre}(F_\beta)=\dots+\sum_{s<t}\frac{\bar C_s}{\hat{\bar\pi}_s}\,e_{s,\beta},$$

with $\kappa=1/\hat{\bar\pi}_{t-1}$, $D^a$ and $D^r$ the summed residual terms of the two cells, and $e_{s,\beta}$ the residual at visit $s$ of the stage before the visit, for the component $F_\beta=b-M\beta$. The bound enters at two places, the visit's own cells and the retention. Write $\pi_s$ for the raw cumulative retention, the running product of `PrefixRetention.factors`, and $\pi^b_s$ for the bounded one. The omitted curve is the curve at the raw weights minus the shown one:

$$O=G^{-1}w^{obs}\Big[\sum_{s<t}\bar C_s\Big(\frac1{\pi_s}-\frac1{\pi^b_s}\Big)e_{s,\beta}
+w\varphi\Big\{\frac{D^a-D^r+O^a-O^r}{\pi_{t-1}}-\frac{D^a-D^r}{\pi^b_{t-1}}\Big\}\Big].$$

$G$, $\beta$ and all residuals are held. At a visit with no stage before it, $\kappa=1$ and only $O^a-O^r$ is left. This one curve covers the visit's cells, the retention on the rows that stay, and the retention on the rows that leave before $t$. No share, count or loading decides T1.

T2 for a blip reads three sets of rows: the scored rows of the coefficient's two cells with a nonzero loading $G^{-1}\varphi w$; the retention below .01 on the rows followed to $t$ with that loading; and the retention below .01 on the rows that the stage before the visit scores. A row lost before $t$ has no features, so the third set counts for every coefficient of the visit. That can withhold a stratum coefficient whose own stratum is well followed, but only if a few rows also carry its own curve.

### The inner coefficients of `node_fit(t)`

The visit's fit shows coefficients that estimate the blip's numbers with the weight $w\kappa$ over the rows followed to $t$. When $\kappa$ is clipped, the projection has another weight, and the number that they estimate can move. On the law of finding 9 the interval covers .96 of that number and .56 of the blip's truth. The library already withholds a mean's interval that is right only for the truncated parameter, so an inner coefficient reads its own ratio with $\kappa$ in it.

$\kappa$ enters the inner curve twice: it multiplies each row, the projection residual included, and it is in the matrix $J=P_n\,w^{obs}\,w\kappa\sum_c\varphi_c\varphi_c^\top$ that the coefficient inverts. Both go to the raw weight. With $r=\pi^b_{t-1}/\pi_{t-1}$ on each row and $J_r=P_n\,w^{obs}\,r\,w\kappa\sum_c\varphi_c\varphi_c^\top$,

$$O^{in}=J_r^{-1}J\,r\,\big(D^{in}+\textstyle\sum_c\ell_c O_c\big)-D^{in}.$$

$\beta$ and the residuals are held, so $\hat\beta+\bar O^{in}$ is the one-step estimate of the projection under the raw weight. With $J$ in place of $J_r$, a factor common to every row would look like missing variance although it cancels.

So an inner coefficient can be shown beside a withheld blip, when the clipping does not change what the inner one estimates. With a constant retention that the bound clips on every row, the blip covers .75 to .80 and is withheld, and the inner coefficient covers .92 to .95 of the blip's truth with $R$ of .99. On C7 and C8 the inner coefficient of W is withheld in every draw. The docs state this. The blip has no such matrix: its $G$ estimates the same matrix at both bounds.

**The linear-remainder check.** The omitted term is linear in the error of the outcome regressions and does not vanish where the bound binds. So no valid interval is claimed there. The rule estimates the term and tolerates it up to about a third of a standard error, as X340 does. Where nothing is clipped, nothing changes.

**What the ratio cannot see.** It reads followers. A clipped cell with almost none leaves $O$ near 0, and the unclipped fit misses on the same draws (X340, finding 7). On law N of the results, 10 of 240 fits passed the cut and covered .70, and the unclipped fit covered .70 on them.

### Rejected alternatives

- **The 5% share of clipped rows**, over the plan, over the rows read, or weighted by the loading. Each kept intervals that miss (results, sections 5 and 7), and X340 dropped the count for means.
- **The ratio from the visit's cells alone** for a blip. Finding 7.
- **Leave the inner coefficients to their own cells.** Finding 9.
- **Hold $J$ in the inner omitted curve.** It withholds every draw of the constant-retention law, where the inner interval is sound.
- **Copy the blip's status to the inner fit.** It would withhold the sound inner intervals of a constant retention, and the replay of the visit's fit would lose the copy.
- **Flag every coefficient when any plan of the model clips.** It would withhold a sound coefficient beside a plan that it does not use.
- **Repair the interval, or show it as `experimental`.** No theory covers the first with flexible learners (F33). The second shows an interval that covers .80.

## 2a. The four questions of the early challenge

The row is outside the trial. The questions are answered because they are cheap.

1. **Can it work at all?** Yes: findings 6 to 8. On the cut, 369 shown intervals of four configurations cover .959 and the unclipped fit .965 on the same draws.
2. **Which routes reach the code?** Section 3 lists them, each with its test.
3. **Which input would break it?** (a) Few followers in the clipped cells: no fit works there. (b) The omitted curve can lower the variance, when raw and bounded weights offset each other. Then a bias a little above .329 standard errors can pass. In 2,980 blip readings (two coefficients a fit), the omitted curve never lowered the variance, and a rule that replaces $\widehat{SE}(D+O)$ by the larger of it and $\widehat{SE}(D)$ changed no status. (c) A small sample under `"auto"` where neither trigger fires: the few-row problem of X319. (d) A raw probability of 0: test 8.
4. **What ends the row?** A "rule keeps" gate fails, or a gated cell of a registered study is withheld (section 5).

## 3. Code

| where | change |
| --- | --- |
| `msm:533` `MSMRegimenFit` | a method `loadings()`: the $(n, \text{cells}, p)$ array $\ell$ from `projection.jacobian` and `model.weighted_design`, with entries under the tolerance set to 0. A method `omitted_curves(scaler)`: the $(n,p)$ array $\sum_c\ell_c\,O_c$, with $O_c$ the cell's `omitted_curve_scaled` through `scaler.unscale_influence`. A zero loading times an infinite $O_c$ is 0. It returns `None` when no cell files one. The cells' curves already hold the observation weights. A field `floor_status`: per term, the status before the truncation step |
| `influence:2241` `ParameterEstimate` | a field `first_order_curve`, `(n,)`, `None` when `influence_curve` is the first-order curve. A coefficient with the correction of X319 sets it. `smooth_contrast`, `ratio_contrast` and `transform_estimate` combine it as they combine `omitted_curve`, and pass the combination to `omitted_ratio`. `median_estimates` takes it from the draws that supply the influence curve. Without it a contrast of coefficients would read the enlarged error |
| `estimator:5898` `_cumulative_truncation` | takes an optional `(n,)` loading and reads the second flag over the rows with a nonzero one |
| `estimator:6892` `_msm_estimates` | arguments `truncation` (default `"off"`), `scaler` and `retention` (below). Each coefficient's status is `_truncation_status(...)` of its floor status, its first-order curve, its omitted curve and its own flags, before `make_estimate`, the deciding-units correction and the cluster restamp. It sets `bound_ratio`, `omitted_curve` and `first_order_curve`. It returns the working-model fits with `floor_status` filled, and the fit and the replay both store them, because `_fitted_replay_matches` (`estimator:15178`) compares every field. `design_status` stays `None`, because that field is the status before the deciding-units rule only (`influence:2473`) |
| `estimator:11160` `_truncation_mode` | drop the `self.msm is not None` branch and its docstring paragraph. X340's assertion then guards the cells of a working model too |
| `estimator:10595`, `:14986` | the fit and the replay pass the new arguments, the replay through `_replay_truncation_mode` (`:14818`) as for means |
| X340's new warning after the estimates | also lists coefficients. A blip switches it off on its inner fits, by a private attribute, and lists its own coefficients once. It says when the retention before the visit clips, which is silent today |
| X54's S-l3 code, when it is in main | `_msm_estimates` there takes a clipped coefficient off its measured floor. That step goes: the ratio decides at every number of clusters, and a coefficient with $R\ge.95$ keeps its floor, as a mean does. `FloorScope.read_model` reads which plans a term uses from `loadings()`, not from `_plans_read`, which assumes the identity link. The fixes of that row's findings B1 and B3 stay |
| `_prefix:89` `PrefixRetention` | a method `raw_through(time)`: the running product of `factors` before the bound |
| `_prefix:475` `target_prefix` (`:635`) and `PrefixFit` | a field `omitted`, `(n, q)`: the loop that builds `curve`, with $1/\pi_s-1/\pi^b_s$ in place of $1/\pi^b_s$; `None` when no scored row's retention is clipped. **Raw zeros.** The excess is 0 where $\pi_s$ is 0, and a boolean `(n, q)` field marks the components whose residual there is above $10^{-12}$ of the component's span |
| `blip:476` `_NodePieces`, `blip:651` `_read_node` | the omitted curve of section 2, `(n, blocks × p)`, `None` when nothing clips, and the T2 flags. $O^a-O^r$ comes from X340's `omitted_curve` over the cells' steps with the factor 1, because this function multiplies the full panel's weights in itself, as it does for `cell_terms`. A marked raw zero, or an infinite $1/\pi_{t-1}$, gives $R=0$ to a coefficient whose own bracket on that row is not 0, and to no other: the solve with $G$ runs on finite entries, and a second solve on the marked rows finds the coefficients |
| `blip:1627` `_node_estimator` | sets a private attribute `_retention` on the inner estimator: the raw and the bounded $\pi_{t-1}$ on the visit's rows. The fit and the replay pass it to `_msm_estimates`, which builds $J_r$ and $O^{in}$ and reads T2's flag from it. A raw retention of 0 on a row that the coefficient reads gives $R=0$, and the row stays in $J_r$ with $r=1$. Then $r\ge1$ on every row, so $J_r$ is invertible whenever $J$ is. Left out, such rows can make $J_r$ singular and stop a fit that runs today. It survives on the kept estimator, because `_refit_template` is a copy. In the bound curve of `node_fit(t)` the retention stays at the blip's fitted bound, because $\kappa$ is part of the weight there |
| `blip:1764` `_estimates` | `_truncation_status` for each coefficient, and the three fields. `support_for(classification, own, df)` and the reference degrees of freedom are built at each coefficient's own status, not once from the fit's (`blip:1772`), so that a withheld coefficient does not keep the record of a shown one |
| `blip`, a new `_truncation_mode` | `"auto"` when the projection's own `g_bounds` is a string, else `"fixed"`. In `refit` (`:1900`) at an explicit pair, `"auto"` when that pair is the fitted one and the fit was `"auto"`, as `_replay_truncation_mode` does. So `truncation_report` at the fitted bound equals the fit |
| `blip:2324` `_node_status` | when the visit's fit carries the truncation status, read `floor_status` of its working-model fits in its place. The few-cluster status then survives, and one clipped visit does not withhold the coefficients of the others |

**Routes.**

| route | why it could differ | test |
| --- | --- | --- |
| `LTMLE` in sample, five folds, `SDR` | the out-of-fold mechanism; `project_sdr_cells` (`msm:1344`) builds its own `MSMRegimenFit` | 1, 2 |
| hazard survival, competing causes | one walk targets all causes, and `target_hazard_msm` (`hazard:5070`) builds the curve | 2, 5 |
| projection weights, log and logit links | the loading is not the design | 2, 3 |
| tuned caps | the tuning term is held at the bound, as in X340 | 2 |
| repeats | the smallest ratio over the draws | 6 |
| clusters, at 39 and 40 | cluster sums, and the floor status meets the truncation status | 7 |
| cluster jackknife, replicate weights | both keep a parameter status, and drop a refit whose estimate carries this one (`refit_withheld`, `cluster_jackknife.py:624`). No leverage correction there, so `first_order_curve` is `None` | 7 |
| `result.contrast()`, blip `contrast`, joint tests, bands, exports, forest plots | the first derives a ratio, the others read `supplies_inference` | 9 |
| truncation curve, `refit`, bootstrap | the mode comes from the template and the resolved pair | 10 |
| `BlipProjection`, with and without censoring before the visit, competing events before it, a survival outcome with several horizons | the stage before the visit, and one slot for each cause and horizon | 4, 13 |
| stratum terms and interactions | the loading is 0, or varies, within a plan | 12 |

## 4. Tests

In `tests/unit/test_longitudinal_bounds.py` and `tests/unit/test_blip_projection_*.py`. Each control patches the named piece and must fail.

1. A clipped fit withholds the coefficient, for `LTMLE` in sample, with folds, and `SDR`. This replaces `TestWorkingModel` (`test_longitudinal_bounds.py:551`), which pins today's gap, and the lines of X340's tests that expect `bound_ratio` `None` on a coefficient. Control: a mode of `"off"` with `msm=`.
2. **The omitted curve is the difference of two curves.** `influence_curves + omitted_curves` equals the curve rebuilt by hand at the raw weights, with $M$, $\beta$ and the residuals held: with weights, folds, `SDR`, projection weights, a logit link, and a one-step hazard fit with two causes and two horizons. Controls: the observation weights applied twice, the scaler's range dropped on a continuous outcome, one cell dropped.
3. **Only what is read.** With one clipped plan, the dummies of the other plans have $R=1$ and keep their intervals. With three plans scored -1, 0 and 1 the slope has the loading 0 on the middle plan, which shares the fluctuation: when only that plan clips, the slope has $R=1$ and equals its fit at $10^{-6}$ to .02 standard errors, also with a wrong outcome model. With the logit link and a covariate the same coefficient reads the clipped plan, and $R<1$. Control: loadings from the unweighted linear design.
   **Equality.** With one dummy per plan, the coefficient and `ate_regimen[...]` have the same $R$ to $10^{-10}$ at three bounds. On a draw where only a level is withheld, the contrast is withheld and the coefficient is shown.
4. Blip: at two visits where only the second clips, the first visit's coefficients keep their intervals. Control: `_node_status` unchanged. At 5 clusters they also keep the few-cluster status. Control: a `_node_status` that drops the truncation status.
5. A hazard fit with two causes and a clipped plan: $R$ of each cause's coefficient comes from its own cells. Control: the first cause's cells for both.
6. Repeats: one draw under the cut withholds, and `bound_ratio` is that draw's.
7. 39 and 40 clusters, and no clusters: withheld at each, with the bound as reason. A frame where row sums and cluster sums fall on two sides of the cut. Control: row sums. The jackknife and a replicate design keep the status.
8. **Raw zeros.** A raw 0 on a followed row with a residual gives $R=0$ to the coefficients that read the row and leaves the others finite and as they were: for a stratum term of `msm=`, for a blip's cell, for the retention on a row that stays, and on a row that leaves before the visit. No numpy warning. **Inner:** a frame where every followed row of one stratum has a raw retention of 0. The fit runs, the coefficients that read the stratum have $R=0$, and the others are finite. Controls: `inf` left in the excess, the solve run on infinite entries, the raw-0 rows left out of $J_r$.
9. **Contrasts and reports.** `result.contrast()` of one coefficient with the identity function has that coefficient's $R$, on a frame where the ratio from the corrected curve lies on the other side of the cut. Control: `first_order_curve` dropped. A contrast of a withheld and a shown coefficient is withheld. A contrast of two dummies whose shared reference plan clips is withheld although it does not read that plan; the test pins this documented limit. A blip `contrast` does the same. The band leaves the withheld coefficient out. `summary()`, `to_frame()` and the plots of section 6 run on a mixed fit.
10. The truncation curve equals the fit at the fitted bound and moves the status with the bound, for `msm=`, a blip and `node_fit(t)` on a frame where only the retention clips. Control for the last: the replay without `_retention`, which is refused with `fitted_bound_mismatch`. An `"auto"` blip under T2 replays as it was. `save()` and `load()` keep the fields. **Clustered:** the bound curve of an `msm=` fit with `id=` at 20 and 60 clusters runs and equals the fit at its bound. On main it is refused, because the replay (`estimator:14986`) passes neither `design` nor `family`. X54's S-l3 code should repair that; if it does not, this row does. Control: `floor_status` left out of the replay.
11. T2 for a coefficient: the outlier frame of the mean's T2 test, with $R\ge.95$ asserted first. Control: T2 dropped. A row under .01 on a plan that the coefficient does not read does not count. Control: no loading.
12. **Strata.** With the terms `S0, S1, always:S0, always:S1` and clipping in one stratum, `always:S1` is withheld and `always:S0` is shown. Control: the plan's $O_c$ without the loading.
13. **Blip.** The omitted curve plus the curve equals the curve rebuilt by hand at the raw retention and raw cell probabilities. The frames: only the cells clip, only the retention clips, both clip; observation weights; two visits before the node; a competing event before it; a survival outcome with two horizons. Controls, each on a frame that only it catches: drop the cells' part, the retention on the rows that stay, the retention on the rows that leave, or the product of the two. **Bias part:** the frame of finding 8, where $\bar O$ decides. Control: drop $\bar O$. **Inner coefficients:** where the cells and the retention both clip, with observation weights, $D^{in}+O^{in}$ equals the inner curve rebuilt by hand at the raw weights. Controls: the cells' part dropped; $J_r$ without $w^{obs}$. They are withheld on the frame where only the retention clips. On a frame with a constant retention under the bound, the blip is withheld and the inner coefficient has $R\ge.95$ and is shown. Controls: no `_retention`; $r$ applied to $O$ alone and not to $D^{in}$; $J$ in place of $J_r$, which must fail on the constant-retention frame. **Support:** a withheld blip coefficient has the support record and `reference_df` of its own status, beside a shown one. Control: one record for the fit. The warning names the blip's coefficients once, and the retention.
14. The assessment lines of section 6, on a withheld coefficient beside a shown one: `refute()`, simulated confounding, the refusals and the simulation report.
15. A term with rounding noise of $10^{-12}$ in a loading is not read, and one of $10^{-6}$ is.
16. With no clipped row, every status, estimate, interval and standard error of a working-model fit and a blip equals main's, bit for bit.

The whole fast suite runs in CI before the implementation review, because X340 found old tests that pin a shown interval on a clipped fit.

## 5. Study `msm-cumulative-bound`

A new registered Python study, **gated**, declared after a pilot and its design review.

**The claim it gates.** Where a coefficient's ratio is under .95, today's interval misses because of the clipping, and it is withheld. Where the bound does not touch what the coefficient reads, the interval is shown and is the unclipped fit's. Where the ratio sits on the cut, the shown intervals still cover, by themselves and as the unclipped fit does. The controls use raised fixed bounds, and the page says so. X340's study gates the cut for means and the default bound.

**Law F** (`exact.py`, `msmr.py`). A stratum S with P(S=1) = .2, W uniform on -1, 0 and 1, a binary covariate at the second visit, a binary outcome, treatment log-odds `a0 + shift S + .6 W + .6 L`. Models: with a0 = -.15, shift .8 and 16,000 rows, two plans with the terms `S0, S1, always:S0, always:S1`; with a0 = .4, no shift and 6,000 rows, four plans with one dummy each and no intercept; and four plans with a dose. At 12,000 rows the unclipped `always:S1` covered .937 in 750 draws, so the first model gets 16,000.

**Law H** (`blip_exact.py`). W uniform on -1, 0 and 1, a fair coin at visit 1, stay log-odds `c0 + W`, a binary covariate, treatment at visit 2 with log-odds `a2 + .8 W` or a fair coin, 12,000 rows. The coefficients are those of visit 2 on 1 and W. The truth is a finite sum: (.0975, .1095). At 6,000 rows the unclipped W coefficient covered .90 in 280 draws, so the law gets 12,000.

**Law Q** (`blipr.py`). Normal W, stay log-odds `.3 + 1.2 W`, a fair coin at visit 2, GLM learners, and `.8 (A2 - .5) W²` in the outcome's log-odds, which the outcome models leave out. The mechanism models are right. 8,000 rows. The truth is a quadrature.

**Law G** (`msmp.py` and `probe.py` of X340, `des=lin`): normal covariates, GLM learners, terms 1 and V for each plan. 4,000 rows. The truth is a projection over 3,000,000 draws.

On F and H every nuisance is a cell mean, so each model is right. Empty history cells are counted and reported. Every configuration is fitted twice on the same draws, at its bound and at $10^{-6}$, with the same split and learner seeds. The second fit is its reference. Both read `plugin_interval`.

| cell | fit | term | probe: coverage, unclipped, withheld (draws) |
| --- | --- | --- | --- |
| C1, C2, C3 | law F, two plans, bound .08: `LTMLE` in sample, five folds, `SDR` | `always:S1` | .860, .960, 1.00 (200); at 12,000 rows .875, 1.000, 1.00 (24) and .833, .958, 1.00 (24) |
| C4 | law F, dummies, bound .12 | `never` | .900, .983, 1.00 (60); .860, .965 over 200 other draws |
| C5 | law F, dose, bound .12 | the dose | .917, .983, 1.00 (60); .840, .940 over 200 other draws |
| C6 | law H, a2 = -1, c0 = 1.5, bound .35: only the visit's cells clip | W | .700, .950, 1.00 (60) |
| C7 | law H, a fair coin, c0 = -1, bound .35: only the retention clips | W | .750, 1.000, 1.00 (60) |
| C8 | law Q, bound .30: bias through the retention | W | .186, .971, 1.00 (70) |
| C9 | law G, a0 .4, slope .8, bound .07 | slope of V | .807, .953, 1.00 (X340 results, section 4) |
| S1, S2, S3 | the fits of C1 to C3 | `always:S0` | $R=1$ in every draw |
| S4 | the fit of C4 | `first`, `second`, `always` | withheld 0 of 60 each; smallest $R$ .964, .993, 1.000 |
| N1, N2 | law F's two-plan model, and law H with a2 = -.5 and c0 = 1.5, default bound | all | nothing clips |
| E1 | law F, dose, bound .055: on the cut | the dose | .950, .979, withheld .59 (140); shown .982, .982 |
| E2 | law H, a fair coin, c0 = -1, bound .125: on the cut | the intercept | .950, .969, withheld .42 (260); shown .953, .960 |
| I1 | the visit's fit of C7 and C8 | W, inner | withheld 1.00 (60) and 1.00 (70); largest $R$ .919 and .806 |

| gate | on | statement |
| --- | --- | --- |
| reference | C, S, N, E | the unclipped fit covers at least .925 by its lower 99% limit |
| control | C | the clipped fit covers under .90 by its upper 99% limit, and at least .03 less than its reference by the paired 99% limit |
| rule withholds | C, I1 | the share withheld is at least .99 |
| rule keeps | S, N | the share shown is at least .99, and .95 for `first` |
| identity check | S, N | the coverage of the clipped fit, over all draws, is at most .015 under its reference by the paired 99% limit |
| **selection** | E | between .15 and .85 of the draws are shown; the shown intervals cover at least .925 by the lower 99% limit, and at most .015 less than the unclipped fit on the same draws by the paired 99% limit |

A 99% limit of a coverage is an end of the two-sided exact interval. A paired limit is an end of the two-sided score interval for a difference of paired proportions (Tango 1998), which holds with no discordant draw.

**Reported, not gated.** The other coefficients of each fit; on E, the unclipped fit on the shown draws against all draws; the inner coefficients of C7 and C8 against the blip's truth and against their own mean; law G with a rare plan at the default bound (.829), which T2 holds.

**The pilot.** 2,000 draws a cell and 4,000 for E1 and E2. It looks at four things, declared now. For a cell of C or I1 with a shown draw, the shown-draw check below comes before any other change of that cell. A reference under .94 gives its law more rows. A control that covers above .88 gets a larger bound. A cell of C or I1 whose share withheld is under .994 goes through the *shown-draw check* below, and only a thin cell gets more rows or a larger bound. A cell E whose shown share is outside .25 to .75 gets another bound. A changed cell is piloted again with new seeds, and every pilot is reported. The coverage of the shown intervals never moves a cell: a value under .925 in any pilot is reported and reopens the plan. No gate moves after the pilot.

**The shown-draw check.** The share withheld is what the gate tests, and a larger bound can make a wrong rule pass, so a cell never moves on that share alone. First, $R$ of every shown draw is computed again outside the library, by the formula of section 2, and compared with `bound_ratio`. A difference above rounding is a code defect. After its fix, every cell that reads the changed code runs again with new seeds, the green ones included. Second, the unclipped fit is read on the shown draws, and their number is reported. If it covers under .90 there, and its one-sided upper 95% exact limit is under .95, those draws have too few followers in the clipped cell, which the ratio cannot see: the cell is thin. If it covers under .90 and the limit is .95 or more, the shown draws are too few to tell, and the cell gets more draws until one of the other two readings holds. If it covers .90 or more, the rule misses draws that it should catch, and the plan reopens. For I1 the unclipped fit is the same inner coefficient at $10^{-6}$, read against the blip's truth. With no shown draw there is nothing to check.

**Reading a red cell, declared now.**

- **Reference:** the law is thin without clipping. It gets more rows, and the pilot, its review and the declaration repeat with new seeds.
- **Control:** the cell cannot test the rule. The design goes back to its review.
- **Rule withholds:** the shown-draw check. The change does not ship on a red cell, whatever the check says. A thin cell goes back to the design review, a code defect is fixed and the cells that read it run again, and otherwise the plan reopens.
- **Rule keeps:** the rule withholds sound coefficients. The plan reopens.
- **Identity check:** on these terms the two fits are the same up to rounding and fold noise, so the cell guards the code and is no evidence for section 2. A red cell is a code defect.
- **Selection:** a share outside its range means that the pilot misplaced the cell, and it goes back to the design review. A lost coverage means that the ratio picks bad draws, and the plan reopens, X340's cut included.

**Sizing.** 6,000 draws a cell, and 15,000 for E1 and E2. By exact binomial, a reference of .94 clears .925 with probability .978, one of .942 with .996, and one of .935 with .66. A control of .87 or less passes with near certainty, one of .88 with .99. A true share withheld of .994 clears .99 with near certainty, and .992 with .96. E1 shows about 6,200 draws and E2 about 8,700: a shown coverage of .94 passes with at least .98, and .938 with at least .92. The design test computes the joint pass probability from the pilot's values, which must reach .90. If it does not, the draws or the rows rise. More draws cannot rescue a share withheld under .99, so there the shown-draw check decides, and only a thin cell gets other rows or another bound.

**Cost.** Measured at 1.5 to 2 CPU-seconds a pair in sample and about 4 with folds. About 60 CPU-hours, and 25 for the pilot. Placed by `guide/studies.md`.

**Comparator.** None. R `ltmle` ships no such rule.

**Registered studies.** None is expected to rerun. A new census (results, section 12) found no clipped scored row and no clipped retention in 3 draws of each of the 18 scenes of `blip-projection`, and none in 6 draws of each of the 7 longitudinal cells of `projection-thin-cells` and the 4 fits of `hazard-msm`. Before the first code change the implementer runs `census_r.py` at 20 draws a cell on `blip-projection`, `projection-thin-cells` and `hazard-msm`, and extends it to every other study with a longitudinal `msm=`: `longitudinal_msm`, `crossfit_longitudinal_msm`, `longitudinal_sdr`, `longitudinal_repeated_crossfit`, `canonical_long_horizon_ltmle`, `stochastic_categorical_ltmle`, `longitudinal_mtp`, `support_cases`, `in_sample_design_width_longitudinal` (which reads `estimate.ci`), `hazard_multinode` and, when it is in main, `few-cluster-longitudinal-msm`. The ratio of a hazard fit needs X340's code; X340 is in main by then. The list is rebuilt from a search for `MSM(`, `msm=` and `BlipProjection(` in `tests/studies`. A gated cell with a withheld fit comes back to this plan.

**Support rows.** No row or label is added. The rows of working models and blips keep their keys, because a status withholds beside any label.

**Nuisances.** The rule reads no learner class or setting. The study's cell means and GLMs are study learners.

## 6. Plots and assessment

No estimator, engine, target or option is added, so no kind joins `KINDS` or the plot matrix. A withheld coefficient already exists there (`few_deciding_units_plugin` of X319). The answers below hold for a working-model coefficient and a blip coefficient that take the status, unless the line names one.

| operation | answer |
| --- | --- |
| forest plot and effect plots | supported: the point with no interval, as for a withheld mean (`plotting/_core.py:1835`). Test 9 |
| projection curve plot | supported: no band when the model's status withholds (`plotting/_curves.py:2557`). Test 9 |
| overlap, weight and nuisance plots | unchanged: they read the mechanism, not the status |
| influence and diagnostic plots | supported: the plug-in standard error, named as a diagnostic (`plotting/_diagnostics.py:1128`, `:1307`). Test 9 |
| `summary()`, `to_frame()`, `assess()` | supported: they print the status and its record's note. Test 9 |
| `refute()` | a blip coefficient is refused today, with a pointer to `node_fit(t).refute(...)`, and that does not change. The inner coefficients of `node_fit(t)` carry their own status (section 2) and read as below. A working-model coefficient is supported where it is today: the bias reading stays, the SE-ratio and coverage readings go (`refute.py:4793`), and the spread is called a plug-in (`:4987`). A negative control on a refit that withholds has no Wald test and says so (`:7691`). Test 14, and `_refute_summary.py:352` in it |
| truncation curve | supported: point estimates with no interval at any bound. The blip's curve has an `inference_status` column (`blip.py`, `truncation_curve`), and only that column changes. The bound curve of `LTMLE` has no such column and does not change; `estimator:15427` is the ratio-trim curve. Test 10 reads the status from the replayed estimates |
| simulation-based validation | supported: `simulation.py:561` marks a cell whose status withholds as diagnostic. Unchanged code. Test 14 calls it once |
| simulated confounding | supported where it runs today: on a working-model coefficient of a panel with no time-varying covariate (`sc2.py`). It reads point estimates, and a plug-in spread is a diagnostic, as for a withheld mean. With time-varying covariates the panel refuses it, unchanged. For a blip coefficient the refusal is the blip's own, unchanged. Test 14 runs it on a withheld mean and a withheld coefficient, and requires the same columns and no interval in both |
| E-values and omitted-variable bounds | refused, unchanged: no longitudinal sensitivity derivation is registered, and the blip has its own text. The refusal does not read the status. Test 14 checks that a withheld and a shown coefficient get the same one |

The implementer confirms each line on a real fit before writing its test, and a line that is wrong comes back to this section.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md:161-173`: a fit with `msm=` now reads the status, by its own ratio.
- `docs/technical-reference/blip-projections.md:398-404`: the paragraph that says a coefficient does not read it. The omitted curve of section 2, and what the inner coefficients of `node_fit(t)` estimate when the retention clips.
- `docs/technical-reference/inference.md:1511`: the row of the status.
- `docs/technical-reference/msm-projections.md`: the ratio of a coefficient, and three limits: a contrast of two withheld coefficients is withheld even where it does not read the clipped plan (fit without `msm=`, or choose another reference plan); a coefficient can be shown where the contrast that it equals is withheld by a level; the ratio reads followers only.
- `docs/user-guide/longitudinal-estimators.md:601`: the coefficient case, and what to do: lower the bound, or take the rare plan out of the model.
- `src/cleverly/_inference_status.py`: the reason text that X340 writes also names a coefficient, and for a blip the retention before the visit.
- An evidence page for the study, the validation grid, the index, and the release notes. `python -m tests.docs_impact` lists the rest.
- The roadmap: the X54 section names this gap if S-l3's page does. F33 is unchanged.

## 8. Order of work

1. Wait for X340's code and for X54's S-l3 pull request in main. Both edit `_msm_estimates`. The S-l3 pull request is not cleverly-tmle PR 1318, which is S-l2.
2. Check that X340's code has the interfaces that section 3 names, and correct the anchors. Repeat the first table of the results on main, then the census.
3. Code and tests 1 to 16, the fast suite green in CI.
4. The implementation review, then one independent review of the finished change.
5. Pilot, design review, declaration, run, registration, docs review, PR.

X330 splits the support registry and may land first. This row adds no support row, so it conflicts only in the study's registration.

## 9. Open questions

None needs an answer before the code. One choice is worth stating: an inner coefficient of a blip's visit is withheld when the clipped retention moves what it estimates, although its interval is right for that other number. Recommended: accept it, because the number changes with the bound and can lie far from the blip (finding 9).
