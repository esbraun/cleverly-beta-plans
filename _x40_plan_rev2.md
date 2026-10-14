# X40 plan: continuous-policy validation and support checks (rev 2)

Row: TRACKER 21, roadmap `docs/roadmap.md` "X40. Continuous-policy validation and support checks"
(lines 672-711 at bb7a0ce), milestone B2, dependency of X42. Owner: cloud session r322db.
Planning branch: `claude/project-thread-r322db` in both repos. Code read at cleverly-tmle
`bb7a0ce` (= origin/main). Every `file:line` below is at bb7a0ce unless it names the X31 branch.
X31 (`origin/claude/project-thread-11hqi6`, head `d62c018`) rewrites the same modules; section 7
says what merges first and what X40 re-syncs.

Rev 2 answers the rev 1 review (`X40-plan-review.md`: 1 blocker, 8 majors, 10 minors, 2 nits) and
folds in the erratum read (`X40-erratum-notes.md`). Rev 1 is kept at `_x40_plan_rev1.md`.
Section 9 gives the disposition of every finding. Every new design number comes from a probe in
`reviews/x40/rev2/`; section 5.0 lists each command and its output.

Decisions that bind this plan and are not reopened: Eric's "best theoretical option" rule (no
option chosen for study cost; fix within the row; no new roadmap row to dodge cost); comparator
parity is acceptance evidence and is labelled comparator evidence; property-phase
`FAILURE_BOUND = 0.01`; intervals ship only where the cited theory holds; a delivered row leaves
`docs/roadmap.md`; no backward-compatibility code.

---

## 0. Sources read

| source | copy and locator read | what it gives this plan |
| --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542):846-857, DOI 10.1080/01621459.2021.1955691 | the published PDF on epiresearch.org (the copy `docs/references.md:661-667` names), read through WebFetch on 2026-10-14 by this planner, and re-read by the plan reviewer the same day (page numbers from the running headers). Definition 1 (p. 848). Assumption 1, positivity "If (a_t, h_t) ∈ supp{A_t, H_t} then (d(a_t, h_t), h_t) ∈ supp{A_t, H_t}"; Assumption 2 (standard sequential randomization) `U_{A,t} ⊥ U_{L,t+1} \| H_t`; Assumption 3 (strong sequential randomization) `U_{A,t} ⊥ (U_{L,t+1}, U_{A,t+1}) \| H_t`; Theorem 1 (i) LMTP-SI under Assumptions 1 and 2, (ii) LMTP under Assumptions 1 and 3; positivity "may be enforced by definition of d" (all p. 849). Section 4: the threshold policy "is not pathwise differentiable", its term "involves estimation of the causal effect of a static intervention", Assumption 4, Equation (3), the discrete formula, "Efficiency theory in this paper focuses on functions d that do not depend on P" (p. 850). Theorem 2 (p. 851). Theorem 3, the product remainder and `P{r_t < c} = P{r̂_t < c} = 1` (**p. 853**; rev 1 said 852, which was wrong). Section 5.4, "the rows in the augmented dataset are not iid" (p. 855) | identification, the policy-density formulas, the efficiency restriction to maps that do not depend on P, the remainder form |
| Williams and Díaz (2025), "Errata to: lmtp: An R Package for Estimating the Causal Effects of Modified Treatment Policies", *Observational Studies* 11(3):365-367, doi:10.1353/obs.2025.a973072 (corrects Obs Stud 9(2):103-122, doi:10.1353/obs.2023.0019) | **read through a relayed full read, not first-hand.** A local research session on Eric's machine read the open copy PMC13155344 in full on 2026-10-14. The coordinator relayed its notes and quotes (`X40-erratum-notes.md`). This planner could not open it: Project MUSE served a verification challenge, PMC served a reCAPTCHA, and Europe PMC REST returned HTTP 429 | the erratum corrects only the identification assumptions. Assumption 2 of the software paper becomes "Strong Exchangeability", `A_t ⊥ Y(ā_t, d_{t+1}(A_{t+1}(ā_t), H_{t+1}(ā_t))) \| H_t` for all `ā_t ∈ supp Ā_t`, which holds if every common cause "of the exposure, outcome, and future covariates and exposures" is measured. The original read `A_t ⊥ Y(ā) \| H_t`. Consistency (Assumption 1), positivity (Assumption 3) and the sequential-regression formula are unchanged. The erratum cites JASA as its source but does not name Theorem 1; its strong exchangeability is the potential-outcome form of JASA's strong sequential randomization (Assumption 3 of JASA). Version caveat: the research session read JASA as arXiv:2006.01366v4; the published-page locators above come from the cloud reads |
| Hubbard, Kherad-Pajouh and van der Laan (2016), *IJB* 12(1):3-19, DOI 10.1515/ijb-2015-0013 | the publisher's HTML (degruyterbrill.com), main text Sections 1-6, read through WebFetch by this planner and by the reviewer. Proofs and supplement not read. Already in `docs/references.md:1174-1182` with the note that the publisher page returned no text | Section 2: the sample-split data-adaptive target (1/V) Σ_v Ψ_{d_nv}(P_0) and the average of split-specific estimators. Theorem 1: each split-specific estimator asymptotically linear at P_0 given its parameter-generating sample, and each split-specific curve's squared L2 norm converging to a split-indexed limit, give asymptotic normality with σ² = (1/V) Σ_v σ_v², estimated by (1/V) Σ_v P_n IC²_{v,n}. The extracted remainder order "o_P(1/n)" is garbled, and both readers take it as o_P(n^-1/2) |
| van der Laan and Luedtke (2015), Appendix B; Montoya, van der Laan, Skeem and Petersen (2023), *IJB* 19(1):239-259, Section 3.2 Step 2(c) and Section 4.2 | not re-read. Cited through the package's own first-hand records (`docs/technical-reference/point-treatment-tmle.md:758-797`; `docs/roadmap.md` X11 row (h)) | the fold-evaluated estimate and the variance form V^-2 Σ_v n_v^-2 Σ_{i∈v} D_i², for point treatment only (2.4 says what X40 adds) |
| code at bb7a0ce | `interventions/policy.py` (policy, branch, check and support sections; `Piece` 311-372 with the inverse/derivative rule at 362-366; `_TIE_EXCESS` 157); `learners/density_ratio.py`; `longitudinal/sequential.py` 49-63, 754-1013, 1014-1215, 1284-1386, 1452-1520; `longitudinal/regimen.py` 960-1180; `longitudinal/estimator.py` 3785-3870; `study.py` 700-760, 945-995, 2616-2700, 2905-2925; `targets/base.py:198-220`; `targets/builtin.py` 222-250; `utils/bounds.py` 174-260; `validation/longitudinal.py` 60-70, 535-640; `estimators/tmle.py` 1100-1110, 1965-2000, 2085-2100; `tests/studies/evidence/property_verdicts.py` 809-1060 (control sides and necessity rule); `tests/discrete_law_longitudinal_mtp.py` 1-60 | section 3 |
| studies at bb7a0ce | `tests/studies/longitudinal_mtp_common.py` (law, learners 462-610); `canonical_policy_point_mtp.py`; `canonical_longitudinal_sdr.py`; `oracle_density_bins.py`; committed `properties.csv` of `policy-point-mtp` (27 cells) and `longitudinal-mtp` (40 cells); `longitudinal_mtp/manifest.json` (lmtp 1.5.4, commit f04a2b47, rocker/r-ver 4.5.2) | section 5.1 |
| plans | AGENT-BRIEF.md; X12-plan.md rev 2 and its progress and post-run reviews; X31-plan.md rev 3.1, X31-progress.md; LINEAR-REMAINDER-AUDIT.md; X40-plan-review.md and its probes (`reviews/x40/`); X40-erratum-notes.md | sections 5, 7, 9 |

---

## 1. Scope

### 1.1 What ships

| part | ships | readiness of the claim |
| --- | --- | --- |
| (a) declared support | a per-node declared conditional support `Support(lower, upper)` (floats or functions of the policy frame). Longitudinal API: `continuous_treatment=` accepts a mapping `{name: Support \| None}` on `LTMLE.fit` and `SDR.fit`. Point API: `TMLE.fit(..., treatment_kind="continuous", treatment_support=Support(...))` (`tmle.py:1105` takes `treatment_kind=`; point fits have no `continuous_treatment=`). Pre-fit `DataError`s R-a1 (assigned doses outside the support) and R-a2 (observed doses outside it). The support report keeps the estimated unsupported mass on the density route and adds the declared-support count on both routes | published support: JASA Assumption 1 is a support statement; the erratum leaves positivity unchanged |
| (b) mixed law at an atom | a declared atom set (`dose_atoms={node: (value, ...)}` longitudinal; `dose_atoms=(value, ...)` point) for a dose with a **recorded point mass**. The ratio is taken with respect to Lebesgue measure plus counting measure on the atoms, for **every branch kind** (`Shift`, `Scale`, `ModifiedPolicy` pieces, `Randomizer` mixtures), on both ratio routes, for `LTMLE`, `SDR` and point `TMLE`. A piece that sends an interval to an atom is declared `Piece(lower, upper, to_atom=value)`. Three pre-fit refusals guard the existence condition: R-b1 (collapse onto a value with no declared atom), R-b3 (a declared atom moved to a value with no declared atom), R-b4 (an undeclared observed atom) | natural extension (2.3): JASA Theorem 2 with the ratio as a Radon-Nikodym derivative under the full condition `P^d(· \| h) ≪ P(· \| h)` |
| (c) classifier controls | fast-tier controls: folds over stacked rows, inner folds without the unit grouping, unequal copy weights, normalization. One registered pair (`classifier_split`), powered from a learner pilot (5.3) | no new claim; they check the shipped Section 5.4 construction |
| (d) assumptions | the causal metadata gives the MTP effect and its stochastic-intervention (LMTP-SI) reading as two interpretations, each with its own exchangeability assumption, in place of the joined sentence at `study.py:2656-2682` and the point text at `targets/builtin.py:222-246`. The MTP-effect reading cites JASA Theorem 1 (ii) (strong sequential randomization) and the erratum's strong exchangeability; the LMTP-SI reading cites Theorem 1 (i) (standard sequential randomization). Consistency and positivity are shared | published: JASA Theorem 1 (p. 849) and the erratum (relayed read, section 0) |
| (e) data-tuned maps | (e1) **fold-average target** for any map whose tuning reads only the treatment law (`DoseQuantile`, or a `SupportBoundary` with any declared learner), built on each fold's training rows, with fold-specific targeting on validation rows. (e2) **population target** for a **finite-dimensional** tuner: a fixed number of dose quantiles (`DoseQuantile`), or a `SupportBoundary` whose learner is a declared linear quantile regression (`LinearQuantileRegression`, a Z-estimator). The influence curve gains the tuner's derivative term. The analyst declares the target; nothing defaults | (e1): Hubbard et al. Theorem 1 with JASA Theorem 2 per fold; the longitudinal per-fold validation fluctuation is this plan's derivation (2.4). (e2): natural extension by the chain rule (2.5) |
| (f) outcomes | bounded binary outcomes as today. A continuous outcome (revenue) in an `LTMLE`, `SDR` or point `TMLE` fit that holds a modified treatment policy needs a declared `q_bounds`, in sample as well as cross-fitted. An outcome outside the bounds raises; nothing is clipped | JASA Section 5.2 transforms a continuous outcome with known bounds; the roadmap row asks that a revenue outcome declare its support |

Every part applies to every node kind on `main` when X40 starts, including X31's mixed vector nodes
(section 7). Each such composition gets its own witness or a refusal whose reason is theoretical.

### 1.2 What stays refused, with the text

