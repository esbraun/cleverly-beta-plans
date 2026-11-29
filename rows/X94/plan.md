# X94 plan: PyTorch nuisance learners

Rev 1, 2026-11-29

Base: cleverly-tmle `main` @ 305c37ce3. Every `file:line` below is at that commit. Row branch in
both repos: `claude/project-thread-uaoq5d` (part branches named in `progress.md` as they open).

## 0. Sources read

| source | version read | locator | what it gives |
| --- | --- | --- | --- |
| Shirakawa, Li, Wu, Qiu, Li, Zhao, Iso and van der Laan, "Longitudinal TMLE with temporal-difference heterogeneous transformer", PMLR 235 (ICML 2024) | published PMLR PDF (read 2026-11-07 for X91, `X91-sources.md` 8.1; Sections 4, 4.2, Appendices F and I re-read 2026-11-29 from the PMLR PDF) | Sec 4 eqs (8)-(17), Alg 1; Sec 4.2 Thm 4.1 (18), eqs (19)-(24), Alg 2, Alg 3, Lemma 4.4; App C Thms C.1, C.2; App D; App F; App I eqs (45)-(46); Tables 1, 5 | part (c) in full: the data order `(W, L_t, A_t, C_t, Y_t)`, the sequential means `Q_t`, `V_t`, the TD loss `L(Q̂_t, E_{g_{t+1}} Q̂_{t+1})` with `Q̂_τ` trained on `Y_τ`, the shared transformer with `π̂_t` heads after each `L` token and `Q̂_t` heads after each `A` token (16)-(17), the joint loss `Σ_t L^Q_t + α L^e_t (+ β L^c_t)` (14), (46); sequential per-node targeting from the network's `Q̂_t` with no re-regression solves the EIF (Lemma 4.4, Alg 3); the remainder is a sum over nodes of products of the `Q` error and the cumulative-mechanism error (Thms C.1, C.2); hyperparameters chosen on a 30% validation split, no cross-fitting (App F); coverage 0.99 / 0.95 / 0.78 at τ = 10 / 20 / 30 on the complex survival law, 100 replications (Table 1); limits: one cause, no visit process, discrete time (Sec 6) |
| `dltmle` 0.0.11 code | read for X91 (`X91-external-code-review.md` d1-d6, `X91-sources.md` 8.1 last paragraph) | `function/fit.py`, `model/dltmle.py` | no sample splitting (d1); silent clip of the cumulative weight at 100 (d2); the TD loss is semi-gradient (the counterfactual pass is detached); one `fit()` per fixed treatment array, binary `A` |
| Kvamme and Borgan, "Continuous and discrete-time survival prediction with neural networks", *Lifetime Data Analysis* 27:710-736 (2021), doi:10.1007/s10985-021-09532-6 | published (open access), read 2026-11-29 | Sec 2.1 eqs (5)-(7); Sec 2.2; Sec 4.1 | part (b): the discrete-time likelihood rewritten in the discrete hazards is the binary cross-entropy over the at-risk `(unit, interval)` cells, eq (7) (Brown 1975); a network with one output per interval and a sigmoid gives the hazards (Logistic-Hazard, first proposed by Gensheimer and Narasimhan 2019); MLPs with ReLU, trained with a held-out validation set and stopped when its loss rises (Sec 2.2, Sec 4.1). One cause only |
| Farrell, Liang and Misra, "Deep neural networks for estimation and inference", *Econometrica* 89(1):181-213 (2021), doi:10.3982/ECTA16901 | published journal text, read by the local research thread (`rows/X94/sources-farrell.md`, plans #972, journal pages); arXiv:1809.09953v3 read here 2026-11-29 for the surrounding text | (2.4) and Assumptions 1-2, pp. 188-189; Theorem 1, p. 189; Assumption 4, Theorem 3 and the remark after it, pp. 194-195; Lemma 10, p. 210 | parts (a), (b): Theorem 1 bounds the L2 error of the estimator (2.4), the *exact empirical-risk minimizer* over a ReLU MLP class of width `H ≍ n^{d/(2(β+d))} log² n` and depth `L ≍ log n`, for a target in the ball `W^{β,∞}([-1, 1]^d)` (the published text calls it a Hölder ball), for least-squares and logistic losses; Theorem 3 turns it into the conditions (a)-(c) of the AIPW average effect and policy value when `β_p ∧ β_μ > d`, without sample splitting; p. 195 says condition (c) "can be weakened using sample splitting" and the authors verify it instead by localization (Lemma 10). The proof uses the optimality of (2.4) (Appendix A.1, p. 199), so an optimizer's output (Adam with early stopping) is not covered, and nothing covers a transformer. The published Theorem 3 treats the ATE and the policy value only |

What no source here gives: a rate for a network trained by stochastic gradient descent with early
stopping, a rate for a transformer, or a rate for a softmax hazard network. Every interval this row
ships therefore rests on cross-fitting (so no Donsker or leave-in condition is needed) plus a
product-rate assumption that is stated, not proved, and on a registered study. That is what the
roadmap's "readiness" column already says, and the docs say it in those words.

## 1. Scope

The row ships three learners in the optional extra `cleverly[torch]` and one estimator option, in
three PRs that merge in order (section 8).

### Ships

- **(a) `TorchMLPRegressor` and `TorchMLPClassifier`** in `cleverly.learners.torch`: scikit-learn
  estimators (fit / predict / predict_proba / get_params / set_params / clone) backed by a ReLU
  multilayer perceptron. Usable in every nuisance slot that takes a learner (outcome regression,
  pseudo-outcome regression, treatment mechanism, censoring and missingness mechanism, competing
  learner, a classifier inside the binned density or the classifier ratio) and as a
  `SuperLearner` candidate. Nothing in the estimators changes.
- **(b) `HazardNetwork`** in `cleverly.learners.torch`: one network of the baseline design
  `(W, A)` with `T × (J + 1)` outputs, a softmax over "no event" and the `J` causes at each node,
  trained on the discrete-time competing-risks likelihood. It is accepted as the hazard learner
  (`outcome_learner=`) of `survival_model="hazard"` and replaces the per-node, per-cause
  pseudo-hazard regressions of `fit_hazards` (`hazard.py:1303`) with one cross-fitted fit per
  outer fold. Every targeting algorithm, bound and result method downstream of `InitialHazards`
  (`hazard.py:509`) is unchanged.
- **(c) `TDTransformer`** in `cleverly.learners.torch` and **`LTMLE(joint_learner=...)`**: the
  Deep LTMLE joint learner. One decoder-only transformer per outer fold whose heads give every
  node's treatment mechanism, censoring mechanism and sequential mean `Q_t` under every regimen
  of the fit, trained with the temporal-difference loss. Its out-of-fold predictions replace the
  untargeted fold recursions and the mechanism fits of the cross-fitted iterated-mean `LTMLE`
  (`sequential.py:5567`, `sequential.py:1368`); the shipped pooled per-node fluctuation
  (`sequential.py:5837`) targets them unchanged.
- The optional extra `torch = ["torch>=2.2"]` in `pyproject.toml`, a lazy import, and a CI job
  that installs it (section 3.1).

### Refused, with the text the code raises

Each refusal is a `CapabilityError` raised before any learner runs, with the `Refusal` reason
code shown. None is an `IMPLEMENTATION_GAP`, so none needs a roadmap id; each says what is missing.

| request | reason code | text |
| --- | --- | --- |
| any `cleverly.learners.torch` learner without PyTorch installed | configuration (`MethodConfigurationError` at construction is wrong: construction must work without torch so a pickled template can be inspected; the error is raised at `fit`) | "`{cls}` needs PyTorch. Install it with `pip install cleverly[torch]`, or with the CPU wheel `pip install torch --index-url https://download.pytorch.org/whl/cpu` followed by `pip install cleverly[torch]`." |
| `HazardNetwork` outside `survival_model="hazard"` (as a treatment, censoring or point learner, or with the iterated-mean model) | `UNSUPPORTED_COMPOSITION` | "`HazardNetwork` gives every node's cause-specific hazards from one fit, so it is a hazard learner only: pass it as `outcome_learner=` with `survival_model=\"hazard\"`. For a classifier in another slot use `TorchMLPClassifier`." |
| `HazardNetwork` on a design with a covariate measured after baseline, or a treatment at several nodes | `UNSUPPORTED_COMPOSITION` | "`HazardNetwork` maps the baseline covariates and the baseline treatment to every node's hazards, so it needs one baseline treatment and no covariate measured after baseline. This design has {what}. Use a classifier hazard learner, such as `TorchMLPClassifier`, which fits each node's design." |
| `HazardNetwork` with `hazard_pooling="pooled"` | `UNSUPPORTED_COMPOSITION` | "`hazard_pooling=\"pooled\"` pools one classifier over the nodes. `HazardNetwork` already fits every node at once; leave `hazard_pooling` at `\"node\"`." |
| `joint_learner=` beside `outcome_learner=` or `pseudo_learner=` | configuration | "`joint_learner` fits every node's sequential mean, so `outcome_learner` and `pseudo_learner` have nothing to fit. Pass one or the other." |
| `joint_learner=` with competing risks, `eliminate=`, separable effects, more than one cause | `UNSUPPORTED_COMPOSITION` | "The Deep LTMLE joint learner is defined for one cause (Shirakawa et al. 2024, Section 6). This fit has {n} causes. Use `outcome_learner=` with the shipped recursion." |
| `joint_learner=` with `survival_model="hazard"`, `msm=`, `node_bounds=`, `ratio_trim=`, a `markov_order`, a learned regimen, `SDR`, `IPSI` or a baseline estimator | `UNSUPPORTED_COMPOSITION` | "`joint_learner` replaces the untargeted iterated-mean recursion of `LTMLE` and nothing else. {option} changes {what it changes}, which the joint learner does not fit." |
| `joint_learner=` with a known stochastic policy or a modified treatment policy at a node | `UNSUPPORTED_COMPOSITION` | "The joint learner is trained on the units that follow each regimen, with one counterfactual pass that sets every treatment to the regimen's arm (section 2.3 of the docs page). Under a stochastic policy every unit follows, so the target of node t needs the observed earlier treatments with only node t+1 moved, one pass per node, which is not built. Static arms and deterministic rules are supported." |
| `joint_learner=` with a non-binary treatment node | `UNSUPPORTED_COMPOSITION` | "The joint learner's treatment heads are binary, as in the source's code and simulations. Node {t} has {k} levels." |
| `joint_learner=` with `n_folds=1` | none: allowed, with the point estimate and the interval labelled by the support rows (no row covers an in-sample joint fit, so its interval reads experimental with the reason that the network fits and predicts the same rows, `X91-external-code-review.md` d1) | |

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
each product above to be `o_P(n^{-1/2})`. Farrell et al. (Theorem 1, p. 189; Theorem 3, p. 194) give a rate fast enough
for the exact minimizer of a ReLU MLP class with growing width and depth on a smooth target; the
package's learner is Adam with early stopping, which that theorem does not cover. The docs say:
"the interval assumes each nuisance converges in L2 fast enough that the products of the errors
are `o(n^{-1/2})`; no theorem shows that this network, trained as the package trains it, does
so, and a registered study measures the configurations listed."

### 2.3 The joint learner, as the package builds it

Data per unit: `(W, L_1, A_1, C_1, Y_1, …, L_T, A_T, C_T, Y_T)` with the shipped censoring
convention (a unit censored at node `t` is not seen at `Y_t`, `LongitudinalData`), absorbing `Y`
for a survival outcome, and nodes frozen after an event or censoring (Shirakawa et al. App I).
Tokens: one `W` token, then `L_t`, `A_t`, `C_t`, `Y_t` per node, each a linear embedding of its
block padded to a common width, plus a learned type embedding and a learned node embedding (15).
A causal mask makes each output depend only on earlier tokens.

Heads, read at the token *before* the quantity they predict, so no head sees its own target:

| head | read at | predicts |
| --- | --- | --- |
| treatment `π̂_t` | `L_t` token | `P(A_t = 1 ∣ H_t)` (16) |
| censoring `ĉ_t` | `A_t` token | `P(C_t = 0 ∣ H_t, A_t)` (App I, (45)) |
| sequential mean `Q̂^r_t` (one per regimen `r` of the fit and per reported horizon) | `C_t` token | `Q^r_t = E_r[Y ∣ H_t, A_t, C_t = 0]` (8), on the outcome scale the shipped `OutcomeScaler` maps into `[0, 1]` |

Loss on a training fold, weighted by the observation weights, for every regimen `r` and horizon:

- `L^Q_t(r) = BCE(Q̂^r_t, Z^r_t)` on the units that followed `r` through `t` and are uncensored at
  `t` (and, on a survival fit, event-free before `t`), with the TD target
  `Z^r_t = Y_t + (1 − Y_t) V̂^r_{t+1}` on a survival fit and `V̂^r_{t+1}` otherwise, `V̂^r_{T+1} = Y`,
  and `V̂^r_{t+1} = Q̂^r_{t+1}` read from one counterfactual forward pass in which every treatment
  token is set to `r`'s assignment (a rule reads the observed history, which for these units is
  the regimen's history). The target is detached (semi-gradient, as `dltmle`).
- `L^e_t = BCE(π̂_t, A_t)` on the units at risk at `t`; `L^c_t = BCE(ĉ_t, 1 − C_t)` likewise.
- total `Σ_t Σ_r L^Q_t(r) + α Σ_t L^e_t + β Σ_t L^c_t` (14), (46), with `α = β = 1` by default.

**Why followers only.** Equation (12) defines the TD loss on every history. For a unit that did
not follow `r` through `t`, the target needs the observed `A_{1:t}` with only `A_{t+1}` set by
`r`, so one counterfactual pass per node. On the followers the single regimen pass is exact, and
these are exactly the rows the shipped stratified recursion fits each node on
(`sequential.py:15-18` of the module docstring), so a comparison with the shipped learners isolates
the learner. The targeting only reads `Q̂^r_t` on regimen-consistent histories, so nothing the
estimator uses is lost. `dltmle` uses one fully counterfactual pass, which is exact only on these
same units.

**Cross-fitting.** Fold `k` trains one network on its training rows; early stopping and any
validation split read only those rows. Its predictions on the held-out rows are stitched into the
`StitchedInitial` (`sequential.py:5175`) of each cell and into the `Mechanism` (`sequential.py:308`)
exactly as the shipped fold recursions are, and `_pooled_targeting` (`sequential.py:5837`) then
solves one fluctuation per node over every follower (Alg 3 with the network's `Q̂_t` as the
offset, Lemma 4.4). The shipped cross-fitted recursion already fluctuates an *untargeted* fold
prediction (`sequential.py:52-62`), so this is the same structure with a different producer of
the untargeted predictions. No common-ε targeting is added (`X91-external-code-review.md` d3).

**Mechanism.** By default the treatment and censoring factors are the network's heads, bounded by
`g_bounds` on the cumulative product as every fit is (d2: no fixed clip). An explicit
`treatment_learner=` or `censoring_learner=` replaces the corresponding heads; the network is then
still trained with the auxiliary losses (`α`, `β` unchanged) because they shape the shared
representation (Shirakawa et al. App F), and the heads are simply not read.

### 2.4 The hazard network

`λ_l(k ∣ a, W)`, `l = 0, …, J` with `λ_0` the probability of no event, is the softmax of the
`(k, ·)` block of `T × (J + 1)` logits of an MLP of `(W, a)`. The loss on a training fold is the
discrete-time competing-risks negative log-likelihood over the at-risk cells,

`− Σ_i w_i Σ_k R_{ik} [ Σ_{l ≥ 1} dN_{ilk} log λ_l(k ∣ A_i, W_i) + (1 − Σ_l dN_{ilk}) log λ_0(k ∣ A_i, W_i) ]`,

which at `J = 1` is Kvamme and Borgan's eq (7), and is the multinomial loss whose score the shipped
hazard targeting solves (`hazard.py:45-49`, `walk_loss` at `hazard.py:2801`). A cause with no event
in a fold's training rows at node `k` keeps the shipped rule: its hazard there is zero and the cell
is listed in `InitialHazards.no_event_nodes` (`hazard.py:1408-1414`), enforced by masking that
logit to `−∞` before the softmax. The outputs then pass through `clip_logits` (`hazard.py:881`) as
every initial hazard does.

### 2.5 Linear-remainder check

No estimator here fits a reduced regression or mechanism on an estimated index. The networks
regress on the covariate history; the TD target `V̂_{t+1}` is an estimated pseudo-outcome, as in
every sequential regression, and its error enters the remainder only through the product with the
mechanism error (Thm C.1). Verdict: **no linear-remainder term**; intervals ship wherever a
registered row covers the fit, and the studies need no estimated-index cell for this reason.

## 3. Code

### 3.1 The extra and CI

- `pyproject.toml`: `torch = ["torch>=2.2"]` under `[project.optional-dependencies]`. Not added to
  `all` or `dev`: on Linux the PyPI `torch` wheel pulls the CUDA runtime (several GB), which would
  slow every CI job. `contributing.md` "Add an optional dependency" then requires a CI job that
  installs it.
- `.github/workflows/ci.yml`: a `torch` job on 3.12 that runs `./.github/actions/setup-env` with
  `packages: torch` and the CPU index (add an `index-url` input to the action, or a plain
  `uv pip install torch --index-url https://download.pytorch.org/whl/cpu` step after it), then
  `pytest -q -n auto --dist loadgroup -m torch` with `CLEVERLY_REQUIRE_TORCH=1`. `tests-verdict`
  depends on it.
- `tests/conftest.py`: a `torch` marker; `pytest.importorskip("torch")` in the torch test modules;
  when `CLEVERLY_REQUIRE_TORCH=1`, a missing torch fails the session instead of skipping, so a
  skipped correctness check cannot read as a pass.
- `mypy`: `[[tool.mypy.overrides]] module = ["torch", "torch.*"] ignore_missing_imports = true`;
  the torch module imports torch only inside functions, so `typecheck` and `docs` run without it.
- `uv.lock`: unchanged (torch is not in any locked extra).

### 3.2 Shared training core: `src/cleverly/learners/torch/_core.py` (new)

- `require_torch(owner)`: the lazy import and the refusal text of section 1.
- `seeded(random_state)`: a context that forks the torch RNG (`torch.random.fork_rng`),
  seeds it, sets `torch.use_deterministic_algorithms(True)` and restores the previous setting on
  exit, and sets `torch.set_num_threads` from `cleverly.learners.get_thread_limit()`
  (`_threads.py`) restoring it on exit. A `None` seed draws one integer from numpy's global
  generator, as scikit-learn does; `seed_unset` (`_fitting.py`) gives a seeded fit its seed.
- `train(module, loss_fn, data, *, sample_weight, max_epochs, batch_size, lr, weight_decay,
  validation_fraction, patience, rng)`: AdamW; a validation split of the training rows drawn from
  `rng` (stratified on the class for a classifier, by unit for the sequence and hazard learners);
  stop when the weighted validation loss has not improved for `patience` epochs; restore the best
  weights; record `n_epochs_`, `best_epoch_`, `train_loss_`, `validation_loss_`.
- Inputs are standardized with the training rows' weighted mean and SD inside `fit` (a constant
  column is left centred), as a pipeline's scaler would, so a raw design is safe.
