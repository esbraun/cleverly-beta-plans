# X40 plan: continuous-policy validation and support checks (rev 1)

Row: TRACKER 21, roadmap `docs/roadmap.md` "X40. Continuous-policy validation and support checks"
(lines 672-711 at bb7a0ce), milestone B2, dependency of X42. Owner: cloud session r322db.
Planning branch: `claude/project-thread-r322db` in both repos. Code read at cleverly-tmle
`bb7a0ce` (= origin/main). Every `file:line` below is at bb7a0ce unless it names the X31 branch.
X31 (`origin/claude/project-thread-11hqi6`, head `d62c018`) rewrites the same modules; section 7
says what merges first and what X40 re-syncs.

Decisions that bind this plan and are not reopened: Eric's "best theoretical option" rule (no
option chosen for study cost; fix within the row; no new roadmap row to dodge cost); comparator
parity is acceptance evidence and is labelled comparator evidence; property-phase
`FAILURE_BOUND = 0.01`; intervals ship only where the cited theory holds; a delivered row leaves
`docs/roadmap.md`; no backward-compatibility code.

---

## 0. Sources read

| source | copy and locator read | what it gives this plan |
| --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542):846-857, DOI 10.1080/01621459.2021.1955691 | the published PDF on epiresearch.org (the copy `docs/references.md:661-667` names), read through WebFetch on 2026-10-14. Read: Definition 1 (p. 848); Assumption 1 positivity "If (a_t, h_t) ∈ supp{A_t, H_t} then (d(a_t, h_t), h_t) ∈ supp{A_t, H_t}", Assumptions 2 and 3, Theorem 1 (i) LMTP-SI under Assumptions 1 and 2, (ii) LMTP under Assumptions 1 and 3 (p. 849); the sentence that positivity "may be enforced by definition of d" (p. 849); Section 4: the threshold policy of Example 1 "is not pathwise differentiable", its term "involves estimation of the causal effect of a static intervention setting a continuous exposure to A = δ", Assumption 4, Equation (3), the discrete formula, and "Efficiency theory in this paper focuses on functions d that do not depend on P" (p. 850); Theorem 2 conditions (A_t discrete or Assumption 4, d not depending on P); Section 5.4 classification (2n augmented rows, r = u/(1-u), "the rows in the augmented dataset are not iid", cross-validation over the n units); Theorem 3 conditions: the sum over t of the products of ratio and regression errors is o_P(n^-1/2), and P{r_t < c} = P{r̂_t < c} = 1 | the identification, the policy-density formulas, the efficiency restriction to maps that do not depend on P, and the remainder form. **Caveat:** the fetch tool returned extracted text with garbled mathematics. It placed Theorem 3 on p. 852; `docs/references.md:671` says p. 853. The implementer re-reads the PDF first-hand and fixes each page locator before a doc cites it (step A2) |
| Williams and Díaz (2025), "Erratum: lmtp: An R Package for Estimating the Causal Effects of Modified Treatment Policies", *Observational Studies* 11(3):365-367, DOI 10.1353/obs.2025.a973072 | **not read.** doi.org redirects to Project MUSE, which serves a "Verification required" challenge. The PMC copy (PMC13155344, found by search) serves a reCAPTCHA page. The Europe PMC REST copy was refused with HTTP 429, and the tool asked that it not be retried. curl through the proxy reaches only GitHub | nothing. Every claim about what the erratum corrects is **pending source read**. Note: the erratum corrects the *lmtp software paper* (Williams and Díaz 2023, *Observational Studies* 9(2):103-122), not the JASA article. `docs/references.md:1520-1524` already says it "corrects identification and positivity assumptions" without a locator; that sentence is unverified |
| Hubbard, Kherad-Pajouh and van der Laan (2016), "Statistical Inference for Data Adaptive Target Parameters", *International Journal of Biostatistics* 12(1):3-19, DOI 10.1515/ijb-2015-0013 | the publisher's HTML (degruyterbrill.com), main text Sections 1-6, read through WebFetch. Proofs and supplement not read | Section 2 defines the sample-split data-adaptive target, the average over the V splits of each split's parameter evaluated at P_0, and the estimator, the average of split-specific estimators on the estimation samples. Theorem 1: if each split-specific estimator is asymptotically linear conditional on its parameter-generating sample, with a remainder of the stated order, and each fold-specific influence curve converges in L2(P_0) to a split-indexed limit, then the average is asymptotically normal with variance (1/V) Σ_v σ_v², estimated by (1/V) Σ_v P_n IC²_{v,n}. Theorems 2 and 3 cover full-sample estimation and no splitting under Donsker conditions. The extracted remainder order reads "o_P(1/n)", which is garbled; A2 confirms it is o_P(n^-1/2) |
| van der Laan and Luedtke (2015), Appendix B; Montoya, van der Laan, Skeem and Petersen (2023), *IJB* 19(1):239-259, Section 3.2 Step 2(c) and Section 4.2 | not re-read in this session. Cited through the package's own first-hand records: `docs/technical-reference/point-treatment-tmle.md:758-797` and `docs/roadmap.md` X11 row (h) ("read first-hand in the publisher's version") | the fold-evaluated estimate, fold-centred curves and the variance V^-2 Σ_v n_v^-2 Σ_{i∈v} D_i² that the learned-rule value ships; fold-specific targeting on validation rows |
| code at bb7a0ce | `interventions/policy.py` (whole policy, branch, check and support sections); `learners/density_ratio.py` (whole); `longitudinal/sequential.py` 754-1013, 1014-1215, 1284-1386, 1452-1520; `longitudinal/regimen.py` 960-1180; `longitudinal/estimator.py` 3785-3870; `study.py` 2616-2700, 2905-2925; `targets/builtin.py` 222-250; `utils/bounds.py` 174-260; `validation/longitudinal.py` 60-70, 535-610; `estimators/tmle.py` 1965-2000, 2085-2100, 2232-2242 | section 3 |
| studies at bb7a0ce | `tests/studies/longitudinal_mtp_common.py` 1-200; `tests/studies/canonical_policy_point_mtp.py` 110-245; `tests/studies/canonical_longitudinal_sdr.py` 1-60; committed `properties.csv` of `policy-point-mtp` (27 cells) and `longitudinal-mtp` (40 cells); `longitudinal_mtp/manifest.json` (lmtp 1.5.4, source commit f04a2b47, rocker/r-ver 4.5.2) | section 5.1 coverage table |
| plans | AGENT-BRIEF.md; X12-plan.md rev 2, X12-progress.md, X12-postrun-review.md, X12-s2-postrun-review.md; X31-plan.md rev 3.1, X31-progress.md; LINEAR-REMAINDER-AUDIT.md; the X31 branch diffstat (`git diff --stat bb7a0ce...origin/claude/project-thread-11hqi6`) | sections 5 and 7 |

---

## 1. Scope

### 1.1 What ships

