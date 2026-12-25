# X338 plan: a working-model or blip coefficient takes the truncation status of the rows it reads

Rev 2, 2026-12-25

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
| 12 | The 5% line itself is too loose for some laws, for plan means as much as for coefficients: 2% clipped, the contrast of the means covers .90. That is row X340, not this row | 9 |
| 13 | No replayed fit of `hazard-msm`, `blip-projection` or `projection-thin-cells` meets the rule | 6 |

Sources: the withheld status and its reason are the library's own ([longitudinal-tmle.md, "Finite-sample choices"](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/longitudinal-tmle.md)), measured by the registered study `cumulative-bound-rate`. The curve of a coefficient is Petersen et al. (2014), Appendix B, Corollary 1, as `msm:1117-1134` cites it. No paper was read for this plan, and it claims no result beyond those pages.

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

1. the cell of its level and the cell of the reference, at the visits $t$ and later, with the loading $G^{-1}\varphi_i w_i$, $G$ the feature Gram matrix;
2. the retention $\hat{\bar\pi}_s$, $s<t$, on the rows followed to $t$, whose residuals it divides, with the same loading;
3. the retention at each $s<t$ on the rows that the stage before the visit scores there. The features are not known yet for a row lost before $t$, so this share is unweighted and every coefficient of the visit reads it.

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
3. **Which input would break it?** (a) A plan that is read a little and is very rare: this ended the weighted rule. (b) Clipping under 5% on several plans at once: at the bound .12 three plans clip 2% to 7%, and the coefficients cover .93 to .94. Nearly all those fits are withheld, through the one plan above 5%. A law with every plan just under 5% was not found, and the study's edge cell looks for it. (c) A smooth modifier with little clipping: at 2% clipped the slope term covers .83 and the plain contrast of means .90. The rule keeps both, as it keeps the mean today. That is X340. (d) A small sample under `"auto"`, where neither trigger fires: that is the few-row problem of X319.
4. **What ends the row?** The study's selectivity cell fails with the rule in place, so that good coefficients are withheld. Or a gated cell of a registered study turns out to be withheld (section 5), which the census did not find.

## 3. Code

