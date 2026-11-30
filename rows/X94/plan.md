# X94 plan: PyTorch nuisance learners

Rev 3.6, 2026-11-30

Base: cleverly-tmle `main` @ 305c37ce3. Every `file:line` below is at that commit, except in
sections 3.7 (bee56c35e) and 3.8 (5f1555d56) and where a line names its own commit. cleverly-tmle `main` has since moved (bee56c35e
is 290 commits on, with X80), so part B's references move at its rebase (section 8). Row branch in
both repos: `claude/project-thread-uaoq5d`. In cleverly-tmle it carries PR A, open as cleverly-tmle
PR #927, and then PR B; PR B′ and PR C each get their own branch, named in `progress.md` as it
opens (section 8).
The cleverly-tmle branches this row keeps, and why, are in section 5.0.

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
needed) plus a product-rate assumption that is stated, not proved. The user judges that assumption
on their own data, with the package's learner checks (`nuisance_models`, `refute`), which row
X130 extends. An in-sample fit with a network has no Donsker argument; the docs say that
cross-fitting is the supported route for these learners and promise no label for an in-sample fit,
whose label is left to X129's general Donsker gate (section 3.6).

**Policy (Eric, 2026-11-29; `guide/decisions.md`, `rows/X129/assessment.md`, Path B with B2;
restated 2026-11-30: "we just dont want to have the library track nuisance estimators- its not a
library functionality. only fundamental parts of estimators or estimators that dont accept
arbitrary nuisances should be tracked").** No support row, label or study certifies or tracks a
nuisance learner class or its settings, and the library does not track how the defaults of the
MLPs or `HazardNetwork` perform: they are nuisance learners that accept any configuration and any
module. The one construction of this row that the library validates is the joint path of part
(c), which is estimator code that accepts no arbitrary nuisance (assessment section 1, kind 3).
The assessment of 2026-11-29 counted "shipped hyperparameters" as kind 3
(`rows/X129/assessment.md:133`). Eric's restatement of 2026-11-30 is narrower and governs this
row: the measured limits of the MLPs and `HazardNetwork` are a dated observation of one
measurement, and a later change of their defaults triggers no measurement, study or gate
(sections 3.3, 5.1, 5.2). So:

- parts (a) and (b) ship with unit and integration tests and dated measured limits, and no study
  gates them (sections 5.1, 5.2);
- part (c) keeps its support-key option and is validated by a reduced study, S-c (section 5.3);
- the row adds no learner-certificate mechanism and no learner-specific support label: the MLPs
  and `HazardNetwork` are read by the support key like any user learner, and in-sample adaptive
  fits are left to X129's general Donsker gate (section 3.6). The joint path stays tracked,
  because it is an estimator part that does not accept an arbitrary nuisance (section 3.5).

## 1. Scope

The row ships three learners in the optional extra `cleverly[torch]` and two estimator options, in
five PRs (section 8). Summary for TRACKER: PR K (estimator-wide `keep_learners=`, section 3.8),
PR A (cleverly-tmle #927: MLP learners and their access hooks, core, extra, torch CI job), PR B
(`HazardNetwork`), PR B′ (hazard hooks), PR C (`LTMLE(joint_learner=TDTransformer())` with hooks; reduced
study `deep-ltmle-crossfit` at T = 5, about 110 CPU-h, cloud). K, A and B are gated by tests only;
S-a ran and is cited in the limits, S-b stopped.

### Ships

- **(a) `TorchMLPRegressor` and `TorchMLPClassifier`** in `cleverly.learners.torch`: scikit-learn
  estimators (fit / predict / predict_proba / get_params / set_params / clone) backed by a
  multilayer perceptron (SiLU by default, section 3.3). Usable in every nuisance slot that takes a learner (outcome regression,
  pseudo-outcome regression, treatment mechanism, censoring and missingness mechanism, competing
  learner, a classifier inside the binned density or the classifier ratio) and as a
  `SuperLearner` candidate. Nothing in the estimators or the support labels changes
  (section 3.6).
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
- **User access to the networks (section 3.7)**, at two levels: constructor parameters, and
  factories and hooks that hand the user the torch module, optimizer, scheduler and training loop,
  with the fitted module and its input and output maps afterwards. PR A adds them to the MLPs and
  the shared core before it merges, PR B′ to `HazardNetwork` after PR B merges, and PR C builds
  `TDTransformer` with them.
- **Fold learners on the result (section 3.8, PR K)**: `keep_learners=True` on every estimator
  that fits nuisance learners keeps each fold's fitted learner, for any learner, including the
  networks of parts B and C. `CTMLE` and the continuous-time engines refuse it by name
  (section 3.8).
- The optional extra `torch = ["torch>=2.2"]` in `pyproject.toml`, a lazy import, and a CI job
  that installs it (section 3.1).

### Supported compositions that need a word

| composition | status | how, and the test |
| --- | --- | --- |
| `HazardNetwork` in `SurvivalDRTMLE` (`drift.py:1986`) and `SurvivalCTMLE` (`collaborative.py:2021`) | supported | both call `fit_hazards` with a baseline-only design and no `fit_rows`, so they reach the branch of section 3.4 unchanged; one integration test each (the fit runs and its `InitialHazards` equals the `LTMLE` fit's on the same panel and folds) |
| `HazardNetwork` with separable regimens (`cause_order`, `estimator.py:8023`) | supported | `cause_order` orders the sequential pseudo-hazards of the classifier path. A joint multinomial gives the same `λ` in any order, so the network ignores it; test: a separable fit runs and two cause orders give equal initial hazards |
| `HazardNetwork` with a modified treatment policy or level plan at a continuous baseline node (`slots`, level plans) | supported | the network predicts at each plan's and slot's design as the classifier path does; test in section 4 |
| joint learner with declared known mechanisms (`treatment_probabilities=`, `censoring_probabilities=` whenever the declarations are not tilted (`mechanism_law` left at `None` or `"target"`, or `"sample"` with constant weights or 0/1 declarations); `Mechanism.known_treatment_nodes`, `sequential.py:390-396`) | supported, experimental label | a declared factor is kept as declared; the corresponding head is trained (it shapes the shared representation) and not read. The key then carries `known_treatment@t` or `known_censoring@t`, which the S-c row does not declare, so the fit reads experimental (S-c's arm K measures this path, section 5.3, but registers no row). Test: a fit with a declared treatment factor at every node gives a `Mechanism` whose treatment factor equals the declaration bitwise |
| joint learner at nodes with no censored unit (`Mechanism.no_censoring_nodes` / `no_censoring_folds`, `sequential.py:379-389`) | supported | the factor at such a node is exactly 1, as the shipped path sets it; the head's prediction there is not read. Test: on a panel with no censoring at node 2, the factor at node 2 is 1.0 exactly |
| joint learner with an explicit `treatment_learner=` or `censoring_learner=` | supported | the shipped `fit_mechanism` fits that factor and the network's heads for it are not read (section 2.3) |
| joint learner with clusters and observation weights | supported, experimental label | the loss is weighted, folds carry the cluster groups, the pooled fluctuation reads `data.weights` (`sequential.py:5938`). The S-c row fixes `dependence` and `weighting`, so such a fit reads experimental (section 5.3, "Registration") |
| `HazardNetwork` with `ratio_trim=` (X80, merged on `main`) | supported | the trim acts on the clever covariate's weight downstream of `InitialHazards`, which the network fills as the classifier path does; integration test: a `ratio_trim=` fit with `HazardNetwork` runs, and its `InitialHazards` equals the untrimmed fit's on the same panel and folds |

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
| a misused access hook (a live module, optimizer or scheduler; a module that reuses another fold's trained tensors, mixes rows, or reads a later token; a bad output shape; a bad `train_fn` return) | `TypeError` or `ValueError` from the learner, and from `_validate_learner` when the estimator resolves its learners; not a `CapabilityError` | the texts of sections 3.7.2, 3.7.4, 3.7.5 and 3.7.8 |
| `keep_learners=True` on `CTMLE`, or (through `Runtime` and the method route) the continuous-time engines | `MethodConfigurationError` before any learner, not a `CapabilityError` | the texts of section 3.8 |

`joint_learner=` with `n_folds=1` is allowed. The point estimate is reported and its interval is
labelled by the support rows. The S-c row is keyed on cross-fitted splitting, so no row covers an
in-sample joint fit and it reads experimental by the nearest-row reason; the docs add that the
network fits and predicts the same rows (`X91-external-code-review.md` d1).

### Out of scope

GPU execution in the package's loop (the learners run on CPU; a `device=` parameter is not added
because the reproducibility claim is CPU-only and CI cannot test a GPU; a `train_fn` may train on
any device and the package predicts on CPU, section 3.7.1); hyperparameter search inside the learners beyond early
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
package trains it, does so. The limits below report what the defaults of the cited commit did on
one law each; they
do not show that the rate holds on your data, which you check on your own fit."

Because the product remainder vanishes whenever the two residuals are orthogonal, a misspecified
learner only shows a failure on a law where the `g` residual and the `Q` (or hazard) residual share
a direction. The S-a and S-b laws put the same nonlinear term `f(W)` in both, and so does the S-c
law. The same product hides some seam errors. An arm with the mechanism declared at the truth (S-c's
K) has a zero remainder whatever `Q̂` is, provided each node's initial is a function of the
regimen-consistent history evaluated at the regimen's arm. An error that keeps that form (a worse
fit, another horizon's or regimen's head read at the regimen, a shifted node read at the regimen)
costs K efficiency and no bias, and the influence curve at the fitted `Q̂` still estimates that
larger variance. An error that breaks the form is not hidden from K. Reading the head at the
*observed* arm on deviators puts the point-treatment plug-in bias
`E[(1 − A)(Q̂(W, 0) − Q̂(W, 1))]` into the node-1 average, which no score corrects, and reading
node `t + 1`'s head at node `t` puts post-`t` data (`L_{t+1}`, `Y_t`) into node `t`'s offset (in
review 6's simulation, +3.7 SD on K's always-treat risk and −0.6 SD on its never-treat risk). K's
gated calibration therefore also witnesses the wrong-arm stitching bug. S-c's mutation controls
run on an arm whose treatment factor is declared deliberately wrong (S-c's M: the true `g` without
its `f(W)` terms, which aligns its residual with `Q`'s), where the estimate also leans on `Q̂` for
the error class K cannot see. Each control mutates what reaches the targeting offset, the stitched
`initial`, and is gated on its paired shift from M.
`regression_target` does not reach the estimate: `_pooled_targeting` builds each node's
fluctuation outcome from the pooled targeted prediction of node `t + 1` (`pooled_node_inputs`,
`sequential.py:6056`, through `_pseudo_outcome`, `:4519`), and stores `regression_target` on the
step only for `constant_nodes`, `boundary_cells` (`:4564`, `:4599`) and the nuisance-loss
diagnostic (`validation/longitudinal.py:1494`). Its mutations are unit controls of those readers
(section 4). The pilot's paired draws give each control's shift, and the gates it carries, before
the declaration (section 5.3).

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
fit, and S-c needs no estimated-index cell for this reason.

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
  inside functions, so `typecheck` and `docs` run without it. The one public `nn.Module` subclass,
  `TDTransformerModule`, lives in a private module that imports torch at the top and is reached
  through a lazy `__getattr__` (section 3.7.8).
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
- On the default architecture, fitted parameters are stored as numpy arrays (weights, biases,
  scalers) and prediction is numpy, so `result.save()`, `pickle` and `cloudpickle` round-trip and a
  fitted MLP predicts without torch. The hazard network does the same. A module built by `module=`
  (section 3.7.4) and the transformer store their `state_dict` as numpy arrays and rebuild the
  module (with torch) to predict.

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
weight decay `1e-4` is the common default. The first S-a pilot showed the ReLU net at
Adam's default rate under-fitting the outcome (RMSE 0.26 against Q0 at n = 2,000, a reported SE
about 4% conservative). Eric chose to retune before the run. SiLU, `lr=3e-3` and `patience=40` were
chosen on three development laws that are not the S-a law (Friedman #1, Kang–Schafer, sines; n =
500, 2,000, 10,000; evidence in `rows/X94/mlp-tuning/`, reviewed in `impl-review-a.md` review 4).
SiLU is outside the ReLU class of Farrell, Liang and Misra, so their rate result does not cover the
default; the docs say so. The S-a run measured exactly these defaults at cab70c7e1 (section 5.1),
and the docs say that a user who changes them, or sets a hook (section 3.7), leaves the measured
configuration. The documented limits are a dated observation of that one measurement, not a
property the library maintains (policy, section 0). A later PR that changes a default only keeps
the limits text true: it says the measurement was at the defaults of cab70c7e1, or it deletes the
text. It runs no study and no fresh measurement.

**Planned fits (PR A).** The torch classes join `_final_estimators`
(`tests/unit/test_planned_fits_refit.py:59-77`) when torch is importable, so the planned-fits test
counts their fits like any final estimator; an MLP fit is one fit, so no preview branch changes in
PR A.

### 3.4 Part (b): `src/cleverly/learners/torch/hazard.py` (new) and `hazard.py` (changed)

- `HazardNetwork(hidden=(64, 64, 64, 64), activation="silu", lr=1e-3, weight_decay=1e-4,
  batch_size=128, max_epochs=500, patience=20, validation_fraction=0.2, random_state=None)` (the
  four-layer SiLU default of `x94-part-b` d7e7e0fcb, `learners/torch/hazard.py:221-233` at
  70ab4d766; its rate and patience are not the MLP's `3e-3` and `40`, and the S-b re-pilot and the
  limits of section 5.2 measured exactly these values) with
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
    and the `learners` plot read it (section 6.1);
  - under `keep_learners=True`, each fold's fitted network filed under `LearnerKey("hazard")`
    (section 3.8); no field of its own.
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
  validation_fraction=0.2, random_state=None)` plus the access parameters of section 3.7.1, with
  `fit_panel(tokens, masks, regimens, horizons, weights) -> self` and
  `predict_panel(tokens, regimens, horizons) -> JointPredictions` (per regimen and horizon the
  `(n, T)` `Q̂` at the observed history and the `(n, T)` `Q̂` from the regimen pass, and the
  `(n, T)` treatment and censoring probabilities at the observed history). It knows nothing of
  `LongitudinalData`.
- `src/cleverly/longitudinal/joint.py` (new): `panel_tokens(data)` (public, section 3.7.8) builds
  the token tensor and masks from `LongitudinalData`; `joint_fold_fits(data, cells, folds, learner, scaler, n_jobs)`
  returns the same `list[StitchedInitial]` as `untargeted_fold_recursions` (`sequential.py:5567`),
  with every field of the section 2.3 table, and a `Mechanism` as `fit_mechanism`
  (`sequential.py:1368`) returns, from one network per outer fold (`K` fits, not `K × cells`:
  every regimen and horizon of the fit is a head of the same network). Declared factors and
  no-censoring nodes come from the shipped `fit_mechanism` logic, which `joint_fold_fits` calls
  with the heads as the learned factors.
- `src/cleverly/longitudinal/estimator.py`: `LTMLE.__init__` (`estimator.py:10062`) gains
  `joint_learner: TDTransformer | None = None`, validated by a `_validate_joint_learner` that
  accepts only an instance of `TDTransformer` itself (`type(x) is TDTransformer`), so the
  package's training, its reading positions and the causality probe of section 3.7.8 always run.
  A check of method identity would admit a subclass that keeps `fit_panel` and `predict_panel` and
  overrides what they call (the probe, the training call, `predict_heads`, `__init__` or
  `get_params`), and `sklearn.clone` keeps the subclass. Nothing needs a subclass, because
  `module=` is the extension route. It refuses any other object, every subclass included, with
  `TypeError`: "`joint_learner` takes a `TDTransformer`: the joint path needs the package's own
  training, head reading and causality probe. To use your own network, pass it as
  `TDTransformer(module=...)`." The section 4 seam stub reaches the estimator by monkeypatching in
  the test, not through this option. The preflight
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
  `nuisance_models`, under `keep_learners=True` the per-fold fitted `TDTransformer`s
  (`LearnerKey("joint")`, section 3.8), and `initial_estimates` per node as the shipped path
  does.
- Support key: the longitudinal key's `options` gains `("joint_learner", "deep_ltmle")`,
  appended at the end on a joint fit only. The value names the path (the Deep LTMLE joint
  construction), not the learner class, so the key reads the library's construction (X129
  kind 3). The existing order is left alone, since `long_row` builds the rows' keys in the same
  order (`_support_rows.py:4480-4496`; the docstring that calls the tuple sorted is corrected).
  No shipped row covers a joint fit. The node count is already in the treatment axis (one level entry per node,
  `_support.py:1472-1477`), so the row registered by S-c covers only the node count it measured
  (T = 5) without a separate entry. `_longitudinal_nuisance_learners` (`_support.py:1553`)
  reports the joint learner as the outcome and pseudo learner of a joint key, so a clustered joint
  fit reads the network's adaptive family and not the unused default library. Every other fit's
  key is unchanged (a pinned test, section 4).

### 3.6 Support labels for network fits (PR A)

- **No network qualifier.** The shipped MLPs and `HazardNetwork` get no learner-specific support
  label: tracking a nuisance learner is not library functionality (policy, section 0). PR A drops
  what its branch added for it: `_network_qualifiers` and its three call sites (at cleverly-tmle
  0e49aed29 `_support.py:1423`, `:1638`, `:1711`), `IN_SAMPLE_NETWORK` and
  `IN_SAMPLE_NETWORK_REASON` (`:718-724`) with the reason they add (`:2046-2047`), the
  `in_sample_network` entry of the `SupportKey` docstring (`:380-381`), `is_network_learner`
  (`:875`; only the labels use it) and the `__all__` entries (`:56-57`, `:87`), the label tests
  (`tests/unit/test_torch_support_labels.py`, the whole file once `excluded_learners` goes too), and
  the docs sentence that names the qualifier (`nuisance-learners.md:208`). PR B drops the same from
  its branch: the in-sample label test of `tests/unit/test_torch_hazard_network.py` (`:37`,
  `:770-793` at 70ab4d766) and the `in_sample_network` sentence of `longitudinal-tmle.md:1561`.
- **In-sample fits.** An in-sample fit with a network reads whatever row its key matches, as an
  in-sample fit with any user learner does. Its interval has no Donsker argument, which X129's
  general B2 gate (every in-sample fit whose nuisances declare no Donsker marker reads
  experimental) handles for every adaptive learner alike. The torch learners declare no Donsker
  marker (`cleverly_learner_family` unset, section 3.3). The docs ("Neural-network learners") say
  that cross-fitting (the default: `cross_fit=True` on a point estimator, `n_folds` of 2 or more
  on `LTMLE`) is the supported route for these learners, that an
  in-sample fit has no Donsker argument, and promise no label for it.
- **Hand-over.** X129 has no plan yet, and this row edits none of X129's files. When PR A merges,
  the X129 thread gets a hand-over message: PR A ships no network qualifier, and the torch learners
  declare no Donsker marker. `progress.md` records that it was sent.
- **No learner certificates.** PR A drops the `SupportRow.excluded_learners` field it added (the
  field, its docstring entry, the check in `SupportRow.matches`, its tests
  (`tests/unit/test_torch_support_labels.py:187`, `:224`), and the "network support labels" row of
  "The checks that exist", which names it and the in-sample label
  (`docs/technical-reference/nuisance-learners.md:244`); at cleverly-tmle 0e49aed29
  `_support.py:1766-1769`, `:1784`, `:1824-1826`). The assessment names it as a learner
  certificate (kind 2). This row registers no learner-named row and no learner-named shortfall
  row. A cross-fitted network fit is covered by the rows that name no learner, as any user learner
  is: `T02.continuous` and `T26.continuous` for point fits, `G32.competing` for the hazard network.
  Its interval rests on cross-fitting and the stated product-rate assumption (section 2.2).

### 3.7 User access to the networks (all parts)

Eric's requirement, 2026-11-29: "make it easy for the user to access the pytorch object so training
and inference can be handled as the user desires in a high level (pass parameters to
instantiation/training/inference) to accessing the object and lower level pytorch functionality
for these steps".

Code read for this section: part A at cleverly-tmle `claude/project-thread-uaoq5d` @ 0e49aed29
(`src/cleverly/learners/torch/_core.py`, `mlp.py`; equal in `src/` to the S-a run's cab70c7e1);
part B at `x94-part-b` @ 70ab4d766 (`learners/torch/hazard.py`, `learners/_fitting.py:44-68`
`JointHazardLearner`, `longitudinal/hazard.py:1672-1744` `_fit_joint_hazards`). In this section a
bare `_core.py:N` or `mlp.py:N` is at 0e49aed29, and a bare `hazard.py:N` is the learner module at
70ab4d766.

Every torch learner of this row (`TorchMLPRegressor`, `TorchMLPClassifier`, `HazardNetwork`,
`TDTransformer`) offers two levels of access:

- **High level.** Constructor parameters for the architecture, the training and the prediction.
  At their defaults the fit is the shipped one, bitwise (section 3.7.9).
- **Low level.** The user supplies the torch objects: a module factory, an optimizer factory, a
  scheduler factory, a per-step hook, or a whole training function. After the fit the user gets
  the trained `torch.nn.Module` back, with the input and output maps that turn it into the
  learner's prediction.

The estimators still do the cross-fitting, the targeting and the inference. Nothing here lets a
user change what a nuisance slot estimates without the docs saying so (section 3.7.6). Every hook
is called on fresh objects in each fold (section 3.7.2), and the package checks the two
properties cross-fitting and the joint path need from a user module: each row is predicted on its
own (section 3.7.4), and each joint-learner head reads only earlier tokens (section 3.7.8).

#### 3.7.1 The parameters

Common to all four learners. Each one defaults to `None` (or the value shown), which is the shipped
behaviour:

| parameter | type | what it does | refused with |
| --- | --- | --- | --- |
| `module` | `callable(spec, generator) -> torch.nn.Module` | builds the network in place of the package's own. `spec` is a frozen dataclass of the shapes and settings the learner needs (section 3.7.4); `generator` is the fit's seeded `torch.Generator` (section 3.7.3) | a live `nn.Module` instance (section 3.7.2) |
| `param_groups` | `callable(module) -> list[dict]` | builds the optimizer's parameter groups from the module, for per-layer learning rates or no weight decay on biases (`module.named_parameters()` is available). Without it the optimizer receives `list(module.parameters())` | groups whose parameters are not the module's (section 3.7.2) |
| `optimizer` | `callable(params) -> torch.optim.Optimizer` | builds the optimizer from `params` (the flat list, or the groups `param_groups` returned), for example `functools.partial(torch.optim.SGD, lr=0.05, momentum=0.9)`. Replaces AdamW (`_core.py:368`) | a live `Optimizer`; a non-default `lr` or `weight_decay` beside it (they would be ignored) |
| `lr_scheduler` | `callable(optimizer) -> scheduler` | builds a scheduler. A `ReduceLROnPlateau` receives the validation loss, or the training loss when nothing is held | a live scheduler |
| `lr_scheduler_interval` | `"epoch"` (default) or `"step"` | when the package steps the scheduler: after each epoch's validation loss, or after each mini-batch update (warm-up, `OneCycleLR`). On the no-validation branch of the loop (the `continue` at `_core.py:412-413`) the epoch step still runs | `"step"` with a `ReduceLROnPlateau`; a non-default value beside `train_fn` |
| `train_step` | `callable(step: TrainStep) -> None` | replaces one mini-batch update. `TrainStep` holds `module`, `optimizer`, `scheduler` (or `None`), `closure`, `rows` and `epoch`. `closure()` zeroes the gradients, computes the weighted batch loss and calls `backward()`, and returns the loss, so `optimizer.step(closure)` works for L-BFGS and a user can clip gradients between `closure()` and `optimizer.step()`. The package still steps the scheduler at its interval | beside `train_fn` |
| `train_fn` | `callable(module, data: TrainingData, *, generator) -> TrainingRecord \| None` | replaces the whole loop of `_core.train` (section 3.7.5) | beside `param_groups`, `optimizer`, `lr_scheduler`, `train_step` or `keep_optimizer_state=True`, all of which configure the package's loop |
| `keep_optimizer_state` | `bool`, default `False` | keeps the optimizer's `state_dict` at the kept (best) epoch as `optimizer_state_` (section 3.7.7) | with `train_fn` |
| `predict_batch_size` | `int \| None` | rows per forward pass on the torch path (a `module=` network, and the transformer). `None` gives 4,096 rows | non-positive; any non-`None` value on the NumPy path, with "the default network predicts in NumPy in one pass; `predict_batch_size` applies to a network built by `module=`" |

The existing high-level parameters stay as they are (`hidden`, `activation`, `lr`, `weight_decay`,
`batch_size`, `max_epochs`, `patience`, `validation_fraction` and `random_state`, plus `alpha`,
`beta`, `d_model`, `n_heads`, `n_layers` and `d_ff` on the transformer). Early stopping and
best-weight restoration stay in the package's loop under `param_groups`, `optimizer`,
`lr_scheduler` and `train_step`. Under `train_fn` they belong to the user.

The row adds no loss parameter. Each slot needs a definite function: the conditional mean (squared
error), the class probabilities (log loss), the hazards (the competing-risks likelihood) or the
sequential means (the TD loss). A Huber loss or class weights would estimate a different function,
and the estimator would then target from it without saying so. A user who wants another loss
writes a `train_fn`, which is told what the slot estimates (`TrainingData.loss`) and may ignore it
(section 3.7.6). The transformer's `alpha` and `beta` stay, because they weight auxiliary heads
and leave the `Q̂` target alone.

No `device=` parameter (section 3.7.12). A `train_fn` may move the module to any device. When the
function returns, the package moves the module back to CPU in `float32` before it extracts the
weights, so prediction runs on CPU on both paths. The docs say the GPU route is not tested in CI.

#### 3.7.2 Cross-fitting: factories only, refused instances, fresh modules

Each estimator clones the learner template for each fold and each slot (`clone_learner`,
`_fitting.py`; `_fit_joint_hazards` at `longitudinal/hazard.py:1712`). `sklearn.base.clone` copies
a parameter with no `get_params` by `copy.deepcopy`, so a live module passed as a parameter would
reach each fold as a deep copy. A copy is still wrong, for three reasons:

- the copy carries weights that torch's global generator drew when the user built the module, so
  the fit's seed never reaches the initialization and every fold starts from one draw;
- a module that was already trained, for example on the full data, carries that training into
  each fold, and with it the held-out rows. That is the leak cross-fitting exists to prevent;
- a copy also carries whatever the module holds: registered hooks, caches, and a device placement.

**Rule.** `module`, `param_groups`, `optimizer` and `lr_scheduler` take factories. The package
calls each factory inside every fit, so every fold and every Super Learner candidate fit gets
fresh objects.

**Detection without importing torch.** A new `_core.live_torch_object(value) -> str | None` reads
`sys.modules.get("torch")`. When torch is not imported, no live torch object can exist, so the
check returns `None`. Otherwise it tests `isinstance(value, (torch.nn.Module, torch.optim.Optimizer,
torch.optim.lr_scheduler.LRScheduler, torch.optim.lr_scheduler.ReduceLROnPlateau))`. A class (a
`type`) passes the check, because a class is a factory. Two places call the check:

- `_validate_learner` (`learners/library.py:112-128`) when the estimator resolves its learners. It
  walks the slot's learner and every learner nested in it with a new `_core.nested_learners`
  (`get_params(deep=False)`, `library`, `steps`: the walk of PR A's `is_network_learner`,
  `_support.py:892-930` at 0e49aed29, which PR A drops with the labels, section 3.6), and checks
  each torch learner's parameters. So the refusal comes before any fit, also for a network inside a
  `SuperLearner` or a pipeline, and the counted fits are zero;
- each learner's `fit` (or `fit_hazards`, or `fit_panel`) calls it again, for direct use.

Refusal (`TypeError`): "`{cls}(module=...)` takes a function that builds a new module, not a
module: a cross-fitted estimator fits the learner once per fold, and each fold needs a network
initialized from that fit's seed and trained on that fold's rows only. Pass, for example,
`module=lambda spec, generator: MyNet(spec.n_inputs, spec.n_outputs)`." The `optimizer` and
`lr_scheduler` texts follow the same pattern.

**Fresh-module check.** A factory can still return shared state, for example a closure that caches
one module or a global layer reused in every module. `sklearn.clone` copies a function by
reference, so a closure is shared across folds. The core keeps a process-wide `weakref.WeakSet`,
guarded by a lock, of the tensors that a package fit **changed**: at the start of each fit it
records each parameter's and each buffer's version counter (`tensor._version`), and after training
it registers every parameter or buffer whose counter moved. A tensor the fit did not change (a
frozen `requires_grad_(False)` backbone shared by reference, a constant buffer) is not registered,
so sharing it is allowed. A shared `BatchNorm` whose running statistics moved in fold 1 is
registered, because those statistics carry fold 1's rows. When a factory returns a module that
holds any registered tensor, the fit refuses (`ValueError`): "the module that `module=` returned
holds parameters or buffers that an earlier fit trained, so this fold would start from another
fold's training. Return a new module on each call." A module pretrained on *other* data, such as a
transfer-learning start, is allowed. The docs say that a module pretrained on the rows of this fit
leaks the held-out rows and that the package cannot detect this; and that the rule is "return a
new module" at every `n_jobs`, although the check can only fire where the objects are shared
(`n_jobs=1`, threads, one loky batch), since each loky worker unpickles its own copy. Tensors hash
by `id`, so set membership never calls the elementwise `Tensor.__eq__`.

The optimizer check: the parameters in every one of `optimizer.param_groups` must together be a
non-empty subset of the module's parameters, compared by identity. A subset is allowed, because
freezing layers is legitimate. Otherwise the fit refuses with "the optimizer `optimizer=` built
does not update this module's parameters; build it from the `params` argument."

**Pickling.** A factory travels with the learner. `result.save()` and loky workers use cloudpickle
(`estimators/serialize.py:40`), so lambdas and closures work there. The learner packs its set hooks
into their own cloudpickle bytes when it is pickled (`_core.PackedHooks`, added after implementation
review 6 of PR A so that a load without torch can name the learner), so plain `pickle` of a learner
with a lambda factory works too. A factory
closing over something cloudpickle cannot pickle, such as an open file or a lock, fails at
`n_jobs>1` and at `save()`; the docs say so. Unpickling is covered in section 3.7.4.

#### 3.7.3 Determinism and seeding

What the package still guarantees under every hook:

- `resolve_seed` and `seed_unset` are unchanged, so a learner's seed comes from the same place;
- one `torch.Generator` seeded by the fit (`generator_for`, `_core.py:139`) is passed to `module`,
  then to the package's batch shuffle, or to `train_fn` as `generator` in the state it has after
  the factory's draws;
- the validation split is drawn as today (`validation_split`, `_core.py:211`, from the NumPy
  generator of the same seed) and is passed to `train_fn`, so a `train_fn` fit and a default fit
  with one seed hold out the same rows;
- the whole fit, user code included, runs inside `fit_threads` (`_core.py:113`);
- **global-generator users.** User code commonly draws from torch's global generator: `nn.Linear`'s
  own `reset_parameters`, `nn.Dropout`, and `torch.randperm` without `generator=`. So when any of
  `module`, `train_step` or `train_fn` is set, the package runs the user's calls as
  `with torch.random.fork_rng(devices=[]): torch.manual_seed(derived); ...`, seeding inside the
  fork, so the caller's state is saved before it is moved and restored after the fit. `derived` is
  `np.random.SeedSequence(seed).generate_state(1)[0]`, not `seed`, so the global stream and the
  fit's `generator` are not the same stream and a user's global-generator initialization is not
  correlated with the package's batch order. The default path does not take this branch, so it
  still neither reads nor moves the global generator (section 3.2).

What the package no longer guarantees once the user takes over:

- equality with the measured configuration. The fit is a different learner (section 3.7.6);
- reproducibility of user code that draws from NumPy's or Python's global generators, which the
  package does not seed;
- reproducibility under concurrent fits on threads (`require="sharedmem"`, `_threads.py:56-62`)
  when user code reads torch's global generator. `fork_rng` saves and restores process-global
  state, so fits on two threads race on it. Processes (loky, the default) and `n_jobs=1` are
  unaffected. The docs state this; a user who needs threads draws from the `generator` passed in;
- determinism of kernels the user chooses (scatter or index-add on some builds) and of any device
  other than CPU;
- under `train_fn`: that the weights are honoured, that the validation rows are not used for
  gradients, and that the best epoch is restored. The package passes everything needed and cannot
  check what the function does with it (section 3.7.5).

#### 3.7.4 The module contract and prediction

`spec` per learner (frozen dataclasses in `_core.py`, public from `cleverly.learners.torch`):

| learner | spec | the module maps | the package applies |
| --- | --- | --- | --- |
| MLP regressor | `ModuleSpec(n_inputs, n_outputs=1, task="regression")` | `(b, p)` standardized `float32` inputs to the `(b, 1)` standardized mean | squared error; un-standardizes |
| MLP classifier | `ModuleSpec(n_inputs, n_outputs, task="binary" \| "multiclass")` | inputs to `(b, 1)` logits for two classes and `(b, K)` for more | BCE or cross-entropy; sigmoid or softmax |
| `HazardNetwork` | `HazardSpec(n_inputs, n_times, n_causes)` | the standardized baseline design to logits that reshape to `(b, T, J + 1)`, column 0 "no event" | `hazard_nll` with the fold's empty-cell mask (`hazard.py:78`); the mask is applied again at prediction |
| `TDTransformer` | `JointSpec(token_width, n_tokens, n_nodes, n_regimens, n_horizons, d_model, n_heads, n_layers, d_ff)` (the last four from the learner's parameters) | a `TokenBatch` to `JointHeads` (section 3.7.8). The `TokenBatch` a module receives holds the token values, the fixed type and node indices, and one boolean `attention` tensor `(b, S, S)` that the package builds (causal and padding combined). It holds no per-position follow, event or censoring indicator, because those carry later outcomes (section 3.7.8) | the TD loss of section 2.3, the reading positions, the regimen pass |

The package checks the output shape on the first batch and refuses with the expected and the
received shape. A single-class `TorchMLPClassifier` fit builds no network (`mlp.py:433-441`), so it
calls no hook.

**Row independence (all parts).** Cross-fitting needs each held-out row's prediction to be a fixed
function of the training fold evaluated at that row. A user module can break this at prediction:
attention across the batch axis, a set layer, `x - x.mean(0)`, or a normalization that reads the
batch's statistics in `eval()`. Its prediction for row `i` then depends on the other rows of its
chunk, and so on `predict_batch_size`. After every fit with `module=` set, the package therefore
predicts a fixed set of 16 training rows (chosen from the fit's generator) once as one batch, once
one row at a time and once in a permuted order, and refuses on a difference above `1e-5` relative
to the output scale (`ValueError`; amended from `1e-6` after implementation review 6 of PR A: the
outputs are `float32`, a batched and a one-row pass differ by up to about `1.2e-7`, and a module
that mixes rows moves its outputs by O(1)): "The module that `module=` built gives row {i} a different
output when the other rows of its batch change, so a held-out row's prediction would read other
held-out rows. Make the module act on each row separately." On part C the check is a second
perturbation of the causality probe (section 3.7.8). The default architectures act on each row
separately by construction and skip the check. Dropout and batch normalization are covered as
well, because prediction runs in `eval()`.

**Prediction: two paths.**

| | NumPy path | torch path |
| --- | --- | --- |
| when | `module=None` on the MLPs and `HazardNetwork`, whatever the other hooks. The architecture is the package's `nn.Sequential`, so its weights fully describe it | `module` set; and always on `TDTransformer` (section 3.2 already rebuilds it to predict) |
| fitted state | `coefs_` and `intercepts_` as today (`mlp.py:206-209`, `hazard.py:370-373`) | `state_` (the module's `state_dict`, as NumPy arrays on CPU, buffers included), the factory and `spec_` |
| predict | NumPy forward, as today, bitwise unchanged, in one pass | rebuild the module once per learner object (factory, then `load_state_dict(strict=True)`), then `eval()`, `torch.no_grad()`, `fit_threads`, in chunks of `predict_batch_size`; the output map runs in NumPy `float64` |
| pickling | pickles and unpickles without torch, and predicts without it | `__getstate__` drops the rebuilt module, which is a cache. A learner, or a result, whose `module=` builds a PyTorch module needs PyTorch to unpickle: the factory's module class is almost always an `nn.Module` subclass, which cloudpickle stores by value with its torch base, and a result fitted with `keep_learners=True` keeps its fold learners. `cleverly.load()` of such a result without torch raises the `ImportError` of section 3.8, which names torch, not a bare pickle error. A NumPy-path learner needs torch for neither |

A `train_fn` on the NumPy path trains the module the package built. After it returns, the package
runs the torch module and the NumPy forward on 16 training rows and refuses if they differ beyond
`float32` rounding: "`train_fn` changed what the network computes (its layers, a forward hook or
its `forward`), so the NumPy prediction would not be the network you trained. To train another
architecture, build it with `module=`." This one numeric check also catches a forward hook, a
patched `forward` and a swapped activation, which a check of layer types and shapes would miss. On
both paths the package refuses a non-finite parameter after training.

The `__getstate__` that drops a cache is not compatibility code: it renames nothing and backfills
nothing, and an artifact from another version still loads with `VersionMismatchWarning` only.

#### 3.7.5 The `train_fn` contract

```python
def train_fn(module, data, *, generator):
    """Train `module` in place on `data.train_rows`; return a TrainingRecord or None."""
```

`TrainingData` is a frozen dataclass, public:

| field | what it is |
| --- | --- |
| `tensors` | the fit's tensors indexed by row on axis 0, as `_core.train` takes them (`_core.py:315`): MLP `(inputs, targets)`; hazard `(design, at_risk, events)`; transformer the `TokenBatch` fields |
| `weights` | `(n,)` `float32` observation weights, as passed to `fit` (raw, not normalized) |
| `train_rows`, `validation_rows` | `LongTensor` positions from the package's seeded split; `validation_rows` is empty when `validation_fraction=0` or fewer than ten rows would be held |
| `loss` | `loss(module, batch) -> (b,)`, the per-row loss of the slot's estimand (section 3.7.4), with the hazard mask and the TD targets built in |
| `batch_loss(rows)` | the normalized weighted batch loss the package's loop uses (`mini_batch_loss`, `_core.py:268`) |
| `settings` | the learner's high-level values (`lr`, `weight_decay`, `batch_size`, `max_epochs`, `patience`, `alpha`, `beta`), for the function to read or ignore |

Every row in `data` belongs to the training fold. A cross-fitted estimator passes only a fold's
training rows to `fit` (section 3.2 and the out-of-fold tests of section 4). Any split the
function makes for itself therefore stays inside the fold.

**Return value.** A `TrainingRecord` is stored as `training_record` and feeds `NetworkDiagnostics`.
`None` stores `training_record = None` and `n_epochs_ = best_epoch_ = None`, and the fold has no
entry in `network_diagnostics`. `_fit_joint_hazards` already skips a learner whose record is
`None` (`longitudinal/hazard.py:1721-1724`). Any other return value is refused.

**After it returns** the package moves the module to CPU and to `float32`, calls `eval()`, runs
the checks of section 3.7.4 (and on part C the probe of section 3.7.8), and extracts the state.

#### 3.7.6 Support labels

The docs already state the rule for non-default hyperparameters (section 3.3; `nuisance-learners.md`
"Neural-network learners"): such a fit leaves the configuration that the documented limits
measured, while the support key reads the configuration and not the learner, so the rows read it
as they read any user learner. That interval rests on cross-fitting and the stated product-rate
assumption (section 2.2), as the interval of any user learner does. This is the X129 policy: the
library tracks no nuisance learner (section 3.6). **Hooks are treated exactly as non-default
hyperparameters**:

- **Point slots (A).** A fit with `TorchMLPRegressor(module=..., train_fn=...)` reads the same row
  as the fit with a user's own scikit-learn learner in that slot: `T02.continuous` when
  cross-fitted. No label reads the learner's class, its hooks or its module.
- **Hazard (B).** `G32.competing` names no learner, so the same applies.
- **Joint (C).** The S-c row is keyed on `("joint_learner", "deep_ltmle")` (section 3.5), which
  reads neither hyperparameters nor hooks, so a hooked joint fit keeps the row (Eric's decision,
  section 3.7.12). The joint path is the library's estimator code, and the S-c row validates that
  code; the theory it rests on needs one property that a user module can break: each head must
  read only earlier tokens (section 2.3), or `Q̂_t` sees `Y_t`. The package therefore checks that
  property on every fitted module (the causality probe of section 3.7.8) instead of trusting it.
  The probe runs in `TDTransformer`'s own fit, and `_validate_joint_learner` accepts only an
  instance of `TDTransformer` itself, no subclass (section 3.5), so no object reaches the row
  without the probe. A user network enters only through `module=`.
- **Docs wording**, in "Neural-network learners": "A network built by `module=`, or trained by
  your own `optimizer=`, `lr_scheduler=`, `train_step=` or `train_fn=`, leaves the configuration
  the limits below measured, as a non-default setting does. Its label follows the same rows. The
  slot still estimates what it always does (the conditional mean, the class probabilities, the
  hazards or the sequential means), and a `train_fn` that minimizes another loss estimates
  something else. The targeting step then corrects only through the other nuisances."

#### 3.7.7 Fitted-object accessors

On every fitted torch learner (public, documented in the class docstrings):

| accessor | what it returns |
| --- | --- |
| `build_module()` (method) | a **new** `torch.nn.Module` on each call, holding the fitted weights: on the NumPy path the package's `nn.Sequential` rebuilt from `coefs_` and `intercepts_`, on the torch path the factory's module with `state_` loaded. It is in `eval()` mode. Changing it does not change the learner; the fitted learner stays immutable. Needs torch. A method, not a `module_` property, because it builds a new object and may raise `ImportError`, which would break `hasattr` and `getattr(x, name, default)` probes |
| `to_tensor(X, *, device=None)` | the learner's input map: the standardized `float32` tensor the module was trained on (on the transformer, the `TokenBatch` from `panel_tokens`), on `device` when given |
| `from_outputs(outputs)` | the learner's output map: the prediction (`predict` for the regressor, `predict_proba` for the classifier, `predict_hazards` for the hazard network). It accepts a tensor on any device and of any float dtype, or an array, and moves it to CPU `float64`. `learner.from_outputs(learner.build_module()(learner.to_tensor(X)))` equals the prediction to `float32` rounding on both paths: the NumPy forward is `float64`, and the user's call runs outside `fit_threads`, in one block, at torch's own thread count |
| `training_record` (existing property, `mlp.py:233`, `hazard.py:421`) | the `TrainingRecord`, or `None` after a `train_fn` that returned none. Its name does not change, and no `training_record_` alias is added |
| `optimizer_state_` | only with `keep_optimizer_state=True`: the optimizer's `state_dict` at the kept epoch, stored as NumPy and returned as tensors (needs torch). The package snapshots it with the best weights (`_core.py:416-420`), so it matches `build_module()`. With `validation_fraction=0` the loop keeps the last epoch (`_core.py:425-428`, `best_state is None`), and the snapshot is then taken at the end of training. It allows a warm restart: `opt = factory(params); opt.load_state_dict(learner.optimizer_state_)` |
| `spec_`, `state_` | on the torch path, what `build_module()` rebuilds from |
| input and output maps, as attributes | `x_centre_`, `x_scale_`, `y_centre_`, `y_scale_`, `classes_`, `empty_cells_` (existing NumPy attributes), listed as public in the docstrings so that a user exporting the module (`torch.save`, `torch.export`, ONNX) can fold them in; the docs give an example that wraps them around the module in an `nn.Sequential` |

`TrainingRecord`, `TrainingData`, `TrainStep`, `ModuleSpec`, `HazardSpec` and `JointSpec` are
exported from `cleverly.learners.torch`. `TrainingRecord` is internal to `_core` today. The docs
show the GPU inference route: `m = learner.build_module().to("cuda")`, then
`learner.from_outputs(m(learner.to_tensor(X, device="cuda")))`. This is not a high-level `device=`.

**Fold learners in cross-fitted fits.** Section 3.8 (PR K): with `keep_learners=True` every
estimator keeps each fold's fitted learner on the result, a torch learner among them, so
`result.fitted_learners["outcome"][k].build_module()` gives fold `k`'s trained network. The
hazard network (`LearnerKey("hazard")`) and the joint learner (`LearnerKey("joint")`) use the same
store, with no field of their own. The docs do not promise that refitting on
`result.nuisance.folds` reproduces a fold bitwise, because the fold learner's seed depends on the
path that cloned it (`seed_unset` call sites); the kept learner is the way to reach the fold's fit.

#### 3.7.8 Part C: `TDTransformer`

The same parameters and accessors, plus four things:

- **A public default module.** `TDTransformerModule(spec, generator, *, encoder=None)` is the
  package's own network: the token, type and node embeddings, a causal encoder and the three head
  groups, sized by `spec.d_model`, `spec.n_heads`, `spec.n_layers` and `spec.d_ff`. It is the
  module the default fit builds. It calls the encoder as `encoder(x, mask=attention_mask,
  is_causal=True)`, where `x` is `(b, S, d_model)` and `attention_mask` is the additive or boolean
  form of `TokenBatch.attention`, which is `nn.TransformerEncoder`'s signature; a user encoder
  receives the mask and should honour it, and the probe below is the backstop. A user replaces only
  the body with `module=lambda spec, g: TDTransformerModule(spec, g, encoder=MyEncoder(...))`,
  which keeps the package's embeddings and heads, or replaces everything with a module of their own
  that returns `JointHeads`. Because it subclasses `torch.nn.Module`, defining it imports torch, so
  it lives in a private `cleverly/learners/torch/_transformer_module.py` that imports torch at the
  top, and `cleverly.learners.torch` exports it through a module-level `__getattr__` that imports
  that module on first access. `import cleverly.learners.torch` therefore still works without
  torch, and a pickled module pickles by reference to the private module. The same route serves
  any other `nn.Module` the docs show as a public name.
- **The default initializes from the fit's generator.** `nn.TransformerEncoderLayer` and
  `nn.MultiheadAttention` initialize from torch's global generator, and their `dropout` defaults to
  0.1, which draws from it in training. The default module builds every submodule with
  `torch.nn.utils.skip_init` and re-initializes each weight from `generator`, as `linear_layer`
  does (`_core.py:157`), with `dropout=0.0`. So the default fit keeps section 3.2's claim: it
  neither reads nor moves the global generator. A user `encoder` built outside this runs under the
  `fork_rng` branch of section 3.7.3.
- **Multi-head outputs.** `JointHeads` (public dataclass) holds per-token outputs: `q` with shape
  `(b, S, R, K)` (the logits of each regimen and horizon), `treatment` with shape `(b, S)` and
  `censoring` with shape `(b, S)`, plus `hidden` with shape `(b, S, d_model)` when the module
  returns it. The package reads them at the positions in the heads table of section 2.3.
  `predict_heads(tokens, *, regimen_pass=None) -> JointHeads` returns them as NumPy, at every token,
  for the observed history or for one regimen's counterfactual pass. `predict_panel` (section 3.5)
  stays the reading the estimator uses. `cleverly.longitudinal.joint.panel_tokens(data)` is
  public, so a user can build the tokens of their own `LongitudinalData` and run a fold network
  from `result.fitted_learners["joint"]` (section 3.8) on them.
- **The causality probe.** It runs after every fit, whatever the hooks, default module included
  (a few forward passes per fold).
  - *Inputs only through the attention mask.* The module receives only the `TokenBatch` of section
    3.7.4: token values, fixed type and node indices, and the package-built `attention` tensor. No
    raw follow, event or censoring indicator reaches it. Under section 2.3 those indicators carry
    later outcomes (for an uncensored unit, whether `L_{t+1}` is visible is `1 − Y_t`), so a module
    that read them could learn `Y_t` at the `C_t` token.
  - *Every later field perturbed.* For each token position `s` that a head reads, the probe
    replaces every token value after `s` with a draw from the fit's generator, and flips at random
    every entry of `attention` whose query or key position is after `s` (keeping the shape and the
    entries at or before `s`), except the diagonal: every query row keeps its own entry visible, so
    no row is fully masked and no softmax returns `NaN`, which the value product would carry to
    position `s`. The outputs read at `s` must be unchanged to `1e-6` relative to the output scale
    (in `eval()` mode, under `no_grad`). The comparison reads only the outputs at `s`, and the
    probe refuses on any non-finite output or scale, so a `NaN` never reads as a pass. The type and node indices are fixed by the
    layout and carry no data, so they are not perturbed.
  - *Units by stratum.* The probe takes, from the fold's training units and with the fit's
    generator, at least two units with an event, two censored and two followed to the end under each
    regimen, when the fold has them, and fills to 16 units.
  - *Both passes.* It runs on the observed pass and on the counterfactual pass of each regimen,
    since the values the estimator reads come from the regimen pass, where `A_s` and `C_s` are
    overwritten.
  - *Other units (row independence).* A second perturbation replaces the tokens of the other
    units of the probe batch, and predicts each unit alone; the outputs of each unit must be
    unchanged to the same tolerance (section 3.7.4).
  - Refusal (`ValueError`): "The joint learner's output at the {kind} token of node {t} moved when
    a later token or its mask changed, so a head reads its own target. Give the module the causal
    attention mask it receives (`TDTransformerModule` uses it)." The row-independence failure
    raises the text of section 3.7.4.

`TrainingData.loss` on the transformer is the full joint loss of section 2.3: regimen pass,
detached TD targets, followers only, the `α` and `β` heads and observation weights. A `train_fn`
gets the right loss without rebuilding the regimen pass.

#### 3.7.9 Scope, staging and neutrality

| PR | ships | when |
| --- | --- | --- |
| **PR A (hooks)** | `_core.py`: the hook-aware `train` (with the default branch kept as the current code, line for line), `TrainingData`, `TrainStep`, `ModuleSpec`, `live_torch_object`, the fresh-tensor registry, the `fork_rng` wrapper, the optimizer, group and scheduler checks, the row-independence check; `mlp.py`: every parameter of section 3.7.1, the two prediction paths, the accessors; `_validate_learner` walks nested torch learners for live objects; the exports; the tests of section 3.7.10 (part A rows) and the docs of section 3.7.11 | in PR A (cleverly-tmle #927) before it merges, as commits on top of its reviewed head 3e31e7524, with their own implementation review in `impl-review-a.md`. The commits up to 3e31e7524 are not rewritten |
| **PR B** | none of this section; under `keep_learners=True` the hazard fit site files its fold networks in section 3.8's store | with part (b), section 3.4, after PR A merges; it does not wait for PR K, and whichever of B and K merges second adds the hazard site's filing (section 3.8) |
| **PR B′** | `HazardNetwork`'s access parameters, `HazardSpec`, the two prediction paths, the accessors and their tests (section 3.7.10, part B rows) | from main after A and B merge (not K), with its own implementation review (`impl-review-b-prime.md`) |
| **PR C** | `TDTransformer` built with the hooks from the start; `TDTransformerModule`, `JointSpec`, `JointHeads`, `predict_heads`, a public `panel_tokens`, the causality probe, the joint fit site's filing in section 3.8's store | with section 3.5, from main after A and B merge; it waits for neither B′ nor K, and whichever of C and K merges second adds the joint site's filing |

**Why PR A's hooks and B′ must leave the defaults bitwise unchanged.** The architecture invariant
"Option defaults keep the shipped code path" requires it of any new parameter, and PR A's hooks
touch shipped code that every fit calls (`_validate_learner`). The bitwise default also keeps the
documented limits' undated sentence "At the defaults" (sections 5.1, 5.2) true without an edit. A
moved default fit would only date that sentence (section 3.3) and would trigger no measurement.
Within PR A the MLP defaults have not shipped yet, so the torch-default parts 2 and 4 below
protect that docs sentence, not shipped behaviour. 3e31e7524 stands in for the commit S-a
measured because `git diff cab70c7e1 3e31e7524 -- src/cleverly/learners/torch
src/cleverly/learners/library.py` is empty. Every new parameter defaults to the shipped behaviour, and the default branch of `train` is the current loop
with the same torch calls in the same order: `AdamW(...)`, `randperm(generator=)`,
`zero_grad(set_to_none=True)`, `backward`, `step`. It is not refactored into
`optimizer.step(closure)`, even though that should be numerically identical.

**How it is proved.** No registered study fits an MLP or a hazard network (section 5; S-c fits
only the transformer, and comes after PR A), so the invariant's A/B replay of a torch study is not
available for PR A's hooks or B′. PR A's proof is against its own head before the hooks,
3e31e7524, within the same PR. The A side is the last pre-hook tree on the same `main` base as
the B side. 3e31e7524 already holds a merge of `origin/main` (0834ed8ce); if `main` is merged into
PR A again after 3e31e7524, the A side is 3e31e7524 merged with that same `main` commit (a scratch
merge in a worktree, never pushed), so that the `--rtol 0` replay compares the hooks alone, and
the PR body records both SHAs. Below, "3e31e7524" means that A side. The proof has four parts:

1. *The A/B replay for the shared edit.* PR A's hook commits change
   `learners/library.py:_validate_learner`, which
   every fit calls. The PR runs the invariant's exact command: under `OMP_NUM_THREADS=1
   OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, `python -m tests.canonical.replay_committed replay
   --all --replicates 20 --jobs 4 --write A` at 3e31e7524 (from a worktree, with the
   `PYTHONPATH` the tool's docstring gives) and `--write B` at PR A's head, then `compare A B --rtol
   0`. The new walk runs only when torch is imported, and no registered study imports it, so that
   pair exercises only the torch-absent branch. A second pair runs the same command with torch
   imported first in every process, loky workers included: a scratch directory holding a
   `sitecustomize.py` that runs `import torch` is put first on `PYTHONPATH` (an import in the
   parent alone would not reach the workers of `--jobs 4`), so the walk runs on every fit. Both outputs go into the PR body and `progress.md`. B′ changes no shared module
   outside the torch package and the hazard branch, and runs the replay over the registered
   hazard-path studies. When S-c is registered at B′'s base, B′'s proof also runs `replay --studies
   deep-ltmle-crossfit` A/B at `--rtol 0`, because S-c fits through `_core.py`, which the hazard
   hooks share.
2. *Plumbing (CI).* In `tests/unit/test_torch_hooks.py`, every new parameter written out at its
   default (`module=None, param_groups=None, optimizer=None, lr_scheduler=None,
   lr_scheduler_interval="epoch", train_step=None, train_fn=None, keep_optimizer_state=False,
   predict_batch_size=None`) gives an `np.array_equal` fit to the omitted form, on the regressor,
   binary, three-class, zero-weight, `validation_fraction=0` and `activation="relu"` fixtures, and
   (in B′) on the hazard network with an empty cell. The default learner's `get_params()` holds the
   new keys at those values, its `repr` is unchanged, and the support key and learner mapping of a
   default fit are unchanged (pinned on the sweep's `tmle_torch_mlp` kind). This is the pinned
   bitwise test of the hook-free path in CI: it compares within one environment. A committed hash
   of the predictions would fail on a PyTorch or BLAS rounding change, which the versions policy
   does not allow a test to do, so the comparison across commits is part 4's.
3. *Opt-in neutrality (CI).* `keep_optimizer_state=True` leaves the predictions `np.array_equal`
   to the defaults: the snapshot is a copy and draws nothing. (`predict_batch_size` does not apply
   to the NumPy path, section 3.7.1, so it has no neutrality test there.)
4. *Cross-commit witness (PR body, not CI).* For the torch defaults, which no registered study
   reads, a script kept in the plans repo (`rows/X94/neutrality.py`) fits the default learners on
   the plumbing fixtures and runs three cross-fitted `TMLE` fits (PR A) or three `LTMLE` hazard
   fits (B′) on fixed seeds, at the base (3e31e7524 for PR A, PR B's merge commit for B′) and at
   the PR head, in one
   environment, and compares the `sha256` of the predictions, estimates, SEs and influence curves.
   Like the replay tool, it records `cleverly.__file__`, the commit and the hash of `git diff HEAD`
   on each side, and refuses to compare one tree with itself.

No committed manifest records the torch modules' hashes (the S-a and S-b artifacts are not
committed, sections 5.1 and 5.2), so PR A's hooks and B′ add no row to
`tests/canonical/provenance-revisions.md`.

#### 3.7.10 Tests

All torch-marked, in `tests/unit/test_torch_hooks.py` (PR A, shared core), `test_torch_hazard_network.py`
(B′) and `test_torch_joint_learner.py` (C). Each hook has a nonzero
witness and a control.

| hook or claim | witness | control |
| --- | --- | --- |
| `module` | a spy factory counts its calls: one per fit, `n_folds` per slot in a cross-fitted `TMLE`, and one per inner fold plus one in a `SuperLearner`. A tanh network's predictions differ from the default's | a factory that rebuilds the default architecture from `linear_layer` with the given generator matches the default to `float32` rounding (torch path against NumPy path) |
| live instances refused | `module=nn.Linear(3, 1)`, `optimizer=SGD(...)` and `lr_scheduler=StepLR(...)` each raise the section 3.7.2 text from `TMLE.fit` with zero counted fits, at the top level and on a `TorchMLPRegressor` inside a `SuperLearner` library | `module=nn.Linear`, the class, passes the check (it is a factory) |
| fresh-tensor registry | a closure that caches one module fits fold 1 and is refused at fold 2; a factory that shares one `BatchNorm1d` submodule left in train mode is refused at fold 2 | a factory that returns a new module each call fits all 5 folds; a factory that shares one frozen `nn.Linear` (`requires_grad_(False)`) across five folds fits all five |
| row independence | a module with `x - x.mean(0, keepdim=True)` in `forward` is refused with the section 3.7.4 text, on the MLP and on the hazard network | a row-wise user module passes; the default architectures skip the check |
| out-of-fold with a user module | a `module` factory whose module copies its `state_dict()` into a test-held list on `eval()`, keyed by call order, records each fold's trained state: flipping a held-out row's target leaves that fold's recorded state bitwise equal | the same flip on a training row moves it |
| `param_groups` and `optimizer` | two groups with different `lr` move their layers by different amounts; an `SGD` subclass spy counts its `step` calls, which equal the non-empty batches times the epochs run; the predictions differ from AdamW's | `partial(AdamW, lr=3e-3, weight_decay=1e-4)` gives predictions `np.array_equal` to the default (the hook path shares the loop); a non-default `lr` beside `optimizer` is refused; an optimizer or a group built over another module's parameters is refused |
| `lr_scheduler` | `LambdaLR(lambda e: 0.0)` leaves the weights at the seeded initialization, while the default moves them; a `ReduceLROnPlateau` spy records the values it was stepped with, which equal `training_record.validation_loss`; with `lr_scheduler_interval="step"` a spy counts one step per non-empty batch | a spy at `"epoch"` counts `n_epochs` steps, including on the `validation_fraction=0` branch; `"step"` with `ReduceLROnPlateau` is refused |
| `train_step` | a step that zeroes the gradients before `optimizer.step()` (SGD without decay) leaves the weights at the initialization; a clipping step with `max_norm=1e-8` changes the predictions; `step.scheduler` is the built scheduler | a step that calls `optimizer.step(step.closure)` with AdamW gives predictions `np.array_equal` to the default |
| `train_fn` | a spy records `data.weights == sample_weight` (as `float32`), `data.train_rows` and `data.validation_rows` equal to `validation_split` at the same seed, and a draw from `generator` equal to a reference generator advanced past the default initialization. A function that does nothing gives predictions equal to the initialization. A returned `TrainingRecord` is stored, and `None` gives `training_record is None` and no `network_diagnostics` entry | with `train_fn`, a zero-weight row moves nothing through `data.batch_loss` and an up-weighted one moves the fit (mutation control: dropping the weights from `data.loss` fails); a non-finite parameter and `train_fn` beside `optimizer` are each refused; on the NumPy path a `train_fn` that registers a forward hook, or patches `forward`, is refused by the numeric check |
| seeding with hooks | a factory using `nn.Linear`'s own global-generator initialization gives bitwise-equal fits from one seed and different fits from two seeds; a global `torch.manual_seed` between the fits changes nothing; `torch.get_rng_state()` is equal before and after; the first draw of the forked global generator differs from the first draw of the fit's `generator` | mutation control: without the `fork_rng` wrapper, or with the seeding placed before the fork, the state check fails |
| device under `train_fn` | a `train_fn` that leaves the module in `float64`: the package restores `float32` in `state_` and the predictions agree to rounding; a spy on `torch.nn.Module.to`, monkeypatched for the test, records that the package moved the module to CPU before extracting | (CPU only in CI; the docs say the GPU route is untested) |
| accessors | `from_outputs(build_module()(to_tensor(X)))` equals the prediction to `float32` rounding on both paths; two `build_module()` calls return distinct objects, and zeroing one does not move `predict`; `from_outputs` accepts a `float64` tensor and an array | `optimizer_state_` at an overfitting fixture's best epoch has a `step` count equal to the steps up to `best_epoch_`, which differs from the last epoch's count |
| pickling | NumPy path: pickle and cloudpickle round-trip, and unpickling and prediction with torch hidden (`sys.modules` monkeypatch) work and are bitwise equal | torch path: with torch, the round-trip prediction is bitwise equal, with a lambda factory under cloudpickle; `cleverly.load()` of a saved result with a hooked learner, with torch hidden, raises an `ImportError` that names torch |
| `predict_batch_size` | on the torch path, a value of 7 and the default, set on one fitted learner, give predictions equal to `np.allclose(rtol=1e-5, atol=1e-6)` (not bitwise: BLAS may pick another kernel for another block size, which is rounding, not a defect; amended from `rtol=1e-12` after implementation review 6 of PR A, since the outputs are `float32` and chunking at 7 rows gave relative gaps up to `3.3e-7`) | a non-`None` value on the NumPy path is refused |
| support labels | a cross-fitted `TMLE` with `TorchMLPRegressor(module=f)`, alone and inside a `SuperLearner`, has the support key of the same fit with a `LogisticRegression` in that slot | the default `TorchMLPRegressor()` gives the same key |
| B′: hazard hooks | the `optimizer`, `module` and `train_fn` witnesses above on `fit_hazards`; a user module whose output does not reshape to `(b, T, J + 1)` is refused with both shapes | (a) a deliberate mutation that removes the prediction-time mask on the torch path gives a positive held-out hazard at an empty cell, which the shipped code gives as zero; (b) removing the training-time mask from `TrainingData.loss` changes the training loss on a fixture with a zero-weight event in an empty cell, the only kind of event `hazard_nll` drops (`hazard.py:91-94`) |
| C: causality probe, values | a user module with no causal mask (a plain `nn.TransformerEncoder` called without the mask) is refused with the probe text | `TDTransformerModule` passes, and so does a user `encoder` that keeps the mask |
| C: causality probe, masks and passes | a module that reads `attention[:, s + 1]` in its `q` head is refused; a module whose dependence on a later token appears only when `A_s` is overwritten (it compares the regimen-pass token with an observed copy it carries) is refused by the regimen-pass probe | `TDTransformerModule` passes with the masks perturbed (every perturbed output finite, since each query row keeps its own entry) and on every regimen pass; a module that returns `NaN` at `s` is refused, not passed; on a fold with events and censoring, the probe batch holds at least two units of each stratum |
| C: row independence | a module that mixes units across the batch axis is refused | `TDTransformerModule` passes |
| C: default initialization | a default fit leaves `torch.get_rng_state()` unchanged and two fits with one seed are bitwise equal under a global `torch.manual_seed` between them | mutation control: building the encoder without `skip_init` moves the global state and fails |
| C: heads | `predict_heads(...).q` read at the `C_t` positions equals `predict_panel`'s observed-pass `Q̂`, and with `regimen_pass=r` its regimen-pass `Q̂` | `encoder=` swaps only the body: the embedding and head parameter names in `state_` match the default's |

#### 3.7.11 Docs

- `docs/technical-reference/nuisance-learners.md`, "Neural-network learners": a subsection
  "Reaching the network" with the parameters of section 3.7.1, the factory rule and why (3.7.2),
  the guarantees and non-guarantees (3.7.3), the two prediction paths, row independence and
  pickling (3.7.4), the `train_fn` contract (3.7.5), the label paragraph of 3.7.6, the accessors
  and the export and GPU-inference examples (3.7.7); new rows in "The checks that exist" for
  `test_torch_hooks.py`. The "Measured limits" paragraphs (section 7) say "measured at the
  defaults, with no hook set".
- `docs/user-guide/methods-learners.md`: two worked examples. High level: SGD with a cosine
  schedule through `optimizer=` and `lr_scheduler=`. Low level: a `module=` factory and a
  `train_fn`, then `build_module()`, `to_tensor` and `from_outputs` after the fit.
- `docs/technical-reference/longitudinal-tmle.md`: under the hazard network, reaching the fold
  networks with `keep_learners=True` (section 3.8); in "The Deep LTMLE joint learner", `TDTransformerModule`, `JointHeads`, `predict_heads`,
  `panel_tokens`, the causality probe, and `fitted_learners["joint"]`.
- `docs/technical-reference/scope-and-refusals.md`: the refusals of sections 3.7.2, 3.7.4, 3.7.5
  and 3.7.8.
- `docs/api/learners.md`: the new public names. The `docs` job runs without torch and with `-W`,
  so autodoc cannot import `TDTransformerModule` (section 3.7.8). Its entry is hand-written (the
  signature and the docstring's summary), unless the docs config can mock torch for that page
  alone (`autodoc_mock_imports = ["torch"]` scoped to it), which the implementation checks first;
  the same applies to any other public `nn.Module`. `tests/docs_map.py`: no new module unless the
  hook code is split out of `_core.py`, and if it is, the module joins the torch learners' area.
- `docs/user-guide/run-time-and-memory.md`: a kept fold network's size (about 100 KB for the
  default `HazardNetwork`, section 3.8), the `optimizer_state_` cost (about twice the parameters for Adam), and the torch path's
  `predict_batch_size`.
- The S-c method-evidence page, "Limitations": "measured at the defaults, with no hook set; a
  hooked joint fit keeps the row because the causality probe enforces the causal reads the
  construction needs; the rate condition is the user's, as for any learner".

#### 3.7.12 Decisions (Eric, 2026-11-29)

- **Staging.** Eric's staging of 2026-11-29 put the MLP and core hooks in a follow-up PR A′. At
  the coordinator's request of 2026-11-30 they join PR A (cleverly-tmle #927) before it merges, as
  commits on top of its reviewed head 3e31e7524 with their own implementation review, and the
  neutrality proof is against 3e31e7524 (section 3.7.9). The hazard hooks stay in B′, after PR A
  and PR B merge. Part C is built with the hooks from the start.

- **No high-level `device=`.** CI cannot test a GPU and the reproducibility claim is CPU-only; a
  `train_fn` trains on any device, and `build_module()` with `to_tensor(X, device=...)` and
  `from_outputs` gives GPU inference.
- **Fold learners stay in X94** (coordinator, 2026-11-30, answering R6-m2): an estimator-wide
  `keep_learners=`, for every learner, ships as PR K before or alongside PR A (section 3.8). It
  subsumes the always-kept fold networks that PR B and PR C had, so one store serves every slot.
- **A hooked joint fit keeps the S-c row**, with the causality probe of section 3.7.8 (masks,
  strata, both passes, other units) enforcing the causal reads the construction needs, and
  `_validate_joint_learner` (section 3.5) making sure the probe runs.
- **`optimizer_state_` is opt-in** (`keep_optimizer_state=True`).
- **No loss options.** Each would change the function a slot estimates; `train_fn` remains the
  explicit route.

### 3.8 Fold learners on the result: `keep_learners=` (PR K)

Code read for this section: cleverly-tmle `main` @ 5f1555d56 (no file under `src/` differs from
bee56c35e); a bare `file:line` here is at that commit. Today no estimator keeps a fitted fold
learner (R6-m2, `impl-review-a.md`). `cross_fit_companion` (`estimators/_nuisance.py:1247`) fits
each fold in `run_fold` (`:1431`) under `map_parallel` and hands back predictions, companion
values, Super Learner diagnostics and a `MechanismFit`, never the model, "which a process pool
does not hand back" (`:1466`). Its `models=` keeps only the in-sample fit of a stacked equation
(`:1328`), and the longitudinal `keep_models=` (`longitudinal/sequential.py:1376`) keeps
in-sample mechanism models for the baselines. Both stay as they are. So a user cannot reach the
trained network, or any learner, of a cross-fitted fit, which is where Eric's requirement
(section 3.7) is met.

**Decided (Eric, 2026-11-30).** Learners are kept only under `keep_learners=True`, for every
learner, networks included. The default fit's memory, pickled size and code path then do not
depend on the learner's class, and a user who wants the networks passes one keyword. The library
tracks no nuisance learner (section 0), so the option adds no label.

**The option.** Every estimator that fits nuisance learners gains `keep_learners: bool = False`,
and `Runtime` gains `keep_learners: bool = False`, which the method API passes on as it passes
`n_jobs`. The constructors that declare it, each with its numpydoc entry: `TMLE.__init__`
(`tmle.py:1520`) and the subclasses that override `__init__` (`DRTMLE`, `drtmle.py:775`;
`AdaptiveIPTW`, `iptw.py`; the collaborative and drift constructors, `collaborative.py`,
`drift.py`; `CTMLE`, `ctmle.py`), `_SequentialEstimator.__init__`
(`longitudinal/estimator.py:5799`) for `LTMLE`, `SDR`, `IPSI`, `SurvivalDRTMLE` and the
baselines (`SequentialGComputation`, `SequentialIPW`, `ParametricGFormula`), and
`DoseResponseTMLE`, `EPEstimator` and `StructuralNestedMean`, which take it directly. That is
about 17 constructors; the implementation lists them in the PR body from a grep of `__init__`
signatures. A-TMLE has no estimator class: it is `fit_adaptive_tmle` (`atmle.py:1907`), reached
through `AdaptiveTMLEMethod`, so it takes the option as that function's keyword and through
`Runtime`. With the option on, each fold's fitted learner of every nuisance is kept, whatever the
learner: a scikit-learn estimator, a pipeline, a `SuperLearner`, a `ConstantFit` (the one-class
fold, `_nuisance.py:1496`), a torch learner. The package never reads a kept learner after the
fit, so keeping cannot change a result, and editing a kept learner changes nothing the result
reports. `ContinuousSurvivalTMLE` and `ContinuousLongitudinalTMLE` are not `TMLE` or
`_SequentialEstimator` subclasses and do not gain the parameter: their constructors raise
`TypeError` for it, and only the `Runtime` and method route refuses it (below).

**What is kept.** Every fit, on the analysis data or a fold of it, of a learner the estimator
resolves for a nuisance role: a configured learner field or an engine role that no field names
(the boundary tuner, `interventions/tuning.py:598-608`; a rule learner,
`interventions/_rule_learners.py:427`, `:445`). Not kept, and listed in the docs beside supplied
nuisances: the fits inside a learner's own `fit` (a Super Learner's candidates, `super_learner.py:409`
and `:518`; `ConstantDesignGuard`'s inner learner, `iptw.py:426`; a screener's internal fit), whose
kept outer learner holds them; package-internal smoothers and regressions that no learner field
configures (SurvivalDRTMLE's drift kernel smoother, `drift.py:369-392`; the policy-variance
regression, `longitudinal/policy_variance.py:395`; SurvivalCTMLE's main-term logistic treatment
and censoring mechanisms, fit by Newton's method, `collaborative.py:581-634`); A-TMLE's working
`basis` (`_working_basis.py:429`, inside `WorkingDictionary.fit`, `atmle.py:2235`), a feature
transformer that the working model reads, not a learner of a nuisance role; a `FittedPolicy`'s
`fit` (`interventions/fitted.py:230`, per fold at `regimen.py:1686` and
`_tuned_policies.py:968`), which is part of the intervention, not a nuisance; model-selection
fits that predict nothing the estimate uses (a Super Learner's inner-fold candidates, EP's size
step under `size="cv"`, below); and every fit of a refit, replicate, copy or post-fit check (see
"Nesting").

**Where they live and how they are indexed.** A new public module `cleverly/learners/kept.py`
(in the "nuisance learners" area of `tests/docs_map.py` by its `learners/*` glob), and an internal
`cleverly/learners/_keeping.py` that holds the filing machinery:

| name | what it is |
| --- | --- |
| `LearnerKey(nuisance, *, node=None, arm=None, level=None, regimen=None, cause=None, horizon=None, component=None, scope=None)` | frozen dataclass. `nuisance` is the name the fit's own diagnostics use for that nuisance (`"propensity"`, `"outcome"`, `"missingness"`, `"treatment_observation"`, `"intermediate"`, `"density"`, `"ratio"`, `"tuner"`, `"rule"`, DRTMLE's reduced regressions; A-TMLE's `"g"`, `"pi"`, `"pibar"`, `"theta"`, `"qt"`, `"q"`, `"delta"` (`atmle.py:1641-1681`); EP's `"ratio"` and `"final"` (`ep.py:524`, `:594`); longitudinally `"outcome"`, `"pseudo_outcome"`, `"treatment"`, `"censoring"`, `"competing"`, `"hazard"`, `"joint"`, and on `ParametricGFormula` the modelled variable). `node` to `horizon` are exactly the indices those diagnostics use, and the rest stay `None`. `component` names a dose component of a vector treatment, or `"cells"` for its cell classifier (`interventions/joint_density.py:1662`, `:1693`). `scope` tells apart two fits of one nuisance on the same rows, with the wording of the matching `planned_fits` scope (`"training-fold"` for the SDR and IPSI mechanisms fit on a fold's training rows, `estimator.py:7834-7848`) |
| `FoldFits` | a read-only mapping from fold label to fitted learner. Label `k` (`0, …, K − 1`): the learner was trained without fold `k` of the draw's `Folds` (on a subset of the other folds' rows for a nuisance fit on at-risk or observed rows). Label `(k, m)` with `k < m`: trained without folds `k` and `m` (`fit_inner_designs`, `fit_fold_mechanisms`, A-TMLE's fold pairs). With one fold (an in-sample fit) the only label is `0`. Label `"all"`: trained on every analysis row of a draw with two or more folds (a cross-fitted tuned regimen's θ_n tuner fit, `regimen.py:1616`; EP's ratio and final learners, `ep.py:524`, `:594`); a draw with one fold never uses it. `fits.folds` is the draw's `Folds`, and `fits.role` is the method field the learner came from (`"outcome_learner"`), or the engine role (`"tuner"`) |
| `FittedLearners` | a read-only `Mapping[LearnerKey, FoldFits]` for one draw. A string is accepted for a key when exactly one key has that `nuisance`, else `KeyError` lists the matching keys. `select(**fields)` filters; `candidates(key, fold)` returns a kept `SuperLearner`'s refitted candidates as `{name: learner}` from its own `learner_names_` and `fitted_learners_` (`learners/super_learner.py:402-417`), by class for a one-vs-rest multiclass ensemble, unwrapping a screening pipeline; `pickled_size()` is the gzip-free pickled size in bytes, computed on call (a saved artifact is compressed, `serialize.py:50`, and is usually smaller) |

`ConstantFit` gains `predict` and `predict_proba`, so a kept one-class fold predicts like any
other kept learner. The inner-fold candidate fits a Super Learner scores (`super_learner.py:518`)
are not kept: they predict nothing the estimator uses, and the kept ensemble's `cv_predictions_`
holds their out-of-fold predictions.

On the result: `NuisanceEstimates.fitted_learners` (point, per draw, so
`result.repeats[r].nuisance.fitted_learners`) and `LongitudinalRepeat.fitted_learners`
(`estimator.py:1918`), each `None` when nothing was kept. The reported fit's attribute
`fitted_learners` reads draw 0, as `fluctuations` and `initial_hazards` do, on each of
`TMLEResult`, `LongitudinalResult`, `AdaptiveTMLEResult` (`atmle_result.py:266`; A-TMLE's own
`Nuisances`, `atmle.py:770`, gains the per-draw field), `DoseResponseResult`
(`dose_response.py:404`), `EPFit` (`ep.py:1381`) and `StructuralNestedMeanResult`
(`structural.py:2305`). `CausalResult` (`study.py:276`) is a `Protocol`, so it gains the attribute
and every conforming class carries it; the continuous-time results return `None`. The name is not
`learners`, which `cleverly.plotting.learners` and the config's learner fields already use.

**Mechanism: two choke points, and no silent miss.** Two functions already sit on every path a
nuisance fit takes. `fit_learner` (`learners/_fitting.py:238`) fits every learner of the point,
longitudinal, density, ratio and rule paths: `fit_on_rows` (`_nuisance.py:1572`) calls it for
`cross_fit_companion`, `cross_fit_predictions` and DRTMLE's reduced loops, and
`fit_conditional_density` (`density.py:2105`), `classifier_ratio` (`density_ratio.py:213`),
A-TMLE's `_fit` (`atmle.py:1610`), EP (`ep.py:524`, `:594`), `ParametricGFormula`
(`gformula.py:926`, `:954`) and the rule learners call it directly. `map_parallel`
(`utils/parallel.py:130`) is the package's only route to a worker: no other module builds a
joblib `Parallel` or a thread or process pool (`survival/_chunked.py:124` goes through it too).
PR K files learners at the first and carries the filing state across the second, so a fit site
needs no return route of its own:

1. *Filing.* After `model.fit`, `fit_learner` calls `_keeping.file_fit(model)`. With no keeping
   frame (the default) that is one `ContextVar.get` returning `None`, and nothing else runs. Under
   a keeping frame, `file_fit` files the model under the frame's `LearnerKey` and fold label, and
   **raises** an internal `KeepingError` (a defect, not a refusal) when the frame has no
   `nuisance`, no role or no fold label, or when that key and label already hold a model. So
   under `keep_learners=True` a fit either is filed under a unique key and label or stops the fit;
   it cannot be dropped. `fit_learner` runs `model.fit` itself inside an "inside a learner" frame,
   so the fits a learner makes inside its own `fit` file nothing.

   *Inert at the default.* `file_fit`, `kept_as`, `held_out`, `in_sample`, `engine_fit` and
   `not_kept` each do one `ContextVar.get` and return at once when no store exists: no partition
   test, no field-conflict test and no `KeepingError` can run in a default fit, whatever path it
   takes. The fit-and-raise checks run only under `keep_learners=True`.
2. *Keys.* Each nuisance call site, in the estimator that knows the nuisance, wraps its call to a
   shared fitter in `kept_as(nuisance=…, role=…, node=…, …)`. Frames nest and merge (a vector
   density adds `component=` per dose inside the treatment's frame); a field set twice to
   different values raises `KeepingError`. About 60 sites, each one `with` line.
3. *Fold labels.* Each fold loop wraps a fold's fit in `held_out(k, folds)`, which accepts
   three kinds of split and raises `KeepingError` on any other:
   - the draw's `Folds` (equal assignment): appends `k`;
   - the draw's `Folds` tiled over stacked person-period rows, `Folds(np.tile(folds.assignment,
     count), folds.n_folds)` (every row of `assignment.reshape(-1, n)` equal to the draw's
     assignment): appends `k`, since fold `k` of the tiled split is fold `k` of the draw. The
     sites: the pooled hazards (`hazard.py:1691`, LTMLE's `hazard_pooling="pooled"`), the pooled
     censoring (`pooled_hazards.py:257`, `sequential.py:1807`) and the hazard-backward
     continuation hazards (`hazard_backward.py:829`);
   - `Folds.single(n)` on one fold's training rows: appends nothing, so its fit takes the outer
     loop's label.

   A fit on every analysis row of a cross-fitted draw is not in a fold loop: its site wraps it
   in `in_sample()`, which sets the label `"all"` (the tuner's θ_n fit, `regimen.py:1616`, and
   EP's ratio and final learners, `ep.py:524`, `:594`). In a draw with one fold `in_sample()`
   sets `0`, the same label a one-fold loop gives. The loops: `cross_fit_companion`'s `run_fold`;
   `fit_conditional_density` (`density.py:2168`, and its single-fold branch); `classifier_ratio`
   (`density_ratio.py:236`); DRTMLE's two reduced loops (`reduced.py:1195`, `:1329`); A-TMLE's
   fold loop and fold-pair loops (`atmle.py:2073-2110`); the outer-fold loops of SDR and IPSI
   (`sdr.py:501`, `:726`; `ipsi.py:569`), of `untargeted_fold_recursions`
   (`sequential.py:5662`, which serves SDR, the MSM, `msm.py:790`, and learned rules,
   `learned.py:951`) and of the hazard-backward path (`hazard_backward.py:1239`, `:1554`); the
   leave-two-out loops over `k` (`_nuisance.py:3774`, `:3816`, `:3945`), which append `k` around
   an inner call that appends `m`; the tuner's per-fold fits (`regimen.py:1627`); and the
   direct fold fits of `ParametricGFormula` and the rule learners. A loop that labels nothing
   makes its fits raise (no label), and an inner loop that omits its label under a labelled
   outer loop makes K fits collide (same label), so both defects stop the fixture fit in CI
   rather than drop or overwrite a learner.
4. *Workers.* `map_parallel` already runs every task, serial or parallel, through `run_recorded`
   (`_warnings.py:189`), which returns the task's warnings with its value for the parent to merge
   in task order. PR K extends that route. When the parent has a keeping frame, `map_parallel`
   passes a picklable copy of it (the key fields, the label so far, the draw's `Folds`, the mode,
   and the process id of this `map_parallel` caller, recorded at each call, so a pool nested in a
   loky worker compares against that worker) to each task; `run_recorded` opens it in the worker over a local
   collector and returns the collector's entries with the value; the parent merges them in task
   order, with the same collision check. Kept learners travel back as objects, through joblib's
   own return path, so the parent unpickles no bytes of its own. The serial path takes the same
   route, so the kept
   learners do not depend on `n_jobs` or on a backend set with `joblib.parallel_config`
   (`parallel.py:141-143`). No worker reads the parent's `ContextVar`: it reads the frame it was
   handed. With no frame the task gets `None` and the call is unchanged.
5. *Fits outside `fit_learner`.* These nuisance fits call `.fit` on a learner directly, or fit
   nothing for a one-class target, and each calls `file_fit` itself:
   `ParametricGFormula`'s GLM fits (`gformula.py:924`, `:933`, `:952`); the boundary tuner
   (`tuning.py:600`, `:608`), which files once even when it retries without weights; and the
   three one-class branches, which file a `ConstantFit` of their constant so that every fold of
   every nuisance has a kept learner: the cross-fit fold (`_nuisance.py:1353`),
   `ParametricGFormula`'s one-class response (`gformula.py:910-918`, `learner=None`) and a rule
   learner's one-class fold (`_rule_learners.py:441-444`, `FoldRule(loss, None, constant, …)`). They do not move into
   `fit_learner`, whose `note_learner_fit()` mark (`utils/random.py:44`) they do not make today.
   Parts B and C add two more, `_fit_joint_hazards` and the joint fit site, whose learners fit
   through `fit_hazards` and the joint learner's own method; each calls `file_fit` per fold.

**Coverage tests** (the gate that a new fit site cannot keep nothing):

- *Static fit sites.* `tests/unit/test_keep_learners_sites.py` walks the AST of `src/cleverly`
  and lists every call of a learner fit method: `fit`, `partial_fit`, `fit_transform`,
  `fit_predict`, and the fit methods of the learner protocols in `learners/_fitting.py`, read from
  the protocols (so PR B's `JointHazardLearner.fit_hazards` joins when PR B adds the protocol). A
  call passes when it is in `fit_learner`, or in a function that also calls `file_fit`, or in a
  committed allowlist of `(module, function)`, one line per entry with its reason (about 80
  entries, most of them the `estimator.fit(data)` calls of `study.py` and the post-fit tools).
  The categories are: inside a learner's own `fit`; an estimator's `fit`, which is not a
  learner fit; a refused engine (`survival/engine.py`, `cox.py:754`,
  `_longitudinal_nuisance.py:657`); a post-fit tool or check; a data generator in `validation/`
  or `datasets/` (`datasets/two_decisions.py:550`, `:557`); and the named not-kept fits of "What
  is kept" (A-TMLE's `basis`, `_working_basis.py:429`; `FittedPolicy.fit`,
  `interventions/fitted.py:230`; SurvivalCTMLE's Newton mechanisms). A new direct fit fails the
  test until it is filed or allowlisted with a reason.
- *Static workers.* The same file fails when any module other than `utils/parallel.py` imports
  `joblib.Parallel`, `concurrent.futures` or `multiprocessing`, constructs a
  `threading.Thread` (today `threading` serves only locks and `utils/phases.py`'s
  `threading.local`), or calls `contextvars.copy_context`, so no task can leave the parent except
  through `map_parallel` and none re-enters the parent's context. The one copy today,
  `survival/_chunked.py:107`, sits in a refused engine and is allowlisted with that reason.
- *Every estimator, every nuisance, every fold.* `tests/unit/test_keep_learners.py` parametrizes
  over every estimator that takes `keep_learners` (the list in the test). A meta-check enumerates
  the method registry, every `EstimationMethod` that fits learners (so `AdaptiveTMLEMethod` and
  EP, which no `__all__` lists, are seen), together with the public estimator classes, and fails
  when one is neither listed nor in the refused set. Each
  fits on a small fixture (`n ≤ 400`, `n_folds=3`, `repeats=2`) with `keep_learners=True` at
  `n_jobs=1` and `n_jobs=2`, and asserts: (a) every nuisance row of
  `study.diagnostics.nuisance_models()` has a kept `FoldFits` under its key, with every label of
  the draw's `Folds` (every `(k, m)` pair for a leave-two-out nuisance, `"all"` for an every-row
  fit), in every draw, a one-class fold holding its `ConstantFit`; (b) per role, the kept fits
  that are not `ConstantFit`, over all draws, equal the exact rows of `planned_fits()`
  (`_planned_fits.py:65`, `n_bootstrap=0`; `count_cross_fit` skips a constant fold, `:712`, as
  `ParametricGFormula`'s counter does, `gformula.py:1484`), lie between `min_fits` and `fits` for
  an upper row, count a boundary tuner retried without weights as one kept fit against the two
  attempts of `sample_weight_attempts` (`_planned_fits.py:1146-1180`), and leave out the
  not-kept scopes ("EP size step's inner TMLE, per outer fold" and "EP final learner at each
  size, per outer fold", `ep.py:1799`, `:1805`); (c) the `n_jobs=1` and `n_jobs=2` stores have
  the same keys and labels. The fixtures include `outcome_by_arm=True`, missingness, a one-class
  fold (point, `ParametricGFormula` and rule learner), a vector treatment, an SDR and IPSI fit
  (cross-fitted and training-fold mechanisms), the MSM and learned-rule paths, the
  hazard-backward path, a pooled-hazard LTMLE, a pooled-censoring fit, a cross-fitted tuned
  regimen, EP with a declared final learner and with `size="cv"`, and a SurvivalCTMLE.
- *Time budget.* The parametrized coverage, plumbing and opt-in rows together take at most
  90 s of the fast suite on one CI worker (`n ≤ 400`, `n_folds=3`, Super Learners of two
  candidates). The loky rows share one `xdist_group("keep-learners-loky")`, so that
  `--dist loadgroup` runs them on one worker.

**Nesting.** One rule: only the outermost fit creates a store, and every fit inside it says how it
relates to it.

- The store is opened at one entry point, not by each class's `fit`: the base classes' public
  `fit` (`TMLE`, `_SequentialEstimator`, and the `fit` of `DoseResponseTMLE`, `EPEstimator` and
  `StructuralNestedMean`), `fit_adaptive_tmle`, and the method API, through one wrapper in
  `_keeping`. The frame records the estimator it was opened for, and a subclass override that
  calls `super().fit` on the same object (`IPSI.fit`, `estimator.py:10987`, and the like) passes
  through it. With `keep_learners=True` the wrapper opens a store, and a draw frame per draw that
  records the draw's `Folds`. With `keep_learners=False` it opens nothing, so the default fit is
  unchanged.
- An *engine* fit, whose nuisances are the outer estimator's, runs under `engine_fit(scope)`.
  It writes into the outer store's draw, under `scope` (none when its nuisances are the outer
  estimator's own), and ignores its own `keep_learners`. The only engine fit is EP's inner TMLE
  (`ep.py:1580-1583`), which does not forward the option and does not need to. EP's outer `fit`
  opens the store before the inner TMLE draws its `Folds`, so the first engine fit of a draw
  sets the draw's `Folds` when the draw has none, and every later engine fit must match them,
  else `KeepingError`. `DoseResponseTMLE._engine` (`dose_response.py:1363-1376`) builds a `TMLE`
  only for its helpers (`_prepare`, `_folds`, `_scaler`, `_resolve_learner`) and never fits it;
  `_fit_prepared` calls `fit_nuisances` itself (`:1557`), so its sites are ordinary sites of the
  outer store.
- A *refit, replicate or copy* runs under `not_kept(reason)` and is built with
  `keep_learners=False`: the cluster jackknife's `copy.copy(self)` (`tmle.py:4091`, and
  `longitudinal/estimator.py:6117`), `_replicate_estimator()` (`estimator.py:8870`) and the point
  bootstrap's replicates (`inference/bootstrap.py:744`), the frequency replicate
  (`estimator.py:8851`), and every post-fit tool or check that refits (`refute`, simulated
  confounding, plasmode, `stability`, `targeting_curve`, and StructuralNestedMean's
  `check_model`, `structural.py:2561`, `:2675`, whose structural refits and nonparametric LTMLE,
  `:2781`, `:2786-2805`, run on the result after the fit). The frame reaches
  their workers through `map_parallel` like any other. A fit under `not_kept` keeps nothing and
  allocates no store, so the jackknife at `n_jobs=1` holds one store, not one per cluster, and
  `n_bootstrap=199` keeps the reported fit's learners only. A replay that reuses a draw
  (`truncation_curve`) shares the draw's store by reference.
- An estimator `fit` that starts under a store with neither frame raises `KeepingError`, so an
  unmarked nested fit fails the fixture fit rather than open a store of its own or write into the
  outer one unscoped. A fit inside a learner's own `fit` (a user learner that runs an estimator)
  is under the "inside a learner" frame and keeps nothing.
- *Model selection keeps nothing.* `EPEstimator(size="cv")` runs its size step (an inner TMLE
  per outer fold on that fold's training rows, with inner folds of its own, and the final
  learner at each size per outer fold, `ep.py:1779-1805`) under `not_kept("EP size selection")`,
  like a Super Learner's inner-fold candidates. The outer nuisances and the chosen size's final
  learner (label `"all"`) are kept, so no inner fold needs a label.

**Save, load and pickling.** The store pickles with the result (cloudpickle,
`estimators/serialize.py:40`); the version contract is `VersionMismatchWarning` only. When a
task runs in another process than its `map_parallel` caller (step 4 compares the caller's
process id, not the outermost fit's), it runs a `cloudpickle.dumps` test on each kept learner
before returning it, which costs one extra serialization per kept learner under a process
backend; the learner itself travels back as an object. A learner that fails the test is refused
there:
"`keep_learners=True` returns each fold's fitted learner from its worker process, and the fitted
{cls} cannot be pickled: {exc}. Fit with `n_jobs=1`, or without `keep_learners`." (`save()` of
such a result fails too, and the docs say so). `cleverly.load()` and `loads()` turn a
`ModuleNotFoundError` raised while unpickling into an `ImportError` that names the missing module
and says that a learner the result holds needs it; when the result's store is non-empty the text
adds that its fitted learners are kept. Results already pickle the config's unfitted learners, so
the translation serves results without the option too. This replaces section 3.7.4's
torch-specific text with one rule for every library.

**Memory.** No memory guard counts kept learners, and PR K adds no term. The longitudinal guard
(`_memory_guard.py`) holds no library size and no per-node training rows in `FitCounts`
(`:143-200`), and the dominant kept state (forests, `fitted_learners_`, a KNN's training rows) is
not a function of counts, so a term would be neither exact nor a useful bound. The guards that
exist are unchanged: the longitudinal guard, `DoseResponseTMLE`'s `max_memory_bytes`, and
`fit_conditional_density`'s refusal of an oversized long table. The docs give the rule of thumb
(draws × folds × kept nuisances × one fitted learner, a Super Learner holding its library and
`cv_predictions_`) and `pickled_size()`. `tests/memory_budget.py`: the PR K tests fit at
`n ≤ 2,000` and stay under `LIMIT_MIB`, so `HEAVY` gains no entry.

**Refusals** (`MethodConfigurationError` before any learner, counted fits zero), for compositions
that are well posed but not built:

- `CTMLE`: "`keep_learners=True` is not available on CTMLE: its collaborative search fits a
  treatment mechanism per candidate covariate set on selection splits of its own, which the kept
  keys and fold labels cannot name. Fit without `keep_learners`; `result.ctmle_selection`
  records the candidate the search chose, and the selected mechanism is fit on the analysis
  sample." Its candidate fits do reach `fit_learner` (`ctmle.py:4484`, `:4501`, `:4516`), but
  `LearnerKey` has no candidate field, and the selection splits build
  `Folds(assignment, inner.n_folds + 1)` (`ctmle.py:3339`, `:5261`), which `held_out` would
  refuse. A candidate field and selection-split labels are a later row.
- `SurvivalCTMLE` is supported, not refused. Its treatment and censoring mechanisms are the
  package-internal Newton fits of "What is kept" (it refuses `treatment_learner=` and
  `censoring_learner=`, `collaborative.py:278`), and its one learner, `outcome_learner`, is fit
  once on the full data or out of fold at `n_folds ≥ 2` through the LTMLE path
  (`collaborative.py:1632-1636`), whose sites are keyed.
- `ContinuousSurvivalTMLE` and `ContinuousLongitudinalTMLE`, through `Runtime(keep_learners=True)`
  and the method route: "{cls} fits its nuisances in the continuous-time survival engine, which
  does not keep fold learners yet. Fit without `keep_learners`." The engine fits outside every
  shared loop (`survival/engine.py:390-404`, `cox.py:754`, `_longitudinal_nuisance.py:452`).
  Their constructors raise `TypeError` for the keyword, as for any keyword they do not take.

A nuisance the user supplies (a known propensity, a fitted array) has no key, which is not a
refusal; the docs say so. If an estimator's coverage row cannot be made green within PR K, it
joins this list by name with its own text, and lifting it is a later row; PR K never ships an
estimator that keeps some of its learners.

**Parts B and C use the same store.** Under `keep_learners=True`, `_fit_joint_hazards` files each
fold's network with `file_fit` under `LearnerKey("hazard")` (one network for every node and
cause; the classifier path keys `("hazard", node=t, cause=j)` through `fit_learner`), and the
joint path files each fold's `TDTransformer` under `LearnerKey("joint")`. Neither part adds a field
of its own. So a network is kept only when asked, like every other learner, and a 5-fold default
`HazardNetwork` result pays its about 0.5 MB (about 100 KB per fold network as NumPy) only then.
Neither part waits for PR K: whichever of B and K merges second adds the hazard site's `file_fit`
and its label, and whichever of C and K merges second adds the joint site's; the static test of
PR K then fails a merged B or C site that files nothing.

**Labels.** None. The option is not in any support key or `options` tuple, and no label reads it:
the library tracks no nuisance learner (section 0). It enters provenance and the assessment cache
key only when `True`, so a cached fit without learners never answers a keeping request, and every
default key and provenance record is unchanged. Plots and assessment operations read the result,
not the store, and are unchanged.

**Neutrality** (the invariant "Option defaults keep the shipped code path"). It rests on the
frames being inert at the default (step 1), which the plumbing row checks on the coverage
fixtures, the pooled-hazard, tiled-fold and every-row fits among them:

1. *A/B replay.* PR K changes shared code that every fit calls (`fit_learner`, `map_parallel`,
   `run_recorded` and the fold loops), so it runs the invariant's exact command,
   `replay --all --replicates 20 --jobs 4` under one thread per BLAS, at its `main` base and at
   its head, and `compare A B --rtol 0`. No registered study sets the option, so this proves the
   default path. No torch import is needed: PR K touches no torch module. The output goes into
   the PR body and `progress.md`. PR K edits no container or R runner, so
   `tests/canonical/provenance-revisions.md` gains no row.
2. *Plumbing (CI).* For every estimator in the coverage list, `keep_learners=False` written out
   gives estimates, SEs, influence curves and diagnostics `np.array_equal` to the omitted form, and
   the same support key, provenance record and cache key, through the estimator and through
   `Runtime` (small `n`, fast suite).
3. *Opt-in neutrality (CI).* `keep_learners=True` against `False` for every estimator in the
   coverage list, at `n_jobs=1` and `n_jobs=2`: every reported number `np.array_equal`, since the
   store is write-only and keeping draws no random numbers (`fit_learner` already returns a fresh
   clone per fold, `_fitting.py:261`).

**Tests** (`tests/unit/test_keep_learners.py` and `test_keep_learners_sites.py`, fast suite;
the coverage tests above, and):

| claim | witness | control |
| --- | --- | --- |
| right model per fold | for every key of a cross-fitted TMLE (with `outcome_by_arm=True`, missingness and a Super Learner), a DRTMLE with inner designs, an `AdaptiveIPTW` with leave-two-folds-out mechanisms, an A-TMLE, an LTMLE with censoring, an SDR and an IPSI (both mechanism scopes), the hazard-backward path and a vector treatment, fold `k`'s learner predicts fold `k`'s held-out rows equal to the stitched nuisance (`np.array_equal` at `n_jobs=1` under `thread_limit`, `rtol=1e-12` at `n_jobs=2`) | deliberate mutation: filing fold `k`'s model under `k + 1` fails it |
| no silent miss | a fit under a keeping frame with no key, or with no label, raises `KeepingError`; two fits under one key and label raise it | mutations: a site with its `kept_as` removed, an outer-fold loop with its `held_out` removed, and the SDR training-fold site without its `scope`, each fail the fixture fit |
| workers | the store is the same at `n_jobs=1`, `n_jobs=2` under loky and under `joblib.parallel_config("threading")` | a `map_parallel` that drops the frame (mutation) fails the `n_jobs=2` rows |
| tiled and every-row labels | a pooled-hazard LTMLE's and a pooled-censoring fit's kept learner `k` predicts fold `k`'s stacked held-out rows as stitched; the tuner's θ_n fit and EP's final learner are kept under `"all"` | a tiled `Folds` whose blocks differ from the draw's raises `KeepingError` (mutation) |
| fold isolation | flipping a held-out row's target leaves that fold's kept learner's coefficients bitwise equal | the same flip on a training row moves them |
| Super Learner | `candidates(key, k)` names equal `learner_names_`, and each candidate's prediction combined by `coef_` gives the ensemble's | a one-class fold keeps a `ConstantFit`, whose `predict_proba` gives the stitched constant |
| nesting | EP keeps its inner TMLE's nuisances under the outer keys, and `size="cv"` keeps the outer nuisances and the chosen final learner (`"all"`) only; `DoseResponseTMLE` keeps its own sites; an `IPSI.fit` through `super().fit` opens one store; an unmarked nested `fit` raises `KeepingError` | the jackknife at `n_jobs=1`, `n_bootstrap=5`, `refute` and StructuralNestedMean's `check_model` on a keeping result open no store beyond the reported fit's (a store counter in `_keeping`); without `not_kept` a replicate's store appears (mutation) |
| save and load | `save()`/`load()` round-trip predicts bitwise; a kept learner from a test module removed from `sys.modules` raises the `ImportError` naming it, with the "fitted learners are kept" clause | a default result whose config learner's module is removed raises the text without that clause |
| refusals | each text above, with zero counted fits; an unpicklable fitted learner at `n_jobs=2` (loky) raises the text above | the same learner at `n_jobs=1` and under the threading backend keeps |
| B (torch), in PR B or PR K, whichever merges second | `result.fitted_learners["hazard"][k].predict_hazards` on fold `k`'s held-out rows equals the stitched hazards bitwise, `K` of them and one for `n_folds=1` | the classifier path keys `("hazard", node, cause)` and has no `("hazard")` key |
| C (torch), in PR C or PR K, whichever merges second | `result.fitted_learners["joint"][k]` predicts fold `k`'s held-out rows as stitched | the seam stub test of section 4 is unchanged |

The result-level control of R6-m3 (`load()` of a result holding a hooked torch learner, torch
hidden) lands with whichever of PR A and PR K merges second.

**Docs.** `docs/technical-reference/nuisance-learners.md`: a section "Fitted learners on the
result" (the option, the keys, fold labels and scopes, the Super Learner candidates, what is not
kept: supplied nuisances, fits inside a learner, model selection (EP's size step), the
package-internal fits (SurvivalDRTMLE's drift kernel smoother, the policy-variance regression,
SurvivalCTMLE's logistic mechanisms), A-TMLE's working `basis` and a `FittedPolicy`; the `"all"`
label; repeats, bootstrap and refits, save and load, the refusals), and
"Reaching the network" (section 3.7.11) points to it in place of "No estimator keeps its fitted
fold learners"; `docs/user-guide/methods-learners.md`: one worked example on a named fixture (a
cross-fitted binary-treatment TMLE with `outcome_by_arm=False` and no intermediate levels, so
`fitted_learners["outcome"][0]` names one key), then `build_module()` on a torch learner;
`docs/user-guide/settings.md`: the option and `Runtime(keep_learners=)`;
`docs/user-guide/run-time-and-memory.md`: the cost, the rule of thumb and `pickled_size()`, and
that no guard counts kept learners; `docs/technical-reference/scope-and-refusals.md`: the
refusals; `docs/api/learners.md` and `docs/api/results-assessment.md`: the new names and
attributes. The X94 roadmap section names the option.

**What is kept, and the split into K1 and K2 (2026-11-30, from the implementation).** The store keeps
only the fits whose predictions enter the estimator. Fits that exist only to select run under
`not_kept(reason)`: the learned rule's inner cross-fit, the EP-loss rule's per-size fits (the final
learner at the selected size is kept), the tuned cap's preflight, bootstrap and jackknife refits, and
Super Learner's internal CV. The per-stratum tuners are filed with a `stratum` field on `LearnerKey`.
Coverage test (b) excludes exactly the `not_kept` frames, and a static check requires each to carry a
reason string. The longitudinal family has about 200 fit sites, which puts the whole of PR K near
4,300 lines. PR K therefore ships as two PRs:
- **K1**, the point family: TMLE and its variants, A-TMLE, EP, DoseResponse, SNM, and `Runtime`.
  Every other estimator refuses `keep_learners=True` with an IMPLEMENTATION_GAP message that names
  the later release. K1 goes on the row branch after PR A merged, before PR B.
- **K2**, the longitudinal family, follows K1 on its own PR.

The size estimate below is for the whole option.

**Size.** About 2,700 changed lines: 1,400 to 1,800 in `src/` (`kept.py` 300; `_keeping.py`, the
`fit_learner`, `map_parallel` and `run_recorded` changes and `ConstantFit`'s methods 280, with the
tiled-fold test and `in_sample`; the `kept_as` frames at about 60 sites, the `held_out` frames in
about 25 loops and the one-class filings 450; the nesting
frames and the replica constructors 120; about 17 constructors and A-TMLE's keyword with their numpydoc entries and
`Runtime` 220; the attribute on six result classes and `CausalResult` 80; load, the pickling
check and the refusal 100), about 1,000 of tests (the two static tests and their one-line
allowlist 150, the parametrized
coverage, plumbing and opt-in tests 400, the rest of the table 450) and 250 of docs. One
implementation review (`impl-review-k.md`), which reads the static allowlist line by line; no
study.

## 4. Tests

All torch tests carry the `torch` marker and run in the `torch-tests` CI job; the refusal tests that
need no torch run in the fast suite everywhere. The access hooks' tests are in section 3.7.10.
These tests, with the documented limits of sections 5.1 and 5.2, are what ship parts (a) and (b);
no study gates them.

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
- the validation split reads only the rows passed to `fit`: in a cross-fitted fit, flipping a
  held-out row's target leaves that fold's fitted weights bitwise equal. A point fit keeps no fold
  learner (section 3.7.7), so the test records each fold's fitted `coefs_` through a test-only
  subclass whose `fit` appends them to a list held by the test, keyed by call order;
- early stopping: on a fixture that overfits (pure-noise target, wide net) `best_epoch_ <
  n_epochs_`, `best_epoch_` is the argmin of the validation losses, and `n_epochs_ − best_epoch_`
  equals `patience`;
- classifier: `predict_proba` rows sum to one, `classes_` order, a three-class target, a single
  class;
- exact-law witness: on `Q(x) = x_1 x_2 + cos(π x_3)`, the fitted regressor's L2 error at
  n = 4,000 is below 0.2 times the main-terms linear fit's error;
- integration: cross-fitted `TMLE` with both MLP learners and `LTMLE` with an MLP censoring
  learner run, and a `SuperLearner` with an MLP candidate fits and lists it;
- support: a cross-fitted MLP fit keeps `T02.continuous`, and an MLP fit has the support key of
  the same fit with a scikit-learn learner in that slot (no network qualifier, section 3.6);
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
- integration with `targeting="iterative"` and `"one_step"`, a two-cause panel, `node_bounds`,
  `ratio_trim=` (its `InitialHazards` equal to the untrimmed fit's, section 1), a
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
- the readers of `regression_target` (section 2.2: it reaches no estimate or SE, only
  `constant_nodes`, `boundary_cells` and the nuisance-loss diagnostic). Mutation controls in the
  test, never in `src/`:
  - **boundary reading.** `constant_target` reads only a 0/1 target, which on the joint path is
    the horizon node (`Z = Y_k`). X1 and X2 below leave that target alone, so the control there
    is X0, which composes the horizon target from the regimen-pass `Q̂_k` instead of `Y_k`.
    `constant_nodes` and `boundary_cells` call `constant_target` over the whole sample
    (`sequential.py:4557-4624` on `origin/main`), so a fold with no horizon event sets only
    `constant_folds` and leaves the reading empty with or without X0. The panel is therefore one
    on which no follower has the event at the horizon (`Y_k ≡ 0` on `trained_on`): the unmutated
    fit flags node `k` in the pinned boundary reading (witness), and X0 loses the flag;
  - **nuisance-loss diagnostic.** X1 composes `regression_target` from the observed pass's
    `Q̂_{t+1}` instead of the regimen pass; X2 composes it from node `t + 2`'s regimen-pass
    prediction (interior nodes only). On a panel with followers who leave the regimen or are
    censored at `t + 1`, each changes the interior nodes' loss in `nuisance_models` (witness),
    and the unmutated loss equals the loss recomputed from the stitched arrays;
- seam: a stub returns the shipped untargeted fold recursion's predictions and the shipped
  `Mechanism`'s factors, the factors in the heads' own convention (`P(A_t = 1 ∣ H_t)` for
  treatment, `P(C_t = 0)` for censoring) at the heads' read positions. It reaches the estimator by
  monkeypatching, in the test, the per-fold network call inside `joint_fold_fits` (not through
  `joint_learner=`, whose validator refuses a stub, section 3.5), so the stub's output passes
  through the stitching, the `1 − ĉ` flip and the read positions. `LTMLE(joint_learner=
  TDTransformer())` with the patch then reproduces `LTMLE(outcome_learner=...)` estimates and
  influence curves to `rtol=1e-12` (the stub is a test double, not shipped). Mutation control:
  dropping the `1 − ĉ` flip, or reading the treatment head one token late, breaks the
  reproduction;
- stub witness of the X mutations (S-c's design test, section 5.3): the seam stub above gains an
  observed-pass model, so that each mutation has something to read. For X1′ it is a fold
  regression over every at-risk observed row with `A_t` and `C_t` as covariates; for X2′ it is
  node `t + 1`'s regression evaluated at the regimen on every at-risk row at `t`. On one fixed
  n = 50,000, T = 5 panel under M's treatment factor, the mutated and unmutated fits are
  deterministic, and the witness passes when each mutation moves every target's estimate by more
  than `1e-8`. It is a fast-suite test (the `slow` marker holds only the notebooks' refit
  cells), so the declaration records its measured seconds for the cross-fitted n = 50,000,
  T = 5 fits, and they must stay inside the `tests/ci-budget.json` cap of one unit;
- validator: `joint_learner=` refuses a non-`TDTransformer` object with `fit_panel` and
  `predict_panel`, a `TDTransformer` subclass that overrides either, and a subclass that overrides
  only the causality probe (mutation control: a method-identity check passes it), each with the
  section 3.5 text and zero counted fits; a `TDTransformer(module=f)` passes;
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

**What studies this row runs, and why.** Under the policy of section 0, no study certifies a
learner, and the library does not track the MLP or hazard-network defaults (section 0). The S-a
run and the S-b re-pilot measured them once. Their numbers go into the documented limits as a
dated observation of that measurement (sections 5.1, 5.2, 7), and parts (a) and (b) need no
study, now or after a later change of default. The joint path of part (c) is
estimator code shaped like a learner (kind 3: it fills `StitchedInitial`, builds regression targets
from the network, overrides the fold constants and runs its own regimen pass), so it keeps its
support-key option and is validated by a reduced S-c (section 5.3). The standing study rule
(`guide/decisions.md`, 2026-11-29) applies to S-c: an estimator study fits a correctly specified
arm, which isolates the estimator, and, where the claim covers adaptive fits, a default arm. No
study of this row is a learner study.

S-c is a Python study, run on cloud runners (section 5.4). It is declared, then design reviewed
(Opus medium) before any run. The sizes below are planning estimates; the declaration fixes them
from a pilot and a smoke, and the design test computes every pass probability, the mutation
controls' paired shifts and power from the pilot's paired draws, and the positivity budgets of the
declared and the wrong treatment factors.

**Red-cell reading for S-c (declared before the run).** The reading is guide/studies.md "Red
cells". A red gated J or K row is a finite-sample red only when the 99% interval of its SE ratio
contains 1, the upper end of its coverage interval is at or above 0.95, and the diagnosis (paired
arms on fresh seeds: first K0 against K, which tells a law that is hard for the shipped pooled
targeting at this n from a seam defect; then K against J; then the network's L2 error on the same
draws) finds no defect;
it then goes to `reporting` with an owner in the roadmap's Red-cell owners table. The declaration
adds the guide's conservative reading only if the pilot's diagnosis places a departure on the
conservative side with no defect found. Any other red row is a defect suspect, and PR C does not
merge. No reading registers a learner-named row.

### 5.0 The cleverly-tmle branches this row keeps

The documented limits of sections 5.1 and 5.2 cite commits, so those commits must stay reachable
after the row closes. `close-row` deletes `rows/X94/`, which is what protects a branch named only
there, and the weekly `branch-hygiene` job would then delete it; its archive ref
(`refs/archive/branches/...`) is not fetched by clones (`guide/process.md`, "Branches"). Each kept
branch therefore gets a line in plans `tools/branch-keep.txt`, the guide's mechanism for a branch no
open row owns, added in the plans PR that lands with PR A, and is never rebased:

| branch | tip | holds | keep-list reason | state |
| --- | --- | --- | --- | --- |
| `claude/x94-sa-run` | cab70c7e1 | the S-a declared run, with the re-pilot 90d2db477 and its diagnosis 232c9fbb9 as ancestors | "X94 MLP limits cite cab70c7e1, 90d2db477 and 232c9fbb9" | pushed |
| `claude/x94-sb-pilot` | 70ab4d766 | `x94-part-b` as it stands: part B's reviewed code, the S-b re-pilot f9288dbae and the diagnosis 150500821 | "X94 HazardNetwork limits cite f9288dbae and 150500821" | pushed 2026-11-30 (Eric approved); a git bundle copy is at `/mnt/project-files/x94/x94-part-b-70ab4d766.bundle` |

PR B is rebased on a separate branch (section 8), so the rebase rewrites none of the cited commits,
and PR B's squash merge and branch deletion touch only that branch. The docs and section 5.2 cite
"`claude/x94-sb-pilot` f9288dbae (re-pilot), 150500821 (diagnosis)". A tag in cleverly-tmle (as
`rm18-slopes-declaration` is kept) would serve as well and outlive the keep list; the plan uses the
keep list unless Eric prefers tags.

### 5.1 S-a `torch-mlp-learners`: run, not registered

**What ran.** The declared run finished at cleverly-tmle cab70c7e1 (branch `claude/x94-sa-run`),
on its declared law (`tests/studies/_torch_mlp_law.py` at cab70c7e1): `W ∈ R^6` uniform on `[-1, 1]`, `f(W) = W_4² − 1/3`, a shared `f` in the
propensity and the effect modifier, truth `ψ_0 = 0.5`, n = 2,000, cross-fitted
`TMLE(n_folds=5, q_bounds=(−5, 6.5))` with `TorchMLPRegressor()` and `TorchMLPClassifier()` at the
defaults of section 3.3, and on the same law with outcomes missing at random and
`TorchMLPClassifier()` as the missingness learner. Its readings:

| cell | R | SE ratio (99% interval) | coverage |
| --- | --- | --- | --- |
| `complete__mlp` | 2,800 | 1.027 (0.994, 1.062) | 0.956 |
| `missing__mlp` | 2,800 | 1.041 (1.005, 1.080) | 0.957 |
| `complete__oracle` | 4,800 | 1.019 | 0.955 |
| `missing__oracle` | 4,800 | 1.001 | 0.947 |
| primary (`complete__mlp`, ATE) | 1,200 | 1.013 | 0.957, bias −0.0003 |

Both oracles were calibrated, every control failed as designed, and the primary passed. Under the
rev 2.5 reading the complete cell was green and the missing cell "conservative, by up to about
10%". Under the policy of section 0 neither reading gates anything.

**Decision: PR A drops the artifacts and cites the numbers in the documented limits.** PR A
removes the S-a apparatus from its branch: `tests/canonical/torch_mlp_learners/` (manifest, run
artifacts, README, `regenerate.py`), `tests/studies/torch_mlp_learners.py`,
`torch_mlp_learners_properties.py`, `torch_mlp_learners_pilot.py` with its CSV and draws,
`_torch_mlp_law.py`, and `tests/unit/test_torch_mlp_learners_design.py`, plus any docs page or
`docs_map.py` entry that names them. Why, rather than committing them as an unregistered record:

- **The fast suite stays honest.** The fast suite recomputes verdicts only for registered studies;
  that is what makes a committed study evidence. An unregistered canonical directory would be the
  only one whose verdicts nothing reads, beside a 1,212-line design test that pins the pass
  probabilities of gates which no longer gate anything. A reader of `tests/canonical/` would take
  it for evidence, and the torch job would keep testing a decision procedure with no consequence.
- **It cannot go stale silently.** The limits text names its commit and the defaults it ran at, so
  it stays a true dated observation. A PR that changes a default only keeps it true, by saying the
  measurement was at the then-defaults or by deleting it (section 3.3), with no fresh measurement.
  A committed run would stay in the tree looking like evidence for a learner that no longer ships.
- **The repo stays simpler.** About 2,700 lines of study code and 0.9 MB of binaries leave PR A.
  One dated paragraph of limits that names the commits records the run.
- **Nothing is lost.** The run stays reproducible from git: `claude/x94-sa-run` is kept by its
  `tools/branch-keep.txt` line (section 5.0), so row close does not release it, and the limits
  sentence and `progress.md` name cab70c7e1.

**What the docs say** (`nuisance-learners.md`, "Neural-network learners", "Measured limits", as PR
A writes it after its implementation review 5): "At the defaults, on one six-covariate law at
n = 2,000 (cleverly-tmle commit cab70c7e1, branch `claude/x94-sa-run`, 2,800 draws per law),
cross-fitted `TMLE` with both MLP learners had an SE ratio of 1.027 (99% interval 0.994 to 1.062)
and coverage 0.956 with complete outcomes. With outcomes missing at random it had an SE ratio of
1.041 (1.005 to 1.080), which is conservative by up to about 8%, coverage 0.957 and a bias of
0.0020 (95% interval 0.0003 to 0.0036, 0.06 SD). In the re-pilot and its diagnosis (commits
90d2db477 and 232c9fbb9), the extra spread came from the outcome and treatment fits, and no defect
was found. This describes one law; it does not show that the learner meets the rate condition on
yours." The bias is the missing cell's (`properties.csv` at cab70c7e1, 0.00196), the only interval
of the run that excludes zero. Both re-pilot commits are ancestors of cab70c7e1 (section 5.0).

### 5.2 S-b `torch-hazard-network`: stopped

S-b stops before its declared run. Its re-pilot at the retuned defaults (cleverly-tmle
`claude/x94-sb-pilot` f9288dbae; diagnosis 150500821; `design-review-sb.md`; section 5.0) measured, on its two-cause, four-node law
(`tests/studies/_torch_hazard_network_law.py`) at n = 2,000, 400 draws,
`LTMLE(survival_model="hazard", targeting="one_step", n_folds=5)` with `HazardNetwork()` and MLP treatment and censoring learners:

- a bias of 0.09 to 0.17 SD on the treated arm's cause-1 risks (`risk1_t2`, `risk1_t4`);
- SE ratios above 1 on four of six cells, up to 1.08 (`risk1_t4` 1.084 ± 0.041, `risk1_t2`
  1.069 ± 0.037), none confirmed above 1 at 99% on 400 draws;
- the excess comes from the treatment and hazard fits: the fitted nuisances raise the influence
  curve's SD by 4% to 7% over the curve at the truth, the treatment swap closes 47% to 81% of that
  rise and the hazard swap 29% to 52%, and the censoring swap closes nothing;
- no defect: the clever covariates and the curve rebuilt at the fit's own nuisances reproduce the
  reported SE (mean gap 0.3% to 0.65%), and the largest rebuild gaps are the targeting step working
  on a poor initial fit.

PR B removes the S-b apparatus from its rebased branch (`tests/canonical/torch_hazard_network/`,
`tests/studies/torch_hazard_network*.py` and their CSVs, `_torch_hazard_network_law.py`,
`tests/unit/test_torch_hazard_network_design.py`, and the `docs_map.py` entries), for the reasons
of section 5.1. The cited commits f9288dbae and 150500821 stay on `claude/x94-sb-pilot`, which is
never rebased (section 5.0). `HazardNetwork`'s documented
limits (`longitudinal-tmle.md`, under the hazard network; `nuisance-learners.md`) say: "At the
defaults, on one two-cause, four-node law at n = 2,000 (a 400-draw pilot, cleverly-tmle
`claude/x94-sb-pilot` f9288dbae; diagnosis 150500821), the arm-1 risks carried
a bias of 0.09 to 0.17 SD and the SE was conservative, with an SE ratio up to about 1.08; the extra
spread came from the treatment and hazard fits, and no defect was found. 400 draws cannot tell a
ratio of 1.05 from 1.10. This describes one law; it does not show that the learner meets the rate
condition on yours."

### 5.3 S-c `deep-ltmle-crossfit` (gated; registers the joint-learner row at T = 5)

- **What it validates.** The joint path as estimator code: that the network's stitched initials,
  its regression targets, the fold constants and the regimen pass meet the shipped pooled
  targeting so that the interval is calibrated. Not the transformer as a learner.
- **Law.** `W ∈ R^3` uniform on `[-1, 1]`, `f(W) = W_1² − 1/3`; `L_0 = 0`, `A_0 = 0`. At each node
  `t = 1, …, 5`:
  - `L_t = 0.5 L_{t−1} − 0.3 A_{t−1} + 0.3 W_2 + N(0, 1)`;
  - `logit P(A_1 = 1) = 0.5 tanh(L_1) + 2.5 f(W)`, and for `t ≥ 2`
    `logit P(A_t = 1) = −2.0 + 4.0 A_{t−1} + 0.5 tanh(L_t) + 0.5 f(W)` (persistent treatment, so
    the static regimens keep their followers, and about 12% of each regimen's followers leave it
    at each node);
  - `logit P(censored at t) = −4.0 + 0.4 W_3²` (about 2% per node);
  - among the observed, `logit P(Y_t = 1) = −3.4 + 0.4 L_t + 0.3 L_t² + 1.5 f(W) +
    A_t (−0.5 + 2.0 f(W)) + 0.2 t / T` (about 6% per node).
  Regimens always treat and never treat; estimands `P(Y_k^{ā} = 1)` and their difference at the
  end of follow-up (`k = 5`) and at one interior horizon (`k = 3`), reported by one fit, so the
  per-horizon heads and seeds of section 2.3 at `k < T` are measured. The interior horizon adds no
  network fit, only rows.
- **Truths** (`k = 5`: 10^6 intervened units, Monte Carlo SE about 5e-4): always 0.226, never
  0.300, difference −0.074. The `k = 3` truths are computed the same way before the declaration.
  The declaration commits every truth with its Monte Carlo SE from a 10^7-unit simulation run once;
  the fast design test recomputes them at 10^6 and checks agreement within a tolerance of a few
  of those SEs, so the fast suite does not pay for 10^7 units.
- **Positivity budget (declared).** True `g` and `c`, 10^6 units: the share of follower weight mass
  at cumulative probability below the default bound 0.01 is **0** for both regimens. Followers:
  about 28% to 31% of units; maximum weight about 14 and about 27 to 29; effective sample size per
  unit about 0.21 and about 0.23, about 420 to 480 effective units of 2,000 (planning figures from
  three simulations; the design test's values stand). The design test re-computes these, and the
  same quantities
  under arm M's declared treatment factor, and fails if the mass below the bound reaches 1% for
  either.
- **Arms on the same draws.**
  - **J (default arm, gated):** `LTMLE(n_folds=5, joint_learner=TDTransformer())` at the defaults
    of section 3.5. The claim covers adaptive fits, so the guide's rule asks for this arm.
  - **K (correctly specified arm, gated):** the same fit with the true treatment and censoring
    probabilities declared (`treatment_probabilities=`, `censoring_probabilities=`, untilted, so
    the joint path accepts them, section 1). The heads are trained and not read, so the mechanism
    is exact and the remainder of section 2.2 is zero whatever `Q̂` is. K checks that the pooled
    targeting and the variance are calibrated when the initials come from the joint path and the
    mechanism is exact. It is blind to a seam error that keeps each initial a function of the
    regimen history at the regimen's arm, but not to one that reads the observed arm or a later
    node (section 2.2), so its gated calibration also witnesses the bugs X1′ and X2′ plant. The
    heads are not read.
  - **K0 (shipped reference, reporting):** shipped `LTMLE(n_folds=5)` with the same declared
    mechanisms and a main-terms outcome learner, no network. Calibration rows, not gated. It costs
    a few seconds per replicate, and it is the first comparison of the red-cell diagnosis: it
    tells "this law is hard for the shipped pooled targeting at this n" from a seam defect.
  - **M (wrong-treatment reference, reporting):** K's fit with the censoring factor declared true
    and the treatment factor declared from the true `g` with its `f(W)` terms removed. The law puts
    `f(W)` in both `g` and `Q`, so the residuals align (section 2.2) and the estimate leans on the
    seam's `Q̂`. M's own calibration is reported, not gated: its bias depends on the network's rate.
  - **X (mutation controls, gated to fail):** M with the seam deliberately broken in the study
    harness (a wrapper of `joint_fold_fits` in `tests/studies/`, never in `src/`), each mutation
    on what reaches the targeting offset. X1′ stitches the observed-pass `Q̂_t` as `initial[t]`
    (the realistic bug: it differs on the at-risk rows with `A_t ≠ d_t` or `C_t = 0`, section 2.3).
    X2′ stitches node `t + 1`'s regimen-pass head as node `t`'s initial at nodes `1, …, k − 1` (an
    off-by-one in the read positions). The horizon node `k` has no node-`k + 1` head, so it stays
    unmutated. The `regression_target` mutations of earlier revisions reach no estimate
    (section 2.2) and are unit controls of its readers (section 4).
  - Every arm runs on each draw's data, and J, K, M and X share its fold networks: the
    harness memoizes `fit_panel` in memory within a replicate, keyed by a hash of every
    `fit_panel` argument (tokens, masks, regimens, horizons, weights) and the learner's
    `get_params()`, so K, M and X re-target J's networks instead of retraining them, and no cache
    outlives the declared run. The design test checks on three draws that the memoized K and a
    fresh K are bitwise equal (section 3.2's reproducibility claim makes them so).
  - Not run: the S (default Super Learner) and G (main-terms) arms of rev 2.5, which compared
    learners, which the policy no longer asks.
- **Seam evidence.** The study's evidence for the seam that maps heads to the mechanism and
  initials to the targeting is, together: the section 4 stub reproduction (heads in their own
  convention, through the `1 − ĉ` flip and the read positions), the section 4 unit mutations, J's
  calibration (the only arm that reads the heads) and the X controls against M.
- **Rows and gates.** Per arm J and K, at each horizon (`k = 3`, `k = 5`): the two regimen risks
  and the difference, in all twelve gated calibration rows, six per arm (the SE-ratio band and the
  coverage rule). K0 and M: the same rows, reporting. X: per mutation and target, two
  gates.
  - **Paired shift (power cell, the first gate), two-sided.** `|mean(X − M)| > c · MCSE` over the
    declared R on the same draws, with `c` declared. The sign depends on the regimen (in review
    6's simulation, X1′ moved the always-treat risk up and the never-treat risk down). X1′ reads
    the observed-pass head at deviators, which is the network's extrapolation off its training
    support, and X2′ reads node `t + 1`'s head on rows not at risk there, so each shift is set by
    the network and no stub gives it. Each mutation's shift, its sign and its paired SD come from
    the pilot's paired X − M draws (400 draws, "Size" below). The bound of `|mean shift|` is the
    lower 99% bound of the mean in the pilot's sign, floored at 0, so an interval that straddles
    zero gives 0 and not a folded value. The guide's "Power cells" rule asks for exact-law power
    from a declared contrast. No exact law gives this shift, so the declared contrast is that
    lower bound and the declared SD is the pilot's paired SD, and the power at the declared R is
    computed from them. A target is gated only where that power reaches 0.99. Review 6's
    simulation, with the observed-pass head modelled as the regimen value shifted by the arm's
    immediate log-odds effect, gave shifts of 0.36 to 2.9 SD(M), 80 to 440 paired Monte Carlo SEs
    at R = 3,200, so the power is about 1 wherever a shift exists.
  - **Coverage (the second gate).** X's 95% coverage is below 0.85. X's coverage depends on X's
    own bias against the truth (M's unknown bias plus the shift, which can carry opposite signs)
    and on X's SE, which need not equal M's, since the mutation changes the influence curve. So
    the gate is selected from the pilot's X arm directly: a target is gated where the upper 99%
    Clopper-Pearson bound of the pilot's X coverage against the committed truth is below 0.75.
    The gate's pass probability at the declared R is computed from the pilot's X coverage, as
    for the shift gate. This gate depends on the network's error, which is why it is second.
  - **Pilot and run draws.** The pilot selects which X gates exist, so under the architecture
    invariant "Keep feature selection separate from statistical certification" the declared run
    uses seeds disjoint from the pilot's, and the declaration says so. The pilot's per-draw
    X − M values and X's estimates and interval endpoints go into the declaration's committed
    artifacts, so the fast suite's design test recomputes the selection and the power
    from them.
  - **Stub witness (selects no gate).** The design test also runs the section 4 stub witness:
    the seam stub at n = 50,000, mutated and unmutated under M's treatment factor, with the
    observed-pass model and the `1e-8` pass condition that section 4 defines. The stub alone has
    neither model: it holds regimen-design predictions on at-risk rows and the `0.5` filler
    elsewhere (`StitchedInitial.initial`). The witness checks that each mutation moves the
    estimate through the code path; its limit selects no gate.
  - The design test **fails if neither X1′ nor X2′ reaches the paired-shift floor on any target**,
    and gates each mutation only on the targets where it does. A green X does not exist: an X that
    shows no shift, or covers where gated, is a failed control, and the study does not register.
  Primary: J's risk difference at `k = 5`, by the shared primary rule.
- **Size.** n = 2,000, T = 5. A pilot of 400 draws of J and K (and M with X, for the paired
  shifts and SDs that select X's gates)
  fixes the dispersion. R is sized by the guide's "Sizing" rule: the arm-pooled predictive rule
  over the twelve gated calibration rows when the pilot's predictive SD of each arm's SE ratio is
  well inside the band; otherwise each arm at target (pass probability at SE ratio 1 and nominal
  coverage, family product at least 0.95), with an extended pilot for any arm whose plug-in pass
  probability is below 0.90. A 400-draw pilot is likely the second case (S-b's could not tell
  1.05 from 1.10). The design test computes which rule applies and the R it gives (planning
  figure R = 3,200; the twelve rows may raise it, and the guide forbids copying R from a sibling
  study). A failed X gate blocks registration as a red calibration row does, so under either
  rule the pass probabilities of the X gates at the declared R (up to two mutations times six
  targets for the shift, plus the coverage gates) enter the family product, which must reach 0.95
  over the gated calibration rows and the X gates together. Primary: planning figure 1,200 draws
  of J.
- **Cost.** Planning, from the rev 2.5 smoke (about 30 s per fold fit at T = 10, half at T = 5):
  about 75 s of network fitting per replicate (five fold fits), plus a few seconds each for the
  targetings of K, M and the two X mutations and for K0's fit, so about 85 s per replicate.
  Properties 3,200 × 85 s ≈ 76 CPU-h, primary 1,200 × 75 s ≈ 25 CPU-h, pilot 400 × 85 s ≈ 9 CPU-h:
  **about 110 CPU-h** at the planning R, against about 230 CPU-h for the rev 2.5 design (T = 5 and
  T = 10, four arms). The declaration re-estimates from a smoke of the real learner and the R the
  design test gives.
- **Registration.** One longitudinal row keyed on `("joint_learner", "deep_ltmle")` and J's key,
  licensing `wald` for the cross-fitted joint fit. The row fixes the axes S-c measured: node count
  T = 5 with one binary treatment level entry per node, static regimens, a survival outcome with
  censoring (`missing` = censoring), cross-fitted splitting with no repeats, `iid` dependence,
  unit weights (`weighting` none), and no known-mechanism qualifier. A joint fit that differs on
  one of these axes has no row and reads experimental: a clustered or weighted fit, a
  deterministic dynamic rule (another regimen-kind flag), an end-of-study outcome, declared
  mechanisms (`known_treatment@t`, `known_censoring@t`), an in-sample fit, or another node count;
  the docs list them. The key does not read the horizons, so a multi-horizon fit reads the row;
  the `k = 3` rows are what measure it. A hooked or non-default joint fit keeps the row
  (section 3.7.6).

### 5.4 Where it runs

Python only, so the cloud is a candidate. The local queue holds items 62 to 66 (the X6 bootstrap
runs first, 400+ CPU-h at the laptop's rate) and torch is not installed there, so a local start is
days away. The cloud estimate is work / (rate × runners) + 1 h per runner: S-c sharded over three
runners, about 10 wall-clock hours each on 4 cores. The brief records the smoke rate and the
choice. Compute spent so far: S-a about 21 CPU-h and the S-b pilots; compute left in the row:
S-c, about 110 CPU-h.

## 6. Plots and assessment

### 6.1 Parts (a) and (b)

They add no estimator, engine, target, option, result class, fitted method or estimand. Part (a)
changes no support key or label (section 3.6); part (b) adds the field `network_diagnostics` to `InitialHazards`.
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
  way). Test: both on a two-cause `HazardNetwork` fit, and the mixed case.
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
  the theory gap of section 2.2 in its words, cross-fitting as the supported route, with no label
  promised for an in-sample fit, section 3.6), a "Measured limits" paragraph per learner with the S-a and S-b numbers
  and commits of sections 5.1 and 5.2, the sentence that no row certifies a learner and the user
  checks their own fit, the subsection "Reaching the network" (section 3.7.11), the learners in
  "Other learners", and rows in "The checks that exist" for each test file and for S-c.
- `docs/technical-reference/longitudinal-tmle.md`: under "Hazard-based survival targeting", the
  hazard network and its measured limits (section 5.2); a new subsection "The Deep LTMLE joint
  learner" (section 2.3: tokens, heads, the regimen pass, the followers-only TD loss and why,
  cross-fitting, the refusals, the measured node count T = 5, and the access of section 3.7.8).
- `docs/technical-reference/scope-and-refusals.md`: the refusals of section 1.
- `docs/technical-reference/evidence.md`, `index.md` and a `method-evidence/` page for S-c only;
  Python property evidence, no comparator. S-a and S-b get no page: they are not registered
  (sections 5.1, 5.2). PR A removes any S-a page or `docs_map.py` entry its branch added.
- `docs/user-guide/methods-learners.md`: the torch learners and when to use them.
- `docs/user-guide/run-time-and-memory.md`: network fit costs and refit costs.
- `docs/getting-started/installation.md` (the extras table) and `README.md`: the extra and the CPU
  wheel line.
- `docs/development/contributing.md`: the torch CI job under "Add an optional dependency".
- API reference for `cleverly.learners.torch` (`docs/api/learners.md`); `tests/docs_map.py` gains
  the new modules.
- `docs/roadmap.md`: X94 (`:76`, `:165`, `:1497`) leaves the roadmap in PR C and joins the
  delivered page; PRs A, B and B′ edit the X94 section to say which parts shipped, and its
  open-limits entry carries the measured limits (as X129's assessment lists). PR A also rewrites
  the acceptance cells of parts (a) and (b) as "unit and integration tests and fixed-seed
  reproducibility on CPU; no study certifies a nuisance learner (X129)", and confines the
  readiness cell's "and a registered study" to part (c), so that the entry asks for no study of
  the MLPs or `HazardNetwork` (section 0). Part (c)'s acceptance cell keeps its registered study:
  that cell is the joint path. PR B then only marks (b) as shipped.

## 8. Order of work and dependencies

No study gates PR K, A, B or B′. Each merges on green CI after its implementation review, by the
merge rules of `guide/step-prompts.md`. Branches: PR A and then PR B use the row branch
`claude/project-thread-uaoq5d` in turn (B only after A merges); K, B′ and C each get their own
branch from `main`, named in `progress.md` when it opens, so that no two PRs share a branch.

0. **PR K** (`keep_learners=`, section 3.8), on its own branch from `main`, before or alongside
   PR A; it needs no torch and touches no torch module. Code, tests, docs, the A/B replay of
   section 3.8, implementation review (`impl-review-k.md`); PR, merge. If K merges first, PR A
   merges that `main` before its hook proof, whose A side is then 3e31e7524 merged with the same
   `main` commit (section 3.7.9). Whichever of A and K merges second rewrites the "Reaching the
   network" sentence to point to `keep_learners=` and adds the R6-m3 load control. PR B and
   PR C do not wait for K: whichever of B and K merges second adds the hazard site's filing and
   the B torch test rows, and whichever of C and K merges second adds the joint site's (section
   3.8).
1. **PR A** (part (a) + extra + CI job + core + the MLP and core access hooks of section 3.7):
   open as cleverly-tmle PR #927 from the row branch, started from 0e49aed29; cab70c7e1 stays on
   `claude/x94-sa-run` only (section 5.0), and the squash makes the result the same either way.
   Implementation reviews 1 to 5 are done (`impl-review-a.md`). At head 3e31e7524 the network
   qualifier with its labels code and tests, `SupportRow.excluded_learners` and the S-a apparatus
   are gone (sections 3.6, 5.1), the docs carry the measured limits of section 5.1, and they name
   cross-fitting as `cross_fit=True` on point estimators and `n_folds` of 2 or more on `LTMLE`
   (section 3.6). Before merge: the access hooks for the MLPs and the shared core (section 3.7.9)
   go on top of 3e31e7524, with their tests (3.7.10), their docs (3.7.11), the neutrality proof
   against 3e31e7524 (3.7.9), the roadmap's X94 acceptance and readiness cells rewritten as
   section 7 says, and an implementation review of that diff; then merge on green CI.
   The plans PR that lands with it adds the keep-list lines of section 5.0. When it merges, the
   X129 thread gets the hand-over message of section 3.6.
2. **PR B** (part (b); its fold networks join PR K's store when both have merged): after A merges, part B's commits are
   rebased onto main on the row branch `claude/project-thread-uaoq5d` (pushed at once), never on
   `claude/x94-sb-pilot`, which keeps the cited commits unchanged (section 5.0). The PR-body draft
   is in the plans row (`rows/X94/pr-b-body-waivers.txt`, copied from the container's untracked
   `.pr-b-body-waivers.txt`), never in a cleverly-tmle commit. Expect part B's `file:line` references to move at the
   rebase: `main` now holds X80, and `longitudinal/hazard.py` changed by about 375 lines. Before
   the PR: drop the S-b apparatus and the in-sample label test and docs sentence (sections 3.6,
   5.2), add the limits of section 5.2 and the `ratio_trim=` composition (section 1);
   implementation review of the rebase, the removal and the new field; PR, merge.
3. **PR B′** (hazard access hooks), on its own branch from main after A and B merge: code, tests,
   implementation review (`impl-review-b-prime.md`), the neutrality proof; PR, merge.
4. **PR C** (part (c), built with the hooks), on its own branch from main after A and B merge:
   code, tests, implementation review, S-c declared, design reviewed, piloted, run and registered
   (section 5.3); then the PR, merge. C does not wait for B′.

No dependency on another open row for merging. X91 and X6 touch `hazard.py` but not
`fit_hazards`'s top; the branch is a new early return, so a conflict is unlikely. X80 (ratio trim
on the hazard path) has merged on `main`; it touched the hazard preflight, where PR B adds its
checks in their own function, and its trim composes with the network (section 1). X129
(Path B with B2) ships the general Donsker gate that covers in-sample network fits; this row ships
no network qualifier for it to replace (section 3.6). X130 (learner-assessment tools) is
where the docs' "check your own fit" sentences will point once it ships; until then they point to
the existing `refute` and `nuisance_models` checks.

## 9. Open questions, with recommendations

- **Q1. Followers-only TD loss or every history (section 2.3)?** Followers only, with the regimen
  pass setting `A_s = d_s` and `C_s = 1` and a seed per horizon: exact with one counterfactual pass
  per regimen, the same rows the shipped recursion regresses, and the only rows the targeting
  reads. Review 1 agreed.
- **Q2. What a red S-c row does to labels.** The guide's rule of section 5: a finite-sample red goes
  to `reporting` with an owner, a defect is fixed in the row, and no reading registers a
  learner-named row. Under the policy of section 0 no study of this row can.
- **Q3. Defaults of the MLP, the hazard network and the transformer.** The values of sections 3.3,
  3.4 and 3.5. The regression target is standardized inside `fit`, and the epochs used per fold are
  recorded. A later change of an MLP or hazard default only keeps the dated limits of sections 5.1
  and 5.2 true (they say the measurement was at the then-defaults, or are deleted), with no study,
  gate or fresh measurement (section 0). A later change of a transformer default regenerates S-c
  by CLAUDE.md's rule that a result-determining change regenerates the studies whose results it
  can move: S-c's J arm fits at those defaults. The transformer's defaults are not themselves
  tracked: `TDTransformer` accepts any `module=`, and a hooked or non-default joint fit keeps the
  row (sections 3.7.6, 5.3).

- **Q4. Node counts other than T = 5 for the joint learner.** Not in this row: joint fits at
  T ≠ 5 read experimental, and the docs say so. A T = 10 record (the rev 2.5 design's second
  record, about 70 CPU-h more) can be added later if Eric wants the joint learner supported on
  longer follow-up; a T = 20 record would first need the law's positivity budget at 20 nodes.
- **Q5. A support label for in-sample network fits.** Decided in section 3.6 (Eric, 2026-11-30):
  none; the library tracks no nuisance learner, and X129's B2 gate covers in-sample adaptive fits.
- **Q6. The S-a and S-b artifacts.** Decided in sections 5.1 and 5.2: not committed; the numbers
  are in the documented limits, with the commits.
- **Q7. Should fold networks be kept by default?** Decided (Eric, 2026-11-30): no. Learners are
  kept only under `keep_learners=True`, for every learner, networks included, so the default
  fit's memory, pickled size and code path do not depend on the learner class (section 3.8).
- The access decisions are in section 3.7.12.
