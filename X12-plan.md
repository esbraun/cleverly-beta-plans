# X12 plan: modified treatment policies beyond the additive point shift

**Revision 2 (2026-10-03).** Adopts all 17 findings of `X12-plan-review.md` (none rejected) and the orchestrator's confirmations: longitudinal `msm=` over MTP cells ships in X12 (R8 deleted for `LTMLE`, no F-row); X19(b) ships whole as `RiskRatioTilt`; the Q1 rename ships with a rename-scope table and one last regeneration of the moved artifacts; no removed-keyword refusal (R1 deleted); the same ratio array goes to both sides of every exact lmtp pairing; trim and `k` parity belong to X22. **Section 6 is binding and supersedes conflicting text in sections 1-5 and the addendum** (superseded rows are marked). Section 7 is the review disposition. Implementation starts after F1 merges.

Revision 1 (2026-10-03). Planner: opus. Worktree (read-only for the planner):
`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12`, branch `agent/beta-x12`, at
`origin/main` f71548ce. In flight first, stacked: X8 -> X24 -> X25, then X27 (pooled cross-fitted
longitudinal MSM, `X27-plan.md`) and F1 (known stochastic categorical policies, `F1-plan.md` rev 2
plus amendments). X12 starts by merging `origin/main` after F1 lands. Line numbers are at f71548ce
and will move; search by symbol.

Planning note. The planner launched three read-only research agents (point shift surface map;
pinned `lmtp` 1.5.4 internals; longitudinal engine map). The run was asked to hand back before
their reports arrived. Items marked **[verify A3]** are facts this plan could not confirm
first-hand; the implementer confirms them in step A3 before writing code, and the plan reviewer
should check them.

Sources read first-hand for this plan:

| source | copy | what was read |
| --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), JASA 118(542), 846-857 | `_x18_diaz.txt`, `_x18_diaz2.txt` (journal text); `_x12_diaz2023_arxiv.pdf/.txt` (arXiv:2006.01366v4) | Section 2 (Definition 1, Examples 1-3, randomizer, page 848-849); Section 3 (Assumptions 1-3, Theorem 1, survival encoding, pages 849-850); Section 4 (non-differentiability of the threshold policy, Assumption 4, Equation (3), the discrete $g^d$, "d does not depend on P", page 850); Theorem 2, Lemma 1, page 851; Section 5.2 Steps 1-4 and Theorem 3, pages 852-853; Lemma 2; Section 5.4 (density ratio via classification) from the preprint, whose section number the journal text also uses ("In Section 5.4 we present ...", page 851) |
| Díaz and van der Laan (2012), Biometrics 68(2), 541-549 | PMC4117410, `_x12_diaz2012.txt` | Section 2 identification, Equation (4) $\Psi=E\{\bar Q(A+\delta(W),W)\}$, Result 1 (EIF, Equation (5)), Result 2 (double robustness under $\sup_a w(g_0)<\infty$), Section 3.1 positivity (Equation (7)), Section 4 estimators |
| Hoffman, Salazar-Barreto, Williams, Rudolph and Díaz (2024), Epidemiology 35(5) | arXiv:2304.09460, `_x12_hoffman2024_arxiv.txt` | Examples 3-5 and 8 (threshold, randomized cessation, additive/multiplicative piecewise shifts, risk-ratio IPSI as an MTP with a randomizer), Technical Requirements appendix ("a threshold d is not piecewise smooth invertible" for a continuous exposure), practical guidance on ratio truncation ("arbitrary and the potential for bias is unclear") |
| Haneuse and Rotnitzky (2013), Stat Med 32(30), 5260-5277 | not open access (Europe PMC: `isOpenAccess: N`) | abstract only. Díaz et al. (2023) page 850 state that Assumption 4 is "a straightforward generalization of the assumption of Haneuse and Rotnitzky (2013) for τ = 1". This plan cites Haneuse and Rotnitzky for the definition only, and takes every theorem from Díaz et al. (2023) at τ = 1 |
| Díaz, Hoffman and Hejazi (2024), Lifetime Data Analysis (competing risks LMTP) | arXiv:2202.03513 (located, not read) | an author correction exists (doi 10.1007/s10985-025-09651-4); not read. Not used as a base (risk K6) |
| Díaz, Williams, Morzywołek and Rudolph (2026), arXiv:2605.24167 | abstract | MTPs that read the *history* of natural values of treatment before $t$ are new theory (out of scope, 1.6) |
| code | worktree | `interventions/shift.py` (whole), `learners/density.py` (module docstring, API list), `longitudinal/estimator.py` `_REFUSED`, `refuse_unsupported`, `longitudinal/data.py` `_encode_node_treatment`, `_TOO_MANY_LEVELS_REMEDY`; `tests/studies/canonical_shift_policies.py` head; `tests/canonical/lmtp_shift/run_study.R`; `tests/canonical/lmtp_point_adapter.R`; `docs/roadmap.md` X12, X19, X4, F1, Eligibility, DoD, red-cell owners; `docs/technical-reference/scope-and-refusals.md` rows 400-425; `F1-plan.md` (whole); `X27-plan.md` 1.1-2.1 |

---

## 1. Scope, contract, definition of done

### 1.1 What ships today

| surface | today | locator |
| --- | --- | --- |
| point additive shift | `Shift(delta, cap, name)`; $d(a,w)=a+\delta$ unless $a+\delta>$ cap. `ShiftSet.evaluate` builds `shifted`, `ratio` $h_r(A,W)$, and `ratio_at` $h_r(d_s(A),W)$ from one binned `ConditionalDensity` (Díaz and van der Laan 2011 pooled hazard). The ratio is never bounded ("No option bounds or sweeps the ratio itself") | `src/cleverly/interventions/shift.py` `Shift`, `ShiftSet`, `_ratio`; `src/cleverly/learners/density.py` |
| point fluctuation | covariate submodel over the observed and shifted doses (`ShiftSet.design`, shape `(n, S+1, S)`), `submodel_for` group `shifts=` | `shift.py` `ShiftSet.design`; `fluctuation/submodel.py`, `estimators/targeting.py` **[verify A3]** |
| point influence curve | MTP curve $h(A,W)(Y-\bar Q)+\bar Q(d(A,W),W)-\Psi$ (Díaz and van der Laan 2012 Result 1), kept apart from the regime curve | `inference/influence.py` `shift_means` |
| point refusals | `shifts=` on a non-continuous treatment; a continuous treatment with no `shifts=` or `msm=`; `msm=` with `shifts=`; cross-fitted missing-outcome shift (F21) | `estimators/tmle.py` `_check_shifts` (2658-2700), 978-990 |
| longitudinal | categorical nodes, static and dynamic regimens; F1 adds known stochastic categorical policies. `shifts=` refused by name: `_REFUSED["shifts"]` ("a modified treatment policy on a continuous dose is not written yet for a longitudinal fit. ... docs/roadmap.md X12 tracks it"). A numeric node with 10 to 20 values warns that it is read as unordered arms, and above 20 it raises `DataError` with `_TOO_MANY_LEVELS_REMEDY` (names X12) | `longitudinal/estimator.py` 216-223; `longitudinal/data.py` 1096-1150 |
| evidence | study `shift-policies` (`tests/canonical/lmtp_shift/`, 800 replicates, n = 2,000, conditional normal dose, 320 oracle bins, `lmtp` f04a2b47 through `lmtp_point_adapter.R` with exact supplied ratios, `mtp = TRUE`, `.trim = 1`); red-cell owner `RM18-comparator-density` on its paired `ate_shift[+0.25 vs natural course]` row | `tests/studies/canonical_shift_policies.py`; roadmap red-cell table |

### 1.2 The row (roadmap text at f71548ce)

Parts (a) general point-treatment policy, (b) longitudinal policy on a continuous dose,
(c) several treatment columns at one node. Acceptance: exact-law Gateaux witnesses (point and
longitudinal, coarse discrete dose); mutation controls (inverse policy, ratio at each node, node
order); registered ordinary and cross-fitted studies against `lmtp` 1.5.4 with identical folds and
exact density inputs; a re-read of `RM18-comparator-density` if the density representation
changes; the `shifts` refusal and the continuous-dose rows of the longitudinal and scope pages
updated.

### 1.3 Contract (base result, locators, steps, inherited conditions)