| part | ships | readiness of the claim |
| --- | --- | --- |
| (a) declared support | a per-node declared conditional support `Support(lower, upper)` (floats or functions of the policy frame) on `LTMLE.fit`, `SDR.fit` and `TMLE.fit`, through `continuous_treatment=` as a mapping. A pre-fit `DataError` names the node, the regimen and the count of at-risk rows whose assigned dose falls outside it, and a second one counts observed doses outside it. The post-fit support report keeps the estimated unsupported mass on the density route and adds the declared-support count on both routes | published support: Díaz et al. (2023) Assumption 1 is a support statement, and a declared interval support makes it checkable on the observed histories. Wording of Assumption 1 **pending the erratum read** |
| (b) mixed law at an atom | a declared atom set `dose_atoms={node: (value, ...)}` for a dose with a **recorded point mass**. A policy that sends an interval to a declared atom (for example `max(floor, 0.95 * price)`) then has a ratio with respect to Lebesgue measure plus counting measure on the atoms, and ships on both ratio routes, for `LTMLE`, `SDR` and point `TMLE`. A map that collapses an interval onto a value with no natural mass stays refused, with the text of 1.2 | natural extension (section 2.3): Theorem 2 with the ratio as a Radon-Nikodym derivative; the discrete formula on the atoms and Equation (3) on the rest, joined by a finite partition of the dose support |
| (c) classifier controls | fast-tier controls only: a mutation that splits a unit's two copies across folds, a mutation that drops the unit grouping of the inner folds, a witness with unequal copy weights (observation weights and randomizer weights), and a normalization witness with its mutation. One registered pair (5.3, `classifier_split`) | no new claim; they check the shipped Section 5.4 construction |
| (d) assumptions | the causal metadata gives the MTP effect and its stochastic-intervention (LMTP-SI) reading as two interpretations, each with its own assumptions, in place of the one joined sentence at `study.py:2657-2682` and the point text at `targets/builtin.py:222-246` | Theorem 1 as read. The corrected wording of the assumptions is **pending the erratum read**; part (d) does not merge on the unread text (open question Q1) |
| (e) data-tuned maps | (e1) **fold-average target** for any map whose tuning reads the treatment law only (a per-node dose quantile cap, or a learned conditional support boundary), built on each fold's training rows. (e2) **population target** for a map tuned by a fixed, finite number of dose quantiles, with the derivative term of the tuning in the influence curve. The analyst declares the target; nothing defaults | (e1): published support, Hubbard et al. (2016) Theorem 1 with Díaz et al. (2023) Theorem 2 per fold. (e2): natural extension by the chain rule for influence functions (section 2.5) |
| (f) outcomes | bounded binary outcomes as today. A continuous outcome (revenue) in an `LTMLE` or `SDR` fit that holds a modified treatment policy needs a declared `q_bounds`, in sample as well as cross-fitted. An outcome outside the declared support raises; nothing is clipped or winsorized | Díaz et al. (2023) Section 5.2 transforms a continuous outcome with known bounds (`docs/references.md:668-669`) |

Every part applies to every node kind on `main` when X40 starts, including X31's mixed vector nodes
(section 7). Each such composition gets its own witness or a refusal whose reason is theoretical.

### 1.2 What stays refused, with the text

| id | request | class | message |
| --- | --- | --- | --- |
| R-b1 | a continuous-node map that collapses an interval onto a value with no declared atom (replaces the texts at `policy.py:1211-1219` and `policy.py:1282-1287`, and the `Scale(factor=0)` text at `policy.py:276-280` gains its last sentence) | `CapabilityError` | `"policy {name!r} at {where} maps the interval [{l:g}, {u:g}) to the single dose {value:g} on a continuous treatment. The natural dose has no recorded mass at {value:g}, so the law of the assigned dose has no density ratio with respect to the observed one, and the mean is not pathwise differentiable: it contains the mean under the static dose {value:g} (Díaz et al. 2023, Section 4, journal page 850). No root-n interval exists. If the dose has a recorded point mass at {value:g}, declare it with dose_atoms={{{node!r}: ({value:g},)}}. Otherwise use a piecewise map that moves every dose, or collapse the dose into categories and declare the policy on a categorical node"` |
| R-b2 | `dose_atoms` names a value with no observed at-risk row at that node, or with none in some outer training fold | `DataError` (pre-fit) | `"dose_atoms declares {value:g} at node {node!r}, but {where_none}. A declared atom needs recorded mass: the ratio at the atom divides by P(A = {value:g} | H), which the data estimate only from rows that received it"` (`where_none` is "no row at risk holds it" or "outer training fold {k} holds no such row") |
| R-e1 | a tuned map with no declared target | `CapabilityError` (pre-fit) | the shared undeclared-function text pattern (`_POLICY_DECLARATION`, `policy.py:160-175`) with field `target` and meaning "which parameter a data-tuned map estimates" |
| R-e2 | `target="population"` with a learned or conditional tuner | `CapabilityError` (pre-fit) | `"policy {name!r} tunes its map with {tuner}, a function of the history learned from the sample. The mean under the limit of that map has a derivative through a conditional boundary of infinite dimension, and no result this package uses supplies its influence function (Díaz et al. 2023, Section 4, keep the efficiency theory to maps that do not depend on P). Declare target='fold_average', which estimates the average over folds of the means under each fold's own map, or tune the map by a fixed number of dose quantiles (DoseQuantile)"` |
| R-e3 | a tuner that reads the outcome or a fitted outcome regression | `CapabilityError` | `"policy {name!r} tunes its map with the outcome. A map chosen to optimize the outcome is a learned policy, whose value needs a limiting-policy condition and its own contract (docs/roadmap.md X11). A data-tuned map in this release reads the treatment law only: a dose quantile or a learned support boundary"` |
| R-e4 | `target="fold_average"` with one fold | `CapabilityError` | `"target='fold_average' builds each fold's map on that fold's training rows and estimates its mean on the held-out rows, so it needs n_folds of at least 2. For an in-sample fit, tune the map by dose quantiles and declare target='population'"` |
| R-f1 | an `LTMLE` or `SDR` fit with a modified-treatment-policy node, a continuous outcome and `q_bounds=None` | `CapabilityError` (pre-fit) | `"a continuous outcome ({outcome!r}) under a modified treatment policy needs q_bounds equal to its known support. The estimator of Díaz et al. (2023), Section 5.2, maps the outcome onto [0, 1] with known bounds, and a range read from the sample makes the scale depend on its extreme rows. Declare q_bounds=(lower, upper); the fit raises on an outcome outside them and never clips one"` |

Kept unchanged: the refusals of a static dose or rule at a continuous node (`regimen.py:1135-1140`),
a risk-ratio tilt at a continuous node (`policy.py:1150-1154`), an `apply=` map on a continuous
node (`policy.py:1157-1164`), an estimated `policy_kind`, and every X12 refusal.

### 1.3 Out of scope (each with its owner)

| request | owner | reason |
| --- | --- | --- |
| a policy that reads the counterfactual natural treatment history | the roadmap's audit sentence in X40 moves to the future-investigation row the X12 delivery opened (arXiv:2605.24167) | new theory (the row text itself says "needs an audit first") |
| a fixed continuous path (prices of exactly $10, $12, $11) | refused today by `refuse_continuous_assignments`; X42's tutorial shows the categorical-grid and stochastic alternatives | not pathwise differentiable (Eligibility table, last example) |
| ratio truncation, Markov order `k` | X22(d), (e) | X12 plan 6.10 |
| learned policies that optimize the outcome | X11 | R-e3 |
| more than five decisions, censoring with support loss for categorical targets | X39 | X39 owns binary and categorical targets at 3-5 nodes; X40 owns continuous MTPs at 2, 3 and 5 nodes |

---

## 2. Theory

### 2.1 Estimand and identification

Definition 1 of Díaz et al. (2023): `A^d_t = d_t(A_t(Ā^d_{t-1}), H_t(Ā^d_{t-1}))`, with `d_t` known.
θ = E[Y(Ā^d)]. The observed-data functional is the sequential regression
`m_τ(a, h) = E[Y | A_τ = a, H_τ = h]`, `m_t(a, h) = E[m_{t+1}(d_{t+1}(A_{t+1}, H_{t+1}), H_{t+1}) | A_t = a, H_t = h]`,
θ = E[m_1(d_1(A_1, L_1), L_1)].

Theorem 1 as read: (i) under Assumptions 1 and 2 the functional identifies the LMTP-SI;
(ii) under Assumptions 1 and 3 it identifies the LMTP. Part (d) records the two readings as two
interpretations (2.6). At τ = 1, Assumptions 2 and 3 coincide, so the point fit carries both
readings under one exchangeability assumption; the metadata says so.

**Pending the erratum read.** The erratum corrects assumptions in the lmtp paper's restatement.
Which of Assumption 1's support form, Assumption 2 or 3, or the history the positivity condition
reads (observed `H_t` or intervened `H_t(Ā^d_{t-1})`) changes is unknown here. Two consequences
for the plan:
- The declared-support check (a) evaluates `d_t(A_t, H_t)` on the observed history, which the
  estimator conditions on (`regimen.py:1078-1080`: the frame holds observed values that stand for
  the intervened ones). If the corrected positivity reads the intervened history, the check is
  still the estimable one, because an intervened history the data never record cannot be checked;
  the docs then state that the check covers recorded histories only.