| where | change |
| --- | --- |
| `msm`, a new method on `MSMRegimenFit` | `loadings()`: the $(n, \text{cells}, p)$ array $\ell$ from `projection.jacobian` and `model.weighted_design`, with entries under the tolerance set to 0. A cell is read when any of its entries is nonzero. It replaces `_plans_read` of X54's S-l3 branch (`src/cleverly/longitudinal/_estimand_kinds.py`), which assumes equal weights and the identity link. `FloorScope.read_model` then calls it |
| `estimator`, beside `_cumulative_truncation` | that function takes an optional `(n,)` loading and returns the two flags over the rows with a nonzero loading, with the larger share. With no loading it is today's function, bit for bit |
| `estimator:6873` `_msm_estimates` | a `truncation` argument, default `"off"`. Each coefficient's status is `_truncation_status(...)` of its floor status, before `make_estimate`, the deciding-units correction and the cluster restamp. So `design_status` stays `None` on it: `_status_before_deciding` (`results.py:935`) reads that field, and a contrast would lose the withholding if it held the earlier status. The floor statuses from before this step are kept per term in a new field of `MSMRegimenFit`, `floor_status`. The S-l3 branch reads a clipped coefficient as "outside the measured magnitudes": that code goes, because the status now says it at every count |
| `estimator:11141` `_truncation_mode` | drop the `self.msm is not None` branch and its docstring paragraph. The truncation warning then says that the estimates take the status |
| `estimator:10576` and `estimator:14909` | the fit and the replay pass `truncation`, the replay through `_replay_truncation_mode` (`estimator:14741`) as for means |
| `estimator:11421` `_warn_on_truncation` | the text says "The estimates that read these regimens take ...", which stays true for coefficients |
| `blip:651` `_read_node`, `blip:476` `_NodePieces` | the two flags of each coefficient over the three sources of section 2, from the visit's working-model fit and from `PrefixRetention.factors` and `.cumulative` (`_prefix.py:235`) |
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
3. **Only what is read.** With one clipped plan, the dummies of the other plans keep their intervals. Control: flags of all plans. With the logit link and a covariate the same coefficient reads the clipped plan and is withheld. Control: loadings from the unweighted linear design.
4. Blip: at two visits where only the second clips, the first visit's coefficients keep their intervals. Control: `_node_status` unchanged. At 5 clusters the first visit's coefficients also keep the few-cluster status. Control: `_node_status` that drops the truncation status and reads `design_status`.
5. A hazard fit with two causes and a clipped plan.
6. Repeats: one draw above 5% withholds the reported coefficient.
7. 39 and 40 clusters, and no clusters: withheld at each, and the reason is the bound.
8. The jackknife and a replicate design keep the status. A coefficient that is shown on the full sample and withheld in one refit behaves as a plan mean does in the same fit.
9. A contrast of a withheld and a shown coefficient is withheld, also when the shown one is replaced by one that too few units decide. Control: the earlier status stored in `design_status`. A contrast of two dummies whose shared reference plan clips is withheld although it does not read that plan; the test pins this as the documented limit. The band leaves the withheld coefficient out, as it does for means. `summary()`, `to_frame()` and the forest plot run on a mixed fit.
10. The truncation curve equals the fit at the fitted bound and moves the status with the bound. `save()` and `load()` keep it.
11. T2 for a coefficient: the outlier frame that the mean's T2 test uses, with a control that drops T2.
12. **Only the rows that are read.** With the terms `S0, S1, always:S0, always:S1` and clipping in one stratum, `always:S1` is withheld and `always:S0` is shown, at a whole-plan share under 5%. Control: the share over the whole plan. With a linear modifier and with a soft stratum, one frame each where exactly one of the two shares is above 5%. Controls: drop either share.
13. Blip with censoring before the visit where only the retention clips: withheld, and the warning names the retention. Control: sources 2 and 3 dropped, each on a frame that only it catches. One frame with a competing event. A replay of an `"auto"` fit at its fitted bound equals the fit under T2.
14. `refute()` runs on a withheld coefficient (section 6).
15. A term with rounding noise of $10^{-12}$ in a loading is not read, and one of $10^{-6}$ is.

## 5. Study `msm-cumulative-bound`

A new registered Python study, **gated**. Declared after a pilot and its design review.

**Law F (gated).** That of `exact.py`: a stratum S with P(S=1) = .2, W uniform on -1, 0 and 1, a binary covariate at the second visit, a binary outcome, treatment log-odds `a0 + shift S + .6 W + .6 L`. Every variable is discrete and every nuisance is a cell mean, so each outcome and treatment model is correct. The truths are finite sums. Two plans, `never` and `always`, with the terms `S0, S1, always:S0, always:S1`; and four plans with one dummy each, and a dose.

**Law G (reported).** That of `plans.py`, with a normal covariate and GLM learners that only approximate the outcome regressions. It shows the same readings in the setting that users have. It does not gate.