| item | contract |
| --- | --- |
| base result | Díaz, Williams, Hoffman and Schenck (2023). Definition 1, page 848 (an LMTP $A^d_t=d(A_t(\bar A^d_{t-1}),H_t(\bar A^d_{t-1}))$ for a user-given $d$). Theorem 1, page 849 (identification: (i) LMTP-SI under Assumptions 1, 2; (ii) LMTP under Assumptions 1, 3). Section 4, page 850: Assumption 4 (piecewise smooth invertibility), Equation (3) for $g^d_t$ on a continuous node, the discrete formula $g^d_t(a\mid h)=\sum_s 1\{d(s,h)=a\}g_t(s\mid h)$, and "d does not depend on P". Theorem 2, page 851 (EIF $\varphi_1(Z)-\theta$, discrete nodes, or continuous nodes under Assumption 4). Section 5.2 Steps 1-4 and Theorem 3, pages 852-853 (cross-fitted TMLE with a pooled intercept fluctuation weighted by the cumulative ratio). Section 5.4 (ratio by classification). At τ = 1 Theorem 2 reduces to Díaz and van der Laan (2012) Result 1, as page 851 states |
| part (a) | Theorem 2 and Theorem 3 at τ = 1. No extension step: the policy class (additive, multiplicative, piecewise, declared $d(a,w)$ with declared pieces) is Definition 1 at τ = 1 under Assumption 4 |
| part (b) | Theorems 1-3 as stated, with $A_t$ a continuous dose or a categorical node read by a policy $d(a_t,h_t)$. Survival and censoring: page 850 encodes $A_t=(A_{1,t},A_{2,t})$ with the censoring indicator and $Y_t$ in $L_{t+1}$, which is the existing LTMLE encoding |
| part (c) | Section 2, page 848: "$A_t$ denotes a vector of intervention variables". On discrete components the discrete formula applies to the vector as it stands. On a continuous vector, Assumption 4 is written for intervals, so a vector needs the multivariate change of variables (Jacobian determinant). That is the standard change-of-variables formula (Eligibility: "a standard result"), and Section 5.4's classification ratio needs no density at all. Hoffman et al. (2024) treat multivariate exposures as an application of the same estimator |
| randomized MTP (proposed part (d), decision Q3) | Section 2, page 849: $d(a_t,h_t,\varepsilon_t)$ with a randomizer drawn independently across units and of $U$, of a law that does not depend on P, placed in $L_t$ "without loss of generality". Integrating $\varepsilon_t$ out is F1's step (linearity of expectation, chain rule with a known weight). Hoffman et al. (2024) Examples 4 and 8 are such policies |
| steps beyond the base | (1) integration of a known randomizer (F1's step); (2) a fixed number of policies stacked for contrasts and bands (fixed-dimension stack); (3) observation weights, clusters, competing-risk causes and grouped folds reuse the shipped longitudinal constructions (cluster as unit; indicator reduction per cause), exactly as for categorical regimens. No other step |
| objection search | Page 850: the threshold policy $d(a)=a1(a\le\delta)+\delta 1(a>\delta)$ on a continuous exposure is not pathwise differentiable. That is a refusal (R3), not an objection to the rest. Page 850 again: multiply robust estimation "is not generally possible for random regimes d that depend on P": any policy that reads the fitted mechanism stays out (X19). arXiv:2605.24167 (2026): a policy that reads the natural treatment values before $t$ is new theory; it stays out (R7). Hoffman et al. (2024): ratio truncation is "arbitrary and the potential for bias is unclear"; no truncation option is added (Q6) |
| inherited conditions | Assumption 4 on every continuous node (declared, R2-R4); $d$ known and fixed before the fit (no policy learned from the sample); Theorem 3 rate condition $\sum_t\lVert\hat r_t-r_t\rVert\,\lVert\tilde m_t-m_t\rVert=o_P(n^{-1/2})$; bounded ratios $P\{r_t<c\}=P\{\hat r_t<c\}=1$; Assumption 1 positivity ($d(a_t,h_t)$ in the support of $A_t$ given $h_t$); identification of the LMTP by Theorem 1(ii) needs Assumption 3 (strong sequential randomization) at τ > 1; under Assumption 2 only, the same number is the LMTP-SI (Theorem 1(i)). Both are reported under one estimand with the identification text naming both readings |

### 1.4 Definition of done

| item | how X12 meets it |
| --- | --- |
| estimand registered, both directions, evidence row | point targets reuse `ey_shift`/`ate_shift` names generalized to `ey_policy`/`ate_policy` (decision Q1) in `targets/builtin.py`, covered by `tests/unit/test_registry.py` oracle and evidence gates. Longitudinal MTP parameters are outside the target registry: add an `evidence.md` row in "Longitudinal estimands outside the target registry" naming the law module, Gateaux tests, mutation tests, studies, and what no instrument sees (a wrong declared inverse that agrees with $d$ on the observed doses; a policy that reads $P$) |
| refusals pinned | section 2.9; one pre-fit test per row with a learner that raises if fitted |
| nonzero witnesses and mutation controls | section 3.2 |
| architecture invariants | 2.10 |
| docs updated | phase F |
| checks | phase H |

### 1.5 Comparator parity table (`lmtp` 1.5.4, commit f04a2b47)

| `lmtp` feature | after X12 | evidence |
| --- | --- | --- |
| `lmtp_tmle(shift=, mtp=TRUE)`, one time point, continuous `A` | `TMLE(policies=[...])` with additive, multiplicative, piecewise, declared policies | study S1 paired rows |
| same, τ > 1, continuous nodes | `LTMLE(regimens={..: ModifiedPolicy(...)})` | study S2 paired rows, ordinary and cross-fitted |
| `mtp=TRUE` on categorical/binary nodes (a shift that reads $A_t$, e.g. "drop two categories", Hoffman Example 3) | categorical MTP node, ratio $g^d/g$ by the discrete formula | exact law; study S2 categorical cell (paired) |
| randomized `shift` (a `runif` inside `shift`) | randomized MTP, integrated (known randomizer law) | exact law; S2 cell unpaired (lmtp records one draw) |
| `trt` as a list (several columns at one node) | vector node, part (c) | exact law; S2 cell paired on a discrete vector |
| `cens`, survival `outcome_type`, `compete` | supported through the shipped longitudinal recursion | exact law; S2 survival cell |
| `weights`, `id` | supported (shipped constructions) | exact law; e2e |
| `folds` (cross-fitting) with pooled fluctuation | supported (pooled, X25/X27-compatible) | S2 cross-fitted rows with identical folds |
| ratio by stacked classification (Section 5.4) | `ratio="classifier"` (decision Q4) | exact identity test; S1 and S2 property cell |
| `trim` (`.trim = 0.999`, pooled per-node quantile) | X22(d); every X12 pairing passes `.trim = 1` | stated on the evidence page |
| `k` (Markov history) | X22(e); `k = Inf` in every pairing | stated |
| `lmtp_sdr` | X4 | X4 row ("after X12 ships, the SDR estimator covers the continuous-dose policies too") |
| `ipsi()` | shipped as `RiskRatioTilt` (6.5); X19 keeps only part (a) | S2 cell paired by replication |
| `lmtp_ipw`, `lmtp_sub` | not offered (not efficient estimators) | none |

### 1.6 Out of scope

| request | owner | reason |
| --- | --- | --- |
| threshold/floor policy that maps an interval to one point on a **continuous** node (Díaz et al. Example 1) | refused (R3) | not pathwise differentiable (page 850); on a discrete node it is supported |
| policy that reads the fitted mechanism (odds tilt, risk-ratio tilt *defined through g*) | X19 | page 850 |
| policy that reads natural treatment values before $t$ | refused (R7); a future-investigation row | arXiv:2605.24167, new theory |
| a policy or its cap estimated from the sample | refused by declaration (`policy_kind="known"`) | data-dependent estimand |
| ratio truncation by quantile, Markov `k` | X22(d)/(e) | 6.10 |
| `msm=` over MTP cells | point: F17 refusal kept; longitudinal: shipped (6.4) | Q7 |
| SDR estimator | X4 | separate row |

---

## 2. Design

### 2.1 Public API: declaring a policy

One class family in `cleverly.interventions` (module `shift.py`, renamed `policy.py` with every
caller; no alias, per CLAUDE.md):

```python
from cleverly.interventions import Shift, Scale, Piecewise, ModifiedPolicy

Shift(delta=0.5, cap=3.0)                    # additive, today's class, unchanged contract
Scale(factor=1.2, cap=6.0)                   # multiplicative a -> c*a, held below cap
Piecewise(                                   # Hoffman Example 5: shorten long surgeries
    pieces=[(-inf, 60.0, Shift(0.0, None)), (60.0, inf, Shift(-15.0, None))],
)
ModifiedPolicy(                              # general declared policy
    name="pf+50 if <300",
    apply=lambda a, h: np.where(a < 300, a + 50, a),
    pieces=[(-inf, 250.0, "shift"), (250.0, 300.0, "identity?")],   # see below
    inverse=lambda b, h: ...,                # per piece, b_j(b, h)
    inverse_derivative=lambda b, h: ...,     # per piece, b_j'(b, h)
    policy_kind="known",
)
```

Contract (Assumption 4 made concrete). A continuous-node policy is a finite list of pieces
$I_j(h)=[l_j(h),u_j(h))$, each with a strictly monotone smooth map $d_j$, its inverse $b_j$ and
$b_j'$. `Shift`, `Scale`, `Piecewise` generate pieces and inverses in closed form; a user
`ModifiedPolicy` declares them. `apply(a, h)` gives $d(a,h)$. The induced density is Equation (3):
$g^d(a\mid h)=\sum_j 1\{b_j(a,h)\in I_j(h)\}\,g(b_j(a,h)\mid h)\,|b_j'(a,h)|$. Identity pieces
contribute $g(a\mid h)$. This one formula replaces `_ratio`'s two indicator terms: for `Shift`
the pieces are $(-\infty, u-\delta)$ with $b(a)=a-\delta$ and $[u-\delta,\infty)$ with the identity,
which reproduces `_ratio` exactly (T1c is the bit-identity check; the cap then is the boundary
$u-\delta$ of the pieces, matching `_ratio`'s `a <= cap` and `a > cap - delta`).

Validation at fit time, before any learner (refusals in 2.9): pieces cover the observed dose range
without overlap on every row (R2); on a dose grid of the observed range per row block,
`apply(b_j(a))` equals $a$ on piece $j$ to 1e-8 relative, and $d$ is strictly monotone inside each
piece (R3: a constant piece on a continuous node is the non-differentiable threshold); $b_j'$
finite and non-zero (R4). A discrete node needs only `apply` (discrete formula, no inverse), and
the categorical MTP on a categorical node is `ModifiedPolicy(apply=..., levels=...)` whose `apply`
maps labels to labels.

A randomized policy (Q3): `ModifiedPolicy(apply=lambda a, h, e: ..., randomizer=Randomizer(values,
probabilities))`, a finite known law; the estimator integrates it (2.4). Continuous randomizers are
refused (R9) because the integrated $g^d$ then needs quadrature with no exact-law witness.

`policy_kind` uses the three-state declaration pattern of `rule_kind`/`density_kind`
(`_declarations.py`, `FunctionDeclaration`): `None` refuses (R5), `"estimated"` refuses (R6),
`"known"` runs. `Shift`, `Scale`, `Piecewise` are known by exact type (the RM27 pattern).

Point fit: `TMLE(policies=[...])` replaces `shifts=` (no alias; rename callers, targets, docs).
Decision Q1 keeps the target names `ey_shift[...]` / `ate_shift[...]` if the reviewer prefers
churn reduction; this plan proposes `ey_policy`/`ate_policy`, because a multiplicative policy is not
a shift.

Longitudinal fit: a `ModifiedPolicy` (or `Shift`, `Scale`, `Piecewise`) is a plan node inside
`DynamicRegimen`, as F1 makes `Stochastic` a node. A mapping value broadcasts to every node (F1's
rule). Its `apply` receives the dose and the **policy frame** of F1 (history $[W,L_1..L_t]$ plus
earlier treatments, under their column names). `LTMLE(shifts=...)` stays a refused keyword with a
rewritten message pointing to the plan-node form (R1).

Continuous longitudinal nodes: `LongitudinalData.from_frame(..., continuous_treatment=["A1","A2"])`
(or `treatment_kind=` per node; name decided in A3 by the existing `CausalData` convention). A
continuous node holds its raw dose and a `bin_edges` grid fit on the whole sample (as the point
density does); it has no `treatment_levels`. A plan that puts a label or rule on a continuous node
is refused (R10: a static dose on a continuous node is not pathwise differentiable, page 850).

### 2.2 Density ratio estimation

Two routes, chosen by `ratio=` on the estimator (decision Q4):

| route | how | needs | exact-law reachable |
| --- | --- | --- | --- |
| `"density"` (default) | binned pooled-hazard `ConditionalDensity` per node (`fit_conditional_density`, learner `density_learner`, `density_bins`), evaluated at $b_j(a)$ through `density_at`; $r=g^d/g$ by Equation (3) | declared inverses on continuous nodes | yes: the saturated hazard learner on a coarse discrete dose reproduces $g$ exactly; the Jacobian is exact for `Scale` |
| `"classifier"` | Díaz et al. Section 5.4: per node, stack $(H_t,A_t,\lambda=0)$ and $(H_t,d(A_t,H_t),\lambda=1)$, fit a binary learner, $\hat r=\hat u/(1-\hat u)$; cross-fitted over units, never over stacked rows; with a randomizer, the $\lambda=1$ block holds one row per randomizer value with weight $p(\varepsilon)$ | `apply` only | yes: with a saturated classifier on a discrete law the stacked fit returns $u=g^d/(g+g^d)$ exactly (T4) |

Continuous-node mechanism for the censoring factor is unchanged (binary classifier per node).
For the point fit, `ratio_at` ($h_r(d_s(A),W)$, needed by the covariate submodel) is read from the
same density, or from the same classifier evaluated at the shifted dose.

Positivity and bounds. Theorem 3 needs a bounded ratio. The ratio is not truncated (the point
contract already says "No option bounds or sweeps the ratio itself"). `g_bounds` keeps its meaning
on the cumulative censoring product and on categorical nodes. Diagnostics per node and cumulative:
ratio quantiles, max, Kish ESS, mean ratio (expectation $P\{d(A,H)\in\text{supp}\}$, reported per
fold, as `ShiftSupport` does), share of rows whose policy dose falls where the estimated density is
zero, lower/upper excursions (`_warn_outside_support`). A `PositivityWarning` fires when the
cumulative ratio's max exceeds the documented threshold the categorical path uses for
`max_weight` **[verify A3]**. The documentation states that an uncapped additive shift on a normal
dose has an unbounded true ratio, so Theorem 3's bound fails there; the new study laws keep the
ratio bounded (3.5).

`RM18-comparator-density`: the default route keeps the shipped binned density and the shipped
`Shift` arithmetic (bit identity, T1c), so the density representation does not change. The row is
re-read only if the reviewer or the implementer changes it (DoD item kept, outcome "no change").

### 2.3 Targeting at a point node

Keep the shipped point construction: covariate submodel over the observed and policy doses, with
`ShiftSet` generalized to `PolicySet` (fields unchanged: `names`, `shifted`, `ratio`, `ratio_at`,
plus `policies` replacing `deltas`/`caps`; `capped` becomes `moved`, the share the policy changes).
Every reader of `deltas`/`caps` (`ShiftSupport`, `check_shift_support`, sensitivity modules that
take a shift, `study.py`, `assessment.py`, `validation/nuisance.py`) reads the policy object
instead. The influence curve `shift_means` is unchanged in form (Result 1 with $h=g^d/g$).
Compositions shipped for shifts today (missing outcome `delta=` in sample, `intermediate=`,
weights, clusters, cross-fitting, bootstrap, bands, simulated-confounding continuous surface) carry
over because they read `ratio`, `ratio_at` and `shifted` only **[verify A3: list every
composition that branches on `Shift` attributes]**.

### 2.4 Targeting at a longitudinal node (on F1's helpers)

Recursion (Theorem 1, Section 5.2 Steps 1-4; $Z_t$ is the existing pseudo-outcome):

$$m_t(a,h_t)=E[Z_t\mid A_t=a,H_t=h_t,C_t=1],\quad \text{carried value } \tilde Z_{t-1}=m^*_t(d(A_t,H_t),H_t)$$

(integrated over a known randomizer: $\sum_e p(e)\,m^*_t(d(A_t,H_t,e),H_t)$), with
$\Psi=\frac1n\sum m^*_1(d(A_1,H_1),H_1)$.

| F1 helper | X12 use |
| --- | --- |
| `outcome_design(data, plan, time, arm=None)` | at an MTP node the design holds covariate history, the **observed** earlier doses of every non-deterministic node (MTP and policy nodes, raw value for continuous, indicator block for categorical), and the current dose; `arm=` takes an array (the policy dose $d(A_t,H_t)$ per row) as well as a level. lmtp's design is the same: natural history plus the current arm replaced by the shifted value |
| `_node_numerator(plan, data, time)` | returns $r_t=g^d_t/g_t$ itself at an MTP node (the ratio is not a numerator over the bounded categorical denominator; 2.2). The cumulative clever covariate is $\prod_{s\le t} r_s/\text{bound}(\prod c_s)$, where the bound applies to the censoring product and to categorical-label factors only |
| `_carried(plan, time, by_arm)` | $m^*_t(d(A_t,H_t))$ (prediction at the policy dose), or its randomizer average |
| `Plan.masks(data)` | every uncensored, event-free row is "support-consistent" at an MTP node ($g^d$ reads $A_t$, so no row leaves); a row whose ratio is zero keeps a zero term |

Fluctuation: F1's `_fluctuate_node(arms=)` with offset $m_t(A_t,H_t)$, loss weight $w\prod r$,
intercept submodel, and the targeted prediction at the policy dose moved by the same
$\epsilon_t$ (lmtp's `update(fit, pred_shifted)`, Díaz et al. Step 3). The node score
$\sum_i w_iR_t(i)(Z_t(i)-m^*_t(A_t,H_t)(i))=0$ gives $P_nD^*=0$, with

$$D^*=m^*_1(d(A_1,H_1))-\Psi+\sum_t R_t\,\{Z_t-m^*_t(A_t,H_t)\}.$$

Mixed plans (label/rule/F1-policy/MTP nodes in one regimen) are supported: each node contributes
its own factor ($1\{A=d\}$, $q/g$, or $g^d/g$) and its own carried value.

Bounded outcomes: continuous outcomes are scaled to [0,1] as the point fit does; survival and
competing risks keep the shipped pseudo-outcomes.

### 2.5 Cross-fitting

Pooled, X25/X27-compatible: each outer fold fits the outcome regressions and the per-node density
(or classifier) on its training units (whole clusters under `id=`), the parent stitches out-of-fold
initial predictions at the observed and policy doses and out-of-fold ratios, and one pooled
fluctuation per node runs over every row (`_pooled_targeting`). No fold-local update. The
classifier route's inner cross-validation splits units, never stacked rows (Section 5.4's
requirement). The binned density's edges come from the whole sample (the shipped decision in
`density.py`, stated again on the page).

### 2.6 Influence curves, clusters, weights, survival, competing risks

| composition | X12 behaviour | evidence |
| --- | --- | --- |
| end of study, `n_folds=1` and `>1` | supported | T2, T6; S2 primary |
| censoring | supported (censoring factor in the denominator, bounded as today) | T7 |
| survival, any horizon set | supported; one backward pass per horizon | T7, S2 survival cell |
| competing risks | supported (pseudo-outcome per cause unchanged; indicator reduction per cause) | T7c |
| observation weights | supported (loss weight $w R$, curve times $w$) | T8 |
| clusters `id=`, in sample and grouped folds | supported (cluster-summed curve, X24/X25 status rules) | T9 e2e |
| contrasts, `result.contrast()`, bands | supported (joint curves on the same rows) | S2 band cell |
| `longitudinal_truncation_curve` | supported; replays the censoring and categorical bounds; the MTP ratio has no bound to sweep (stated) | T10 |
| `CausalStudy` (`RegimeMean`/`RegimeContrast`) | supported; identification text names Assumption 3 and the LMTP-SI reading | T11 |
| `msm=` | refused (R8) | T12 |

### 2.7 Point-treatment API change summary

`shifts=` renames to `policies=` across `TMLE`, `CausalStudy` shift targets, `assessment.py`,
`study.py`, sensitivity modules, docs and tests; the `Shift` class keeps its name and contract.
The point continuous-treatment refusal ("a continuous treatment ... declare doses to compare with
shifts=[...]") is rewritten to name `policies=` and the three policy classes.

### 2.8 Private helpers for X19 and X4

- `_node_numerator` now accepts a node-level ratio callable reading `Mechanism.treatment_observed`
  (F1's note) and the MTP ratio; X19 (risk-ratio tilt as a randomized MTP; odds tilt as a policy
  reading $g$, plus its mechanism-derivative term) builds on it.
- X4 reads `_carried` and the per-node ratio to form $\varphi_{t+1}$ (Equation (4)).

### 2.9 Refusals and errors (exact messages)

| id | trigger | class, where | message |
| --- | --- | --- | --- |
| R1 (superseded, see 6.9: deleted) | `LTMLE(shifts=...)` | `TypeError`, `_REFUSED["shifts"]` | `"a modified treatment policy is a node of a regimen rather than a parameter axis: regimens={'+0.5': DynamicRegimen('+0.5', (Shift(0.5, cap=4.0),) * 2)}, or a mapping value Shift(0.5, cap=4.0) for every node. Declare continuous nodes with LongitudinalData.from_frame(..., continuous_treatment=[...])"` |
| R2 | pieces leave an observed dose uncovered, or overlap | `DataError`, policy validation | `"policy {name!r} at time {t} does not assign {count} observed doses to exactly one piece (first at {value:g}). Declare pieces that partition the dose range, as Assumption 4 of Díaz et al. (2023) requires"` |
| R3 | on a continuous node, a piece is not strictly monotone (a constant or a floor/threshold) | `CapabilityError` | `"policy {name!r} maps the interval [{l:g}, {u:g}) to the single dose {value:g} on a continuous treatment. That parameter is not pathwise differentiable (Díaz et al. 2023, Section 4, journal page 850), so no root-n interval exists. Collapse the dose into categories and declare the policy on a categorical node, or use a piecewise shift that moves every dose"` |
| R4 | a declared inverse does not invert `apply`, or $b_j'$ is zero or non-finite | `DataError` | `"policy {name!r}: inverse(apply(a)) differs from a by {gap:.3g} at a = {value:g} on piece {j}. The density ratio reads the inverse, so it must be exact on every piece"` |
| R5 | `policy_kind=None` on a user `ModifiedPolicy` | `CapabilityError` | the shared undeclared-function text with "a modified treatment policy d(a, h)" as the object (pattern of `_UNDECLARED_DENSITY`) |
| R6 | `policy_kind="estimated"` | `CapabilityError` | `"policy {name!r} is declared as estimated from the sample. A policy fitted to the analysis sample makes the estimand data-dependent; Díaz et al. (2023) Theorem 2 assumes d does not depend on P. A policy that tilts the fitted mechanism is docs/roadmap.md X19"` |
| R7 | `apply` reads a treatment column of a later or same node other than its own dose (detected by the policy frame, which never holds them) | `DataError` from the evaluator, as F1 R4 | F1 R4 text with "policy" and the frame's names |
| R8 (superseded, see 6.4: deleted for `LTMLE`; point keeps F17) | `msm=` with an MTP cell (point or longitudinal) | `CapabilityError` | `"a working model over modified treatment policies is not fitted yet; docs/roadmap.md F28 tracks it. Fit the policies as separate regimens and contrast them"` (F-row number assigned in phase F) |
| R9 | a randomizer with a continuous law | `CapabilityError` | `"policy {name!r} draws a continuous randomizer. The estimator integrates a randomizer with finitely many values of known probability; discretize it"` |
| R10 | a label, rule or `Stochastic` node on a continuous node | `CapabilityError` | `"regimen {label!r} sets the continuous node {name!r} to a fixed dose or rule. A static dose on a continuous treatment is not pathwise differentiable (Díaz et al. 2023, Section 4). Declare a modified treatment policy at that node"` |
| R11 (superseded, see 6.7) | `Shift`/`Scale` on a categorical node | `DataError` | `"policy {name!r} adds or scales a dose, but node {name!r} is categorical with levels {levels!r}. Declare a ModifiedPolicy that maps labels to labels"` |
| R12 | `ratio="classifier"` with a binary learner missing `predict_proba` | `DataError` (existing learner checks) | existing text |
| kept | point `msm=` with `policies=`; cross-fitted missing-outcome policy (F21) | existing | texts updated for the keyword rename |

Each row gets a pre-fit test asserting the exact text, with a learner that raises when fitted.
`scope-and-refusals.md` quotes R1, R3, R8, R10.

### 2.10 Architecture invariants

"Longitudinal" paragraph: a continuous node stores its raw dose and a whole-sample bin grid; a
modified treatment policy is a plan node, evaluated once at resolution; its density ratio is never
bounded, and `g_bounds` bounds only the censoring product and categorical factors. Declaration
table: a row for `policy_kind`.

---

## 3. Evidence

### 3.1 Exact laws

- Point: extend `tests/discrete_law_shift.py` (doses {0,1,2,3}, two caps) with `Scale` on a
  multiplicative grid ({1,2,4,8} with factor 2 and a cap), a `Piecewise` policy whose two pieces
  both move doses, a categorical MTP ("drop one level above 2"), and a randomized MTP (half the
  units at the top dose move down). Truth $\Psi=E\{\bar Q(d(A,W),W)\}$ written as finite sums.
- Longitudinal: new `tests/discrete_law_longitudinal_mtp.py`, two nodes, dose support {0,1,2,3} at
  each node, $W$ binary, $L_2$ binary depending on $A_1$, $Y$ depending on $A_1,A_2,L_2$
  nonlinearly, exact rows `N` (a few thousand). Policies: additive capped shift at both nodes;
  `Scale` at node 2; a node-2 policy reading $A_1$ (history), a randomized policy, a categorical
  three-level variant, a survival variant on `discrete_law_survival.py` masses, one competing
  cause, a vector node (two binary components, a policy that sets the second to zero when the
  first is one). `functional_mtp(probs, plan)` and complex-step `gateaux_at` as in F1's module.
- Nonzero requirements, each asserted: the ratio differs from one by at least 0.5 on some cell at
  each node; the cap binds on some cell (both indicator pieces live, the lesson in `shift.py`'s
  docstring); the node-2 policy's dependence on $A_1$ changes $\Psi$ by > 0.01; $\Psi$ under each
  policy differs from the natural course and from every static regimen by > 0.01; the policy dose
  differs from the observed dose on at least 30 % of mass.

### 3.2 Fast-tier tests

| id | test | assertion |
| --- | --- | --- |
| T1 | point estimate and curve, every new policy class | estimate equals the law to 1e-12; curve equals the Gateaux derivative at every support point to 1e-10 |
| T1c | bit identity of `Shift` | the `PolicySet` route reproduces the f71548ce `ShiftSet` arrays and estimates with `np.array_equal`, both caps |
| T2 | longitudinal estimate and curve | to 1e-12 / 1e-10 for every plan of 3.1, `n_folds=1` |
| T3 | mutations (monkeypatch, sizes asserted > 1e-4) | M1 inverse dropped (ratio $g(a)/g(a)$); M2 Jacobian dropped on `Scale`; M3 one piece's indicator dropped (tight cap); M4 node-2 ratio replaced by one; M5 node order swapped in the cumulative product; M6 carried value at the observed dose instead of the policy dose; M7 the policy frame without $A_1$; M8 randomizer integration replaced by its first value; M9 loss weight without the ratio (curve unchanged) |
| T4 | classifier identity | saturated classifier on the stacked law returns $g^d/g$ to 1e-10 at every cell; unit-level fold split asserted (no unit's two copies in different folds) |
| T5 | remainder | $\Psi(P_\epsilon)-\Psi(P)-\epsilon PD$ is $O(\epsilon^2)$ with a nonzero coefficient |
| T5b | targeting witness | misspecified initial regression, exact ratio: $|\epsilon_t|>0.05$ per node; longhand weighted logistic solve reproduces $\epsilon_t$ to 1e-10; targeted policy-dose prediction equals expit(logit $m(d(A))+\epsilon$) to 1e-12; $P_nD^*=0$ to 1e-10 |
| T6 | pooled cross-fitted targeting | longhand of the stitched observed and policy-dose predictions and the pooled score; mutation: per-fold fluctuation fails |
| T7 | survival, censoring, competing | Gateaux at two horizons; censoring factor dropped fails; one competing cause |
| T8 | weights | weighted-law oracle |
| T9 | clusters | `id=` in sample and grouped folds, cluster-summed curve, few-cluster status |
| T10 | truncation replay | reproduces the fit at the fitted bound; sweeping moves only censoring/categorical factors |
| T11 | `CausalStudy` | regimen contrast with MTP regimens; identification text |
| T12 | refusals | R1-R11 exact strings |
| T13 | reduction | an MTP node with `apply` equal to the identity gives the natural-course fit; a categorical MTP whose `apply` is constant on every row equals the static regimen (the rule reduction) to 1e-12 |
| T14 | deterministic paths unchanged | committed-row replay of the first 5 replications of every longitudinal study and of `shift-policies`: max abs diff 0.0 (`float_precision="round_trip"`), A/B against `origin/main` if nonzero |

Mutation proofs run serially in this worktree after a hash-verified backup of
`src/cleverly/interventions/` and `src/cleverly/longitudinal/`; all are monkeypatch-based.

### 3.3 Comparator pairing (pinned `lmtp` 1.5.4 container)

- Point: reuse `lmtp_point_adapter.R` unchanged (it accepts a supplied ratio with `mtp = TRUE`,
  `.trim = 1`); a new runner `tests/canonical/lmtp_policy_point/run_study.R` passes the shifted
  frame and the exact ratio for each new policy class.
- Longitudinal: a new adapter `tests/canonical/lmtp_mtp_adapter.R` (the shared
  `lmtp_crossfit_adapter.R` calls `cf_density_ratios(..., mtp = FALSE)` and is hash-gated in
  several studies, F1 finding 1; never edit it). It builds `LmtpTask` with `shifted=` (natural
  history, current node replaced), supplies the exact per-node ratios from the law, calls
  `cf_tmle` and `theta_dr` with `.trim = 1`, `k = Inf`, identical folds (`folds` from the Python
  side), and aggregates `eif` by unit. It may `source()` the shared adapter for helpers.
  **[verify A3: `cf_tmle`/`theta_dr` signatures and the supplied-ratio check under `mtp = TRUE`]**
- Matched learners (F1 finding 2): outcome `QuasiBinomialGLM()` at the last node and
  `LinearRegression()` pseudo-outcome learner, against `SL.glm` binomial / gaussian; smoke gate
  `|cleverly - lmtp| < 1e-6` on 3 replicates for one plan before declaration, with the diagnose-first
  route of F1 3.4 on failure.
- A randomized MTP has no direct lmtp pairing (lmtp records one draw); its cell is unpaired, or
  paired through F1's proportional replication if the randomizer probabilities are quarters.

### 3.4 Registered studies

| field | S1 `policy-point-mtp` | S2 `longitudinal-mtp` (ordinary and cross-fitted) |
| --- | --- | --- |
| law | bounded dose (truncated normal on [0, 6] given $W$, closed-form density), outcome quadratic in $A$; ratio bounded because every policy is capped below the upper support | two nodes, dose at each node as S1 given history, $L_2$ depends on $A_1$; binary $Y$; censoring variant for the survival cell |
| policies | `Scale(1.25, cap=5.5)`, `Piecewise` (Hoffman Example 5 pattern), a user `ModifiedPolicy`, natural course | additive capped at both nodes, `Scale` at node 2, a history-reading node-2 policy, natural course |
| estimands | `ey_policy[...]`, `ate_policy[... vs natural course]` | `ey_regimen[...]`, `ate_regimen[...]` |
| truth | numerical integration of the closed-form law to 1e-10 (quadrature tolerance asserted), constant across replicates | nested quadrature or a 10^7-row Monte Carlo with its SE recorded (< 0.1 x the bias margin); decision in A3 by cost |
| n / replicates | 2,000 / 1,000 (MC SE of 95 % coverage 0.0069) | 2,000 / 1,000 per fold mode |
| learners | oracle density and correctly specified outcome (as `shift-policies`), so the pairing is exact | matched GLM learners, exact ratio supplied to both sides for the paired rows |
| reference | `lmtp` 1.5.4 f04a2b47, point adapter, exact ratio | `lmtp` 1.5.4, new MTP adapter, exact ratio, identical folds |
| property cells | `double_robustness` (4 cells), `root_n_and_efficiency` (n 500/2000/8000), `interval_calibration` (+ shrunken-SE and noise controls), `type_i_error` (sharp null), `power`, `targeting_necessity`, `ratio_route` (classifier vs density, both scored on truth), `inverse_necessity` (inverse-dropped control fails, with exact-law separation test first) | same families plus `crossfit_overfitting`, `survival_calibration`, `categorical_mtp`, `vector_node`, `randomized_mtp` (unpaired), `simultaneous_coverage` (RM36 harness) |
| margins | `Margins()` defaults, declared before the run | same |
| seeds | two unused seeds each, checked against the register | same |
| publication | `gated` | `gated` |
| red-cell policy (declared in the record commit before any run) | a red primary or paired row blocks the merge and gets a diagnosis; a red property cell that reads as finite-sample is re-registered `reporting` with an owner row before any re-run; no budget, margin, law or learner moves after a verdict | same |
| budget | smoke `--replicates 4 --n 500`, time, then declare. Estimate: 1-2 CPU-h | estimate 6-10 CPU-h (two fold modes, R side with exact ratios, no classifier fits) |

Existing studies: (superseded, see 6.3: `shift-policies` regenerates once, last, for the rename) no regeneration expected (T14). `RM18-comparator-density` is re-read only if the
density representation changes (it does not by design; record "no change" in the PR body).

---

## 4. Ordered checklist

### Phase A: start
- [ ] A1 After F1 merges (with every study it registers): `git fetch && git merge origin/main`.
- [ ] A2 Worktree venv `.venv/Scripts/python.exe`; assert `cleverly.__file__` under the worktree.
- [ ] A3 Verify every **[verify A3]** item: the point submodel and every composition that reads
      `Shift` attributes; lmtp 1.5.4 `lmtp_tmle` defaults (`trim`, `k`, `mtp`), `cf_tmle`/`theta_dr`
      signatures, supplied-ratio checks under `mtp = TRUE`, list `trt` handling; F1's merged helper
      names and signatures; X27's merged pooled construction; the `max_weight` warning threshold;
      truth computation cost for S2. Record findings in `X12-progress.md`.
- [ ] A4 Baseline fast suite.

### Phase B: policy objects (point)
- [ ] B1 `interventions/policy.py`: `Shift`, `Scale`, `Piecewise`, `ModifiedPolicy`, `Randomizer`,
      pieces/inverse validation (R2-R6, R9, R11), `PolicySet` (generalizes `ShiftSet`),
      `check_policy_support`; rename module and every caller.
- [ ] B2 Classifier ratio (`learners/density_ratio.py`): stacked fit, unit-level folds, randomizer
      weights.
- [ ] B3 `TMLE(policies=...)`, targets, `CausalStudy`, `assessment.py`, sensitivity readers;
      `ratio=` option; rewritten point refusals.
- [ ] B4 Tests T1, T1c, T3 (point mutations), T4, T5, T12 (point part). Commit.

### Phase C: longitudinal
- [ ] C1 `LongitudinalData` continuous nodes (raw dose, whole-sample edges; R10 plumbing).
- [ ] C2 Per-node density / classifier in `fit_mechanism` (in sample and per outer fold).
- [ ] C3 MTP plan nodes in `regimen.py` (resolution, policy frame, fingerprints including the policy
      parameters).
- [ ] C4 `sequential.py` on F1 helpers: design with continuous columns, prediction at the policy
      dose, MTP ratio, carried value, randomizer integration; cross-fit stitching; R1, R8, R10.
- [ ] C5 Diagnostics (`validation/longitudinal.py`): per-node ratio quantiles, ESS, mean ratio per
      fold, `node_kind="mtp"`.
- [ ] C6 Law module and tests T2, T3 (longitudinal), T5b-T13; mutation proofs serially.
- [ ] C7 T14 replay witness. Commit.

### Phase D: comparator and studies
- [ ] D1 R runners and `lmtp_mtp_adapter.R`; transcription gate tests; `StudyRecord`s,
      `REFERENCE_METADATA`, property modules, separation tests, descriptions entries.
- [ ] D2 Smoke to a disposable output; pairing gate; time it.
- [ ] D3 Declaration commit (budgets, seeds, margins, red-cell policy, reference). Push the branch
      (run guard).

### Phase E: runs (once, last, one at a time, no other heavy run on the machine)
- [ ] E1 S1, then S2 (Python, R, properties).
- [ ] E2 LF check, manifest hashes, `python -m tests.studies.evidence.document --slug ...`.

### Phase F: documentation and roadmap
- [ ] F1 Method-evidence pages for S1 and S2; `validation-grid.md`; `technical-reference/index.md`;
      `evidence.md` rows.
- [ ] F2 `point-treatment-tmle.md` (or the shift page) section "Modified treatment policies":
      Assumption 4, Equation (3), the threshold refusal, the ratio routes, no truncation.
- [ ] F3 `longitudinal-tmle.md`: new section "Modified treatment policies" (Theorem 1 readings
      under Assumptions 2 and 3, recursion, ratio, targeting, conditions); delete the continuous-dose
      "not written yet" row (line ~375).
- [ ] F4 `scope-and-refusals.md`: delete rows at ~57 and ~415 and the paragraph at ~422; add R3, R8,
      R10 quotes.
- [ ] F5 User guide: "Declare a modified treatment policy" (point and longitudinal) with the
      smallest working example; API entries; numpydoc on every new public object.
- [ ] F6 `references.md`: Díaz et al. 2023 locators (pages 848-853, Section 5.4), Díaz and van der
      Laan 2012 Result 1, Hoffman et al. 2024, Haneuse and Rotnitzky 2013 (definition only).
- [ ] F7 `architecture-invariants.md` (2.10).
- [ ] F8 Roadmap: delete the X12 grid row and section; X19 dependency becomes "shipped longitudinal
      modified treatment policies" and its part (b) notes that the risk-ratio tilt is a randomized
      MTP (Hoffman et al. 2024 Example 8); X4 sentence updated; add the F-row for MSM over MTPs (R8)
      and a future-investigation row for policies reading natural treatment history
      (arXiv:2605.24167); update `RM18-comparator-density` text ("If X12 changes ..." becomes a
      standing record); rewrite every `#x12-` link (grep `docs/`, `src/`, `tests/`), including
      `data.py` 1099 and 1146, `estimator.py` 222, `test_longitudinal_data.py` 546,
      `test_refusals.py` 266.
- [ ] F9 `python -m tests.prose`, review, `--update`, judge findings in `tests/prose-report.md`.

### Phase H: checks and handoff
- [ ] H1 `ruff format .`, `ruff check .`, mypy.
- [ ] H2 Fast suite `pytest -q -n auto --dist loadgroup` (not beside a run).
- [ ] H3 `nox -s docs`.
- [ ] H4 PR body per `docs/development/pull-requests.md`: new studies and regeneration commands;
      no existing study moved (T14); the keyword rename.

---

## 5. Risks and open questions, with proposed decisions

| id | question | proposed decision | why |
| --- | --- | --- | --- |
| Q1 | rename `shifts=`/`ey_shift` to `policies=`/`ey_policy`? | rename (no compatibility, CLAUDE.md) | a multiplicative policy is not a shift; one keyword for every MTP |
| Q2 | how is Assumption 4 enforced for a user `apply`? | declared pieces and inverses, checked numerically on a grid (R2-R4); closed form for `Shift`, `Scale`, `Piecewise` | the ratio needs $b_j$ and $b_j'$ on the density route; a grid check catches a wrong inverse on observed doses |
| Q3 | include randomized MTPs (finite known randomizer)? | yes, discrete randomizer only | page 849 admits them; F1's integration step; lmtp users write them; X19(b) then becomes a named special case |
| Q4 | density route, classifier route, or both? | both; default `"density"` (keeps the shipped representation and RM18 row); `"classifier"` gives lmtp parity and needs no inverse | Section 5.4 is part of the base paper; the ratio is a nuisance under Theorem 3's rate condition |
| Q5 | part (c) vector nodes on continuous components | discrete vectors and the classifier route for continuous vectors; the density route on a continuous vector refused (needs a joint density) | the classifier needs no density; a joint binned density is a new learner |
| Q6 (superseded, see 6.10) | offer lmtp's quantile `trim`? | no | a sample quantile makes the weight data-adaptive; Hoffman et al. call it arbitrary with unclear bias; no published inference for it |
| Q7 (superseded, see 6.4: implement) | `msm=` over MTP cells | refuse (R8) and open an F-row | the point fit refuses it today; no comparator; keeps X12's size bounded. The orchestrator may instead fold it in (fixed-dimension stack, F1 2.11 pattern) |
| Q8 | identification wording at τ > 1 | report one number with both readings: LMTP under Assumption 3, LMTP-SI under Assumption 2 | Theorem 1 (i)/(ii) give the same functional |
| Q9 | categorical MTP numerator reads fitted $g$ ($g^d=\sum 1\{d(s)=a\}g(s)$) | the ratio is $g^d/g$ with both from the same fitted mechanism; no bound on the ratio; `g_bounds` still bounds the fitted probabilities the ratio reads | Theorem 2 case 1; parity with lmtp `mtp=TRUE` on a factor |
| K1 | merge conflicts with F1/X27 in `sequential.py`, `regimen.py`, `msm.py` | start after F1 merges (A1) | F1 rewrites the same functions |
| K2 | S2 truth cost | decide quadrature vs Monte Carlo in A3 by timing; record MC SE | nested two-node integrals |
| K3 | point compositions that read `deltas`/`caps` directly | A3 sweep; each reader moves to the policy object in B3 | silent breakage risk |
| K4 | unbounded true ratio on unbounded-support laws (the shipped normal-dose study) | state on the evidence pages; new laws use bounded support | Theorem 3 bounded-ratio condition |
| K5 | the research agents' reports did not arrive before hand-back | the plan reviewer and A3 verify the marked items | process |
| K6 | competing-risk LMTP paper has an author correction not read | X12 does not cite it; competing risks rest on the shipped indicator reduction per cause | avoid citing an uncorrected locator |

---

## Addendum (same day): research-agent findings that resolve the [verify A3] items

The three research reports arrived after the plan body was written. They supersede the body where
they conflict. lmtp source is saved at `_x12_lmtp_src/` (DESCRIPTION 1.5.4) and `_x12_lmtp_ife/`.

### lmtp 1.5.4 (f04a2b47) facts, with consequences

| fact (locator) | consequence for X12 |
| --- | --- |
| `lmtp_tmle`/`lmtp_sdr` live in `R/estimators.R`; `mtp = TRUE` by default; `lmtp_control(.trim = 0.999, ...)`; `trim()` (`R/utils.R`) caps the **per-node** ratio matrix at one quantile pooled over the whole n x tau matrix, zeros included; the per-node ratio is also capped near 999 via `pmin(pred, 0.999)` | every pairing passes `.trim = 1` (the point adapter's setting); Q6 stands (no trim option); the evidence page states lmtp's default and that the pairing disables it |
| `shift` runs once on the natural frame (`R/shift.R` `shift_trt_character`): node t's shift reads natural values only; Q prediction and classifier replace only the current node's columns | matches Theorem 1 and design 2.4 (observed history, current dose replaced) |
| the classifier stacks treatment and censoring: one joint ratio $g^d/(g\,P(C_t=1))$ per node, censoring indicator as a feature | cleverly keeps the factorized form (ratio times bounded censoring product); pairing supplies the exact factorized ratio |
| list `trt`: one call `.f(data, a)` per node sets all columns; one classifier estimates the **joint** ratio | part (c) via `ratio="classifier"` matches lmtp; the density route on a continuous vector is refused (Q5) |
| fluctuation `glm(y ~ offset(qlogis(offset)), weights, binomial)` with **epsilon fitted per fold on training rows** (in-sample training predictions, out-of-fold ratios), applied to validation predictions | cleverly stays pooled (Theorem 3; Eligibility records upstream 9996b04 calling the training-fold update a bug). Cross-fitted paired rows are therefore **not** an exactness witness; they are read under default margins, as the shipped cross-fitted lmtp studies are. The 1e-6 exactness gate applies at `n_folds = 1` only. State this in S2's record |
| `R/eif.R` eif = `rowSums(cumW * (shifted[,t+1] - natural[,t])) + shifted[,1]`; SE by `ife` 0.2.3 = sd of cluster **means** of `w*eif` / sqrt(J) | pass `id` = unit; runner reads lmtp's own SE |
| helpers exported: only `static_binary_on/off`, `ipsi`; doc examples: piecewise `(A>80)*(A-15)+(A<=80)*A`, `(a-1)*(a-1>=1)+a*(a-1<1)` on `sim_t4`, factor-valued `mtp = TRUE`, multivariate `list(c("D1","D2"))` | S1/S2 include the documented piecewise form; parity table cites these |
| no invertibility or positivity check in lmtp | R2-R4 and ratio diagnostics are additions, not parity items |
| folds stratified on final Y when ids unique | adapters replace folds with the Python assignment, so it never applies |

### Point surface facts (resolve 2.3, 2.7, K3)

- Fluctuation is the covariate-in-design `mtp_submodel` (`fluctuation/submodel.py:876-970`,
  registered L1237), fed by `build_submodel` (`estimators/targeting.py:393`). Kept (2.3).
- The density uses `treatment_learner` (no `density_learner=`); `density_bins` default 20
  (`tmle.py:822`, refusal L1007); edges from the whole sample; `ModelSpec.density_bins`
  (`methods.py:114`). Read "density_learner" in the body as `treatment_learner`.
- Readers that hard-code the additive policy (move in B1/B3): `_ratio` (`shift.py:401`),
  `Shift.apply`, `isinstance(item, Shift)` kind detection (`interventions/base.py:490-502`),
  `ShiftSet.deltas`, `ShiftSupport.delta`, `_simulated_confounding_request.py:756`
  (`type(shift) is Shift`; zero-delta rule 298/819-829), `discrete_law_shift.SHIFT_MAPS`,
  MNAR tilt refusal (`sensitivity/missingness.py:157-171`), positivity report
  (`sensitivity/positivity.py:799`), `study.py:1103` `ModifiedTreatmentPolicy`/`...Effect`,
  `targets/builtin.py` `_SHIFT_ID` L219-240 and rows L729-747, `assessment.py:2433`. Decision:
  simulated confounding accepts every known-kind policy only if the implementer confirms the
  request module reads `delta` solely for the zero-delta refusal; otherwise it keeps `Shift` only
  with a pinned refusal naming the policy class.
- Shipped compositions kept: in-sample `delta=`, `intermediate=` (CDE laws), cross-fitting with
  declared `q_bounds`, weights, baseline strata, bands, bootstrap, truncation curve. No
  shift-plus-cluster test exists: add an e2e `groups=` test for a `Scale` policy.
- Refusals kept and re-texted for the rename: `tmle.py` 2668, 2690 (+F21), 956 (F17), 986 (msm,
  F17), F21 constants L372-384, `drtmle.py` 768-775, `composite.py` 457-459, `ctmle.py`
  401/1310/1315, `_nuisance.py:1390`, `study.py:2320`, MNAR, E-value, omitted-variable
  (`omitted_variable.py:166, 436-442`), positivity report. Point R8 is the existing 986 refusal
  (names F17); the new F-row covers the longitudinal MSM over MTP cells only.
- Doc defects to fix in F2: `point-treatment-tmle.md:692+` already claims an invertible shift
  with "inverse-map and Jacobian terms", which the code lacks (X12 makes it true);
  `tmle.py:3542-3544` (`_fold_strata` docstring) says bins are chosen per fold, the code uses the
  whole sample.
- `density_at` takes one value per row and returns 0 outside the edges; an inverse landing outside
  gives a zero numerator, the correct $g^d$ there.

### Longitudinal engine facts (resolve 2.4, C1-C5)

- F1 helpers do not exist at f71548ce; re-read their merged names in A3.
- Add `dose: (n, T) float | None` to `LongitudinalData`, registered in `_ROW_FIELDS`
  (`data.py:106-132`, test-enforced) and in `subset()`. `history_design`,
  `preflight_mechanism_support`, `_treatment_report`, `_assigned_shares` assume codes; each gets a
  continuous branch.
- Outcome design today is `covariate_history(t)` with no arm (`sequential.py:930`); the
  1{A=d}/g lives in `_clever_covariate` (l.1037); carry at l.1365; `Mechanism.treatment` selects
  the plan arm (l.702, l.727). At an MTP node the mechanism is a per-node density and the ratio is
  computed, not selected.
- `LTMLE` gains `density_bins=` and uses `treatment_learner` for the pooled-hazard fit.
- `_refuse_cross_fitted_design` refuses `id=` with `n_folds > 1` until X25 lands.
- `discrete_law_shift.py` is the node-law template; only the multivalue law has `gateaux_at`.
- `lmtp_crossfit_adapter.R` hard-codes `mtp = FALSE` and the zero-pattern check, so the new
  `lmtp_mtp_adapter.R` stands, modelled on the point adapter's `!mtp &&` guard.

## Orchestrator decisions (2026-10-03)
- Q1: rename `shifts=`/`ey_shift` to `policies=`/`ey_policy` (no backward compatibility; update callers, tests, docs).
- Q3: include randomized MTPs with a finite known randomizer.
- Q4: offer both ratio routes; default `ratio="density"`.
- Q7: an MSM over a finite set of MTP cells is a fixed-dimension stack plus a projection (standard steps), so it is NOT a future-investigation (F) row. Implement it in X12 if F1's/X27's policy-cell MSM machinery makes it cheap; otherwise add a main-grid beta row for it (not an F row). The reviewer decides feasibility.
- Simulated confounding with the new policy classes: support it if the replay semantics follow directly from the shipped shift replay; otherwise refuse with a message naming the existing F row that owns that boundary.

---

## 6. Revision 2 (binding; supersedes conflicting text above)

### 6.1 Policy pieces and the exact `Shift` arithmetic (finding 1, 10)

A continuous-node policy is a tuple of `Piece` objects:

```python
Piece(lower, upper, map, inverse, derivative, closed="left")
```

- `lower`, `upper`: floats or callables of the policy frame (row-wise $l_j(h)$, $u_j(h)$).
- `closed`: `"left"` ($[l,u)$) or `"right"` ($(l,u]$); a piece's interior is open at the other end.
- `map(a, h)`, `inverse(b, h)`, `derivative(b, h)` ($b_j'$) vectorized over rows; `map=None`
  marks an identity piece.
- `ModifiedPolicy(name, pieces, policy_kind=...)` for a continuous node; on a categorical node
  `ModifiedPolicy(name, apply=..., policy_kind=...)` (discrete formula, no pieces).

Ratio evaluation per piece: $\{g(b_j(a))/g(a)\}\,|b_j'(a)|\,1\{b_j(a)\in I_j\}$ with the zero-density
guard of `_ratio` (zero when $g(a)=0$), and an identity piece contributes the literal `1.0`
**after** the guard, independent of $g(a)$. This is `_ratio`'s order.

`Shift`, `Scale`, `Piecewise` do not go through the generic membership test. Each keeps a
closed-form evaluator: `Shift` keeps `Shift.apply` (`a + delta > cap` holds back, moved piece
closed at $u-\delta$) and `_ratio`'s expressions (`a <= cap`, `a > cap - delta`) byte for byte;
`Scale` mirrors them with `c*a > cap` and `a <= cap`, `a > cap / c`, times $1/c$; `Piecewise`
composes per-piece closed forms. The generic `Piece` route runs only for a user
`ModifiedPolicy`, and R4's grid check runs only there.

T1c adds two rows to the bit-identity check: a float-edge dose where `a + delta > cap` and
`a > cap - delta` disagree by one rounding, and a row whose estimated density is zero (covariate
1 from the identity term). Both must match f71548ce exactly.

Randomized policies: pieces are declared per randomizer value
(`Randomizer(values, probabilities)`, and `pieces={value: (Piece, ...)}`); the density route sums
the per-value ratios with their known weights. A randomized policy that declares no per-value
pieces runs on the classifier route only.

Vector nodes: `LongitudinalData.from_frame(..., treatment=[["A1a", "A1b"], ["A2a", "A2b"]])`, and
`TMLE` over `CausalData(treatment=["Aa", "Ab"])` likewise. A discrete vector is one categorical
node over the observed product levels (finite partition; the existing 20-level limit and
thin-level checks apply to the product). A continuous component requires declared per-component
pieces and inverses; the ratio uses the multivariate change of variables with the Jacobian
determinant (Eligibility "standard result"). A continuous vector without them is refused (R13).

### 6.2 Exact-law witness for the Jacobian (finding 2)

Laws with a non-unit slope use `edges=` whose widths scale with the dose, e.g. doses {1,2,4,8}
with edges [0.75, 1.5, 3, 6, 12]. On that grid $w(b(a))=|b'(a)|\,w(a)$, so Equation (3) on the
binned density equals the discrete formula exactly. The law module states this identity as its
exactness condition and asserts it. M2 ("drop the Jacobian") runs on this grid; T4 asserts the
density and classifier routes agree to 1e-12 there. Every `Piecewise` piece with slope other than
one gets the same treatment, with pieces of different slopes (finding 12).

### 6.3 Q1 rename: scope table and the one last regeneration (finding 4)

Rename `shifts=` to `policies=` and `ey_shift`/`ate_shift` to `ey_policy`/`ate_policy`. No alias,
no removed-keyword refusal.

| old name | new name | where |
| --- | --- | --- |
| `TMLE(shifts=)`, `TMLE.shifts`, `shift_reference` | `policies=`, `.policies`, `policy_reference` | `estimators/tmle.py`, `methods.py`, `_nuisance.py`, `targeting.py` |
| `ShiftSet` / `ShiftSupport` / `check_shift_support` | `PolicySet` / `PolicySupport` / `check_policy_support` | `interventions/{policy,__init__}.py`, `assessment.py:2433`, `validation/nuisance.py` |
| `interventions/shift.py` | `interventions/policy.py` | every import |
| `ey_shift`, `ate_shift`, `_SHIFT_ID`, `parameter_axis="shift"` | `ey_policy`, `ate_policy`, `_POLICY_ID`, `"policy"` | `targets/builtin.py` 219-240, 433-447, 729-747; `targets/base.py:497`; `tmle.py:2623` |
| `study.ModifiedTreatmentPolicy` / `...Effect` | unchanged class names; parameter names follow | `study.py:1103-1140`, `cleverly/__init__.py` |
| `kind="shift"`, `holder="shifts="` | `kind="policy"`, `holder="policies="` | `interventions/base.py:460, 490-502` |
| refusal texts naming `shifts=` | `policies=` | `tmle.py` 956, 986, 2668, 2690, F21 L372-384; `drtmle.py:768`; `ctmle.py` 401/1310/1315; `_nuisance.py:1390`; `study.py:2320`; `sensitivity/{missingness,positivity,omitted_variable,evalue}.py`; `_simulated_confounding_request.py` |
| `_REFUSED["shifts"]` (LTMLE) | `_REFUSED["policies"]`, plan-node redirect (6.9) | `longitudinal/estimator.py` |
| test names and strings | follow | `tests/unit/test_shift_*`, `test_refusals.py`, `test_summary_and_message_accuracy.py`, `e2e/test_oracle_shift.py`, capability sweep `"shift"` kind |
| committed artifacts | regenerated, not hand-edited | `tests/canonical/lmtp_shift/{manifest.json,equivalence.csv,summary.csv,performance-tests.csv,properties.csv,replicates.csv.gz,property-replicates.csv.gz}` |
| RM18 diagnostic output | re-run from `tests/diagnostics/rm18_comparator_density/run.py` | `cd-rows.csv.gz`, `cd-validation.csv`, `cd-reading.csv`; `test_rm18_comparator_density_diagnostic.py` |
| docs | rewritten | `red-cells.md`, roadmap red-cell table (`RM18-comparator-density` names `ate_policy[+0.25 vs natural course]`), method-evidence page, `validation-grid.md`, user guide, technical reference, `scope-and-refusals.md` |
| executed notebook | re-executed (nbconvert trap: verify outputs changed; never pipe into tail) | `docs/examples/interventions.ipynb` |

Regeneration (phase E, after every input settles, once): `shift-policies` Python and R, then the
RM18 CD reading, then the notebook. Before the run, a declared assertion: every numeric column
of every regenerated `shift-policies` file equals the committed f71548ce row after the label map
`shift -> policy` (`float_precision="round_trip"`), so the regeneration is a relabel. A nonzero
difference stops the run for diagnosis (the `Shift` path must be bit-identical, T1c). Budget: the
committed manifest's recorded run time (`shift-policies`, 800 replicates plus properties) plus the
RM18 reading; the implementer copies both numbers into `X12-progress.md` before the run. T14
excludes `shift-policies` and asserts equality after the label map instead.

### 6.4 `LTMLE(msm=...)` over MTP cells (finding 5, Q7 confirmed)

Implemented in sample and cross-fitted, on F1 2.11 and X27's pooled construction. An MTP cell is
a `carry=` item `(InitialFit(initial_k, {code: m_k(d(A_t,H_t))}), Submodel(design_k, ...))`; a
randomized MTP carries one array per randomizer value combined with the known weights (F1's
pattern). Loss weight $w\,\prod_s r_s/\text{bound}(\prod_s c_s)$; masks: every uncensored,
event-free row follows. X27's fold recursions carry the untargeted policy-dose prediction.
Theory: fixed-dimension stack, projection, linearity (Eligibility). Delete R8 for `LTMLE`; no
F-row. `TMLE(msm=, policies=)` keeps the F17 refusal (`tmle.py:978-993`), and its text gains:
"A working model over modified treatment policies is fitted by LTMLE with one node:
LTMLE(regimens={...}, msm=MSM(...))."

Evidence: T15 MSM Gateaux over three additive cells $\delta\in\{0,0.5,1\}$ with an identity-link
working model linear in $\delta$ (not saturated); T16 saturated reduction to the per-policy fits to
1e-12 at `n_folds` 1 and 5; mutations M10 (MSM carry at the observed dose) and M11 (initial carry
in place of the targeted one); S2 property cell `msm_mtp__interval_calibration`. Fallback, only if
F1's merged `carry=` cannot take a per-row array: a main-grid beta row, not an F-row.

### 6.5 X19(b) delivered: `RiskRatioTilt` (finding 6)

`RiskRatioTilt(delta, direction="up"|"down", name=...)` is a known randomized MTP on a binary node:
up: $d(a,\varepsilon)=a$ if $\varepsilon<\delta$ else 1; down: else 0, with $\varepsilon$ a two-point
randomizer (Bernoulli($\delta$), lmtp `ipsi_up`/`ipsi_down` in `R/shift.R`). Integrated
$g^d(1\mid h)=\delta g(1\mid h)$ for down-tilt (and the mirror for up), so the ratio reads the fitted
$g$ but the policy law does not depend on P (Hoffman et al. 2024, Example 8 and Technical
Requirements: doubly robust). Own estimand names `ey_rr_tilt[...]`/`ate_rr_tilt[...]` at a point
treatment and `ey_regimen[<label>]` longitudinally with the node kind `rr_tilt`; never aliased to
`Incremental`. Point binary treatment (via 6.6) and longitudinal binary nodes. Pairing: lmtp
`ipsi(delta)` through F1's proportional replication (two copies per unit per node, $\delta=0.5$),
same ratio array on both sides (6.8); unpaired at other $\delta$. Tests: exact law (point and
two-node, nonzero tilt at every node), mutation "drop one node's tilt" (X19 acceptance), reduction
$\delta=1$ to the natural course. Roadmap: delete X19(b); X19 keeps part (a), Kennedy's odds tilt,
which reads $g$ and depends on P. R9's text adds: "`runif() < delta` is a two-point randomizer and
is accepted." `references.md` cites lmtp `ipsi` (risk ratio, Wen et al. via Hoffman et al. 2024)
apart from Kennedy (2019).

### 6.6 Point categorical and binary MTPs (finding 7)

`PolicySet.evaluate` gains a discrete branch: on a binary or categorical point treatment it reads
the arm mechanism `(n, K)` from the propensity fit and builds `ratio` and `ratio_at` by the
discrete formula $g^d(a\mid w)=\sum_s 1\{d(s,w)=a\}g(s\mid w)$ (randomized: weighted by the known
law). `shifted` holds the policy arm codes. The submodel (`mtp_submodel`) is unchanged. Deleted
refusal: `tmle.py:2668` ("policies= declares a modified treatment policy, which needs a
continuous treatment ..."); it is replaced by R11' (6.7) for non-arithmetic misuse. T1 cells:
binary (`RiskRatioTilt`, a deterministic flip $d(a)=1$ if $W=1$ else $a$), three-level ("drop one
level above 2"). `CTMLE`, `DRTMLE`, composite keep their refusals of `policies=` (text renamed).

### 6.7 Arithmetic policies on numeric categorical nodes (finding 8)

On a categorical node (point or longitudinal) whose levels are all numeric, `Shift`, `Scale`,
`Piecewise` and arithmetic `ModifiedPolicy` run through the discrete formula on the level values.
R11 is replaced by R11': refuse only (a) non-numeric levels with an arithmetic policy, or
(b) a mapped value that is not a level: `"policy {name!r} maps {count} rows of node {node!r} to
values that are not levels of the node (first: {value!r}). A policy on a categorical node must
map levels to levels; that dose has no support in the data (Díaz et al. 2023, Assumption 1)"`.
Add an e2e parity cell shaped like lmtp `man/lmtp_tmle.Rd` Examples 2.1 and 2.3
(`(a-1)*(a-1>=1)+a*(a-1<1)` on integer nodes 0..5, and the `L_t`-gated variant), paired with
lmtp at `folds = 1` with the same ratio array.

### 6.8 Same ratio array on both sides; pairing conventions (finding 3, 15)

- Every paired row hands lmtp the ratio array that `cleverly` computed (exported per row and
  node from the fit, written beside the replicate data, read by the R runner). No analytic
  `dnorm` on one side and a binned oracle on the other. Recorded in S1/S2 `REFERENCE_METADATA` and
  in the RM18 re-read note (the RM18 gap is a representation gap that this convention removes for
  the new studies; `shift-policies` keeps its committed convention because 6.3 only relabels).
- S1: the point estimators differ even with identical ratios (`cleverly` covariate submodel vs lmtp
  intercept-weighted fluctuation), so S1 paired rows are read under `Margins()` defaults, not as an
  exactness check.
- S2: the 1e-6 smoke gate applies at `n_folds = 1` only, with matched bounds (lmtp clips
  predictions at 1e-5; the law keeps outcome probabilities in [0.05, 0.95] and the smoke asserts
  no prediction reaches 1e-5 or `cleverly`'s `q_bounds`).
- Cross-fitted paired rows compare `cleverly`'s pooled fluctuation with lmtp's per-fold training
  fluctuation (`R/tmle.R:79-84`; upstream 9996b04). Declared in the record commit before any run:
  these rows are `reporting` comparisons; a red cross-fitted paired row is read as a construction
  difference and gets an owner row `X12-crossfit-construction` in "Red-cell owners", with no budget,
  margin or law change; it does not block the merge. Red primary truth rows and red `n_folds = 1`
  paired rows block the merge.
- The new `lmtp_mtp_adapter.R` builds `LmtpTask` and calls `cf_tmle` and `theta_dr` directly,
  never `cf_density_ratios`, so no lmtp classifier is fitted. The point runner gets the same
  treatment in a new `lmtp_policy_point_adapter.R` (the shared `lmtp_point_adapter.R`, which calls
  `cf_density_ratios` at line 47, stays byte-identical for `shift-policies`).

### 6.9 R1 deleted (finding 14)

`_REFUSED["shifts"]` is deleted. `_REFUSED["policies"]` replaces it (the point keyword `LTMLE`
does not take): `"a modified treatment policy is a node of a regimen rather than a parameter axis:
regimens={'+0.5': DynamicRegimen('+0.5', (Shift(0.5, cap=4.0),) * 2)}, or a mapping value
Shift(0.5, cap=4.0) for every node. Declare continuous nodes with
LongitudinalData.from_frame(..., continuous_treatment=[...])"`. Rewrite
`test_refusals.py::test_the_shift_refusal_names_the_nodes_ltmle_takes_and_x12` for the new key.

### 6.10 Trim and Markov order belong to X22 (finding 13)

Parity table rows `trim` and `k` point to X22(d)/(e). X12 stores the raw per-node $r_t$ on
`RegimenFit` (`node_ratio: (n, T)`), so X22(d) can trim the MTP cumulative ratio. Invariant 2.10
reads: "the MTP ratio is not bounded by `g_bounds`". The PR body states the deliberate deviation
from the X12 roadmap sentence ("`g_bounds` must bound the product as it bounds the categorical
one"), with its reason: a density has no unit-free floor, and Theorem 3's $P\{\hat r<c\}=1$ is not
enforced; that condition goes on the evidence pages with the per-node ratio diagnostics.

### 6.11 Assumption 4 on every route (finding 9)

R3 runs for every continuous scalar node regardless of `ratio=`: declared pieces are required
there, and the classifier route ignores them for estimation. Backstop R14: refuse when the share of
rows whose policy dose ties at one value exceeds the largest tie share among the observed doses by
more than 1 % of rows: `"policy {name!r} at node {node!r} sends {share:.1%} of rows to the single
dose {value:g}, more than any dose holds in the data. A policy that collapses an interval of a
continuous dose to one value is not pathwise differentiable (Díaz et al. 2023, Section 4)"`. A
continuous vector component needs declared per-component pieces (6.1) or is refused (R13): `"node
{node!r} has continuous components {names!r} without declared pieces. The density ratio of a
vector policy needs the change of variables on each component"`, owner: a main-grid row is not
needed because the declared route covers the case.

### 6.12 History semantics and the S2 truth (finding 11)

The earlier treatment columns of node $t$'s policy frame stand for the intervened values
$\bar A^d_{t-1}$ (Definition 1, $H_t(\bar A^d_{t-1})$); in the estimator they hold the observed
values on which the regression conditions, which is the same functional. Section 1.6 and R7 are
reworded: R7 refuses only reads of same-or-later columns; a policy that means the *natural*
earlier value is not expressible, and the docs say so (no refusal claimed for it). S2 truth
algorithm: draw $W$, $L_1$, natural $A_1$; set $A^d_1=d_1(A_1,H_1)$; draw $L_2$ given $A^d_1$; draw
natural $A_2$ given $H_2(A^d_1)$; set $A^d_2=d_2(A_2,H_2(A^d_1))$; draw $Y$ given the intervened
history; average (nested quadrature where closed form allows, otherwise $10^7$ draws with MC SE
recorded below 0.1 x the bias margin). A fast test runs the simulator on a discretized copy of
the S2 law and reproduces `functional_mtp` to its MC tolerance, history-reading node-2 policy
included; a mutation feeding natural $A_1$ to node 2 must fail it.

### 6.13 Added witnesses and mutations (finding 12)

| witness | mutation that must fail |
| --- | --- |
| decreasing piece $d(a)=c-a$ | M12 drop `abs` on $b'$ |
| $h$-dependent boundary $u(h)$ | M13 boundary evaluated at a fixed $h$ |
| `Piecewise` with slopes 1 and 2 | M2 per piece |
| randomizer with probabilities (0.25, 0.75) on the density route | M8 |
| classifier route with clusters | M14 folds split a cluster |

### 6.14 Categorical-MTP factor order (finding 16)

At a categorical MTP node the factor is the unbounded numerator $g^d_t$ (read from the fitted
probabilities) times $1/\text{bound}(\text{running denominator})$, following F1's $q/g$:
`cumulative_with_unbounded` keeps multiplying $g\,c$ at the observed arms in the existing order,
and the numerator is a separate running product multiplied in after the bound. A plan with no MTP
node runs the shipped expressions (T14 bit identity).

### 6.15 Open items closed (finding 17)

- `max_weight`: no new threshold. X12 reports per-node and cumulative ratio diagnostics and
  reuses the shipped `PositivityWarning` rules unchanged; A3 confirms whether any threshold
  exists and records it, adding none.
- S1 budget stays "smoke, time, then declare"; no estimate is binding.
- The `_fold_strata` docstring defect (`tmle.py:3542-3545`) is fixed in phase B (code), not F2.
- `references.md` cites lmtp `ipsi` apart from Kennedy (2019) (6.5).

### 6.16 Checklist deltas

- B1: `Piece`, closed-form evaluators, R2-R4, R11', R13, R14; `_fold_strata` docstring.
- B3: rename per 6.3 (code and tests); discrete point branch 6.6; `RiskRatioTilt` 6.5.
- C4: MSM over MTP cells (6.4) in `fit_regimens_msm.one_pass` and X27's pooled path.
- C6: T15, T16, M8-M14, 6.12 truth-simulator test.
- D1: ratio export for pairing (6.8), `lmtp_policy_point_adapter.R`, `lmtp_mtp_adapter.R`
  without `cf_density_ratios`, replication pairing for `RiskRatioTilt`; declaration states the
  cross-fitted reading (6.8).
- E: order S1, S2, then the 6.3 regeneration (`shift-policies`, RM18 reading, notebook), once,
  last, nothing in parallel.
- F8: roadmap delete X12; X19 reduced to part (a) with its dependency now "shipped longitudinal
  MTPs and `RiskRatioTilt`"; no F-row for MSM; future-investigation row for policies on the
  natural treatment history (arXiv:2605.24167); X22(d)/(e) gain one sentence each naming the
  stored `node_ratio`; RM18 red-cell row renamed to `ate_policy`.

## 7. Review disposition

| finding | severity | disposition | where |
| --- | --- | --- | --- |
| 1 piece convention breaks `Shift` | HIGH | adopted: `closed=`, per-piece guard order, closed-form evaluators, two T1c rows | 6.1 |
| 2 Jacobian witness | HIGH | adopted: dose-proportional edges, identity asserted, T4 cross-route | 6.2 |
| 3 exact pairing repeats RM18 | HIGH | adopted: same ratio array both sides; S1 under margins; gate at `n_folds = 1` | 6.8 |
| 4 rename moves artifacts | HIGH | adopted: scope table, relabel assertion, one last regeneration | 6.3 |
| 5 MSM over MTP cells | HIGH | adopted per orchestrator: implemented, R8 deleted for LTMLE | 6.4 |
| 6 X19(b) | HIGH | adopted per orchestrator: `RiskRatioTilt` ships, X19(b) deleted | 6.5 |
| 7 point categorical route | MEDIUM | adopted | 6.6 |
| 8 R11 blocks lmtp example | MEDIUM | adopted: R11' | 6.7 |
| 9 Assumption 4 on classifier route | MEDIUM | adopted: route-independent R3, R14, R13 | 6.11 |
| 10 API not implementable | MEDIUM | adopted | 6.1 |
| 11 history semantics, S2 truth | MEDIUM | adopted | 6.12 |
| 12 witnesses | MEDIUM | adopted | 6.13 |
| 13 trim/k to X22 | MEDIUM | adopted per orchestrator | 6.10 |
| 14 R1 removed keyword | MEDIUM | adopted per orchestrator | 6.9 |
| 15 cross-fit reading, R budget | MEDIUM | adopted | 6.8 |
| 16 factor order | LOW | adopted | 6.14 |
| 17 open items | LOW | adopted | 6.15 |

No finding was rejected.