- No text in (d) is written until the erratum is read (Q1).

### 2.2 Influence curve and remainder (shipped, restated)

D* = Σ_t W_{1:t}(Z_t − m_t(A_t, H_t)) + m_1(d_1(A_1, H_1)) − θ, with `W_{1:t}` the cumulative
product of node ratios `r_s = g^d_s/g_s` times censoring factors. Theorem 3: the remainder is
Σ_t of products of the ratio error and the regression error, plus the bounded-ratio condition.

**Linear-remainder check.** No part of X40 fits a reduced regression or a mechanism on an
estimated index. The density route regresses the dose hazard on `H_t`; the classifier regresses
the stacked label on `(A_t, H_t)`; each outcome regression regresses a pseudo-outcome on the
observed `(A_t, H_t)`. This is the reading of `LINEAR-REMAINDER-AUDIT.md`, rows "Continuous and
point modified treatment policies" and "LTMLE ... longitudinal MTP". Per part:

| part | remainder | linear-remainder form? |
| --- | --- | --- |
| (a) | unchanged: (a) is a pre-fit check, it changes no estimate | no |
| (b) | Theorem 3's product, with `r` the ratio of 2.3. At the atom, `m_t(atom, h)` is a regression on a positive-mass cell; the outcome design gains `1{A_t = atom_k}` columns so that a learner can represent a jump | no |
| (c) | unchanged | no |
| (d) | unchanged | no |
| (e1) | per fold, conditional on the training rows, Theorem 3's product for the fixed map `d_nv` | no. Its own extra condition is the convergence of each fold's influence curve to a limit (Hubbard et al. Theorem 1), a different non-regularity, read by the target-mismatch control of 5.3 |
| (e2) | Theorem 3's product, plus `(∂Φ_n − ∂Φ_0)(θ_n − θ_0)` and `O(|θ_n − θ_0|²)`; both are o_P(n^-1/2) once `∂Φ_n` is consistent, because `θ_n − θ_0 = O_P(n^-1/2)`. `∂Φ_n` enters only the variance, never the point estimate (2.5) | no: no regression conditions on an estimated index |
| (f) | unchanged; the declared scale removes a data-dependent scale | no |

So the AGENT-BRIEF rule's "non-H1 cell" requirement does not apply, and intervals ship under the
existing `influence_curve` status wherever Theorem 3's conditions are stated.

### 2.3 Part (b): the mixed law

Let `D_t` be the natural dose, with law `P(D_t ∈ · | h) = Σ_k p_k(h) δ_{a_k} + (1 − Σ_k p_k(h)) f(· | h) da`
for a declared finite atom set `{a_k}`, `p_k(h) = P(D_t = a_k | h)`. The dominating measure is
μ = Lebesgue + counting on `{a_k}`, and `g(a | h) = dP/dμ` is `p_k(h)` at an atom and
`(1 − Σ p) f(a | h)` elsewhere.

A map `d` that is piecewise smooth invertible off a finite set of collapse intervals `C_k`, each
sent to the atom `a_k`, gives the policy law

- at an atom: `g^d(a_k | h) = P(D_t ∈ C_k | h) + Σ_{j: d_j(a_j') = a_k} ...`, that is the
  discrete formula `Σ_s 1{d(s, h) = a_k} g(s | h)` with the continuous preimage integrated:
  `∫_{C_k} g dμ` plus the atoms that `d` keeps at or sends to `a_k`;
- elsewhere: Equation (3) on the continuous part, `Σ_j 1{b_j(a) ∈ I_j} g(b_j(a) | h) |b_j'(a)|`.

The ratio `r = g^d/g` with respect to μ exists iff every `a_k` that receives mass has `p_k(h) > 0`.
Theorem 3's bound needs `p_k(h) ≥ η > 0` on the support of `H_t`.

**Why the zero-mass case stays refused.** With `p_k(h) = 0`, the policy law has an atom the
natural law lacks, so it is not absolutely continuous with respect to it. The ratio does not exist.
θ is still identified when `a_k` lies in the support (Assumption 1 is a support statement), but its
term `E[P(D_t ∈ C_k | H) m(a_k, H)]` is a static-dose mean at a continuous point, which page 850
records as not pathwise differentiable. R-b1 keeps the refusal, with that reason.

**Why the positive-mass case qualifies.** Base: Díaz et al. (2023) Theorem 2 and its two density
formulas (discrete formula and Equation (3), p. 850). Steps: (1) a finite partition of the dose
support into the declared atoms and the continuous remainder, each handled by the paper's own
formula; (2) the influence curve of 2.2 with `r` the Radon-Nikodym derivative with respect to μ.
The derivation is short: `E[m(d(D, H), H) | H] = ∫ m(a, H) dP^d(a | H) = ∫ m(a, H) r(a, H) dP(a | H)`,
so a perturbation of the outcome law contributes `r(A, H)(Y − m(A, H))` and a perturbation of the
dose law contributes `m(d(A, H), H) − E[m(d(A, H), H) | H]`, exactly as in the two cases Theorem 2
names. Objection search: page 850 covers the zero-mass case only; Hoffman et al. (2024) Technical
Requirements ("a threshold d is not piecewise smooth invertible", X12 plan row 24) concern a
continuous exposure without an atom. I did not read the supplement proof of Theorem 2, so the
claim that it uses only the existence of `r` is this plan's derivation, written into
`natural-extension-verdicts.md` as such. Inherited conditions: bounded ratio (so `p_k(h) ≥ η`),
Theorem 3's product rate, and a regression consistent at each atom.

Estimation. Density route: `p_k(h)` by the node's binary or multinomial classifier over
"which atom, or none" (the categorical-node fit), and the pooled-hazard density of the dose on the
rows with no atom. `P(D ∈ C_k | h)` sums the fitted bin masses over `C_k`, with a linear share of a
partial bin; the witness grid aligns `C_k` with edges so the sum is exact. Classifier route: the
stacked design gains the indicator columns `1{a = a_k}`; Section 5.4 needs no density, and the
indicator lets the classifier represent the jump of the odds at the atom.

### 2.4 Part (e1): the fold-average target

Each outer fold v fits a tuner on its training rows `T_v` and gets a known map `d_nv`. The target
is Hubbard et al.'s sample-split parameter `ψ̃_n = (1/V) Σ_v Ψ(d_nv; P_0)`. Steps: (1) conditional
on `T_v`, `d_nv` is a known map, so Theorem 2 gives fold v's influence curve, as X11 states for a
rule "learned on separate training data and frozen before evaluation"; (2) each fold's estimator is
a TMLE on its validation rows `V_v` with nuisances from `T_v` and **its own** node fluctuations
fitted on `V_v` (fold-specific targeting on validation rows, Montoya et al. 2023, Section 3.2,
Step 2(c), which the package ships for arm targets); (3) Hubbard et al. Theorem 1 averages them.
Variance `V^-2 Σ_v n_v^-2 Σ_{i∈V_v} D_i²` with each fold's curve centred at its own estimate, the
learned-rule form (`point-treatment-tmle.md:784`).

Why fold-specific targeting and not the pooled one: Hubbard et al. Theorem 1 asks that each
split-specific estimator be asymptotically linear conditional on its training sample. A per-fold
TMLE meets that directly. A pooled fluctuation across folds with different maps solves only the
sum of the fold scores; that needs the JCI Appendix B argument carried to longitudinal fits, which
is X11(b)'s unread part. The fold-specific update is not the training-fold update the Eligibility
section names as new theory: it fits on validation rows.