- Fitted parameters are kept as a `torch.nn.Module` plus the scaler arrays; `__getstate__` stores
  the `state_dict` as numpy arrays and the architecture arguments, so `result.save()` and
  `cloudpickle` round-trip and a load without torch fails only when the learner predicts.

### 3.3 Part (a): `src/cleverly/learners/torch/mlp.py` (new)

`TorchMLPRegressor(hidden=(64, 64), weight_decay=1e-4, lr=1e-3, batch_size=128,
max_epochs=500, patience=20, validation_fraction=0.2, random_state=None)` and
`TorchMLPClassifier(...)` with the same arguments. ReLU layers, no dropout or batch norm (they make
the predictions depend on batch composition and mode). Regressor: squared-error loss; a target in
`[0, 1]` (the pseudo-outcomes) is predicted as is, clipped by the caller. Classifier: softmax
cross-entropy over `classes_` (binary uses one logit); `predict_proba`, `predict`, `classes_`.
`fit(X, y, sample_weight=None)` names `sample_weight`, so `fit_learner` passes the weights
(`_fitting.py`, `supports_sample_weight`). `cleverly_learner_family` is left unset, so
`learner_family` (`_support.py:666`) reads it as adaptive, which is right.

Why these defaults: two hidden layers of 64 units is the smallest standard MLP that represents the
interaction laws of the study with room; early stopping on a held-out fifth of the training fold is
the regularization Kvamme and Borgan use (Sec 2.2) and keeps every choice inside the training fold;
weight decay `1e-4` and Adam's default rate are the common defaults. The study measures exactly
these defaults (section 5), and the docs say a user who changes them leaves the measured
configuration.

