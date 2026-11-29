# X94 plan: PyTorch nuisance learners

Rev 2.5, 2026-11-29 (rev 1 reviewed in `plan-review.md`, rev 2 in `plan-review-2.md`, rev 2.1 in
`plan-review-3.md` with verdict "implement"; each review's remediation table says where its
findings landed; rev 2.3 takes the refusal code `API_REDIRECTION` and the `learners` plot condition of section
6.1 from PR B reviews 1 and 2, `impl-review-b.md`; rev 2.4 the retuned MLP defaults of section 3.3; rev 2.5 the guide's red-cell reading and the S-a
size, from S-a design review 3)

Base: cleverly-tmle `main` @ 305c37ce3. Every `file:line` below is at that commit. Row branch in
both repos: `claude/project-thread-uaoq5d` (part branches named in `progress.md` as they open).

## 0. Sources read

| source | version read | locator | what it gives |
| --- | --- | --- | --- |
| Shirakawa, Li, Wu, Qiu, Li, Zhao, Iso and van der Laan, "Longitudinal TMLE with temporal-difference heterogeneous transformer", PMLR 235 (ICML 2024) | published PMLR PDF (read 2026-11-07 for X91, `X91-sources.md` 8.1; Sections 4, 4.2, Appendices F and I re-read 2026-11-29 from the PMLR PDF) | Sec 4 eqs (8)-(17), Alg 1; Sec 4.2 Thm 4.1 (18), eqs (19)-(24), Alg 2, Alg 3, Lemma 4.4; App C Thms C.1, C.2; App D; App F; App I eqs (45)-(46); Tables 1, 5 | part (c) in full: the data order `(W, L_t, A_t, C_t, Y_t)`, the sequential means `Q_t`, `V_t`, the TD loss `L(Q̂_t, E_{g_{t+1}} Q̂_{t+1})` with `Q̂_τ` trained on `Y_τ`, the shared transformer with `π̂_t` heads after each `L` token and `Q̂_t` heads after each `A` token (16)-(17), the joint loss `Σ_t L^Q_t + α L^e_t (+ β L^c_t)` (14), (46); sequential per-node targeting from the network's `Q̂_t` with no re-regression solves the EIF (Lemma 4.4, Alg 3); the remainder is a sum over nodes of products of the `Q` error and the cumulative-mechanism error (Thms C.1, C.2); hyperparameters chosen on a 30% validation split, no cross-fitting (App F); the Deep LTMLE⋆ row of Table 1 covers 0.99 / 0.95 / 0.78 at τ = 10 / 20 / 30 on the complex survival law, 100 replications (the plain Deep LTMLE row reads 0.99 / 0.96 / 0.75); limits: one cause, no visit process, discrete time (Sec 6). App I writes `C_t = 1` for "censored"; the package writes `C_t = 1` for "still observed after `t`" (`data.py:15`), and this plan uses the package's convention throughout |
| `dltmle` 0.0.11 code | read for X91 (`X91-external-code-review.md` d1-d6, `X91-sources.md` 8.1 last paragraph) | `function/fit.py`, `model/dltmle.py` | no sample splitting (d1); silent clip of the cumulative weight at 100 (d2); the TD loss is semi-gradient (the counterfactual pass is detached); one `fit()` per fixed treatment array, binary `A` |
| Kvamme and Borgan, "Continuous and discrete-time survival prediction with neural networks", *Lifetime Data Analysis* 27:710-736 (2021), doi:10.1007/s10985-021-09532-6 | published (open access), read 2026-11-29 | Sec 2.1 eqs (5)-(7); Sec 2.2; Sec 4.1 | part (b): the discrete-time likelihood rewritten in the discrete hazards is the binary cross-entropy over the at-risk `(unit, interval)` cells, eq (7) (Brown 1975); a network with one output per interval and a sigmoid gives the hazards (Logistic-Hazard, first proposed by Gensheimer and Narasimhan 2019); MLPs with ReLU, trained with a held-out validation set and stopped when its loss rises (Sec 2.2, Sec 4.1). One cause only |
| Farrell, Liang and Misra, "Deep neural networks for estimation and inference", *Econometrica* 89(1):181-213 (2021), doi:10.3982/ECTA16901 | published journal text, read by the local research thread (`rows/X94/sources-farrell.md`, plans #972, journal pages); arXiv:1809.09953v3 read here 2026-11-29 for the surrounding text | (2.4) and Assumptions 1-2, pp. 188-189; Theorem 1, p. 189; Assumption 4, Theorem 3 and the remark after it, pp. 194-195; Lemma 10, p. 210 | parts (a), (b): Theorem 1 bounds the L2 error of the estimator (2.4), the *exact empirical-risk minimizer* over a ReLU MLP class of width `H ≍ n^{d/(2(β+d))} log² n` and depth `L ≍ log n`, for a target in the ball `W^{β,∞}([-1, 1]^d)` (the published text calls it a Hölder ball), for least-squares and logistic losses; Theorem 3 turns it into the conditions (a)-(c) of the AIPW average effect and policy value when `β_p ∧ β_μ > d`, without sample splitting; p. 195 says condition (c) "can be weakened using sample splitting" and the authors verify it instead by localization (Lemma 10). The proof uses the optimality of (2.4) (Appendix A.1, p. 199), so an optimizer's output (Adam with early stopping) is not covered, and nothing covers a transformer. The published Theorem 3 treats the ATE and the policy value only |

What no source here gives: a rate for a network trained by stochastic gradient descent with early
stopping, a rate for a transformer, or a rate for a softmax hazard network. A cross-fitted interval
with these learners therefore rests on cross-fitting (so no Donsker or leave-in condition is
needed) plus a product-rate assumption that is stated, not proved, and on a registered study. An
in-sample fit with a network has neither, so no row covers it and its interval reads experimental
(section 3.6). That is what the roadmap's "readiness" column already says, and the docs say it in
those words.

## 1. Scope

The row ships three learners in the optional extra `cleverly[torch]` and one estimator option, in
three PRs that merge in order (section 8).

### Ships

- **(a) `TorchMLPRegressor` and `TorchMLPClassifier`** in `cleverly.learners.torch`: scikit-learn
  estimators (fit / predict / predict_proba / get_params / set_params / clone) backed by a ReLU
  multilayer perceptron. Usable in every nuisance slot that takes a learner (outcome regression,
  pseudo-outcome regression, treatment mechanism, censoring and missingness mechanism, competing
  learner, a classifier inside the binned density or the classifier ratio) and as a
  `SuperLearner` candidate. Nothing in the estimators changes. PR A also adds the support-row
  exclusion field (section 3.6) that the studies' red-cell rule needs.
- **(b) `HazardNetwork`** in `cleverly.learners.torch`: one network of the baseline design
  `(W, A)` with `T × (J + 1)` outputs, a softmax over "no event" and the `J` causes at each node,
  trained on the discrete-time competing-risks likelihood. It is accepted as the hazard learner
  (`outcome_learner=`) of `survival_model="hazard"` in `LTMLE`, `SurvivalDRTMLE` and
  `SurvivalCTMLE`, and replaces the per-node, per-cause pseudo-hazard regressions of `fit_hazards`
  (`hazard.py:1303`) with one fit per outer fold. Every targeting algorithm, bound and result
  method downstream of `InitialHazards` (`hazard.py:509`) is unchanged.
- **(c) `TDTransformer`** in `cleverly.learners.torch` and **`LTMLE(joint_learner=...)`**: the
  Deep LTMLE joint learner. One decoder-only transformer per outer fold whose heads give every
  node's treatment mechanism, censoring mechanism and sequential mean `Q_t` under every regimen
  and horizon of the fit, trained with the temporal-difference loss. Its out-of-fold predictions
  replace the untargeted fold recursions and the learned mechanism factors of the cross-fitted
  iterated-mean `LTMLE` (`sequential.py:5567`, `sequential.py:1368`); the shipped pooled per-node
  fluctuation (`sequential.py:5837`) targets them unchanged.
- The optional extra `torch = ["torch>=2.2"]` in `pyproject.toml`, a lazy import, and a CI job
  that installs it (section 3.1).

### Supported compositions that need a word

| composition | status | how, and the test |
| --- | --- | --- |
| `HazardNetwork` in `SurvivalDRTMLE` (`drift.py:1986`) and `SurvivalCTMLE` (`collaborative.py:2021`) | supported | both call `fit_hazards` with a baseline-only design and no `fit_rows`, so they reach the branch of section 3.4 unchanged; one integration test each (the fit runs and its `InitialHazards` equals the `LTMLE` fit's on the same panel and folds) |
| `HazardNetwork` with separable regimens (`cause_order`, `estimator.py:8023`) | supported | `cause_order` orders the sequential pseudo-hazards of the classifier path. A joint multinomial gives the same `λ` in any order, so the network ignores it; test: a separable fit runs and two cause orders give equal initial hazards |
| `HazardNetwork` with a modified treatment policy or level plan at a continuous baseline node (`slots`, level plans) | supported | the network predicts at each plan's and slot's design as the classifier path does; test in section 4 |
| joint learner with declared known mechanisms (`treatment_probabilities=`, `censoring_probabilities=` whenever the declarations are not tilted (`mechanism_law` left at `None` or `"target"`, or `"sample"` with constant weights or 0/1 declarations); `Mechanism.known_treatment_nodes`, `sequential.py:390-396`) | supported | a declared factor is kept as declared; the corresponding head is trained (it shapes the shared representation) and not read. Test: a fit with a declared treatment factor at every node gives a `Mechanism` whose treatment factor equals the declaration bitwise |
| joint learner at nodes with no censored unit (`Mechanism.no_censoring_nodes` / `no_censoring_folds`, `sequential.py:379-389`) | supported | the factor at such a node is exactly 1, as the shipped path sets it; the head's prediction there is not read. Test: on a panel with no censoring at node 2, the factor at node 2 is 1.0 exactly |
| joint learner with an explicit `treatment_learner=` or `censoring_learner=` | supported | the shipped `fit_mechanism` fits that factor and the network's heads for it are not read (section 2.3) |
| joint learner with clusters and observation weights | supported | the loss is weighted, folds carry the cluster groups, the pooled fluctuation reads `data.weights` (`sequential.py:5938`) |

### Refused, with the text the code raises

Each refusal is a `CapabilityError` raised before any learner runs, with the `Refusal` reason
code shown, unless the row says otherwise. None is an `IMPLEMENTATION_GAP`, so none needs a
roadmap id; each says what is missing.

| request | reason code | text |
| --- | --- | --- |
| any `cleverly.learners.torch` learner without PyTorch installed | `ImportError` at `fit` (construction must work without torch so a pickled template can be inspected) | "`{cls}` needs PyTorch. Install it with `pip install cleverly[torch]`, or install the CPU wheel first with `pip install torch --index-url https://download.pytorch.org/whl/cpu` and then `pip install cleverly[torch]`." |
| `HazardNetwork` outside `survival_model="hazard"` (as a treatment, censoring or point learner, or with the iterated-mean model) | `API_REDIRECTION` at the preflight; a direct `fit` or `predict_proba` call raises `TypeError` with the same text, and a caller outside the estimators' hazard slot refuses it with that text when it resolves the learner, before any fit | "`HazardNetwork` gives every node's cause-specific hazards from one fit, so it is a hazard learner only: pass it as `outcome_learner=` with `survival_model=\"hazard\"`. For a classifier in another slot use `TorchMLPClassifier`." |
| `HazardNetwork` on a design with a covariate measured after baseline, or a treatment at several nodes | `API_REDIRECTION` | "`HazardNetwork` maps the baseline covariates and the baseline treatment to every node's hazards, so it needs one baseline treatment and no covariate measured after baseline. This design has {what}. Use a classifier hazard learner, such as `TorchMLPClassifier`, which fits each node's design." |
| `HazardNetwork` with `hazard_pooling="pooled"` | `API_REDIRECTION` | "`hazard_pooling=\"pooled\"` pools one classifier over the nodes. `HazardNetwork` already fits every node at once. Leave `hazard_pooling` at `\"node\"`." |
| `HazardNetwork` where a caller passes `fit_rows=` or `current_levels=True` to `fit_hazards` (a fold's untargeted backward pass, `hazard_backward.py:1243`, `:1406`) | `API_REDIRECTION` at the preflight of the option that makes the call | "{option} refits the hazards on each fold's rows at each node's own design, which `HazardNetwork`'s one baseline fit does not provide. Use a classifier hazard learner." |
| `joint_learner=` beside `outcome_learner=` or `pseudo_learner=` | configuration | "`joint_learner` fits every node's sequential mean, so `outcome_learner` and `pseudo_learner` have nothing to fit. Pass one or the other." |
| `joint_learner=` with competing risks, `eliminate=`, separable effects, more than one cause | `API_REDIRECTION` | "The Deep LTMLE joint learner is defined for one cause (Shirakawa et al. 2024, Section 6). This fit has {n} causes. Use `outcome_learner=` with the shipped recursion." |
| `joint_learner=` with a repeated outcome (`Repeated`, where `Y_s` enters the history of later nodes) | `API_REDIRECTION` | "The joint learner's tokens carry a survival or end-of-follow-up outcome. A repeated outcome is part of the history of later nodes, which its layout does not encode. Use `outcome_learner=`." |
| `joint_learner=` with `survival_model="hazard"`, `msm=`, `node_bounds=`, `ratio_trim=`, a `markov_order`, a learned regimen, `SDR`, `IPSI` or a baseline estimator | `API_REDIRECTION` | "`joint_learner` replaces the untargeted iterated-mean recursion of `LTMLE` and nothing else. {option} changes {what it changes}, which the joint learner does not fit." |
| `joint_learner=` with a known stochastic policy or a modified treatment policy at a node | `API_REDIRECTION` | "The joint learner is trained on the units that follow each regimen, with one counterfactual pass that sets every treatment to the regimen's arm and every censoring indicator to observed. Under a stochastic policy every unit follows, so the target of node t needs the observed earlier treatments with only node t+1 moved, one pass per node, which is not built. Static arms and deterministic rules are supported." |
| `joint_learner=` with a treatment node that is not binary (several levels, continuous or mixed) | `API_REDIRECTION` | "The joint learner's treatment heads are binary, as in the source's code and simulations. Node {t} is {kind: 'categorical with k levels' / 'continuous' / 'mixed'}." |
| `joint_learner=` where a declared factor is read in the weighted sample and estimated as a tilt (`tilts_node_declarations(data)`: `mechanism_law="sample"` with non-constant weights and a declaration that is not 0/1, `data.py:631-640`) | `API_REDIRECTION` | "These declared probabilities are read in the weighted sample, so the fit estimates a tilt of each with that node's learner, which the joint learner's heads do not fit. Declare them for the target population (`mechanism_law=\"target\"`), or use `outcome_learner=`." |
| `joint_learner=` with a time-varying covariate that is not numeric | `API_REDIRECTION` | "The joint learner embeds each node's covariates as numbers. {column} is {dtype}; encode it before the fit." |

`joint_learner=` with `n_folds=1` is allowed. The point estimate is reported and its interval is
labelled by the support rows; no row covers an in-sample network fit (section 3.6), so it reads
experimental with the reason that the network fits and predicts the same rows
(`X91-external-code-review.md` d1).

### Out of scope

GPU execution (the learners run on CPU; a `device=` parameter is not added because the
reproducibility claim is CPU-only); hyperparameter search inside the learners beyond early
stopping (a user tunes by passing several configurations to a `SuperLearner`); lightning, pycox,
optuna or tensorboard (roadmap X94 text); a transformer for continuous-time fits.

## 2. Theory

### 2.1 Where the network enters

Every estimator stays the shipped TMLE. The network supplies an initial fit: (a) one nuisance
regression, (b) every node's cause-specific hazards, (c) every node's `Q_t` and mechanism factor.
The targeting step, the influence curve and the variance are the shipped ones for the estimand.
No estimand, identification argument or influence curve changes in this row.

### 2.2 Remainder and the conditions an interval rests on

For each estimator the second-order remainder is the shipped one:

- point TMLE (ATE and arm means): `R_2 = Σ_a E[(g_0(a|W) − g_n(a|W)) / g_n(a|W) · (Q_n(a,W) − Q_0(a,W))]`
  (plus the missingness-mechanism factor when outcomes are missing);
- hazard TMLE: `Σ_k E[(G_0 − G_n)/G_n · (λ_0 − λ_n)]`-type products of the cumulative mechanism
  error and the hazard error (`X91-sources.md` 8 "Wald conditions", Rytgaard, Eriksson and
  van der Laan, Sec 4.2);
- LTMLE: `Σ_t E[(dg_{1:t}/dπ̂_{1:t}) (∫V_{t+1}(η̂) dη_{t+1} − Q_t(η̂)) d(π_{1:t} − π̂_{1:t})]`
  (Shirakawa et al. Thm C.1), products of the node-`t` regression error and the cumulative
  mechanism error up to `t`.

With `K ≥ 2` outer folds the empirical-process term is `o_P(n^{-1/2})` given L2 consistency of the
fold fits, with no Donsker condition (the cross-fitted construction the shipped `n_folds>1` fits
already cite, Díaz, Williams, Hoffman and Schenck 2023, Sec 5.2 and Thm 3). The interval then needs
each product above to be `o_P(n^{-1/2})`. Farrell et al. (Theorem 1, p. 189; Theorem 3, p. 194)
give a rate fast enough for the exact minimizer of a ReLU MLP class with growing width and depth on
a smooth target; the package's learner is Adam with early stopping, which that theorem does not
cover. The docs say: "the interval assumes each nuisance converges in L2 fast enough that the
products of the errors are `o(n^{-1/2})`; no theorem shows that this network, trained as the
package trains it, does so, and a registered study measures the configurations listed."

Because the product remainder vanishes whenever the two residuals are orthogonal, a control arm
with misspecified learners only shows a failure on a law where the `g` residual and the `Q` (or
hazard) residual share a direction. Every study law of section 5 puts the same nonlinear term
`f(W)` in both, and the design test computes the control's limit bias before the declaration.

### 2.3 The joint learner, as the package builds it

Data per unit: `(W, L_1, A_1, C_1, Y_1, …, L_T, A_T, C_T, Y_T)` with the shipped censoring
convention (`C_t = 1` means still observed after `t`, so a unit with `C_t = 0` is not seen at
`Y_t`, `data.py:15`), absorbing `Y` for a survival outcome, and nodes frozen after an event or
censoring (Shirakawa et al. App I). Tokens: one `W` token, then `L_t`, `A_t`, `C_t`, `Y_t` per
node, each a linear embedding of its block padded to a common width, plus a learned type embedding
and a learned node embedding (15). A causal mask makes each output depend only on earlier tokens.
A unit censored at `t` keeps its `L_t`, `A_t` and `C_t` tokens visible (they are observed, and
the regimen pass reads `Q̂_t` at the `C_t` token), and every token from its `Y_t` on is masked out
of the attention and out of every loss term. A unit with an event at `t` keeps its tokens through
`Y_t` and is masked from node `t + 1` on.

Heads, read at the token *before* the quantity they predict, so no head sees its own target:

| head | read at | predicts |
| --- | --- | --- |
| treatment `π̂_t` | `L_t` token | `P(A_t = 1 ∣ H_t)` (16) |
| censoring `ĉ_t` | `A_t` token | `P(C_t = 0 ∣ H_t, A_t)`, the censoring probability, in the package's convention (App I (45) with its `C` flipped); `1 − ĉ_t` enters `Mechanism.censoring` |
| sequential mean `Q̂^{r,k}_t` (one per regimen `r` of the fit and per reported horizon `k`, `t ≤ k`) | `C_t` token | `Q^{r,k}_t = E_r[Y_k ∣ H_t, A_t, C_t = 1]` (8), on the outcome scale the shipped `OutcomeScaler` maps into `[0, 1]` |

**The regimen pass.** One counterfactual forward pass per regimen `r`, in which every treatment
token is set to `A_s = d^r_s` (a deterministic rule reads the history, which on a follower is the
regimen's history) and every censoring token to `C_s = 1`, for every `s`. `V̂^{r,k}_{t+1}` is
`Q̂^{r,k}_{t+1}` read from this pass. Setting `C_s = 1` matters: a follower uncensored at `t` and
censored at `t+1` carries an observed `C_{t+1} = 0` token, and `Q̂_{t+1}` read there would be off
its training support. On a law with no censoring the two passes agree, so section 4 tests it on a
panel with censoring.

Loss on a training fold, weighted by the observation weights, for every regimen `r` and horizon `k`:

- `L^Q_t(r, k) = BCE(Q̂^{r,k}_t, Z^{r,k}_t)` on the units that followed `r` through `t` and are
  uncensored at `t` (`C_t = 1`) and, on a survival fit, event-free before `t`, for `t ≤ k`. The
  TD target is `Z^{r,k}_k = Y_k` at the horizon node (each horizon has its own seed,
  `V̂^{r,k}_{k+1} = 0` on a survival fit, matching the target `fit_regimen` regresses at the
  horizon, `sequential.py:4962-4967`), and for `t < k` it is `Z^{r,k}_t = Y_t + (1 − Y_t)
  V̂^{r,k}_{t+1}` on a survival fit and `V̂^{r,k}_{t+1}` otherwise. The target is detached
  (semi-gradient, as `dltmle`).
- `L^e_t = BCE(π̂_t, A_t)` on the units at risk at `t`; `L^c_t = BCE(ĉ_t, 1 − C_t)` likewise.
- total `Σ_{r,k} Σ_{t ≤ k} L^Q_t(r, k) + α Σ_t L^e_t + β Σ_t L^c_t` (14), (46), with
  `α = β = 1` by default.

**Why followers only.** Equation (12) defines the TD loss on every history. For a unit that did
not follow `r` through `t`, the target needs the observed `A_{1:t}` with only `A_{t+1}` set by
`r`, so one counterfactual pass per node. On the followers the single regimen pass is exact, and
these are exactly the rows the shipped stratified recursion fits each node on (the module
docstring, `sequential.py:15-18`), so a comparison with the shipped learners isolates the learner.
The targeting only reads `Q̂^{r,k}_t` on regimen-consistent histories, so nothing the estimator
uses is lost. `dltmle` uses one fully counterfactual pass, which is exact only on these same units.

**Cross-fitting.** Fold `k` trains one network on its training rows; early stopping and any
validation split read only those rows. Its predictions on the held-out rows are stitched into the
`StitchedInitial` (`sequential.py:5175`) of each (regimen, cause, horizon) cell and into the
`Mechanism` (`sequential.py:308`) exactly as the shipped fold recursions are, and
`_pooled_targeting` (`sequential.py:5837`) then solves one fluctuation per node over every
follower: Alg 3 with the network's `Q̂_t` as the offset (Lemma 4.4). The shipped cross-fitted
recursion already fluctuates an *untargeted* fold prediction (`sequential.py:52-62`), so this is
the same structure with a different producer of the untargeted predictions. No common-ε targeting
is added (`X91-external-code-review.md` d3).

**The fields of `StitchedInitial` the joint path fills** (`_pooled_targeting` reads them at
`sequential.py:5958-5962`, and `constant_nodes` and `boundary_cells` read them at `:4560-4600`):

| field | value on the joint path |
| --- | --- |
| initial predictions per node | the fold network's `Q̂^{r,k}_t` **read from the regimen pass**, on every held-out row still at risk at `t` (followed `r` through `t − 1`, uncensored and event-free before `t`), as the shipped path predicts there (`sequential.py:15-18`, `:644-650`). A row with `A_t ≠ d_t` or `C_t = 0` needs the regimen's value, so the observed-pass head is never read for this field |
| `regression_target` | `Z^{r,k}_t` composed on each held-out row from the same fold network's `Q̂^{r,k}_{t+1}` read from the regimen pass (and `Y_k` at the horizon), so the target and the prediction come from one network, as on the shipped path where both come from one fold recursion |
| `constant_folds` | the folds whose training targets `Z^{r,k}_t` at node `t` are constant over that node's training followers, as the shipped recursion computes them (it records them only for a 0/1 target, `sequential.py:3662`, which on the joint path is the horizon node, `Z = Y_k`). In such a fold the stitched prediction at that node is set to that constant (the shipped path's constant fit), not the network's output, so the boundary reading and the variance supplement match the shipped fit |
| `diagnostics` | empty (the field is typed `SuperLearnerDiagnostics`); the per-fold training record goes to a separate `NetworkDiagnostics` field on the result's nuisance record (section 3.5) |

**Mechanism.** By default the treatment and censoring factors are the network's heads, bounded by
`g_bounds` on the cumulative product as every fit is (d2: no fixed clip). A declared factor and a
node with no censored unit keep the shipped values (section 1). An explicit `treatment_learner=` or
`censoring_learner=` replaces the corresponding heads; the network is then still trained with the
auxiliary losses (`α`, `β` unchanged) because they shape the shared representation (Shirakawa et
al. App F), and the heads are simply not read.

### 2.4 The hazard network

`λ_l(k ∣ a, W)`, `l = 0, …, J` with `λ_0` the probability of no event, is the softmax of the
`(k, ·)` block of `T × (J + 1)` logits of an MLP of `(W, a)`. The loss on a training fold is the
discrete-time competing-risks negative log-likelihood over the at-risk cells,

`− Σ_i w_i Σ_k R_{ik} [ Σ_{l ≥ 1} dN_{ilk} log λ_l(k ∣ A_i, W_i) + (1 − Σ_l dN_{ilk}) log λ_0(k ∣ A_i, W_i) ]`,

which at `J = 1` is Kvamme and Borgan's eq (7), and is the multinomial model whose softmax
submodel the shipped hazard targeting fluctuates (`hazard.py:50-55`; at unbounded nodes the
weighted multinomial NLL `walk_loss`, `hazard.py:2801-2826`, is this loss). `cause_order` is moot
here: the joint multinomial gives the same `λ` in any order.

**Empty cells.** The shipped rule (`hazard.py:1425-1428`) is a full-sample property: a cause with
no weighted event among the at-risk rows at node `k` has hazard zero there and the cell is listed
in `InitialHazards.no_event_nodes`. The network keeps it: such a cell's logit is masked to `−∞`
before the softmax in every fold and the cell is listed. A cell that is empty only in one fold's
training rows is masked in that fold's network, so that fold's held-out rows get hazard zero
there, and the cell is not listed (it is listed only when no fold's training rows hold the event,
which on a full-sample fit is the shipped rule). The outputs then pass through `clip_logits`
(`hazard.py:881`) as every initial hazard does.

### 2.5 Linear-remainder check

No estimator here fits a reduced regression or mechanism on an estimated index. The networks
regress on the covariate history; the TD target `V̂_{t+1}` is an estimated pseudo-outcome, as in
every sequential regression, and its error enters the remainder only through the product with the
mechanism error (Thm C.1). The shared representation does not condition any regression on a fitted
index. Verdict: **no linear-remainder term**; intervals ship wherever a registered row covers the
fit, and the studies need no estimated-index cell for this reason.

## 3. Code

### 3.1 The extra and CI

- `pyproject.toml`: `torch = ["torch>=2.2"]` under `[project.optional-dependencies]`. Not added to
  `all` or `dev`: on Linux the PyPI `torch` wheel pulls the CUDA runtime (several GB), which would
  slow every CI job. `contributing.md` "Add an optional dependency" then requires a CI job that
  installs it. A `torch` pytest marker.
- `.github/workflows/ci.yml`: a `torch-tests` job on 3.12 that runs `./.github/actions/setup-env`
  with `packages: torch --index-url https://download.pytorch.org/whl/cpu` (the action installs
  extra packages after the lock), then `pytest -q -n auto --dist loadgroup -m torch` with
  `CLEVERLY_REQUIRE_TORCH=1`. `tests-verdict` depends on it.
- `tests/unit/_torch_support.py`: `import_torch()` skips the module when torch is missing and
  fails it when `CLEVERLY_REQUIRE_TORCH=1`, so a skipped correctness check cannot read as a pass.
- `mypy`: torch is already covered by `ignore_missing_imports`; the torch modules import torch only
  inside functions, so `typecheck` and `docs` run without it.
- `uv.lock`: regenerated for the new extra (the extra adds lock entries; no locked extra installs
  torch).

### 3.2 Shared training core: `src/cleverly/learners/torch/_core.py` (new)

- `require_torch(owner)`: the lazy import and the refusal text of section 1.
- `resolve_seed(random_state)`: an integer seed; `None` draws one integer from numpy's global
  generator, as scikit-learn does; `seed_unset` (`_fitting.py`) gives a seeded fit's unset learner
  the enclosing seed.
- No process-global state is read or moved for randomness: the weights are initialized through
  `torch.nn.init` functions called with `generator=` a local `torch.Generator` seeded by the fit,
  the batches are shuffled from the same generator, and the validation split from a numpy
  generator of the same seed. Nothing calls `torch.manual_seed` or forks the global generator, so
  fits that run on threads (`require="sharedmem"`, `_threads.py:56-62`) do not race on it.
- Thread count: when `get_thread_limit()` is an integer, the fit sets `torch.set_num_threads` to it
  and restores the previous value; when the limit is `None` it leaves torch's setting alone. The
  thread count is process-global, so concurrent fits on threads with different limits are not
  supported; the package's thread backend runs every fit under one limit.
- Reproducibility claim, in the docs in these words: "the same data, seed and thread count give
  bitwise-equal fits on one machine and one PyTorch build". No `use_deterministic_algorithms` call:
  the CPU kernels these modules use are deterministic at a fixed thread count (the review's
  `tr.py` found 1 and 4 threads bitwise equal on this build), and the claim does not extend across
  builds.
- `train(...)`: AdamW; a validation split of the training rows (stratified on the class for a
  classifier, by unit for the sequence and hazard learners); stop when the weighted validation loss
  has not improved for `patience` epochs; restore the best weights; return a `TrainingRecord`
  (`n_epochs`, `best_epoch`, `train_loss`, `validation_loss`).
- Inputs, and a regression target, are standardized with the training rows' weighted mean and SD
  inside `fit` (a constant column is left centred).
- Fitted parameters are stored as numpy arrays (weights, biases, scalers) and prediction is numpy,
  so `result.save()`, `pickle` and `cloudpickle` round-trip and a fitted MLP predicts without torch.
  The hazard network does the same; the transformer stores its `state_dict` as numpy arrays and
  rebuilds the module (with torch) to predict.

### 3.3 Part (a): `src/cleverly/learners/torch/mlp.py` (new)

`TorchMLPRegressor(hidden=(64, 64), activation="silu", lr=3e-3, weight_decay=1e-4, batch_size=128,
max_epochs=500, patience=40, validation_fraction=0.2, random_state=None)` and
`TorchMLPClassifier(...)` with the same arguments. SiLU layers (`activation="relu"` is available), no dropout or batch norm (they make
the predictions depend on batch composition and mode). Regressor: squared-error loss on the
standardized target. Classifier: softmax cross-entropy over `classes_` (binary uses one logit);
`predict_proba`, `predict`, `classes_`; a single class predicts that class with probability one,
as scikit-learn's dummy handling does. `fit(X, y, sample_weight=None)` names `sample_weight`, so
`fit_learner` passes the weights (`_fitting.py`, `supports_sample_weight`).
`cleverly_learner_family` is left unset, so `learner_family` (`_support.py:660`) reads it as
adaptive, which is right. The fitted learner records `n_epochs_`, `best_epoch_` and its
`training_record`.

Why these defaults: two hidden layers of 64 units is the smallest standard MLP that represents the
interaction laws of the study with room; early stopping on a held-out fifth of the training fold is
the regularization Kvamme and Borgan use (Sec 2.2) and keeps every choice inside the training fold;
weight decay `1e-4` is the common default. Rev 2.4: the first S-a pilot showed the ReLU net at
Adam's default rate under-fitting the outcome (RMSE 0.26 against Q0 at n = 2,000, a reported SE
about 4% conservative). Eric chose to retune before the run. SiLU, `lr=3e-3` and `patience=40` were
chosen on three development laws that are not the S-a law (Friedman #1, Kang–Schafer, sines; n =
500, 2,000, 10,000; evidence in `rows/X94/mlp-tuning/`, reviewed in `impl-review-a.md` review 4).
SiLU is outside the ReLU class of Farrell, Liang and Misra, so their rate result does not cover the
default; the docs say so. The study measures exactly
these defaults (section 5), and the docs say a user who changes them leaves the measured
configuration.

**Planned fits (PR A).** The torch classes join `_final_estimators`
(`tests/unit/test_planned_fits_refit.py:59-77`) when torch is importable, so the planned-fits test
counts their fits like any final estimator; an MLP fit is one fit, so no preview branch changes in
PR A.

### 3.4 Part (b): `src/cleverly/learners/torch/hazard.py` (new) and `hazard.py` (changed)

- `HazardNetwork(hidden=(64, 64), …same training arguments…)` with
  `fit_hazards(design, at_risk, events, weights, empty_cells) -> self` and
  `predict_hazards(design) -> (n, T, J)` (the no-event column dropped). `fit` and `predict_proba`
  exist and raise the section 1 text as `TypeError`, so a misplaced network fails with the reason
  and not a shape error. `design` is the baseline covariates and the treatment column(s) that
  `data.history_design(time, include_current=True)` builds at the last node on a design with no
  covariate after baseline (`hazard.py:1400`), so the network reads the same design the shipped
  learners read.
- `cleverly/learners/_fitting.py`: a runtime-checkable `JointHazardLearner` protocol
  (`fit_hazards`, `predict_hazards`), so the check needs no torch import. `_validate_learner`
  (`library.py:112-128`) accepts an object that satisfies the protocol in the hazard learner slot,
  so `resolve_learner` does not raise `TypeError` before the branch is reached.
- `src/cleverly/longitudinal/hazard.py:1303` `fit_hazards`: when `learner` is a
  `JointHazardLearner`, branch before the node loop into a new `_fit_joint_hazards(data, levels,
  at_risk, events, learner, folds, slots, n_jobs)` that clones the learner per outer fold
  (`clone_learner`), fits it on the training rows with that fold's empty cells masked, predicts
  every held-out row at every level plan's design and every slot's design, and returns the same
  `InitialHazards`:
  - `no_event_nodes`: the full-sample empty cells of section 2.4;
  - `diagnostics`: `()` per (node, cause) in the shape the classifier path produces, so the
    nuisance report that indexes it once per (node, cause) (`validation/longitudinal.py:1595-1606`)
    reads "no learner diagnostics" as it does for a bare classifier;
  - a new field `network_diagnostics: tuple[NetworkDiagnostics, ...]`, one per fold (training and
    validation losses, best epoch, epochs run), empty on the classifier path; the nuisance report
    and the `learners` plot read it (section 6.1).
  `fit_rows=` and `current_levels=True` raise the section 1 refusal (they are reached only from
  `hazard_backward.py`, whose preflight raises it first).
- `plan_hazards` (`hazard.py:1480`) and the preview in `estimator.py:7792-7805`: when the learner
  is a `JointHazardLearner`, the plan counts `K` network fits (one when `n_folds=1`) instead of
  `T × J` classifications, so `refit_plan` matches the refit.
- The refusals of section 1 sit in the hazard preflight beside `hazard_pooling`'s checks
  (`pooled_hazards.py:check_hazard_pooling`) so they run before any learner. The implementation
  reads every caller of `fit_hazards` (`estimator.py:8014`, `drift.py:1986`,
  `collaborative.py:2021`, `hazard_backward.py:1243` and `:1406`) and confirms each one is either a
  baseline-only call with no `fit_rows` (supported, section 1) or behind a preflight refusal; the
  collaborative fit's candidate sequences are checked not to refit hazards per candidate with
  `fit_rows`.

### 3.5 Part (c): `src/cleverly/learners/torch/transformer.py` (new) and the LTMLE seam

- `TDTransformer(d_model=32, n_heads=4, n_layers=2, d_ff=64, alpha=1.0, beta=1.0,
  lr=1e-3, weight_decay=1e-4, batch_size=64, max_epochs=300, patience=20,
  validation_fraction=0.2, random_state=None)`, with
  `fit_panel(tokens, masks, regimens, horizons, weights) -> self` and
  `predict_panel(tokens, regimens, horizons) -> JointPredictions` (per regimen and horizon the
  `(n, T)` `Q̂` at the observed history and the `(n, T)` `Q̂` from the regimen pass, and the
  `(n, T)` treatment and censoring probabilities at the observed history). It knows nothing of
  `LongitudinalData`.
- `src/cleverly/longitudinal/joint.py` (new): `panel_tokens(data)` builds the token tensor and
  masks from `LongitudinalData`; `joint_fold_fits(data, cells, folds, learner, scaler, n_jobs)`
  returns the same `list[StitchedInitial]` as `untargeted_fold_recursions` (`sequential.py:5567`),
  with every field of the section 2.3 table, and a `Mechanism` as `fit_mechanism`
  (`sequential.py:1368`) returns, from one network per outer fold (`K` fits, not `K × cells`:
  every regimen and horizon of the fit is a head of the same network). Declared factors and
  no-censoring nodes come from the shipped `fit_mechanism` logic, which `joint_fold_fits` calls
  with the heads as the learned factors.
- `src/cleverly/longitudinal/estimator.py`: `LTMLE.__init__` (`estimator.py:10062`) gains
  `joint_learner: object | None = None`, validated by a `_validate_joint_learner`; the preflight
  raises the refusals of section 1 before any learner; `_fit_regimen_crossfit`
  (`sequential.py:5708`) takes an optional precomputed `StitchedInitial` per cell, so the joint
  path calls it with the network's stitched initials and the shipped pooled targeting runs as is.
  With `n_folds=1` the single network fits and predicts every row, and the in-sample fluctuation
  of `fit_regimen` (`sequential.py:4929`) runs from its `Q̂_t` instead of regressing.
- **Planned fits.** `_plan_outcomes` (`estimator.py:7682`) counts `K` joint fits on a joint fit
  instead of the per-node outcome and pseudo fits, and the mechanism preview counts no treatment or
  censoring fit for a factor the heads supply.
- **Replays.** The replay recipe (`_LongitudinalReplayRecipe`, `estimator.py:1600`) stores the
  joint learner beside `outcome_learner`, and the random-state audit (`estimator.py:1662-1716`)
  reads it. A truncation replay (`truncation_curve`) of a joint fit re-targets the retained
  stitched initials and mechanism at each bound, as the hazard replay does
  (`estimator.py:12188-12210`); the cross-fitted initials are untargeted and do not depend on
  `g_bounds`, so the networks are not retrained. A replay that changes the data (simulated
  confounding, refutation) refits.
- The result records `joint_learner` in its config, the per-fold `NetworkDiagnostics` under
  `nuisance_models`, and `initial_estimates` per node as the shipped path does.
- Support key: the longitudinal key's `options` gains `("joint_learner", "td_transformer")`,
  appended at the end on a joint fit only (the existing order is left alone, since `long_row`
  builds the rows' keys in the same order, `_support_rows.py:4480-4496`; the docstring that calls
  the tuple sorted is corrected), so no shipped row covers a joint fit. The node count is already in the treatment axis (one level entry per node,
  `_support.py:1472-1477`), so a row registered by the part (c) study covers only the node counts
  it measured without a separate entry. `_longitudinal_nuisance_learners` (`_support.py:1553`)
  reports the joint learner as the outcome and pseudo learner of a joint key, so a clustered joint
  fit reads the network's adaptive family and not the unused default library. Every other fit's
  key is unchanged (a pinned test, section 4).

### 3.6 Support labels for network fits (PR A, extended in B and C)

- **In-sample network fits.** A new helper `_network_qualifiers`, called beside
  `_adaptive_qualifiers` at both call sites (`_support.py:1340`, `:1553`; not inside it, since it
  returns nothing off the `t` tier), adds the qualifier `in_sample_network` to a key whose
  splitting is `in_sample` and whose learners include one from `cleverly.learners.torch`, read
  through the learner's parameters (`get_params(deep=False)`) and any `library` or `steps` list,
  so a network inside a Super Learner, pipeline, search, calibration, stacking or voting ensemble
  counts (`is_network_learner`). The qualifier is not soft (not in `SOFT_QUALIFIERS`), so a row
  that does not declare it does not cover the fit. The competing learner is read only when a
  cause is eliminated. No row carries it, so `T01.continuous`,
  `G30.*`, `G31.*` and `G63.held.in_sample` stop covering such fits and their intervals read
  experimental with the nearest-row reason plus `IN_SAMPLE_NETWORK_REASON`. Pinned test: an in-sample MLP point fit and an in-sample `HazardNetwork` fit read
  experimental; the same fits with a `LogisticRegression` keep their rows; a cross-fitted MLP fit
  keeps `T02.continuous`.
- **Exclusion field.** `SupportRow` gains `excluded_learners: tuple[str, ...] = ()`, qualified
  class names (`module.QualName`, so no torch import): a fit whose learner mapping holds an
  excluded class in any role does not match the row, even when only one role holds it. The mapping
  records one class per role, so a network inside a `SuperLearner` or a density or ratio
  classifier is a different configuration and stays on the generic row; a shortfall row names the
  bare class the study measured. `SupportRow.matches` (`_support.py:1717-1734`) checks it. A learner-named
  shortfall row registered by a study (Q2) sets `learners=` and the generic row it splits from sets
  `excluded_learners=` to the same classes, and a test asserts that no key in the support sweep
  matches both (so `classify_key`, `_support.py:1813`, never raises on the pair). PR A ships the
  field and its tests with no row using it.

## 4. Tests

All torch tests carry the `torch` marker and run in the `torch-tests` CI job; the refusal tests that
need no torch run in the fast suite everywhere.

Part (a), `tests/unit/test_torch_mlp.py`:

- reproducibility: two fits with the same seed and thread count give bitwise-equal predictions
  (`np.array_equal`); different seeds differ (nonzero witness); a global `torch.manual_seed` and a
  global numpy seed between the two fits change nothing; the caller's global torch RNG state and
  `torch.get_num_threads()` are the same after the fit (mutation control: a fit that seeds the
  global generator fails the first check); the fit runs at the thread limit; with the limit `None`
  the thread count is not touched;
- `clone`, `get_params`, `set_params`, `seed_unset` give the enclosing seed; pickle and
  cloudpickle round-trip the fitted learner with equal predictions;
- `sample_weight`: integer weights equal row duplication on a fixed number of epochs with no
  early stopping and full batches; a zero weight moves the fit (mutation control: drop the weight
  from the loss and the test fails); negative weights refused;
- the validation split reads only the rows passed to `fit` (in a cross-fitted fit, flipping a
  held-out row's target leaves that fold's fitted weights bitwise equal);
- early stopping: on a fixture that overfits (pure-noise target, wide net) `best_epoch_ <
  n_epochs_`, `best_epoch_` is the argmin of the validation losses, and `n_epochs_ − best_epoch_`
  equals `patience`;
- classifier: `predict_proba` rows sum to one, `classes_` order, a three-class target, a single
  class;
- exact-law witness: on `Q(x) = x_1 x_2 + cos(π x_3)`, the fitted regressor's L2 error at
  n = 4,000 is below 0.2 times the main-terms linear fit's error;
- integration: cross-fitted `TMLE` with both MLP learners and `LTMLE` with an MLP censoring
  learner run, and a `SuperLearner` with an MLP candidate fits and lists it;
- support: the section 3.6 pinned tests (in-sample qualifier, exclusion field, no double match);
- without torch (torch hidden by `monkeypatch` of `sys.modules`): construction works, `fit` raises
  the refusal text.

Part (b), `tests/unit/test_torch_hazard_network.py`:

- the loss equals the weighted multinomial NLL `walk_loss` computes (`hazard.py:2801`) at the same
  hazards on a hand-built panel at unbounded nodes (exact law: one unit per cell, closed-form NLL);
- on a panel whose true hazards depend on `(A, W)` only through a lookup table and a large n,
  the fitted hazards approach the table (nonzero witness on the treatment-by-node interaction:
  a network that drops `A` fails it);
- empty cells: a cell empty in one fold's training rows only gives zero hazard on that fold's
  held-out rows and is not listed; a cell empty in the full sample is listed in `no_event_nodes`
  (mutation control: remove the mask and the held-out hazard is positive);
- out-of-fold: flipping a held-out unit's events moves no prediction for that unit;
- seam: a `JointHazardLearner` stub that returns the shipped classifier path's out-of-fold hazards
  reproduces the shipped fit's estimates and influence curves to `rtol=1e-12`;
- the refusals of section 1, each before any learner (counted fits are zero), including the
  `fit`/`predict_proba` `TypeError` and the backward-pass refusal;
- integration with `targeting="iterative"` and `"one_step"`, a two-cause panel, `node_bounds`, a
  modified treatment policy at a continuous baseline node (slots), a separable fit with two cause
  orders, `SurvivalDRTMLE` and `SurvivalCTMLE`;
- the nuisance report and `plotting.learners` on a network fit read `network_diagnostics`;
- planned fits: `refit_plan` counts `K` network fits;
- `fit_hazards` with a classifier learner is bitwise unchanged (pinned on a fixed panel).

Part (c), `tests/unit/test_torch_joint_learner.py`:

- token construction: each head reads a token strictly before its target (a mutation that moves
  the `Q_t` head one token later reads `Y_t` and is caught by a test that sets `Y_t` to a value
  no history predicts and checks `Q̂_t` does not move);
- stitched initials: on a panel where some at-risk held-out rows have `A_t ≠ d_t` or `C_t = 0`,
  the stitched `initial[t]` equals the regimen-pass `Q̂_t` (witness); mutation control: stitching
  the observed-pass head changes it on those rows and moves the estimate;
- regimen pass: on a panel where the regimen differs from the observed arm at node `t+1` and
  some followers are censored at `t+1`, `V̂_{t+1}` equals `Q̂_{t+1}` read with `A_{t+1} = d` and
  `C_{t+1} = 1` (nonzero witness); mutation controls: reading the observed `C` token, or the
  observed `A` token, changes the loss on that panel; including non-followers in `L^Q_t` changes
  it;
- per-horizon seed: with two horizons, the horizon-`k` target at node `k` is `Y_k` (mutation: a
  shared seed across horizons changes the horizon-`k` loss);
- `joint_fold_fits` returns a `StitchedInitial` whose held-out rows come from the fold that held
  them out (flip a held-out row's outcome: its prediction does not move), with `regression_target`
  composed from the same fold network;
- seam: a stub joint learner that returns the shipped untargeted fold recursion's predictions and
  the shipped `Mechanism`'s factors makes `LTMLE(joint_learner=stub)` reproduce
  `LTMLE(outcome_learner=...)` estimates and influence curves to `rtol=1e-12` (the stub is a test
  double, not shipped);
- a node whose training targets are constant in a fold gets the shipped constant prediction and
  the same boundary reading (`constant_nodes`, `boundary_cells`) as the shipped fit (pinned);
- declared known factors kept bitwise when not tilted; a tilted declaration refused, and `"sample"` with constant weights accepted (witness); a no-censoring node's factor is 1.0 exactly;
- after targeting, `|P_n D*| ≤` the shipped stopping bound at every node (score check);
- the refusals of section 1, before any learner;
- truncation replay re-targets the retained initials (no network fit counted) and matches a
  direct fit at that bound; one simulated-confounding replay runs and its zero-strength replay
  reproduces the fit's estimate;
- planned fits: `refit_plan` counts `K` joint fits;
- support key: a joint fit's key holds the option; the joint learner is reported as the outcome
  and pseudo learner; every shipped fit kind of the sweep keeps its key (pinned).

**Torch sweep kinds.** `tests/unit/_capability_sweep_support.py` keeps `KINDS` unchanged and gains a
separate `TORCH_KINDS` (`tmle_torch_mlp` in PR A, `ltmle_hazard_network` in PR B, `ltmle_joint` in
PR C), built only when torch is importable. Torch-marked parametrisations of the capability sweep,
the plot result matrix (`tests/unit/test_plotting_result_matrix.py:1546`) and the planned-fits test
(`test_planned_fits_refit.py`) run over `TORCH_KINDS` in the torch job. `test_sweep_coverage.py`
scans `OPTION_AXES` (`:57`), which leaves out `options`, so it does not see `joint_learner`; this
row does not change that guard. The shared-test edits are named in each PR body for the
implementation review to confirm.

## 5. Studies

All three are Python studies, run on cloud runners (section 5.4). Each is declared, then design
reviewed (Opus medium) before any run. The sizes below are planning estimates; the declaration
fixes them from a smoke, and the design test computes every pass probability, the control's limit
bias from a large-n main-terms fit, and (S-c) the positivity budget. Every law below was checked
before this revision with the shipped estimator and main-terms learners at large n (numbers
quoted; scripts in the row's scratch, to be moved into each study's design test).

Common rules:

- **Control gate.** The G arm (main-terms learners) is gated on the targets where its predicted
  limit bias is at least 2.5 SD at the declared n: "G's 95% coverage is below 0.85", with the power
  of that gate computed in the design test (at least 0.99 at the declared R). Targets where G's
  bias is smaller are reported, not gated.
- **Red-cell reading (declared before the run).** The reading is guide/studies.md "Red cells". A
  red gated M, H or J row is a finite-sample red only when the 99% interval of its SE ratio
  contains 1, the upper end of its coverage interval is at or above 0.95 (over-coverage alone is
  no defect), and the diagnosis (the oracle arm on fresh seeds, then the network's L2 error on the
  same draws) finds no defect; it then registers a learner-named shortfall row for the measured
  configuration (section 3.6, Q2) and an owner in the Red-cell owners table. S-a also declares the
  guide's conservative reading (Eric, 2026-11-29): an SE-ratio interval wholly above 1 with its
  lower end at or below 1.07, and an exact 99% coverage lower end at or above 0.92, publishes as
  "conservative, by up to about 10%", a shortfall row owned by X94 and no green row. S-b and S-c
  keep the rule without a conservative branch unless their declarations add one. Any other red
  row is a defect suspect and the row does not merge.

### 5.1 S-a `torch-mlp-learners` (gated)

- **Law.** `W ∈ R^6` i.i.d. uniform on `[-1, 1]`; `f(W) = W_4² − 1/3` (mean zero);
  `logit g_0(W) = −0.2 + 0.4 W_1 − 0.5 W_2 + 2.5 f(W)`; `Y = Q_0(A, W) + ε`, `ε` normal with SD 0.5
  clipped at `±1.5` (symmetric, so its mean stays zero), `Q_0(a, W) = W_1 W_2 + cos(π W_3) +
  a (0.5 + 2.0 f(W) − W_5 W_6)`. Truth `ψ_0 = 0.5` exactly (`E f = 0`, `E W_5 W_6 = 0`). Declared
  outcome bounds `q_bounds = (−5, 6.5)`, which contain the support of `Y`, `[−4.67, 6.33]`. Propensity in
  `[0.128, 0.909]` (1% and 99% quantiles 0.163 and 0.853). The shared `f` puts one direction in
  both the `g` residual and the effect modifier, so the main-terms fit is biased.
- **Check done.** Cleverly `TMLE(n_folds=5, LinearRegression, LogisticRegression)` at n = 200,000:
  bias `+0.220`, SD at n = 2,000 about 0.0485, so bias / SD = **+4.5** at the declared n.
- **Arms on the same draws.** M (gated): cross-fitted `TMLE(n_folds=5)` with `TorchMLPRegressor`
  and `TorchMLPClassifier` at defaults. G (control): the same with main-terms `LinearRegression`
  and `LogisticRegression`. M-miss (gated): the same law with outcomes missing at random,
  `logit P(Δ = 1 ∣ A, W) = 1.2 − 0.8 W_1 W_6 + 0.5 A + 1.0 f(W)`, and `TorchMLPClassifier` as the
  missingness learner, which tests the missingness-mechanism slot (the truth is still 0.5). Its
  control G-miss follows the common control rule: the design test computes its bias and it is
  gated only if that reaches 2.5 SD. O (oracle, on its own seeds):
  the same TMLE with correctly specified parametric learners (a logistic `g` and a linear `Q` on
  the law's own basis terms), which must be calibrated before any M reading.
- **Size.** n = 2,000. Gated rows: M and M-miss, each with the SE-ratio band rule and the coverage
  rule. The arm-pooled rule cannot size the family, so R = 2,800 per law by the guide's at-target
  fallback at the pilot's dispersion (factors 1.091 and 1.074; the family passes at target with
  probability 0.953). The oracle arm has its own count, 4,800 (precondition probability 0.997).
  The primary is 1,200 complete-law M fits. All are computed in the design test.
- **Pilot (rev 2.4 defaults).** 1,600 draws per law: complete M SE ratio 1.001 ± 0.019, missing M
  1.032 ± 0.020; the swap diagnosis puts the excess on the outcome and treatment fits and finds no
  defect (`design-review-sa-3.md`).
- **Cost.** From the declaration's smoke: 17.8 CPU-h for the properties and 3.3 CPU-h for the
  primary, about 21 CPU-h in all.
- **Registration.** The point rows that cover a cross-fitted `TMLE` ATE name no learner:
  `T02.continuous` covers M and `T26.continuous` covers M-miss (checked in review 1). S-a adds no
  support row when green; it joins the validation grid as the learner evidence of
  `TorchMLPRegressor` and `TorchMLPClassifier` (the pattern of `learned-weighted-point-treatment`
  and `few-cluster-adaptive-learners` in `nuisance-learners.md` "The checks that exist"). A red
  cell follows the common red-cell rule.

### 5.2 S-b `torch-hazard-network` (gated)

- **Law.** Two causes, `T = 4` nodes (the node count of `G32.competing`, the cross-fitted
  competing-risks one-step row, so a green H row is covered by a shipped row; review 1 M3).
  `W ∈ R^5` uniform on `[-1, 1]`, `f(W) = W_4² − 1/3`; binary baseline `A` with
  `logit g_0 = −0.2 + 0.5 W_1 + 2.5 f(W)` (propensity in about `[0.18, 0.88]`). The hazards are the
  softmax of the logits `η_0 = 0`,
  `η_1(k, a, W) = −2.4 + 0.15 k + 1.5 f(W) + a (−0.6 + 2.5 f(W)) + 0.7 sin(π W_1)`,
  `η_2(k, a, W) = −3.0 + 0.6 W_2² + 0.4 a W_3`, so `λ_l = e^{η_l} / (1 + e^{η_1} + e^{η_2})`.
  Censoring at each node before the event draw, `logit P(censored at k) = −3.2 + 0.5 W_1 + 0.3 a`
  (package `C_k = 1 −` that indicator). Per-node rates among the observed: cause 1 about 0.11,
  cause 2 about 0.052, censoring about 0.046.
- **Truths** (`2 × 10^6` draws of `W`, exact summation over nodes; the design test raises the
  draws until the Monte Carlo SE is below 1e-4): `F_1(t ∣ 1) = 0.171, 0.286` and
  `F_1(t ∣ 0) = 0.202, 0.367` at `t = 2, 4`; risk differences `−0.031` and `−0.081`.
- **Check done.** Cleverly `LTMLE(survival_model="hazard", targeting="one_step", n_folds=2)` with
  main-terms logistic learners at n = 40,000: bias / SD at n = 2,000 is +4.1 (`F_1(2 ∣ 1)`),
  −2.3 (`F_1(2 ∣ 0)`), +4.7 (RD at 2), +5.2 (`F_1(4 ∣ 1)`), −2.4 (`F_1(4 ∣ 0)`), +5.5 (RD at 4).
  G is gated on the four targets above 2.5 SD.
- **Arms on the same draws.** H (gated): `LTMLE(survival_model="hazard", targeting="one_step",
  n_folds=5)` with `outcome_learner=HazardNetwork()` and MLP treatment and censoring learners.
  S (comparison, reporting): the shipped hazard fit with the default Super Learner on every
  nuisance. G (control): main-terms logistic learners. O (oracle, own seeds): the classifier
  hazard path with logistic learners on the law's own basis terms. Its pseudo-hazards are not exact
  for a softmax law, but its treatment and censoring learners are correctly specified (both laws
  are main-terms logistic), so double robustness makes it a valid oracle; it must be calibrated
  before any H reading.
- **Rows.** Cause-1 risk under each arm and the risk difference at `t = 2, 4`: six gated
  calibration rows for H. n = 2,000. R by the arm-pooled rule over six rows (planning figure
  R = 4,000).
- **Cost.** Planning figure about 12 s per replicate for H (five network fits on 1,600 units, 4
  nodes), about 15 s for S; about 30 CPU-h at R = 4,000, to be fixed by the smoke.
- **Registration.** A green H is covered by `G32.competing`, which names no learner; S-b is learner
  evidence for `HazardNetwork`. A red cell follows the common red-cell rule.

### 5.3 S-c `deep-ltmle-crossfit` (gated; registers the joint-learner rows)

- **Law.** `W ∈ R^3` uniform on `[-1, 1]`, `f(W) = W_1² − 1/3`; `L_0 = 0`, `A_0 = 0`. At each node
  `t = 1, …, T`:
  - `L_t = 0.5 L_{t−1} − 0.3 A_{t−1} + 0.3 W_2 + N(0, 1)`;
  - `logit P(A_1 = 1) = 0.5 tanh(L_1) + 2.5 f(W)`, and for `t ≥ 2`
    `logit P(A_t = 1) = −2.0 + 4.0 A_{t−1} + 0.5 tanh(L_t) + 0.5 f(W)` (persistent treatment, so
    the static regimens keep their followers);
  - `logit P(censored at t) = −4.0 + 0.4 W_3²` (about 2% per node);
  - among the observed, `logit P(Y_t = 1) = −3.4 + 0.4 L_t + 0.3 L_t² + 1.5 f(W) +
    A_t (−0.5 + 2.0 f(W)) + 0.2 t / T` (about 6% per node).
  Regimens always treat and never treat; estimands `P(Y_T^{ā} = 1)` and their difference at the
  end of follow-up.
- **Truths** (10^6 intervened units, Monte Carlo SE about 5e-4; the design test uses 10^7):
  `T = 5`: always 0.226, never 0.300; `T = 10`: always 0.361, never 0.502.
- **Positivity budget (declared).** True `g` and `c`, 10^6 units: the share of follower weight mass
  at cumulative probability below the default bound 0.01 is **0** for both regimens at `T = 5` and
  `T = 10`. Followers: 29% and 30% of units at `T = 5`, 19% and 21% at `T = 10`; maximum weight
  14 / 27 (`T = 5`) and 48 / 88 (`T = 10`); effective sample size per unit 0.21 / 0.23 and
  0.09 / 0.13, about 180 to 270 effective units of 2,000 at `T = 10`. The design test re-computes
  these and fails if the mass below the bound reaches 1%.
- **Check done.** Cleverly cross-fitted `LTMLE` (`n_folds=2`) with main-terms logistic and linear
  learners at n = 50,000: bias / SD at n = 2,000 is +4.3 (always), −1.7 (never), +4.3 (difference)
  at `T = 5`, and +4.2, −2.0, +4.5 at `T = 10`. G is gated on always and the difference.
- **Ladder.** `T = 5` and `T = 10` (two records, n = 2,000 each). The source's coverage falls at
  `T = 30` on its complex law; this row claims only the node counts it passes. No `T = 20` record
  in this row (Q4).
- **Arms on the same draws.** J (gated): `LTMLE(n_folds=5, joint_learner=TDTransformer())`.
  S (comparison, reporting): the shipped cross-fitted `LTMLE` with the default Super Learner on
  every nuisance. G (control): main-terms learners. O (oracle, own seeds): the shipped cross-fitted
  `LTMLE` with the true treatment and censoring probabilities declared
  (`treatment_probabilities=`, `censoring_probabilities=`) and the default Super Learner outcome;
  O must be calibrated on every target before any J reading, which separates the law and the
  positivity from the learner. The smoke reads O's SE ratio at `T = 10` (effective sample size
  about 185 to 270 of 2,000) before the declaration fixes R.
- **Rows.** Per record: the two regimen risks and the difference, three gated calibration rows for
  J. R by the arm-pooled rule (planning figure R = 3,200 per record).
- **Cost.** Smoke on this machine: a 2-layer, 32-wide transformer over 800 units and 31 tokens,
  100 epochs, about 9 s per epoch-batch pass set when the target needs ten counterfactual passes;
  the followers-only design needs one counterfactual pass per regimen, so the planning figure is
  about 30 s per fold fit at `T = 10`, 150 s per replicate, about 135 CPU-h at R = 3,200, and about
  half that at `T = 5`. Total about 200 CPU-h for J, plus S and O (about 30 CPU-h). The
  declaration re-estimates from a smoke of the real learner.
- **Registration.** A longitudinal row per passing record, keyed on the joint-learner option and
  the record's treatment axis (which fixes the node count), licensing `wald` for the cross-fitted
  fit. A record that fails after diagnosis leaves the joint fits at that node count without a
  row, so their intervals read experimental; the docs state the measured node counts.

### 5.4 Where they run

Python only, so the cloud is a candidate for each. The local queue holds items 62 to 66 (the X6
bootstrap runs first, 400+ CPU-h at the laptop's rate) and torch is not installed there, so a
local start is days away. The cloud estimate is work / (rate × runners) + 1 h per runner: S-a on
one runner (about 10 wall-clock hours on 4 cores), S-b on one, S-c sharded over four runners
(about 15 wall-clock hours each). Each brief records the smoke rate and the choice.

## 6. Plots and assessment

### 6.1 Parts (a) and (b)

They add no estimator, engine, target, option, result class, fitted method or estimand. Part (a)
adds one support-key qualifier (`in_sample_network`, section 3.6), which only changes labels.
Every plot in `cleverly.plotting` (`balance`, `bootstrap`, `calibration`, `confounding`, `curve`,
`forest`, `influence`, `learners`, `notes`, `overlap`, `repeats`, `sensitivity`, `targeting`,
`weights`, `zipper`) and every assessment operation reads the result, not the learner class, so
each is **unchanged**, with two exceptions the implementation handles:

- `nuisance_models` and the `learners` plot read `SuperLearnerDiagnostics` per node. A bare MLP has
  none, like any bare learner (unchanged). A `HazardNetwork` fit leaves the per-(node, cause)
  diagnostics empty and fills `InitialHazards.network_diagnostics`; the report shows the per-fold
  training record, and the plot draws the training and validation loss per fold when no other
  nuisance model of the fit is a Super Learner (a fit that keeps the default Super Learner treatment
  and censoring learners draws their panels instead; the report holds the fold records either
  way). Test: both on an S-b-style fit, and the mixed case.
- Every operation with `execution="refit"` (`refute`, `truncation_curve` on the longitudinal
  family, `calibration`, `risk_comparison`, `stability`, `targeting_curve`) clones and refits the
  learners, so it runs with a torch learner. The torch sweep kinds of section 4 (`TORCH_KINDS`)
  ask each of them in the torch job.

### 6.2 Part (c)

Adds one option (`joint_learner=`) and one support-key option value. No new result class,
estimand, target family or fitted method. For a joint fit:

| operation / plot | status | how |
| --- | --- | --- |
| `support`, `score_equations`, `corrections`, `influence`, `curve`, `forest`, `notes`, `weights`, `overlap`, `balance`, `zipper` | supported, unchanged | they read the targeted result, the mechanism and the influence curves, which the joint path fills as the shipped path does; torch sweep kind `ltmle_joint` |
| `nuisance_models`, `plotting.learners` | supported | per-fold `NetworkDiagnostics` (train and validation loss, best epoch) in place of per-node Super Learner diagnostics; test on a joint fit |
| `calibration` (plot and operation) | supported | out-of-fold `Q̂_t` and mechanism predictions exist per node |
| `truncation_curve` | supported by replay | re-targets the retained stitched initials and mechanism at each bound (section 3.5); no network refit |
| `refute`, `targeting_curve`, `stability`, `risk_comparison`, bootstrap (`plotting.bootstrap`), `repeats` | supported through refit | each refits the estimator, which retrains the networks; cost is noted in the docs |
| `simulated_confounding` and other replays that read the replay recipe (`_LongitudinalReplayRecipe`, `estimator.py:1600`) | supported: the recipe stores the joint learner and the replay refits it on each replayed panel | test: one replay of a joint fit runs and its zero-strength replay reproduces the fit's estimate |
| `sensitivity` bounds (E-value, omitted-variable) | unchanged | they read the estimate and its SE |
| `targeting` plot | supported | the per-node fluctuation is the shipped one |

`TORCH_KINDS` gains `ltmle_joint`, and the torch-marked plot result matrix and planned-fits
parametrisations cover it. `test_sweep_coverage.py` does not scan the `options` axis, so it does
not require the new option; the torch kinds are what ask it.

## 7. Docs

- `docs/technical-reference/nuisance-learners.md`: a section "Neural-network learners" (the extra,
  the defaults, early stopping inside the training fold, reproducibility on one machine and build,
  the theory gap of section 2.2 in its words, in-sample network fits reading experimental), the
  learners in "Other learners", and rows in "The checks that exist" for each test file and study.
- `docs/technical-reference/longitudinal-tmle.md`: under "Hazard-based survival targeting", the
  hazard network; a new subsection "The Deep LTMLE joint learner" (section 2.3: tokens, heads, the
  regimen pass, the followers-only TD loss and why, cross-fitting, the refusals, the measured node
  counts).
- `docs/technical-reference/scope-and-refusals.md`: the refusals of section 1.
- `docs/technical-reference/evidence.md`, `index.md` and `method-evidence/` pages for the three
  studies; Python property evidence, no comparator.
- `docs/user-guide/methods-learners.md`: the torch learners and when to use them.
- `docs/user-guide/run-time-and-memory.md`: network fit costs and refit costs.
- `docs/getting-started/installation.md` (the extras table) and `README.md`: the extra and the CPU
  wheel line.
- `docs/development/contributing.md`: the torch CI job under "Add an optional dependency".
- API reference for `cleverly.learners.torch` (`docs/api/learners.md`); `tests/docs_map.py` gains
  the new modules.
- `docs/roadmap.md`: X94 (`:76`, `:165`, `:1497`) leaves the roadmap in PR C and joins the
  delivered page; PRs A and B edit the X94 section to say which parts shipped.

## 8. Order of work and dependencies

1. **PR A** (part (a) + extra + CI job + core + section 3.6): code, tests, implementation review,
   S-a declared, design reviewed, run, registered; then the PR, merge.
2. **PR B** (part (b)) on a branch from A's head while A's study runs: code, tests, review, S-b;
   PR after A merges.
3. **PR C** (part (c)) from B's head: code, tests, review, S-c (the longest run); PR after B.

No dependency on another open row. X91 and X6 touch `hazard.py` but not `fit_hazards`'s top;
the branch is a new early return, so a conflict is unlikely. X80 (ratio trim on the hazard path)
touches the hazard preflight; PR B adds its checks in their own function.

## 9. Open questions, with recommendations

- **Q1. Followers-only TD loss or every history (section 2.3)?** Followers only, with the regimen
  pass setting `A_s = d_s` and `C_s = 1` and a seed per horizon: exact with one counterfactual pass
  per regimen, the same rows the shipped recursion regresses, and the only rows the targeting
  reads. Review 1 agreed.
- **Q2. What a red gated cell in S-a or S-b does to labels.** The covering point and hazard rows
  name no learner. A red cell that the diagnosis reads as a finite-sample red registers a
  learner-named shortfall row (`SupportRow.learners`) for the measured configuration, and the
  generic row it splits from gains `excluded_learners` for the same classes (section 3.6, shipped
  in PR A with its no-double-match test); a defect is fixed in the row.
- **Q3. Defaults of the MLP and the transformer.** The values of sections 3.3 and 3.5, measured by
  the studies; the regression target is standardized inside `fit`, and the epochs used per fold
  are recorded. A later change of default regenerates the study.
- **Q4. A `T = 20` record for S-c.** Not in this row. It can be reconsidered after the S-c law's
  positivity budget is computed at 20 nodes and the `T = 10` record has read green.