Conditions: every condition of Theorem 3 inside each fold, the fold maps' curves converging to a
split-indexed limit (Hubbard et al. Theorem 1; weaker than the learned-rule C3), and a tuner that
reads only `(A_t, H_t)` on `T_v` (R-e3). The target depends on the realized split. The result
records the fold maps and labels the estimand `ey_regimen[<label>, fold average]`.

### 2.5 Part (e2): the population target for quantile-tuned maps

The tuning parameter is `θ = (θ_1, ..., θ_T)`, with `θ_t` a declared quantile of the natural dose
`A_t` among the units at risk at node t (for example `Shift(0.05 * price, cap=DoseQuantile(0.95))`).
Target `Ψ(P) = Φ(P, θ(P))`, with `Φ(P, θ)` the LMTP mean under the map `d_θ`.

Steps: (1) Theorem 2 for `Φ(·, θ)` at each fixed θ; (2) the sample quantile is asymptotically
linear with influence curve `IF_t = −(1{A_t ≤ θ_t} − q) 1{at risk} / (π_t f_t(θ_t))`, `π_t` the
at-risk share and `f_t` the at-risk marginal density of `A_t`; (3) the chain rule for influence
functions: `D_Ψ = D_Φ(θ_0) + Σ_t ∂_tΦ(θ_0) IF_t`. Each step is in the Eligibility table. No source
read records the composition as open; page 850 restricts the paper's own theory and is the reason
the composition needs this record.

The point estimate needs no new targeting: `Φ*_n(θ_n) − Ψ_0 = P_n D_Φ(θ_n) + [Φ_0(θ_n) − Φ_0(θ_0)] + R`
and the middle term is `∂Φ (θ_n − θ_0) + o_P(n^-1/2) = P_n ∂Φ IF + o_P(n^-1/2)`. Only the curve
gains the derivative term. `D_Φ(θ)` is continuous in θ and the class is indexed by a finite
vector, so `P_n D_Φ(θ_n) − P_n D_Φ(θ_0) = o_P(n^-1/2)` under the cross-fitted nuisances.

`∂_tΦ` for a capped `Shift` or `Scale`: with `W_{1:t-1}` the cumulative ratio,
`∂_tΦ = E[W_{1:t-1} g_t(c_t(θ_t) | H_t) |c_t'(θ_t)| {m_t(θ_t, H_t) − m_t(c_t(θ_t), H_t)}]`,
where `c_t(θ) = θ − δ` (`Shift`) or `θ / c` (`Scale`) is the last dose the cap lets move. The
estimator avoids a density value, so it runs on both routes: a kernel average
`P_n[W_{1:t-1} K_h(A_t − c_t(θ_{n,t})) {m*_t(θ_{n,t}, H_t) − m*_t(c_t(θ_{n,t}), H_t)}]` with the
normal kernel, and `f_t(θ_t)` by the same kernel, bandwidth Silverman's rule on the at-risk doses.
Only consistency is needed. The bandwidth rule is declared and witnessed (T-e5).