| id | request | class | message |
| --- | --- | --- | --- |
| R-b1 | a map that sends an interval of positive natural mass to one value that is not a declared atom (replaces the texts at `policy.py:1208-1215` and `1280-1285`; the `Scale(factor=0)` text at `policy.py:274-280` gains its last sentence) | `CapabilityError` | `"policy {name!r} at {where} maps the interval [{l:g}, {u:g}) to the single dose {value:g} on a continuous treatment. The natural dose has no recorded mass at {value:g}, so the law of the assigned dose has an atom that the observed law lacks, and no density ratio exists. The mean then contains the mean under the static dose {value:g}, which is not pathwise differentiable (Díaz et al. 2023, Section 4, journal page 850), so no root-n interval exists. If the dose has a recorded point mass at {value:g}, declare it with dose_atoms and the piece with Piece({l:g}, {u:g}, to_atom={value:g}). Otherwise use a piecewise map that moves every dose, or collapse the dose into categories and declare the policy on a categorical node"` |
| R-b2 | `dose_atoms` names a value with no observed at-risk row at that node, or with none in some outer training fold | `DataError` (pre-fit) | `"dose_atoms declares {value:g} at node {node!r}, but {where_none}. A declared atom needs recorded mass: the ratio at the atom divides by P(A = {value:g} \| H), which the data estimate only from rows that received it"` |
| R-b3 (new, B1) | a branch that moves a declared atom to a value that is not a declared atom (for example `Shift(0.5)` or `Scale(0.9)` at a node with an atom at 3) | `CapabilityError` (pre-fit) | `"policy {name!r} at {where} moves the declared atom {atom:g} to {image:g} ({branch}). The natural dose has no recorded mass at {image:g}, so every row that holds the dose {atom:g} receives a dose where the observed law has no mass. The law of the assigned dose then has an atom that the observed law lacks, and no density ratio exists: this is the failure of a collapse (Díaz et al. 2023, Section 4, journal page 850) reached from the atom. Hold the atom in place (a cap or a piece that keeps it), send it to another declared atom, or, if the dose has recorded mass at {image:g}, declare it in dose_atoms"` |
| R-b4 (new, M1) | at a continuous node, an observed dose value that holds more than `_TIE_EXCESS` (1%) of the at-risk rows and at least 20 rows, and is not in `dose_atoms` | `DataError` (pre-fit, before plan resolution) | `"node {node!r} records the dose {value:g} on {count} of {total} rows at risk ({share:.1%}). A continuous dose with a recorded point mass needs that mass declared: the density of a continuous dose has no mass at a point, so a ratio that treats the atom as density is wrong at every row a policy moves to or from it. Declare dose_atoms={{{node!r}: ({value:g},)}}, or code the node as categorical if every dose sits on a grid"` |
| R-e1 | a tuned map with no declared target | `CapabilityError` (pre-fit) | the shared undeclared-function pattern (`_POLICY_DECLARATION`, `policy.py:160-175`) with field `target` and meaning "which parameter a data-tuned map estimates" |
| R-e2 (rewritten, M4) | `target="population"` with a `SupportBoundary` whose learner is not a declared finite-dimensional Z-estimator | `CapabilityError` (pre-fit) | `"policy {name!r} tunes its map with {tuner}, whose learner {learner!r} has no declared finite-dimensional parameter. The population target needs the influence function of the tuned boundary, and only a boundary indexed by a finite vector that solves an estimating equation has one here (a dose quantile, or LinearQuantileRegression with its estimating equation). A learner of growing dimension has no such curve in any result this package uses. Declare target='fold_average', which estimates the average over folds of the means under each fold's own map, or tune the boundary with DoseQuantile or LinearQuantileRegression"` |
| R-e3 | a tuner that reads the outcome or a fitted outcome regression | `CapabilityError` | `"policy {name!r} tunes its map with the outcome. A map chosen to optimize the outcome is a learned policy, whose value needs a limiting-policy condition and its own contract (docs/roadmap.md X11). A data-tuned map in this release reads the treatment law only: a dose quantile or a learned support boundary"` |
| R-e4 | `target="fold_average"` with one fold | `CapabilityError` | `"target='fold_average' builds each fold's map on that fold's training rows and estimates its mean on the held-out rows, so it needs n_folds of at least 2. For an in-sample fit, tune the map with a finite-dimensional tuner and declare target='population'"` |
| R-f1 (m4) | an `LTMLE` or `SDR` fit with a modified-treatment-policy node, a continuous outcome and `q_bounds=None`; and the same for a point `TMLE` fit with a continuous dose | `LongitudinalError` for `LTMLE`/`SDR`, the class of the sibling at `estimator.py:3864`; the point fit raises the class of its sibling `refuse(...)` at `tmle.py:2094` | `"a continuous outcome ({outcome!r}) under a modified treatment policy needs q_bounds equal to its known support. The estimator of Díaz et al. (2023), Section 5.2, maps the outcome onto [0, 1] with known bounds, and a policy on a continuous dose moves rows toward doses where few outcomes were recorded, so the bounds must be the support the outcome can take, not the range this sample shows. Declare q_bounds=(lower, upper); the fit raises on an outcome outside them and never clips one"` |

Kept unchanged: the refusals of a static dose or rule at a continuous node (`regimen.py:1135-1140`),
a risk-ratio tilt at a continuous node (`policy.py:1142-1146`), an `apply=` map on a continuous
node (`policy.py:1149-1156`), an estimated `policy_kind`, and every X12 refusal. In-sample static
regimens keep the padded in-sample scale (`bounds.py:230-236`); R-f1 does not say it is invalid.

### 1.3 Out of scope (each with its owner)

| request | owner | reason |
| --- | --- | --- |
| a policy that reads the counterfactual natural treatment history | the future-investigation row the X12 delivery opened (arXiv:2605.24167); the roadmap's audit sentence in X40 moves there | new theory ("needs an audit first") |
| a fixed continuous path (prices of exactly $10, $12, $11) | refused today by `refuse_continuous_assignments`; X42's tutorial shows the categorical-grid and stochastic alternatives | not pathwise differentiable (Eligibility table, last example) |
| the population target for a non-parametric boundary learner | refused (R-e2); (e1) covers it | no influence function for a boundary of growing dimension in any source used |
| ratio truncation, Markov order `k` | X22(d), (e) | X12 plan 6.10 |
| learned policies that optimize the outcome | X11 | R-e3 |
| more than five decisions; censoring with support loss for categorical targets | X39 | X39 owns binary and categorical targets at 3-5 nodes |

---

## 2. Theory

### 2.1 Estimand and identification

Definition 1 of Díaz et al. (2023): `A^d_t = d_t(A_t(Ā^d_{t-1}), H_t(Ā^d_{t-1}))`, with `d_t` known.
θ = E[Y(Ā^d)]. The observed-data functional is the sequential regression
`m_τ(a, h) = E[Y | A_τ = a, H_τ = h]`, `m_t(a, h) = E[m_{t+1}(d_{t+1}(A_{t+1}, H_{t+1}), H_{t+1}) | A_t = a, H_t = h]`,
θ = E[m_1(d_1(A_1, L_1), L_1)].

Theorem 1 (p. 849): (i) under Assumptions 1 and 2 (standard sequential randomization) the
functional identifies the LMTP-SI, the mean under the stochastic intervention whose law at each
node is the law of `d_t(A_t, H_t)`; (ii) under Assumptions 1 and 3 (strong sequential
randomization) it identifies the LMTP. The erratum states (ii)'s condition in potential-outcome
form (strong exchangeability) and says it holds when every common cause of the exposure, the
outcome, and future covariates and exposures is measured. It leaves consistency and positivity
unchanged. At τ = 1, Assumption 3 has no `U_{A,t+1}` and reduces to Assumption 2, so the point
fit carries both readings under one exchangeability assumption; the metadata says so.

Positivity reads the history the policy acts on. The declared-support check (a) evaluates
`d_t(A_t, H_t)` on the observed history, which the estimator conditions on (`regimen.py:1078-1080`:
the frame holds observed values that stand for the intervened ones). An intervened history the
data never record cannot be checked, so the docs state that the check covers recorded histories.

### 2.2 Influence curve and remainder (shipped, restated)

D* = Σ_t W_{1:t}(Z_t − m_t(A_t, H_t)) + m_1(d_1(A_1, H_1)) − θ, with `W_{1:t}` the cumulative
product of node ratios `r_s = g^d_s/g_s` times censoring factors. Theorem 3 (p. 853): the remainder
is Σ_t of products of the ratio error and the regression error, plus the bounded-ratio condition.

**Linear-remainder check.** No part of X40 fits a reduced regression or a mechanism on an
estimated index. The reviewer verified this for every part (review, "Verified plan claims", last
row).

| part | remainder | linear-remainder form? |
| --- | --- | --- |
| (a) | unchanged: a pre-fit check | no |
| (b) | Theorem 3's product, with `r` the ratio of 2.3. At an atom, `m_t(a_k, h)` is a regression on a positive-mass cell; the designs gain `1{A_t = a_k}` columns | no |
| (c), (d) | unchanged | no |
| (e1) | per fold, conditional on the training rows, Theorem 3's product for the fixed map `d_nv`; plus Hubbard's split-indexed curve convergence | no |
| (e2) | Theorem 3's product, plus `(∂Φ_n − ∂Φ_0)'(θ_n − θ_0)`, `O(‖θ_n − θ_0‖²)`, and the training-tuner perturbation of 2.5, each o_P(n^-1/2) under the stated conditions | no |
| (f) | unchanged; the declared scale removes a data-dependent scale | no |

So the AGENT-BRIEF "non-H1 cell" requirement does not apply, and intervals ship under the existing
`influence_curve` status wherever Theorem 3's conditions are stated.

### 2.3 Part (b): the mixed law and its existence condition

Let `D_t` be the natural dose with law
`P(D_t ∈ · | h) = Σ_k p_k(h) δ_{a_k} + (1 − Σ_k p_k(h)) f(· | h) da` for a declared finite atom set
`A = {a_k}`, `p_k(h) = P(D_t = a_k | h)`. The dominating measure is μ = Lebesgue + counting on `A`,
and `g(a | h) = dP/dμ` is `p_k(h)` at an atom and `(1 − Σ p) f(a | h)` elsewhere.

**Existence (B1).** The ratio `r = dP^d/dP` exists if and only if `P^d(· | h) ≪ P(· | h)` for
almost every `h`. For a map built from smooth invertible pieces, interval-to-atom pieces and an
atom map, that holds if and only if two conditions hold:

1. every atom of `P^d(· | h)` is a declared atom with `p_k(h) > 0`. An atom of `P^d` arises in two
   ways: a piece sends an interval of positive mass to one value (a collapse), or the map sends a
   declared atom `a_j` to a value `d(a_j, h)`. So every collapse target and every atom image must
   be a declared atom. R-b1 refuses a failed collapse target; R-b3 refuses a failed atom image;
   R-b4 refuses an atom the analyst did not declare, which would hide both failures;
2. the continuous part of `P^d(· | h)` is absolutely continuous with respect to the continuous part
   of `P(· | h)`. Assumption 4 on the smooth pieces gives a Lebesgue density, and the declared
   support (a) puts it where `f(· | h) > 0`.

A smooth piece whose image passes through an atom location adds Lebesgue mass only, which has
measure zero at a point. It needs no refusal.

**The ratio.** With `d_j` the smooth pieces on `I_j` (inverse `b_j`), `C_k` the intervals sent to
`a_k`, and `α(a_j)` the image of atom `a_j`:

- at an atom: `g^d(a_k | h) = (1 − Σ p) ∫_{C_k} f(s | h) ds + Σ_{j: α(a_j) = a_k} p_j(h)`, so
  `r(a_k, h) = g^d(a_k | h) / p_k(h)`;
- elsewhere: Equation (3) on the continuous part,
  `g^d(a | h) = (1 − Σ p) Σ_j 1{b_j(a) ∈ I_j} f(b_j(a) | h) |b_j'(a)|`, and
  `r(a, h) = g^d(a | h) / ((1 − Σ p) f(a | h))`.

Theorem 3's bound needs `p_k(h) ≥ η > 0` on the support of `H_t`.

