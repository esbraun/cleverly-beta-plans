# X99 sources

Rev 1, 2026-11-29

Source audit for roadmap X99 (a): a targeted or efficient-influence-curve construction for the
blip at node $t$ as a projection on declared history features. This file holds what the X99 row
thread read first-hand in the cloud on 2026-11-29, the route those readings point to, and what is
still unread. From the cloud, bepress (`biostats.bepress.com` PDFs), PMC, Europe PMC, core.ac.uk
search and De Gruyter return 403 or a challenge page. The six readings that decide the route went
to the local research thread (request `rows/X99/source-request.md`, copied to `/mnt/project-files/x99/`). They land as
`rows/X99/sources-local.md`. Until then the route below is not sourced and the plan does not
treat it as sourced.

| id | source | version read | status |
| --- | --- | --- | --- |
| [VJ] | Vansteelandt and Joffe, "Structural nested models and g-estimation: the partially realized promise", *Statistical Science* 29(4), 707-731 (2014), doi 10.1214/14-STS493 | arXiv:1503.01589v1, the IMS reprint (published typesetting and pagination) | read, sections 5.1, 6.1, 9 |
| [LS] | Lewis and Syrgkanis, "Double/debiased machine learning for dynamic treatment effects via g-estimation" (2021) | arXiv:2002.07285v5 (17 Jun 2021); the package already cites it for `StructuralNestedMean` | read, sections 3 to 5 |
| [HA1] | van der Laan, Petersen and Joffe (2005), "History-adjusted marginal structural models and statically-optimal dynamic treatment regimens", *Int J Biostat* 1(1), Art. 4, doi 10.2202/1557-4679.1003 | not read (blocked) | local request item 1 |
| [HA2] | Petersen and van der Laan, "History-adjusted marginal structural models: optimal treatment strategies", UC Berkeley Biostatistics WP 175 | not read (blocked) | local request item 2 |
| [ZLV] | Zheng, Luo and van der Laan (2018), "Marginal structural models with counterfactual effect modifiers", *Int J Biostat* 14(1), doi 10.1515/ijb-2018-0039 | not read (blocked) | local request item 3 |
| [PD] | Petersen, Deeks, Martin and van der Laan (2007), *Am J Epidemiol* 166(9), doi 10.1093/aje/kwm232 | not read (blocked) | local request item 4 |
| [RHR] | Robins, Hernán and Rotnitzky (2007), invited commentary, *Am J Epidemiol* 166(9), doi 10.1093/aje/kwm231 | not read (blocked) | local request item 5 |
| [P14] | Petersen, Schwab, Gruber, Blaser, Schomaker and van der Laan (2014), *J Causal Inference* 2(2), 147-185, doi 10.1515/jci-2013-0007 | read earlier for cleverly (publisher's PDF; `docs/references.md` line 899 records the locators) | local request item 6 asks the two points X99 needs |

Searched and found nothing more on point (arXiv listing queries on "structural nested" with
"targeted" or "efficient", "blip" with "influence function", "history-adjusted"; Crossref
bibliographic queries on the same; one web search each). Not read, so not citable: Robins (2004)
"Optimal structural nested models for optimal sequential decisions"; Neugebauer and van der Laan
(2007) beyond what the package already cites; Boruvka et al. (2018) and the causal-excursion
literature (its effects hold later treatment at the observed policy, not at the reference, so it
is a different estimand).

## [VJ] Vansteelandt and Joffe (2014)

- **Blip with later treatment at the reference** (section 5.1, p. 713). An SNMM for the
  end-of-study outcome models
  $g\{E(Y^{\bar a_m, 0} \mid \bar L_m = \bar l_m, \bar A_m = \bar a_m)\} -
  g\{E(Y^{\bar a_{m-1}, 0} \mid \bar L_m = \bar l_m, \bar A_m = \bar a_m)\} =
  \gamma^*_m(\bar l_m, \bar a_m; \psi^*)$, a known function with
  $\gamma^*_m(\bar l_m, \bar a_{m-1}, 0; \psi) = 0$. The conditioning set includes $A_m$, so the
  blip is an effect in those who received $a_m$ ("effect of treatment on the treated" generalized,
  p. 713).
- **The parameter is a model parameter.** $\psi^*$ indexes a restricted model; nothing in [VJ]
  defines it when $\gamma^*_m$ is misspecified. Section 9 (p. 723) contrasts SNMs, which "encode
  all possible causal contrasts" when saturated, with MSMs that "average the effects across
  (time-varying) covariates".
- **Sequential ignorability** (32), p. 718: $A_m \perp Y^{\bar a_{m-1}, 0}_{m+1} \mid \bar L_m,
  \bar A_{m-1} = \bar a_{m-1}$. With (24) it gives
  $E\{U_m(\psi^*) \mid \bar L_m, \bar A_m\} = E\{U_m(\psi^*) \mid \bar L_m, \bar A_{m-1}\}$
  (p. 718). So under sequential ignorability the blip does not depend on whether $A_m$ is in the
  conditioning set: $\gamma_m(\bar l_m, \bar a_m) = E(Y^{\bar a_m, 0} - Y^{\bar a_{m-1}, 0}
  \mid \bar L_m = \bar l_m, \bar A_{m-1} = \bar a_{m-1})$. This is the step that lets a
  conditional mean of the observed history before $A_m$ carry the blip.
- **G-estimation** (33), p. 718, and its double robustness (p. 719): consistent when the SNM and
  either the treatment model or the model for $E\{U_m(\psi^*) \mid \bar L_m, \bar A_{m-1}\}$ is
  right. Locally efficient index $d_m = E(\partial U_m(\psi^*)/\partial\psi \mid \bar L_m,
  \bar A_m)$ under homoscedasticity (p. 718). Not a targeted estimator, and not defined off the
  model.

## [LS] Lewis and Syrgkanis (2021)

- **Blip** (section 3, p. 16): $\gamma_t(\bar x_t, \bar\tau_t) = E[Y^{(\bar\tau_t, \pi_{t+1})} -
  Y^{(\bar\tau_{t-1}, 0, \pi_{t+1})} \mid \bar T_t = \bar\tau_t, \bar X_t = \bar x_t]$. With the
  all-zero continuation this is the X99 blip.
- **Assumption 2** (p. 17): linear blips $\gamma_t = \psi_t'\phi_t(\bar x_t, \bar\tau_t)$ with
  $\phi_t(\bar x_t, (\bar\tau_{t-1}, 0)) = 0$, and "for some true $\psi_t^*$" the model holds. The
  orthogonal moments (section 4) and the heterogeneous extension (section 5, Algorithm 4) identify
  $\psi^*$ under that assumption. Nothing defines the target when the linear blip is wrong.
- [LS] is what `StructuralNestedMean` implements (`src/cleverly/longitudinal/structural.py:1-26`
  at `0950da67`). It is the comparator of X99 (b) where the blip model holds, never the base
  result of (a).

## The route these readings point to (not yet sourced)

[VJ] and [LS] target the coefficients of a correct blip model, the smaller claim the roadmap names.
Neither defines a projection, and neither is targeted. The route that would give the roadmap's
projection with a TMLE is the history-adjusted MSM of [HA1]: a working model for
$E[Y^{(\bar A_{t-1}, a, 0)} \mid H_t]$, where $H_t$ is the history before $A_t$, as a projection.
Fixing $t$ and treating $H_t$ as the baseline makes it an ordinary longitudinal working MSM over
the regimens "$a$ at node $t$, the reference afterwards" on the nodes $t, \dots, K$. The shipped
`LTMLE(msm=...)` already estimates that MSM by the pooled TMLE of [P14]
(`src/cleverly/longitudinal/msm.py:1-80` at `0950da67`). The sketch, to be checked against
[HA1], [HA2], [ZLV] and [P14] when the local readings land:

- $\mu_t(h, a) = E[Y(\bar A_{t-1}, a, \underline 0) \mid H_t = h]$ is identified by the backward
  sequential regression from $K$ to $t$ under the regimen ($a$ at $t$, $0$ after), with the
  natural treatment before $t$ already in $h$.
- Under sequential ignorability at node $t$ ([VJ] (32)), the blip $\gamma_t(h, a)$ equals
  $\mu_t(h, a) - \mu_t(h, 0)$, whether or not $A_t$ is conditioned on.
- With a known weight $w(H_t)$ and declared features $\phi(H_t)$, the target
  $\beta_t = \arg\min_\beta E[w(H_t)\{\mu_t(H_t, 1) - \mu_t(H_t, 0) - \beta'\phi(H_t)\}^2]$ is the
  identity-link working MSM $m(a, H_t) = \alpha'\phi(H_t) + a\,\beta'\phi(H_t)$ over the two cells
  with $h(a, H_t) = w(H_t)$. The two cells decouple, so $\beta_t$ is the projection of the blip on
  $\phi$ exactly, defined whether or not the blip is linear in $\phi$.
- Its influence curve would be $M^{-1} w\phi\,[\,\mu_t(H_t,1) - \mu_t(H_t,0) - \beta_t'\phi +
  \sum_{s \ge t} \{\text{node-}s\text{ residual terms of cell } 1\} - \sum_{s \ge t}
  \{\text{those of cell } 0\}\,]$, with $M = E[w\phi\phi']$. The node-$s$ terms for $s > t$ are the
  "later-node terms" the roadmap's mutation control drops.

Questions the local readings must settle: whether [HA1] defines this parameter as a projection and
gives this influence curve; whether [ZLV] or any other source gives a TMLE for it (or only for
counterfactual modifiers); and whether [P14] lets the modifier be a function of a baseline whose
full value the Q regressions condition on.