| cell | fit on law F | reading | gate |
| --- | --- | --- | --- |
| R | bound $10^{-6}$, every other setting of C | coverage of all gated terms with no clipping | the lower 99% limit at least .925: the law itself is sound. Pilot .940 and .955 at 8,000 rows |
| C1, C2, C3 | `LTMLE` in sample, five folds, and `SDR`: bound .08, a0 = -.15, shift .8, 12,000 rows | today's interval of `always:S1` | **control:** the upper 99% limit of its coverage is under .90. Pilot .840 on 400 draws |
| W1, W2, W3 | the same fits | share withheld for `always:S1` | at least .99. Pilot 1.000 |
| S1, S2, S3 | the same fits | `always:S0`, whose rows do not clip | shown in at least .99 of fits, coverage at least .935 by the lower 99% limit. Pilot .997 and .943 |
| M | the four-plan model, one plan clipped | a dummy that reads the clipped plan, one that does not, and the dose | as C and W; as S; as C and W |
| D | default bound, a0 low enough that `always` is rare | the control and the withheld share of the dose | as C and W. Pilot on law G: .829 |
| E | the four-plan model at a bound that clips about 5% of one plan | the intervals that the rule keeps | coverage at least .925 by the lower 99% limit, the floor of `cumulative-bound-rate`. Pilot on law G: .942 on 189 fits |
| N | default bound, a0 = 0 | share withheld, coverage | withheld in at most .01 of fits, coverage at least .935 by the lower 99% limit |
| B1, B2 | `BlipProjection`, two folds, a visit's own cells clipped, then the default bound | the control and the withheld share; then coverage | as C and W; as N. Pilot on law G: .830 and .950 |
| B3 | `BlipProjection`, a fair coin at visit 2 and censoring before it, bound .25 | the control and the withheld share where only the retention clips | as C and W. Pilot with GLMs: .817 |

The pilot fixes the free values (a0 of D, the bounds of M, E, B1 and B3) so that R holds and each control shows. No gate moves after the pilot.

**Reading a red cell, declared now.** The study gates the registration of this change.

- **R:** the law is thin without clipping. Fix the law and repeat the pilot. The other cells of that run say nothing.
- **C:** the control does not miss, so the cell cannot test the rule. The design goes back to its review.
- **W or a withheld share:** the rule or its code is wrong. The change does not ship.
- **S or N, share shown:** the rule withholds sound coefficients. That ends the row as planned (section 2a, question 4). **Coverage:** if R is green, the clipping of other rows reaches a coefficient that does not read them, so section 2 is wrong and the plan reopens.
- **E:** a coverage under .925 means that the 5% line is too loose here. It is X340's finding, for means and coefficients alike. The cell is then recorded with X340 as its owner, only if the contrast of plan means on the same draws, which the cell also records, misses the same floor. If the means pass and the coefficients do not, the rule here is wrong and the plan reopens.
- **B1 to B3:** as C, W and N.

**Sizing.** With exact 99% limits, a cell at true coverage .95 clears .935 with probability .81 at 3,000 draws, .975 at 5,000 and .99 at 6,000. A cell at .942 clears .925 with .87 at 3,000 kept fits, .96 at 4,000 and .996 at 6,000. If its truth is .935 it passes with .68 at 6,300, and at .93 with .13: E can go red, and its reading is above. The S, N, R, M and B2 cells take 6,000 draws, and E about 10,000. The controls need far fewer. Twelve fit configurations share the draws of their terms. The pilot measures 2,000 draws of each, and the design test computes the joint pass probability from the pilot's values, which must reach .90. If it does not, the draws rise and no gate moves.

**Cost.** About 1 CPU-second a fit at 12,000 rows, measured on `LTMLE` in sample; folds and the blip cost more. Twelve configurations at about 6,000 draws, and E at 10,000, is 25 to 40 CPU-hours with the pilot, or under 10 hours on 4 CPUs. It runs in a cloud session.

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
| `refute()` | supported where it takes the coefficient today: the bias reading stays, the SE-ratio and coverage readings go (`refute.py:4793`), and the spread is called a plug-in (`:4987`). A negative control on a refit that withholds has no Wald test and says so (`:7691`). Test 14, and `_refute_summary.py:352` in it |
| truncation curve | supported: point estimates and an `inference_status` column, with no interval at any bound (`estimator:15427`, `blip.py`, `truncation_curve`). Only that column changes. Test 10 |
| simulation-based validation | supported: `simulation.py:561` marks a cell whose status withholds as diagnostic. Unchanged code. Test 14 calls it once |
| E-values, omitted-variable bounds, tilts and simulated confounding | unchanged for a longitudinal projection: refused today by the target, before the status is read (`projection_sensitivity_refusal`, `projection_evalue_refusal`, `assessment.py:414`, `:463`). Test 14 checks that the refusal is the same on a withheld coefficient |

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