**One ratio for every branch kind.** Rev 2 writes the mixed ratio once, in `PolicySet`. Each
branch kind lowers to the form above: a list of smooth pieces (`I_j`, `b_j`, `|b_j'|`), a list of
collapse intervals with their atom, and an atom map. A capped `Shift(δ, cap=c)` is the pieces
`(−∞, c − δ)` shifted and `[c − δ, ∞)` held, with atom map `a ↦ a + δ` if `a + δ ≤ c`, else `a`. A
`Scale` is the same with `a ↦ c a`. A `ModifiedPolicy` gives its pieces directly. A `Randomizer`
mixes its branches' laws with their known probabilities, so `g^d = Σ_j π_j g^{d_j}` and each branch
is checked on its own.

Why this option and not a refusal of non-`ModifiedPolicy` branches at an atom node: the theory
above needs only the pieces and the atom map, which every branch kind has. A capped `Shift` that
holds a list-price atom above its cap, or a `Scale` at an atom at 0, meets condition 1 and has a
regular target. Refusing it would refuse a supported, well-posed composition, which CLAUDE.md
forbids. At a node with no declared atom, the shipped closed forms (`_shift_ratio`,
`policy.py:814-833`; `_ScaleBranch.ratio`, 850-863) stay in place byte for byte, so T-r1 holds.
Witness T-b6 checks that the lowered form equals each closed form at a no-atom node to 1e-12.

**Why the zero-mass case stays refused.** With `p_k(h) = 0`, `P^d` has an atom that `P` lacks, so
no ratio exists. θ is still identified when `a_k` lies in the support, but its term
`E[P(D_t ∈ C_k | H) m(a_k, H)]` is a static-dose mean at a continuous point, which page 850
records as not pathwise differentiable. R-b1 and R-b3 keep the refusal with that reason.

**Why the positive-mass case qualifies.** Base: JASA Theorem 2 and its two density formulas
(discrete formula and Equation (3), p. 850). Steps: (1) a finite partition of the dose support into
the declared atoms and the continuous remainder; (2) the influence curve of 2.2 with `r` the
Radon-Nikodym derivative with respect to μ. `E[m(d(D, H), H) | H] = ∫ m(a, H) dP^d(a | H) =
∫ m(a, H) r(a, H) dP(a | H)`, so a perturbation of the outcome law contributes `r(A, H)(Y − m(A, H))`
and a perturbation of the dose law contributes `m(d(A, H), H) − E[m(d(A, H), H) | H]`, as in the
two cases Theorem 2 names. Objection search: page 850 covers the zero-mass case only; Hoffman et
al. (2024) Technical Requirements concern a continuous exposure without an atom. I did not read
the supplement proof of Theorem 2, so the claim that it uses only the existence of `r` is this
plan's derivation, written into `natural-extension-verdicts.md` as such. Inherited conditions:
bounded ratio (so `p_k(h) ≥ η`), Theorem 3's product rate, and a regression consistent at each atom.

**Undeclared atoms (M1).** An atom the analyst did not declare breaks condition 1 silently: the
binned density spreads the point mass over a bin, and a policy that moves the atom gets a ratio of
no law. R-b4 detects a recorded atom by the tie share of the observed doses. The threshold is the
shipped `_TIE_EXCESS = 0.01` (`policy.py:157`) and a floor of 20 rows, so a dose recorded to the
cent on a range of a few units never trips it. The check reads observed doses at every continuous
node, before any plan resolves. It runs for every branch kind, unlike `_check_ties`
(`policy.py:1258`), which reads assigned doses of a `ModifiedPolicy` only.

**Estimation.** Density route: `p_k(h)` by the node's multinomial classifier over "which atom, or
none" (the categorical-node fit), and the pooled-hazard density of the dose on the rows with no
atom. `P(D ∈ C_k | h)` sums the fitted bin masses over `C_k`, with a linear share of a partial bin;
the witness grid aligns `C_k` with edges so the sum is exact. A node whose every observed dose is a
declared atom fits no continuous density, and its ratio is the discrete formula. Classifier route:
the stacked design gains the indicator columns `1{a = a_k}`; Section 5.4 needs no density, and the
indicator lets the classifier represent the jump of the odds at an atom.

### 2.4 Part (e1): the fold-average target

Each outer fold v fits a tuner on its training rows `T_v` and gets a known map `d_nv`. The target
is Hubbard et al.'s sample-split parameter `ψ̃_n = (1/V) Σ_v Ψ(d_nv; P_0)`. Steps: (1) conditional
on `T_v`, `d_nv` is a known map, so Theorem 2 gives fold v's influence curve; (2) each fold's
estimator is a TMLE on its validation rows `V_v` with nuisances from `T_v` and its own node
fluctuations fitted on `V_v`; (3) Hubbard et al. Theorem 1 averages them. Variance
`V^-2 Σ_v n_v^-2 Σ_{i∈V_v} D_i²`, each fold's curve centred at its own estimate.

**What is new (m7).** Montoya et al. (2023) Step 2(c) is a point-treatment construction, and
JASA Theorem 3 covers the pooled update. The asymptotic linearity of a longitudinal TMLE fluctuated
on validation rows conditional on `T_v` is this plan's derivation: conditional on `T_v` the
validation rows are iid, the map and the initial nuisances are fixed, so Theorem 3's argument
applies to fold v's sample with `n_v` in place of `n`. It is recorded as such in
`natural-extension-verdicts.md`. The (e1) fit shares only the estimate form and the variance form
with the shipped learned-rule value; the shipped learned rule fits one pooled ε
(`point-treatment-tmle.md:782`), and (e1) fits one ε per fold and node. The shipped cross-fitted
recursion (`sequential.py:49-63`) fits this structure, because each fold's held-out block is
self-contained under its own map.

