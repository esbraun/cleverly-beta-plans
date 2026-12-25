# X338 plan: a working-model or blip coefficient takes the truncation status of the plans it reads

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `482e8188`, the head of PR 1316 (X319), which this row builds on. `estimator` is `src/cleverly/longitudinal/estimator.py`, `msm` is `src/cleverly/longitudinal/msm.py`, `blip` is `src/cleverly/longitudinal/blip.py`.

**In short.** A plan mean withholds its interval when the cumulative bound clips more than 5% of a visit's scored rows. A coefficient of a working model never reads that rule, and its interval then covers about .80. This row gives each coefficient the same rule, read over the plans that the coefficient uses and no others. The estimate does not change. No new interval is proposed.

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
| 8 | No replayed fit of `hazard-msm`, `blip-projection` or `projection-thin-cells` meets the rule | 6 |

Sources: the withheld status and its reason are the library's own ([longitudinal-tmle.md, "Finite-sample choices"](https://github.com/esbraun/cleverly-tmle/blob/main/docs/technical-reference/longitudinal-tmle.md)), measured by the registered study `cumulative-bound-rate`. The curve of a coefficient is Petersen et al. (2014), Appendix B, Corollary 1, as `msm:1117-1134` cites it. No paper was read for this plan, and it claims no result beyond those pages.

## 1. Scope

**Ships.** The status `truncated_cumulative_plugin` on each coefficient of `LTMLE(msm=)`, `SDR(msm=)` and `BlipProjection` that reads a plan meeting the rule. It applies on every outcome type, on both survival models, with or without folds, repeats, clusters and weights, and in the truncation replay.

**Unchanged.** The estimates, the curves, the rule and its two constants for plan means, `IPSI` (its mode is `"off"`), `SurvivalCTMLE`, `SurvivalDRTMLE` with its drift correction, and point-treatment `TMLE(msm=)`.

**Out of scope.** An interval that stays valid when the bound binds. F33 in the roadmap holds it, and the status already names F33.

**Point-treatment fits.** `TMLE` withholds nothing for clipping, on a mean or on a coefficient, and marks a fixed bound above the studied one `experimental`. So a point coefficient has the treatment its mean has. Whether that is enough for both was not measured here.

## 2. Theory

A coefficient solves $\sum_c E[h_c \varphi_c \{\bar Q^c_1 - m(\varphi_c^\top\beta)\}] = 0$ over the cells $c$ (a plan, at a horizon on a curve). Its curve is $M^{-1}\sum_c h_c\varphi_c$ times each cell's bracket (`msm:1107-1150`), so it is a weighted sum of cell curves with the row weights

$$\ell_{jc,i} = \left[M^{-1} h_{c,i}\varphi_{c,i}\right]_j .$$

With a bound $b$ on the cumulative probability $g$, cell $c$ leaves out the term $(1 - g/g_b)(Q^* - Q_0)$ on its clipped rows, as the status text says. The coefficient leaves out the same terms, each multiplied by $\ell_{jc,i}$. Two facts follow.

- A coefficient whose weights on cell $c$ are all 0 does not inherit that cell's term. The pooled fluctuation moves every cell's $Q^*$ together, but the term of a cell that is read vanishes with its own $1 - g/g_b$, whatever moved its $Q^*$.
- A coefficient that is the contrast of two plans has the weights 1 and -1, so it leaves out exactly what the contrast leaves out.

**The linear-remainder check.** The term is linear in the error of the outcome regressions, and it does not vanish where the bound binds. So no interval ships there, and the coefficient takes the withholding status. Where nothing is clipped, nothing changes.

### The rule

Cell $c$ is *read* by coefficient $j$ when $\max_i |\ell_{jc,i}|$ exceeds $10^{-9}$ times the largest over all cells. That is a test for an exact zero with room for rounding, not a materiality cut. The coefficient then goes through `_truncation_status` (`estimator:5913`) with the flags of the cells that it reads and its own first-order curve:

- **T1**, under any bound: a cell that it reads has more than 5% of a scored visit's rows clipped;
- **T2**, under `g_bounds="auto"` only: a cell that it reads admits a cumulative probability below .01, and the relative SD of the variance of the coefficient's curve is above .125.

T2 reads the first-order curve, not X319's corrected one, because the constant was studied on first-order curves.

### Rejected alternatives

