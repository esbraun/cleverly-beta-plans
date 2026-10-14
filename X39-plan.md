# X39 plan: longitudinal evidence over three to five decisions (rev 4)

Row: roadmap B1, X39 in `docs/roadmap.md` (`docs/roadmap.md:652-670` at cleverly-tmle `bb7a0ce`).
Owner: cloud session qy2g99, branch `claude/project-thread-qy2g99` in both repos. Rev 1 to rev 3.1
written 2026-10-14 (history in `_x39/X39-plan-rev3.1.md`); rev 4 written 2026-10-14 against
`X39-plan-review-rev3.md`, under the user's decision of the same day to accept X39 on Python
property evidence and defer the R comparators to X59. Every code anchor is at `bb7a0ce` unless a
line says otherwise. Rev 3.1 is kept byte for byte at `_x39/X39-plan-rev3.1.md` (sha256
`bbbf69cc...`), rev 3 at `_x39/X39-plan-rev3.md`, rev 2 at `_x39/X39-plan-rev2.md`, rev 1 at
`_x39/X39-plan-rev1.md`.

The row is evidence. It registers three studies over 3, 4 and 5 decision nodes, for `LTMLE` and
`SDR`, with censoring and support loss that grows over time. The evidence is property evidence:
exact-law witnesses, property cells and primary truth rows, with no comparator. It changes `src/`
only where a study or a witness exposes a defect (section 3.1 found none by probe). A defect found
later is fixed in this row, and the affected study is regenerated in the same PR. It changes one
piece of shared harness: a per-scenario n in the primary driver (Q10(a), section 5.4).

## Review remediation (rev 4)

Every rev-4 number comes from a script in `_x39/rev4/` run in this session with
`/home/claude/cleverly-tmle/.venv/bin/python`, `OMP_NUM_THREADS=1`, at most two processes
(section 9). The exact-frame engine reproduces `cleverly`'s `LTMLE` and `SDR` to about
$10^{-13}$. The rule for every choice: the best option on statistical merits. No law is weakened,
no margin moves, no floor is lowered, and no replicate count is bought.

| finding | change | section |
| --- | --- | --- |
| **B (blocker)** the necessity controls cannot fail, and the targeting claim has no working evidence | every control family has an ordered candidate list and a declared rule (stage A at the cell n; stage B at the smallest n up to 128,000; stage C a law step; a stop). Displacement uses the control's **true sampling SD** from stacked estimating equations, checked by Monte Carlo within one MC error. The 3 SD floor is unchanged. Picks: `targeting_necessity` all 12 cells at 3.05 to 12.25 SD (intercept rung in 11, L-blind GLM in one); the material targeting move equals the control bias, 0.018 to 0.055. Censoring 3.02 to 3.19 SD, policy 3.28 and 4.60 SD, rule 3.01 and 3.02 SD, S3 third arm 3.06 SD. Two controls have no candidate at $n \le 128{,}000$ and are refused with their reason: the S2 `LTMLE` third-arm control (best 296,000) and the S2 rule control at K = 4 and 5 (S2 uses K = 3). Two steps were added after an earlier stage stopped, and the plan says so: the rule K step and the S3 node-set step | 5.3, 5.2 |
| B, both-wrong on the sampling SD (minor 1) | rescored: m = 2 C2 reads 2.94 and m = 3 C4 2.21 on the sampling SD, so both rev-3.1 picks fail. New picks by the same list and rule: C1 at 40,000 (3.30 SD), C5 at 52,000 (3.09 SD) | 5.3 |
| M2(a) targeting witness inert at node 1 | per-node learner ladder through `NodePattern` (W-blind, then intercept, at the witness node only). Every (plan, node) pair meets 5 times all three floors on $L_R$ and every fallback law, except the reference `low`/`never` at node 1, where $g_1(0 \mid W)$ is nearly flat; those assert at one tenth of their exact record | 3.3, 4.2 |
| M2(b) third arm cannot pass the column route | new `KnownHorizonMechanism` and `HorizonComplementMechanism` on the learner route. Per node: curve departure 31.6 to $3.4\times10^5$; every node with the W-blind GLM: estimate moves $5.6\times10^{-3}$ to $1.1\times10^{-2}$ | 3.2, 3.3, 4.2 |
| M2(c) policy input and lagged rule are law-free | each mutation is stated per node or every node. Every node: policy input $6.7\times10^{-3}$ to $1.3\times10^{-2}$, lagged rule $8.7\times10^{-3}$ to $1.1\times10^{-2}$. Per node: recorded and asserted at one tenth. The lagged rule at node 2 reads $W \ge 2$ | 4.2 |
| M3 blind `OracleOffsetGLM` pseudo-outcome mutation | removed from the `OracleOffsetGLM` row; a new row runs it where $\varepsilon \ne 0$ (known mechanism, declared ladder): the intercept rung moves every plan by $5.0\times10^{-3}$ to $5.8\times10^{-2}$ | 4.2 |
| M4 S3 patterns not computable | patterns declared node by node, one mechanism list (M1 to M3), one pair list with an order, controls with one computation each. Stage C replaces the one-node control by `odd_nodes_both_wrong_control`. Pick (intercept, constant mechanism): positives at 56,000, controls at 56,000 (5.56 SD) and 72,000 (3.0 SD) | 4.2, 5.3 |
| minor 2 root-n paraphrase | the shipped rule is quoted from `property_verdicts.py:318-321` | 5.3 |
| minors 3, 4, 7 | "only that law" corrected to "the most depleted of eleven"; $n_\kappa$ from $\max(\kappa_{D^*}, \kappa_{D_\infty})$; $\mathcal Q$ derived from the scenario rows | 5.1, 5.2 |
| minor 5 stale cloud numbers | replaced by the rev-4 budget | 5.6, 7 |
| minor 6 gating scenario | a row is gated in the scenario of its configuration and law with the smallest n at least its $n_\kappa$; cross-fitted scenarios gate their own rows | 5.4 |
| nit 1 | R quoted on the 400 ladder (6,000 and 5,600) | 5.3 |
| **Python-only acceptance** | the three records keep `reference=None`; per-scenario n stays; no sample hand-off; G-P, G1, margins, comparator pins and the R runners go to X59; `binary_policy_k5` folds into S1 `binary_k5`; primary R by truth rows on {1,200, 2,000, 3,000}; pages labelled property evidence with the replacement table; the X59 roadmap text; a "Deferred to X59" section with review notes A to C | 1.1, 1.3, 3.4, 5.3 to 5.6, 6, 7, X59 |
| budget | bottom-up from measured rates: about 424 cloud CPU-h (130 pilots, 234 property, 60 primary at R = 1,200); 514 at primary R = 3,000. Primary resumes through the merged RM39b1 checkpoints, the property phase through RM39b2 | 5.6 |