Why fold-specific targeting and not the pooled one: Hubbard et al. Theorem 1 asks that each
split-specific estimator be asymptotically linear conditional on its training sample. A per-fold
TMLE meets that directly. A pooled fluctuation across folds with different maps solves only the
sum of the fold scores, which needs the JCI Appendix B argument carried to longitudinal fits
(X11(b)'s unread part).

Conditions: every condition of Theorem 3 inside each fold, the fold curves converging to a
split-indexed limit, and a tuner that reads only `(A_t, H_t)` on `T_v` (R-e3). R-a1 runs on every
fold map over **every** row, because fold v's training rows also take `d_nv` in their pseudo-outcomes
(m7). The result records the fold maps and labels the estimand `ey_regimen[<label>, fold average]`.

**Relation to (e2).** For a finite-dimensional tuner, `ψ̃_n − Ψ_0 = (1/V) Σ_v ∂Φ'(θ_nv − θ_0) +
o_P(n^-1/2)`, and with equal folds `(1/V) Σ_v P_{T_v} IF = P_n IF` exactly, since each unit sits in
V − 1 training sets. So the (e1) estimate minus the population target is `P_n D_Ψ + o_P(n^-1/2)`:
the two point estimates agree to first order, and only the target and the variance differ. Scored
on the population truth, the (e1) interval therefore has the SE ratio `SD(D_Φ)/SD(D_Ψ)`, the same
quantity the (e2) term-dropped control reads (5.3).

### 2.5 Part (e2): the population target for finite-dimensional tuners

The tuning parameter is a finite vector `θ`: either `θ_t`, a declared quantile of the natural dose
among the units at risk at node t (`DoseQuantile(q)`), or `β_t`, the level-q linear quantile
regression of `A_t` on a declared design `H̃_t` among the units at risk (`SupportBoundary(
LinearQuantileRegression(features), q)`, boundary `c_t(h) = β_t' h̃`). Target `Ψ(P) = Φ(P, θ(P))`,
with `Φ(P, θ)` the LMTP mean under the map `d_θ`.

**Steps.** (1) Theorem 2 for `Φ(·, θ)` at each fixed θ. (2) The tuner is a Z-estimator:
- dose quantile: `IF_t = −(1{A_t ≤ θ_t} − q) 1{at risk} / (π_t f_t(θ_t))`, `π_t` the at-risk share,
  `f_t` the at-risk marginal density;
- linear quantile regression (M4): `IF_t = J_t^{-1} H̃_t (q − 1{A_t ≤ β_t' H̃_t}) 1{at risk} / π_t`,
  `J_t = E[f_t(β_t' H̃_t | H_t) H̃_t H̃_t' | at risk]`. The quantile regression need not be correctly
  specified: `β_t(P)` is the pseudo-true minimizer of the check loss, the target is
  `Φ(P, β(P))`, and the curve holds whenever `f_t(· | h)` is continuous and positive at the boundary
  and `J_t` is nonsingular (Koenker 2005, Section 4.2, the standard asymptotics of the check-loss
  Z-estimator; added to `docs/references.md` at step A2 after a first-hand read, or the claim is
  cited to the Z-estimator steps of the Eligibility table alone).
(3) The chain rule: `D_Ψ = D_Φ(θ_0) + Σ_t ∂_tΦ(θ_0)' IF_t`. Each step is in the Eligibility
table. No source read records the composition as open; page 850 restricts the paper's own theory
and is the reason the composition needs this record.

**Derivative.** For a capped `Shift` or `Scale` with boundary `c_t(h)` and `e_t(h) = c_t(h) − δ`
(`Shift`) or `c_t(h)/c` (`Scale`), the last dose the cap lets move, and `W_{1:t-1}` the cumulative
ratio:
`∂Φ/∂θ_t = E[W_{1:t-1} g_t(e_t(H_t) | H_t) |e_t'| {m_t(c_t(H_t), H_t) − m_t(e_t(H_t), H_t)} ∂c_t/∂θ_t]`,
with `∂c_t/∂θ_t = 1` for a dose quantile and `H̃_t` for a quantile regression, and `|e_t'| = 1`
(`Shift`) or `1/c` (`Scale`). The reviewer checked the dose-quantile form numerically
(analytic −0.00637 against a finite difference −0.00637). The estimator avoids a density value,
so it runs on both routes:
`∂Φ_n/∂θ_t = P_n[W_{1:t-1} |e_t'| K_h(A_t − e_t(H_t)) {m*_t(c_t(H_t), H_t) − m*_t(e_t(H_t), H_t)} ∂c_t/∂θ_t]`
(the `|e_t'|` factor is in the estimator, m1), normal kernel, Silverman bandwidth on the at-risk
`A_t − e_t(H_t)`. `f_t(θ_t)` and `J_t` use the same kernel (Powell's estimator for `J_t`). Only
consistency is needed. The rate is `n^(-2/5)` at Silverman's bandwidth, so T-e5 reads the slope over
four sizes (m1).

**The point estimate and the cross-fitted step (M3).** The point estimate needs no new targeting:
`Φ*_n(θ_n) − Ψ_0 = P_n D_Φ(θ_n) + [Φ_0(θ_n) − Φ_0(θ_0)] + R`, and the middle term is
`∂Φ'(θ_n − θ_0) + o_P(n^-1/2) = P_n ∂Φ' IF + o_P(n^-1/2)`. Rev 1 said `D_Φ(θ)` is continuous in θ;
it is not pointwise, because the ratio carries `1{a ≤ c}` and `1{a > e}`. It is L2(P_0)-continuous.
Rev 1 also used the full-sample `θ_n` inside the training-fold nuisances, which breaks the
conditional-independence step of `sequential.py:58-63`.

Rev 2 adopts the reviewer's construction (i): **fold k's untargeted recursion and its ratio use
`θ^{(−k)}`, the tuner fitted on fold k's training rows; the targeting step and the plug-in use the
full-sample `θ_n`.** The argument, corrected from the review's sketch:
- `θ^{(−k)} − θ_n = O_P(n^-1/2)`, not `O_P(1/n)` as the review wrote: each is a Z-estimator on an
  overlapping sample, and their difference is `(P_{T_k} − P_n) IF + o_P(n^-1/2)`.
- Given `T_k`, fold k's nuisances `(m^{(k)}, r^{(k)})` are fixed functions, so the shipped
  conditional-independence step holds as is.
- `m_0(·; θ) − m_0(·; θ')` is `O(‖θ − θ'‖)` in L2(P_0) when `g_t` is bounded near the boundary:
  changing θ moves the map on a band of width `O(‖θ − θ'‖)`, and the regression integrates over the
  band. The same holds for the ratio. So the nuisance error against the θ_n-truth splits into the
  learner's error and an `O_P(n^-1/2)` shift. The shift enters Theorem 3's remainder only multiplied
  by the other nuisance's error, so it is o_P(n^-1/2) whenever both nuisances are consistent. When
  only one is consistent, the fit is consistent but not root-n, as in the shipped theory.
- At the targeting step, `{D(m^{(k)}, r^{(k)}, θ) : θ}` is a class indexed by a finite vector, with
  fixed nuisance functions given `T_k`, of indicators of half-lines in `A_t − c_t(H_t)` times bounded
  functions. It is VC-type, so asymptotic equicontinuity and the L2-continuity above give
  `G_{n,k}(D(θ_n) − D(θ_0)) = o_P(1)`.

Option (ii), a maximal inequality over the training fits indexed by θ, needs a rate condition
(`r_n √(log n) → 0`) that (i) does not. So (i) is the better theoretical option. Witness T-e7 checks
that fold k's recursion never reads a held-out dose.

The full-refit bootstrap of an (e2) fit re-resolves θ in each replicate (m6); T-e8 and M-e8 check it.

**Why both targets.** The population parameter is the better estimand when it is regular, because it
does not depend on the split. It is regular for a finite-dimensional tuner, so (e2) ships there. A
non-parametric boundary has no regular population target in any source used (R-e2), and (e1) is the
only target with published support for it. The declaration is required in both cases, because the
two targets are different parameters. Rev 1 said they differ by "the order of the standard error".
That holds only where `SD(∂Φ' IF)` is a material share of `SD(D_Φ)`. On the rev 1 pricing law it is
under 2% (review M5), so the claim is struck. Section 5.3 puts the (e1) and (e2) cells on a law
where the share is large and the controls are powered.

### 2.6 Part (d): two interpretations

Add `Interpretation(label, assumptions, references)` to `targets/base.py` beside `Identification`
(198) and the field `Identification.interpretations: tuple[Interpretation, ...] = ()`, both
documented under `Parameters` (n2). The MTP records hold two:

| label | exchangeability | source |
| --- | --- | --- |
| "modified treatment policy effect" | strong sequential randomization: every common cause of the dose at t, the outcome, and the later covariates and doses is measured (the erratum's strong exchangeability) | JASA Theorem 1 (ii), Assumption 3 (p. 849); Williams and Díaz (2025) |
| "stochastic intervention (LMTP-SI)" | standard sequential randomization: every common cause of the dose at t and the next covariates is measured | JASA Theorem 1 (i), Assumption 2 (p. 849) |

The shared `assumptions` hold what both readings need: consistency, positivity in its support form
(JASA Assumption 1; unchanged by the erratum), no interference, a bounded ratio, a known map (or a
declared tuner and target, (e)). `IdentifiedEffect.summary()` prints both readings. At τ = 1 the
point record says the two exchangeability assumptions coincide. X31's vector-node text is rewritten
the same way (section 7).

**The reference entry.** `docs/references.md:1520-1524` says the erratum "corrects identification
and positivity assumptions". The erratum changes only the exchangeability assumption; positivity and
consistency are unchanged. Step G rewrites the sentence to: "The erratum corrects one identification
assumption: exchangeability becomes strong exchangeability, which also needs every common cause of
the exposure and the future covariates and exposures measured. Consistency and positivity are
unchanged. It does not change the targeting construction." The entry records that the copy read was
PMC13155344.

---

## 3. Code

### 3.1 Files and interfaces

| file (bb7a0ce anchor) | change |
| --- | --- |
| `src/cleverly/interventions/policy.py` | new `Support(lower, upper)` (frozen dataclass, floats or callables of the policy frame, like `Piece` bounds at 311-372); new tuners `DoseQuantile(q)` and `SupportBoundary(learner, q)`, and `LinearQuantileRegression(features)` as the declared finite-dimensional boundary learner; `Shift`/`Scale` `cap` accepts a tuner (181-305); `Piece(lower, upper, to_atom=value)` for an interval sent to an atom (m3; `__post_init__` at 355-366 accepts `to_atom` without `inverse`/`derivative`, and refuses `to_atom` with `map`). Each branch kind gains `lowered(frame) -> LoweredMap` (smooth pieces, collapse intervals, atom map). `check_continuous_policy` (1102-1162) gains `support=` and `atoms=`: `_check_support` (beside `_check_partition` 1165), the atom-image check (R-b3) for every branch kind, the `to_atom` branch of `_check_monotone` (1180-1255) and `_check_ties` (1258-1288), which now names `to_atom` in R-b1. `PolicySet.evaluate` (1553-1629) and `_continuous_components` (1906-1949) evaluate the mixed ratio from `lowered` at a node with atoms and keep the closed forms at a node without; `PolicySupport` (2051-2169) gains `outside_declared_support: int \| None` and `atom_mass: dict[float, float] \| None` |
| `src/cleverly/learners/density_ratio.py` | `classifier_ratio` (49-137) gains `atoms=` (indicator columns in the stacked design, 103-121). No change to the fold or weight logic: (c) is tests |
| `src/cleverly/learners/density.py` | `MixedDensity(atom_probabilities, continuous: ConditionalDensity \| None)` with `density_at` (μ-density) and `mass_between(lower, upper)`; `continuous=None` for an all-atom node |
| `src/cleverly/longitudinal/data.py` | `continuous_treatment=` (290, 338, 385-392) accepts a mapping `{name: Support \| None}`; `dose_atoms=`; the R-b4 tie check; `history_design` and `policy_frame` add atom indicators for later nodes, computed from the **assigned** dose in counterfactual frames (M-b4) |
| `src/cleverly/longitudinal/regimen.py` | `_resolve_mtp_node` (1071-1106) passes support and atoms to `check_continuous_policy` (1091) and resolves tuners on the at-risk doses (in sample, `θ_n`); cross-fitted (e2) plans also resolve `θ^{(−k)}` per fold; (e1) plans resolve one map per outer fold (`Plan.fold_maps`), and R-a1 runs each fold map over every row |
| `src/cleverly/longitudinal/sequential.py` | a new `preflight_declared_support(data, plans)` beside `preflight_mechanism_support` (754), before any learner; `_continuous_node_ratios` (1313-1386) reads the mixed ratio on both routes; the fold-specific recursion for (e1) reuses the cross-fitted stitching with one fluctuation per fold and node; the (e2) training recursion reads `θ^{(−k)}` |
| `src/cleverly/longitudinal/estimator.py` | `fit(..., dose_atoms=)`; (e1)/(e2) variance assembly (kernel `∂Φ_n`, `f_t`, `J_t`); R-f1 in `_refuse_undeclared_policy_scale` beside `_refuse_unbounded_cross_fitted_scale` (3850-3870), called at 3328, raising `LongitudinalError` |
| `src/cleverly/longitudinal/sdr.py` | the same support, atom and tuned-map paths; the (e2) term added to the SDR curve |
| `src/cleverly/estimators/tmle.py`, `_nuisance.py` | point `TMLE.fit(..., treatment_kind="continuous", treatment_support=, dose_atoms=)` (m2); (e1) on the fold-evaluated route (`cv_evaluation=True`, `targeting_scheme="fold"`); (e2) curve term; R-f1 beside `refuse(...)` at 2094 |
| `src/cleverly/targets/base.py:198-220`, `targets/builtin.py:222-246`, `study.py:2653-2682`, `study.py:2905-2925` | part (d) (2.6) |
| `src/cleverly/study.py`, `methods.py` | spine: the sequence design `continuous_treatment` (`study.py:703, 754`) takes the mapping form; the point design's boolean `continuous_treatment` (`study.py:948, 989`) gains `treatment_support` and `dose_atoms` fields (m2). `ModelSpec` carries nothing new (the target sits on the policy). Rebased on X31's `ModelSpec.ratio` (X31 branch `methods.py:166`) |
| `src/cleverly/validation/longitudinal.py:567-640` | stagewise rows report the declared-support count and the atom mass per node; `LONGITUDINAL_CLASSIFIER_RATIO` (70) text adds "declared support checked" |
| `tests/studies/evidence/property_verdicts.py:882-889` | `SE_CONTROL_SIDES` gains `term_dropped_control: "below"` and `population_truth_control: "below"`, read by `se_ratio_leaves_band` (5.3) |

### 3.2 The pre-fit order

1. data validation: supports and atoms parse; observed doses inside the declared support (R-a2);
   the tie check (R-b4); declared atoms recorded in every training fold (R-b2);
2. plan resolution: tuners resolved (in sample, per fold for (e1), per training fold for
   cross-fitted (e2)); `check_continuous_policy` with support and atoms on every resolved map (R-b1,
   R-b3, R-a1 over every row);
3. `preflight_declared_support`, `preflight_mechanism_support`;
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
Tests of (e2) use a **continuous** law (law Q of 5.3 at τ = 2) with quadrature truths, because a
quantile of a discrete law is a step function of the cell masses and has no derivative (M2).
`EXACT = 1e-10`, `CAUGHT = 1e-4` as in X12 and X31.

**The X12 grid oracles and R-b4.** The X12 grid laws put every dose of a continuous node on four
points, so each point holds one eighth or more of the rows, and R-b4 refuses them. That is correct:
the binned ratio is exact there only because the bins and the maps meet the grid exactness condition.
The tests that fit those laws through `LTMLE.fit`, `SDR.fit` or `TMLE.fit` declare the grid as
`dose_atoms`, which makes the node all-atom and its ratio the discrete formula. The oracle is
unchanged. The binned-path exactness checks move to direct calls of the density and ratio layer,
below the pre-fit check (T-b7). The affected files are `test_influence_gateaux_longitudinal_mtp.py`,
`test_longitudinal_mtp_targeting.py`, `test_longitudinal_mtp_compositions.py`,
`test_longitudinal_mtp_design.py`, `test_policy_point_exact.py` and `test_sdr_exact_laws.py`. No
registered study draws doses on a grid, so T-r1 is unaffected.

### 4.1 Witnesses

| id | witness | nonzero requirement asserted |
| --- | --- | --- |
| T-a1 | R-a1 pinned: a regimen whose cap exceeds `u(h)` on some rows, a learner that raises if fitted; message and count exact | the count is > 0 and differs from the count of the observed range check (`_warn_outside_support`, 2010) |
| T-a2 | R-a2 pinned | |
| T-a3 | `h`-dependent support: a policy inside `u(h)` on every row passes; one inside `max_h u(h)` but outside `u(h)` on some rows is refused | the two policies differ only through `h` (M-a1) |
| T-a4 | the support report: `outside_declared_support == 0` after a passing check on both routes; `unsupported` read from the density on the density route and `None` on the classifier route | |
| T-a5 | a non-binding declaration never changes an estimate: bit-identical with and without | |
| T-b1 | mixed law, density and classifier routes, LTMLE, SDR and point TMLE, with a `ModifiedPolicy` (`to_atom` piece), a capped `Shift` that holds the atom, and a `Randomizer` of the two: estimate and curve equal the exact functional and Gateaux derivative | the atom's ratio exceeds 2 on some cell; the preimage interval holds ≥ 20% of mass; θ differs from θ with the interval left in place by > 0.01 |
| T-b2 | R-b1 pinned on a law with no observed row at the atom, both routes, for a `to_atom` piece with no declared atom and a `Scale(0, ...)`-like collapse | |
| T-b3 | R-b2 pinned (no row at the atom; none in one training fold) | |
| T-b4 | the outcome and history designs hold `1{A_t = a_k}` of the **assigned** dose in counterfactual frames: a law where `m(a_k, h)` differs from `lim_{a→a_k} m(a, h)` by > 0.05 | M-b3 (column dropped) and M-b4 (column reads the observed dose) each fail T-b1 by > `CAUGHT` |
| T-b5 (B1) | R-b3 pinned: `Shift(0.5)` and `Scale(0.9)` on the mixed law, which move the atom to a value with no mass, are refused before any learner, with the exact text; `Scale(0.9)` with an atom at 0 and a capped `Shift` that holds the atom pass | a mutation M-b5 (atom-image check removed) lets the `Shift(0.5)` fit run, and its estimate misses the oracle of the same law with the atom image declared by > `CAUGHT` |
| T-b6 (B1) | the lowered form equals each closed form (`_shift_ratio`, `_ScaleBranch.ratio`, the `ModifiedPolicy` ratio) at a node with no atom, to 1e-12 on 10^4 random rows | |
| T-b7 | the X12 grid-exactness checks, now on the density and ratio layer directly | |
| T-b8 (M1) | R-b4 pinned on a continuous law with a 10% undeclared atom; a dose rounded to 0.01 on a range of 6 passes | M-b6 (tie check skipped) lets the fit run, and its estimate misses the declared-atom oracle by > `CAUGHT` |
| T-c1 | fold locality of the classifier: an instrumented `fit_learner` records the training units of each outer fold; every predicted row's unit has neither copy in its model's training rows, at 3 and 5 folds, with and without clusters | M-c1 (folds over stacked rows) fails it |
| T-c2 | inner folds grouped by unit: the `groups=` passed to `fit_learner` (`density_ratio.py:111`) equals the unit or cluster code of each stacked row | M-c2 drops the `groups=` argument of the `fit_learner` call at line 111 (n1: `groups=None` at the function level still groups by unit at line 102, so it would be a no-op) |
| T-c3 | unequal copy weights: integer observation weights equal the fit on expanded rows, and a randomizer with (0.25, 0.75) and a saturated classifier gives the exact ratio | M-c3 (label-1 blocks weighted 1 each) and M-c4 (observation weight dropped from the label-1 block) move the ratio by > `CAUGHT` |
| T-c4 | normalization: on the exact law and a support-preserving policy, `Σ_a g(a\|h) r(a, h) = 1` for every `h` on both routes; `mean_ratio` per fold reported | M-c5 (label-1 block total weight 2) fails it; on a support-violating policy the identity reads `P(d(A,H) ∈ supp) < 1` by > 0.05 |
| T-d1 | `Identification.interpretations` for every MTP record: two entries with distinct labels and exchangeability assumptions, point and longitudinal, citing Theorem 1 (i)/(ii) and the erratum | the joined "One number, two readings" sentence is gone |
| T-e1 | (e1) on the exact law with fold maps fixed: every fold estimate and curve equals its exact functional and Gateaux derivative; the estimate is their 1/V average | some pair of folds has caps > 0.05 apart (M-e1, fold 1's map everywhere) |
| T-e2 | (e1) fold locality: each fold's map uses `T_v` only (instrumented tuner) | M-e2 (full-sample tuner) |
| T-e3 | (e1) each fold's fluctuation solves its own validation score to 1e-10 | M-e3 (pooled ε) leaves a per-fold score > 1e-4 |
| T-e4 (M2) | (e2) on law Q, τ = 2, for `DoseQuantile(0.5)` and `LinearQuantileRegression` boundaries: (i) the pathwise derivative identity, `d/dε Ψ(P_ε)` by quadrature and a central difference along an exponential tilt of each `A_t` law (bounded score `s(a, h) = tanh(a) − E[tanh(A) \| h]`) and of the `L_2` law, equals `E[D_Ψ s]` by quadrature to 1e-6; (ii) on a sample, the reported curve equals the TMLE curve plus `Σ_t ∂_tΦ_n' IF_t` computed longhand | law Q has `SD(∂Φ' IF) = 0.76 SD(D_Φ)` (quantile) and `0.32 SD(D_Φ)` (regression) (`lawQ.log`), above the 0.1 floor; M-e4 (term dropped) moves the identity by > `CAUGHT` |
| T-e5 | the kernel `∂Φ_n` is consistent: at n = 2k, 8k, 32k, 128k, averaged over 8 seeds, the log error against quadrature falls with slope within [−0.6, −0.25] (Silverman's bandwidth gives −0.4, m1) | M-e5 (fixed bandwidth 1.0) gives a slope above −0.1 |
| T-e6 | R-e1 to R-e4 pinned, including R-e2 for a non-parametric boundary learner and its absence for `LinearQuantileRegression` | |
| T-e7 (M3) | cross-fitted (e2): fold k's untargeted recursion and ratio read only `θ^{(−k)}` and training doses (instrumented tuner and learner); the targeting step reads `θ_n` | M-e7 (training recursion at `θ_n`) fails it |
| T-e8 (m6) | the full-refit bootstrap of an (e2) fit re-resolves θ in each replicate | M-e8 (θ frozen at `θ_n`) fails it |
| T-f1 | R-f1 pinned for `LTMLE`, `SDR` and point `TMLE`, with the error class of each sibling; with declared bounds, an outcome outside them raises from `OutcomeScaler.from_outcome` (`utils/bounds.py:218-225`) | M-f1 (clip instead of raise) fails it |
| T-r1 | replay: `python -m tests.canonical.replay_committed replay` on `longitudinal-mtp`, `policy-point-mtp`, `longitudinal-sdr`, `shift-policies` and `vector-mtp` (when merged): max abs diff 0.0 locally, rtol 1e-12 in CI | the default paths are unchanged (5.5) |

### 4.2 Mutation controls (monkeypatch, serial, after a hash-verified backup of `src/cleverly/interventions/`, `learners/` and `longitudinal/`)

| id | mutation | witness that must fail |
| --- | --- | --- |
| M-a1 | support bound evaluated at the first row's frame | T-a3 |
| M-a2 | support check reads observed doses instead of assigned doses | T-a1 |
| M-b1 | atom mass term dropped (the preimage integral) | T-b1 |
| M-b2 | atom ratio divides by the continuous density instead of `p_k(h)` | T-b1 |
| M-b3 | atom indicator dropped from the designs | T-b4 |
| M-b4 | atom indicator computed from the observed dose in counterfactual frames | T-b4 |
| M-b5 | atom-image check removed | T-b5 |
| M-b6 | tie check skipped | T-b8 |
| M-c1 to M-c5 | as in T-c1 to T-c4 | T-c1 to T-c4 |
| M-e1 to M-e5, M-e7, M-e8 | as in T-e1 to T-e8 | T-e1 to T-e8 |
| M-f1 | clip instead of raise | T-f1 |

Each mutation's measured deviation is recorded in `X40-progress.md`, as X31 did.

### 4.3 Refusal and composition tests

One pre-fit test per row of 1.2 and 3.2, each with a learner that raises if fitted, exact text.
Compositions (one test each): weights, clusters, `n_folds > 1`, survival and competing risks,
`msm=` (a fold-average cell is refused in `msm=` because the working model would project
split-dependent targets; supports and atoms pass through), the full-refit bootstrap (an (e1) fit
refuses it, as the learned rule does; (a), (b), (e2) replay), truncation replay, `CausalStudy`
spine (sequence and point designs), `dumps`/`loads`, `subset`.

---

## 5. Studies

### 5.0 Design probes (M7, M5, M6, M8): commands and outputs

Each probe runs under 5 minutes on 4 cores and under 4 GB. Scripts and logs are in
`/home/claude/cleverly-beta-plans/reviews/x40/rev2/`. Commands, from that directory:
`/home/claude/cleverly-tmle/.venv/bin/python -I <script> > <log>`.

| probe | output (verbatim, abridged to the asserted lines) | plan assertion it checks |
| --- | --- | --- |
| `lawB2.py` (law B and B', 10^6 draws, 3 s) | `P2 binding share P(A >= u-1): node1 0.245, node2 0.255`; `P4 node1 ... overlap [1.5, 4): 0.579`; `node2 ... 0.571`; `outcome probability exact bounds [0.060, 0.899]`; `p(h) exact range [0.130, 0.378]`; `P5 max(3, 0.65 a): continuous mass in the preimage [0, 4.62): 0.270`; `atom ratio ... mean 2.17, share of rows with r > 2: 0.508, max 6.43` | P2 share ≥ 0.20; P4 overlap ≥ 0.30; outcome probabilities in [0.05, 0.95] exactly (W1 truncated); p(h) in [0.1, 0.4] exactly; P5 preimage ≥ 0.20 |
| `lawP2.py` (law P, τ = 5, 10^6 draws) | `up 1.12, down 0.85, SD 1.5`; per node t = 1..5: up binding 0.195, 0.202, 0.203, 0.203, 0.204; down binding 0.176, 0.187, 0.188, 0.189, 0.188 | each binding share ≥ 0.15 at every node |
| `lawP_wrong.py` (law P, 4·10^5 draws for the fits, 2·10^6 for the truth, 17 s) | `tau=3: truth 0.6298; wrong-GLM plug-in limit 0.7259; bias +0.0961; SD(D) 0.940; SE at n=2000 0.0210; \|bias\|/SE 4.6; cumulative ratio max 19.9, mean 1.004`; `tau=5: truth 0.5980; ... bias +0.1281; SD(D) 1.456; SE ... 0.0326; \|bias\|/SE 3.9; cumulative ratio max 84.4, mean 1.005` | the wrong outcome GLM is materially wrong on law P, so the double-robustness positive and the τ = 3, 5 unit-ratio controls are informative (M8.6) |
| `lawQ.py` (law Q, τ = 2, 10^5 draws, quadrature inner integral, 2.5 min) | `[dose_quantile] ... SD(D_Phi) 0.3251; SD(term) 0.2457; corr(rest, term) 0.750; SD(D_Psi) 0.5312; control SE ratio ... = 0.612`; `[quantile_regression] ... SD(D_Phi) 0.3658; SD(term) 0.1182; corr(rest, term) 0.534; SD(D_Psi) 0.4396; control SE ratio ... = 0.832`; derived control power 1.000 at R = 2,000, 4,000 and 8,000 for both | the (e2) term-dropped and (e1) population-truth controls are powered (M5) |
| `pilot_rev2.py` (the reviewer's pass-probability model, `pass_prob_lib.py`, c = 1.0692) | S1, 7 arms, pilot 3,000/arm: `tau_UB80 0.0119 -> R=6000` (m = 1.000), `R=6400` (1.005), `R=8000` (1.010); S2, 16 arms, pilot 2,000/arm: `tau_UB80 0.0106 -> R=6000` (1.000), `R=6800` (1.005), `R=8400` (1.010); S1 at 1,000/arm: `R=None` | the pilot sizes and the R range of 5.2 and 5.3 (M6) |

The law-B probe is Monte Carlo for shares and exact for the bounds. Each share sits at least 0.04
above its floor; the MC SE of a share at 10^6 draws is below 0.0005. The design test recomputes
every share by quadrature before declaration.

### 5.1 What X12 and X4 already cover

| acceptance bullet | covered today | gap X40 fills |
| --- | --- | --- |
| means and contrasts, analytic continuous laws | `longitudinal-mtp` (τ = 2, W binary, truncated normal on [0, 6], quadrature truth), `policy-point-mtp`, `longitudinal-sdr` `sdr_mtp` | a continuous baseline W; τ = 3 and 5 |
| nonbinding and binding boundaries | `Shift(0.5, cap=5.5)` and `Scale(1.25, cap=5.5)` hold the rows above 5 (a few percent) | a declared support that binds on ≥ 20% of rows (S1 P2: 0.245, 0.255), an `h`-dependent boundary, a lower boundary binding on ≥ 15% (S2 down: ≥ 0.176), a nonbinding support-preserving map |
| identity policies | natural course `Shift(0, None)` | identity as a declared `ModifiedPolicy`, bit-equal (fast tier) |
| non-unit Jacobians | `Scale` (constant 1/c), `halve below 3` (1/2) | a nonlinear map with a non-constant Jacobian (S1 P3) |
| several inverse branches | none: every shipped study map has disjoint images | a two-branch map whose images overlap on ≥ 0.57 of the assigned mass (S1 P4) |
| ratio normalization | `mean_ratio` reported, not studied | fast tier T-c4; the study records `mean_ratio` per cell |
| wrong-ratio controls | `inverse_necessity` in both MTP studies | Jacobian dropped, branch dropped, atom mass dropped, ratio set to 1 at τ = 2 (S1) and at τ = 3, 5 on the pricing law (S2) |
| learned ratio | none: every MTP cell uses an oracle binned density or the oracle log-odds; the docs say the cells "test the targeting with a nearly exact ratio and not the default density" (`longitudinal-tmle.md:417-420`, a paraphrase in rev 1) | a declared learned density at the oracle bin count and a learned classifier, scored on truth; the default density as a `reporting` row |
| oracle-ratio parity | `longitudinal-mtp` and `sdr_mtp`, τ = 2, gate 1e-6 at one fold | the same at τ = 2, 3, 5 on the pricing law |
| price feedback | `L2` depends on `A1` and affects `A2` and `Y` | engagement driven by the previous price, and price set on engagement, at every node |
| several follow-up lengths | τ = 2 only | τ = 2, 3, 5 |

### 5.2 Study S1 `mtp-boundaries` (Python pilot and property phase cloud-runnable; primary and R local)

**Law B.** τ = 2. `W1 ~ N(0, 1)` truncated to [−2.5, 2.5], `W2 ~ Bernoulli(0.5)`. Support of `A_t`
given the history: `[0, u(W2)]`, `u = 6 + 2 W2`. Doses are truncated normals with **SD 1.2** (an SD,
not a variance, M7). `A1 | W ~ N(u − 1.6 + 0.4 W1, 1.2²)` truncated to `[0, u]`.
`L2 | W, A1 ~ Bernoulli(expit(−0.8 + 0.3 A1 − 0.5 W1))`.
`A2 | ... ~ N(u − 1.9 + 0.3 (A1 − u + 1.6) + 0.6 L2 − 0.3 W1, 1.2²)` truncated to `[0, u]`.
`Y ~ Bernoulli(expit(−2 + 0.2 A1 + 0.4 A2 − 0.03 A2² + 0.5 L2 + 0.3 W1))`; every outcome
probability lies in [0.060, 0.899] exactly (W1 is bounded).
**Law B'** adds a natural atom at node 2: `A2 = 3` (a list price) with probability
`p(h) = expit(−1.4 + 0.4 L2 + 0.2 W1) ∈ [0.130, 0.378]`, otherwise the truncated normal of law B.

**Plans.** P0 natural; P1 nonbinding `Scale(0.9, cap=None)` at both nodes (maps `[0, u]` into
itself); P2 binding `h`-dependent `ModifiedPolicy` "+1 capped at u(h)" (pieces `[0, u−1)` shifted,
`[u−1, u]` held), binding share 0.245 and 0.255 (assert ≥ 0.20); P3 nonlinear Jacobian
`a ↦ u (a/u)^0.8`; P4 two branches `a + 1` on `[0, 3)` and `a − 1.5` on `[3, u]` (assigned mass in
the overlap `[1.5, 4)` 0.579 and 0.571, assert ≥ 0.30); P5 on law B', node 2 `max(3, 0.65 a)`
declared as `Piece(0, 3/0.65, to_atom=3)` and `Piece(3/0.65, u, map=0.65 a)`, with the atom 3
declared. The atom 3 maps to itself (condition 1 of 2.3 holds); the continuous preimage holds 0.270
of all rows (assert ≥ 0.20), and the atom ratio has mean 2.17 and exceeds 2 on 0.508 of rows.
Truth: composite Gauss-Legendre quadrature split at every break (X12 `continuous_truth` pattern),
order doubled to 1e-10, with the atom term a finite sum. Each plan's truth differs from P0 by > 0.01
and from every other plan by > 0.005 (asserted in the design test).

**Primary** (R = 1,000, n = 2,000, seeds new and checked against the register): LTMLE and SDR at
one fold, density route with the oracle binned density (`oracle_bins(n) = ceil(320 (n/2000)^(2/3))`,
index design) for P0-P4, the oracle mixed density for P5. Paired with R `lmtp` 1.5.4, source commit
f04a2b47, rocker/r-ver 4.5.2, through `lmtp_mtp_adapter.R` and `lmtp_sdr_adapter.R` with the same
ratio array and shifted columns on both sides (X12 6.8). Gate: `SMOKE_GATE = 1e-6` on estimates and
SEs in a 3-replicate smoke before declaration. These rows are comparator evidence and are labelled
so. Five-fold rows read margins under `reporting` (lmtp 1.5.4 fits the training-fold fluctuation).

**Property cells** (`FAILURE_BOUND = 0.01` in the module):

| cell | arm | failure it targets |
| --- | --- | --- |
| `interval_calibration/{p1,p2,p3,p4,p5}__correctly_specified` (LTMLE) | positive | calibration of each new construction |
| `interval_calibration/{p4,p5}__sdr` | positive | the SDR transform under branches and atoms |
| each with `__noise_control` and `__shrunken_se_control` (derived, `calibration_controls`) | controls | that the calibration rule can fail |
| `jacobian_necessity/p3__{declared, jacobian_dropped_control}` | pair, outcome GLM wrong (no `A²`, no `L2`) | a ratio without `\|b'\|` |
| `branch_necessity/p4__{declared, one_branch_control}` | pair, same outcome | Equation (3) summed over one branch |
| `atom_necessity/p5__{declared, mass_dropped_control}` | pair, same outcome | the atom without its preimage mass (ratio 1 at the atom instead of mean 2.17) |
| `ratio_necessity/p2__{declared, unit_ratio_control}` | pair, same outcome | a ratio of one |

**Sizing (M6).**
1. **Calibration pilot** before declaration: 3,000 draws per calibration arm, seeds in the
   `diagnostic` stream, disjoint from the study. It estimates each arm's SE ratio and bias. Rule,
   written in the record before the pilot: R is the smallest multiple of 400 with family-wise pass
   probability ≥ 0.95 and per-cell ≥ 0.90 under the arm-pooled rule with the shared pilot-mean term
   (`pilot_rev2.py`'s model, c = 1.0692, τ at its 80% upper bound from the χ² of the arm means).
   Expected R: 6,000 at a pilot mean of 1.000, 6,400 at 1.005, 8,000 at 1.010. The pilot size
   minimizes pilot plus run cost: at 2,000 per arm R reaches 8,400-12,400, and at 4,000 the pilot
   costs more than it saves (5,200-6,800).
2. **If the pilot mean is off 1 by 0.015 or more, or no R ≤ 40,000 meets the rule**, the
   calibration is a defect suspect: diagnose it before declaration. A defect is fixed. A diagnosed
   finite-sample SE bias at n = 2,000 moves the cell to n = 4,000, re-piloted, and if that is still
   infeasible the cell is declared `reporting` with an owner and the pilot published. No R is
   bought to pass a biased cell, and no margin moves.
3. The design test writes the family-wise rule with the shared-e term, not with independent cells.
4. **Necessity pairs**: R = 1,000 per arm. Each control's exact-law standardized bias at n = 2,000
   is computed before declaration (≥ 8 draws at n = 8,000 on the pilot stream, MC SE recorded). Each
   must give power ≥ 0.90 for `bias_discriminated` and a displacement ≥ 0.10 (the
   `necessity_verdicts` rule, `property_verdicts.py:980-1052`). A pair that cannot reach it is
   redesigned before declaration.

**Budget (estimates; the smoke replaces them).** Fit ≈ 2 s at τ = 2 (oracle index design, one
fold). Pilot: 7 × 3,000 × 2 s ≈ 11.7 CPU-h. Calibration: 7 × R × 2 s ≈ 23.3 CPU-h at R = 6,000,
24.9 at 6,400, 31.1 at 8,000. Pairs: 4 × 2 × 1,000 × 2 s ≈ 4.4 CPU-h. Primary: 1,000 × 3 s ≈ 0.8
CPU-h. **Python ≈ 42 CPU-h (40 to 48).** R: 1,000 × ~12 s ≈ 3.5 CPU-h. Memory: oracle index design
~0.8 GB per node at n = 2,000, memory-capped pool (`tests.parallel.memory_capped_workers`, cap
evaluated before each heavy pool).

### 5.3 Study S2 `mtp-pricing` (Python pilots and property phase cloud-runnable; primary and R local)

S2 has two laws: the pricing law P for the application cells, and the tuning law Q for the (e1) and
(e2) cells. Law P shows a cap tuned on prices barely moves the estimand (the reviewer measured
`SD(∂Φ IF) ≤ 0.02` against `SD(D_Φ) ≥ 0.48`), so the (e1)/(e2) cells there could neither fail nor
show their target (M5). Law Q makes the tuning term large.

**Law P (pricing).** `W1 ~ N(0, 1)` truncated to [−2.5, 2.5] (W2 dropped, m10). For t = 1..τ, with
`c_t = 6 + 2 L_t`, `A_0 = c_0 = 6`, `L_0 = 0`: engagement
`L_t ~ Bernoulli(expit(0.3 + 0.6 W1 − 0.35 (A_{t−1} − c_{t−1}) + 0.8 L_{t−1}))` (price feedback);
price `A_t | H_t ~ N(c_t + 0.3 (A_{t−1} − c_{t−1}) + 0.3 W1, 1.5²)` truncated to the declared support
`[4 + 2 L_t, 8 + 2 L_t]` (engaged customers get, and tolerate, higher prices). Purchase
`Y ~ Bernoulli(expit(0.5 − 0.45 (A_τ − c_τ) + 0.9 L_τ + 0.3 W1 − 0.1 Σ_{s<τ}(A_s − c_s)))`; revenue
`R = Y A_τ` with declared support `[0, 10]`. τ ∈ {2, 3, 5}. Truth: quadrature at τ = 2; 10^7 draws of
Definition 1 at τ = 3 and 5 with MC SE below 0.1 × the bias margin (X12 6.12), cross-checked against
quadrature at τ = 2 in the fast tier.

**Plans on law P.** natural; "up 12%": `Scale(1.12, cap=Support upper u_t(h))` (binding share
0.195-0.204, assert ≥ 0.15 at every node); "down 15% floored at l_t(h)": pieces `[l, l/0.85)` held
and `[l/0.85, u]` scaled by 0.85 (lower boundary binding 0.176-0.189, assert ≥ 0.15; two branches).

**Law Q (tuning).** τ = 2. `W ~ N(0, 1)` truncated to [−2.5, 2.5]; `A1 | W ~ N(0.5 W, 1)` truncated
to [−4, 4]; `L2 ~ Bernoulli(expit(0.4 A1 + 0.3 W))`; `A2 | ... ~ N(0.4 A1 + 0.6 L2 + 0.3 W, 1)`
truncated to [−4, 4]; a continuous outcome `Y ~ Beta(30 m, 30 (1 − m))` with
`m = expit(3 (A2 − s) + 0.5 L2 + 0.3 A1 + 0.2 W)` and `s` fixed at the population median of `A2`
minus 0.5 (−0.205 by the probe; the design test fixes it by quadrature), `q_bounds=(0, 1)`.
Plans: `Shift(1.0, cap=DoseQuantile(0.5))` and `Shift(1.0, cap=SupportBoundary(
LinearQuantileRegression(["W"] / ["W", "L2", "A1"]), 0.5))` at both nodes. The steep outcome inside
the shift band makes the tuning term large: `SD(D_Ψ)/SD(D_Φ) = 1.63` (quantile) and 1.20
(regression) (`lawQ.log`). The pseudo-true regression coefficients are (0, 0.499) and
(−0.001, 0.299, 0.598, 0.398). Truths: Ψ_0 = Φ(θ_0) by quadrature at the population quantiles or
the pseudo-true β_0 (solved from `E[H̃ (q − F(β'H̃ | H))] = 0` by quadrature over H); the fold-average
truth per replicate by quadrature at each fold's fitted cap.

**Primary** (R = 1,000, n = 2,000) on law P: LTMLE and SDR at one fold, exact analytic ratio
supplied to both sides (an `OracleRatio` nuisance; no binned design, so memory stays light at
τ = 5), paired with `lmtp` 1.5.4 f04a2b47 at τ = 2, 3, 5 (gate 1e-6 at one fold; five-fold rows under
margins, `reporting`). Comparator evidence, labelled. `lmtp_mtp_adapter.R` loops over
`length(trt)`, so τ = 5 needs no new adapter (review, verified).

**Learners, declared before any pilot (M8.1).**

| nuisance | declared learner |
| --- | --- |
| final outcome regression, law P | `QuasiBinomialGLM` on the correct logit design `[A_τ − c_τ, L_τ, W1, Σ_{s<τ}(A_s − c_s)]` (correctly specified) |
| pseudo-outcome regressions `t < τ`, law P | `QuasiBinomialGLM` on a natural cubic spline basis (5 knots) of each of `A_t`, `A_{t−1}`, `W1`, with `L_t`, `L_{t−1}` and their products with the spline of `A_t` (the regressions have no closed form; the X12 `RichPseudo` pattern) |
| outcome regressions, law Q | `QuasiBinomialGLM` on `[A2, L2, A1, W]` at node 2 (correctly specified), and the spline design above at node 1 |
| the wrong outcome (pairs) | `QuasiBinomialGLM` on `[1, A_t, W1]` (omits `L_t` and the lagged prices; bias 0.096 at τ = 3 and 0.128 at τ = 5, `lawP_wrong.log`) |
| learned density (M8.3) | the pooled-hazard density at **320 bins at n = 2,000** (`oracle_bins`, the count at which the X12 binning error stopped moving the cells, `longitudinal-tmle.md:375-384`), with a logistic hazard on a B-spline basis of the bin position (8 df) and its products with `H_t`; about 0.1 GB of design per node |
| learned classifier candidates | degree-2 logistic on `(a, h, a·h, 1{piece})`, and a shallow regularized boosted classifier (AGENT-BRIEF: never a bare `HistGradientBoosting` below 10k rows) |
| linear quantile regression | the check-loss fit on the declared features (the tuner itself) |

**Learner pilot and screen (M8.2, M8.4).** 2,000 draws per candidate at n = 2,000, seeds in the
`diagnostic` stream. A perfectly calibrated candidate then lands in the screen band [0.95, 1.05]
with probability `2Φ(0.05/0.0169) − 1 = 0.997` (SD of the pilot SE ratio `1.0692/√4000`), so the
screen no longer discards good learners one time in four. Rule, written in the record before the
pilot: take the candidate with the smallest |bias|/SD among those whose pilot SE ratio lies in the
band. The selection reads the truth, so every claim names the learner: "the declared classifier",
not "the default". The density has one declared learner; it is a positive only if its pilot SE ratio
lies in the band and its |bias| is at most 0.1 SD. If no candidate qualifies at some τ, the learned
cells at that τ are declared `reporting` with an owner before the run, the pilot numbers are
published, and the docs keep the sentence that the default density is untested. No oracle is
substituted. The winner's pilot draws are its calibration pilot.

**Property cells (16 calibration positives):**

| cell | law, folds | what it measures |
| --- | --- | --- |
| `interval_calibration/up__oracle__tau{2,3,5}` | P, one | targeting with the exact ratio over follow-up lengths |
| `interval_calibration/up__learned_density__tau{2,3,5}` | P, one | the declared 320-bin learned density |
| `interval_calibration/up__learned_classifier__tau{2,3,5}` | P, one | the classifier route with the screened learner |
| `interval_calibration/revenue__learned_classifier__tau3` | P, one | part (f): the revenue outcome with `q_bounds=(0, 10)` |
| `interval_calibration/population__dose_quantile__tau2` | Q, one | (e2) with `DoseQuantile` |
| `interval_calibration/population__quantile_regression__tau2` | Q, one | (e2) with `LinearQuantileRegression` (M4) |
| `interval_calibration/fold_average__dose_quantile__tau2` | Q, five | (e1), truth per replicate |
| `interval_calibration/fold_average__quantile_regression__tau2` | Q, five | (e1), truth per replicate |
| `interval_calibration/{crossfit_ltmle, crossfit_sdr}__learned_classifier__tau3` | P, five | the pooled cross-fitted construction under a learned ratio |
| each with noise and shrunken-SE controls | derived | |
| `interval_calibration/population__{dose_quantile,quantile_regression}__term_dropped_control` | derived from the population rows: the SE without `Σ ∂Φ' IF` | (e2)'s term is load-bearing. Reads `se_ratio_leaves_band(..., "below")`. Expected ratio 0.612 and 0.832; power 1.000 at R ≥ 2,000 (`lawQ.log`) |
| `interval_calibration/fold_average__{dose_quantile,quantile_regression}__population_truth_control` | derived from the fold-average rows, scored on Ψ_0 | the (e1) interval does not cover the population target, so the target must be declared (2.4). Same reading, same expected ratios |
| `double_robustness/up__outcome_wrong__learned_classifier__tau3` | P, one, pair with `__both_wrong_control` (wrong GLM, unit ratio) | consistency with a learned ratio and a materially wrong outcome GLM (bias 4.6 SE when the ratio is also wrong) |
| `ratio_necessity/up__tau{3,5}__{learned_classifier, unit_ratio_control}` (M8.6) | P, one, wrong GLM | a ratio of one on the price-feedback law; control bias 0.096 (4.6 SE) and 0.128 (3.9 SE) |
| `classifier_split/{unit_folds, row_folds_control}` | P, τ = 3, five, wrong GLM | (c): the bias a cross-fold copy leak causes (M8.5) |
| `reporting/default_density__tau2` | P, one, `density_bins=None` (26 bins) | `reporting`, owner: the docs sentence on the default density. Predicted: SE ratio above 1 (conservative), as the 20-bin row of `longitudinal-tmle.md:375-384` measures |

The derived controls cost no fits. The derived population-truth control is valid for the
fold-average cells because their rows already record the fold-average truth, and the control
substitutes Ψ_0 for it (`truth_varies_by_replicate=True` for the positive, constant for the control).

**`classifier_split` (M8.5).** The failure measure is the **bias** under the wrong outcome GLM,
read by `necessity_verdicts` (bias discriminated, displacement ≥ 0.10). With a correct outcome the
leak moves only the SE, so the pair fixes the wrong GLM. The leak's size depends on the learner, so
its power comes from the learner pilot: 400 paired draws at n = 2,000 with the screened classifier,
the displacement and its MC SE recorded. Rule before the pilot: if power < 0.90, re-pilot with the
declared more local alternative (the boosted candidate at depth 4, declared now). If neither reaches
0.90, the pair is not registered, and the method-evidence limitations cell says that the effect of a
cross-fold leak is shown in the fast tier only (T-c1, M-c1). That pair cannot be powered with the
declared learners; it is not dropped for cost.

**Sizing (M6).** Calibration pilot: 2,000 draws per arm (16 arms), seeds disjoint from the study;
the screened learners' pilot draws count for their arms. Same rule as S1. Expected R: 6,000 at a pilot
mean of 1.000, 6,800 at 1.005, 8,400 at 1.010 (`pilot_rev2.log`). Same off-mean contingency as S1
(item 2). Pairs: R = 1,000 per arm, power computed before declaration. The fold-average cells carry
their truth computation (~0.5 s per fold) per replicate.

**Budget (estimates; the smoke replaces them).** Assumed fit costs (one fold): oracle 1.5, 2.5,
5 s at τ = 2, 3, 5; learned density 6, 10, 18 s; classifier 3, 5, 9 s; revenue 5 s; law Q population
2 s; five-fold cells ×5 (law Q fold-average 10 s; cross-fitted τ = 3 25 s). One replicate of the 16
arms ≈ 139 s.

| phase | arithmetic | CPU-h |
| --- | --- | ---: |
| learner screen, losing candidates | 1 × 3 τ × 2,000 × ~5.7 s | 9.5 |
| calibration pilot | 2,000 × 139 s | 77 |
| calibration run | R × 139 s, R = 6,000 / 6,800 / 8,400 | 232 / 263 / 324 |
| pairs and reporting row | ratio necessity 2 × 2 × 1,000 × ~7 s (7.8); double robustness 2 × 1,000 × 5 s (2.8); classifier split 2 × 1,000 × 25 s (13.9) plus its 400-draw pilot (5.6); default density 1,000 × 6 s (1.7) | 32 |
| primary | 1,000 × (1.5 + 2.5 + 5) s × 2 estimators | 5 |
| **Python total** | at R = 6,800 (6,000 to 8,400) | **386 (356 to 448)** |
| R | 1,000 × (~7 + ~10 + ~17) s | 9.5 |

Cloud runs save in parts (container restarts); the cloud runs the pilots and the property phase,
and the local thread runs primary and R with `--skip-properties` (`tests/canonical/regenerate.py:769`).
Memory: law P τ = 5 classifier fits stack 2n rows per node (light); the learned density holds about
0.1 GB of design per node, three copies at peak.

### 5.4 Harness rules for both studies

- `draw_and_fit` returns `replication.PhaseResult`; every R call is wrapped in `study_stage`; the
  R runner's `withCallingHandlers(warning=...)` raises `study_fatal_error`; R CSVs are read with
  `float_precision="round_trip"`.
- Seeds: new, checked against the register; pilot and diagnostic seeds in the `diagnostic` stream.
- **Red-cell reading, declared in the record commit before any run** (AGENT-BRIEF 2026-10-07 and
  2026-10-08): diagnose every red cell first. A genuine defect is fixed and re-run under a fresh
  declaration that records what changed. A red calibration row is finite-sample only if its SE-ratio
  99% interval contains 1, its coverage is consistent with 0.95, and the diagnosis finds no defect; it
  then goes to `reporting` with an owner, declared before any repeat. Five-fold parity rows are
  `reporting` construction comparisons. Nothing that makes a cell easier to pass moves after a
  verdict: no margin, no extra replications, no weaker law, no relabelling, no oracle substitution.
- Publication: `gated`, except the cells pre-declared `reporting` above.
- The τ = 5 cumulative ratio reaches 84 on law P (`lawP_wrong.log`, mean 1.005). The design test
  records its quantiles per node, and the docs state it; no truncation is applied (X22(d) owns it).

### 5.5 Existing studies

No part changes a default numeric path: (a) is opt-in; (b) adds a path refused today, and R-b4 fires
only on tied doses, which no registered study draws; (c) adds tests; (d) changes metadata text;
(e) adds opt-in tuners; (f) adds a refusal that no registered study reaches (every registered
longitudinal and point MTP study has a binary outcome: `longitudinal-sdr`, `longitudinal-mtp`,
`policy-point-mtp` checked). So **no study regenerates**; T-r1 proves it. If T-r1 is nonzero for any
study, the implementer stops and diagnoses before going on. The executed notebooks that print
identification text or fit an MTP (`docs/examples/longitudinal-tmle.ipynb`, `interventions.ipynb`)
are re-executed (`python scripts/execute_notebook.py`), and any MTP example with a continuous outcome
gains its `q_bounds`.

---

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/longitudinal-tmle.md` "Modified treatment policies at a node" (349-422) | declared support and its check; the mixed-law contract, its existence condition and the refusals R-b1, R-b3, R-b4; data-tuned maps with both targets, their conditions and labels; outcome support (R-f1); the two interpretations; the learned-ratio evidence replaces the sentence at 417-420 only if S2's learned-density cells pass |
| `docs/technical-reference/point-treatment-tmle.md` "Modified treatment policies" | the point versions of (a), (b), (e), (d), (f) and the point API (`treatment_kind=`, `treatment_support=`, `dose_atoms=`) |
| `docs/technical-reference/scope-and-refusals.md` | every row of 1.2; the threshold refusal row rewritten to R-b1 |
| `docs/technical-reference/natural-extension-verdicts.md` | four rows: mixed atom law (2.3); fold-average MTP target with the per-fold validation fluctuation, recorded as this plan's derivation (2.4); population target by the chain rule for dose quantiles and linear quantile regression, with the training-tuner construction (2.5) |
| `docs/technical-reference/cv-tmle.md` | the fold-targeted longitudinal (e1) variant beside the pooled cross-fitted one (m8) |
| `docs/technical-reference/validation-methods.md` | `check_policy_support` gains the declared-support count and the atom mass (m8) |
| `docs/technical-reference/evidence.md` | rows for the new instruments and what none sees (a declared support that is wrong but consistent with the data; an atom whose mass is near zero; a tie share under 1%) |
| `docs/technical-reference/method-evidence/mtp-boundaries.md`, `mtp-pricing.md`; `validation-grid.md`; `technical-reference/index.md` | new; comparator rows labelled comparator evidence |
| `docs/references.md` | the erratum entry at 1520-1524 rewritten as in 2.6 (only exchangeability changes); JASA locators (Assumptions 1-3 and Theorem 1 p. 849, Theorem 2 p. 851, Theorem 3 p. 853, Section 5.4 p. 855); the Hubbard et al. entry at 1174-1182 updated with the version read (an update, not a new entry, m8); Koenker (2005) if read first-hand (2.5) |
| `docs/user-guide/estimands.md` | "Declare the dose support", "Declare a recorded price point" and "Tune a cap from the data" with the smallest working examples |
| `docs/user-guide/longitudinal.md` (271-272) | the `continuous_treatment` mapping form and `dose_atoms` (m8) |
| `docs/api/interventions.md`, `docs/api/object-index.rst`, `docs/api/study-design.md` | new public objects `Support`, `DoseQuantile`, `SupportBoundary`, `LinearQuantileRegression`, `Piece(to_atom=)`; the spine design fields (m8); numpydoc for each (and `EXAMPLE_TARGETS` if siblings are there) |
| `docs/architecture-invariants.md` | a tuned map is not a known map: it carries a target declaration, and an (e1) fit refuses refit-based consumers as the learned rule does |
| `docs/roadmap.md` | delete the B2 X40 grid row (219) and the X40 section (672-711); X42's dependency (221) becomes "X38, X41; shipped continuous-policy validation"; move the "counterfactual natural treatment history" sentence to the future-investigation row; the grep for `X40` and `x40-` finds only lines 219, 221 and 672 at bb7a0ce (review m8); line 281 is a beta statement and stays |
| prose | `python -m tests.prose`, judge each finding, `--update`, `tests/prose-report.md`; `nox -s docs` |

---

## 7. Order of work and dependencies

**X31 merges first.** X31 is in implementation with its study scaffold registered (branch head
`d62c018`). It changes `interventions/policy.py` (+1,444 lines, `JointPolicy`, counterfactual-frame
checks inside `check_continuous_policy`, whose signature it keeps at branch line 1422), adds
`interventions/joint_density.py`, and rewrites `learners/density.py`, `density_ratio.py`,
`longitudinal/data.py` (`node_kinds`), `regimen.py`, `sequential.py`, `study.py` and `methods.py`
(`ModelSpec.ratio`). Every X40 code part edits the same functions. X40 implementation starts from
`main` after the X31 merge. Planning, the plan review, and the S1/S2 law probes may run now, because
they touch no shared code.

**What X40 re-syncs after X31 merges:**
1. the `check_continuous_policy` signature and X31's counterfactual-frame checks (X31 rev 3.1 H2):
   the declared-support check, the atom-image check and the tie check run on every frame the ratio
   reads;
2. mixed nodes: a support per continuous component, atoms per component (the factor `g_k` becomes
   mixed on the density route; the stacked design gains component indicators), tuned caps inside
   `JointPolicy` components; each with a witness;
3. `ModelSpec.ratio` and the study spine (X31 rev 3.1 M2);
4. X31's identification text for vector nodes, rewritten with part (d);
5. T-r1 adds `vector-mtp`.

Other rows: X39 (no shared code; laws named apart), X22(d)/(e) (trim reads `node_ratio`; no change),
X11 (R-e3 names it; X40's fold-specific longitudinal targeting is reusable by X11(b)), X42 (depends
on X40; its pricing tutorial uses S2's law P and the declared-support and atom APIs).

**Steps.**

| step | work |
| --- | --- |
| A1 | after X31 merges: branch from `main`, venv, baseline fast suite |
| A2 | re-read the JASA PDF first-hand for the page locators of section 0; read Koenker (2005) Section 4.2 if an open copy exists (else cite the Eligibility-table Z-estimator steps only); record both in `X40-progress.md`. The erratum needs no further read: its content is in `X40-erratum-notes.md` |
| B | (a) support and its refusals; T-a*, M-a* |
| C | (b) lowered maps for every branch kind, the mixed ratio on both routes, R-b1 to R-b4; the X12 grid tests re-declared with atoms; T-b*, M-b* |
| D | (c) controls T-c*, M-c* |
| E | (e1), (e2) with the training-tuner construction, point and longitudinal; T-e*, M-e* |
| F | (f) R-f1; T-f1, M-f1 |
| G | (d) from JASA Theorem 1 and the erratum; T-d1; the `references.md:1520-1524` rewrite of 2.6 |
| H | X31 compositions (re-sync list) |
| I | T-r1 replay; fast suite; implementation review (Opus high), remediation |
| J | S1, S2: modules, R runners, design tests (truths, shares by quadrature, pass probabilities with the shared-e term, power, seeds, budgets); the learner screen and the calibration pilots on the diagnostic stream; R from the pilots; smoke and gates; declaration commit pushed; then the study queue: S1, then S2, one at a time, once, last |
| K | method-evidence pages, grid, docs, roadmap, prose, `nox -s docs`, PR, CI, merge |

---

## 8. Open questions, with recommended answers

| id | question | recommendation |
| --- | --- | --- |
| Q1 | Does `docs/references.md:1520-1524` match the erratum? | No. It says the erratum corrects "identification and positivity assumptions"; the erratum changes only exchangeability (to strong exchangeability), and consistency and positivity are unchanged (`X40-erratum-notes.md`). Step G rewrites it with the text of 2.6. Closed |
| Q2 | (b): ship the mixed contract or keep the refusal? | Ship it with the full existence condition (2.3), R-b3 and R-b4, for every branch kind; keep R-b1 for the zero-mass case. Closed (review agrees) |
| Q3 | (e1): fold-specific targeting or the pooled update? | Fold-specific on validation rows (2.4). Closed (review agrees) |
| Q4 | (e): one target or both? | Both, declared; (e2) for every finite-dimensional tuner, including linear quantile regression (M4). Closed |
| Q5 | (e2) derivative: kernel average or the density value? | The kernel average on both routes, with the `\|e'\|` factor. Closed |
| Q6 | (f): refuse undeclared continuous outcomes for every LTMLE fit? | No: MTP fits only, with the reason of R-f1, which does not call the static in-sample scale invalid. Closed |
| Q7 | Point `TMLE` scope for (a), (b), (e), (f)? | Include it, through `treatment_kind=` (m2). Closed |
| Q8 | Close the `mtp-point-calibration` owner in S1? | No; it belongs to `policy-point-mtp`. Closed |
| Q9 | Pair the learned classifier with lmtp's own `cf_density_ratios`? | Yes, as a margin-read `reporting` row labelled comparator evidence for the learning step, only if X31's M5 alignment check has landed; otherwise omit it |
| Q10 (new) | Is Koenker (2005) needed as a cited source for the quantile-regression curve? | Recommended. The Z-estimator steps are in the Eligibility table, so (e2) for `LinearQuantileRegression` does not wait on it; A2 adds the citation if an open copy is read, and the docs cite only what was read |
| Q11 (new) | Is a 386 CPU-h S2 Python budget (356 to 448) acceptable? | It follows from the rules (16 positives, arm-pooled R, a powered pilot) and not from a design choice; no cell or margin is cut for it. The run is resumable in the cloud. The parent may schedule S2 across several cloud sessions |

---

## 9. Review dispositions

| finding | disposition | where in rev 2 |
| --- | --- | --- |
| B1 incomplete existence condition; closed forms wrong at atom nodes | accepted. Full condition `P^d ≪ P` (two parts); R-b3; one mixed ratio for every branch kind through `lowered` (chosen over refusing non-`ModifiedPolicy` branches, because those compositions are supported and well-posed); closed forms kept at no-atom nodes; T-b5, T-b6, M-b5 | 1.2 R-b3; 2.3; 3.1; 4.1, 4.2 |
| M1 undeclared atoms | accepted: R-b4 tie check at every continuous node; T-b8, M-b6; X12 grid tests re-declared with atoms (consequence stated) | 1.2; 2.3; 3.2; 4 preamble |
| M2 T-e4 blind on the discrete oracle | accepted: T-e4 on continuous law Q, pathwise identity along tilts by quadrature to 1e-6; term share 0.76 and 0.32 | 4 preamble; 4.1 T-e4 |
| M3 full-sample θ inside training nuisances | accepted option (i), with the review's `O_P(1/n)` corrected to `O_P(n^-1/2)` and the argument written out; T-e7, M-e7 | 2.5; 3.1; 4.1 |
| M4 R-e2 false for a linear quantile regression | accepted: (e2) extended to `LinearQuantileRegression` (pseudo-true β, Z-estimator curve, Powell's J, vector derivative); R-e2 restricted and rewritten; S2 cells for it | 1.1; 1.2; 2.5; 5.3 |
| M5 controls cannot fail on law P | accepted: "order of the standard error" struck; (e1)/(e2) cells moved to law Q; both controls derived from the positive rows and read by the shipped "below" rule; ratios 0.612 and 0.832, power 1.000 at R ≥ 2,000 (computed). The review's 0.6 threshold assumed a separate 1,000-draw arm; a derived arm at the calibration R needs only a ratio below about 0.90 | 2.4; 2.5; 5.0; 5.3 |
| M6 R too small; no calibration pilot | accepted: pilots of 3,000/arm (S1) and 2,000/arm (S2), sized for least total cost; R 6,000-8,000 (S1), 6,000-8,400 (S2); off-mean contingency written before the pilot; shared-e term in the design test | 5.2, 5.3 sizing and budgets |
| M7 laws miss their own assertions | accepted: laws B, B', P retuned; W1 truncated; SD stated; P5 moved to an atom at 3 with `max(3, 0.65 a)`; every share probed with commands and outputs | 5.0; 5.2; 5.3 |
| M8 learned positives and controls not designed | accepted: every outcome learner declared; learned density at 320 bins with a spline hazard, a positive only if its pilot passes, the default as a `reporting` row; screen pilot 2,000 per candidate (pass 0.997 at calibration); `classifier_split` reads bias under the wrong GLM, sized from a 400-draw learner pilot with a declared fallback; ratio-necessity pairs at τ = 3, 5 with the wrong GLM shown biased (4.6 and 3.9 SE) | 5.3 |
| m1 `\|c'\|` in the kernel; fragile T-e5 | accepted: factor in the estimator; T-e5 over four sizes and 8 seeds with a slope band | 2.5; 4.1 |
| m2 point API; boolean spine design | accepted | 1.1; 3.1 |
| m3 no API for an interval sent to an atom | accepted: `Piece(lower, upper, to_atom=)` | 1.1; 3.1 |
| m4 R-f1 class and reason; point fits | accepted: `LongitudinalError` beside its sibling; reason grounded on Section 5.2 and the declared support, not on the static scale; point MTP fits included | 1.2 |
| m5 M-b4 observed-dose indicator | accepted | 4.1 T-b4; 4.2 |
| m6 bootstrap re-resolves θ | accepted: T-e8, M-e8 | 2.5; 4.1 |
| m7 (e1) derivation is this plan's; variance form; R-a1 on every row | accepted | 2.4; 3.2 |
| m8 docs list; Hubbard entry exists; roadmap grep | accepted | 6 |
| m9 locators | accepted: Theorem 3 p. 853, Theorem 2 p. 851, Section 5.4 p. 855; refusals at `policy.py:1142-1146`, 1149-1156; collapse texts 1208-1215, 1280-1285; the 417-420 text marked as a paraphrase | 0; 1.2; 5.1 |
| m10 W2 unused in law P | accepted: dropped | 5.3 |
| n1 M-c2 no-op | accepted: mutate the `fit_learner` call at line 111 | 4.1 T-c2 |
| n2 `Parameters` for the new fields | accepted | 2.6 |
| Q1 answer (write (d) from JASA; delete the sentence if the erratum stays unread) | superseded: the erratum was read (relayed). (d) cites JASA Theorem 1 and the erratum; the sentence at 1520-1524 is rewritten, not deleted, because the erratum shows what it corrects | 0; 2.6; 8 Q1 |
| Q2-Q9 answers | accepted as written | 8 |