- **Flag every coefficient when any plan of the model clips.** It would withhold a coefficient that covers .95 beside a clipped plan that it does not use (finding 6).
- **Weigh a plan's clipped share by how much the coefficient reads it.** The coverage does not follow that weight. With the plan's weight at .047 of the largest, one law covers .917. At .058 another covers .953. Two weighted shares were tried, and both kept intervals that cover .88. So any read plan counts. The cost falls on log and logit models, where a coefficient usually reads every plan a little: one with a weight of .036 covers .955 and is withheld. The user can take the rare plan out of the model or lower the bound.
- **Repair the interval.** The full-refit bootstrap prices the variance at a fixed bound but centres on the truncated parameter, and there is no theory for flexible learners. The library decided this for means (the status record's bootstrap note).
- **An `experimental` label in place of withholding.** It shows an interval that covers .80, and gives a coefficient and the contrast that it equals different answers.

## 2a. The four questions of the early challenge

The row is outside the trial, whose fifth row is X337. The questions are answered because they are cheap.

1. **Can it work at all?** Yes. The rule was applied to the public fits (results, section 5). On the law where the default bound covers .829 it withholds every such coefficient and none of the two that cover .95 and .98. At the edge of the 5% rule the intervals that it keeps cover .942.
2. **Which routes reach the code?** Section 3 lists them, each with its test.
3. **Which input would break it?** (a) A plan that is read a little and is very rare: this ended the weighted rule. (b) Clipping under 5% on several plans at once: at the bound .12 three plans clip 2% to 7%, and the coefficients cover .93 to .94. Nearly all those fits are withheld, through the one plan above 5%. A law with every plan just under 5% was not found, and the study's edge cell looks for it. (c) A small sample under `"auto"`, where neither trigger fires: that is the few-row problem of X319.
4. **What ends the row?** The study's selectivity cell fails with the rule in place, so that good coefficients are withheld. Or a gated cell of a registered study turns out to be withheld (section 5), which the census did not find.

## 3. Code

| where | change |
| --- | --- |
| `msm`, a new method on `MSMRegimenFit` | `cells_read()`: for each term, the indices of the cells that it reads, from `projection.jacobian` and `model.weighted_design`. It replaces `_plans_read` of X54's S-l3 branch (`src/cleverly/longitudinal/_estimand_kinds.py`), which assumes equal weights and the identity link. `FloorScope.read_model` then calls it |
| `estimator:6873` `_msm_estimates` | a `truncation` argument, default `"off"`. Each coefficient's status is `_truncation_status(...)` of its floor status, before `make_estimate` and the cluster restamp. The S-l3 branch reads a clipped coefficient as "outside the measured magnitudes": that code goes, because the status now says it at every count |
| `estimator:11141` `_truncation_mode` | drop the `self.msm is not None` branch and its docstring paragraph. The truncation warning then says that the estimates take the status |
| `estimator:10576` and `estimator:14909` | the fit and the replay pass `truncation`, the replay through `_replay_truncation_mode` (`estimator:14741`) as for means |
| `estimator:11421` `_warn_on_truncation` | the text says "The estimates that read these regimens take ...", which stays true for coefficients |
| `blip:651` `_read_node`, `blip:476` `_NodePieces` | for each contrast level and slot, the flags of the level's cell and the reference's cell, from the visit's working-model fit. A blip coefficient reads exactly those two |
| `blip:1764` `_estimates` | `_truncation_status` for each coefficient, with its own first-order curve |
| `blip:2319` `_node_status` | drop the truncation status of the visit's fit, as it drops `FEW_DECIDING_UNITS_STATUS`. Otherwise one visit whose every inner coefficient is withheld would withhold the coefficients of every other visit |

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
| `BlipProjection`, with and without censoring before the visit | the pre-visit stage builds another curve | 4 |

## 4. Tests

In `tests/unit/test_longitudinal_bounds.py` and `tests/unit/test_blip_projection_*.py`. Each negative control patches the named piece and must fail.

1. A clipped fit withholds the coefficient, for `LTMLE` in sample, with folds, and `SDR`. This replaces `TestWorkingModel` (`test_longitudinal_bounds.py:551`), which pins today's gap. Control: a mode that is `"off"` with `msm=`.
2. **Equality with the contrast.** With one dummy per plan, the coefficient and `ate_regimen[...]` take the same status, at bounds on both sides of 5%.
3. **Only what is read.** With one clipped plan, the dummies of the other plans keep their intervals. Control: flags of all plans. With the logit link and a covariate the same coefficient reads the clipped plan and is withheld. Control: loadings from the unweighted linear design.
4. Blip: at two visits where only the second clips, the first visit's coefficients keep their intervals. Control: `_node_status` unchanged. Both pre-visit cases.
5. A hazard fit with two causes and a clipped plan.
6. Repeats: one draw above 5% withholds the reported coefficient.
7. 39 and 40 clusters, and no clusters: withheld at each, and the reason is the bound.
8. The jackknife and a replicate design keep the status. A coefficient that is shown on the full sample and withheld in one refit behaves as a plan mean does in the same fit.
9. A contrast of a withheld and a shown coefficient is withheld. The band leaves the withheld coefficient out, as it does for means. `summary()`, `to_frame()` and the forest plot run on a mixed fit.
10. The truncation curve equals the fit at the fitted bound and moves the status with the bound. `save()` and `load()` keep it.
11. T2 for a coefficient: the outlier frame that the mean's T2 test uses, with a control that drops T2.
12. A term with rounding noise of $10^{-12}$ in a loading is not read, and one of $10^{-6}$ is.

## 5. Study `msm-cumulative-bound`

A new registered Python study. Declared after a pilot and its design review.

**Law.** That of `plans.py`: two visits, W standard normal, a binary covariate at the second visit, a binary outcome, treatment log-odds `a0 + .6 W + .6 L`. Four plans. Truths by enumeration over the visits and quadrature over W. GLM learners, which contain the treatment mechanism and approximate the outcome regressions. The design review decides whether the declared study replaces the outcome law by one where they are exact.

| cell | fit | reading | gate |
| --- | --- | --- | --- |
| C1, C2, C3 | `LTMLE` in sample, five folds, and `SDR`: bound .15, a0 = -.9 | today's interval of `always` | **control:** the upper 99% limit of its coverage is under .90. Pilot .785, .782, .795 |
| W1, W2, W3 | the same fits | share withheld for `always` and `dose` | at least .99 |
| S1, S2, S3 | the same fits | `second` where its plans clip under 5%; the law's a0 or bound is set in the pilot so that they do | shown in at least .99 of fits, coverage at least .935 by the lower 99% limit |
| D | `LTMLE` in sample, default bound, a0 = -2.2, `always` | the control and the withheld share | as C and W. Pilot .829 |
| E | bound .05, a0 = -.9, `dose`: the edge of the 5% rule | the intervals that the rule keeps | coverage at least .925 by the lower 99% limit, the floor of `cumulative-bound-rate`. Pilot .942 on 189 fits |
| N | default bound, a0 = -.9 | share withheld, coverage | withheld in at most .01 of fits, coverage at least .935 by the lower 99% limit. Pilot .968 |
| B1, B2 | `BlipProjection`, two folds, bound .25 and default, coefficient of W at the first visit | the control and the withheld share; then coverage | as C and W; as N. Pilot .830 and .950 |

**Sizing.** With exact 99% limits, a cell at true coverage .95 clears .935 with probability .81 at 3,000 draws, .975 at 5,000 and .99 at 6,000. A cell at .942 clears .925 with .87 at 3,000 kept fits, .96 at 4,000 and .996 at 6,000. So the S, N and B2 cells take about 6,000 draws, and cell E about 10,000, of which about 63% are kept. The controls need far fewer. The pilot measures 2,000 draws of each cell, and the design test computes the joint pass probability, which must reach .90. No gate moves after the pilot.

**Cost.** .25 CPU-seconds a fit for `LTMLE`, .5 for the blip. Eight fits at about 6,000 draws, and E at about 10,000, is 6 to 8 CPU-hours with the pilot. It runs in a cloud session.

**Comparator.** None. R `ltmle` ships no such rule.

**Registered studies.** None is expected to rerun. The census found no fit of `hazard-msm`, `blip-projection` or `projection-thin-cells` that meets the rule. Before the first code change the implementer runs it, at 20 draws a cell, on every other study with a longitudinal `msm=` (`grep -rl "msm=" tests/studies`), among them `few-cluster-longitudinal-msm`, whose clipped fits already leave their floors. A gated cell with a withheld fit comes back to this plan.

**Support rows.** No row or label is added. The rows of working models and blips (G19, G20, G24.msm, G44.law_m, G60, G62.msm and the blip rows) keep their keys, because a status withholds beside any label.

## 6. Plots and assessment

No estimator, engine, target or option is added, so no kind joins `KINDS` or the plot matrix. A withheld coefficient already exists there (`few_deciding_units_plugin` of X319), and test 9 draws a mixed fit. `assess()` reports the status record's note. The truncation curve is the one operation whose output changes: a coefficient's row has no interval at a bound that clips.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md:168`: a fit with `msm=` now reads the status, and which plans count.
- `docs/technical-reference/blip-projections.md:398-404`: the paragraph that says a coefficient does not read it.
- `docs/technical-reference/inference.md:1229`: the row of the status.
- `docs/user-guide/longitudinal-estimators.md`: what to do about a withheld coefficient: lower the bound, or take the rare plan out of the model.
- The status record's `plain_reason` and `reason` (`src/cleverly/_inference_status.py:1391`) say "a regimen's scored rows". They add "that the estimate reads".
- An evidence page for the study, and the release notes. `python -m tests.docs_impact` lists the rest.
- The roadmap: the X54 section names this gap if S-l3's page does. F33 is unchanged.

## 8. Order of work

1. Wait for PR 1316 (X319) and for X54's S-l3 PR: both edit `_msm_estimates`, and S-l3 holds the code that this row replaces.
2. Repeat the first table of the results on main, then the census.
3. Code and tests 1 to 12.
4. Implementation review, then one independent review of the finished change.
5. Pilot, design review, declaration, run, registration, docs review, PR.

X330 splits the support registry and may land first. This row adds no support row, so it conflicts only in the study's registration.

## 9. Open questions

None needs an answer before the code. One choice is worth stating: log and logit models lose more intervals than they must, because their coefficients read every plan a little. Recommended: accept it. The tried ways to spare them kept intervals that cover .88.
