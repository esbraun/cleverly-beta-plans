# X39 plan: longitudinal evidence over three to five decisions (rev 2)

Row: roadmap B1, `docs/roadmap.md:652-670` at cleverly-tmle `bb7a0ce`. Owner: cloud session qy2g99,
branch `claude/project-thread-qy2g99` in both repos. Rev 1 written 2026-10-14; rev 2 written
2026-10-14 against `X39-plan-review.md` (plans `980376a`). Every code anchor is at `bb7a0ce` unless a
line says otherwise. Rev 1 is kept byte for byte at `_x39/X39-plan-rev1.md`.

The row is evidence. It registers three studies over 3, 4 and 5 decision nodes, for `LTMLE` and
`SDR`, with censoring and support loss that grows over time. It changes `src/` only where a study
or a witness exposes a defect (section 3.1 found none by probe). A defect found later is fixed in
this row, and the affected study is regenerated in the same PR.

## Review remediation (rev 2)

Every number below comes from a script in `_x39/` run in this session with
`/home/claude/cleverly-tmle/.venv/bin/python`; the commands are in section 9.

| finding | what changed | where |
| --- | --- | --- |
| B1 MSM pairs two estimands | `ltmleMSM` fits a weighted quasibinomial projection (`ltmle` 1.3-0 `R/ltmle.R:1018`, `FitPooledMSM`, `family=quasibinomial()`, `weights=weight.vec`; Petersen et al. 2014, Section 2.3, pages 153-154, and Section 3.4, page 159), not `cleverly`'s identity-link least-squares projection. `ltmleMSM` is gone. The R side is the shipped fixed projection of six per-plan R `ltmle` fits with their joint influence curves (`tests/canonical/ltmle_msm/run_study.R` pattern), identity link, unit weights. The pair is labelled "different estimator of a shared target" (pooled MSM fluctuation against projected per-plan TMLEs), read under margins only, and excluded from G-P | 1.1, 3.4, 5.4 |
| B2 calibration n chosen from the gated statistic | n and the law now come from an exact-law criterion declared before any pilot: $\sqrt{(\kappa-1)/n} \le 0.25$ for every gated or primary quantity, with $\kappa$ the exact influence-curve kurtosis, plus an exact support check. No SE-ratio pilot reading can move n or the law. The realistic three-level law cannot reach that regime at any n a container holds (static `high` at K = 5 needs 4.2 million rows). Gated cells therefore use, per arm count, the most support-depleted law on a declared grid that meets the criterion at n at most 64,000; the realistic three-level law becomes a reporting family read against an exact-law prediction. The oracle-curve check shows what the criterion buys: an ideal linear estimator reads an SE ratio of 0.989 at the criterion n and 0.43 on the realistic law at n = 4,000, where the rev-1 pilot read 0.468 | 5.1, 5.2, 5.3, 5.6, Q5 |
| M3 `9996b04` breaks the `lmtp_tmle` adapters | decided now: pin `9996b04` with two new 9996b04-specific adapters that never read `fits`, guard its new `data.table` structure, and publish R's `initial_estimate` as missing with a declared reason. No X39 gate reads R's initial. G0 tests this design. The `rbind_depth` concern is struck | 3.2, 3.4, 5.5, Q2 |
| M4 positives and primary rows not sized | every positive (bias, primary truth row, band, overfitting, power, ladder rung) has a closed-form pass probability as a function of its true bias or coverage and R (`sizing2.py`), and the design test evaluates it from a pilot on the declared law at the declared n against a declared floor. The 0.99 sentence is corrected (a 0.15 SD bias passes with 0.72 at R = 1,000). Primary rows run at the criterion n | 5.3, 5.4 |
| M5 mechanism mutations blind with saturated learners | every mechanism-side mutation runs with the misspecified GLM and the known mechanism, where the unmutated exact-law estimate equals the truth with a nonzero update. Each asserts the estimate moves above its floor and the curve departs from the longhand curve at the fit's own regressions. The design test records each exact shift | 4.2 |
| M6 checkpoints not on main | RM39b2 (TRACKER row 0, IN PROGRESS) is a hard dependency of the property modules (step 4b), the declaration (7) and the cloud property phase (8) | 3.3, 7 |
| M7 support criterion and `g_bounds` | the criterion is an exact minimum over the followed support. Every gated, primary and bias cell uses `g_bounds=(1e-8, 1)` on both sides, and the design test asserts that no followed path's cumulative probability is below 100 times that bound, so the binding share is exactly zero. Per-cell bounds are tabled. Pilot readings are labelled non-declared-law readings | 5.1, 5.6 |
| M8 pooled unlike cells | the sizing pilot draws one independent replicate stream per gated arm, pools only arms of one regime (study, arm count, K, folds, n), and uses the per-arm predictive form when $\tau_{80} > 0$. R = 6,000 is no longer quoted as derived for K = 5; provisional R is 10,000 to 12,000 | 5.3 |
| M9 locators | rev 2 cites the first-hand source checks of `X39-sources.md` (papers read on the user's machine). Node-wise robustness: Rotnitzky, Robins & Babino (2017), Section 4.7.1, Lemma 2(i), Equation (34), pages 33-35, and Luedtke et al. (2017), Section 2, Definition 2, and Section 4, Theorem 2. The LTMLE published form is Díaz et al. Lemma 2 (v4 page 22, "$\tau+1$ multiply robust", one switch point). van der Laan & Gruber Theorem 2 (page 13) is cited only as global double robustness. Interval rates: Díaz et al. Theorem 3 (v4 page 22) and Theorem 4 (page 25, with $\check m^\dagger_t$ defined on page 24); Luedtke et al. Remark 8 (pages 18-19). The remainder display uses $\tilde Q^A_t$ and is marked a derivation. No "to verify" marker remains | 2.1, 2.3, 2.5, Q1 |
| m10 `mix` not explained by heavy weights | step 3 depends on step 2. The design test publishes, per gated arm, SD against $\sigma_\infty$ and mean SE against $\sigma_\infty$ | 5.3, 7 |
| m11 G-P floor and scope | G-P reads RMS(diff) $\le \max(0.01\,\mathrm{RMS(move)}, 10^{-6})$, only for estimands whose design-test move exceeds $10^{-4}$; the design test lists the excluded ones | 5.4 |
| m12 noise control direction, power SD | corrected: the noise-control ratio is $(1+\sigma^2_{\mathrm{eff}}/\sigma^2_\infty)^{-1/2} \ge 1/\sqrt2$ and rises with inefficiency. Both it and power use the exact $\sigma_\infty$ of the declared GLM | 5.3 |
| m13 empty cells | confirmed and worse than stated: at K = 5 a saturated cell-mean regression meets an empty cell with probability near 1 at every n up to 64,000 (`emptycells.log`). The "correct outcome" arms at K = 4 and 5 use a declared oracle-regression learner; K = 3 keeps saturated cell means at n = 8,000, where the bound is 0.003 | 4.1, 5.2 |
| m14 probe law misnamed | corrected: `fitprobe.log` used `law.draw` defaults $(s, c_0) = (0.35, 3.0)$ | 3.1 |
| m15 categorical SDR only at K = 5 | S3 calibrates both arm counts at K = 3, 4 and 5 | 5.2, 5.3 |
| m16 leakage and covariance contrast | `crossfit_overfitting` runs on `policy_vs_ref`. The covariance control moves to the stochastic pair `policy_vs_policylast`, because the exact law shows the rev-1 pair carries no covariance: corr(`switch`, `always`) is 0.005 to 0.011 at every K and arm count, inflation 1.003. The new pair has corr 0.53 to 0.58 and inflation 1.39 to 1.45 | 4.2, 5.2, Q7 |
| m17 two-node statements missed | `tests/e2e/test_ltmle.py:236`, `evidence.md:378` and `:380` added | 6 |
| m18 order | step 3 depends on step 2 | 7 |
| new | the rev-1 power cell `switch_vs_always` would need about 465,000 rows (effect 0.025, $\sigma_{\mathrm{eff}} = 5.18$). Power moves to `policy_vs_policylast` | 5.2, 5.3 |
| new | at K = 5 with three levels, the default bound (0.01, 1) binds on every followed path of every plan of the declared law. The pages state it and `support_loss` measures it | 5.1, 6 |

## 0. Sources read

| source | locator | what it gives | read how |
| --- | --- | --- | --- |
| `docs/roadmap.md` | 652-670 (X39), 212-216 (milestones), 276-288 ("first beta is ready"), 328-461 (Eligibility, routes, statuses), 461-475 (Definition of done) | the row text, its acceptance, the B1 role, and the bullets this row closes | first-hand |
| `docs/development/method-benchmarking.md` | 165-178 (cross-fitting survey; 173 is the `lmtp` row), 205-208 (one `reference` per study record) | the comparator boundary, and the reason the row needs three studies | first-hand |
| `X39-sources.md` (plans) | items 1-6 | first-hand locators for Díaz et al. (arXiv v4), van der Laan & Gruber (2012), Rotnitzky et al. (2017), Luedtke et al. (2017), Petersen et al. (2014) and `ltmle` 1.3-0 source | read on the user's machine by a local research session and relayed by the coordinator, 2026-10-14. Section 2 cites these locators |
| `docs/references.md` | 661-727 (Díaz, Williams, Hoffman & Schenck 2023: 672 Theorem 3, 715 "same rates" remark), 728-741 (Luedtke et al. 2017; Rotnitzky, Robins & Babino 2017, Lemma 2 at 737), 781-782 (van der Laan & Gruber 2012; Petersen et al. 2014) | the theory locators the shipped pages already rest on | first-hand for the repository entries. This container could not reach the papers (proxy 403 on arXiv, bepress, Europe PMC, PMC, Wayback). Where `X39-sources.md` covers a claim, section 2 cites its locator; elsewhere it cites `docs/references.md`; every derivation is marked as one |
| `docs/technical-reference/longitudinal-tmle.md` | 36-146, 212-348, 730-832, 909-1031 (SDR contract 979-991; rate row 983), 1296-1312 | the shipped constructions and the pages that change | first-hand |
| `docs/technical-reference/evidence.md` | 362-383 | the instrument rows that gain a K-node oracle | first-hand |
| `.../method-evidence/sequentially-doubly-robust-estimation.md`, `.../ordinary-longitudinal-msm-projection.md:7-8` | Limits; the projection label | the two-node limit, and the MSM pairing precedent | first-hand |
| `tests/canonical/ltmle_msm/run_study.R` | whole file | the shipped fixed projection of per-plan R `ltmle` fits (B1) | first-hand |
| `tests/canonical/lmtp_crossfit_adapter.R`, `lmtp_policy_adapter.R`, `lmtp_sdr_adapter.R` | 105-114, 188-255; 150-175; 93-122 | where the adapters read `fits` (M3) | first-hand |
| `tests/canonical/regenerate.py`, `tests/studies/evidence/registry.py:25-62`, `property_verdicts.py:290-320, 1280-1287` | the one-`n`-per-record primary phase; `Margins`; the root-n and overfitting verdicts | first-hand |
| `RM39b2-plan.md` (plans) | 1-30, 150-200, 395-404 | the `fit_properties` API and property checkpoints (M6) | first-hand |
| `TRACKER.md` (plans) | row 0, row 12b, row 20, log 2026-10-14 (X19 R container killed at n = 96,000) | dependency states; the R-side memory evidence behind $N_{\max}$ | first-hand |
| `LINEAR-REMAINDER-AUDIT.md`, `PLAN-SCREEN-LINEAR-REMAINDER.md` (plans) | pattern section and LTMLE row; X4 row (19, 138-158) | the remainder test and existing verdicts | first-hand |
| R `lmtp` at `f04a2b4` and `9996b04` | `R/tmle.R`, `R/sdr.R`, `R/estimators.R`, `R/theta.R`, `R/utils.R`, `R/make_folds.R`, `R/sl.R` (raw.githubusercontent.com) | the audit of section 5.5 | first-hand. Copies: `_x39/lmtp/`, `_x39/review/lmtp/` |
| rev-2 exact-law scripts (planner scratch) | `_x39/exactcrit.py`, `lawscan.py`, `oraclecurve.py`, `emptycells.py`, `sizing2.py`, `sizing3.py`, `timing.py`, `mem.py` and their `.log` files | every rev-2 number | run in this session; none fits the estimator on a declared law |
| rev-1 pilot | `_x39/pilot.py`, `law.py`, `pilot_*.jsonl`, `analyze.py`, `sizing.py` | non-declared-law readings at n = 4,000 and 8,000 | run in the rev-1 session |

## 1. Scope

### 1.1 What ships

| item | content |
| --- | --- |
| oracle | `tests/discrete_law_longitudinal_horizon.py`: one finite law family indexed by K in {3, 4, 5}, the arm count m in {2, 3}, and the law parameters $(B, s, c_0)$ of section 5.1. It enumerates the g-formula, writes the efficient influence function longhand, and computes the section 5.1 diagnostics. It imports nothing from `cleverly` (`tests/unit/test_oracle_independence.py`) |
| estimator side | `tests/longitudinal_horizon_plans.py`: the plans as `DynamicRegimen` and `Stochastic` nodes |
| exact-law witnesses | section 4 |
| study `long-horizon-ltmle` | ordinary `LTMLE`, binary nodes, K = 3, 4, 5, with an MSM scenario; R `ltmle` 1.3-0 reference (per-plan fits; the MSM scenario projects six of them) |
| study `long-horizon-categorical-ltmle` | `LTMLE`, three-level nodes and a binary known-stochastic scenario, ordinary and five-fold cross-fitted; R `lmtp` at `9996b04` through new 9996b04 adapters |
| study `long-horizon-sdr` | `SDR`, binary and three-level nodes at K = 3, 4, 5, ordinary and five-fold cross-fitted; R `lmtp` at `9996b04` |
| comparator audit | the `9996b04` verdict of section 5.5, recorded in `docs/development/method-benchmarking.md` |
| docs | section 6. The row leaves `docs/roadmap.md` |

### 1.2 What is refused, and with which text

The probes of section 3.1 show that `LTMLE` and `SDR` accept every composition the row names. The
row adds no new refusal. Three existing refusals stay, and two gain a pre-fit test at K = 4 or 5:

| request | refusal | anchor | X39 test |
| --- | --- | --- | --- |
| an odds tilt node on `SDR` | `SDR_TILT_REFUSAL` (`CapabilityError`) | `src/cleverly/longitudinal/estimator.py:4271-4293` | `test_long_horizon_refusals.py::test_sdr_tilt_at_node_five_refuses_before_any_learner` |
| `alpha`, `max_iter`, `tol` on `SDR` | `SDR_NO_FLUCTUATION` (`TypeError`) | `estimator.py:213-214`, `4241-4243` | not new |
| a callable rule without `rule_kind="known"` | `refuse_regimen_rules` (`CapabilityError`) | `src/cleverly/longitudinal/regimen.py:1186` | `test_long_horizon_refusals.py::test_an_undeclared_rule_at_node_four_refuses` |

No interval is withheld by this row. Section 2.5 states where an interval is supported and where it
is a reporting reading.

### 1.3 Out of scope

| item | reason | where it lives |
| --- | --- | --- |
| survival and competing-risk curves over 3 to 5 nodes | the row names end-of-study laws (`roadmap.md:654`) | X14, X32. Q4 |
| repeated fold draws | X46 (`roadmap.md:792-806`) reuses the X39 laws | X46 |
| a long-panel input | X38 (`roadmap.md:625-650`) | X38 |
| continuous nodes and MTPs over K nodes | X40 (`roadmap.md:672-704`) | X40 |
| learned (data-adaptive) policies | X11, F27 | future grid |
| re-pointing the shipped two-node `lmtp` studies to `9996b04` | no result-determining change touches them | Q3 |

## 2. Theory

### 2.1 Estimand and identification

Write the observed trajectory as
$O = (L_1, A_1, C_1, L_2, A_2, C_2, \dots, L_K, A_K, C_K, Y)$, with $L_1 = W$ the baseline and
$H_t = (\bar L_t, \bar A_{t-1})$ the history before $A_t$. $C_t = 1$ means the unit is still
observed after node $t$. A plan is a sequence of node interventions $q_t(a \mid H_t)$: an
indicator for a static label or a known rule $d_t(H_t)$, or a known density for a stochastic node.
Each plan also sets $C_t = 1$. The estimand is $\psi(q) = E[Y^{q}]$ for $K \in \{3, 4, 5\}$, and
contrasts $\psi(q) - \psi(q')$ between plans.

Identification needs sequential exchangeability of $(A_t, C_t)$ given $H_t$, consistency, and
positivity: $q_t(a \mid H_t) > 0$ implies $g_t(a \mid H_t)\,c_t(H_t, a) > 0$. Then

$$\bar Q_{K+1} = Y, \qquad
\bar Q_t(H_t) = \sum_a q_t(a \mid H_t)\, E[\bar Q_{t+1} \mid A_t = a, C_t = 1, H_t], \qquad
\psi = E[\bar Q_1(W)].$$

This is the sequential regression of Bang and Robins (2005) and of van der Laan and Gruber (2012).
In Díaz et al. (2023), arXiv 2006.01366v4 numbering (`X39-sources.md` item 1; the JASA numbering is inferred from the supplement's matching headings and not verified), identification is Section 3 (page 11): positivity
"if $(a_t, h_t) \in \mathrm{supp}\{A_t, H_t\}$ then $(d(a_t, h_t), h_t) \in \mathrm{supp}\{A_t,
H_t\}$", and sequential randomization as Assumptions 2 and 3. Censoring is part of $A_t$ there
(page 11; page 12 writes $A_t = (A_{1,t}, A_{2,t})$ and the intervention $(d\{\cdot\}, 1)$), so the
$C_t$ conditions above are that paper's conditions with the censoring component written apart.
The published Section 2, page 849, admits the known randomizer of a stochastic node (per
`docs/references.md:688-694`). A fixed K is a fixed finite composition, so 3, 4 and 5 nodes need
no new argument. Known stochastic categorical nodes are the "finite categorical sum" standard step
inside each node, with the chain rule over nodes (`roadmap.md:378`), as the shipped two-node path
states (`longitudinal-tmle.md:212-348`).

### 2.2 Influence curve

With $r_s = q_s(A_s \mid H_s)\,1\{C_s = 1\} / \{g_s(A_s \mid H_s)\, c_s(H_s, A_s)\}$ and
$R_t = \prod_{s \le t} r_s$,

$$D^*(O) = \sum_{t=1}^{K} R_t \bigl\{\bar Q_{t+1} - \bar Q^A_t(A_t, H_t)\bigr\} + \bar Q_1(W) - \psi,$$

where $\bar Q^A_t(a, H_t) = E[\bar Q_{t+1} \mid A_t = a, C_t = 1, H_t]$. A contrast has the
difference of the two curves (linearity), and a pair of plans has the stacked covariance (the
fixed-dimension stack, `roadmap.md:374`). An MSM over declared plans is the fixed full-rank
projection (`roadmap.md:379`). The SDR curve is $w(\varphi_1 - \hat\psi)$ of the transform
(`src/cleverly/longitudinal/sdr.py:1-30`), which equals $D^*$ at the truth.

### 2.3 Remainder, and the linear-remainder test

For LTMLE, write $\hat R_t$ for the estimated cumulative ratio and
$\tilde Q^A_t = E_0[\hat{\bar Q}_{t+1} \mid A_t, H_t, C_t = 1]$ for the true regression of the
*estimated* next-node value. Conditioning each node term on $(A_t, H_t, C_t = 1)$ and telescoping
$P_0[R_{0,t}(\tilde Q^A_t - \hat{\bar Q}{}^A_t)]$ over $t$ gives the exact identity

$$\Psi(\hat P) - \psi_0 = -P_0 D^*(\hat P) + \sum_{t=1}^{K} P_0\bigl[(\hat R_t - R_{0,t})\,(\tilde Q^A_t - \hat{\bar Q}{}^A_t)\bigr].$$

This display is a derivation. van der Laan and Gruber (2012) do not write the remainder as a sum of
terms (`docs/references.md:781`). Because
$\tilde Q^A_t - \hat{\bar Q}{}^A_t = (\tilde Q^A_t - \bar Q^A_{0,t}) + (\bar Q^A_{0,t} - \hat{\bar Q}{}^A_t)$
and the first bracket is the conditional mean of the next-node error, each term is a product of a
cumulative-ratio error and outcome-regression errors at nodes $t$ and $t+1$. So
$\sum_t \lVert \hat r_t - r_t\rVert\,\lVert \hat m_t - m_t\rVert = o_P(n^{-1/2})$ suffices. This is
the hypothesis of Theorem 3 of Díaz et al. (2023), arXiv 2006.01366v4 numbering (`X39-sources.md` item 1; the JASA numbering is inferred from the supplement's matching headings and not verified), page 22: "Assume that
$\sum_{t=1}^\tau \lVert \hat r_t - r_t\rVert\,\lVert \tilde m_t - m_t\rVert = o_P(n^{-1/2})$ and that
$P\{r_t < c\} = P\{\hat r_t < c\} = 1$ for some $c < \infty$", with limit variance
$\mathrm{Var}\,\varphi_1$. For SDR, Theorem 4 (page 25) has the same form against
$\check m^\dagger_t = E[\varphi_{t+1}(Z; \check\eta_t) \mid A_t, H_t]$ (page 24), the true regression of
the estimated next-node pseudo-outcome, and Lemma 3, Equation (8), page 25, bounds the remainder by
$\sum_t \lVert \hat r_t - r_t\rVert\,\lVert \check m_t - \check m^\dagger_t\rVert$. The shipped SDR
contract states the same product (`longitudinal-tmle.md:983`).

**Linear-remainder verdict: not exposed.** The test of `LINEAR-REMAINDER-AUDIT.md` asks whether a
regression or mechanism is fitted on an estimated index. Every node regression fits a generated
outcome on $(H_t, A_t)$, never on $\hat g$ or on a fitted $\bar Q$ index
(`src/cleverly/longitudinal/sequential.py:1639` `_fit_node_regression`). A known stochastic node
integrates the fitted per-arm regression against the declared $q_t$, a fixed function. A dynamic
node stratifies on followers of a declared rule. The pooled cross-fitted fluctuation is a
one-dimensional parameter per node: Section 5.2, Step 3 (v4 pages 20-21) fits "a generalized linear
model of the pseudo-outcome ... with only an intercept term, an offset ... and weights
$\omega_{t,i}$, using all the data points in the sample" (`X39-sources.md` item 1b). K changes the number of product terms, not their form. The SDR
screen reached the same verdict (`PLAN-SCREEN-LINEAR-REMAINDER.md:19`). Two cases get a sentence
each on the pages:

- **A bound that binds.** `g_bounds` replaces a cumulative product below the bound, and the
  bounded ratio acts as a misspecified ratio on those paths (`sdr.py:26-31`). The remainder keeps
  the product form. The term does not vanish when both factors are wrong; it is not linear.
  `support_loss` measures it (section 5.2).
- **A known mechanism.** With $\hat R_t = R_{0,t}$ every term is zero for any outcome learner (the
  H2 case of the audit). The studies still carry estimated-mechanism cells (`learned_mechanism`)
  because the product term then is not zero.

### 2.4 Positivity that weakens over time

The variance bound contains $E[R_t^2 \,\mathrm{Var}(\bar Q_{t+1} \mid \cdot)]$, which grows like the
inverse of the cumulative follow probability. At K = 5 that probability is a product of five
treatment factors and five retention factors. The finite-sample consequence is set by the tail of
$D^*$, not by its variance alone: the plug-in variance has relative SD $\sqrt{(\kappa-1)/n}$ with
$\kappa = E D^{*4}/\sigma^4$. On the rev-1 pilot law the three-level static plan `high` at K = 5 has
$\kappa = 263{,}901$ (`ec_5_3_pilot.log`). An ideal linear estimator with the exact curve then
reads an SE ratio of 0.428 at n = 4,000 (`oc_R3.log`), and the rev-1 pilot's fitted estimator read
0.468. The shortfall is a property of the law. Section 5.1 turns this into the criterion that fixes
n and the law.

### 2.5 Consistency conditions and interval conditions

Each evidence page carries this table, in its own estimator's rows. It is the "states the
conditions for consistency apart from the conditions for valid intervals" clause of the row.

| estimator, configuration | consistency | valid Wald interval |
| --- | --- | --- |
| `LTMLE`, any K, in sample | published form: for some switch point $k$, the ratios are consistent at nodes $t \le k$ and the outcome regressions at nodes $t > k$ (Díaz et al., Lemma 2, v4 page 22, "$\tau+1$ multiply robust"). The section 2.3 identity gives the node-term form that contains it: at every node $t$, the cumulative ratio through $t$ is consistent, or the node-$t$ regression is consistent for $\tilde Q^A_t$ (a derivation). The same sum-of-node-terms structure is Rotnitzky, Robins & Babino (2017, arXiv v1, no published version), Section 4.7.1, Lemma 2(i), Equation (34), pages 33-35: "a sum of K terms. Each term is equal to 0 if either" nuisance at its node is right. Global double robustness only: van der Laan & Gruber (2012), Theorem 2, page 13 | both nuisances consistent with $\sum_t \lVert \hat r_t - r_t\rVert\lVert \hat m_t - m_t\rVert = o_P(n^{-1/2})$ (section 2.3), a Donsker-type class for the in-sample nuisances, and positivity bounded away from zero over the K nodes |
| `LTMLE`, known mechanism | always, for any outcome learner that converges to a fixed limit | the remainder is 0. The interval holds with the curve at the outcome limit (van der Laan & Gruber 2012, Section 4, page 19, per `docs/references.md:781`) |
| `LTMLE`, estimated parametric mechanism, correctly specified | as above | the curve omits the mechanism score projection; the interval is conservative (Petersen et al. 2014, Section 3.7, page 162, per `docs/references.md:782`) |
| `LTMLE`, cross-fitted, pooled update | as in sample | the product rate with bounded ratios, without the Donsker class (Díaz et al., Theorem 3, v4 page 22; published page 853 per `docs/references.md:672`) |
| `SDR`, in sample or training-fold cross-fit | at every node $t$, $\lVert \hat r_t - r_t\rVert = o_P(1)$ or $\lVert \check m_t - \check m^\dagger_t\rVert = o_P(1)$ (Díaz et al., Lemma 4, v4 page 25, "$2^\tau$-multiply robust consistency"); the sequential double robustness of Luedtke et al. (2017, arXiv v2), Section 2, Definition 2, and Section 4, Theorem 2. Lemma 4 gives no interval | the Theorem 4 rate product (v4 page 25), as the shipped contract states (`longitudinal-tmle.md:979-991`). Luedtke et al. state the interval rate condition in Remark 8 (pages 18-19), not as a theorem; in sample it adds their Donsker condition DC (`docs/references.md:730-734`) |
| either, `g_bounds` binds | consistent when the outcome regressions are consistent on the truncated paths | no interval claim on the bounded paths unless the outcome regressions are consistent at the product rate. `support_loss` is a reporting reading |

No configuration claims a multiply robust interval (`sequentially-doubly-robust-estimation.md`
Limits).

## 3. Code

### 3.1 Estimator gap check (probes)

The probes ran on the default law of `_x39/law.py`, $(s, c_0) = (0.35, 3.0)$, at n = 4,000
(`_x39/fitprobe.py:46` calls `law.draw(K, m, 4000, 7)` with the defaults; log `_x39/fitprobe.log`).
That law is neither the rev-1 pilot law nor a declared law.

| composition | `LTMLE` n_folds 1 / 5 | `SDR` n_folds 1 / 5 | evidence |
| --- | --- | --- | --- |
| K = 3 and 5, binary, censoring, static, dynamic rule at every node, known stochastic at every node | fits | fits | `fitprobe.log`: one replicate per setting; every estimate is within 3 reported SEs of the enumerated truth |
| K = 3 and 5, three levels, the same plans | fits | fits | same |
| `ate_regimen[mix vs low]`, a policy against a label | reported with the joint curve | reported | same |
| MSM over six duration plans at K = 5 | fits, simultaneous band on | fits | `msmprobe.py` |
| known probabilities through `treatment_probabilities=` and `censoring_probabilities=` | accepted | accepted | `data.py:343-356` |
| per-node support diagnostics | `diagnostics.support()`: followers, largest weight, effective n, truncated share, epsilon per node | the binding share per node (`sdr.py:26-31`) | `msmprobe.py` |

**No estimator gap.** The engine is K-generic: `node_factors` and `partial_weights` loop over
`data.n_times` (`sdr.py:133-209`); the recursion runs `for time in range(horizon, 0, -1)`
(`sdr.py:236`); `from_frame` reads K from the length of `treatment=` (`data.py:384`). A fit set
(four plans, K = 5, n = 8,000) costs 0.29 to 1.21 CPU seconds (`timing.log`) and raises peak RSS by
82 MB (`mem.log`).

### 3.2 Why the shipped study helpers do not extend as they stand

| helper | limit | what X39 does |
| --- | --- | --- |
| `KnownLongitudinalMechanism` (`tests/studies/canonical_ltmle.py:175-222`) | decodes by design width, two-node panel only | X39 passes probability columns through `treatment_probabilities=` and `censoring_probabilities=` (`data.py:343-356`) |
| `KnownCategoricalMechanism` (`tests/studies/categorical_longitudinal_common.py:144-200`) | the same, two-node three-level law | the same |
| `untargeted` (`canonical_ltmle.py:260-292`) | hard-codes two nodes | a K-node `untargeted_plugin(frame, plan, K)`: the full unfluctuated sequential regression |
| `regimen_initials` (`canonical_ltmle.py:304-320`) | `steps[0].initial` regresses the already targeted later node (rev-1 pilot: its bias matches the targeted fit's to two decimals on three of four plans) | not used for `targeting_necessity` |
| `ltmle_regimen_adapter.R:14-30`, `ltmle/run_study.R:10-31` | two nodes hard-coded | a new K-node runner (section 3.4) |
| `lmtp_crossfit_adapter.R`, `lmtp_policy_adapter.R` | pinned to `f04a2b4`; both read `regressions$fits` to rebuild R's unfluctuated plug-in (`lmtp_crossfit_adapter.R:188-241`, `lmtp_policy_adapter.R:163`). At `9996b04`, `R/tmle.R:51` stores `summary(fit, time, fold)` and line 100 returns `rbindlist(fits)`, so both stop | new `lmtp_9996b04_crossfit_adapter.R` and `lmtp_9996b04_policy_adapter.R` (section 3.4). The shipped adapters stay unchanged for the shipped studies |
| `lmtp_sdr_adapter.R` | passes `regressions$fits` to `theta_dr` only (lines 112-122); `R/sdr.R` and `R/theta.R` are identical across the two commits | reused unchanged at `9996b04` |

### 3.3 New Python modules

| file | content |
| --- | --- |
| `tests/discrete_law_longitudinal_horizon.py` | `conditionals(K, m, law)`, `support(K, m)`, `masses(K, m, law, outcome=None)`, `truth(K, m, plan)`, `eif(K, m, plan, law)` (longhand), `curve(K, m, plan, law, regressions)` (the longhand curve at given node regressions, for section 4.2), `diagnostics(K, m, plan, law)` ($\sigma$, $\kappa$, $n_\kappa$, minimum cumulative follow probability, node-K effective sample fraction, binding share under a bound), `oracle_regression(K, m, plan, law, t)`, `draw(K, m, n, seed, law)` with columns `g{t}_{a}` and `pc{t}`, `weighted_frame(K, m, law)`. Plans are tables over cell indices, as `tests/discrete_law_longitudinal.py:85-122` does. The rev-2 scripts `_x39/exactcrit.py` and `emptycells.py` are its prototypes |
| `tests/longitudinal_horizon_plans.py` | the estimator side of the plans |
| `tests/studies/long_horizon_common.py` | shared fits, `untargeted_plugin`, `independent_se`, rows (reusing `regimen_rows`, `canonical_ltmle.py:323-368`), the overfitting learners, `OracleRegression` (section 4.1), and `property_cells(study)` |
| `tests/studies/canonical_long_horizon_{ltmle,categorical_ltmle,sdr}.py` and `long_horizon_*_properties.py` | the three studies |
| `tests/unit/test_long_horizon_design.py` | the pre-declaration design test (sections 5.1 and 5.3) |
| `tests/unit/test_long_horizon_exact.py`, `test_long_horizon_mutations.py`, `test_long_horizon_refusals.py` | section 4 |

Each study module follows the shipped contracts: `draw_and_fit` returns `replication.PhaseResult`
(`tests/unit/test_study_drivers.py`); every R call is wrapped in `study_stage`; every R
`withCallingHandlers(warning=...)` raises `study_fatal_error`; each R runner's `chunk_lines` holds
several replicates. **The property modules are written against RM39b2's `fit_properties` and
`run_cells` (`RM39b2-plan.md` section 4.1-4.2) and its ambient checkpoint root, so a killed property
phase resumes (`RM39b2-plan.md:403-404`).** Each declares `FAILURE_BOUND = 0.01` under RM39b2's
`require_accounted` and its worst-case accounting, and `DERIVED_CELLS` for its controls. These
modules are step 4b and wait for the RM39b2 merge (section 7).

### 3.4 R runners and containers

| study | directory | image | runner and adapters |
| --- | --- | --- | --- |
| `long-horizon-ltmle` | `tests/canonical/long_horizon_ltmle/` | the shipped `cleverly-ltmle-reference:1.3-0` (`tests/canonical/ltmle/Dockerfile`), unchanged | new `long_horizon_ltmle_runner.R` and `ltmle_horizon_adapter.R`: K-node `abar` (static, rule), numeric `gform` from the law's probability columns, `Qform` per node, two calls per plan (targeted, then `gcomp=TRUE`). The MSM scenario fits each of the six duration plans with the same call and projects them with the joint influence curves, identity link and unit weights, as `ltmle_msm/run_study.R:42-63` does (there with weights 0.1 and 10). Settings matched to `cleverly`: `stratify=TRUE`, `variance.method="ic"`, `gbounds=c(1e-8, 1)`, initial Q clipped to `[1e-4, 0.9999]` on the R side (`ltmle` 1.3-0 clips every Q on the link scale at `R/ltmle.R:1824-1826`, and `gcomp=TRUE` skips the fluctuation at `R/ltmle.R:1147-1149`, `man/ltmle.Rd:119-120`, keeping the same bounds), `alpha=0.9995` on the `cleverly` side (`estimator.py:4035`) |
| `long-horizon-categorical-ltmle` | `tests/canonical/long_horizon_categorical_ltmle/` | new `cleverly-lmtp:9996b04` from `tests/canonical/lmtp_9996b04/Dockerfile` (a copy of `tests/canonical/lmtp_crossfit/Dockerfile` with the archive commit and its sha256 changed) | new runner; new `lmtp_9996b04_crossfit_adapter.R` and `lmtp_9996b04_policy_adapter.R`: the shipped adapters' task construction, fold substitution and supplied density ratios, with three changes. (1) No read of `regressions$fits` and no `.return_full_fits` requirement. (2) A structure guard: `regressions$fits` must be a `data.table` with columns `time`, `fold`, `level`, `learner`, `risk`, `coef` (`9996b04` `R/utils.R:107-113`), so an image built from the wrong commit stops. (3) `initial_estimate` is `NA`, and the runner records the reason "R's unfluctuated plug-in is not recoverable from `lmtp` 9996b04 fits" in the scenario metadata |
| `long-horizon-sdr` | `tests/canonical/long_horizon_sdr/` | the same `cleverly-lmtp:9996b04` | new runner; shipped `lmtp_sdr_adapter.R`, unchanged |

Both `lmtp` adapters set `.learners_outcome_folds` and `.learners_trt_folds` to 2 instead of 5
**only if** G0 shows byte-identical estimates on one replicate. With the one-learner library
`SL.glm`, SuperLearner's NNLS weight normalizes to 1 and its prediction is the full-data fit
(`9996b04` `R/sl.R:1-22`), so the inner fold count cannot change an estimate; it changes only run
time. Each directory holds `regenerate.py` built on `tests/canonical/regenerate.py`. The
Dockerfiles and `run_*.R` are hashed under `reference_sha256`, so they are written with LF bytes.

### 3.5 Registration points

Per study: the import and tuple entry in `tests/studies/evidence/registry.py:330-440`; a
description in `tests/studies/evidence/descriptions.py`; owner rows in
`tests/studies/evidence/red_cells.py` only if a declared route needs one; the evidence page; the
validation-grid row (`tests/unit/test_method_evidence.py`); the module list in the manifest
(`tests/unit/test_study_provenance.py`).

## 4. Tests: exact-law witnesses and mutation controls

### 4.1 The weighted exact realization, and the learners

X39 lays one row per support point with the observation weight equal to its mass. A weighted fit
estimates $\Psi(P_w)$ with $dP_w = w\,dP/E[w]$, and on this frame $P_w$ is the law. Support sizes
(four baseline levels, binary $L_t$, $m$ arms, binary $C_t$ and $Y$; formula
$\sum_t 4m(2m)^{t-1} + 2 \cdot 4m(2m)^{K-1}$, verified by the reviewer):

| K | rows, m = 2 | rows, m = 3 | terms of one stochastic plan's g-formula, m = 3 |
| ---: | ---: | ---: | ---: |
| 3 | 424 | 1,380 | 432 |
| 4 | 1,704 | 8,292 | 2,592 |
| 5 | 6,824 | 49,764 | 15,552 |

A bridge witness comes first: on the shipped two-node law, the weighted support realization and
the $N$-row realization give the same estimate and the same per-unit curve to `rtol=1e-12` (the
weighted curve per row divided by $n w_i / \sum w$). If they differ, the row stops to diagnose.

Learners. Three kinds, each declared per cell:

| learner | use | why |
| --- | --- | --- |
| misspecified main-terms quasibinomial GLM | every gated, primary and mutation cell | $W$ enters through $z^2$ and a step, so the fit is wrong at every node and the update is nonzero |
| saturated cell means (honour `sample_weight`) | exact witnesses on the weighted frame; the "correct outcome" arms at K = 3 (n = 8,000) | exact on the finite law when every needed cell is filled. At K = 3 the chance of an empty needed cell is at most 0.003 at n = 8,000 (`emptycells.log`), and the design test recomputes it |
| `OracleRegression` (test-side; returns the oracle's $\bar Q^A_t$ for the node and ignores its training rows) | the "correct outcome" arms at K = 4 and 5 | a saturated regression at K = 5 meets an empty needed cell with probability near 1 at every n up to 64,000: for `respond` on the three-level law the smallest needed cell has mass $4.8 \times 10^{-6}$ (`emptycells.log`). The oracle learner realizes "the outcome regression is correct" without empty cells. It is declared before the run and states what it is on the page; it is the arm's specification, not a substitute for a failing fit |

### 4.2 Witness and mutation table

Every component that can vanish at the truth has a nonzero witness or a mutation that fails.
"Fails" means the stated quantity moves by more than a named floor above the CI noise of `1e-12`.
**Every mechanism-side mutation runs on the weighted exact frame with the misspecified GLM and the
known mechanism.** There the unmutated fit has a nonzero update at every node, and its estimate
equals the truth because the known mechanism makes the remainder zero (section 2.3). A mutation
that breaks the mechanism therefore shows in the estimate. The design test records each mutation's
exact shift and asserts it clears its floor before the floor is used.

| component | why it can hide | witness or mutation | assertion |
| --- | --- | --- | --- |
| the K-node g-formula | a node dropped from the recursion still returns a number | saturated learners, K = 3, 4, 5, m = 2, 3, every plan | estimate equals `truth()` and the curve equals `eif()` row by row, `rtol=1e-10` |
| the longhand EIF | the oracle could share an error with the estimator | complex-step derivative of `truth()` over the weighted masses at K = 3, m = 3 (1,380 cells) | `eif()` equals the derivative to `1e-10` |
| targeting with a wrong outcome model | a saturated first block makes targeting vacuous | GLM, known mechanism, every K, plan and arm count | estimate equals `truth()` to `1e-8` (fluctuation tolerance) with $\lvert\varepsilon_t\rvert > 10^{-3}$ at every node; the curve equals the oracle's `curve()` at the fit's own node regressions to `1e-10` and differs from `eif()` by more than $10^{-3}$ in sup norm; and for each $t$, skipping node $t$'s update moves the estimate by more than $10^{-4}$ and breaks the node-$t$ score equation by more than $10^{-6}$ |
| the censoring factor at node $t$ | ignorable censoring at one node hides a dropped factor there | $C_t$ reads $L_t$ and $A_t$ at every node; GLM, known mechanism | for each $t$, setting $c_t \equiv 1$ in the cumulative product moves the estimate by more than $10^{-3}$, and the curve departs from `curve()` at the fit's regressions by more than $10^{-3}$ in sup norm |
| the censoring mask | a unit censored at node $t$ must not enter node $t+1$ | keep censored units as followers; GLM | estimate moves by more than $10^{-3}$; `at_risk` equals the oracle path set |
| the follower mask at a rule node | a rule equal to a static plan on most rows hides a wrong mask | the `respond` rule reads $L_t$ at every node and $W$ at node 1 | saturated: exact; GLM: a rule that reads $L_{t-1}$ for $L_t$ moves the estimate by more than $10^{-3}$ |
| the third arm | a binary complement is right at m = 2 | `BinaryComplementMechanism` pattern generalized to node $t$; GLM, known mechanism | for each $t$, the mutated arm probability moves the estimate by more than $10^{-3}$ and the curve departs from `curve()` |
| a stochastic node's earlier-arm input | a policy frame without $A_{t-1}$ reads a different policy | the policy rotates its row by $L_t + A_{t-1}$ | dropping $A_{t-1}$ from the policy frame moves the estimate by more than $10^{-3}$ |
| paired-contrast covariance | disjoint followers make curves nearly uncorrelated, so a wrong covariance is invisible. The exact law shows the rev-1 pair `switch`/`always` is such a pair: corr 0.005 to 0.011, inflation 1.003 (`ec_*_decl.log`) | the pair `policy` and `policylast` (the policy through node K-1, then the reference label), which share every follower path | exact corr at least 0.5 (measured 0.53 to 0.58) and inflation $\sqrt{(v_a+v_b)/\mathrm{Var}(D_a-D_b)}$ at least 1.3 (measured 1.39 to 1.45) at every K and arm count; the reported contrast variance equals $\mathrm{Var}(D_a - D_b)$ on the exact frame |
| the pooled cross-fitted update | a per-fold update gives the same estimate when every fold's fit agrees | the four mutations of `tests/unit/test_pooled_longitudinal_targeting.py`, rerun at K = 5 with the GLM | each moves the estimate by more than `1e-4` |
| trajectory-level folds (leakage) | a per-node split leaks a unit's later pseudo-outcome into its held-out prediction | the rigged law of `tests/unit/test_crossfit_leakage.py`, extended to K = 5 | array equality under the shipped split at every node; inequality under per-node folds |
| SDR partial weights | a weight that starts at node 1 instead of node $t$ is right at $t = 1$ | longhand recursion of `tests/unit/test_sdr_construction.py` at K = 5, three levels, censoring | `1e-12` agreement; M7a and M7b each move the estimate by more than `1e-4` |
| SDR multiply robust patterns | a pattern right at every node hides a node-specific error | `OracleRegression` at even nodes and a constant mechanism at odd nodes, and the reverse | the exact-law estimate equals the truth to `1e-10` in both patterns; an LTMLE fit in the same pattern misses by more than `1e-3` |

## 5. Studies

### 5.1 The law family, the exact-law criterion, and the declared laws

**Law family** (`tests/discrete_law_longitudinal_horizon.py`; prototype `_x39/exactcrit.py`).

| node | conditional |
| --- | --- |
| $W$ | uniform on {0, 1, 2, 3}; $z = (W - 1.5)/1.5$ |
| $L_t$, $t \ge 2$ | binary, logit $-0.4 + 0.5 z + 0.9\, e(A_{t-1}) + 0.7 L_{t-1} - 0.2(t-2)$ |
| $A_t$ | m arms, softmax; arm $k \ge 1$ has logit $B\,\{1 + s(t-1)\}\,\{-0.3k + 0.7 z\,\gamma_k + 0.9(L_t - 0.5)\,\delta_k + 1\{A_{t-1} = k\}\}$ with $\gamma_{m-1} = \delta_{m-1} = 1$ and $\gamma_k = -0.5$, $\delta_k = 0.5$ otherwise. $B$ scales confounding; $s$ sharpens it over time |
| $C_t$ | logit $c_0 - 0.35(t-1) + 0.3 z - 0.5 L_t - 0.4\, e(A_t)$ |
| $Y$ | logit $-0.6 + 0.4 z + 0.9 z^2 - 0.6\,1\{z > 0.5\} + \sum_t 0.22\, e(A_t)(1 + 0.1 t) + 0.8 L_K + 0.4 L_{K-1} - 0.3 L_K e(A_K)$ |

$e(a) = a/(m-1)$. The truths depend on $L$ and $Y$ only, so every law of the family has the same
truths ($\psi(\text{always}) = 0.8242$, $\psi(\text{never}) = 0.5388$ at K = 5).

**Plans.** m = 2: `never`, `always`, `respond` (top arm when $L_t = 1$, at node 1 when $W \ge 2$),
`switch` (`always` through node K-1, then `never`), `coin` (known stochastic: 1/2 at node 1, 3/4 when
$L_t = 1$ and 1/2 otherwise), `coinlast` (`coin` through node K-1, then `never`). m = 3: `low`,
`high`, `respond`, `switch`, `mix` (known stochastic, rotated by $L_t + A_{t-1}$), `mixlast`, and
`taper` (`high` at node 1, then `mix`) in `sdr_policy_k5`. "Policy" below means `coin` or `mix`,
"policylast" `coinlast` or `mixlast`, and "ref" `never` or `low`.

**The criterion (declared now, before any pilot).** Let $\mathcal Q$ be every quantity that a gated
calibration cell or a primary truth row of the study reads: each plan mean and contrast of the
primary scenarios, the five gated quantities of section 5.2, and the MSM coefficients. For each
$q \in \mathcal Q$, compute from the oracle, with no fit:

| diagnostic | definition | requirement |
| --- | --- | --- |
| tail | $\kappa_q = E D_q^4/\sigma_q^4$ for both $D^*_q$ and the declared GLM's limit curve $D_{\infty,q}$ (from the weighted exact realization, divided per row as in the bridge witness) | $\sqrt{(\kappa_q - 1)/n} \le C_\kappa = 0.25$, so $n \ge n_\kappa = \lceil(\kappa_q - 1)/C_\kappa^2\rceil$ |
| support | the minimum over every followed support point of the cumulative probability $\prod_{s \le t} g_s c_s$ | at least $100 \times$ the cell's `g_bounds` lower limit, so the bound binds on no path (binding share exactly zero) |
| truths | every regimen mean | in [0.15, 0.85] |

$C_\kappa = 0.25$ makes the relative SD of the plug-in variance at most 0.25. What that buys, for an
ideal linear estimator with the exact curve (`oraclecurve.py`, 10,000 to 20,000 draws of n
support points each; MC SD 0.005 to 0.007):

| law, plan, K = 5 | n | $\sqrt{(\kappa-1)/n}$ | oracle SE ratio | oracle coverage |
| --- | ---: | ---: | ---: | ---: |
| binary declared law, `always` | 4,000 / 60,000 | 0.961 / 0.248 | 0.904 / 0.989 | 0.911 / 0.943 |
| binary declared law, `always_vs_never` | 4,000 / 60,000 | 0.608 / 0.157 | 0.955 / 0.990 | 0.956 / 0.948 |
| three-level declared law, `high` | 4,000 / 64,000 | 0.997 / 0.249 | 0.898 / 0.989 | 0.863 / 0.941 |
| rev-1 pilot law, binary `never` | 4,000 / 16,000 / 64,000 | 0.995 / 0.498 / 0.249 | 0.932 / 0.976 / 0.985 | 0.946 / 0.944 / 0.945 |
| rev-1 pilot law, three-level `high` | 4,000 / 16,000 / 64,000 | 8.12 / 4.06 / 2.03 | 0.428 / 0.585 / 0.764 | 0.947 / 0.937 / 0.930 |

**The law choice (declared now).** The grid is $B \in \{0, 0.25, 0.5, 0.75, 1\}$,
$s \in \{0, 0.05, 0.1\}$, $c_0 \in \{3.5, 4.5, 5.5\}$. For each arm count separately, the declared
law is the grid law that

1. has $B \ge 0.25$, so the mechanism reads $W$, $L_t$ and $A_{t-1}$ and a constant mechanism is
   misspecified (the double robustness controls need this; $B = 0$ is a randomized trial);
2. meets the criterion for every $q \in \mathcal Q$ at K = 3, 4 and 5 with $n \le N_{\max} = 64{,}000$;
3. among those, has the smallest node-5 effective sample fraction $1/E[R_5^2]$ of the static top
   plan (`always` or `high`): the most support loss the regime admits.

The cell n at each K is $n_K = \max_{q} n_{\kappa,q}$ rounded up to a multiple of 4,000, at least
4,000. The rule maximizes support loss; it never trades the law for a pass, because no step reads an
estimator's output.

$N_{\max}$ is a memory bound, not a cost bound. The local R container was killed for memory at
n = 96,000 in X19 (TRACKER log, 2026-10-14), and the X39 `lmtp` scenarios hold five folds of fits;
64,000 keeps a factor of 1.5. On the Python side one fit set costs about 10 KB per row
(`mem.log`), 0.7 GB at 64,000. The choice is insensitive: for three levels the rule picks the same
law for any $N_{\max}$ from 64,000 to 128,000, and for two levels a ceiling of 80,000 would pick
$s = 0.1$ instead of 0.05, with node-5 effective sample fraction 0.0123 instead of 0.0128
(`lawscan*.log`).

**The rule's outcome on $D^*$** (`lawscan.log`, `lawscan_lowB.log`, `ec_*_decl.log`). The design test
repeats it with $D_\infty$ and may move a law or an n upward. It never moves one downward.

| arm count | declared law $(B, s, c_0)$ | $n_3$ / $n_4$ / $n_5$ | binding quantity ($n_\kappa$ at K = 5) | node-5 effective fraction of the static top plan (rev-1 pilot law) | smallest cumulative follow probability at K = 5, top plan | default bound (0.01, 1) binds on, K = 5 |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | (1.0, 0.05, 3.5) | 4,000 / 12,000 / 60,000 | `always`, 59,099 | 0.0128 (0.0123) | 0.0020 | 1.7 % of `always` paths, 13 % of `coin` paths |
| 3 | (0.25, 0.0, 3.5) | 4,000 / 12,000 / 64,000 | `high`, 63,602 | 0.0022 (0.00042) | 0.0010 | every followed path of every plan |

The binary declared law is the rev-1 pilot law with $s$ halved. The three-level declared law keeps
the pilot's censoring and lowers confounding: its static `high` plan still has an effective node-5
sample of 0.22 percent of n and weights up to 979 (`ec_5_3_decl.log`). On the rev-1 pilot law the
same plan needs $n_\kappa = 4{,}222{,}406$ (about 42 GB for one Python fit set), so no feasible n
reaches the regime there. That law is kept as the `realistic` reporting law of section 5.2. The MSM
coefficients at K = 5 need 23,574 and 14,374 on the binary declared law (`ec_msm.log`), below $n_5$.

**Rev-1 pilot readings (non-declared law).** The rev-1 pilot used the pilot law $(B, s, c_0) =
(1, 0.1, 3.5)$ with `g_bounds=(1e-8, 1)`, 400 replicates, quasibinomial GLMs and known mechanisms.
It does not describe a declared law. What it still shows:

| reading | value | consequence |
| --- | --- | --- |
| bootstrap SD of one arm's SE ratio at 400 replicates, K = 3 | 0.033 to 0.037 | the pooled $s$ that budgets R (section 5.3) |
| K = 5 SE ratios at n = 4,000 / 8,000, binary `mix`, `respond`, `low`, `high` | 0.905 / 1.019; 0.948 / 1.052; 0.867 / 0.928; 0.850 / 0.871 | below the criterion n every plan reads short, and the static plans most; the oracle-curve table above predicts the static shortfall |
| three-level `high`, K = 5, n = 4,000 | 0.468 in sample | the exact law predicts 0.428 for an ideal linear estimator |
| bias of `steps[0].initial` against the targeted fit, static plans | equal to two decimals | `steps[0].initial` is not an untargeted estimate (section 3.2) |
| LTMLE n_folds 1 and 5, SDR n_folds 1, K = 3 | SE ratios agree to 0.01 | not used to pool unlike cells (section 5.3) |

### 5.2 Property families

A family is listed once, with the study columns that declare it. "Positive" cells are gated;
controls must fail; "reporting" cells publish values under a declared reading and no verdict.
Notation: S1 `long-horizon-ltmle`, S2 `long-horizon-categorical-ltmle`, S3 `long-horizon-sdr`.
"Known mechanism" means the law's probabilities passed as columns; "GLM" means the misspecified
main-terms quasibinomial outcome regressions. The positive calibration arm is named
`known_mechanism` (`property_verdicts.py:834-837`). Unless a row says otherwise a cell runs on its
arm count's declared law at $n_K$ with `g_bounds=(1e-8, 1)`.

| family | cells | role | configuration | failure it targets | S1 | S2 | S3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration` | per K in {3, 4, 5}: `respond_vs_ref__k{K}`, `policy__k{K}`, `policy_vs_ref__k{K}`, `policy_vs_policylast__k{K}`, `static_contrast__k{K}` (`always_vs_never` or `high_vs_low`) | positive, gated | known mechanism, GLM, declared law at $n_K$ | the curve, the covariance of paired plans, and the stochastic-node term over K nodes | m = 2 | m = 3 | m = 2 and m = 3 |
| same | S1: `msm_duration__k5`. S2, S3: `policy_vs_ref__k5_crossfit`, `policy_vs_policylast__k5_crossfit` (m = 3) | positive, gated | five folds for the cross-fitted cells | the projection curve; the pooled update (S2) and the training-fold recursion (S3) | yes | yes | yes |
| same | every positive: `shrunken_se_control` (SE times 0.8) and `noise_control` (one efficiency-bound unit of added noise), from `calibration_controls` (`property_verdicts.py:809-878`) | controls | no new fit | a curve right on average and wrong per replicate | yes | yes | yes |
| same | `policy_vs_policylast__k{K}__inflated_se_control` (and the cross-fitted one): the contrast SE from the two variances alone (pattern of `mar_attributable_properties.py:171-179`) | control, must rise above the band | no new fit | a contrast variance that ignores the paired covariance | yes | yes | yes |
| `support_loss` | `static__k5__n4000__{default_bounds,no_bounds}` and `policy__k5__n4000__{default_bounds,no_bounds}` on the declared law; S2 and S3 add `realistic__high__k5__n{4000,16000,64000}__no_bounds` and `realistic__high__k5__n4000__default_bounds` on the rev-1 pilot law | reporting | known mechanism, GLM | the shortfall below the regime, and what the bound trades for it; publishes the binding share per node beside the exact-law prediction | yes | yes | yes |
| `root_n_and_efficiency`, `root_n_rate` | `static_contrast__k4__n_{4000, 12000, 48000}` | gated as shipped: 12,000 and 48,000 are positive rungs (coverage floor, SE sanity band (0.80, 1.20), bias); 4,000 is the control rung, which must resolve | known mechanism, GLM | that the spread scales as $n^{-1/2}$ and the interval holds inside the regime | m = 2 | m = 3 | m = 3 |
| `double_robustness` | `respond_vs_ref__k5__{both_correct, outcome_correct, mechanism_correct, both_wrong}` | three positives, one control | "outcome correct" is `OracleRegression`; "outcome wrong" the GLM; "mechanism wrong" a constant mechanism | the sequential-regression and mechanism paths over five nodes | yes | yes | no |
| `sequential_double_robustness` | `P_odd`, `P_even` at $n_5$ (gated bias) and at 4,000 (reporting), `node3_both_wrong_control`, `ltmle_P_odd_control` | positives report bias with a verdict and coverage without one; two controls | `OracleRegression` or the GLM, true or constant mechanism, per node | the multiply robust property over five nodes | no | no | m = 3 |
| `targeting_necessity` | `{policy,respond}__k{K}__{targeted,untargeted}` | positive and control | known mechanism, GLM; the untargeted arm is `untargeted_plugin` | an update that does nothing at some node | yes | yes | no (S3 publishes `untargeted` beside `transform` as a reporting pair) |
| `censoring_necessity` | `policy__k5__{declared, ignored}` | positive and control | the ignored arm fits the uncensored rows with no censoring columns | a dropped censoring factor | yes | yes | yes |
| `categorical_probability_necessity` | `third_arm__k5__{assigned_probability, binary_complement}` | positive and control | node-5 mechanism replaced by its binary complement | a two-arm shortcut at the last node | no | yes | yes |
| `rule_necessity` | `respond__k5__{declared_rule, lagged_rule}` | positive and control | the control reads $L_{t-1}$ for $L_t$ | a rule on the wrong history | yes | yes | no |
| `policy_necessity` | `policy__k5__{declared_policy, uniform_control}` | positive and control | each node's density replaced by uniform | a policy table that is ignored | no | yes | yes |
| `crossfit_overfitting` | `policy_vs_ref__k5__{cross_fitted, in_sample_control}` | positive (SE ratio low limit at least `OVERFIT_SE_FLOOR = 0.85` and high limit at most 1.20, `property_verdicts.py:1287`) and control | fully grown trees for the outcome regressions, known mechanism | own-row reuse over five nodes, on the paired policy contrast the roadmap names | no | yes | yes |
| `type_i_error`, `power` | `policy_vs_policylast__k5__{sharp_null, alternative}` | gated | the sharp-null law replaces only the $Y$ table so that no arm moves $Y$; the alternative uses the declared law | size and power of the paired contrast | yes | no | no |
| `simultaneous_coverage` | `k5__simultaneous_band`, `k5__pointwise_joint_control` | positive and control | the band over every K = 5 plan mean | a band built from the pointwise critical value | yes | yes | no |
| `learned_mechanism` | `respond_vs_ref__k5__learned` | reporting | main-terms (multinomial) logistic treatment and logistic censoring learners, correctly specified on this law, so the interval should be conservative (Petersen et al. 2014, Section 3.7) | a non-H2 cell where the product term is not zero | yes | yes | yes |

**Reporting reading for `realistic` cells (declared).** The page prints the measured SE ratio and
coverage beside the oracle-curve SE ratio of $D_\infty$ at the same n, which the design test
computes from the exact law. A measured 99 percent SE-ratio interval that lies entirely below that
prediction minus 0.10 is a defect suspect and is diagnosed before publication. On $D^*$ the
predictions are 0.428, 0.585 and 0.764 at 4,000, 16,000 and 64,000 (`oc_R3.log`).

### 5.3 Sizing

Every pass probability below is a closed form in the cell's true value and R
(`_x39/sizing2.py`, `sizing2.log`). The design test evaluates it at the predictive distribution of
the true value from a fresh pilot on the declared law at the declared n, and requires the declared
floor. **If no R on the declared ladder reaches the floor, the row stops and diagnoses before the
declaration.** It never raises n, changes the law or moves a margin to reach a floor, because n and
the law are fixed by section 5.1.

**Calibration cells: the regime-pooled predictive rule.** A positive passes when the 99 percent
bootstrap interval of its SE ratio lies inside [0.93, 1.07] and the 99 percent interval of its
coverage inside [0.92, 0.98] (`registry.py:55-59`; `property_verdicts.py:944-957`).

- Pilot: for every regime (study, arm count, K, fold count, n), one independent replicate stream of
  400 replicates per gated arm. Arm $j$ of the regime reads its SE ratio from stream $j$ only, so
  the arms are independent and $k_{\mathrm{eff}}$ equals the arm count of the regime.
- Pooling: only within a regime. $\bar r$, $s^2$ and $\tau_{80}$ (the 80 percent upper bound of the
  between-arm excess dispersion) come from that regime's arms.
- Prediction: if $\tau_{80} = 0$, $\rho_j \sim N(\bar r, s^2/k_{\mathrm{eff}})$; if $\tau_{80} > 0$,
  the per-arm form $\rho_j \sim N(\hat r_j, s^2 + \tau_{80}^2)$ (`_x39/sizing.py:family`). Given
  $\rho_j$ and R, the estimated ratio is normal with SD $s\sqrt{400/R}$ and the coverage binomial at
  $2\Phi(1.96\rho_j) - 1$.
- Floor: the product over the study's gated calibration cells is at least 0.95. R is the smallest
  multiple of 400 that reaches it, up to 16,000.
- Decomposition (finding 10): the design test also prints, per gated arm, $\sqrt n\,$SD and
  $\sqrt n\,$mean SE against $\sigma_\infty$ of $D_\infty$.

Provisional R for the budget, with the K = 3 pooled $s = 0.0354$, $\tau_{80} = 0$ and
$k_{\mathrm{eff}} = 5$ (`sizing3.log`): family pass 0.949 for 16 cells and 0.902 for 32 cells at
R = 9,600; 0.95 needs about 10,000 for 16 or 17 cells and 12,000 for 32. With $\tau_{80} = 0.01$
the same R gives 0.843 and 0.711, so the fresh pilot may raise R toward the 16,000 ceiling.

| study | gated calibration cells | provisional R |
| --- | --- | ---: |
| S1 | 5 per K (m = 2) for K = 3, 4, 5, plus `msm_duration__k5`: 16 | 10,000 |
| S2 | 5 per K (m = 3), plus two cross-fitted: 17 | 10,000 |
| S3 | 5 per K for K = 3, 4, 5 and both arm counts, plus two cross-fitted: 32 | 12,000 |

**Calibration controls.** At R = 10,000 the SE-ratio interval half-width is
$2.576 \times 0.0354 \times \sqrt{400/10000} = 0.018$.

| control | expected ratio | requirement checked by the design test |
| --- | --- | --- |
| `shrunken_se_control` (0.8) | 0.80 times the positive's ratio | upper limit below 0.93 with probability above 0.999 |
| `noise_control` | $(1 + \sigma^2_{\mathrm{eff}}/\sigma^2_\infty)^{-1/2}$, from $1/\sqrt2 = 0.71$ (efficient fit) up toward 1 as the GLM fit becomes inefficient; both $\sigma$ exact from the weighted realization | predicted ratio plus the half-width below 0.93, which needs $\sigma_\infty < 2.1\,\sigma_{\mathrm{eff}}$ |
| `inflated_se_control` | $\sqrt{(v_a+v_b)/\mathrm{Var}(D_a - D_b)}$: 1.39 to 1.45 on $D^*$ | lower limit above 1.07 with probability above 0.999 |

**Bias families** (`double_robustness`, `sequential_double_robustness`, `targeting_necessity`,
`censoring_necessity`, `categorical_probability_necessity`, `rule_necessity`, `policy_necessity`).
A positive passes when the 99 percent interval of its standardized bias lies inside $\pm 0.25$.

| R | largest true bias with pass probability 0.99 | pass probability at bias 0.15 SD |
| ---: | ---: | ---: |
| 1,000 | 0.095 SD | 0.72 |
| 1,200 | 0.108 SD | 0.81 |
| 2,000 | 0.140 SD | 0.96 |
| 3,000 | 0.160 SD | 0.997 |

Rev 1's "below 0.15 SD passes with probability above 0.99 at R = 1,000" was wrong. The design test
pilots each positive with 1,000 replicates (bias SD 0.032), predicts its true bias, and takes R
from {1,000, 1,200, 2,000, 3,000, 4,000} as the smallest value whose family pass probability is at
least 0.95. Provisional R: 2,000. Each control's exact-law displacement must be at least 3 SDs at
its n, so it fails with probability above 0.999 at any R on the ladder.

**Root-n ladder.** R = 1,000 per rung. Positive rungs need true coverage at least 0.9394 for a 0.99
pass at R = 1,000 (`sizing2.log`); the control rung at 4,000 must resolve (coverage interval clear
of 0.95 on one side). The design test computes both pass probabilities from the pilot; a rung that
would straddle 0.95 is a design defect diagnosed before declaration.

**Type I error and power.** R = 2,000 per cell. Size: the rejection interval's upper limit must be
at most 0.10; at true size 0.05 the half-width is 0.0126, so it passes above 0.999. Power: the
exact power $\Phi(\lvert\Delta\rvert\sqrt n/\sigma_\infty - 1.96)$ of `coin_vs_coinlast` at
$n_5 = 60{,}000$ must be at least 0.90 (floor 0.80). On $D^*$, $\Delta = 0.0176$ and
$\sigma_{\mathrm{eff}} = 1.083$ give 0.978 (`ec_5_2_decl.log`); the design test recomputes with
$\sigma_\infty$. If it reads below 0.90, n rises for this cell only, which moves it further into the
regime.

**Band, overfitting, learned mechanism, support loss.** R = 2,000 per cell. The band's positive reads
the coverage floor: true band coverage at least 0.9293 gives a 0.99 pass at R = 2,000. The
overfitting positive's pass probability comes from a 400-replicate pilot of its SE ratio; the
in-sample control must fall below 0.85 with probability above 0.999. Reporting cells carry no
verdict; 2,000 replicates put the coverage half-width near 0.013.

### 5.4 Primary scenarios and comparators

A study record carries one n (`tests/canonical/regenerate.py:1087`). Every primary scenario of a
study therefore runs at the largest $n_K$ its scenarios need: S1 at 60,000; S2 and S3 at 64,000.
Each draws from its arm count's declared law and fits with the law's own mechanism, passed as
probability columns to both sides, and quasibinomial GLM outcome regressions (least squares on the
transform for `SDR` before the horizon, as `lmtp` fits it). `g_bounds=(1e-8, 1)` on both sides.

| study | scenario | K, m | folds | plans (reference first) | comparator call | pairing reading |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | `binary_k3`, `binary_k4`, `binary_k5` | 3, 4, 5; 2 | 1 | `never`, `always`, `respond`, `switch` | R `ltmle` 1.3-0, `stratify=TRUE`, two calls per plan: targeted, then `gcomp=TRUE` | margins (`paired_difference` 0.15 SD) and G-P |
| S1 | `binary_k5_msm` | 5; 2 | 1 | `dur0` to `dur5` (treat through node $j$, then stop); working model intercept + duration, identity link, unit weights | six R `ltmle` fits as above, projected with the joint influence curves (`ltmle_msm/run_study.R` pattern) | **different estimator of a shared target**: `cleverly`'s pooled MSM fluctuation (`longitudinal/msm.py:32-44`) against projected per-plan TMLEs. Margins only; excluded from G-P. The shipped two-node projection study shows paired differences of 3e-4 (`ltmle_msm/replicates.csv.gz`), so parity is not expected |
| S2 | `categorical_k3`, `categorical_k4`, `categorical_k5` | 3, 4, 5; 3 | 1 | `low`, `high`, `respond`, `switch`, `mix`, `mixlast` | `lmtp` `9996b04`, `lmtp_tmle` through `lmtp_9996b04_crossfit_adapter.R` with one fold; `mix` and `mixlast` through `lmtp_9996b04_policy_adapter.R` (four copies per unit) | margins: `cleverly` stratifies a label node on followers and `lmtp` pools with the arm in the design (`canonical_stochastic_categorical_ltmle.py:16-27`) |
| S2 | `categorical_k5_crossfit` | 5; 3 | 5, identical realized assignment | as above | `lmtp_tmle` at `9996b04`: per-fold fluctuation on validation rows | **different estimator of a shared target** (section 5.5). Margins only |
| S2 | `binary_policy_k5` | 5; 2 | 1 | `never`, `always`, `coin`, `coinlast` | `lmtp_tmle` at `9996b04` with the policy adapter | `coin` is an all-policy plan, so it is gate G1 (exact, below `1e-6` in a three-replicate smoke), as `ey_regimen[mix]` is at two nodes (`canonical_longitudinal_sdr.py:139-142`); the others read margins |
| S3 | `sdr_binary_k3`, `sdr_binary_k4`, `sdr_binary_k5` | 3, 4, 5; 2 | 1 | as `binary_k*` plus `coin` | `lmtp_sdr` at `9996b04` through `lmtp_sdr_adapter.R` with supplied ratios | margins; `coin` is G1 |
| S3 | `sdr_categorical_k5`, `sdr_categorical_k5_crossfit` | 5; 3 | 1 and 5 | as `categorical_k5` | the same | with fold-free known ratios the training-fold recursion equals `lmtp::cf_sdr` (`longitudinal-tmle.md:1007-1008`), so `mix` is G1 at one and five folds; the label and rule plans read margins |
| S3 | `sdr_policy_k5` | 5; 3 | 1 | `low`, `mix`, `taper` | the same | `mix` is G1; `taper` and the contrasts read margins |

The S1 property cells for `coin` and `coinlast` have no R `ltmle` pair, because `ltmle` takes no
stochastic intervention. Their comparator evidence is S2's `binary_policy_k5`.

**Parity gate (G-P), S1 `binary_k*` scenarios only.** For each estimand whose design-test RMS
targeting move, `ltmle (targeted) - ltmle (gcomp=TRUE)`, exceeds $10^{-4}$: RMS(`cleverly - ltmle`)
over the replicates is at most $\max(0.01 \times \mathrm{RMS(move)},\ \texttt{PARITY\_FLOOR})$ with
`PARITY_FLOOR = 1e-6`, five times the largest shipped two-node parity difference of 2e-7
(`ltmle_regimen_adapter.R:66-67`). The design test lists every estimand it excludes and why. G-P is
a smoke gate on eight replicates before declaration and a primary gate after the run.

**Replicates and the primary truth rows.** 1,200 per primary scenario. A truth row passes when the
99 percent bias interval lies inside 0.25 SD and the coverage interval's lower limit is at least
0.90 (`performance.py:194`). At R = 1,200 a row passes with probability 0.99 when its true
coverage is at least 0.9365 and its true bias at most 0.108 SD (`sizing2.log`). At the criterion n
the oracle coverage is 0.941 to 0.948 (section 5.1). The design test predicts every truth row from
the calibration pilot (same law, same n) and requires a family pass probability of at least 0.95
per study. If 1,200 does not reach it, R rises on {1,200, 2,000, 3,000}; if none does, the row stops
and diagnoses.

**Comparator pins.**

| comparator | pin | image | studies |
| --- | --- | --- | --- |
| R `ltmle` | 1.3-0, tarball sha256 `fb31d0dd...848aad`, source commit `338c029d` (`canonical_ltmle.py:29-34`) | `cleverly-ltmle-reference:1.3-0`, unchanged | S1 |
| R `lmtp` | commit `9996b04dcbb3ae0b1ef8862097c36d95e9f2fcf9` (DESCRIPTION 1.5.5, a development commit), archive sha256 recorded by the Dockerfile at its first build | new `cleverly-lmtp:9996b04` on `rocker/r-ver:4.5.2@sha256:fd4ccdd3...` | S2, S3 |

### 5.5 The `lmtp` 9996b04 audit and the adapter decision

Read at both commits from raw.githubusercontent.com (`_x39/lmtp/`, `_x39/review/lmtp/`; the
reviewer's fresh fetch is byte-identical). The commit's file list and message were not readable
(GitHub API refused); the date and message come from `docs/references.md:681-686`.

| file | `f04a2b4` (1.5.4) | `9996b04` (1.5.5 in development) |
| --- | --- | --- |
| `R/tmle.R` | training ratios and weights (23-24); fluctuation on training rows (78-79); `fits[[time]]` is the full fit when `.return_full_fits` (50-54); returns `fits` as a list (100) | validation ratios and weights (23-24); fluctuation on the fold's validation rows (75-79), whose coefficient also updates the training rows' next pseudo-outcome (81); `fits[[time]] <- summary(fit, time, fold)` regardless of `.return_full_fits` (51); returns `rbindlist(fits)` (100) |
| `R/utils.R` | | adds `summary.SuperLearner` (107-113), a `data.table` of `time`, `fold`, `level`, `learner`, `risk`, `coef` |
| `R/sdr.R`, `R/estimators.R`, `R/theta.R`, `R/make_folds.R` | | identical |
| `rbind_depth` | already called at `f04a2b4` `R/tmle.R:15-16` | the same; the rev-1 concern is struck |

**Verdict.**

1. One fold: both commits fit the fluctuation on the same rows, so the estimate and the curve are
   the same at either commit. `lmtp_sdr` is the same code.
2. Five folds: `9996b04` targets each fold on its held-out rows, so each fold's validation score is
   zero and the stitched curve has mean zero, which `f04a2b4`'s training-fold update does not give
   (`roadmap.md:395`). It is still not the pooled update of Díaz et al. (2023, Section 5.2 Step 3)
   that `cleverly` runs. The cross-fitted pairs are labelled "a different estimator of a shared
   target" (`roadmap.md:419`) and read under margins.
3. **Decision: pin `9996b04` as the X39 comparator, through new 9996b04-specific adapters
   (section 3.4).** On merits, `9996b04` is the stronger witness for the one scenario where the
   commits differ (`categorical_k5_crossfit`): its curve is mean zero, and `f04a2b4`'s training-fold
   fluctuation is a construction upstream withdrew as a bug. The cost of the new adapters is R's
   unfluctuated plug-in, which `9996b04` no longer exposes. No X39 gate reads it: S2's
   `targeting_necessity` reads `cleverly`'s `untargeted_plugin`, and every S2 and S3 pair is read
   under margins or G1, never G-P. Recovering it by tracing `lmtp`'s internal `run_ensemble` inside
   its futures was rejected as fragile and as reaching past the comparator's own output.
4. **Gate G0** (local, before the declaration commit): the image builds; `library(lmtp)` loads; every
   internal locator the new adapters call (`LmtpTask`, `cf_density_ratios`, `cf_tmle`, `theta_dr`,
   `get_folded_data`, `current_trt`) resolves; the `fits` structure guard passes; on one replicate
   of each one-fold scenario, the 9996b04 adapters and the shipped adapters on
   `cleverly-lmtp-crossfit:1.5.4` give byte-identical `estimate`, `std_error` and per-unit curves;
   on one five-fold replicate, each fold's validation-row score is zero to `1e-8`; the inner-fold
   change of section 3.4 leaves every estimate byte-identical (if not, inner folds stay at 5); and
   one replicate at the study n records the R peak memory, from which the runner's worker count is
   set so that workers times peak stays inside the container. **Fallback, declared now:** if a
   locator, the guard, the one-fold identity or the validation-score check fails, the row pins
   `f04a2b4` (`cleverly-lmtp-crossfit:1.5.4`) with the shipped adapters and the training-fold label,
   records `9996b04` as audit-only with the failing check, and the declaration commit states it
   before any run.

### 5.6 Declared red-cell reading, gates, bounds and budgets

**Publication policy.** Each study registers under `reporting` with its gated cells listed in its
design test as merge-blocking, as `longitudinal-sdr` does (`canonical_longitudinal_sdr.py:56-61`).
`test_long_horizon_design.py` fails if any listed gated cell is red.

**Declared red-cell reading** (in each study module's docstring before the declaration commit;
AGENT-BRIEF "Reading a red calibration row").

| red cell | reading |
| --- | --- |
| a primary truth row, a G1 row, a failed G-P gate | blocks the merge; diagnosis. A defect is fixed and the run repeats under a fresh declaration |
| a paired margins row | diagnosis. If it reads as the stratified-versus-pooled design difference (one fold) or the pooled-versus-per-fold update (five folds), it gets an owner row declared before any re-run |
| a calibration positive | finite-sample only when its 99 percent SE-ratio interval contains 1, its coverage interval contains 0.95, and the diagnosis finds no defect. Then it goes to an owner row. Any other red calibration row is a defect suspect: diagnose, fix, re-run. An unfixed defect never ends as an owner row |
| a control that passes | a design defect. Fix the control or the law under a fresh declaration, never by buying replications |
| a `support_loss`, `realistic` or `learned_mechanism` cell | reporting; no verdict. The page states the measured values beside the exact-law prediction (section 5.2). The tripwire of section 5.2 makes a cell a defect suspect |
| a recorded fitting failure | accounted by RM39b2's `require_accounted` under `FAILURE_BOUND = 0.01` and its worst-case candidates. A cell over the bound is red and diagnosed |

No budget, margin, law, learner, fold count or seed moves after a verdict is seen, except under the
red-cell rule's diagnosed-defect route with a fresh declaration commit.

**Bounds per cell (M7).**

| cells | `g_bounds` | check |
| --- | --- | --- |
| gated calibration, primary scenarios (both sides), bias families, root-n, power, band, overfitting, `learned_mechanism` | `(1e-8, 1)` | the design test asserts that the exact minimum cumulative follow probability over every followed support point of every plan is at least $10^{-6}$ (declared laws: at least $3.5 \times 10^{-4}$ at K = 5, `ec_*_decl.log`), so the binding share is exactly zero. `learned_mechanism` records the binding share of its estimated mechanism |
| `support_loss` `__default_bounds` cells | `(0.01, 1)` (the `LTMLE` default, `utils/bounds.py:36`) | the page states the exact binding share per node beside the measured one (K = 5: 1.7 % of `always` paths and 13 % of `coin` paths on the binary law; every followed path on the three-level law) |
| `support_loss` `__no_bounds` and `realistic` cells | `(1e-8, 1)` | as the gated cells |

**Budgets.** Python seconds per fit set scale from `timing.log` (four plans, K = 5, n = 8,000:
`LTMLE` 0.60 / 0.61 s in sample and 0.54 / 0.92 s at five folds; `SDR` 0.29 / 0.53 s and
0.70 / 1.21 s, for m = 2 / 3), linear in plans, nodes and rows. R times scale the rev-1 per-scenario
estimates at n = 4,000 (from `tests/canonical/longitudinal_sdr/timing.csv`) by n/4,000. Step 6
replaces every R estimate with a measured one before the declaration.

| phase | where | S1 | S2 | S3 | total, CPU-h |
| --- | --- | ---: | ---: | ---: | ---: |
| design pilots (independent stream per arm, 400 replicates; bias pilots 1,000) | cloud, Python | 12 | 16 | 22 | 50 |
| property: calibration at provisional R | cloud, Python | 42 | 55 | 87 | 184 |
| property: every other family | cloud, Python | 25 | 35 | 40 | 100 |
| primary Python phase, 1,200 replicates | local | 9 | 13 | 15 | 37 |
| R phase, 1,200 replicates, inner folds 5 | local, Docker | 225 to 450 | 800 to 1,110 | 720 to 1,020 | 1,750 to 2,580 |
| smoke and gates G0, G-P, G1, R memory probe | local | 2 | 4 | 4 | 10 |

Cloud: about 330 CPU-h, about 85 hours on four cores, resumable through RM39b2's checkpoints
(rev 1: 74). Local: about 1,800 to 2,600 CPU-h, almost all `lmtp` at n = 64,000 (rev 1: 117 to
172). If G0 admits two inner folds, the `lmtp` regression fits fall from six to three glm fits per
node, which should remove roughly a third of the S2 and S3 R time; step 6 measures it. The rise
against rev 1 is the cost of running the primary rows inside the regime (B2, M4). Under the
best-option rule none of these numbers lowers a replicate count, a sample size or the law. Q10
gives the user the two cost options that do not weaken the design.

## 6. Docs

Every reader-facing edit follows the STE rules of `CLAUDE.md` and the documentation procedure of
`docs/development/contributing.md`. After the edits: `python -m tests.prose`, judge every finding,
`python -m tests.prose --update`, record `accepted: <reason>` rows in `tests/prose-report.md`, and
`nox -s docs`.

| page | change |
| --- | --- |
| new `docs/technical-reference/method-evidence/long-horizon-longitudinal-tmle.md` | the S1 page: what was compared, accuracy, the R `ltmle` pairing, G-P, the MSM projection pairing with its label, properties, measured values, limits, the section 2.5 table, and the section 5.1 criterion and laws with their exact diagnostics |
| new `.../long-horizon-categorical-longitudinal-tmle.md` | the same for S2, with the cross-fitted label, the section 5.5 audit summary, the missing R initial and its reason, and the `realistic` reading |
| new `.../long-horizon-sequentially-doubly-robust-estimation.md` | the same for S3, including the node-alternating multiply robust patterns and the oracle-regression arms |
| `.../method-evidence/index.md`, `.../validation-grid.md` | three entries; grid counts derive from committed results |
| `.../method-evidence/red-cells.md` | only if a declared route produces an owner row |
| `docs/technical-reference/longitudinal-tmle.md` | evidence table (1296-1312): three rows and the new count (1310). A "Several decisions" subsection under "Validation issues special to this method" (1245): the weighted exact realization, the tail criterion and why it fixes n, the default bound at K = 5 with three levels, and the consistency-versus-interval table. The SDR contract (979-991): one row to the K-node evidence. Known stochastic policies (212-348): the K-node link |
| `docs/technical-reference/evidence.md` | the longitudinal table (362-383): a K-node row naming the oracle, the section 4 witnesses and the three studies; the end-of-study row at 378 and the SDR row at 380 point to the K-node evidence |
| `.../sequentially-doubly-robust-estimation.md`, `.../ordinary-categorical-longitudinal-tmle.md`, `.../cross-fitted-categorical-longitudinal-tmle.md`, `.../stochastic-categorical-longitudinal-tmle.md`, `.../ordinary-end-of-study-longitudinal-tmle.md` | each Limits row that says "two nodes" links the K-node page |
| `tests/e2e/test_ltmle.py:236` | the docstring sentence "every oracle law in this repository has two nodes" becomes false; rewrite it to name the K-node oracle |
| `docs/technical-reference/index.md` | the longitudinal row gains the three studies |
| `docs/development/method-benchmarking.md` | the `lmtp` row at 173: the `9996b04` audit verdict, the adapters, and which studies pin which commit |
| `docs/references.md` | the `lmtp` entry (681-686) gains the audited `9996b04` lines and the pin. The v4 locators of section 2 and their numbering caveat (Q1) |
| `docs/user-guide/longitudinal.md` | near line 52 and line 286: the evidence covers 3 to 5 decisions with censoring; weak support at later nodes makes intervals short below the regime the page names; the default `g_bounds` binds at K = 5 with three levels; read `diagnostics.support()` |
| `docs/roadmap.md` | delete X39 (652-670) and its milestone row (216); rewrite the "first beta is ready" bullets (279-284) to link the three pages; fix every `x39-longitudinal-evidence` and `X39` reference |

## 7. Order of work and dependencies

| step | work | where | depends on |
| --- | --- | --- | --- |
| 1 | oracle module, estimator-side plans, the bridge witness | cloud | nothing |
| 2 | section 4 witnesses and mutations; the K = 5 refusal tests | cloud | 1 |
| 3 | design test: the section 5.1 law rule on $D^*$ and $D_\infty$, the cell n, then the pilots and section 5.3 sizing on the declared laws. A pilot above n = 8,000 runs only when no study runs on the same machine, after a one-fit memory check | cloud, background | 2 (the curve-equals-`eif()` witness passes before any pilot is read) |
| 4a | study modules (primary), registration, R runners, the two 9996b04 adapters, the `9996b04` Dockerfile | cloud (R written, never run there) | 3 |
| 4b | property modules on RM39b2's `fit_properties` | cloud | 3 and **the RM39b2 merge** |
| 5 | Opus high pre-queue design review | plans repo | 4a, 4b |
| 6 | local smoke: G0, G-P on eight replicates, G1 on three, R timing and memory of one replicate per scenario | local queue | 4a, 5 |
| 7 | declaration commit: laws, n, R, margins, seeds, red-cell route, bounds, budget | branch | 6, RM39b2 merged, `origin/main` merged |
| 8 | property phases | cloud, checkpointed | 7, X32a merged |
| 9 | primary and R phases with `--skip-properties` | local queue | 8 |
| 10 | post-run review, docs, prose ledger, `nox -s docs`, PR | cloud | 9 |

**Dependencies on other rows** (TRACKER.md at plans `980376a`):

| row | state | effect on X39 | X39 waits? |
| --- | --- | --- | --- |
| RM39b2 (property-loop resilience) | IN PROGRESS (row 0; plan rev 2 merged #49, implementing on `claude/rm39b-2cuzj7`) | brings `fit_properties`, failure accounting and the property checkpoints (`RM39b2-plan.md:403-404`); on main today `_property_artifacts` has "no cache, no checkpoint, no record" (`RM39b2-plan.md:71`) | **yes, hard**: steps 4b, 7 and 8. The cloud property phase (about 85 hours) does not start without resumable checkpoints |
| X32a | implementing, fourth declaration (row 12b) | changes `sequential.py`; promises end-of-study fits bit-identical (`X32-plan.md:131`) | steps 1 to 7 do not wait; 8 and 9 do. If X32a merges after step 6, re-run the eight-replicate smoke at the merged head and compare byte for byte |
| X22, X33 | X22 waits for X32; X33 not merged | defaults bit-identical (`roadmap.md:217`) | no; the X39 smoke artifacts become their determinism witness |
| X19 | implementing | shared engine through `ipsi.py` | no; merge `origin/main` before step 7 |
| X38, X46 | not started | X46 reuses the X39 laws and the covariance controls | no |
| X4 (SDR) | merged | the SDR engine | no |

## 8. Open questions

| # | question | recommended answer |
| --- | --- | --- |
| Q1 | Are the theory locators settled? | Yes, except one caveat. Section 2 now cites the first-hand checks of `X39-sources.md`. Díaz et al. is cited at arXiv v4 numbering, because the JASA text is paywalled; the supplement's matching Lemma 1, Lemma 3 and Theorem 3 headings suggest the journal numbering is unchanged, and the pages say so. Published page numbers (849, 853, 854) come from `docs/references.md`. Rotnitzky et al. and Luedtke et al. have no published version, so the pages cite the arXiv versions named |
| Q2 | Pin the development commit `9996b04`? | Yes, through the new adapters, behind G0, with the declared fallback to `f04a2b4` (section 5.5) |
| Q3 | Re-point the shipped two-node cross-fitted studies to `9996b04`? | No. No result-determining change touches them, and their pages label the training-fold construction |
| Q4 | Survival or competing-risk curves over 3 to 5 nodes? | No. The row names end-of-study studies (`roadmap.md:654`); X14 and X32 own curves |
| Q5 | Gate static plans at K = 5 on the realistic law? | Not possible for three levels: the tail criterion needs 4.2 million rows for `high`. Both arm counts gate static plans at K = 5 on the most support-depleted grid law that the criterion admits at n at most 64,000 (section 5.1). For two levels that is the pilot law with $s$ halved. The realistic three-level law is a reporting family with an exact-law prediction and a tripwire |
| Q6 | Three studies? | Yes. One `reference` per study record (`method-benchmarking.md:205-208`) |
| Q7 | Which contrast carries the covariance control? | `policy_vs_policylast`, "stop the policy at the last decision". Rev 1's `switch_vs_always` carries no covariance: exact corr at most 0.011 at every K and arm count |
| Q8 | How many independent pilot arms? | One stream per gated arm, pooled only within a regime (section 5.3) |
| Q9 | May X39 declare before X32a merges? | Only with the byte-identity smoke at the merged head |
| Q10 | **User decision.** The R phase rises to about 1,800 to 2,600 local CPU-h, because the primary rows now run at n = 60,000 to 64,000. Two options lower the cost without weakening a claim: (a) a per-scenario n in the primary driver (today one n per study record, `regenerate.py:1087`), so K = 3 and 4 scenarios run at 4,000 and 12,000 (about 20 percent less R time); (b) leave the plan as written | (b) by default, with (a) taken if the user wants it: (a) changes shared harness code (`StudyRecord`, schema validation, manifest) for every study and needs its own review. A lower $N_{\max}$ is not offered, because it would choose a milder law to save time |
| Q11 | **User decision.** About 85 hours of cloud property phase on four cores, resumable. Run it in the cloud as X32a did, or queue it locally with more cores? | Cloud, after RM39b2 merges, unless the local queue is idle when step 7 lands |

## 9. Commands behind the rev-2 numbers

All run from `/home/claude/cleverly-beta-plans/_x39` with
`P=/home/claude/cleverly-tmle/.venv/bin/python`, exit status 0, outputs redirected to the named log.

| command | log | gives |
| --- | --- | --- |
| `$P exactcrit.py K m s c0 B` for K in {3, 4, 5}, m in {2, 3}, on (0.1, 3.5, 1.0) and the declared laws | `ec_{K}_{m}_pilot.log`, `ec_{K}_{m}_decl.log` | $\sigma$, $\kappa$, $n_\kappa$, minimum cumulative probability, binding share, effective fraction, pair correlation and inflation. Check: `high` at K = 5, m = 2 gives $\psi = 0.8242$, $\sigma = 3.552$, $\kappa = 4{,}720.0$, matching `truth_5_2.json` and the reviewer's `tail3.log` |
| MSM coefficients (`exactcrit.msm`) | `ec_msm.log` | $n_\kappa$ of the projection at K = 3, 4, 5 |
| `$P lawscan.py lawscan.jsonl` and `$P lawscan.py lawscan_lowB.jsonl 0,0.25` | `lawscan.log`, `lawscan_lowB.log` | the grid, 45 laws times 6 (K, m) |
| `$P oraclecurve.py K m s c0 B plan n,... reps` | `oc_test.log`, `oc_L2.log`, `oc_L3.log`, `oc_R3.log` | the oracle-curve table of section 5.1 |
| `$P emptycells.py m s c0 B plan n,...` | `emptycells.log` | finding 13 |
| `$P sizing2.py`; `$P sizing3.py` | `sizing2.log`, `sizing3.log` | the pass-probability tables and provisional R |
| `OMP_NUM_THREADS=1 $P timing.py`; `$P mem.py` | `timing.log`, `mem.log` | fit-set seconds and memory at n = 8,000 |