Why both targets, and which is "best": the population parameter is the better estimand when it is
regular, because it does not depend on the split. It is regular only for a finite-dimensional,
pathwise differentiable tuner, so (e2) ships there. A learned conditional boundary has no regular
population target here (R-e2), and (e1) is the only target with published support for it. The
declaration is required in both cases, because the two numbers differ by `∂Φ (θ_nv − θ_0)`, which
is of the order of the standard error (5.3's target-mismatch control measures it).

### 2.6 Part (d): two interpretations

Add `Interpretation(label, assumptions, references)` to `targets/base.py:198` and the field
`Identification.interpretations: tuple[Interpretation, ...] = ()`. The MTP records hold two:
"modified treatment policy effect" (Theorem 1 (ii): Assumptions 1 and 3) and "stochastic
intervention, the LMTP-SI" (Theorem 1 (i): Assumptions 1 and 2), each with its own positivity
sentence. The shared `assumptions` keep only what both readings need (consistency, no interference,
bounded ratio, a known map). `IdentifiedEffect.summary()` prints both. Wording is written from the
erratum, once read.

---

## 3. Code

### 3.1 Files and interfaces

| file (bb7a0ce anchor) | change |
| --- | --- |
| `src/cleverly/interventions/policy.py` | new `Support(lower, upper)` (frozen dataclass, floats or callables of the policy frame, like `Piece` bounds at 311-372); new `DoseQuantile(q)` and `SupportBoundary(learner, q)` tuners; `Shift`/`Scale` `cap` accepts a tuner (181-305; the closed forms of `_shift_ratio` 814-833 and `_ScaleBranch.ratio` 850-863 read a per-row cap array once resolved); `ModifiedPolicy` and `Piece` accept a tuner in a bound; `TunedPolicy(policy, target)` resolution helper. `check_continuous_policy` (1102-1162) gains `support=` and `atoms=`: `_check_support` (new, beside `_check_partition` 1165) and the atom branch of `_check_monotone` (1180-1255) and `_check_ties` (1258-1288). `PolicySet.evaluate` (1553-1629) and `_continuous_components` (1906-1949) evaluate the mixed ratio; `PolicySupport` (2051-2169) gains `outside_declared_support: int | None` and `atom_mass: dict[float, float] | None`; `check_policy_support` (2172-2297) fills them |
| `src/cleverly/learners/density_ratio.py` | `classifier_ratio` (49-137) gains `atoms=` (indicator columns in the stacked design, 103-121). No change to the fold or weight logic: (c) is tests |
| `src/cleverly/learners/density.py` | a mixed-node wrapper `MixedDensity(atom_probabilities, continuous: ConditionalDensity)` with `density_at` (μ-density) and `mass_between(lower, upper)` |
| `src/cleverly/longitudinal/data.py` | `continuous_treatment=` (290, 338, 385-392) accepts a mapping `{name: Support | None}`; `dose_atoms=`; `history_design` and `policy_frame` add atom indicators for later nodes |
| `src/cleverly/longitudinal/regimen.py` | `_resolve_mtp_node` (1071-1106) passes support and atoms to `check_continuous_policy` (1091) and resolves `DoseQuantile` caps on the at-risk doses; fold-average plans resolve one map per outer fold (`Plan.fold_maps`) |
| `src/cleverly/longitudinal/sequential.py` | `preflight_known_mechanisms`/`_refuse_unidentified_regimens` (1014-1206) stay for declared mechanisms; a new `preflight_declared_support(data, plans)` runs beside `preflight_mechanism_support` (754) before any learner. `_continuous_node_ratios` (1313-1386) gets the mixed branch on both routes. The fold-specific recursion for (e1) reuses the cross-fitted stitching with one fluctuation per fold and node |
| `src/cleverly/longitudinal/estimator.py` | `fit(..., dose_atoms=)`; (e1)/(e2) variance assembly; R-f1 beside `_refuse_unbounded_cross_fitted_scale` (3850-3870), in a new `_refuse_undeclared_policy_scale`, called at 3328 |
| `src/cleverly/longitudinal/sdr.py` | the same support, atom and tuned-map paths; the (e2) term added to the SDR curve |
| `src/cleverly/estimators/tmle.py`, `_nuisance.py` | point `TMLE.fit(..., continuous_treatment=..., dose_atoms=)`; (e1) on the fold-evaluated route (`cv_evaluation=True`, `targeting_scheme="fold"`); (e2) curve term |
| `src/cleverly/targets/base.py:198-220`, `targets/builtin.py:222-246`, `study.py:2653-2682`, `study.py:2905-2925` | part (d) (2.6) |
| `src/cleverly/study.py`, `methods.py` | spine: `LongitudinalDesign`/`PointTreatment` carry supports and atoms; `ModelSpec` carries nothing new (the target sits on the policy). Rebased on X31's `ModelSpec.ratio` (X31 branch `methods.py:166`) |
| `src/cleverly/validation/longitudinal.py:567-640` | stagewise rows report the declared-support count and the atom mass per node; `LONGITUDINAL_CLASSIFIER_RATIO` (70) text adds "declared support checked" |

### 3.2 The pre-fit order

1. data validation (supports and atoms parse, observed doses inside the declared support: R-a2);
2. plan resolution: `check_continuous_policy` with support and atoms (R-b1, R-a1 on reachable
   rows), quantile caps resolved (in sample) or deferred to folds (e1);
3. `preflight_declared_support`, `preflight_mechanism_support`, atom fold support (R-b2);
4. R-f1, R-e1 to R-e4;
5. learners.

The R-a1 text: `"regimen {label!r} is not identified under the declared support: at node {node!r}
the policy {policy!r} assigns {count} row(s) at risk a dose outside the declared support (first:
dose {value:g} against [{lo:g}, {hi:g}]). Díaz et al. (2023), Assumption 1, needs the assigned dose
inside the support of A_t given the history. Cap the policy at the support boundary, for example
Shift(delta, cap=...) or a Piece bound that reads the frame, or remove the regimen"`. R-a2: `"the
declared support of node {node!r} excludes {count} observed dose(s) (first: {value:g} against
[{lo:g}, {hi:g}]). The declaration contradicts the data; widen it or correct the dose"`.

---

## 4. Tests (fast tier)

Oracles: extend `tests/discrete_law_longitudinal_mtp.py` and `tests/discrete_law_policy_point.py`
(X12) with (i) an h-dependent support law, (ii) a mixed atom law on a geometric grid with
dose-proportional edges (the X12 6.2 exactness condition, asserted), (iii) a two-branch map whose
images overlap. Truths are finite sums; curves are complex-step Gateaux derivatives (`gateaux_at`).
`EXACT = 1e-10`, `CAUGHT = 1e-4` as in X12 and X31.

### 4.1 Witnesses

| id | witness | nonzero requirement asserted |
| --- | --- | --- |
| T-a1 | R-a1 pinned: a regimen whose cap exceeds `u(h)` on some rows, a learner that raises if fitted; message and count exact | the count is > 0 and differs from the count of the observed range check (`_warn_outside_support`, 2010), so the two checks cannot be the same code |
| T-a2 | R-a2 pinned | |
| T-a3 | `h`-dependent support: a policy inside `u(h)` but outside `max u` on no row passes; one that is inside `max_h u(h)` but outside `u(h)` on some rows is refused | the two policies differ only through `h`, so a check against a constant bound fails one of them (mutation M-a1: support evaluated at a fixed `h`) |
| T-a4 | the support report: `outside_declared_support == 0` after a passing check on both routes; `unsupported` still read from the density on the density route and `None` on the classifier route | |
| T-a5 | the declared support never changes an estimate: a fit with and without a non-binding declaration is bit-identical | |
| T-b1 | mixed law, density and classifier routes, LTMLE, SDR and point TMLE: estimate and curve equal the exact functional and Gateaux derivative | the atom's ratio exceeds 2 on some cell; the preimage interval holds ≥ 20% of mass; θ under the floor map differs from θ under the same map with the interval left in place by > 0.01 |
| T-b2 | R-b1 pinned on a law with no observed row at the atom, on both routes, for `max(floor, 0.95 a)` and for `Scale(0, ...)`-like collapses | |
| T-b3 | R-b2 pinned (no row at the atom; none in one training fold) | |
| T-b4 | the outcome and history designs hold `1{A_t = a_k}`: a law where `m(a_k, h)` differs from `lim_{a→a_k} m(a, h)` by > 0.05 | mutation M-b3 (drop the indicator column) fails T-b1 |
| T-c1 | fold locality of the classifier: an instrumented `fit_learner` records the training units of each outer fold; every predicted row's unit has neither copy in its model's training rows, at 3 and 5 folds, with and without clusters | mutation M-c1 (folds over stacked rows: copy 0 and copy 1 of a unit in different folds) fails it |
| T-c2 | inner folds grouped by unit: the `groups=` passed to the learner equals the unit (or cluster) code of each stacked row | mutation M-c2 (`groups=None`) fails it |
| T-c3 | unequal copy weights: integer observation weights equal the fit on the expanded rows, and a randomizer with probabilities (0.25, 0.75), with a saturated classifier on the exact law, give the exact ratio | M-c3 (label-1 blocks weighted 1 each instead of `p`) and M-c4 (observation weight dropped from the label-1 block) move the ratio by > `CAUGHT` |
| T-c4 | normalization: on the exact law and a support-preserving policy, `Σ_a g(a|h) r(a, h) = 1` for every `h` on both routes; on a sample, `mean_ratio` per fold is reported | M-c5 (label-1 block total weight 2) doubles the ratio and fails T-c4; on a support-violating policy the identity reads `P(d(A,H) ∈ supp)` < 1 by > 0.05 (the docstring at 2080-2094 states this) |
| T-d1 | `Identification.interpretations` for every MTP record: two entries, labels and assumption sets differ, point and longitudinal | a test that the joined "One number, two readings" sentence is gone |
| T-e1 | (e1) on the exact law: with fold maps held fixed (the oracle evaluates each fold's map), every fold estimate and curve equals the fold's exact functional and Gateaux derivative; the reported estimate is their 1/V average | fold maps differ: some pair of folds has caps > 0.05 apart, so a mutation that uses fold 1's map everywhere (M-e1) is caught |
| T-e2 | (e1) fold locality: each fold's map is computed from `T_v` only (instrumented tuner) | M-e2 (full-sample tuner) fails it |
| T-e3 | (e1) each fold's node fluctuation solves its own validation score to 1e-10 and the sum of scores is not what is solved | M-e3 (pooled ε across folds) fails it with a per-fold score > 1e-4 |
| T-e4 | (e2) the curve: on a sample, the reported curve equals the TMLE curve plus `Σ_t ∂_tΦ_n IF_t` computed longhand; on the exact law with the true `∂Φ`, the (e2) curve equals the Gateaux derivative of `Ψ(P) = Φ(P, θ(P))` (a complex-step derivative of the quantile through the CDF) | `∂Φ IF` has SD > 0.1 × SD(D_Φ) on the law; mutation M-e4 (term dropped) is caught |
| T-e5 | the kernel `∂Φ_n` is consistent: on a 4k and a 32k draw it approaches the quadrature value (error falls by more than half) | mutation M-e5 (fixed bandwidth 1.0) does not shrink |
| T-e6 | R-e1 to R-e4 pinned | |
| T-f1 | R-f1 pinned for `LTMLE` and `SDR`; a fit with declared bounds and an outcome outside them raises `ValueError` from `OutcomeScaler.from_outcome` (`utils/bounds.py:219-226`) | mutation M-f1 (clip the outcome to the bounds instead of raising) fails it |
| T-r1 | replay: `python -m tests.canonical.replay_committed replay` on `longitudinal-mtp`, `policy-point-mtp`, `longitudinal-sdr`, `shift-policies` and `vector-mtp` (when merged): max abs diff 0.0 locally, rtol 1e-12 in CI | the default paths are unchanged (section 5.4) |

### 4.2 Mutation controls (monkeypatch, serial, after a hash-verified backup of `src/cleverly/interventions/`, `learners/` and `longitudinal/`)

| id | mutation | witness that must fail |
| --- | --- | --- |
| M-a1 | support bound evaluated at the first row's frame | T-a3 |
| M-a2 | support check reads observed doses instead of assigned doses | T-a1 |
| M-b1 | atom mass term dropped (the preimage integral) | T-b1 |
| M-b2 | atom ratio divides by the continuous density instead of `p_k(h)` | T-b1 |
| M-b3 | atom indicator dropped from the designs | T-b4 |
| M-c1 to M-c5 | as in T-c1 to T-c4 | T-c1 to T-c4 |
| M-e1 to M-e5 | as in T-e1 to T-e5 | T-e1 to T-e5 |
| M-f1 | clip instead of raise | T-f1 |

Each mutation's measured deviation is recorded in `X40-progress.md`, as X31 did.

### 4.3 Refusal and composition tests

One pre-fit test per row of 1.2 and 3.2, each with a learner that raises if fitted, exact text.
Compositions (one test each): weights, clusters, `n_folds > 1`, survival and competing risks,
`msm=` (a fold-average cell is refused in `msm=` with the reason that the working model would
project split-dependent targets; a support declaration and atoms pass through), the full-refit
bootstrap (an (e1) fit refuses it, as the learned rule does; (a), (b), (e2) replay), truncation
replay, `CausalStudy` spine, `dumps`/`loads`, `subset`.

---

## 5. Studies

### 5.1 What X12 and X4 already cover

| acceptance bullet | covered today | gap X40 fills |
| --- | --- | --- |
| means and contrasts, analytic continuous laws | `longitudinal-mtp` (τ = 2, W binary, truncated normal on [0, 6], quadrature truth), `policy-point-mtp`, `longitudinal-sdr` `sdr_mtp` | a continuous baseline W (a binary W saturates the first regression); τ = 3 and 5 |
| nonbinding and binding boundaries | `Shift(0.5, cap=5.5)` and `Scale(1.25, cap=5.5)` hold the rows above 5 (a few percent) | a declared support that binds on ≥ 20% of rows, an `h`-dependent boundary, a lower boundary, a nonbinding support-preserving map |
| identity policies | natural course `Shift(0, None)` | identity as a declared `ModifiedPolicy`, bit-equal (fast tier only: no repeated-sampling claim) |
| non-unit Jacobians | `Scale` (constant 1/c), `halve below 3` (1/2) | a nonlinear map with a non-constant Jacobian |
| several inverse branches | none: every shipped study map has disjoint images | a two-branch map whose images overlap |
| ratio normalization | `mean_ratio` reported, not studied | fast tier T-c4; the study records `mean_ratio` per cell |
| wrong-ratio controls | `inverse_necessity` (inverse dropped) in both MTP studies | Jacobian dropped, branch dropped, atom mass dropped, ratio set to 1 |
| learned ratio | none: every MTP cell uses an oracle binned density or the oracle log-odds (`OracleLogOdds`, X12 F5); the docs say "the default estimated density is untested" (`longitudinal-tmle.md:417-420`) | default-bin learned density and a learned classifier, scored on truth |
| oracle-ratio parity | `longitudinal-mtp` and `sdr_mtp`, τ = 2, same ratio array both sides, gate 1e-6 at one fold | the same at τ = 2, 3, 5 on the pricing law |
| price feedback | `L2` depends on `A1` and affects `A2` and `Y` | engagement driven by the previous price, and price set on engagement, at every node |
| several follow-up lengths | τ = 2 only | τ = 2, 3, 5 |

### 5.2 Study S1 `mtp-boundaries` (Python property phase cloud-runnable; primary and R local)

**Law B.** τ = 2. `W1 ~ N(0, 1)`, `W2 ~ Bernoulli(0.5)`. Support of `A_t` given the history:
`[0, u(W2)]` with `u = 6 + 2 W2`. `A1 | W ~ N(3 + 0.6 W1 + 0.5 W2, 1.2)` truncated to `[0, u]`.
`L2 | W, A1 ~ Bernoulli(expit(−0.8 + 0.3 A1 − 0.5 W1))`. `A2 | ... ~ N(1.5 + 0.45 A1 + 0.6 L2 − 0.3 W1, 1.2)`
truncated to `[0, u]`. `Y ~ Bernoulli(expit(−2 + 0.2 A1 + 0.4 A2 − 0.03 A2² + 0.5 L2 + 0.3 W1))`.
**Law B'** adds a natural atom at node 2: `A2 = 1` with probability `p(h) = expit(−1.5 + 0.4 L2 + 0.3 W1) ∈ [0.1, 0.4]`, otherwise the truncated normal.
Every outcome probability lies inside `[0.05, 0.95]` (asserted).

**Plans.** P0 natural; P1 nonbinding `Scale(0.9, cap=None)` at both nodes (maps `[0, u]` into
itself); P2 binding `h`-dependent: `ModifiedPolicy` "+1 capped at u(h)" (pieces `[0, u−1)` shifted,
`[u−1, u]` identity), binding share ≥ 20% (asserted); P3 nonlinear Jacobian `a ↦ u (a/u)^0.8`
(inverse `u (b/u)^1.25`, derivative `1.25 (b/u)^0.25`); P4 two branches `a + 1` on `[0, 3)` and
`a − 1.5` on `[3, u]` (images overlap on `[1.5, 4)`, asserted ≥ 30% of mass); P5 on law B',
node 2 `max(1, 0.95 a)` with the declared atom `1`.
Truth: composite Gauss-Legendre quadrature split at every break (X12 `continuous_truth` pattern),
order doubled to 1e-10. Each plan's truth differs from P0 by > 0.01 and from every other plan by
> 0.005 (asserted).

**Primary** (R = 1,000, n = 2,000, seeds new and checked against the register): LTMLE and SDR at
one fold, density route with the oracle binned density (X12's `oracle_bins(n) = ceil(320 (n/2000)^(2/3))`,
index design) for P0-P4, the oracle mixed density for P5. Paired with **R `lmtp` 1.5.4, source
commit f04a2b47** (the image `longitudinal-mtp` and `longitudinal-sdr` record, rocker/r-ver 4.5.2),
through `tests/canonical/lmtp_mtp_adapter.R` and `lmtp_sdr_adapter.R` with the same ratio array and
shifted columns on both sides (X12 6.8). Gate: `SMOKE_GATE = 1e-6` on estimates and SEs in a
3-replicate smoke before declaration. These rows are comparator evidence and are labelled so.
Five-fold rows read margins under `reporting` (lmtp 1.5.4 fits the training-fold fluctuation).

**Property cells** (`FAILURE_BOUND = 0.01` in the module):

| cell | arm | failure it targets |
| --- | --- | --- |
| `interval_calibration/{p1,p2,p3,p4,p5}__correctly_specified` (LTMLE) | positive | calibration of each new construction |
| `interval_calibration/{p4,p5}__sdr` | positive | the SDR transform under branches and atoms |
| each with `__noise_control` and `__shrunken_se_control` (derived, `calibration_controls`) | controls | that the calibration rule can fail |
| `jacobian_necessity/p3__{declared, jacobian_dropped_control}` | pair, outcome GLM wrong (no `A²`, no `L2`) | a ratio without `|b'|` |
| `branch_necessity/p4__{declared, one_branch_control}` | pair, same outcome | Equation (3) summed over one branch |
| `atom_necessity/p5__{declared, mass_dropped_control}` | pair, same outcome | the atom without its preimage mass |
| `ratio_necessity/p2__{declared, unit_ratio_control}` | pair, same outcome | a ratio of one (the plug-in with a constant covariate) |

**Sizing.** Calibration cells: 7. Under the arm-pooled predictive rule (true SE ratio ~
N(pilot mean, s²/k_eff + τ²), τ at its 80% upper bound), my approximation of the 99% bootstrap
interval rule (normal SE-ratio estimate with SD `1/sqrt(2R)`) gives per-cell pass probability
0.967 at R = 2,800 for τ = 0.01 and the smallest family-wise ≥ 0.95 multiple of 400 at R = 4,000
(k = 6) to 4,400 (k = 9); at τ = 0.015 it needs 6,000 to 6,800. This approximation omits the
SE-estimate noise, so it is optimistic: it gives 0.977 at R = 2,400 where AGENT-BRIEF records 0.95.
**Declared rule:** the design test computes R from the pilot by the arm-pooled rule and the
shipped bootstrap, smallest multiple of 400 with family-wise ≥ 0.95 and per cell ≥ 0.90; the plan's
working value is R = 4,400. Necessity pairs: R = 1,000 each arm; each control's exact-law
standardized bias at n = 2,000 is computed before declaration (≥ 8 draws at n = 8,000, MC SE
recorded) and must give power ≥ 0.90 against the cell's failure threshold (F1 rule); a pair whose
control cannot reach it is redesigned before declaration, never weakened after.

**Budget (estimates; the smoke replaces them).** Python: 7 × 4,400 × ~2 s + 8 × 1,000 × ~2 s +
primary 1,000 × ~3 s ≈ 23 CPU-h. Memory: oracle index design ~0.8 GB per node at n = 2,000,
memory-capped pool (`tests.parallel.memory_capped_workers`, cap evaluated before each heavy pool:
the X12 lesson). R: 1,000 × ~12 s ≈ 3.5 CPU-h.

### 5.3 Study S2 `mtp-pricing` (Python property phase cloud-runnable; primary and R local)

**Law P (pricing).** Baseline `W1 ~ N(0, 1)`, `W2 ~ Bernoulli(0.4)`. For t = 1..τ, engagement
`L_t ~ Bernoulli(expit(0.3 + 0.6 W1 − 0.35 (A_{t−1} − 6) + 0.8 L_{t−1}))` (price feedback;
`A_0 = 6`, `L_0 = 0`); price `A_t | H_t ~ N(4 + 0.3 A_{t−1} + 0.8 L_t + 0.4 W1, 1)` truncated to the
declared support `[2, 8 + 2 L_t]` (dynamic pricing: engaged customers get, and tolerate, higher
prices). Purchase `Y ~ Bernoulli(expit(1.5 − 0.35 A_τ + 0.9 L_τ + 0.3 W1 − 0.1 Σ_{s<τ}(A_s − 6)))`;
revenue `R = Y A_τ` with declared support `[0, 10]`. τ ∈ {2, 3, 5}. Truth: quadrature at τ = 2;
10^7 draws of Definition 1 at τ = 3 and 5 with MC SE recorded below 0.1 × the bias margin (X12
6.12), cross-checked against quadrature at τ = 2 in the fast tier.

**Plans.** natural; "up 5%": `Scale(1.05, cap=Support upper u_t(h))` (binding, share asserted);
"down 10% floored at 2": pieces `[2, 2/0.9)` identity, `[2/0.9, u]` scaled (lower boundary binding,
two branches); (e1) "up 5% capped at the learned 90th percentile of price given (L_t, W1)" with
`SupportBoundary(LinearQuantileRegression, 0.9)`; (e2) "up 5% capped at the 90th dose percentile"
with `DoseQuantile(0.9)`.

**Primary** (R = 1,000, n = 2,000): LTMLE and SDR at one fold, exact analytic ratio supplied to
both sides (an `OracleRatio` nuisance; no binned design, so memory stays light at τ = 5), paired
with `lmtp` 1.5.4 f04a2b47 at τ = 2, 3, 5 (gate 1e-6 at one fold; five-fold rows under margins,
`reporting`). Comparator evidence, labelled. The R runner checks `lmtp_mtp_adapter.R` handles
τ = 5 (A2 step); if it hard-codes two nodes, a new `lmtp_pricing_adapter.R` sources the shared one,
which stays byte-identical (no shipped manifest moves).

**Property cells:**

| cell | arm | what it measures |
| --- | --- | --- |
| `interval_calibration/up__oracle__tau{2,3,5}` | positive | targeting with the exact ratio over follow-up lengths |
| `interval_calibration/up__learned_density__tau{2,3,5}` | positive | the default `density_bins=None` pooled-hazard density with a declared logistic hazard learner on `(H_t, bin)` interactions |
| `interval_calibration/up__learned_classifier__tau{2,3,5}` | positive | the classifier route with a declared learner (below) |
| `interval_calibration/revenue__learned_classifier__tau3` | positive | part (f): the revenue outcome with `q_bounds=(0, 10)` |
| `interval_calibration/fold_average__tau2` | positive, five folds | (e1), truth per replicate: (1/V) Σ_v Ψ(d_nv) by quadrature at each fold's fitted boundary |
| `interval_calibration/population__tau2` | positive | (e2), truth Ψ(θ_0) by quadrature at the population quantiles |
| each with noise and shrunken-SE controls | controls | |
| `target_mismatch/fold_average__{fold_target, population_target_control}` | pair | the (e1) interval scored on the population truth must miss: it measures `∂Φ (θ_nv − θ_0)`, the reason the target is declared |
| `derivative_necessity/population__{with_term, term_dropped_control}` | pair | (e2) without `∂Φ IF` must fail the SE-ratio band |
| `double_robustness/up__outcome_wrong__learned_classifier__tau3` | positive | consistency with a learned ratio and a wrong outcome GLM |
| `classifier_split/{unit_folds, row_folds_control}` | pair, five folds, a flexible classifier | (c): leaking a unit's copy across folds biases the cross-fitted ratio |
| cross-fitted LTMLE and SDR at τ = 3 | positives | the pooled cross-fitted construction under learned ratios |

**Learners, declared before the pilot.** Classifier candidates: degree-2 logistic on
`(a, h, a·h, 1{piece})` and a shallow regularized boosted classifier (AGENT-BRIEF: never a bare
`HistGradientBoosting` below 10k rows). Hazard learner: logistic on bin indicators and `H_t`
interactions. A 300-draw pilot per candidate at n = 2,000; the rule, written in the record before
the pilot: take the candidate with the smallest |bias|/SD among those whose pilot SE ratio lies in
[0.95, 1.05]; if none qualifies at some τ, the learned cells at that τ are declared `reporting`
with an owner before the run, and the pilot numbers are published. No oracle is substituted.

**Sizing.** Calibration cells: 15. Working value R = 4,400 (family-wise ≥ 0.95 for k up to 12
at τ = 0.01 under the approximation of 5.2); the design test computes the final R by the declared
rule, which may reach 6,000 to 7,600 if the pilot's τ upper bound is 0.015. The fold-average cell
reads its own truth per replicate, so it carries its truth computation (~0.5 s) per replicate.
Pairs: R = 1,000 per arm, power ≥ 0.90 computed on the exact law before declaration.

**Budget (estimates).** Fit cost assumed 1.5, 2.5 and 5 s at τ = 2, 3, 5 (one fold), ×5 for
five folds. Calibration: 15 × 4,400 × ~3 s average ≈ 55 CPU-h, of which the fold-average and
cross-fitted cells add ≈ 25 CPU-h; pairs 10 × 1,000 × ~4 s ≈ 11 CPU-h; primary ≈ 3 CPU-h. Python
≈ 95 CPU-h. R: 1,000 × (~7 + ~10 + ~17) s ≈ 9.5 CPU-h. If R rises to 7,600, Python ≈ 160 CPU-h.
Cloud runs save in parts (container restarts); the cloud runs the property phase and the local
thread runs primary and R with `--skip-properties` (`tests/canonical/regenerate.py:769`).

### 5.4 Harness rules for both studies

- `draw_and_fit` returns `replication.PhaseResult`; every R call is wrapped in `study_stage`; the
  R runner's `withCallingHandlers(warning=...)` raises `study_fatal_error`; R CSVs are read with
  `float_precision="round_trip"`.
- Seeds: new, checked against the register; diagnostic seeds in the `diagnostic` stream.
- **Red-cell reading, declared in the record commit before any run:** a red primary truth row of
  `cleverly`, a red one-fold parity row, or a failed gate blocks the merge and is diagnosed. A red
  calibration row is finite-sample only if its SE-ratio 99% interval contains 1, its coverage is
  consistent with 0.95, and the diagnosis finds no defect; it then goes to `reporting` with an
  owner, declared before any repeat. Any other red row is a defect suspect: diagnose, fix, re-run
  under a fresh declaration. Five-fold parity rows are `reporting` construction comparisons.
  No budget, margin, law or learner moves after a verdict.
- Publication: `gated`, except the cells pre-declared `reporting` above.

### 5.5 Existing studies

No part changes a default numeric path: (a) is opt-in; (b) adds a path that is refused today;
(c) adds tests; (d) changes metadata text; (e) adds opt-in tuners; (f) adds a refusal that no
registered study reaches (no registered longitudinal study has a continuous outcome; checked:
`longitudinal-sdr` and `longitudinal-mtp` are binary, and LTMLE already refuses an undeclared
cross-fitted continuous scale at `estimator.py:3850-3870`). So **no study regenerates**; T-r1
proves it. If T-r1 is nonzero for any study, the implementer stops and diagnoses before going on.
The executed notebooks that print identification text (`docs/examples/longitudinal-tmle.ipynb`,
`interventions.ipynb`) are re-executed if (d) changes their printed output
(`python scripts/execute_notebook.py`).

---

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/longitudinal-tmle.md` "Modified treatment policies at a node" (349-422) | declared support and its check; the mixed-law contract and the refusal; data-tuned maps with both targets, their conditions and labels; outcome support (R-f1); the two interpretations; the learned-ratio evidence replaces "the default estimated density is untested" if S2's learned cells pass |
| `docs/technical-reference/point-treatment-tmle.md` "Modified treatment policies" | the point versions of (a), (b), (e), (d) |
| `docs/technical-reference/scope-and-refusals.md` | every row of 1.2; the threshold refusal row rewritten to R-b1 |
| `docs/technical-reference/natural-extension-verdicts.md` | three rows: mixed atom law (2.3), fold-average MTP target (2.4), population target by the chain rule (2.5) |
| `docs/technical-reference/evidence.md` | rows for the new instruments and what none sees (a declared support that is wrong but consistent with the data; an atom's mass near zero) |
| `docs/technical-reference/method-evidence/mtp-boundaries.md`, `mtp-pricing.md`; `validation-grid.md`; `technical-reference/index.md` | new; comparator rows labelled comparator evidence |
| `docs/references.md` | Hubbard et al. (2016) with the version read; Díaz et al. (2023) Assumption 1 and Theorem 1 locators; the erratum entry rewritten from the first-hand read |
| `docs/user-guide/estimands.md` | "Declare the dose support" and "Tune a cap from the data" with the smallest working examples (not refusals) |
| `docs/api/interventions.md`, `docs/api/object-index.rst`; numpydoc for `Support`, `DoseQuantile`, `SupportBoundary` (and `EXAMPLE_TARGETS` if siblings are there) | new public objects |
| `docs/architecture-invariants.md` | a tuned map is not a known map: it carries a target declaration, and an (e1) fit refuses refit-based consumers as the learned rule does |
| `docs/roadmap.md` | delete the B2 X40 grid row (219) and the X40 section (672-711); X42's dependency (221) becomes "X38, X41; shipped continuous-policy validation"; X42 text unchanged otherwise; move the "counterfactual natural treatment history" sentence to the future-investigation row it belongs to; grep `docs/`, `src/`, `tests/` for `x40-` and `X40` and rewrite every link |
| prose | `python -m tests.prose`, judge each finding, `--update`, `tests/prose-report.md`; `nox -s docs` |

---

## 7. Order of work and dependencies

**X31 merges first.** X31 is in implementation with its study scaffold registered (branch head
`d62c018`) and changes `interventions/policy.py` (+1,444 lines, `JointPolicy`, counterfactual-frame
checks inside `check_continuous_policy`), adds `interventions/joint_density.py`, and rewrites
`learners/density.py`, `density_ratio.py`, `longitudinal/data.py` (`node_kinds`), `regimen.py`,
`sequential.py`, `study.py` and `methods.py` (`ModelSpec.ratio`). Every X40 code part edits the same
functions. Two branches editing `check_continuous_policy` and `_continuous_node_ratios` at once
would conflict, and they share facts (node-kind names, the refusal texts that name X31). X40
implementation starts from `main` after the X31 merge. Planning, the plan review, the erratum read
(A2) and the S1/S2 law probes may run now, because they touch no shared code.

**What X40 re-syncs after X31 merges:**
1. the `check_continuous_policy` signature and X31's counterfactual-frame checks (X31 rev 3.1 H2):
   the declared-support check and the atom branch run on every frame the ratio reads;
2. mixed nodes: a support per continuous component, atoms per component (the factor `g_k`
   becomes mixed on the density route; the stacked design gains component indicators), tuned caps
   inside `JointPolicy` components; each with a witness;
3. `ModelSpec.ratio` and the study spine (X31 rev 3.1 M2);
4. X31's identification text for vector nodes, rewritten with part (d);
5. T-r1 adds `vector-mtp`.

Other rows: X39 (no shared code; laws named apart), X22(d)/(e) (trim reads `node_ratio`; no
change), X11 (R-e3 names it; X40's fold-specific longitudinal targeting is reusable by X11(b)),
X42 (depends on X40; its pricing tutorial uses S2's law and the declared-support API).

**Steps.**

| step | work |
| --- | --- |
| A1 | after X31 merges: branch from `main`, venv, baseline fast suite |
| A2 | read the erratum first-hand (local thread, a browser on Project MUSE or PMC13155344) and re-read the Díaz et al. (2023) PDF for page locators; record both in `X40-progress.md`. If the erratum changes Assumption 1's history, revise 2.1 and 3.2 before code |
| B | (a) support and its refusals; T-a*, M-a* |
| C | (b) mixed law on both routes, LTMLE, SDR, point; T-b*, M-b* |
| D | (c) controls T-c*, M-c* |
| E | (e1), (e2), point and longitudinal; T-e*, M-e* |
| F | (f) R-f1; T-f1, M-f1 |
| G | (d) from the erratum text; T-d1 |
| H | X31 compositions (re-sync list) |
| I | T-r1 replay; fast suite; implementation review (Opus high), remediation |
| J | S1, S2: modules, R runners, design tests (truths, pass probabilities, power, seeds, budgets), smoke and gates, declaration commit pushed; then the study queue: S1, then S2, one at a time, once, last |
| K | method-evidence pages, grid, docs, roadmap, prose, `nox -s docs`, PR, CI, merge |

---

## 8. Open questions, with recommended answers

| id | question | recommendation |
| --- | --- | --- |
| Q1 | The erratum is unread. Merge (d) on Díaz et al. (2023) alone? | No. (d) waits for the A2 read; the other parts do not depend on its wording except 2.1's positivity history, which A2 settles before step B. If the erratum stays unreadable, ask the user for a copy; do not cite it |
| Q2 | (b): ship the mixed contract or keep the refusal? | Ship it for declared atoms with recorded mass, and keep R-b1 for the zero-mass case. Prices often sit on recorded points (floors, list prices), and there the ratio exists and the target is regular |
| Q3 | (e1): fold-specific targeting or the pooled update? | Fold-specific on validation rows: it meets Hubbard et al. Theorem 1's conditions as stated; the pooled update across different fold maps needs X11(b)'s unread argument |
| Q4 | (e): one target or both? | Both, declared: (e2) where the tuner is finite-dimensional, (e1) for any treatment-law tuner. The row's "estimated support boundary" has no regular population target, so (e1) is required; the generous-extension rule requires (e2) where the chain rule applies |
| Q5 | (e2) derivative: kernel average or the density value on the density route? | The kernel average on both routes. It needs only consistency, works without a density, and keeps one code path |
| Q6 | (f): refuse undeclared continuous outcomes for every LTMLE fit, not only MTP fits? | No. Section 5.2's known-bounds transform is the MTP estimator's; in-sample static regimens keep today's behaviour, and the cross-fitted refusal already exists (`estimator.py:3850`) |
| Q7 | Point `TMLE` scope for (a), (b), (e)? | Include it: the checks and ratio code are shared (`PolicySet`), and X42 may use a one-node pricing example |
| Q8 | Close the `mtp-point-calibration` owner in S1 with a re-declared `halve` cell? | No. That owner belongs to `policy-point-mtp` and closes on its own terms; adding it here would mix a point estimator into a longitudinal study |
| Q9 | Should S2 also pair the learned classifier with lmtp's own `cf_density_ratios` (unsupplied pair)? | Yes, as a margin-read reporting row at one fold with matched GLM classifiers, if X31's `vector_mtp_parity` check of the stacked design (X31 rev 3.1 M5) has landed and shows the designs align; otherwise omit it. It is comparator evidence for the learning step only |