### 3.4 Part (b): `src/cleverly/learners/torch/hazard.py` (new) and `hazard.py` (changed)

- `HazardNetwork(hidden=(64, 64), …same training arguments…)` with
  `fit_hazards(design, at_risk, events, weights) -> self` and `predict_hazards(design) -> (n, T, J)`
  (the no-event column dropped). `design` is the baseline covariates and the treatment column(s)
  that `data.history_design(time, include_current=True)` builds at the last node on a design with
  no covariate after baseline (`hazard.py:1393`), so the network reads the same design the shipped
  learners read.
- `src/cleverly/longitudinal/hazard.py:1303` `fit_hazards`: when `learner` is a joint hazard learner
  (a `JointHazardLearner` runtime-checkable protocol in `cleverly/learners/_fitting.py` with
  `fit_hazards` and `predict_hazards`, so the check needs no torch import), branch before the node
  loop into a new `_fit_joint_hazards(data, levels, at_risk, events, learner, folds, slots,
  n_jobs)` that clones the learner per outer fold (`clone_learner`), fits it on the training
  rows, predicts every held-out row at every level plan's design and every slot's design, and
  returns the same `InitialHazards` (`no_event_nodes` from the per-fold empty cells, `diagnostics`
  holding one `NetworkDiagnostics` record per fold with the training and validation losses).
  `fit_rows=` and `current_levels=True` (a fold's untargeted backward pass, a multi-node design)
  are exactly the designs the refusal covers, so the branch refuses them.
- The refusals of section 1 sit in the hazard preflight beside `hazard_pooling`'s checks
  (`pooled_hazards.py:check_hazard_pooling`) so they run before any learner.
- Every caller of `fit_hazards` (`estimator.py:8014`, `drift.py:1986`, `collaborative.py:2021`,
  `hazard_backward.py:1243` and `:1406`) inherits the branch; the implementation reads each one and
  either confirms it calls with a baseline-only design and no `fit_rows`, or adds the refusal at
  its preflight. The plan expects the collaborative hazard fit (C-LTMLE candidate sequences) to need
  a check that its candidates do not refit hazards per candidate with `fit_rows`.

### 3.5 Part (c): `src/cleverly/learners/torch/transformer.py` (new) and the LTMLE seam

- `TDTransformer(d_model=32, n_heads=4, n_layers=2, d_ff=64, alpha=1.0, beta=1.0,
  lr=1e-3, weight_decay=1e-4, batch_size=64, max_epochs=300, patience=20,
  validation_fraction=0.2, random_state=None)`, with
  `fit_panel(tokens, masks, regimens, weights) -> self` and
  `predict_panel(tokens, regimens) -> JointPredictions` (per regimen and horizon the `(n, T)`
  `Q̂`, and the `(n, T)` treatment and censoring probabilities at the observed and at each
  regimen's history). It knows nothing of `LongitudinalData`.
- `src/cleverly/longitudinal/joint.py` (new): `panel_tokens(data)` builds the token tensor and
  masks from `LongitudinalData`; `joint_fold_fits(data, cells, folds, learner, scaler, n_jobs)`
  returns the same `list[StitchedInitial]` as `untargeted_fold_recursions` (`sequential.py:5567`)
  and a `Mechanism` as `fit_mechanism` (`sequential.py:1368`) returns, from one network per outer
  fold (`K` fits, not `K × cells`: every regimen and horizon of the fit is a head of the same
  network).
- `src/cleverly/longitudinal/estimator.py`: `LTMLE.__init__` (`estimator.py:10062`) gains
  `joint_learner: object | None = None`, validated by a `_validate_joint_learner`; the preflight
  raises the refusals of section 1 before any learner; `_fit_regimen_crossfit`
  (`sequential.py:5708`) takes an optional precomputed `StitchedInitial` per cell, so the joint
  path calls it with the network's stitched initials and the shipped pooled targeting runs as is.
  With `n_folds=1` the single network fits and predicts every row, and the in-sample fluctuation
  of `fit_regimen` (`sequential.py:4929`) runs from its `Q̂_t` instead of regressing.
- The result records `joint_learner` in its config, the per-fold training diagnostics under
  `nuisance_models`, and `initial_estimates` per node as the shipped path does.
- Support key: the longitudinal key's `options` (`_support.py` `SupportKey.options`) gains
  `("joint_learner", "td_transformer")` and `("nodes", T)` on a joint fit only, so no shipped row
  covers a joint fit and a row registered by the part (c) study covers only the node counts it
  measured. Every other fit's key is unchanged (a pinned test, section 4).

## 4. Tests

All torch tests carry the `torch` marker and run in the `torch` CI job; the refusal tests that
need no torch run in the fast suite everywhere.

Part (a), `tests/unit/test_torch_mlp.py`:

- reproducibility: two fits with the same seed and thread count give bitwise-equal predictions
  (`np.array_equal`); different seeds differ (nonzero witness); a global `torch.manual_seed` and a
  global numpy seed between the two fits change nothing; the caller's global torch RNG state and
  `torch.get_num_threads()` are the same after the fit (mutation control: remove the restore and
  the test fails);
- `clone`, `get_params`, `set_params`, `seed_unset` give the enclosing seed; pickle and
  cloudpickle round-trip the fitted learner with equal predictions;
- `sample_weight`: integer weights equal row duplication on a fixed number of epochs with no
  early stopping and full batches (exact up to float tolerance); zero weight removes a row
  (mutation control: drop the weight from the loss and the test fails);
- the validation split reads only the training rows (the learner is fitted on a fold; flipping a
  held-out row's target leaves the fitted weights bitwise equal);
- early stopping restores the best epoch's weights (validation loss at `best_epoch_` equals the
  final model's validation loss);
- classifier: `predict_proba` rows sum to one, `classes_` order, a three-class target, a constant
  target refused as scikit-learn does;
- exact-law witness: on a law whose `Q` is a known two-layer ReLU function, the fitted regressor's
  L2 error at n = 4,000 is below a fixed fraction of the main-terms linear fit's error (a learner
  that ignores the interaction fails it);
- integration: cross-fitted `TMLE` with both MLP learners and `LTMLE` with an MLP censoring
  learner run, and a `SuperLearner` with an MLP candidate fits and reports its weight;
- without torch (fast suite, torch hidden by `monkeypatch` of `sys.modules`): construction works,
  `fit` raises the refusal text.

Part (b), `tests/unit/test_torch_hazard_network.py`:

- the loss equals the shipped multinomial walk loss (`walk_loss`, `hazard.py:2801`) at the same
  hazards on a hand-built panel (exact law: one unit per cell, closed-form NLL);
- on a panel whose true hazards depend on `(A, W)` only through a lookup table and a large n,
  the fitted hazards approach the table (nonzero witness on the treatment-by-node interaction:
  a network that drops `A` fails it);
- a cause with no event at a node in a fold gives zero hazard there and lists the cell
  (mutation control: remove the mask and the hazard is positive);
- out-of-fold: flipping a held-out unit's events moves no prediction for that unit;
- the refusals of section 1, each before any learner (counted fits are zero);
- integration with `targeting="iterative"` and `"one_step"`, a two-cause panel, `node_bounds`, and
  a modified treatment policy at a continuous baseline node (slots);
- `fit_hazards` with a classifier learner is bitwise unchanged (pinned on a fixed panel).

Part (c), `tests/unit/test_torch_joint_learner.py`:

- token construction: each head reads a token strictly before its target (a mutation that moves
  the `Q_t` head one token later reads `Y_t` and is caught by a test that sets `Y_t` to a value
  no history predicts and checks `Q̂_t` does not move);
- the TD target uses the regimen pass: on a panel where the regimen differs from the observed
  arm at node `t+1`, `V̂_{t+1}` equals `Q̂_{t+1}` read at the regimen's arm (nonzero witness), and
  only followers enter `L^Q_t` (mutation control: include non-followers and a constructed panel's
  loss changes);
- `joint_fold_fits` returns a `StitchedInitial` whose held-out rows come from the fold that held
  them out (flip a held-out row's outcome: its prediction does not move);
- with a stub joint learner that returns the shipped untargeted fold recursion's predictions,
  `LTMLE(joint_learner=stub)` reproduces `LTMLE(outcome_learner=...)` estimates and influence
  curves to `rtol=1e-12` (the seam carries the initials exactly; the stub is a test double, not
  shipped);
- after targeting, `|P_n D*| ≤` the shipped stopping bound at every node (score check);
- the refusals of section 1, before any learner;
- support key: a joint fit's key holds the two options; every shipped fit kind of the sweep keeps
  its key (pinned).

## 5. Studies

All three are Python studies, run on cloud runners (section 5.4). Each is declared, then design
reviewed (Opus medium) before any run. The sizes below are planning estimates; the declaration
fixes them from a smoke, and the design test computes every pass probability.

### 5.1 S-a `torch-mlp-learners` (gated)

- **Law.** `W ∈ R^6` i.i.d. uniform on `[-1, 1]`; `logit g_0(W) = 0.4 W_1 − 0.6 W_2 W_3 + 0.8 sin(π W_4) − 0.3`
  (propensity in about `[0.08, 0.92]`); `Y = Q_0(A, W) + ε`, `ε ~ N(0, 0.5²)` truncated to keep
  `Y ∈ [−4, 4]` declared bounds, `Q_0(a, W) = W_1 W_2 + cos(π W_3) + a (0.5 + W_4² − W_5 W_6)`.
  The effect modifier `W_4² − W_5 W_6` makes a main-terms `Q` wrong in the contrast (pytmle
  FINDINGS 2, `X91-sources.md` 8.8), and the interaction in `g` makes a main-terms `g` wrong.
  Truth `ψ_0 = 0.5 + E W_4² − E W_5 W_6 = 0.5 + 1/3` exactly.
- **Arms on the same draws.** M (gated): cross-fitted `TMLE(n_folds=5)` with
  `TorchMLPRegressor` and `TorchMLPClassifier` at defaults. G (control): the same with main-terms
  `LinearRegression` and `LogisticRegression`. M-miss (gated): the same law with outcomes missing
  at random, `logit P(Δ = 1 ∣ A, W) = 1.2 − 0.8 W_1 W_6 + 0.5 A`, and `TorchMLPClassifier` as the
  missingness learner, which tests the censoring-mechanism slot.
- **Controls and what they show.** G must show the failure M avoids: its bias on this law is
  computed in the design test from the GLM's population limit, and the declared control gate is
  "G's 95% coverage of `ψ_0` is below 0.85" with the power of that gate computed (it must be at
  least 0.99 at the declared R). A G arm that covers would mean the law cannot see a
  misspecification, and the study would be redesigned.
- **Size.** n = 2,000 (one n per record). Gated rows: M and M-miss, each with the SE-ratio band
  rule and the coverage rule. R by the arm-pooled sizing rule; at perfect calibration a single
  cell passes with probability about 0.95 at R = 2,400, so the family of two needs about
  R = 3,200 (computed in the design test).
- **Red-cell reading (declared before the run).** A red M row is a finite-sample red only when
  the 99% interval of its SE ratio contains 1, its coverage is consistent with 0.95, and the
  diagnosis (oracle-nuisance arm on fresh seeds, then the MLP's L2 error on the same draws) finds
  no defect; it then goes to `reporting` with an owner in the Red-cell owners table. Otherwise a
  defect suspect.
- **Cost.** Smoke on this machine (1 thread): one MLP fit of 1,600 rows, 200 epochs, about 1.7 s;
  early stopping usually ends earlier. Per replicate about 3 × 10 fits ≈ 40 s worst case, so
  about 36 CPU-h at R = 3,200, plus the GLM arm (negligible).
- **Registration.** The point rows that cover a cross-fitted `TMLE` ATE already name no learner
  (`_support_rows.py`), so they cover an MLP fit and S-a adds no support row. It joins the
  validation grid as the learner evidence of `TorchMLPRegressor` and `TorchMLPClassifier` (the
  pattern of `learned-weighted-point-treatment` and `few-cluster-adaptive-learners` in
  `nuisance-learners.md` "The checks that exist"). Open question Q2 covers a red outcome.

### 5.2 S-b `torch-hazard-network` (gated)

- **Law.** Two causes, `T = 6` nodes, `W ∈ R^5` uniform on `[-1, 1]`, binary baseline `A` with
  `logit g_0 = 0.5 W_1 − 0.5 W_2 W_3`; cause-specific discrete hazards
  `logit λ_1(k ∣ a, W) = −2.6 + 0.15 k + a (−0.6 + 0.8 W_4 W_5) + 0.7 sin(π W_1)`,
  `logit λ_2(k ∣ a, W) = −3.0 + 0.6 W_2² + 0.4 a W_3`, normalized through the multinomial form so
  `λ_1 + λ_2 < 1`; censoring `logit c(k) = −3.2 + 0.5 W_1 + 0.3 a`. The treatment-by-covariate
  terms reach the contrast (FINDINGS 2). Truths of `F_1(t ∣ a)` and the risk difference at
  `t = 2, 4, 6` by exact summation over a 10^7-draw Monte Carlo of `W` (stated error below 1e-4)
  or by quadrature on the product law.
- **Arms on the same draws.** H (gated): `LTMLE(survival_model="hazard", targeting="one_step",
  n_folds=5)` with `outcome_learner=HazardNetwork()` and MLP treatment and censoring learners.
  S (comparison, reporting): the shipped hazard fit with the default Super Learner on every
  nuisance. G (control): the shipped fit with main-terms logistic learners, whose bias the design
  test computes and whose coverage gate is "below 0.85" with power at least 0.99.
- **Rows.** Cause-1 risk and the risk difference at `t = 2, 4, 6`: six gated calibration rows for
  H. n = 2,000. R by the arm-pooled rule over six rows (planning figure R = 4,000).
- **Cost.** Planning figure about 15 s per replicate for H (five network fits on 1,600 units, 6
  nodes), about 20 s for S; about 40 CPU-h at R = 4,000, to be fixed by the smoke.
- **Red-cell reading** as S-a. **Registration**: as S-a, the hazard rows name no learner; S-b is
  learner evidence for `HazardNetwork`.

### 5.3 S-c `deep-ltmle-crossfit` (gated; registers the joint-learner rows)

- **Law.** A survival law with a time-varying confounder and censoring, built so the shipped
  main-terms learners are wrong: `W ∈ R^3`; at each node `L_t = 0.6 L_{t−1} − 0.4 A_{t−1} + 0.3 W_1 + N(0, 1)`,
  `logit P(A_t = 1) = −0.2 + 0.7 tanh(L_t) − 0.5 W_2 A_{t−1}`, `logit P(C_t = 1) = −4 + 0.4 W_3²`,
  `logit P(Y_t = 1 ∣ at risk) = −3.4 + 0.5 L_t² − 0.6 A_t + 0.3 A_t L_t + 0.2 t / T`. Regimens:
  always treat and never treat; estimand `P(Y_T^{ā} = 1)` and their difference, at the end of
  follow-up. Truth by simulating the intervened law with 10^7 units (Monte Carlo error stated in
  the design test).
- **Ladder.** `T = 5` and `T = 10` (two records, one n each, n = 2,000). The source's coverage
  falls at `T = 30` on its complex law; this row claims only the node counts it passes. A
  `T = 20` reporting record is added if the smoke cost allows it within the budget the design
  review accepts (Q4).
- **Arms on the same draws.** J (gated): `LTMLE(n_folds=5, joint_learner=TDTransformer())`.
  S (comparison, reporting): the shipped cross-fitted `LTMLE` with the default Super Learner on
  every nuisance. G (control): the shipped fit with main-terms learners; coverage gate below 0.85
  with power at least 0.99.
- **Rows.** Per record: the two regimen risks and the difference, three gated calibration rows for
  J. R by the arm-pooled rule (planning figure R = 3,200 per record).
- **Cost.** Smoke on this machine: a 2-layer, 32-wide transformer over 800 units and 31 tokens,
  100 epochs, about 9 s per epoch-batch pass set when the target needs ten counterfactual passes;
  the followers-only design needs one counterfactual pass per regimen, so the planning figure is
  about 30 s per fold fit at `T = 10`, 150 s per replicate, about 135 CPU-h at R = 3,200, and about
  half that at `T = 5`. Total about 200 CPU-h for J, plus S (about 20 CPU-h). The declaration
  re-estimates from a smoke of the real learner.
- **Registration.** A longitudinal row per passing record, keyed on the joint-learner options and
  the node count (section 3.5), licensing `wald` for the cross-fitted fit. A record that fails
  after diagnosis leaves the joint fits at that node count without a row, so their intervals read
  experimental; the docs state the measured node counts.

### 5.4 Where they run

Python only, so the cloud is a candidate for each. The local queue holds items 62 to 66 (the X6
bootstrap runs first, 400+ CPU-h at the laptop's rate) and torch is not installed there, so a
local start is days away. The cloud estimate is work / (rate × runners) + 1 h per runner: S-a on
one runner (about 10 wall-clock hours on 4 cores), S-b on one, S-c sharded over four runners
(about 15 wall-clock hours each). Each brief records the smoke rate and the choice.

## 6. Plots and assessment

### 6.1 Parts (a) and (b)

They add no estimator, engine, target, option, result class, fitted method, estimand or support-key
value. Every plot in `cleverly.plotting` (`balance`, `bootstrap`, `calibration`, `confounding`,
`curve`, `forest`, `influence`, `learners`, `notes`, `overlap`, `repeats`, `sensitivity`,
`targeting`, `weights`, `zipper`) and every assessment operation reads the result, not the learner
class, so each is **unchanged**, with two exceptions the implementation must handle:

- `nuisance_models` and the `learners` plot read `SuperLearnerDiagnostics` per node. A bare MLP has
  none, like any bare learner (unchanged). `HazardNetwork` returns `NetworkDiagnostics` per fold in
  `InitialHazards.diagnostics`; the report and the plot must accept it or skip it with a note.
  Test: `nuisance_models()` and `plotting.learners` on an S-b-style fit.
- Every operation with `execution="refit"` (`refute`, `truncation_curve` on the longitudinal
  family, `calibration`, `risk_comparison`, `stability`, `targeting_curve`) clones and refits the
  learners, so it runs with a torch learner; the sweep gains one kind each, `tmle_torch_mlp`
  (cross-fitted `TMLE` with both MLP learners) and `ltmle_hazard_network`, in
  `tests/unit/_capability_sweep_support.py` `KINDS`, so each row is asked (the sweep module carries
  the `torch` marker for those kinds only).

### 6.2 Part (c)

Adds one option (`joint_learner=`) and two support-key option values. No new result class, estimand,
target family or fitted method. For a joint fit:

| operation / plot | status | how |
| --- | --- | --- |
| `support`, `score_equations`, `corrections`, `influence`, `curve`, `forest`, `notes`, `weights`, `overlap`, `balance`, `zipper` | supported, unchanged | they read the targeted result, the mechanism and the influence curves, which the joint path fills as the shipped path does; sweep kind `ltmle_joint` |
| `nuisance_models`, `plotting.learners` | supported | per-fold `NetworkDiagnostics` (train and validation loss, best epoch) in place of per-node Super Learner diagnostics; test on a joint fit |
| `calibration` (plot and operation) | supported | out-of-fold `Q̂_t` and mechanism predictions exist per node |
| `refute`, `truncation_curve`, `targeting_curve`, `stability`, `risk_comparison`, bootstrap (`plotting.bootstrap`), `repeats` | supported through refit | each refits the estimator, which retrains the networks; cost is noted in the docs |
| `simulated_confounding` and other replays that read the replay recipe (`_LongitudinalReplayRecipe`, `estimator.py:1600`, which stores `outcome_learner`) | supported: the recipe stores the joint learner and the replay refits it on each replayed panel | test: one replay of a joint fit runs and its zero-strength replay reproduces the fit's estimate |
| `sensitivity` bounds (E-value, omitted-variable) | unchanged | they read the estimate and its SE |
| `targeting` plot | supported | the per-node fluctuation is the shipped one |

The sweep's `KINDS` gains `ltmle_joint`; `test_sweep_coverage.py` then sees the two new option
values covered. The plot result matrix (`tests/unit/test_plotting_result_matrix.py`) gains the
joint fit's result as an `LTMLE` result kind, or an owned exemption if the matrix keys on result
class only (the implementation reads it and says which).

## 7. Docs

- `docs/technical-reference/nuisance-learners.md`: a section "Neural-network learners" (the extra,
  the defaults, early stopping inside the training fold, reproducibility on CPU, the theory gap of
  section 2.2 in its words), the three learners in "Other learners", and rows in "The checks that
  exist" for each test file and study.
- `docs/technical-reference/longitudinal-tmle.md`: under "Hazard-based survival targeting", the
  hazard network; a new subsection "The Deep LTMLE joint learner" (section 2.3: tokens, heads, the
  followers-only TD loss and why, cross-fitting, the refusals, the measured node counts).
- `docs/technical-reference/evidence.md`, `index.md` and `method-evidence/` pages for the three
  studies; Python property evidence, no comparator.
- Installation in `README.md` and `docs/getting-started` (the extra and the CPU wheel line).
- `docs/development/contributing.md`: the torch CI job under "Add an optional dependency".
- API reference for `cleverly.learners.torch`; `tests/docs_map.py` gains the new modules.
- `docs/roadmap.md`: X94 leaves the roadmap in PR C and joins the delivered page; PRs A and B
  edit the X94 section to say which parts shipped.

## 8. Order of work and dependencies

1. **PR A** (part (a) + extra + CI job + core): code, tests, implementation review, S-a declared,
   design reviewed, run, registered; then the PR, merge.
2. **PR B** (part (b)) on a branch from A's head while A's study runs: code, tests, review, S-b;
   PR after A merges.
3. **PR C** (part (c)) from B's head: code, tests, review, S-c (the longest run); PR after B.

No dependency on another open row. X91 and X6 touch `hazard.py` but not `fit_hazards`'s top;
the branch is a new early return, so a conflict is unlikely. X80 (ratio trim on the hazard path)
touches the hazard preflight; PR B adds its checks in their own function.

## 9. Open questions, with recommendations

- **Q1. Followers-only TD loss or every history (section 2.3)?** Recommend followers only: exact
  with one counterfactual pass per regimen, the same rows the shipped recursion regresses, and the
  only rows the targeting reads. The every-history loss of eq (12) costs one pass per node and
  trains `Q̂_t` on histories the estimator never evaluates.
- **Q2. What a red gated cell in S-a or S-b does to labels.** The covering point and hazard rows
  name no learner, so a red MLP cell would not change any label. Recommend: a red cell that the
  diagnosis reads as a finite-sample red registers a learner-named row (`SupportRow.learners`)
  with a shortfall for the measured configuration only, which needs the generic row to exclude
  those learner classes (two matching rows raise, `_support.py:1813`); a defect is fixed in the row.
- **Q3. Defaults of the MLP and the transformer.** Recommend the values of sections 3.3 and 3.5,
  measured by the studies; a later change of default regenerates the study.
- **Q4. A `T = 20` record for S-c.** Recommend adding it as reporting if its smoke keeps S-c under
  about 300 CPU-h; the source's coverage loss at 30 nodes makes the 20-node reading informative.