The rev-3 and rev-2 remediation tables are in `_x39/X39-plan-rev3.1.md` (sections "Review
remediation (rev 3)" and "Review remediation (rev 2), kept for the record").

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
| `TRACKER.md` (plans) | row 0, row 12b, row 20, log 2026-10-14 (X19 R container killed at n = 96,000) | dependency states; the X19 kill came from the `ipsi` bootstrap matrix (row 9a), so it bounds no `lmtp` memory (minor 3) | first-hand |
| `LINEAR-REMAINDER-AUDIT.md`, `PLAN-SCREEN-LINEAR-REMAINDER.md` (plans) | pattern section and LTMLE row; X4 row (19, 138-158) | the remainder test and existing verdicts | first-hand |
| R `lmtp` at `f04a2b4` and `9996b04` | `R/tmle.R`, `R/sdr.R`, `R/estimators.R`, `R/theta.R`, `R/utils.R`, `R/make_folds.R`, `R/sl.R` (raw.githubusercontent.com) | the audit of section 5.5 | first-hand. Copies: `_x39/lmtp/`, `_x39/review/lmtp/` |
| rev-2 exact-law scripts (planner scratch) | `_x39/exactcrit.py`, `lawscan.py`, `oraclecurve.py`, `emptycells.py`, `sizing2.py`, `sizing3.py`, `timing.py`, `mem.py` and their `.log` files | every rev-2 number | run in this session; none fits the estimator on a declared law |
| rev-1 pilot | `_x39/pilot.py`, `law.py`, `pilot_*.jsonl`, `analyze.py`, `sizing.py` | non-declared-law readings at n = 4,000 and 8,000 | run in the rev-1 session |
| `X39-plan-review-rev2.md` (plans) | whole file; scripts and logs in `_x39/review2/` | the rev-3 findings (B1, M2-M7, minors 1-10, nit) and the answers to Q10, Q11 and $N_{\max}$ | first-hand |
| `RM39b2-plan-rev3.md` (plans) | 27-52 (decisions D3', OQ-3'), 168-240 (family rules, rows with no verdict), 241-268 (`FAILURE_BOUND`) | the clause trees and the confirmed bound (minor 6) | first-hand |
| `tests/canonical/regenerate.py` | 855-921 (`_python_phase` writes one `samples.csv.gz`) | the sample hand-off that M6 replaces | first-hand |
| `src/cleverly/longitudinal/sequential.py`, `data.py` | 1639-1720 (`_fit_node_regression`, `outcome_design`); `data.py:1502-1517` (`covariate_history` is $[W, L_1, \dots, L_t]$) | what an outcome learner sees, for `OracleOffsetGLM` (M7) | first-hand |
| rev-3 scripts (planner scratch) | `_x39/rev3/ctl*.py`, `mut.py`, `mutg.py`, `sizing4.py`, `store2.py`, `perplan.py` and their logs; `_x39/rev3/ec_5_2_R_dur.log` | every rev-3 number | run in this session |
| `X39-plan-review-rev3.md` (plans); RM39b1 at cleverly-tmle `origin/main` (#285, `240274c1`); `tests/studies/evidence/inference.py:168`; `property_verdicts.py:318-321` | whole review; `regenerate.py:106-107, 858-861, 1106`, `replication.py:91-107, 178-192` | the rev-4 findings, the primary-phase checkpoints, the bias verdict's SD, the root-n rule, the `samples=None` contract | first-hand |
| rev-4 scripts (planner scratch) | `_x39/rev4/*.py` and their logs | every rev-4 number | run in this session |

## 1. Scope

### 1.1 What ships

| item | content |
| --- | --- |
| oracle | `tests/discrete_law_longitudinal_horizon.py`: one finite law family indexed by K in {3, 4, 5}, the arm count m in {2, 3}, and the law parameters $(B, s, c_0, \gamma_C)$ of section 5.1. It enumerates the g-formula, writes the efficient influence function longhand, and computes the section 5.1 diagnostics. It imports nothing from `cleverly` (`tests/unit/test_oracle_independence.py`) |
| estimator side | `tests/longitudinal_horizon_plans.py`: the plans as `DynamicRegimen` and `Stochastic` nodes |
| exact-law witnesses | section 4 |
| study `long-horizon-ltmle` | ordinary `LTMLE`, binary nodes, K = 3, 4, 5, with an MSM scenario. `reference=None` |
| study `long-horizon-categorical-ltmle` | `LTMLE`, three-level nodes and a binary known-stochastic scenario, ordinary and five-fold cross-fitted. `reference=None` |
| study `long-horizon-sdr` | `SDR`, binary and three-level nodes at K = 3, 4, 5, ordinary and five-fold cross-fitted. `reference=None` |
| shared harness | a per-scenario n in the primary driver (section 5.4, step 4a0). No sample hand-off: `draw_and_fit` returns `PhaseResult(samples=None, truths=None)`, the contract for a study with no reference (`tests/studies/evidence/replication.py:91-107`) |
| docs | section 6. The evidence is labelled property evidence. The row leaves `docs/roadmap.md`, and the new row X59 carries comparator parity |

**Rev 4: Python property evidence only (the user's decision, 2026-10-14).** X39 is accepted on its
Python evidence. The R comparator phases move to X59 ("X59 (after beta: X39 long-horizon
comparator parity, R ltmle and lmtp)", TRACKER log 2026-10-14; X58 is the per-arm
outcome-adaptive C-TMLE row, roadmap #299). The section
"Deferred to X59" at the end of this plan records the R design. The three study records stay
apart. Each declares `reference=None`, as `tests/studies/few_cluster_crossfit_ltmle.py:131` does.
The split lets X59 attach one reference per record without a new registration
(`method-benchmarking.md:205-208`).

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
| comparator parity with R `ltmle` 1.3-0 and R `lmtp` (G0, G-P, G1, margins rows, the `9996b04` adapters and image, the R budget) | deferred by the user on 2026-10-14; a missing comparator blocks nothing (`architecture-invariants.md`, Theory and comparators) | X59; section "Deferred to X59" |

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
$\kappa = E D^{*4}/\sigma^4$. On the rev-1 pilot law ($L_R$ of section 5.1) the three-level static plan `high` at K = 5 has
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
That law is neither $L_R$ nor a fallback law of section 5.1.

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
| `KnownLongitudinalMechanism` (`tests/studies/canonical_ltmle.py:175-222`) | decodes by design width, two-node panel only | X39 passes probability columns through `treatment_probabilities=` and `censoring_probabilities=` (`data.py:343-356`) in every cell except the third-arm pair |
| `KnownCategoricalMechanism` and `BinaryComplementMechanism` (`tests/studies/categorical_longitudinal_common.py:121-200`) | the same, two-node three-level law. The column route refuses columns that do not sum to one (`DataError: each row of treatment_probabilities at node 'A1' must sum to one`, review rev 3 finding 2b), so a complement cannot pass as columns | a new K-node learner `KnownHorizonMechanism` and its mutation `HorizonComplementMechanism(nodes)` (section 3.3). Both arms of the third-arm pair use the learner route, so the pair differs only in the complement |
| `untargeted` (`canonical_ltmle.py:260-292`) | hard-codes two nodes | a K-node `untargeted_plugin(frame, plan, K)`: the full unfluctuated sequential regression |
| `regimen_initials` (`canonical_ltmle.py:304-320`) | `steps[0].initial` regresses the already targeted later node (rev-1 pilot: its bias matches the targeted fit's to two decimals on three of four plans) | not used for `targeting_necessity` |
| the shipped R adapters and runners | two nodes, or pinned to `f04a2b4` | not used by X39. Section "Deferred to X59" records the K-node R design |

### 3.3 New Python modules

| file | content |
| --- | --- |
| `tests/discrete_law_longitudinal_horizon.py` | `conditionals(K, m, law)`, `support(K, m)`, `masses(K, m, law, outcome=None)`, `truth(K, m, plan)`, `eif(K, m, plan, law)` (longhand), `curve(K, m, plan, law, regressions)` (the longhand curve at given node regressions, for section 4.2), `diagnostics(K, m, plan, law)` ($\sigma$, $\kappa$, $n_\kappa$, minimum cumulative follow probability, node-K effective sample fraction, binding share under a bound), `oracle_regression(K, m, plan, law, t)` ($\bar Q^A_{0,t}$ as a function of the node design row), `draw(K, m, n, seed, law)` with columns `g{t}_{a}` and `pc{t}`, `weighted_frame(K, m, law)`. A law is $(B, s, c_0, \gamma_C)$; $\gamma_C$ scales the censoring covariate terms, is 1 for every study law and 4 for the censoring-witness law of section 4.2. Plans are tables over cell indices, as `tests/discrete_law_longitudinal.py:85-122` does. The scripts `_x39/exactcrit.py`, `_x39/review2/wframe.py` and `_x39/rev3/ctl*.py` are its prototypes |
| `tests/longitudinal_horizon_plans.py` | the estimator side of the plans |
| `tests/studies/long_horizon_common.py` | shared fits, `untargeted_plugin`, `independent_se`, rows (reusing `regimen_rows`, `canonical_ltmle.py:323-368`), the overfitting learners, `OracleOffsetGLM`, `KnownHorizonMechanism`, `HorizonComplementMechanism`, `NodePattern`, the outcome-learner ladder of section 5.3 (`ColumnSubsetGLM` as the W-blind and L-blind GLMs, and the intercept-only learner), the declared wrong mechanisms of section 5.3 (constant, W-blind, W-blind with retention 1, confounder-blind), and `property_cells(study)` |
| `tests/studies/canonical_long_horizon_{ltmle,categorical_ltmle,sdr}.py` and `long_horizon_*_properties.py` | the three studies |
| `tests/unit/test_long_horizon_design.py` | the pre-declaration design test (sections 5.1 and 5.3): the law assignment, every cell n, the control picks by the declared candidate rules, the true sampling SD of each control, the witness readings, the sizing floors |
| `tests/long_horizon_sampling_sd.py` | the exact sampling SD of an estimator on the weighted exact frame (section 5.3): the stacked estimating equations of every node regression, every fluctuation and the estimate, a numerical Jacobian $M$, and the influence function $-M^{-1}\phi_i$ per support point. Prototype `_x39/rev4/engine.py` and `engine2.py` (`influence()`) |
| `tests/unit/test_long_horizon_exact.py`, `test_long_horizon_mutations.py`, `test_long_horizon_refusals.py` | section 4 |

`OracleOffsetGLM(plan, K, m, law)` is a scikit-style learner. `fit(X, y, sample_weight)` reads the
node $t$ from the design width and the plan (a label or rule plan's design is $[W, L_2, \dots,
L_t]$, `data.py:1502-1517`; a policy plan appends one arm-indicator block per policy node,
`sequential.py:1606-1626`). It computes the offset $o = \mathrm{logit}\,\bar Q^A_{0,t}(a, H_t)$ per
row from the oracle and fits $\mathrm{logit}\,E[y] = o + \beta_0 + X\beta$ by the quasibinomial IRLS
of `QuasiBinomialGLM`. `predict` returns $\mathrm{expit}(o + \beta_0 + X\beta)$. On the SDR
transform before the horizon it fits $y - \bar Q^A_{0,t}$ on $X$ by weighted least squares and
predicts $\bar Q^A_{0,t} + \beta_0 + X\beta$, as `lmtp` fits the transform. The offset is a
function of the plan, and `LTMLE` and `SDR` take one learner for every regimen of a call
(`estimator.py:3016-3024`). Each correct-outcome arm therefore fits one plan per call, and a
contrast is the difference of the two calls' estimates and curves (linearity). `perplan.log`
(K = 5, m = 3, n = 4,000, GLM, known mechanism) shows that a one-plan call returns the joint
call's estimate and curve for each of `low`, `high`, `respond` and `mix` with difference 0.0. The
design test repeats that check on every arm that fits per plan.

`KnownHorizonMechanism(K, m, law)` is a scikit-style treatment learner for the learner route
(the route `BinaryComplementMechanism` uses at two nodes). `LongitudinalData.history_design`
gives node $t$ the design $[W, L_2, \dots, L_t]$ followed by one drop-first indicator block per
earlier arm, so the width $1 + (t-1) + (m-1)(t-1)$ fixes $t$. A width it does not recognise
raises. `predict_proba` decodes the earlier arm from the block and returns the law's arm
probabilities in the estimator's sorted label order. `HorizonComplementMechanism(K, m, law,
nodes)` wraps it and, at each node in `nodes`, overwrites the middle arm's column with one minus
the top arm's. The unit test checks the learner against the oracle's `conditionals()` at every
node and both widths, and requires a two-column swap to move the largest probability by more
than $10^{-2}$. Step 2 first probes that a treatment learner and `censoring_probabilities=` columns
compose in one fit. If they do not, a `KnownHorizonRetention` learner of the same form carries
retention, in both arms of the pair.

`NodePattern(learners)` takes one outcome learner per node and routes each node's fit to its
learner by the node read from the design width. A mechanism pattern is the matching per-node
choice of probability columns, one column set per node. Section 4.2 and section 5.3 declare every
pattern node by node.

Each study module follows the shipped contracts: `draw_and_fit` returns `replication.PhaseResult`
(`tests/unit/test_study_drivers.py`) with `samples=None` and `truths=None`. **The property modules are written against RM39b2's `fit_properties` and
`run_cells` (`RM39b2-plan.md` sections 4.1-4.2) and its ambient checkpoint root, so a killed
property phase resumes (`RM39b2-plan.md:403-404`).** Under RM39b2 rev 3 (`RM39b2-plan-rev3.md`)
each module declares `FAILURE_BOUND = 0.01` (rev 3 section 6, confirmed by the owner on
2026-10-14, lines 246 and 394). Each module also declares, beside its verdict code, the clause
tree of every verdict family it uses: the shared rules of rev 3 section 5.1 for
`interval_calibration` and its controls, `double_robustness`, `root_n_and_efficiency`,
`root_n_rate`, `type_i_error`, `power`, `simultaneous_coverage`, `crossfit_overfitting` and the
displacement families, and a 5.2-form module rule for `sequential_double_robustness`. The
reporting rows (`support_loss`, the realistic cells, `learned_mechanism`) have no verdict and no
accounting row (rev 3 section 5.3). Each module declares `DERIVED_CELLS` for its controls. These
modules are step 4b and wait for the RM39b2 merge (section 7).

### 3.4 R runners and containers (deferred to X59)

X39 writes no R runner, adapter or Dockerfile. No file enters a manifest's `reference_sha256`.
The rev-3.1 design (the K-node `ltmle` runner, the two `9996b04` adapters, the `cleverly-lmtp:9996b04`
image, the inner-fold note) is recorded in the section "Deferred to X59" and kept byte for byte in
`_x39/X39-plan-rev3.1.md` section 3.4.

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

**Every fit on the weighted exact frame declares `n_folds=1`.** `LTMLE` defaults to
`n_folds=10` (`estimator.py:4031`); with the default the frame is cross-fitted over support points
and the known-mechanism fit misses the truth by 0.016 to 0.032 at K = 3
(`_x39/review2/wf_3_3_known_default_folds10.log`). With `n_folds=1` it returns every truth to
1e-6 at K = 5, m = 3 (`wf_5_3_known.log`), and to 1e-12 in every `_x39/rev3/mut*.log` run.

Learners. Four kinds, each declared per cell:

| learner | use | why |
| --- | --- | --- |
| misspecified main-terms quasibinomial GLM (the declared GLM) | every gated, primary and mutation cell, and the "outcome wrong" arms | $W$ enters through $z^2$ and a step, so the fit is wrong at every node and the update is nonzero |
| saturated cell means (honour `sample_weight`) | exact witnesses on the weighted frame only | exact on the finite law, because every support point is a row |
| `OracleOffsetGLM` (section 3.3) | every "outcome correct" arm, at every K: `double_robustness` `both_correct` and `outcome_correct`, and the correct nodes of the SDR patterns | a fitted, correctly specified regression on the node's own pseudo-outcome rows. Its coefficients converge to zero, it has no empty cells, and it goes through `_fit_node_regression`. A wrong follower mask, wrong pseudo-outcome rows or a targeted-versus-initial mix-up biases it (witnesses in section 4.2). Rev 2's `OracleRegression` ignored its training rows and is gone |
| declared wrong nuisances (section 5.3) | the both-wrong controls | each is a named misspecification picked by the declared rule, never a convenience |
| the outcome-learner ladder O1 to O4 and `NodePattern` (sections 3.3, 5.3) | the necessity controls, the per-node targeting witness, the third-arm and pseudo-outcome mutations, the S3 patterns | the declared GLM is almost efficient on these laws, so products of its outcome error with a mechanism error are small (review rev 3). Each use steps down a declared ladder; the rung is picked by exact readings, never by a sample |

### 4.2 Witness and mutation table

Every component that can vanish at the truth has a nonzero witness or a mutation that fails.
"Fails" means the stated quantity moves by more than a named floor above the CI noise of `1e-12`.
Every witness here runs on the weighted exact frame with `n_folds=1`.

**Mechanism-side mutations run on the censoring-witness law** $L_C$: $L_R = (1, 0.1, 3.5)$ with the
censoring covariate terms scaled by $\gamma_C = 4$, so that
$\mathrm{logit}\,c_t = 3.5 - 0.35(t-1) + 4\{0.3z - 0.5L_t - 0.4e(A_t)\}$ (node-1 retention 0.927).
They use the declared GLM, the known mechanism and `g_bounds=(1e-12, 1)`. The bound is lowered on
this exact frame because two followed `mix` paths have cumulative probability 8.6e-9 there, and
the known-mechanism preflight refuses a bound that truncates them (`sequential.py:1109`). The
unmutated estimate equals the truth to 1e-12. A mutation that breaks the mechanism therefore shows
in the estimate. The shift is a product of a mechanism error and an outcome error, so it needs
retention that varies with the history. On the study laws, with retention 0.93 to 0.97, the exact
$c_t \equiv 1$ shift was 1.6e-6 to 1.3e-3 with the GLM (`review2/mutc_5_3.log`) and at most 1.9e-4
at node 1 with an intercept outcome even at $c_0 = 1.5$ (`rev3/mut_5_3_1.5_intercept.log`). On
$L_C$ the witness plan, the static top plan, gives these shifts:

| K, m | node 1 | node 2 | node 3 | node 4 | node 5 | log |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 5, 3 (`high`) | -8.98e-3 | -1.51e-2 | -1.73e-2 | -1.82e-2 | -2.00e-2 | `mutg_5_3_g4_glm.log` |
| 5, 2 (`always`) | -8.44e-3 | -1.41e-2 | -1.60e-2 | -1.68e-2 | -1.85e-2 | `mutg_5_2_g4_glm.log` |
| 3, 3 (`high`) | -9.98e-3 | -1.61e-2 | -1.82e-2 | | | `mutg_3_3_g4_glm.log` |

The floors stay at $10^{-3}$ for an estimate move unless a row names another. The design test
records every exact reading of every witness and mutation and requires it to be at least 5 times
its floor before the floor is used. **Each mutation declares whether it acts at one node or at
every node, and it declares its own ladder (rev 4, review rev 3 finding 2).** A censoring-side
mutation that falls short steps up $\gamma_C \in \{4, 6, 8\}$ for that witness only. A
treatment-side or rule-side shift is a truth difference or a product with the outcome error, which
$\gamma_C$ does not scale. Such a mutation steps down its declared outcome-learner ladder, or it
acts at every node. Where no rung reaches 5 times the floor at one node, the design test records
the exact value and asserts at one tenth of the record, never below $10^{-8}$ (the exact-frame
noise is $10^{-12}$). The row names each such case. A floor never moves to make a mutation pass.

**The per-node learner ladder.** `NodePattern` fits the declared GLM at every node except the
witness node $t$, where it fits D1, the W-blind GLM, then D2, the intercept-only learner. The
first rung that meets every floor at node $t$ is used. The estimate equals the truth with every
rung, because the mechanism is known (the H2 case of section 2.3). Rev 3.1 used the declared GLM
at every node. Its node-1 fluctuation is near zero by construction, because the GLM's $W$ column
absorbs almost all of the $W$-dependent clever covariate (review rev 3, `wit.py`: $8.7\times10^{-7}$
for `low` at node 1, K = 5, m = 3).

| component | why it can hide | witness or mutation | assertion |
| --- | --- | --- | --- |
| the K-node g-formula | a node dropped from the recursion still returns a number | saturated learners, K = 3, 4, 5, m = 2, 3, every plan | estimate equals `truth()` and the curve equals `eif()` row by row, `rtol=1e-10` |
| the longhand EIF | the oracle could share an error with the estimator | complex-step derivative of `truth()` over the weighted masses at K = 3, m = 3 (1,380 cells) | `eif()` equals the derivative to `1e-10` |
| targeting with a wrong outcome model, every node | a saturated first block makes targeting vacuous, and a GLM that absorbs the clever covariate leaves $\varepsilon_t$ near zero | per node $t$: `NodePattern` with the per-node ladder (D1, D2) at node $t$ and the declared GLM elsewhere, known mechanism, plans `low`/`never`, `high`/`always`, `respond`, `mix`/`coin`, K = 3, 4, 5, both arm counts, on $L_R$ and on every fallback law of section 5.1 | the estimate equals `truth()` to `1e-8`; at node $t$, $\lvert\varepsilon_t\rvert > 10^{-3}$, skipping node $t$'s update moves the estimate by more than $10^{-4}$, and the node-$t$ score equation then breaks by more than $10^{-6}$. Recorded (`_x39/rev4/wit2_*.log`, 13 law and (K, m) settings): every (plan, node) pair meets 5 times all three floors (smallest over the picks: $\lvert\varepsilon_t\rvert$ $5.5\times10^{-3}$, move $1.1\times10^{-3}$, score $1.1\times10^{-3}$), except the reference `low`/`never` at node 1 in 11 of the 13 settings. There $g_1(0 \mid W)$ is nearly flat in $W$, so $H_1$ is nearly constant, and D2 records $\lvert\varepsilon_1\rvert$ $1.8\times10^{-4}$ to $2.8\times10^{-3}$ and a move of $4.5\times10^{-5}$ to $6.9\times10^{-4}$. Those pairs assert at one tenth of their record. The static node-1 path is covered with margin by `high`/`always` (node-1 $\lvert\varepsilon_1\rvert$ $3.6\times10^{-2}$ to $0.25$ with D1) |
| targeting, with the declared GLM | the per-node rows change the learner | the declared GLM at every node, known mechanism, the same plans, K and laws | the estimate equals `truth()` to `1e-8`; the curve equals the oracle's `curve()` at the fit's own node regressions to `1e-10` and differs from `eif()` by more than $10^{-3}$ in sup norm. No $\varepsilon$ floor: the per-node rows carry it |
| the censoring factor at node $t$ | ignorable censoring at one node hides a dropped factor there | $L_C$, GLM, known mechanism, static top plan | for each $t$, setting $c_t \equiv 1$ in the cumulative product moves the estimate by more than $10^{-3}$ (recorded 8.4e-3 to 2.0e-2, table above), and the curve departs from `curve()` at the fit's regressions by more than $10^{-3}$ in sup norm |
| the censoring mask | a unit censored at node $t$ must not enter node $t+1$ | keep censored units as followers; $L_C$, GLM | estimate moves by more than $10^{-3}$; `at_risk` equals the oracle path set |
| the follower mask at a rule node | a rule equal to a static plan on most rows hides a wrong mask | the `respond` rule reads $L_t$ at nodes $t \ge 2$ and $W \ge 2$ at node 1. The lagged rule reads $L_{t-1}$ at nodes $t \ge 3$ and, at node 2, the node-1 input $W \ge 2$ ($L_1$ does not exist). GLM, known mechanism | saturated: exact. **Every node** (nodes 2 to K lagged at once): the estimate moves by more than $10^{-3}$. The shift is the truth difference $\psi(\text{lagged}) - \psi(\text{respond})$, law-free and equal for both arm counts: $+1.02\times10^{-2}$, $+8.66\times10^{-3}$, $+1.14\times10^{-2}$ at K = 3, 4, 5 (`_x39/rev4/polwit.log`). **Per node:** recorded $\lvert$shift$\rvert$ $1.10\times10^{-3}$ to $1.00\times10^{-2}$, asserted at one tenth of the record |
| the third arm | a binary complement is right at m = 2 | `HorizonComplementMechanism(nodes)` (section 3.3), both arms on the learner route, known mechanism, plan `mix`, on $L_C$ and $L_R$, K = 3, 4, 5. Outcome ladder for the estimate move: GLM, W-blind GLM, intercept, L-blind GLM; the first rung that meets 5 times the floor at every K is used | **per node**: the curve departs from the oracle's `curve()` at the fit's own regressions by more than $10^{-3}$ in sup norm (recorded 31.6 to $3.4\times10^5$ over every node and rung on $L_C$, K = 3 and 5, `wit_third_{3,5}_LC.log`). **Every node**: the estimate moves by more than $10^{-3}$. Pick: the W-blind GLM, the first rung at 5 times the floor (declared GLM $5.4\times10^{-4}$ to $2.4\times10^{-3}$; W-blind $-5.58\times10^{-3}$ and $-8.52\times10^{-3}$ on $L_R$, $-6.98\times10^{-3}$ and $-1.10\times10^{-2}$ on $L_C$, K = 3 and 5). The design test computes K = 4. Per-node estimate shifts (largest $3.1\times10^{-3}$) assert at one tenth of the record |
| a stochastic node's earlier-arm input | a policy frame without $A_{t-1}$ reads a different policy | the m = 3 `mix` policy rotates its row by $L_t + A_{t-1}$ (the binary `coin` does not read $A_{t-1}$), GLM, known mechanism | **per node**: the node-$t$ policy density departs from the declared one by 0.25 in sup norm, and the estimate shift is recorded ($1.60\times10^{-3}$ to $4.65\times10^{-3}$) and asserted at one tenth. **Every node** (nodes 2 to K at once): the estimate moves by more than $10^{-3}$. The shift is a law-free truth difference: $-6.67\times10^{-3}$, $-1.00\times10^{-2}$, $-1.34\times10^{-2}$ at K = 3, 4, 5 (`polwit.log`) |
| the regression path under a correct outcome (M7) | an oracle that ignores its rows passes any row defect | `OracleOffsetGLM` on $L_R$, with the known mechanism and with the constant mechanism | unmutated: every coefficient and every $\varepsilon_t$ is 0 to `1e-8`, and the estimate equals `truth()` to `1e-10`. Two mutations, each moving the estimate by more than $10^{-3}$: the node-$t$ fit on the at-risk rows instead of the followers; a follower mask that drops node $t$'s rule check. The rev-3.1 third mutation (untargeted pseudo-outcome) is blind here, because $\varepsilon = 0$ (review rev 3 finding 3), and it moves to the next row |
| the targeted pseudo-outcome (rev 4) | with $\varepsilon_{t+1} = 0$ the targeted and untargeted next-node values agree, so the mix-up hides | node $t$ regresses the untargeted instead of the targeted node-$(t+1)$ value at every node. Known mechanism, every plan, K = 3, 4, 5, both arm counts, $L_R$. Ladder: GLM, W-blind GLM, intercept, L-blind GLM; the first rung that meets 5 times the floor for every plan at every (K, m) | the estimate moves by more than $10^{-3}$. Pick: the intercept learner, $\lvert$shift$\rvert$ $5.03\times10^{-3}$ to $5.76\times10^{-2}$ over 24 (plan, K, m) cases (`_x39/rev4/wit_pseudo_*.log`). The declared GLM falls short for `respond` and `mix` ($7.5\times10^{-4}$ to $4.7\times10^{-3}$). With the intercept learner $\varepsilon_t = 0$ for $t < K$, so the mutation reads node K's update through node K-1's pseudo-outcome |
| paired-contrast covariance | disjoint followers make curves nearly uncorrelated, so a wrong covariance is invisible. The exact law shows the rev-1 pair `switch`/`always` is such a pair: corr 0.005 to 0.011, inflation 1.003 (`ec_*_decl.log`) | the pair `policy` and `policylast` (the policy through node K-1, then the reference label), which share every follower path | on $L_R$, where section 5.1 places every `policy_vs_policylast` cell, inflation $\sqrt{(v_a+v_b)/\mathrm{Var}(D_a-D_b)}$ at least 1.3 at every K and arm count. Measured: 1.361 to 1.400, with corr 0.480 to 0.537 (`ec_*_pilot.log`). The reported contrast variance equals $\mathrm{Var}(D_a - D_b)$ on the exact frame. **Why inflation, not corr (rev 3.1, Q13 decided).** The `inflated_se_control` replaces the paired variance by $v_a + v_b$, so its SE ratio is the inflation, and inflation fixes whether that control can fail. Corr is a proxy: inflation equals $(1-\rho\,\cdot 2\sigma_a\sigma_b/(\sigma_a^2+\sigma_b^2))^{-1/2}$, so the same corr gives a different inflation when the two SDs differ. Rev 2 required corr at least 0.5 as a design proxy for inflation near 1.4 with equal SDs. Both pairs at m = 3, K = 4 and 5 read corr below 0.5 (0.497, 0.480) with inflation 1.374 and 1.361. The requirement is fixed now, before any run, and the design test prints corr beside inflation |
| the pooled cross-fitted update | a per-fold update gives the same estimate when every fold's fit agrees | the four mutations of `tests/unit/test_pooled_longitudinal_targeting.py`, rerun at K = 5 with the GLM | each moves the estimate by more than `1e-4` |
| trajectory-level folds (leakage) | a per-node split leaks a unit's later pseudo-outcome into its held-out prediction | the rigged law of `tests/unit/test_crossfit_leakage.py`, extended to K = 5 | array equality under the shipped split at every node; inequality under per-node folds |
| SDR partial weights | a weight that starts at node 1 instead of node $t$ is right at $t = 1$ | longhand recursion of `tests/unit/test_sdr_construction.py` at K = 5, three levels, censoring | `1e-12` agreement; M7a and M7b each move the estimate by more than `1e-4` |
| SDR multiply robust patterns | a pattern right at every node hides a node-specific error | declared node by node (section 5.3): `P_odd` has the true mechanism with outcome learner R at nodes 1, 3, 5 and `OracleOffsetGLM` with mechanism M at nodes 2, 4; `P_even` swaps the two. (R, M) is the pair section 5.3 picks. `respond_vs_low`, K = 5, m = 3, $L_R$ | the exact-law estimate equals the truth to `1e-10` in both patterns (recorded $\le 2.2\times10^{-16}$ for all 12 candidate pairs, `s3_patterns.log`). For the picked pair (O3, M1) the one-node break `node3_both_wrong` moves the estimate by $+0.0339$, `odd_nodes_both_wrong` by $+0.220$, and `LTMLE` in `P_odd` by $+0.0616$, each above $10^{-3}$ |

## 5. Studies

### 5.1 The law family, the exact-law criterion, and the law of each quantity

**Law family** (`tests/discrete_law_longitudinal_horizon.py`; prototype `_x39/exactcrit.py`).

| node | conditional |
| --- | --- |
| $W$ | uniform on {0, 1, 2, 3}; $z = (W - 1.5)/1.5$ |
| $L_t$, $t \ge 2$ | binary, logit $-0.4 + 0.5 z + 0.9\, e(A_{t-1}) + 0.7 L_{t-1} - 0.2(t-2)$ |
| $A_t$ | m arms, softmax; arm $k \ge 1$ has logit $B\,\{1 + s(t-1)\}\,\{-0.3k + 0.7 z\,\gamma_k + 0.9(L_t - 0.5)\,\delta_k + 1\{A_{t-1} = k\}\}$ with $\gamma_{m-1} = \delta_{m-1} = 1$ and $\gamma_k = -0.5$, $\delta_k = 0.5$ otherwise. $B$ scales confounding; $s$ sharpens it over time |
| $C_t$ | logit $c_0 - 0.35(t-1) + \gamma_C\{0.3 z - 0.5 L_t - 0.4\, e(A_t)\}$, with $\gamma_C = 1$ on every study law and $\gamma_C = 4$ on the censoring-witness law of section 4.2 |
| $Y$ | logit $-0.6 + 0.4 z + 0.9 z^2 - 0.6\,1\{z > 0.5\} + \sum_t 0.22\, e(A_t)(1 + 0.1 t) + 0.8 L_K + 0.4 L_{K-1} - 0.3 L_K e(A_K)$ |

$e(a) = a/(m-1)$. The truths depend on $L$ and $Y$ only, so every law of the family has the same
truths ($\psi(\text{always}) = 0.8242$, $\psi(\text{never}) = 0.5388$ at K = 5).

**Plans.** m = 2: `never`, `always`, `respond` (top arm when $L_t = 1$, at node 1 when $W \ge 2$),
`switch` (`always` through node K-1, then `never`), `coin` (known stochastic: 1/2 at node 1, 3/4 when
$L_t = 1$ and 1/2 otherwise), `coinlast` (`coin` through node K-1, then `never`), and `dur0` to
`dur5` in the MSM scenario. m = 3: `low`, `high`, `respond`, `switch`, `mix` (known stochastic,
rotated by $L_t + A_{t-1}$), `mixlast`, and `taper` (`high` at node 1, then `mix`) in
`sdr_policy_k5`. "Policy" below means `coin` or `mix`, "policylast" `coinlast` or `mixlast`, "ref"
`never` or `low`, and "static top" `always` or `high`.

**The laws (declared now, before any pilot; rev 3.1).** Every quantity has one law, chosen by an
ordered rule that reads no estimator output.

1. $L_R = (B, s, c_0) = (1, 0.1, 3.5)$ for both arm counts, the realistic law: the rev-1 pilot law,
   full confounding that sharpens by 10 percent per node. Arm probabilities over every node and
   history lie in [0.020, 0.850] for m = 3 (`review2/grange.py`). A quantity runs on $L_R$ when it
   meets the criterion there at $n \le N_{\max} = 128{,}000$.
2. Otherwise it runs on its own fallback law: among the grid laws ($B \in \{0.25, 0.5, 0.75, 1\}$,
   $s \in \{0, 0.05, 0.1\}$, $c_0 \in \{3.5, 4.5, 5.5\}$) that meet the criterion for that
   quantity at $n \le N_{\max}$, the one with the smallest node-K effective sample fraction
   $1/E[R_K^2]$ of the static top plan at the quantity's K, the most support loss the criterion
   admits for it. $B \ge 0.25$ stays because a $B = 0$ law is a randomized trial on which a
   constant mechanism is correct, so a mechanism-side witness or control on it is vacuous. The
   rev-2 reason ("the double robustness controls need it") is withdrawn (review finding 3).

Rev 3 used one milder law per arm count for every failing quantity. Rev 3.1 replaces it by the
per-quantity fallback, as the review recommended (finding 2), because a common law must be mild
enough for the hardest quantity and so understates the support loss the others can carry.

**The criterion (declared now, before any pilot).** Let $\mathcal Q$ be every quantity that any
gated cell or primary truth row reads. The design test derives $\mathcal Q$ from the declared
scenario rows and cells, not from the scan's name list, so a contrast that no row publishes (for
example `switch_vs_high`) is outside $\mathcal Q$ (rev 4, minor 7). It contains each plan mean and each published contrast of every primary scenario,
over every plan the scenario fits (minor 1), the gated calibration quantities, every bias-family
quantity, and the MSM coefficients. The MSM scenario publishes the two coefficients only; its six
per-plan means are inputs of the projection and publish no row. For each $q \in \mathcal Q$ and
each law, compute from the oracle, with no fit:

| diagnostic | definition | requirement |
| --- | --- | --- |
| tail | $\kappa_q = E D_q^4/\sigma_q^4$ for both $D^*_q$ and the declared GLM's limit curve $D_{\infty,q}$ (from the weighted exact realization, divided per row as in the bridge witness) | $\sqrt{(\kappa_q - 1)/n} \le C_\kappa = 0.25$, so $n \ge n_\kappa = \lceil(\kappa_q - 1)/C_\kappa^2\rceil$ |
| support | the minimum over every followed support point of the cumulative probability $\prod_{s \le t} g_s c_s$ | at least $100 \times$ the cell's `g_bounds` lower limit, so the bound binds on no path (binding share exactly zero) |
| truths | every regimen mean | in [0.15, 0.85] |

$C_\kappa = 0.25$ makes the relative SD of the plug-in variance at most 0.25. What that buys, for an
ideal linear estimator with the exact curve (`oraclecurve.py`, 10,000 to 20,000 draws of n
support points each; normal-theory MC SD 0.005 to 0.007; the bootstrap MC SD of the SE ratio is
0.0092 at n = 4,000 and 0.0111 at n = 64,000, `review2/ocboot.log`):

| law, plan, K = 5 | n | $\sqrt{(\kappa-1)/n}$ | oracle SE ratio | oracle coverage |
| --- | ---: | ---: | ---: | ---: |
| (1, 0.05, 3.5) binary, `always` | 4,000 / 60,000 | 0.961 / 0.248 | 0.904 / 0.989 | 0.911 / 0.943 |
| (1, 0.05, 3.5) binary, `always_vs_never` | 4,000 / 60,000 | 0.608 / 0.157 | 0.955 / 0.990 | 0.956 / 0.948 |
| (0.25, 0, 3.5) three-level, `high` | 4,000 / 64,000 | 0.997 / 0.249 | 0.898 / 0.989 (bootstrap rerun 1.018 +- 0.011) | 0.863 / 0.941 (rerun 0.943) |
| $L_R$ binary, `never` | 4,000 / 16,000 / 64,000 | 0.995 / 0.498 / 0.249 | 0.932 / 0.976 / 0.985 | 0.946 / 0.944 / 0.945 |
| $L_R$ three-level, `high` | 4,000 / 16,000 / 64,000 | 8.12 / 4.06 / 2.03 | 0.428 / 0.585 / 0.764 (bootstrap rerun at 4,000: 0.435 +- 0.009) | 0.947 / 0.937 / 0.930 (rerun 0.946) |

**Cell n (rev 3.1).** Each gated cell runs at its own quantity's $n_\kappa$ on its law, rounded up
to a multiple of 4,000, at least 4,000: the least favourable n the criterion admits for that cell.
Rev 3 ran every cell of a (law, K) group at the group maximum. Under the 128,000 ceiling that would
put, for example, the m = 3 K = 5 `policy_vs_ref` cell ($n_\kappa$ 14,646) at 116,000, far inside
its regime, which weakens its test. A primary scenario is one fit set, so it runs at the largest
$n_\kappa$ over the rows it gates (section 5.4). The design test computes each $n_\kappa$ from
$\max(\kappa_{D^*}, \kappa_{D_\infty})$ and applies the law rule above to that value (rev 4,
review rev 3 minor 4). $D_\infty$ is lighter-tailed than $D^*$ for all 14 quantities the review
checked at K = 5, so no assignment moves today.

**Quantities that fail on $L_R$ at 128,000, and their fallback laws** (`_x39/rev3/perq_law.log`
from `lawscan*.jsonl`; `taper` from `rev3/ec_taper_*.log`, scanned in depletion order). Every other
quantity of $\mathcal Q$, at both arm counts and every K, runs on $L_R$.

| m, K | quantity | $n_\kappa$ on $L_R$ | fallback law $(B, s, c_0)$ | $n_\kappa$ there | cell n | smallest cumulative follow probability |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| 3, 4 | `high` mean | 336,944 | (0.75, 0.1, 3.5) | 106,415 | 108,000 | 8.3e-4 |
| 3, 4 | `high_vs_low` (static contrast) | 273,587 | (1, 0, 4.5) | 121,829 | 124,000 | 6.3e-4 |
| 3, 5 | `high` mean | 4,222,406 | (0.25, 0, 3.5) | 63,602 | 64,000 | 1.0e-3 |
| 3, 5 | `high_vs_low` (static contrast) | 3,754,107 | (0.5, 0.05, 3.5) | 123,271 | 124,000 | 4.1e-4 |
| 3, 5 | `switch` mean | 1,646,022 | (0.5, 0.05, 3.5) | 119,056 | 120,000 | 4.8e-4 |
| 3, 5 | `switch_vs_low` | 1,362,592 | (0.5, 0.1, 3.5) | 68,013 | 72,000 | 4.4e-4 |
| 3, 5 | `mix` mean (`policy`) | 173,126 | (1, 0.05, 3.5) | 92,984 | 96,000 | 8.0e-6 |
| 3, 5 | `taper` mean | 246,603 | (1, 0, 3.5) | 74,816 | 76,000 | 1.5e-5 |
| 3, 5 | `taper_vs_mix` | 173,469 | (1, 0.05, 3.5) | 93,227 | 96,000 | 8.0e-6 |

The K = 5 `simultaneous_coverage` band needs every plan mean on one law. For m = 2 that is $L_R$
(largest $n_\kappa$ 75,504). For m = 3 the most depleted grid law admitting all six means is
(0.25, 0, 3.5) at 64,000. Eleven grid laws admit the `high` mean at 128,000 (review rev 3,
`perq_check.log`). (0.25, 0, 3.5) is the most support-depleted of the eleven, so the rule picks it
(rev 4, minor 3).

**Gated calibration cells, law and n** ($n_\kappa$ on $D^*$; `ec_*_pilot.log` for $L_R$):

| m | K | `respond_vs_ref` | `policy` | `policy_vs_ref` | `policy_vs_policylast` | `static_contrast` |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 3 | $L_R$ 528: 4,000 | $L_R$ 173: 4,000 | $L_R$ 806: 4,000 | $L_R$ 289: 4,000 | $L_R$ 920: 4,000 |
| 2 | 4 | $L_R$ 4,241: 8,000 | $L_R$ 449: 4,000 | $L_R$ 7,132: 8,000 | $L_R$ 849: 4,000 | $L_R$ 5,320: 8,000 |
| 2 | 5 | $L_R$ 38,219: 40,000 | $L_R$ 1,481: 4,000 | $L_R$ 57,839: 60,000 | $L_R$ 2,071: 4,000 | $L_R$ 34,500: 36,000 |
| 3 | 3 | $L_R$ 777: 4,000 | $L_R$ 3,280: 4,000 | $L_R$ 563: 4,000 | $L_R$ 1,739: 4,000 | $L_R$ 20,270: 24,000 |
| 3 | 4 | $L_R$ 5,183: 8,000 | $L_R$ 22,032: 24,000 | $L_R$ 2,652: 4,000 | $L_R$ 10,927: 12,000 | (1, 0, 4.5) 121,829: 124,000 |
| 3 | 5 | $L_R$ 44,025: 48,000 | (1, 0.05, 3.5) 92,984: 96,000 | $L_R$ 14,646: 16,000 | $L_R$ 83,950: 84,000 | (0.5, 0.05, 3.5) 123,271: 124,000 |
| 3 | 5, five folds | | | $L_R$ 14,646: 16,000 | $L_R$ 83,950: 84,000 | |

S1 adds `msm_duration__k5` on $L_R$ ($n_\kappa$ 25,454): 28,000. So all 16 binary and 13 of 15
three-level gated quantities run on $L_R$ (rev 3: 11 of 15), and the other two on their own
fallback laws, none of them near-randomized. The near-randomized (0.25, 0, 3.5) remains only for
the K = 5 three-level `high` mean and the band that contains it. Every cell meets the support
check: the smallest cumulative follow probability is $4.1 \times 10^{-6}$ (`mix` on $L_R$),
against the $10^{-6}$ requirement.

**$N_{\max} = 128{,}000$ (rev 3.1, Q12 decided).** $N_{\max}$ is a cost and memory bound, not a
statistical one (minor 3: the X19 container kill at n = 96,000 came from the pinned `ipsi`
bootstrap matrix, about 19 GB, TRACKER row 9a, and says nothing about `lmtp`). Raising it from
64,000 moves to $L_R$ the binary `always` mean (75,504), the K = 4 `switch` mean (126,713) and
`switch_vs_low` (96,085), and at K = 5 the `respond` (115,291) and `mixlast` (85,128) means and
`mix_vs_mixlast` (83,950). Feasibility at 128,000:

| resource | at n = 64,000 | at n = 128,000 | where it fits |
| --- | --- | --- | --- |
| Python draw frame, one replicate (146 columns, `store2.log`) | 74.8 MB | about 150 MB | per worker |
| Python fit set (about 10 KB per row, `mem.log`) | about 0.7 GB | about 1.3 GB | four workers about 6 GB, inside the 16 GB cloud host |
| Python fit time, K = 5 four-plan fit set (linear in n, `_x39/rev4/timing4.log`) | see section 5.6 | see section 5.6 | |

No cell is infeasible by these measurements. The largest scenarios are the S2 and S3
`*_k5_crossfit` scenarios at 116,000 (five folds) and the scenarios at 120,000 to 128,000. Step 6
measures the Python peak of one replicate per scenario and sets the worker count so that workers
times peak stays below 14 GB on the 16 GB cloud host. If one replicate alone exceeds 14 GB, the row
stops and reports to the user before declaration. It does not lower n or change the law.

**Rev-1 pilot readings ($L_R$, read as non-declared readings).** The rev-1 pilot ran $L_R$ at
n = 4,000 and 8,000 with `g_bounds=(1e-8, 1)`, 400 replicates, quasibinomial GLMs and known
mechanisms. It is not a declared pilot, and it describes no declared cell. What it still
shows:

| reading | value | consequence |
| --- | --- | --- |
| bootstrap SD of one arm's SE ratio at 400 replicates, K = 3 | 0.033 to 0.037 | the per-replicate scale $s = 0.0354$ that budgets R (section 5.3) |
| K = 5 SE ratios at n = 4,000 / 8,000, binary `mix`, `respond`, `low`, `high` | 0.905 / 1.019; 0.948 / 1.052; 0.867 / 0.928; 0.850 / 0.871 | below the criterion n every plan reads short, and the static plans most; the oracle-curve table predicts the static shortfall |
| three-level `high`, K = 5, n = 4,000 | 0.468 in sample | the exact law predicts 0.428 for an ideal linear estimator |
| bias of `steps[0].initial` against the targeted fit, static plans | equal to two decimals | `steps[0].initial` is not an untargeted estimate (section 3.2) |
| LTMLE n_folds 1 and 5, SDR n_folds 1, K = 3 | SE ratios agree to 0.01 | not used to pool unlike cells (section 5.3) |

### 5.2 Property families

A family is listed once, with the study columns that declare it. "Positive" cells are gated;
controls must fail; "reporting" cells publish values under a declared reading and no verdict.
Notation: S1 `long-horizon-ltmle`, S2 `long-horizon-categorical-ltmle`, S3 `long-horizon-sdr`.
"Known mechanism" means the law's probabilities passed as columns; "GLM" means the declared
misspecified main-terms quasibinomial outcome regressions. The positive calibration arm is named
`known_mechanism` (`property_verdicts.py:834-837`). Unless a row says otherwise a cell runs on the
law section 5.1 assigns to its quantity, at its cell n (section 5.1), with `g_bounds=(1e-8, 1)`. The "law"
column names the assignment for the cells whose law is not obvious from the section 5.1 table.

| family | cells | role | configuration | law and n | failure it targets | S1 | S2 | S3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration` | per K in {3, 4, 5}: `respond_vs_ref__k{K}`, `policy__k{K}`, `policy_vs_ref__k{K}`, `policy_vs_policylast__k{K}`, `static_contrast__k{K}` | positive, gated | known mechanism, GLM | section 5.1 table | the curve, the covariance of paired plans, and the stochastic-node term over K nodes | m = 2 | m = 3 | m = 2 and m = 3 |
| same | S1: `msm_duration__k5`. S2, S3: `policy_vs_ref__k5_crossfit`, `policy_vs_policylast__k5_crossfit` (m = 3) | positive, gated | five folds for the cross-fitted cells | `msm_duration` $L_R$ 28,000; cross-fitted `policy_vs_ref` $L_R$ 16,000 and `policy_vs_policylast` $L_R$ 84,000 | the projection curve; the pooled update (S2) and the training-fold recursion (S3) | yes | yes | yes |
| same | every positive: `shrunken_se_control` (SE times 0.8) and `noise_control` (one efficiency-bound unit of added noise), from `calibration_controls` (`property_verdicts.py:809-878`) | controls | no new fit | the positive's | a curve right on average and wrong per replicate | yes | yes | yes |
| same | `policy_vs_policylast__k{K}__inflated_se_control` (and the cross-fitted one): the contrast SE from the two variances alone (pattern of `mar_attributable_properties.py:171-179`) | control, must rise above the band | no new fit | the positive's | a contrast variance that ignores the paired covariance | yes | yes | yes |
| `support_loss` | `static__k5__n4000__{default_bounds,no_bounds}` and `policy__k5__n4000__{default_bounds,no_bounds}`; for m = 3 also `static__k5__n{16000,64000}__no_bounds` | reporting | known mechanism, GLM | $L_R$ at the named n, below the regime for every static top plan | the shortfall below the regime, and what the bound trades for it; publishes the binding share per node beside the exact-law prediction | m = 2 | m = 3 | m = 2 and m = 3 |
| `root_n_and_efficiency`, `root_n_rate` | m = 2: `static_contrast__k4__n_{4000, 12000, 48000}`; m = 3: `respond_vs_ref__k4__n_{4000, 12000, 48000}` | gated as shipped: 12,000 and 48,000 are positive rungs (coverage floor, SE sanity band (0.80, 1.20), bias); 4,000 is the control rung, which must resolve | known mechanism, GLM | $L_R$ ($n_\kappa$ 5,320 and 5,183, so 4,000 lies below the regime and 12,000 above it). The three-level K = 4 `static_contrast` needs (1, 0, 4.5) at 124,000, where every rung lies below the regime, so the ladder reads `respond_vs_ref` there | that the spread scales as $n^{-1/2}$ and the interval holds inside the regime | m = 2 | m = 3 | m = 3 |
| `double_robustness` | `respond_vs_ref__k5__{both_correct, outcome_correct, mechanism_correct, both_wrong}` | three positives, one control | \"outcome correct\" is `OracleOffsetGLM` (one plan per call); \"outcome wrong\" the GLM; \"mechanism wrong\" in the positive `outcome_correct` is the constant mechanism. The `both_wrong` control is the section 5.3 pick on the sampling SD: S1 C1 (constant mechanism, GLM), S2 C5 (confounder-blind treatment, retention 1, intercept) | $L_R$; positives at 40,000 (m = 2) and 48,000 (m = 3); the control at 40,000 (m = 2) and 52,000 (m = 3) | the sequential-regression and mechanism paths over five nodes, through a fitted regression | yes | yes | no |
| `sequential_double_robustness` | `P_odd`, `P_even` (gated bias) and the same at 4,000 (reporting), `odd_nodes_both_wrong_control`, `ltmle_P_odd_control` | positives report bias with a verdict and coverage without one; two controls | declared node by node in section 5.3: one right nuisance at each node, the (R, M) pair picked by the section 5.3 rule | `respond_vs_low` on $L_R$: positives at 56,000 and 4,000, `odd_nodes_both_wrong_control` at 56,000, `ltmle_P_odd_control` at 72,000 | the multiply robust property over five nodes | no | no | m = 3 |
| `targeting_necessity` | `{policy,respond}__k{K}__{targeted,untargeted}` | positive and control | known mechanism; the outcome rung of the section 5.3 pick (O3 intercept in 11 cells, O4 L-blind GLM for `respond`, K = 3, m = 3); the untargeted arm is `untargeted_plugin` with the same rung | per cell, section 5.3 table: m = 2 at 4,000 to 16,000 on $L_R$; m = 3 at 4,000 to 116,000, `policy` K = 5 on (1, 0.05, 3.5) | an update that does nothing at some node; the material targeting move | yes | yes | no (S3 publishes `untargeted` beside `transform` as a reporting pair) |
| `censoring_necessity` | `policy__k5__{declared, ignored}` | positive and control | the ignored arm sets retention to 1 in the cumulative ratio and keeps the regressions on uncensored rows; outcome rung O3 (S2: O4) (section 5.3) | section 5.3 picks: S1 $L_R$ with $\gamma_C = 2$ at 36,000; S2 (0.75, 0.05, 3.5) with $\gamma_C = 2$ at 128,000 (rung O4); S3 $L_R$ at 16,000 (m = 2) and (1, 0.05, 3.5) at 116,000 (m = 3) | a dropped censoring factor | yes | yes | yes |
| `categorical_probability_necessity` | `third_arm__k5__{assigned_probability, binary_complement}` on `policy` | positive and control | both arms on `KnownHorizonMechanism`; the control is `HorizonComplementMechanism` at the nodes of the section 5.3 pick | S2 refused, no candidate at $n \le N_{\max}$ (section 5.3); S3 every node, O3, on (1, 0.05, 3.5) at 96,000 | a two-arm shortcut | no | refused; exact witness only | yes |
| `rule_necessity` | `respond__k5__{declared_rule, reversed_rule}` (S2: `respond__k3__...`) | positive and control | the section 5.3 pick: `reversed` (top arm when $L_t = 0$) | S1 (0.5, 0, 3.5) at 116,000; S2 at K = 3 on (0.75, 0.1, 3.5) at 112,000 | a rule that reads the wrong history value | yes | yes (K = 3) | no |
| `policy_necessity` | `policy__k5__{declared_policy, <pick>_control}` | positive and control | the section 5.3 pick: `mix_reversed` (m = 2), `mix_node1` (m = 3) | m = 2 $L_R$ at 16,000; m = 3 (1, 0.05, 3.5) at 96,000 | a policy table that is ignored or read on the wrong input | m = 2 | m = 3 | m = 2 and m = 3 |
| `crossfit_overfitting` | `policy_vs_ref__k5__{cross_fitted, in_sample_control}` | positive (SE ratio low limit at least `OVERFIT_SE_FLOOR = 0.85` and high limit at most 1.20, `property_verdicts.py:1287`) and control | fully grown trees for the outcome regressions, known mechanism | $L_R$ at 16,000 | own-row reuse over five nodes, on the paired policy contrast the roadmap names | no | yes | yes |
| `type_i_error`, `power` | `policy_vs_policylast__k5__{sharp_null, alternative}` | gated | the sharp-null law replaces only the $Y$ table so that no arm moves $Y$; the alternative uses the law | $L_R$ at 48,000, the n the power rule of section 5.3 sets | size and power of the paired contrast | yes | no | no |
| `simultaneous_coverage` | `k5__simultaneous_band`, `k5__pointwise_joint_control` | positive and control | the band over every K = 5 plan mean | one law for every mean: m = 2 $L_R$ at 76,000; m = 3 (0.25, 0, 3.5) at 64,000, the most depleted of the eleven grid laws that admit the `high` mean (section 5.1) | a band built from the pointwise critical value | yes | yes | no |
| `learned_mechanism` | `respond_vs_ref__k5__learned` | reporting | main-terms (multinomial) logistic treatment and logistic censoring learners, correctly specified on this law, so the interval should be conservative (Petersen et al. 2014, Section 3.7) | $L_R$ at the `respond_vs_ref` cell n: 40,000 (m = 2), 48,000 (m = 3) | a non-H2 cell where the product term is not zero | yes | yes | yes |

**Reporting reading for the support-loss cells (declared; minor 7).** The design test computes,
from the exact law, the oracle-curve SE ratio and coverage of $D_\infty$ at each support-loss n,
with bootstrap MC SDs. On $D^*$ for the three-level static top plan they are SE ratio 0.428,
0.585 and 0.764 and coverage 0.947, 0.937 and 0.930 at 4,000, 16,000 and 64,000 (`oc_R3.log`;
the bootstrap rerun at 4,000 reads 0.435 with MC SD 0.009 and coverage 0.946, `ocboot.log`). The
page prints the measured SE ratio and coverage beside both predictions. The tripwire is two-sided
and reads both statistics. A cell is a defect suspect, diagnosed before publication, when its
measured 99 percent SE-ratio interval lies wholly outside [prediction - 0.10, prediction + 0.10],
or its measured 99 percent coverage interval lies wholly outside [prediction - 0.02, prediction +
0.02]. The exact law predicts short standard errors with near-nominal coverage on these cells, so
the pages word weak support from measured coverage and measured SE ratio, never from a claim that
weak support makes intervals undercover.

### 5.3 Sizing

Every pass probability below is a closed form in the cell's true value and R
(`_x39/sizing2.py`, `sizing2.log`, `_x39/rev3/sizing4.py`). Every pilot runs on the cell's own law
and cell n, before the declaration. **If no R on a declared ladder reaches a floor, the row stops
and diagnoses before the declaration.** It never raises n, changes a law or moves a margin to
reach a floor: n and the laws are fixed by section 5.1.

**Calibration cells (M5).** A positive passes when the 99 percent bootstrap interval of its SE
ratio lies inside [0.93, 1.07] and the 99 percent interval of its coverage inside [0.92, 0.98]
(`registry.py:55-59`; `property_verdicts.py:944-957`). Given the true ratio $\rho$ and R, the
estimated ratio is normal with SD $s\sqrt{400/R}$, and the coverage is binomial at
$2\Phi(1.96\rho) - 1$. R is the smallest multiple of 400 that meets both floors, up to 16,000.

| floor | statement | inputs |
| --- | --- | --- |
| F1, always applies (AGENT-BRIEF "Calibration cells need R sized for pass probability") | with every true ratio equal to 1, each gated calibration cell passes with probability at least 0.90, and the product over the study's k cells is at least 0.95 | none; closed form in $s$. F1 alone needs R = 3,200 for k = 16 and 17 (family 0.960, 0.958) and 3,600 for k = 32 (0.975) |
| F2, predictive | the posterior predictive probability that every gated calibration cell of the study passes is at least 0.95 | the pilot below |

The F2 pilot draws one independent stream of $P = 3{,}200$ replicates per gated calibration arm, at
the arm's law and cell n. Arm $j$ reads its SE ratio $\hat r_j$ and its bootstrap variance
$v_j$. The model is the study-level random-effects model $\hat r_j \sim N(\rho_j, v_j)$,
$\rho_j \sim N(\mu, \tau^2)$ over the study's k arms. It assumes nothing about which arms are
alike: $\tau^2$ measures how unlike they are. $\tau^2$ is the REML estimate. The posterior of
$\rho_j$ given $\mu$ is normal with mean $(\tau^2 \hat r_j + v_j \mu)/(\tau^2 + v_j)$ and variance
$\tau^2 v_j/(\tau^2 + v_j)$; $\mu$ is normal at its REML estimate with variance
$1/\sum_j (v_j + \tau^2)^{-1}$. F2 integrates the product of the k cell pass probabilities over
that joint posterior by Monte Carlo (4,000 draws). This replaces rev 2's two branches. Rev 2 used
$s^2 + \tau_{80}^2$, the predictive variance of a new arm, which fired in 80 percent of
homogeneous regimes and capped one cell at 0.879.

Operating characteristics (`sizing4.py`, 200 simulated pilots per row, $s = 0.0354$):

| pilot P | k | arms | P(stop) | chosen R: median / 90 % / 99 % | true family pass at the chosen R: min / mean |
| ---: | ---: | --- | ---: | --- | --- |
| 3,200 | 16 | all $\rho = 1$ | 0.000 | 3,600 / 4,800 / 6,000 | 0.987 / 0.991 |
| 3,200 | 17 | all $\rho = 1$ | 0.000 | 3,600 / 4,800 / 5,600 | 0.987 / 0.991 |
| 3,200 | 32 | all $\rho = 1$ | 0.000 | 3,600 / 4,400 / 5,600 | 0.975 / 0.983 |
| 3,200 | 16 | one arm at 0.96 | 0.075 | 4,800 / 8,800 / 14,400 | 0.478 / 0.657 |
| 3,200 | 32 | one arm at 0.96 | 0.000 | 4,400 / 6,000 / 10,000 | 0.472 / 0.601 |
| 1,600 | 16 / 17 / 32 | all $\rho = 1$ | 0.015 / 0.005 / 0.000 | 99 %: 9,648 / 12,416 / 11,204 | min 0.987 / 0.987 / 0.975 |
| 400 (20 pilots) | 16 / 17 / 32 | all $\rho = 1$ | 0.00 / 0.25 / 0.20 | | |

So with $P = 3{,}200$ the rule never stops a calibrated study, and the family pass probability at
the chosen R is at least 0.975 because F1 holds there. The 400-replicate pilot stops a fifth of
calibrated studies through upward REML noise in $\tau$, so it is not used. One arm at true ratio
0.96 is not perfectly calibrated. The posterior shrinks it toward the other arms, so R does not
rise far enough to make it pass. That is the intended behaviour: raising R to pass a miscalibrated
arm would buy a pass. Such an arm reads red, and the declared reading of section 5.6 diagnoses it.

Provisional R for the budget is the 99th percentile under homogeneity, rounded up: **6,000 for
each study** (S1 k = 16, S2 k = 17, S3 k = 32). The fresh pilot sets the declared R.

**Calibration controls.** At R = 6,000 the SE-ratio interval half-width is
$h = 2.576 \times 0.0354 \times \sqrt{400/6000} = 0.0235$.

| control | expected ratio | requirement checked by the design test |
| --- | --- | --- |
| `shrunken_se_control` (0.8) | 0.80 times the positive's ratio | upper limit below 0.93 with probability above 0.999 |
| `noise_control` | $(1 + \sigma^2_{\mathrm{eff}}/\sigma^2_\infty)^{-1/2}$, from $1/\sqrt2 = 0.71$ (efficient fit) up toward 1 as the GLM fit becomes inefficient; both $\sigma$ exact from the weighted realization | predicted ratio plus $h$ below 0.93. That needs $\sigma_\infty < 2.15\,\sigma_{\mathrm{eff}}$ at R = 6,000, and $\sigma_\infty < 2.22\,\sigma_{\mathrm{eff}}$ at R = 10,000 (nit: rev 2 wrote 2.1). Measured: `high` on (0.25, 0, 3.5), $\sigma_\infty/\sigma_{\mathrm{eff}} = 8.239/8.152 = 1.01$ |
| `inflated_se_control` | $\sqrt{(v_a+v_b)/\mathrm{Var}(D_a - D_b)}$: 1.361 to 1.400 on $L_R$ (section 4.2) | lower limit above 1.07 with probability above 0.999 |

**Bias families** (`double_robustness`, `sequential_double_robustness`, `targeting_necessity`,
`censoring_necessity`, `categorical_probability_necessity`, `rule_necessity`, `policy_necessity`).
A positive passes when the 99 percent interval of its standardized bias lies inside $\pm 0.25$.

| R | largest true bias with pass probability 0.99 | pass probability at bias 0.15 SD |
| ---: | ---: | ---: |
| 1,000 | 0.095 SD | 0.72 |
| 1,200 | 0.108 SD | 0.81 |
| 2,000 | 0.140 SD | 0.96 |
| 3,000 | 0.160 SD | 0.997 |

The design test pilots each positive with 1,000 replicates (bias SD 0.032), predicts its true
bias, and takes R from {1,000, 1,200, 2,000, 3,000, 4,000} as the smallest value whose family pass
probability is at least 0.95. Provisional R: 2,000. Every positive below has exact bias 0 on the
frame (H2 for the necessity positives, Díaz et al. Lemma 4 for the S3 patterns, recorded at most
$2.2\times10^{-16}$).

**The control floor and the sampling SD (rev 4: review rev 3 blocker and minor 1).** Each control's
exact displacement at its n must be at least 3:

$$d = \frac{\lvert b_c\rvert}{\sigma_c/\sqrt n} \ge 3,$$

with $b_c$ the control's exact bias on the weighted frame and $\sigma_c$ the **true sampling SD**
of the control estimator per unit. The shipped bias verdict divides each cell's errors by the
cell's own empirical SD (`tests/studies/evidence/inference.py:168`, `standardized_bias_verdict`,
`np.std(errors, ddof=1)`), so $\sigma_c$ is the SD that verdict reads. The reported curve omits the
outcome-fit terms when the mechanism is wrong or the fit is untargeted, so it is not used.
`tests/long_horizon_sampling_sd.py` computes $\sigma_c$ from the stacked estimating equations of
every node regression, every fluctuation and the estimate: a numerical Jacobian $M$ and the
per-point influence function $-M^{-1}\phi_i$ on the weighted frame. Monte Carlo check
(`_x39/rev4/mc_*.log`, 400 draws each, one `cleverly` fit per draw):

| control | n | exact bias | MC bias | MC SD (MC error) | exact $\sigma_c/\sqrt n$ | reported curve |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C1 both wrong, `respond_vs_never`, K = 5, m = 2 | 10,000 | +0.0517 | +0.0517 | 0.0308 (0.0011) | 0.0314 | 0.0887 |
| untargeted intercept, `coin`, K = 5, m = 2 | 4,000 | -0.0448 | -0.0454 | 0.0100 (0.0004) | 0.0096 | 0.0146 |
| untargeted W-blind GLM, `respond`, K = 3, m = 2 | 8,000 | -0.0184 | -0.0182 | 0.0113 (0.0004) | 0.0109 | 0.0133 |

Each exact SD lies within one MC error of the measured SD. The reported curve is off by a factor
of 1.2 to 2.8. With $d \ge 3$ the standardized bias of the control is at least 3, so its 99 percent
interval leaves $\pm 0.25$ with probability above 0.999 at any R on the ladder. The floor is the
rev-3.1 floor; only its SD changes.

**The declared candidate rule (rev 4).** Every control family has an ordered candidate list,
computed on the exact frame before any pilot. The pick reads no estimator output.

1. **Stage A.** Each candidate at $n' = \max(n_{\mathrm{cell}}, n_{\kappa,+})$, where
   $n_{\kappa,+}$ is the positive's $n_\kappa$ from $\max(\kappa_{D^*}, \kappa_{\mathrm{curve}})$
   of the positive's own learner. The first candidate in list order with $d \ge 3$ wins.
2. **Stage B.** Otherwise each candidate at the smallest multiple of 4,000 that is at least $n'$
   and gives $d \ge 3$, at most $N_{\max} = 128{,}000$. The smallest n wins, the least favourable n
   that the rule admits, as in section 5.1. A tie goes to list order.
3. **Stage C.** Otherwise the family's declared law step: the section 5.1 grid laws with
   $B \ge 0.25$ in the fallback order (most support-depleted first). For censoring each law is
   crossed with $\gamma_C \in (1, 2, 4)$, smaller first. A law qualifies only when the positive's
   $D^*$ meets the tail criterion at $n \le N_{\max}$ and every followed path keeps cumulative
   probability at least $10^{-6}$. On the first law where a candidate reaches $d \ge 3$ at
   $n \le N_{\max}$, stages A and B pick on that law.
4. **Stop.** If no stage picks, the control is not declared. The plan names the cell, the claim it
   would carry, and the exact witness that carries that claim on the frame (table below).

The outcome-learner ladder, shared by every family that varies the learner: O1 the declared GLM,
O2 the W-blind GLM (the declared GLM without the $W$ column), O3 intercept only, O4 the L-blind GLM
(baseline $W$ only). With the known mechanism the targeted positive is unbiased for every rung
(H2). **Disclosure.** O4 and the stage-B "smallest n" order were added after the first pass of the
`targeting_necessity` cell `respond`, K = 3, m = 3 found no pick among O1 to O3 and stage B read the
list order. Every cell was then recomputed with the four-rung list and the smallest-n order. No
other rule changed after a reading.

| family | quantity, cell law | candidates in order | stage C |
| --- | --- | --- | --- |
| `targeting_necessity` | `policy` and `respond` mean, K = 3, 4, 5, each on its section 5.1 law | control: `untargeted_plugin` with O1, O2, O3, O4; positive: the targeted fit with the same rung | none needed |
| `double_robustness` `both_wrong` | `respond_vs_ref`, K = 5, $L_R$ | C1 to C5 (table below) | none needed |
| `censoring_necessity` | `policy` mean, K = 5 | retention set to 1 in the cumulative ratio, with O1 to O4 | law $\times \gamma_C$ |
| `categorical_probability_necessity` | `mix` mean, K = 5, m = 3 | `HorizonComplementMechanism` at node K with O1 to O4, then at every node with O1 to O4 | law |
| `policy_necessity` | `policy` mean, K = 5 | `uniform`; `mix_node1` (the node-1 density at every node); `mix_norot` (the base row without its rotation); `mix_reversed` (arm order reversed) | law |
| `rule_necessity` | `respond` mean, K = 5 | `lagged` (section 4.2); `reversed` (top arm when $L_t = 0$, and when $W < 2$ at node 1) | law, then K = 4 and K = 3 on the same scan |
| S3 pattern controls | `respond_vs_low`, K = 5, m = 3, $L_R$ | pairs (R, M), R in O1, O2, O3, O4 (outer), M in M1 constant, M2 W-blind, M3 W-blind with retention 1 (inner) | node set: `node3_both_wrong` then `odd_both_wrong` (section below) |

The m = 2 `policy_necessity` candidates `uniform`, `mix_node1` and `mix_norot` coincide, because
the binary `coin` row does not rotate on $A_{t-1}$.

**`targeting_necessity` picks** (`_x39/rev4/tg_{K}_{m}_{plan}.log`). The positive's exact bias is
0. The **targeting move** is the targeted estimate minus the untargeted one; on the frame it equals
$-b_c$. Every cell's move is at least 3 sampling SDs, which is the material, nonzero targeting
update the roadmap row names. The declared GLM (O1) reads 0.02 to 0.33 SD in 10 cells, and 0.97 and 1.79
SD for `mix` at m = 3, K = 4 and 5. No O1 cell reaches 3 SD, as the review found.

| m | quantity | K | law | rung | n | $b_c$ (= minus the move) | $\sigma_c$ per unit | $d$ |
| ---: | --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| 2 | `coin` | 3 | $L_R$ | O3 | 4,000 | -0.0316 | 0.534 | 3.74 |
| 2 | `coin` | 4 | $L_R$ | O3 | 4,000 | -0.0382 | 0.561 | 4.30 |
| 2 | `coin` | 5 | $L_R$ | O3 | 4,000 | -0.0448 | 0.605 | 4.68 |
| 2 | `respond` | 3 | $L_R$ | O3 | 12,000 | -0.0295 | 1.007 | 3.21 |
| 2 | `respond` | 4 | $L_R$ | O3 | 16,000 | -0.0324 | 1.255 | 3.27 |
| 2 | `respond` | 5 | $L_R$ | O3 | 16,000 | -0.0399 | 1.600 | 3.16 |
| 3 | `mix` | 3 | $L_R$ | O3 | 4,000 | -0.0286 | 0.533 | 3.39 |
| 3 | `mix` | 4 | $L_R$ | O3 | 24,000 | -0.0239 | 0.559 | 6.63 |
| 3 | `mix` | 5 | (1, 0.05, 3.5) | O3 | 96,000 | -0.0238 | 0.602 | 12.25 |
| 3 | `respond` | 3 | $L_R$ | O4 | 80,000 | -0.0182 | 1.690 | 3.05 |
| 3 | `respond` | 4 | $L_R$ | O3 | 56,000 | +0.0302 | 2.309 | 3.09 |
| 3 | `respond` | 5 | $L_R$ | O3 | 116,000 | +0.0550 | 3.159 | 5.93 |

With O3 the fit is constant from node K, so $\varepsilon_t = 0$ for $t < K$ and the move is the
node-K update. The per-node witness of section 4.2 carries a nonzero update at every node.

**The both-wrong controls (M3), scored on the sampling SD.** The list is unchanged:

| candidate | mechanism (probability columns) | outcome learner |
| --- | --- | --- |
| C1 | constant: per-node marginal arm and retention probabilities | the declared GLM |
| C2 | W-blind: treatment given $(L_t, A_{t-1})$, retention given $(L_t, A_{t-1}, A_t)$, the true projections with $W$ marginalized | the declared GLM |
| C3 | W-blind, as C2 | W-blind GLM |
| C4 | W-blind treatment as C2, retention set to 1 | W-blind GLM |
| C5 | confounder-blind: treatment given $A_{t-1}$ only, retention set to 1 | intercept only |

`respond_vs_ref__k5__both_wrong` on $L_R$ (`bw_5_2.log`, `bw_5_3.log`): $d$ on the reported curve
(rev 3.1) and on the sampling SD (rev 4).

| m, n | | C1 | C2 | C3 | C4 | C5 | pick |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2, 40,000 | reported curve | 1.17 | 3.46 | 2.38 | 3.80 | 1.84 | rev 3.1: C2 |
| | sampling SD | **3.30** | 2.94 | 2.65 | 2.60 | 2.88 | stage A: **C1** at 40,000 |
| 3, 48,000 | reported curve | 0.10 | 0.63 | 2.04 | 3.20 | 1.88 | rev 3.1: C4 |
| | sampling SD | 0.82 | 0.64 | 2.21 | 2.21 | 2.97 | stage B: **C5** at 52,000 ($d$ 3.09) |

The rev-3.1 picks fail the floor on the sampling SD (C2 2.94, C4 2.21), as the review measured
(2.93 and 2.27). The bias is $+0.0517$ (C1, m = 2) and $+0.0894$ (C5, m = 3). The m = 3 control
cell runs at 52,000; its positives stay at 48,000.

**The other necessity picks.** Positive exact bias 0 in every row.

| family, study | m | law, $\gamma_C$ | candidate | n | $b_c$ | $\sigma_c$ per unit | $d$ | log |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| `censoring_necessity`, S1 (`LTMLE`) | 2 | $L_R$, $\gamma_C = 2$ (stage C) | retention 1, O3 | 36,000 | -0.0173 | 1.048 | 3.14 | `censcan_2.log` |
| `censoring_necessity`, S2 (`LTMLE`) | 3 | (0.75, 0.05, 3.5), $\gamma_C = 2$ (stage C) | retention 1, O4 | 128,000 | -0.0116 | 1.369 | 3.04 | `censcan_3.log`, `censcan_3_part2.log` |
| `censoring_necessity`, S3 (`SDR`) | 2 | $L_R$, $\gamma_C = 1$ | retention 1, O3 | 16,000 | -0.0188 | 0.746 | 3.19 | `censcan_2_sdr.log` |
| `censoring_necessity`, S3 (`SDR`) | 3 | (1, 0.05, 3.5), $\gamma_C = 1$ | retention 1, O3 | 116,000 | -0.0105 | 1.188 | 3.02 | `censcan_3_sdr.log` |
| `categorical_probability_necessity`, S2 (`LTMLE`) | 3 | none of 35 qualifying laws | **no pick: refused** (below) | | | | | `nec_third_5_3.log`, `thirdscan*.log` |
| `categorical_probability_necessity`, S3 (`SDR`) | 3 | (1, 0.05, 3.5) | every-node complement, O3 | 96,000 | -0.0140 | 1.415 | 3.06 | `s3_third_5_3.log` |
| `policy_necessity`, S1 (`LTMLE`) | 2 | $L_R$ | `mix_reversed` (stage B) | 16,000 | -0.0511 | 1.970 | 3.28 | `nec_policy_5_2.log` |
| `policy_necessity`, S2 (`LTMLE`) | 3 | (1, 0.05, 3.5) | `mix_node1` (stage A) | 96,000 | +0.0334 | 2.250 | 4.60 | `nec_policy_5_3.log` |
| `policy_necessity`, S3 (`SDR`) | 2 | $L_R$ | `mix_reversed` (stage B) | 16,000 | -0.0511 | 1.973 | 3.28 | `s3_policy_5_2.log` |
| `policy_necessity`, S3 (`SDR`) | 3 | (1, 0.05, 3.5) | `mix_node1` (stage A) | 96,000 | +0.0334 | 2.251 | 4.60 | `s3_policy_5_3.log` |
| `rule_necessity`, S1 (`LTMLE`) | 2 | (0.5, 0, 3.5) (stage C) | `reversed` | 116,000 | +0.0437 | 4.950 | 3.01 | `rulescan_2.log` |
| `rule_necessity`, S2 (`LTMLE`) | 3 | (0.75, 0.1, 3.5), **K = 3** (stage D) | `reversed` | 112,000 | +0.0418 | 4.637 | 3.02 | `rulescan_3_k3.log` |

Two steps were declared after an earlier stage stopped, and the plan says so: the
`rule_necessity` K step (K = 4, then K = 3, each over the same law scan) after the m = 3 K = 5
law scan found no law, and the S3 node-set step below. The censoring law $\times \gamma_C$ step and
the third-arm law step follow the stage-C form above. The third-arm law scan scored all eight
candidates on the first five qualifying laws, where the six candidates other than every-node O2
and O3 need at least $2.8\times10^7$ rows. On the remaining laws it scored those two leading
candidates only (`THIRD_FAST=1`). The design test scores all eight on every law.

**Refused controls (stop).** A control that cannot reach 3 sampling SDs at $n \le N_{\max}$ on any
declared candidate is not declared. Declaring it would publish a control that passes, which
section 5.6 calls a design defect. Each claim keeps its exact evidence:

| refused cell | best reading | what carries the claim |
| --- | --- | --- |
| S2 `third_arm__k5__binary_complement` (`LTMLE`, m = 3) | every-node complement, O3: n 296,000 on (0.25, 0.05, 5.5); on the cell law (1, 0.05, 3.5) every-node O2 needs 880,000. On the cell law the control's sampling SD is 2.6 to 2.7 per unit for `LTMLE`, against 1.4 to 1.5 for `SDR` | the exact third-arm witness of section 4.2 for `LTMLE` (curve departure per node, estimate move at every node), and the S3 `SDR` sample control on the same mechanism code (`HorizonComplementMechanism`) |
| S2 `rule_necessity` at K = 4 and K = 5 | K = 5: best `reversed` 348,000 on (0.25, 0, 5.5); K = 4: best `reversed` 140,000 on (0.25, 0, 5.5); both above $N_{\max}$ | the S2 K = 3 sample control above, the S1 K = 5 sample control, and the every-node lagged-rule witness at K = 3, 4, 5 for both arm counts (section 4.2) |

**The S3 multiply robust patterns (rev 4, review rev 3 major 4).** Quantity `respond_vs_low`,
K = 5, m = 3, $L_R$, `SDR` with `n_folds=1`. The patterns are declared node by node for a pair
(R, M), with R an outcome rung and M a wrong mechanism:

| cell | nodes 1, 3, 5 | nodes 2, 4 | role |
| --- | --- | --- | --- |
| `P_odd` | true mechanism, outcome learner R | `OracleOffsetGLM`, mechanism M | positive (`SDR`) |
| `P_even` | `OracleOffsetGLM`, mechanism M | true mechanism, outcome learner R | positive (`SDR`) |
| `node3_both_wrong_control` | as `P_odd`, except node 3: mechanism M with R | as `P_odd` | control, stage A and B candidate |
| `odd_nodes_both_wrong_control` | mechanism M with R at every odd node | as `P_odd` | control, stage C candidate |
| `ltmle_P_odd_control` | as `P_odd` | as `P_odd` | control: `LTMLE` with the `P_odd` nuisances |

Each positive has one right nuisance at each node, so `SDR` equals the truth on the frame (Díaz et
al., Lemma 4); all 12 pairs read at most $2.2\times10^{-16}$. `LTMLE` is multiply robust only with
one switch point (Lemma 2), so the alternating pattern biases it. The mechanism list is M1
constant, M2 W-blind, M3 W-blind with retention 1, the S1 and S2 both-wrong mechanisms. Each
candidate's mechanism is fixed for the pattern first, so the positive and its controls share it.
The pair list is R in (O1, O2, O3, O4), outer, M in (M1, M2, M3), inner. A pair qualifies when both
controls reach $d \ge 3$ at $n \le N_{\max}$, each at its own smallest n at least $n'$. The pair
with the smallest largest n wins.

Stages A and B with `node3_both_wrong_control` found no pair: its best reading needs 428,000
(R = O3, M = M1, `s3_patterns.log`). One wrong node is a single product term, too small against a
K = 5 sampling SD of 5.5 to 7.6 per unit. **Stage C (node set, declared after stages A and B
stopped)** replaces it by `odd_nodes_both_wrong_control`, which breaks the pattern at every node
where `P_odd` relies on its mechanism (`s3b.log`):

| pair | positives' $n_\kappa$ | `odd_nodes_both_wrong` $b_c$, $\sigma_c$, n for $d \ge 3$ | `ltmle_P_odd` $b_c$, $\sigma_c$, n for $d \ge 3$ |
| --- | ---: | --- | --- |
| O3, M1 (**pick**) | 56,000 | +0.2203, 9.380, 20,000 | +0.0616, 5.511, 72,000 |
| next best: O3, M3 | 48,000 | +0.0543, 5.454, 92,000 | +0.0018, 6.478, 121,224,000 |

Declared cells: `P_odd` and `P_even` at 56,000 (gated bias) and at 4,000 (reporting);
`odd_nodes_both_wrong_control` at 56,000 ($d = 5.56$); `ltmle_P_odd_control` at 72,000
($d \ge 3$ from the unrounded bias; 2.999 from the rounded values shown). The page states that the necessity side is shown for breaking the pattern at every
odd node at once, not at one node. The exact witness of section 4.2 shows the one-node break on the
frame: `node3_both_wrong` moves the estimate by $+0.0339$ for the picked pair.

**Root-n ladder.** R = 1,000 per rung. Positive rungs need true coverage at least 0.9394 for a 0.99
pass at R = 1,000 (`sizing2.log`). The control rung at 4,000 passes under the shipped rule
(`tests/studies/evidence/property_verdicts.py:318-321` at `bb7a0ce` and at `origin/main`
`300df99b`):

```python
summary.loc[small, "passed"] = (
    summary.loc[small, "coverage_ci_upper"] < 1.0 - margins.alpha
) | (summary.loc[small, "coverage_ci_lower"] >= margins.coverage_floor)
```

with `alpha = 0.05` and `coverage_floor = 0.90` (`registry.py:36`, `:41`). So the control rung
passes when its coverage interval lies wholly below 0.95, or when its lower limit is at least 0.90.
It fails only when its interval reaches 0.95 and its lower limit falls below 0.90 (rev 3.1
paraphrased this as "clear of 0.95 on one side", review rev 3 minor 2). The design test computes
the rung's pass probability under this rule from the oracle-curve prediction and a
1,000-replicate pilot, and it diagnoses before declaration a rung whose pass probability is below
0.99.

**Type I error and power.** R = 2,000 per cell. Size: the rejection interval's upper limit must be
at most 0.10; at true size 0.05 the half-width is 0.0126, so it passes above 0.999. Power: the
exact power $\Phi(\lvert\Delta\rvert\sqrt n/\sigma_\infty - 1.96)$ of `coin_vs_coinlast` on $L_R$
must be at least 0.90 (floor 0.80). At the cell's criterion n of 4,000 it is 0.15, so n rises for
this cell only, which moves it further into the regime. On $D^*$, $\Delta = 0.0176$ and
$\sigma_{\mathrm{eff}} = 1.181$ need $n \ge (1.96 + 1.2816)^2 (1.181/0.0176)^2 = 47{,}326$, so
n = 48,000 with power 0.904 (`ec_5_2_pilot.log`). The design test recomputes with $\sigma_\infty$
and raises n again if it reads below 0.90. The sharp-null cell runs at the same n.

**Band, overfitting, learned mechanism, support loss.** R = 2,000 per cell. The band's positive
reads the coverage floor: true band coverage at least 0.9293 gives a 0.99 pass at R = 2,000. The
overfitting positive's pass probability comes from a 3,200-replicate pilot of its SE ratio, as F2
reads it. The in-sample control must fall below 0.85 with probability above 0.999. Reporting cells
carry no verdict; 2,000 replicates put the coverage half-width near 0.013.

**Primary truth rows (rev 4).** A truth row passes when the 99 percent bias interval lies inside
0.25 SD and the coverage interval's lower limit is at least 0.90 (`performance.py:194`). At
R = 1,200 a row passes with probability 0.99 when its true coverage is at least 0.9365 and its true
bias at most 0.108 SD (`sizing2.log`). The design test predicts every truth row from a 400-replicate
Python pilot of its gating scenario (same law, same n). Each study's product over its truth rows
must be at least 0.95. R is the smallest value on {1,200, 2,000, 3,000} that reaches it. Otherwise
the row stops and diagnoses. Rev 3.1 also sized margins rows here; they leave with the comparator.

### 5.4 Primary scenarios

**Per-scenario n (Q10(a), adopted; kept in rev 4).** Today a study record carries one n
(`tests/canonical/regenerate.py:1087`). X39 changes the primary driver so that each scenario
carries its own n: `StudyRecord` gains a per-scenario n, the schema validation and the manifest
record it, and `draw_and_fit` receives it per scenario. The change is shared harness code, so it
lands as its own commit with its own tests (step 4a0) and is reviewed with the plan (step 5). A
record whose scenarios share one n behaves as today, so no committed study moves. Each scenario
runs at the largest $n_\kappa$ over the rows it gates, on its law, rounded up to 4,000. A scenario
whose plans include one that fails on $L_R$ splits by law (rev 3.1). The $L_R$ scenario fits the
plans whose rows meet the criterion there. Each fallback law of section 5.1 that some row of the
scenario needs gets one companion scenario. The companion fits the reference and the plans of the
rows it gates, at the n of those rows.

**The gating scenario of a row (rev 4, review rev 3 minor 6).** One estimator configuration is an
(estimator, fold count) pair. Among the scenarios of one study that fit a row with the row's
configuration on the row's law, the row is gated in the scenario with the smallest n that is at
least the row's $n_\kappa$. A tie goes to the scenario listed first in the table below. Every
other fit of that row is a reporting row. The design test prints the gating scenario of every row.
For example, the `low` mean at K = 5, m = 3 on $L_R$ is gated in `sdr_policy_k5` (48,000), not in
`sdr_categorical_k5` (116,000). A cross-fitted scenario is a different configuration. So
`categorical_k5_crossfit` and `sdr_categorical_k5_crossfit` gate their own rows as rows of the
cross-fitted estimator, with the same truth-row rule as every other scenario.

Each scenario fits with its law's mechanism, passed as probability columns, and quasibinomial GLM
outcome regressions (least squares on the transform for `SDR` before the horizon).
`g_bounds=(1e-8, 1)`. No comparator runs. `draw_and_fit` returns
`PhaseResult(samples=None, truths=None)`, so no sample is written, archived or handed off.

| study | scenario | law, n | K, m | folds | plans (reference first) | gated rows that set n ($n_\kappa$) |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | `binary_k3` | $L_R$, 4,000 | 3; 2 | 1 | `never`, `always`, `respond`, `switch` | every row (largest: `always`, 2,030) |
| S1 | `binary_k4` | $L_R$, 16,000 | 4; 2 | 1 | as above | `always` (12,053) |
| S1 | `binary_k5` | $L_R$, 76,000 | 5; 2 | 1 | `never`, `always`, `respond`, `switch`, `coin`, `coinlast` | `always` (75,504); every row is gated on $L_R$ |
| S1 | `binary_k5_msm` | $L_R$, 48,000 | 5; 2 | 1 | `dur0` to `dur5` (treat through node $j$, then stop); working model intercept + duration, identity link, unit weights; rows: the two coefficients only | intercept (47,113, `ec_msm.log`) |
| S2 | `categorical_k3` | $L_R$, 28,000 | 3; 3 | 1 | `low`, `high`, `respond`, `switch`, `mix`, `mixlast` | `high` (27,896) |
| S2 | `categorical_k4` | $L_R$, 128,000 | 4; 3 | 1 | `low`, `respond`, `switch`, `mix`, `mixlast` | `switch` (126,713), `switch_vs_low` (96,085) |
| S2 | `categorical_k4_high` | (0.75, 0.1, 3.5), 108,000 | 4; 3 | 1 | `low`, `high` | `high` (106,415) |
| S2 | `categorical_k4_static` | (1, 0, 4.5), 124,000 | 4; 3 | 1 | `low`, `high` | `high_vs_low` (121,829) |
| S2 | `categorical_k5` | $L_R$, 116,000 | 5; 3 | 1 | `low`, `respond`, `mix`, `mixlast` | `respond` (115,291), `mixlast` (85,128), `mix_vs_mixlast` (83,950); the `mix` mean reports |
| S2 | `categorical_k5_static` | (0.5, 0.05, 3.5), 124,000 | 5; 3 | 1 | `low`, `high`, `switch` | `high_vs_low` (123,271), `switch` (119,056) |
| S2 | `categorical_k5_switch` | (0.5, 0.1, 3.5), 72,000 | 5; 3 | 1 | `low`, `switch` | `switch_vs_low` (68,013) |
| S2 | `categorical_k5_high` | (0.25, 0, 3.5), 64,000 | 5; 3 | 1 | `low`, `high` | `high` (63,602) |
| S2 | `categorical_k5_mix` | (1, 0.05, 3.5), 96,000 | 5; 3 | 1 | `low`, `mix` | `mix` (92,984) |
| S2 | `categorical_k5_crossfit` | $L_R$, 116,000 | 5; 3 | 5, identical realized assignment | `low`, `respond`, `mix`, `mixlast` | as `categorical_k5`, gated as rows of the cross-fitted estimator |
| S3 | `sdr_binary_k3`, `_k4`, `_k5` | $L_R$, 4,000 / 16,000 / 76,000 | 3, 4, 5; 2 | 1 | `never`, `always`, `respond`, `switch`, `coin` | as `binary_k*` |
| S3 | `sdr_categorical_k5`, `sdr_categorical_k5_crossfit` | $L_R$, 116,000 | 5; 3 | 1 and 5 | as `categorical_k5` | as `categorical_k5`; the five-fold scenario gates its rows as rows of the training-fold recursion |
| S3 | `sdr_categorical_k5_static`, `_switch`, `_high`, `_mix` | as the S2 companions | 5; 3 | 1 | as the S2 companions | as the S2 companions |
| S3 | `sdr_policy_k5` | $L_R$, 48,000 | 5; 3 | 1 | `low`, `mix`, `taper` | `taper_vs_low` (42,420); the `mix` and `taper` means and `taper_vs_mix` report |
| S3 | `sdr_policy_k5_mix` | (1, 0.05, 3.5), 96,000 | 5; 3 | 1 | `low`, `mix`, `taper` | `mix` (92,984), `taper_vs_mix` (93,227) |
| S3 | `sdr_policy_k5_taper` | (1, 0, 3.5), 76,000 | 5; 3 | 1 | `low`, `taper` | `taper` (74,816) |

The $n_\kappa$ values come from `ec_*_pilot.log` for $L_R$ and from `_x39/rev3/perq_law.log` and
`rev3/ec_taper_*.log` for the fallback laws. Each fallback companion carries the reference so that
its contrast rows exist. A companion adds one fit set per replicate, never a plan the scenario's
gated rows do not read.

**`binary_policy_k5` (rev 4 decision).** Rev 3.1 kept a binary scenario in S2 only for the `lmtp`
policy adapter and gate G1. Without a comparator it would repeat S1's estimator and law. Its
`coin` and `coinlast` truth rows move into S1 `binary_k5`, which already runs at 76,000 on $L_R$,
and S2 loses the scenario. The two rows are rows of ordinary binary `LTMLE`, so S1 is their study.
S1's `coin` and `coinlast` property cells keep their place (section 5.2). X59 attaches the `lmtp`
policy pairing to S1 or adds a scenario there.

**Replicates.** The primary R is set by the truth-row rule of section 5.3 alone, on
{1,200, 2,000, 3,000}. Provisional R: 1,200 per scenario. Rev 3.1 also argued for 1,200 from the
reach of the per-replicate G-P and G1 gates over rare paths. That argument leaves with the gates.

**No sample hand-off.** Rev 3.1 wrote the R input per chunk, archived one summary per replicate
and kept a raw subsample (its section 5.4, M6). With no R phase none of that is needed, and none is
built. `PhaseResult(samples=None)` is the contract for a study with no reference
(`replication.py:91-107`). The primary phase writes `results.csv` and the manifest as every
reference-less study does. The design for X59 is recorded in the section "Deferred to X59".

### 5.5 The `lmtp` 9996b04 audit (deferred to X59)

The audit reading of rev 3.1 section 5.5 (verdicts 1 and 2) needed no run, and it stays true. The
pin decision, the adapters and gate G0 need R and move to X59. The section "Deferred to X59" holds
the audit table and the decision text. `docs/development/method-benchmarking.md` and
`docs/references.md` gain no `9996b04` pin in X39.

### 5.6 Declared red-cell reading, gates, bounds and budgets

**Publication policy.** Each study registers under `reporting` with its gated cells listed in its
design test as merge-blocking, as `longitudinal-sdr` does (`canonical_longitudinal_sdr.py:56-61`).
`test_long_horizon_design.py` fails if any listed gated cell is red.

**Declared red-cell reading** (in each study module's docstring before the declaration commit;
AGENT-BRIEF "Reading a red calibration row").

| red cell | reading |
| --- | --- |
| a primary truth row | blocks the merge; diagnosis. A defect is fixed and the run repeats under a fresh declaration |
| a calibration positive | finite-sample only when its 99 percent SE-ratio interval contains 1, its coverage interval contains 0.95, and the diagnosis finds no defect. Then it goes to an owner row. Any other red calibration row is a defect suspect: diagnose, fix, re-run. An unfixed defect never ends as an owner row |
| a control that passes | a design defect: its exact displacement was at least 3 sampling SDs. Diagnose the estimator and the design test first. Fix the control or the law under a fresh declaration, never by buying replications or lowering its floor |
| a `support_loss` or `learned_mechanism` cell | reporting; no verdict. The page states the measured values beside the exact-law prediction (section 5.2). The two-sided tripwire of section 5.2 makes a cell a defect suspect |
| a recorded fitting failure | accounted by RM39b2's `require_accounted` under `FAILURE_BOUND = 0.01` (`RM39b2-plan-rev3.md` section 6) and the module's declared clause tree. A cell over the bound is red and diagnosed |

No budget, margin, law, learner, fold count or seed moves after a verdict is seen, except under the
red-cell rule's diagnosed-defect route with a fresh declaration commit.

**Bounds per cell.**

| cells | `g_bounds` | check |
| --- | --- | --- |
| gated calibration, primary scenarios, bias families, root-n, power, band, overfitting, `learned_mechanism` | `(1e-8, 1)` | the design test asserts that the exact minimum cumulative follow probability over every followed support point of every plan of the cell's law is at least $10^{-6}$ (smallest: $4.1 \times 10^{-6}$, `mix` paths on $L_R$ at K = 5, m = 3; on the fallback laws $8.0 \times 10^{-6}$, `mix` on (1, 0.05, 3.5)), so the binding share is exactly zero. `learned_mechanism` records the binding share of its estimated mechanism |
| `support_loss` `__default_bounds` cells | `(0.01, 1)` (the `LTMLE` default, `utils/bounds.py:36`) | the page states the exact binding share per node beside the measured one (K = 5 on $L_R$: 1.5 % of `always` paths and 13 % of `coin` paths at m = 2; 4.3 % of `high` paths and 62 % of `mix` paths at m = 3, `ec_5_*_pilot.log`) |
| `support_loss` `__no_bounds` cells | `(1e-8, 1)` | as the gated cells |
| exact witnesses on the censoring-witness law $L_C$ | `(1e-12, 1)` | the exact frame needs it (section 4.2); no sample is drawn |
| `censoring_necessity` S1 on $L_R$ with $\gamma_C = 2$ | `(1e-8, 1)` | support minimum $1.2\times10^{-4}$ (`censcan_2.log`), so the bound binds on no path |

**Budgets (rev 4, Python only, bottom-up).** Each cell and scenario is one independent replicate
stream. Its cost is $1.5 \times R \times n \times (K \times \text{plans} \times u + d)$, with $u$ the
measured CPU time per row, node and plan of a K = 5 fit set and $d$ the draw time per row
(`_x39/rev4/timing4.log`, K = 5, n = 16,000 and 32,000, the m = 3 rate used for both arm counts):
$u$ = 3.4 µs (`LTMLE`, one fold), 5.0 µs (`LTMLE`, five folds), 3.3 µs (`SDR`, one fold), 5.9 µs
(`SDR`, five folds), 6.0 µs (five folds with trees), $d$ = 2 µs. The factor 1.5 is a declared
allowance for rows, influence curves, checkpoints and fixed per-fit cost; it is not measured. An
untargeted plug-in or a control counts as one more plan; a learned mechanism counts 1.5 plans; a
control that needs no new fit costs nothing. Script: `_x39/rev4/budget.py` (log `budget.log`).
Step 6 replaces every rate with the cloud smoke's measured time per replicate.

| phase | S1 | S2 | S3 | total, CPU-h |
| --- | ---: | ---: | ---: | ---: |
| F2 calibration pilots, 3,200 replicates per arm (16, 17, 32 arms) | 12 | 30 | 39 | 81 |
| bias pilots (1,000 per cell), truth-row pilots (400 per scenario), overfitting pilot (3,200) | 8 | 22 | 19 | 49 |
| property: calibration at provisional R = 6,000 | 23 | 56 | 72 | 151 |
| property: every other family | 24 | 36 | 24 | 83 |
| primary Python phase, R = 1,200 | 7 | 26 | 27 | 60 |
| **cloud total** | | | | **about 424** |

Ranges. With primary R = 3,000 (the top of its ladder) the primary phase is 150 CPU-h and the
total about 514. If every study's calibration R reaches the 16,000 ceiling, calibration adds 252
CPU-h. Rev 3.1 budgeted about 415 CPU-h in the cloud and 55 CPU-h of primary Python locally; the
R phase and its 2,666 to 3,805 local CPU-h leave with X59. The rise in the property phase comes from
the larger control n of section 5.3 (for example `rule_necessity` at 116,000 against 4,000) and
from the measured rates, which are higher than rev 3.1's scaled ones.

**Where the phases run, and how they resume.** Both phases run in the cloud on four cores. A
background command there stops at two hours.

| phase | CPU-h | wall time on 4 cores | resumes | resume mechanism |
| --- | ---: | ---: | ---: | --- |
| design-test pilots (step 3) | about 130 | about 33 h | about 17 | the RM39b2 property checkpoints, as the pilots run through `fit_properties` |
| property phase (step 8) | about 234 | about 59 h | about 30 | RM39b2's per-replicate checkpoints and its ambient checkpoint root (`RM39b2-plan.md:403-404`) |
| primary Python phase (step 9) | about 60 (150 at R = 3,000) | about 15 h (38 h) | about 8 (19) | RM39b1, merged (#285, `240274c1`): `regenerate` keeps one checkpoint per replicate under `<scratch>/checkpoints` (`tests/canonical/regenerate.py:106-107`, `:858-861`, `:1106`; `tests/studies/evidence/replication.py:178-192`). A re-run of `regenerate` with the same run key fits only the unfinished replicates; `--fresh` deletes the checkpoints |

The primary phase runs with `--skip-properties` on the declared, pushed head, after the property
artifacts exist (step 9). Each resume repeats the same command; the run key fixes the seeds, so a
resumed run writes the same bytes as an uninterrupted one. The step-6 smoke checks this on one
scenario: it stops a run after half its replicates, resumes it, and compares `results.csv` byte for
byte with an uninterrupted run. Under the best-option rule none of these numbers lowers a replicate
count, a sample size or a law.

## 6. Docs

Every reader-facing edit follows the STE rules of `CLAUDE.md` and the documentation procedure of
`docs/development/contributing.md`. After the edits: `python -m tests.prose`, judge every finding,
`python -m tests.prose --update`, record `accepted: <reason>` rows in `tests/prose-report.md`, and
`nox -s docs`.

**Evidence label (rev 4).** Every X39 page labels its evidence **property evidence**: exact-law
witnesses, registered property cells and primary truth rows. No claim is labelled
comparator-backed. Each page states that no comparator ran, links X59, and has this table, which
says what replaces each comparator reading (review rev 3, "Changes needed for Python-only
acceptance"):

| claim the comparator would read | what X39 has instead | what stays open until X59 |
| --- | --- | --- |
| per-replicate agreement of `LTMLE` with R `ltmle` 1.3-0 (G-P) | the exact witnesses of section 4.2: the curve equals `eif()` and the estimate equals `truth()` for every plan at K = 3, 4, 5, against an oracle that imports nothing from `cleverly` | sample-only paths, such as a Q clip at `1e-4` or a weight near the bound, have truth rows but no independent per-replicate check |
| equality of all-policy plans with R `lmtp` (G1) | the saturated-learner witness covers every plan at every K exactly | the same |
| stratified against pooled, MSM projection and per-fold `9996b04` pairings (margins rows) | nothing; each was a label, not a gate | the margins readings |
| a nonzero targeting move | `targeting_necessity` (a material move of at least 3 sampling SDs in every cell, section 5.3) and the per-node $\varepsilon_t$ witness (section 4.2) | none |

| page | change |
| --- | --- |
| new `docs/technical-reference/method-evidence/long-horizon-longitudinal-tmle.md` | the S1 page: what was tested, accuracy, properties, measured values, limits, the section 2.5 table, the section 5.1 criterion, the fallback rule and the law of each cell with its arm-probability range and exact diagnostics, the property-evidence label and the table above |
| new `.../long-horizon-categorical-longitudinal-tmle.md` | the same for S2, with the per-cell law (which three-level cells rest on a fallback law; only the K = 5 `high` mean and the band rest on (0.25, 0, 3.5)), the `support_loss` reading with its two-sided tripwire, and the S2 cells that section 5.3 refuses with their reason |
| new `.../long-horizon-sequentially-doubly-robust-estimation.md` | the same for S3, including the node-by-node multiply robust patterns of section 5.3, the `OracleOffsetGLM` arms (a fitted regression with an oracle offset, one plan per call), and the declared controls |
| `.../method-evidence/index.md`, `.../validation-grid.md` | three entries; grid counts derive from committed results. The grid row shows no reference |
| `.../method-evidence/red-cells.md` | only if a declared route produces an owner row |
| `docs/technical-reference/longitudinal-tmle.md` | evidence table (1296-1312): three rows and the new count (1310). A "Several decisions" subsection under "Validation issues special to this method" (1245): the weighted exact realization, the tail criterion and why it fixes n, the default bound at K = 5 with three levels, the consistency-versus-interval table, and the property-evidence label. The SDR contract (979-991): one row to the K-node evidence. Known stochastic policies (212-348): the K-node link |
| `docs/technical-reference/evidence.md` | the longitudinal table (362-383): a K-node row naming the oracle, the section 4 witnesses and the three studies, labelled property evidence; the end-of-study row at 378 and the SDR row at 380 point to the K-node evidence |
| `.../sequentially-doubly-robust-estimation.md`, `.../ordinary-categorical-longitudinal-tmle.md`, `.../cross-fitted-categorical-longitudinal-tmle.md`, `.../stochastic-categorical-longitudinal-tmle.md`, `.../ordinary-end-of-study-longitudinal-tmle.md` | each Limits row that says "two nodes" links the K-node page |
| `tests/e2e/test_ltmle.py:236` | the docstring sentence "every oracle law in this repository has two nodes" becomes false; rewrite it to name the K-node oracle |
| `docs/technical-reference/index.md` | the longitudinal row gains the three studies, as property evidence |
| `docs/development/method-benchmarking.md` | the per-scenario n of the primary driver, in the section on study records. No `9996b04` pin and no `lmtp` row change |
| `docs/references.md` | the v4 locators of section 2 and their numbering caveat (Q1). No `9996b04` lines |
| `docs/user-guide/longitudinal.md` | near line 52 and line 286: the evidence covers 3 to 5 decisions with censoring, as property evidence; below the regime the evidence pages name, weak support at later nodes gives standard errors that the measured SE ratio shows as short, and the page quotes the measured coverage beside it (section 5.2; the exact law predicts near-nominal coverage there); the default `g_bounds` binds at K = 5 with three levels; read `diagnostics.support()` |
| `docs/roadmap.md` | delete X39 and its milestone row; rewrite the "first beta is ready" bullet to link the three pages; fix every `x39-longitudinal-evidence` and `X39` reference; add the X59 row and section below. X39's acceptance line ("a registered study for each estimator, with the controls above and a pre-queue design review") needs no change before deletion |

**The X59 roadmap text (rev 4).** The milestone table gains this row, beside the other "after
beta" rows:

```
| after beta | Long-horizon comparator parity for `LTMLE` and `SDR` | no new theory; comparator setup | the X39 studies | [X59](#x59-long-horizon-comparator-parity-for-ltmle-and-sdr) |
```

The details section gains this text, after X58:

```
### X59. Long-horizon comparator parity for `LTMLE` and `SDR`

The X39 studies over three to five decisions carry property evidence only. No comparator ran. This
row adds the comparator readings that X39 deferred.

Use R `ltmle` 1.3-0 for the ordinary regimen and MSM scenarios of `long-horizon-ltmle`. Use R
`lmtp` for `long-horizon-categorical-ltmle` and `long-horizon-sdr`. The shipped cross-fit studies
pin `lmtp` at `f04a2b4`, which fits the fluctuation on training rows. Upstream `9996b04` fits it on
validation rows. Neither runs the pooled update, so label the cross-fitted `LTMLE` comparison as a
different estimator of a shared target. Complete the `9996b04` audit and choose the pin.

The X39 plan records the design: a K-node `ltmle` runner, two `9996b04` adapters and an image, the
gates G0, G-P and G1, a chunked sample hand-off, and an R budget. It also records three open
points: the source of the parity tolerance, the memory gate, and the order of the two phases.

Acceptance: each X39 study record gains its reference, with the parity gates and the margins rows
declared before the run, and a pre-queue design review.
```

## 7. Order of work and dependencies

| step | work | where | depends on |
| --- | --- | --- | --- |
| 1 | oracle module (with $\gamma_C$), estimator-side plans, the bridge witness | cloud | nothing |
| 2 | section 4 witnesses and mutations, every one with `n_folds=1`, including `KnownHorizonMechanism`, `HorizonComplementMechanism` and `NodePattern` with their unit tests and the learner-plus-columns probe of section 3.3; the K = 5 refusal tests | cloud | 1 |
| 3 | design test: the section 5.1 law assignment on $\max(\kappa_{D^*}, \kappa_{D_\infty})$, every cell and scenario n, every gating scenario, the section 5.3 candidate rules with the exact sampling SD (`tests/long_horizon_sampling_sd.py`), the witness readings of section 4.2, then the F2, bias, truth-row and overfitting pilots and the sizing floors. A pilot above n = 8,000 runs only when no study runs on the same machine, after a one-fit memory check | cloud, background, checkpointed | 2 (the curve-equals-`eif()` witness passes before any pilot is read) |
| 4a0 | per-scenario n in the primary driver (`StudyRecord`, schema validation, manifest, `draw_and_fit`); tests that a single-n record behaves as today | cloud | nothing; reviewed in step 5 |
| 4a | study modules (primary) with `reference=None`, registration | cloud | 3, 4a0 |
| 4b | property modules on RM39b2's `fit_properties`, with the rev-3 clause trees | cloud | 3 and **the RM39b2 merge** |
| 5 | Opus high pre-queue design review, including the 4a0 harness change | plans repo | 4a0, 4a, 4b |
| 6 | cloud Python smoke: eight replicates of every primary scenario and one replicate of every property cell; CPU time per replicate, the peak memory per replicate (which sets the worker count of section 5.1), and determinism (the same seed gives the same bytes twice) | cloud | 4a, 4b, 5 |
| 7 | declaration commit: laws per quantity, n per cell and scenario, gating scenarios, R, control picks with their sampling SDs, seeds, red-cell route, bounds, budget | branch | 6, RM39b2 merged, `origin/main` merged |
| 8 | property phases | cloud, RM39b2 checkpoints | 7, X32a merged |
| 9 | primary Python phase with `--skip-properties` | cloud, RM39b1 checkpoints (section 5.6) | 8 |
| 10 | post-run review, docs, prose ledger, `nox -s docs`, PR | cloud | 9 |

**Dependencies on other rows** (TRACKER.md at plans `bf5be99`; RM39b1 state from cleverly-tmle
`origin/main`):

| row | state | effect on X39 | X39 waits? |
| --- | --- | --- | --- |
| RM39b1 (primary-phase checkpoints) | merged (#285, `240274c1`) | per-replicate checkpoints of the primary Python phase under `<scratch>/checkpoints` (`tests/canonical/regenerate.py:106-107`, `:858-861`, `:1106`; `tests/studies/evidence/replication.py:178-192`). A re-run with the same run key fits only the unfinished replicates; `--fresh` deletes them | no |
| RM39b2 (property-loop resilience) | IN PROGRESS (row 0; rev 2 merged #49, rev 3 delta `RM39b2-plan-rev3.md`; implementing on `claude/rm39b-2cuzj7`) | brings `fit_properties`, failure accounting, the property checkpoints (`RM39b2-plan.md:403-404`), the per-family clause trees and `FAILURE_BOUND = 0.01` (rev 3 sections 5 and 6) | **yes, hard**: steps 4b, 7 and 8. The property phase (section 5.6) does not start without resumable checkpoints |
| X32a | implementing, fourth declaration (row 12b) | changes `sequential.py`; promises end-of-study fits bit-identical (`X32-plan.md:131`) | steps 1 to 7 do not wait; 8 and 9 do. If X32a merges after step 6, re-run the eight-replicate Python smoke at the merged head and compare its estimates, standard errors and curves byte for byte with the step-6 bytes |
| X22, X33 | X22 waits for X32; X33 not merged | defaults bit-identical (`roadmap.md:217`) | no; the X39 smoke artifacts become their determinism witness |
| X19 | implementing | shared engine through `ipsi.py` | no; merge `origin/main` before step 7 |
| X38, X46 | not started | X46 reuses the X39 laws and the covariance controls | no |
| X4 (SDR) | merged | the SDR engine | no |
| X59 (comparator parity) | reserved (TRACKER log 2026-10-14) | carries the deferred R design | no; X59 waits for X39 |

## 8. Open questions

| # | question | answer |
| --- | --- | --- |
| Q1 | Are the theory locators settled? | Yes, except one caveat. Section 2 cites the first-hand checks of `X39-sources.md`. Díaz et al. is cited at arXiv v4 numbering, because the JASA text is paywalled; the supplement's matching Lemma 1, Lemma 3 and Theorem 3 headings suggest the journal numbering is unchanged, and the pages say so. Published page numbers (849, 853, 854) come from `docs/references.md`. Rotnitzky et al. and Luedtke et al. have no published version, so the pages cite the arXiv versions named |
| Q2 | Pin the development commit `9996b04`? | Moved to X59 (section "Deferred to X59"). The rev-3.1 answer (yes, behind G0, with a declared fallback to `f04a2b4`) is recorded there |
| Q3 | Re-point the shipped two-node cross-fitted studies to `9996b04`? | No. No result-determining change touches them, and their pages label the training-fold construction. X59 may revisit it |
| Q4 | Survival or competing-risk curves over 3 to 5 nodes? | No. The row names end-of-study studies (`roadmap.md:654`); X14 and X32 own curves |
| Q5 | Gate static plans at K = 5 on the realistic law? | Binary: yes. With $N_{\max} = 128{,}000$ the `always` mean (75,504) and `always_vs_never` (34,500) are gated on $L_R$. Three levels: no; `high` needs 4.2 million rows on $L_R$. The K = 5 `high` mean is gated on (0.25, 0, 3.5), `high_vs_low` on (0.5, 0.05, 3.5), and the K = 4 ones on (0.75, 0.1, 3.5) and (1, 0, 4.5), each the most depleted grid law that admits it (section 5.1). The static top plan on $L_R$ is a `support_loss` reporting cell with an exact-law prediction and a two-sided tripwire |
| Q6 | Three studies? | Yes, kept in rev 4 with `reference=None` each. The split lets X59 attach one reference per record (`method-benchmarking.md:205-208`) without a new registration |
| Q7 | Which contrast carries the covariance control? | `policy_vs_policylast`, "stop the policy at the last decision". Rev 1's `switch_vs_always` carries no covariance: exact corr at most 0.011 at every K and arm count |
| Q8 | How many independent pilot arms? | One stream of 3,200 replicates per gated arm, read through the study-level random-effects posterior (section 5.3) |
| Q9 | May X39 declare before X32a merges? | Only with the byte-identity smoke at the merged head |
| Q10 | Per-scenario n? | **Decided by the user: (a).** Each scenario runs at its own criterion n (section 5.4); the harness change is step 4a0 |
| Q11 | Where do the phases run? | **Decided by the user: the cloud** for the property phase, with RM39b2's per-replicate checkpoints (a hard dependency). Rev 4 also runs the primary Python phase in the cloud, resumed through the merged RM39b1 checkpoints (section 5.6). Budget and resume count in section 5.6 |
| Q12 | Raise $N_{\max}$ to 128,000? | **Decided by the user (rev 3.1): yes.** Every quantity that $L_R$ admits at $n \le 128{,}000$ runs on $L_R$; the others run on their own fallback laws (section 5.1). Feasibility is in the section 5.1 table: Python fits at 128,000 in about 1.3 GB per fit set; the R peak is unmeasured here, and G0 sets the worker count or stops a scenario whose one replicate exceeds 15 GB, without lowering n |
| Q13 | The rev-2 "corr at least 0.5" requirement of the covariance witness | **Decided by the user (rev 3.1): inflation at least 1.3** is the declared criterion, fixed before any run. Corr was a rev-2 design proxy; inflation is the SE ratio the `inflated_se_control` reads (section 4.2). On $L_R$: inflation 1.361 to 1.400, corr 0.480 to 0.537 |
| Q14 | The S2 `LTMLE` third-arm control has no candidate at $n \le 128{,}000$ on any grid law (best 296,000). Refuse it, as rev 4 does, or raise $N_{\max}$ for this one cell? | **Rev 4 refuses it** and keeps the exact `LTMLE` witness and the S3 `SDR` sample control (section 5.3). Raising $N_{\max}$ to 296,000 for one cell is a cost decision for the user; it moves no floor |
| Q15 | The S2 rule control reaches 3 SD only at K = 3 (112,000 on (0.75, 0.1, 3.5)), through a K step declared after the K = 5 scan stopped. Accept the K = 3 cell? | Rev 4 declares it and discloses the order. The K = 5 claim keeps the S1 sample control and the exact lagged-rule witness |
| Q16 | `targeting_necessity` picks the intercept rung in 11 of 12 cells, so its move is the node-K update. Is that enough for "exercise a nonzero targeting update"? | Rev 4 says yes together with the per-node witness, which shows a nonzero update at every node except the reference node 1 (asserted at one tenth of its record there) |

## 9. Commands behind the rev-2 to rev-4 numbers

Rev 2: all run from `/home/claude/cleverly-beta-plans/_x39` with
`P=/home/claude/cleverly-tmle/.venv/bin/python`, exit status 0, outputs redirected to the named log.

| command | log | gives |
| --- | --- | --- |
| `$P exactcrit.py K m s c0 B` for K in {3, 4, 5}, m in {2, 3}, on $L_R$ (0.1, 3.5, 1.0) and the rev-2 milder laws | `ec_{K}_{m}_pilot.log` ($L_R$), `ec_{K}_{m}_decl.log` (milder) | $\sigma$, $\kappa$, $n_\kappa$, minimum cumulative probability, binding share, effective fraction, pair correlation and inflation. Check: `high` at K = 5, m = 2 gives $\psi = 0.8242$, $\sigma = 3.552$, $\kappa = 4{,}720.0$, matching `truth_5_2.json` and the reviewer's `tail3.log` |
| MSM coefficients (`exactcrit.msm`) | `ec_msm.log` | $n_\kappa$ of the projection at K = 3, 4, 5 on both binary laws |
| `$P lawscan.py lawscan.jsonl` and `$P lawscan.py lawscan_lowB.jsonl 0,0.25` | `lawscan.log`, `lawscan_lowB.log` | the grid, 45 laws times 6 (K, m) |
| `$P oraclecurve.py K m s c0 B plan n,... reps` | `oc_test.log`, `oc_L2.log`, `oc_L3.log`, `oc_R3.log` | the oracle-curve table of section 5.1 |
| `$P emptycells.py m s c0 B plan n,...` | `emptycells.log` | rev-1 finding 13 |
| `$P sizing2.py`; `$P sizing3.py` | `sizing2.log`, `sizing3.log` | the bias, root-n, band and truth-row pass-probability tables |
| `OMP_NUM_THREADS=1 $P timing.py`; `$P mem.py` | `timing.log`, `mem.log` | fit-set seconds and memory at n = 8,000 |

Rev 3: run from `_x39/rev3/` with the same interpreter, `OMP_NUM_THREADS=1`, exit status 0 (each
log ends with `exit 0` where the command wrote one).

| command | log | gives |
| --- | --- | --- |
| `$P ../exactcrit.py 5 2 0.1 3.5 1.0 low dur1 dur2 dur3 dur4 dur5` | `ec_5_2_R_dur.log` | duration-plan $n_\kappa$ on $L_R$ (`dur1` 154,599), minor 1 |
| `$P ctl.py 5 m 0.1 3.5 1.0 n`; `ctl2.py`, `ctl3.py`, `ctl4.py`, `ctl5.py`, `ctl6.py` with the same law, m = 2 at 60,000 and m = 3 at 48,000; `ctl5.py 5 3 0.0 3.5 0.25 24000 ...` | `ctl_5_*_R.log`, `ctl2_5_*_R.log`, `ctl3_5_*_R.log`, `ctl4*_5_3_R.log`, `ctl5*_5_*.log`, `ctl6*_5_3_R.log` | the both-wrong candidate displacements of section 5.3 |
| `$P mut.py 5 3 0.1 c0 1.0 intercept` for $c_0$ in {3.5, 1.5}; `$P mut.py 5 2 0.1 0.5 1.0 intercept`; `GLO=1e-12 $P mutg.py K m 0.1 3.5 1.0 4 {GLM,intercept}` | `mut_*.log`, `mutg_*.log` | the $c_t \equiv 1$ shifts of section 4.2 |
| `$P sizing4.py 200 3200`; `$P sizing4.py 200 1600`; `$P sizing4.py 20` | `sizing4_3200.log`, `sizing4_1600.log`, `sizing4_smoke.log` | F1, F2 and their operating characteristics |
| `$P store.py 64000`; `$P store2.py 64000` | `store.log`, `store2.log` | per-replicate R input size |
| `$P perplan.py 5 3` | `perplan.log` | one-plan calls equal the joint call |

Rev 3.1: from `_x39/rev3/`, the same interpreter and settings.

| command | log | gives |
| --- | --- | --- |
| an inline scan of `../lawscan.jsonl` and `../lawscan_lowB.jsonl`: per (K, m) and quantity, the $L_R$ failures at 128,000, then the grid laws ordered by node-K effective fraction of the static top plan, first admitting law | `perq_law.log`, `k53_order.txt` | the fallback-law table of section 5.1 |
| `$P ../exactcrit.py 5 3 s c0 B low mix taper` on the first laws of `k53_order.txt` | `ec_taper_{s}_{c0}_{B}.log` | the `taper` and `taper_vs_mix` fallback laws (not in the lawscan plan set) |

Rev 4: from `_x39/rev4/`, the same interpreter, `OMP_NUM_THREADS=1`, at most two processes, every
log ends with `exit 0`. `engine.py` and `engine2.py` reproduce `cleverly`'s `LTMLE` and `SDR` on the
weighted exact frame (`validate.py`, `validate2.py`: agreement to about $10^{-13}$, with known,
wrong and policy mechanisms, and `OracleOffsetGLM` exact) and add the stacked-equation sampling SD.

| command | log | gives |
| --- | --- | --- |
| `$P validate.py`; `$P validate2.py 3 3` | `val_*.log`, `val2_3_3.log` | the engine against `cleverly` |
| `$P mc.py` | `mc_*.log` | the Monte Carlo check of the exact sampling SD (section 5.3) |
| `$P targeting.py K m s c0 B celln plan` for the 12 cells of section 5.3 | `tg_{K}_{m}_{plan}.log` | the `targeting_necessity` picks |
| `$P bothwrong.py 5 2 0.1 3.5 1.0 40000`; `$P bothwrong.py 5 3 0.1 3.5 1.0 48000` | `bw_5_2.log`, `bw_5_3.log` | the both-wrong picks on the sampling SD |
| `$P necessity.py {policy,rule,censoring,third} 5 m s c0 B celln` | `nec_*.log` | stages A and B of the other families |
| `$P rulescan.py m [K]`; `$P censcan.py m [ltmle\|sdr]` (resumed with `CENS_START=8` after a session limit stopped it); `$P thirdscan.py`, then `THIRD_FAST=1 THIRD_START=4 $P thirdscan.py` | `rulescan_*.log`, `censcan_*.log`, `thirdscan_full_first3.log`, `thirdscan_fast.log` | the stage-C law steps (and the rule K step) |
| `$P s3.py patterns 48000`; `$P s3b.py`; `$P s3.py necessity {policy,third} 5 m s c0 B celln` | `s3_patterns.log`, `s3b.log`, `s3_*.log` | the S3 pattern picks and the S3 necessity picks |
| `$P wit_eps2.py K m s c0 B` on $L_R$ and every fallback law | `wit2_*.log` | the per-node targeting witness |
| `$P witnesses.py {third,pseudo} K m s c0 B gamma`; `$P polwit.py` | `wit_third_*.log`, `wit_pseudo_*.log`, `polwit.log` | the third-arm, pseudo-outcome, policy-input and lagged-rule witnesses |
| `$P timing4.py`; `$P budget.py ...` | `timing4.log`, `budget.log` | the CPU cost per unit and the cloud budget of section 5.6 |

## Deferred to X59: the comparator design

The user deferred the R comparator phases on 2026-10-14. X39 builds none of the items below. The
full rev-3.1 text stays byte for byte in `_x39/X39-plan-rev3.1.md` (sha256 `bbbf69cc...`), and the
locators below point into that file. Where rev 4 changed a shared decision (the scenario list,
`binary_policy_k5`, no sample hand-off), X59 re-derives the comparator part from rev 4.

| item | rev-3.1 design, in one line | rev-3.1 location |
| --- | --- | --- |
| R `ltmle` 1.3-0 runner (S1) | a K-node `long_horizon_ltmle_runner.R` and `ltmle_horizon_adapter.R` in the shipped `cleverly-ltmle-reference:1.3-0` image: K-node `abar`, numeric `gform` from the law's columns, `stratify=TRUE`, `variance.method="ic"`, `gbounds=c(1e-8, 1)`; two calls per plan (targeted, `gcomp=TRUE`) in `binary_k*`, one per plan in the MSM scenario, projected with the joint curves | 3.4 |
| R `lmtp` adapters and image (S2, S3) | `lmtp_9996b04_crossfit_adapter.R` and `lmtp_9996b04_policy_adapter.R` that never read `regressions$fits`, guard its `data.table` structure and publish R's initial as missing; the shipped `lmtp_sdr_adapter.R` unchanged; image `cleverly-lmtp:9996b04` with `origami` and `collapse` pinned by sha256 and a `packageVersion('lmtp') == '1.5.5'` assertion | 3.4 |
| the `9996b04` audit | one fold: the same estimate and curve at both commits; five folds: `9996b04` targets each fold on its validation rows (a mean-zero stitched curve), still not the pooled update, so the cross-fitted pair is "a different estimator of a shared target". Decision: pin `9996b04`, with a declared fallback to `f04a2b4` if G0 fails | 5.5 |
| G0 | image build and version, locators, structure guard, one-fold byte identity against the shipped adapters, five-fold validation score zero to `1e-8`, and R peak memory per scenario, which sets the worker count | 5.5 |
| G-P | per replicate, $\max_r \lvert \texttt{cleverly}_r - \texttt{ltmle}_r\rvert \le \tau_{GP} = \max(0.01\,\mathrm{RMS}_{\mathrm{design}}(\mathrm{move}), 10^{-6})$, for estimands whose targeting move exceeds $10^{-4}$ | 5.4 |
| G1 | the all-policy plans (`coin`, `mix`, one and five folds) against `lmtp`, $\max_r \lvert d_r\rvert \le 10^{-6}$ | 5.4 |
| margins rows | four-leg verdicts of `comparison.py:154-200` (similarity 0.15 SD, RMSE 1.10, coverage -0.025, calibration 0.05), sized from step-6 paired SDs | 5.3, 5.4 |
| sample hand-off | R input per chunk of five or ten replicates, a 1 KB summary per replicate, a raw subsample of eight replicates per scenario | 5.4 (M6) |
| R budget | units 84.8 / 733.1 / 728.9 (S1 / S2 / S3); 2,666 to 3,805 local CPU-h for 1,200 replicates; 20 CPU-h of smoke and gates. The two `*_k5_crossfit` scenarios are 725 units, about half | 5.6 |

**Review notes for X59 (review rev 3, not scored).**

- A. $\tau_{GP}$ comes from "the scenario's 400-replicate pilot", but that pilot is Python and runs
  in the cloud, where R never runs. R's move (`ltmle` targeted minus `gcomp=TRUE`) is not available
  at the design step. X59 must compute it locally, or define the move from `cleverly`'s own
  targeted fit minus `untargeted_plugin`.
- B. G0's memory gate measures one replicate in a fresh process. A worker holds a chunk and grows
  its heap over many replicates, and the design does not say what is measured (the R process
  high-water mark or the container's cgroup peak). X59 should measure a full chunk in one worker,
  read the cgroup peak, and run with `--memory` set.
- C. The chunked hand-off assumes that R consumes each chunk as Python writes it. The shipped driver
  runs the Python phase to the end first, so all chunks exist at once (12, 85 and 73 GB at rev-3.1
  sizes). X59 must either interleave the two phases or budget that disk.
