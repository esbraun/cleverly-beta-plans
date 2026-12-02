# X94 plan: PyTorch training core and the Deep LTMLE joint learner

Rev 3.7, 2026-11-30

Base: cleverly-tmle `main` @ 305c37ce3. Every `file:line` below is at that commit, except in
section 3.5 (bee56c35e; a bare `_core.py:N` there is at 0e49aed29, and each function it names keeps
its name at #934's head 348b40551), section 3.6 (5f1555d56) and where a line names its own commit.
Row branch in both repos: `claude/project-thread-uaoq5d`. In cleverly-tmle it carries PR #934 and
then K1; K2 and C each get their own branch, named in `progress.md` as it opens (section 8).

## 0. Sources and policy

| source | version read | locator | what it gives |
| --- | --- | --- | --- |
| Shirakawa, Li, Wu, Qiu, Li, Zhao, Iso and van der Laan, "Longitudinal TMLE with temporal-difference heterogeneous transformer", PMLR 235 (ICML 2024) | published PMLR PDF (read 2026-11-07 for X91, `X91-sources.md` 8.1; Sections 4, 4.2, Appendices F and I re-read 2026-11-29 from the PMLR PDF) | Sec 4 eqs (8)-(17), Alg 1; Sec 4.2 Thm 4.1 (18), eqs (19)-(24), Alg 2, Alg 3, Lemma 4.4; App C Thms C.1, C.2; App D; App F; App I eqs (45)-(46); Tables 1, 5 | part (c) in full: the data order `(W, L_t, A_t, C_t, Y_t)`, the sequential means `Q_t`, `V_t`, the TD loss `L(Q̂_t, E_{g_{t+1}} Q̂_{t+1})` with `Q̂_τ` trained on `Y_τ`, the shared transformer with `π̂_t` heads after each `L` token and `Q̂_t` heads after each `A` token (16)-(17), the joint loss `Σ_t L^Q_t + α L^e_t (+ β L^c_t)` (14), (46); sequential per-node targeting from the network's `Q̂_t` with no re-regression solves the EIF (Lemma 4.4, Alg 3); the remainder is a sum over nodes of products of the `Q` error and the cumulative-mechanism error (Thms C.1, C.2); hyperparameters chosen on a 30% validation split, no cross-fitting (App F); the Deep LTMLE⋆ row of Table 1 covers 0.99 / 0.95 / 0.78 at τ = 10 / 20 / 30 on the complex survival law, 100 replications (the plain Deep LTMLE row reads 0.99 / 0.96 / 0.75); limits: one cause, no visit process, discrete time (Sec 6). App I writes `C_t = 1` for "censored"; the package writes `C_t = 1` for "still observed after `t`" (`data.py:15`), and this plan uses the package's convention throughout |
| `dltmle` 0.0.11 code | read for X91 (`X91-external-code-review.md` d1-d6, `X91-sources.md` 8.1 last paragraph) | `function/fit.py`, `model/dltmle.py` | no sample splitting (d1); silent clip of the cumulative weight at 100 (d2); the TD loss is semi-gradient (the counterfactual pass is detached); one `fit()` per fixed treatment array, binary `A` |
| Farrell, Liang and Misra, "Deep neural networks for estimation and inference", *Econometrica* 89(1):181-213 (2021), doi:10.3982/ECTA16901 | published journal text (`rows/X94/sources-farrell.md`) | Theorem 1, p. 189; Theorem 3, pp. 194-195 | a rate for the exact empirical-risk minimizer over a ReLU MLP class, for least-squares and logistic losses; it covers no optimizer's output and no transformer, which is the gap the next paragraph states |

What no source here gives: a rate for a transformer trained by stochastic gradient descent with
early stopping. A cross-fitted joint fit therefore rests on cross-fitting (so no Donsker or
leave-in condition is needed) plus a product-rate assumption that is stated, not proved. The user
judges that assumption on their own data, with the package's learner checks (`nuisance_models`,
`refute`), which row X130 extends.

**Policy (Eric, 2026-11-29 and 2026-11-30; `guide/decisions.md`, `guide/x129-assessment.md`, Path
B with B2).** The library tracks no nuisance learner and maintains no nuisance learner code: "keep
the core and delete the mlp layer unless its needed for an estimator, study, validation method etc-
we dont want to maintain nuisance code. the user needs to bring their own nuisance estimator". So:

- the package ships no neural-network nuisance learner. `TorchMLPRegressor` and
  `TorchMLPClassifier` leave in cleverly-tmle PR #934, and no hazard network is built. A user who
  wants a network in a nuisance slot brings a scikit-learn-compatible estimator, which may wrap a
  PyTorch model;
- the shared training core stays, because the joint learner of part (c) trains with it;
- the joint path of part (c) is estimator code that accepts no arbitrary nuisance (assessment
  section 1, kind 3), so it keeps its support-key option and is validated by a reduced study, S-c
  (section 5.1);
- the row adds no learner-certificate mechanism and no learner-specific support label (section
  3.4).

## 1. Scope

Summary for TRACKER: (a) the shared torch core, delivered (cleverly-tmle #927, trimmed by #934);
PR K, the estimator-wide `keep_learners=`, as K1 (point family) and K2 (longitudinal); PR C,
`LTMLE(joint_learner=TDTransformer())` with its access hooks and the reduced study
`deep-ltmle-crossfit` at T = 5 (about 110 CPU-h, cloud). K is gated by tests only.

### Ships

- **(a) The shared training core** `cleverly.learners.torch._core`, with its public types
  `ModuleSpec`, `TrainingData`, `TrainStep` and `TrainingRecord`, the optional extra
  `torch = ["torch>=2.2"]` and the `torch-tests` CI job (sections 3.1, 3.2). Delivered: #927
  merged it with the MLP learners, and #934 removes the learners and keeps the core, whose tests
  drive it through a test-only wrapper (`tests/unit/_torch_core_learner.py`, `CoreRegressor`).
- **(c) `TDTransformer`** in `cleverly.learners.torch` and **`LTMLE(joint_learner=...)`**: the
  Deep LTMLE joint learner. One decoder-only transformer per outer fold whose heads give every
  node's treatment mechanism, censoring mechanism and sequential mean `Q_t` under every regimen
  and horizon of the fit, trained with the temporal-difference loss. Its out-of-fold predictions
  replace the untargeted fold recursions and the learned mechanism factors of the cross-fitted
  iterated-mean `LTMLE` (`sequential.py:5567`, `sequential.py:1368`); the shipped pooled per-node
  fluctuation (`sequential.py:5837`) targets them unchanged. It is built on the core's access
  hooks from the start (section 3.5): constructor parameters, and factories and hooks that hand
  the user the torch module, optimizer, scheduler and training loop, with the fitted module and its
  input map afterwards.
- **Fold learners on the result (section 3.6, PR K)**: `keep_learners=True` on every estimator
  that fits nuisance learners keeps each fold's fitted learner, for any learner, and the joint
  path's fold networks. K1 covers the point family, K2 the longitudinal family. `CTMLE` and the
  continuous-time engines refuse it by name.

### Supported compositions that need a word

| composition | status | how, and the test |
| --- | --- | --- |
| joint learner with declared known mechanisms (`treatment_probabilities=`, `censoring_probabilities=` whenever the declarations are not tilted (`mechanism_law` left at `None` or `"target"`, or `"sample"` with constant weights or 0/1 declarations); `Mechanism.known_treatment_nodes`, `sequential.py:390-396`) | supported, experimental label | a declared factor is kept as declared; the corresponding head is trained (it shapes the shared representation) and not read. The key then carries `known_treatment@t` or `known_censoring@t`, which the S-c row does not declare, so the fit reads experimental (S-c's arm K measures this path, section 5.1, but registers no row). Test: a fit with a declared treatment factor at every node gives a `Mechanism` whose treatment factor equals the declaration bitwise |
| joint learner at nodes with no censored unit (`Mechanism.no_censoring_nodes` / `no_censoring_folds`, `sequential.py:379-389`) | supported | the factor at such a node is exactly 1, as the shipped path sets it; the head's prediction there is not read. Test: on a panel with no censoring at node 2, the factor at node 2 is 1.0 exactly |
| joint learner with an explicit `treatment_learner=` or `censoring_learner=` | supported | the shipped `fit_mechanism` fits that factor and the network's heads for it are not read (section 2.3) |
| joint learner with clusters and observation weights | supported, experimental label | the loss is weighted, folds carry the cluster groups, the pooled fluctuation reads `data.weights` (`sequential.py:5938`). The S-c row fixes `dependence` and `weighting`, so such a fit reads experimental (section 5.1, "Registration") |

### Refused, with the text the code raises

Each refusal is a `CapabilityError` raised before any learner runs, with the `Refusal` reason
code shown, unless the row says otherwise. Only K1's interim refusal is an `IMPLEMENTATION_GAP`;
each says what is missing.

| request | reason code | text |
| --- | --- | --- |
| `TDTransformer` without PyTorch installed | `ImportError` at `fit_panel` (construction must work without torch so a pickled template can be inspected) | "`TDTransformer` needs PyTorch. Install it with `pip install cleverly[torch]`, or install the CPU wheel first with `pip install torch --index-url https://download.pytorch.org/whl/cpu` and then `pip install cleverly[torch]`." (`require_torch`) |
| `joint_learner=` beside `outcome_learner=` or `pseudo_learner=` | configuration | "`joint_learner` fits every node's sequential mean, so `outcome_learner` and `pseudo_learner` have nothing to fit. Pass one or the other." |
| `joint_learner=` with competing risks, `eliminate=`, separable effects, more than one cause | `API_REDIRECTION` | "The Deep LTMLE joint learner is defined for one cause (Shirakawa et al. 2024, Section 6). This fit has {n} causes. Use `outcome_learner=` with the shipped recursion." |
| `joint_learner=` with a repeated outcome (`Repeated`, where `Y_s` enters the history of later nodes) | `API_REDIRECTION` | "The joint learner's tokens carry a survival or end-of-follow-up outcome. A repeated outcome is part of the history of later nodes, which its layout does not encode. Use `outcome_learner=`." |
| `joint_learner=` with `survival_model="hazard"`, `msm=`, `node_bounds=`, `ratio_trim=`, a `markov_order`, a learned regimen, `SDR`, `IPSI` or a baseline estimator | `API_REDIRECTION` | "`joint_learner` replaces the untargeted iterated-mean recursion of `LTMLE` and nothing else. {option} changes {what it changes}, which the joint learner does not fit." |
| `joint_learner=` with a known stochastic policy or a modified treatment policy at a node | `API_REDIRECTION` | "The joint learner is trained on the units that follow each regimen, with one counterfactual pass that sets every treatment to the regimen's arm and every censoring indicator to observed. Under a stochastic policy every unit follows, so the target of node t needs the observed earlier treatments with only node t+1 moved, one pass per node, which is not built. Static arms and deterministic rules are supported." |
| `joint_learner=` with a treatment node that is not binary (several levels, continuous or mixed) | `API_REDIRECTION` | "The joint learner's treatment heads are binary, as in the source's code and simulations. Node {t} is {kind: 'categorical with k levels' / 'continuous' / 'mixed'}." |
| `joint_learner=` where a declared factor is read in the weighted sample and estimated as a tilt (`tilts_node_declarations(data)`: `mechanism_law="sample"` with non-constant weights and a declaration that is not 0/1, `data.py:631-640`) | `API_REDIRECTION` | "These declared probabilities are read in the weighted sample, so the fit estimates a tilt of each with that node's learner, which the joint learner's heads do not fit. Declare them for the target population (`mechanism_law=\"target\"`), or use `outcome_learner=`." |
| `joint_learner=` with a time-varying covariate that is not numeric | `API_REDIRECTION` | "The joint learner embeds each node's covariates as numbers. {column} is {dtype}; encode it before the fit." |
| a misused access hook on `TDTransformer` (a live module, optimizer or scheduler; a module that reuses another fold's trained tensors, mixes units, or reads a later token; a bad output shape; a bad `train_fn` return) | `TypeError` or `ValueError`, from `_validate_joint_learner` when `LTMLE` is constructed (live objects, section 3.3) and from `fit_panel`; not a `CapabilityError` | the texts of sections 3.5.2, 3.5.4, 3.5.5 and 3.5.8 |
| `keep_learners=True` on `CTMLE`, or (through `Runtime` and the method route) the continuous-time engines; while only K1 has merged, on the longitudinal family | `MethodConfigurationError` before any learner; K1's longitudinal refusal is an `IMPLEMENTATION_GAP` that names K2 | the texts of section 3.6 |

`joint_learner=` with `n_folds=1` is allowed. The point estimate is reported and its interval is
labelled by the support rows. The S-c row is keyed on cross-fitted splitting, so no row covers an
in-sample joint fit and it reads experimental by the nearest-row reason; the docs add that the
network fits and predicts the same rows (`X91-external-code-review.md` d1).

### Out of scope

Any nuisance learner (policy, section 0); GPU execution in the package's loop (the learner runs on
CPU; a `device=` parameter is not added because the reproducibility claim is CPU-only and CI
cannot test a GPU; a `train_fn` may train on any device and the package predicts on CPU, section
3.5.1); hyperparameter search inside the learner beyond early stopping; lightning, pycox, optuna
or tensorboard; a transformer for continuous-time fits.

## 2. Theory

### 2.1 Where the network enters

`LTMLE` stays the shipped TMLE. The network supplies the initial fit: every node's `Q_t` and
mechanism factor. The targeting step, the influence curve and the variance are the shipped ones
for the estimand. No estimand, identification argument or influence curve changes in this row.

### 2.2 Remainder and the conditions an interval rests on

The second-order remainder is the shipped LTMLE one,
`Σ_t E[(dg_{1:t}/dπ̂_{1:t}) (∫V_{t+1}(η̂) dη_{t+1} − Q_t(η̂)) d(π_{1:t} − π̂_{1:t})]`
(Shirakawa et al. Thm C.1), products of the node-`t` regression error and the cumulative
mechanism error up to `t`.

With `K ≥ 2` outer folds the empirical-process term is `o_P(n^{-1/2})` given L2 consistency of the
fold fits, with no Donsker condition (the cross-fitted construction the shipped `n_folds>1` fits
already cite, Díaz, Williams, Hoffman and Schenck 2023, Sec 5.2 and Thm 3). The interval then needs
each product above to be `o_P(n^{-1/2})`. No theorem gives that rate for the transformer as the
package trains it (section 0). The docs say: "the interval assumes each nuisance converges in L2
fast enough that the products of the errors are `o(n^{-1/2})`; no theorem shows that this network,
trained as the package trains it, does so. You check it on your own fit."

Because the product remainder vanishes whenever the two residuals are orthogonal, a misspecified
learner only shows a failure on a law where the `g` residual and the `Q` residual share a
direction, so the S-c law puts the same nonlinear term `f(W)` in both. The same product hides some
seam errors. An arm with the mechanism declared at the truth (S-c's K)
has a zero remainder whatever `Q̂` is, provided each node's initial is a function of the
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
the declaration (section 5.1).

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
| `diagnostics` | empty (the field is typed `SuperLearnerDiagnostics`); the per-fold training record goes to a separate `NetworkDiagnostics` field on the result's nuisance record (section 3.3) |

**Mechanism.** By default the treatment and censoring factors are the network's heads, bounded by
`g_bounds` on the cumulative product as every fit is (d2: no fixed clip). A declared factor and a
node with no censored unit keep the shipped values (section 1). An explicit `treatment_learner=` or
`censoring_learner=` replaces the corresponding heads; the network is then still trained with the
auxiliary losses (`α`, `β` unchanged) because they shape the shared representation (Shirakawa et
al. App F), and the heads are simply not read.

### 2.4 Linear-remainder check

No estimator here fits a reduced regression or mechanism on an estimated index. The network
regresses on the covariate history; the TD target `V̂_{t+1}` is an estimated pseudo-outcome, as in
every sequential regression, and its error enters the remainder only through the product with the
mechanism error (Thm C.1). The shared representation does not condition any regression on a fitted
index. Verdict: **no linear-remainder term**; intervals ship wherever a registered row covers the
fit, and S-c needs no estimated-index cell for this reason.

## 3. Code

### 3.1 The extra and CI (delivered)

#927 added, and #934 keeps: `torch = ["torch>=2.2"]` under `[project.optional-dependencies]`, not
in `all` or `dev` (the Linux PyPI wheel pulls several GB of CUDA runtime); a `torch` pytest marker;
the `torch-tests` CI job on 3.12, which installs the CPU wheel through `./.github/actions/setup-env`
and runs `pytest -q -n auto --dist loadgroup -m torch` with `CLEVERLY_REQUIRE_TORCH=1`, and on which
`tests-verdict` depends; `tests/unit/_torch_support.py`, whose `import_torch()` skips a module when
torch is missing and fails it under `CLEVERLY_REQUIRE_TORCH=1`. The core imports torch only inside
functions, so `typecheck` and `docs` run without it. PR C adds no extra and no job.

### 3.2 Shared training core (delivered)

`src/cleverly/learners/torch/_core.py` at #934's head 348b40551 holds what part (c) trains with:
`require_torch`; `resolve_seed` (with `seed_unset` giving a seeded fit's unset learner the
enclosing seed); `generator_for` and `linear_layer`, which initialize from a local
`torch.Generator`, so the default path neither reads nor moves torch's global generator and fits
on threads do not race on it; `fit_threads`, which sets `torch.set_num_threads` to an integer
`get_thread_limit()` and restores it; `standardize`, `validation_split` and `mini_batch_loss`; the
hook machinery of section 3.5 (`PackedHooks`, `live_torch_object`, `nested_learners`,
`user_random`, the fresh-tensor registry, `check_row_independence`, `build_optimizer`,
`build_scheduler`); and `train`, the AdamW loop with a validation split, patience-based early
stopping and best-weight restoration, which returns a `TrainingRecord`. The reproducibility claim,
in the docs in these words: "the same data, seed and thread count give bitwise-equal fits on one
machine and one PyTorch build". `tests/unit/test_torch_core.py` (56 tests) drives the core through
the test-only `CoreRegressor`. The transformer stores its `state_dict` as NumPy arrays and rebuilds
its module, with torch, to predict.

### 3.3 Part (c): `src/cleverly/learners/torch/transformer.py` (new) and the LTMLE seam

- `TDTransformer(d_model=32, n_heads=4, n_layers=2, d_ff=64, alpha=1.0, beta=1.0,
  lr=1e-3, weight_decay=1e-4, batch_size=64, max_epochs=300, patience=20,
  validation_fraction=0.2, random_state=None)` plus the access parameters of section 3.5.1, with
  `fit_panel(tokens, masks, regimens, horizons, weights) -> self` and
  `predict_panel(tokens, regimens, horizons) -> JointPredictions` (per regimen and horizon the
  `(n, T)` `Q̂` at the observed history and the `(n, T)` `Q̂` from the regimen pass, and the
  `(n, T)` treatment and censoring probabilities at the observed history). It knows nothing of
  `LongitudinalData`.
- `src/cleverly/longitudinal/joint.py` (new): `panel_tokens(data)` (public, section 3.5.8) builds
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
  package's training, its reading positions and the causality probe of section 3.5.8 always run.
  A check of method identity would admit a subclass that keeps `fit_panel` and `predict_panel` and
  overrides what they call (the probe, the training call, `predict_heads`, `__init__` or
  `get_params`), and `sklearn.clone` keeps the subclass. Nothing needs a subclass, because
  `module=` is the extension route. It refuses any other object, every subclass included, with
  `TypeError`: "`joint_learner` takes a `TDTransformer`: the joint path needs the package's own
  training, head reading and causality probe. To use your own network, pass it as
  `TDTransformer(module=...)`." It then refuses a live torch object in any hook parameter
  (section 3.5.2), since no shared learner check does this now. PR C owns this validator; nothing
  outside it validates the joint slot. The section 4 seam stub reaches the estimator by
  monkeypatching in the test, not through this option. The preflight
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
  (`LearnerKey("joint")`, section 3.6), and `initial_estimates` per node as the shipped path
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

### 3.4 Support labels

The package ships no nuisance learner, so the row adds no learner-specific support label, no
`SupportRow.excluded_learners` and no learner-named row: #927 merged without them, and #934 leaves
none behind. A user's own network in a nuisance slot reads the rows that name no learner, as any
user learner does. An in-sample fit with an adaptive learner is X129's general Donsker gate. The one
label this row adds is the joint path's support-key option (section 3.3). When #934 merges, the
X129 thread gets a hand-over message: the package ships no torch nuisance learner and no network
qualifier. `progress.md` records that it was sent.

### 3.5 User access to the network (part C)

Eric's requirement, 2026-11-29: "make it easy for the user to access the pytorch object so training
and inference can be handled as the user desires in a high level (pass parameters to
instantiation/training/inference) to accessing the object and lower level pytorch functionality
for these steps".

The core already holds the hooks (section 3.2); PR C exposes them on `TDTransformer` at two levels:

- **High level.** Constructor parameters for the architecture, the training and the prediction.
- **Low level.** The user supplies the torch objects: a module factory, an optimizer factory, a
  scheduler factory, a per-step hook, or a whole training function. After the fit the user gets
  the trained `torch.nn.Module` back, with the input map that turns a panel into its tokens.

The estimator still does the cross-fitting, the targeting and the inference. Every hook is called
on fresh objects in each fold (section 3.5.2), and the package checks the two properties
cross-fitting and the joint path need from a user module: each unit is predicted on its own, and
each head reads only earlier tokens (the causality probe, section 3.5.8).

#### 3.5.1 The parameters

Each defaults to `None` (or the value shown), which is the default fit:

| parameter | type | what it does | refused with |
| --- | --- | --- | --- |
| `module` | `callable(spec, generator) -> torch.nn.Module` | builds the network in place of `TDTransformerModule`. `spec` is the frozen `JointSpec` (section 3.5.4); `generator` is the fit's seeded `torch.Generator` (section 3.5.3) | a live `nn.Module` instance (section 3.5.2) |
| `param_groups` | `callable(module) -> list[dict]` | builds the optimizer's parameter groups, for per-layer learning rates or no weight decay on biases. Without it the optimizer receives `list(module.parameters())` | groups whose parameters are not the module's |
| `optimizer` | `callable(params) -> torch.optim.Optimizer` | builds the optimizer from `params`, for example `functools.partial(torch.optim.SGD, lr=0.05, momentum=0.9)`. Replaces AdamW | a live `Optimizer`; a non-default `lr` or `weight_decay` beside it (they would be ignored) |
| `lr_scheduler` | `callable(optimizer) -> scheduler` | builds a scheduler. A `ReduceLROnPlateau` receives the validation loss, or the training loss when nothing is held | a live scheduler |
| `lr_scheduler_interval` | `"epoch"` (default) or `"step"` | when the package steps the scheduler: after each epoch, or after each mini-batch update | `"step"` with a `ReduceLROnPlateau`; a non-default value beside `train_fn` |
| `train_step` | `callable(step: TrainStep) -> None` | replaces one mini-batch update. `TrainStep` holds `module`, `optimizer`, `scheduler` (or `None`), `closure`, `rows` and `epoch`; `closure()` zeroes the gradients, computes the weighted batch loss, calls `backward()` and returns the loss | beside `train_fn` |
| `train_fn` | `callable(module, data: TrainingData, *, generator) -> TrainingRecord \| None` | replaces the whole loop of `_core.train` (section 3.5.5) | beside `param_groups`, `optimizer`, `lr_scheduler`, `train_step` or `keep_optimizer_state=True` |
| `keep_optimizer_state` | `bool`, default `False` | keeps the optimizer's `state_dict` at the kept (best) epoch as `optimizer_state_` (section 3.5.7) | with `train_fn` |
| `predict_batch_size` | `int \| None` | units per forward pass. `None` gives 4,096 | non-positive |

The high-level parameters are those of section 3.3 (`d_model`, `n_heads`, `n_layers`, `d_ff`,
`alpha`, `beta`, `lr`, `weight_decay`, `batch_size`, `max_epochs`, `patience`,
`validation_fraction`, `random_state`). Early stopping and best-weight restoration stay in the
package's loop under `param_groups`, `optimizer`, `lr_scheduler` and `train_step`; under
`train_fn` they belong to the user.

No loss parameter: the `Q̂` heads estimate the sequential means, and another loss would estimate a
different function that the estimator would then target from without saying so. A user who wants
another loss writes a `train_fn`, which receives the joint loss (`TrainingData.loss`) and may
ignore it. `alpha` and `beta` stay, because they weight auxiliary heads and leave the `Q̂` target
alone.

No `device=` parameter (section 3.5.12). A `train_fn` may move the module to any device; when it
returns, the package moves the module back to CPU in `float32` before it extracts the weights. The
docs say the GPU route is not tested in CI.

#### 3.5.2 Cross-fitting: factories only, refused instances, fresh modules

Each estimator clones the learner template for each fold and each slot (`clone_learner`,
`_fitting.py`; the joint path clones its `TDTransformer` once per outer fold). `sklearn.base.clone` copies
a parameter with no `get_params` by `copy.deepcopy`, so a live module passed as a parameter would
reach each fold as a deep copy. A copy is still wrong, for three reasons:

- the copy carries weights that torch's global generator drew when the user built the module, so
  the fit's seed never reaches the initialization and every fold starts from one draw;
- a module that was already trained, for example on the full data, carries that training into
  each fold, and with it the held-out rows. That is the leak cross-fitting exists to prevent;
- a copy also carries whatever the module holds: registered hooks, caches, and a device placement.

**Rule.** `module`, `param_groups`, `optimizer` and `lr_scheduler` take factories. The package
calls each factory inside every fit, so every fold gets fresh objects.

**Refusal of live objects: part C owns it.** #934 removed the `_validate_learner` torch walk,
which served only the MLPs, so no shared code checks a learner's hooks. PR C calls
`_core.live_torch_object` (which reads `sys.modules.get("torch")`, so it never imports torch, and
passes a class, which is a factory) in two places:

- `_validate_joint_learner` (section 3.3), on each hook parameter of the `TDTransformer`, when
  `LTMLE` is constructed. The joint slot takes only a `TDTransformer` itself, never a learner
  nested in a `SuperLearner` or a pipeline, so no nested walk is needed; the refusal comes before
  any fit and the counted fits are zero;
- `TDTransformer.fit_panel`, for direct use.

Refusal (`TypeError`): "`TDTransformer(module=...)` takes a function that builds a new module, not
a module: a cross-fitted estimator fits the learner once per fold, and each fold needs a network
initialized from that fit's seed and trained on that fold's rows only. Pass, for example,
`module=lambda spec, generator: TDTransformerModule(spec, generator, encoder=...)`." The
`optimizer` and `lr_scheduler` texts follow the same pattern.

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
(`estimators/serialize.py:40`), so lambdas and closures work there, and the core's `PackedHooks`
packs set hooks into their own cloudpickle bytes, so plain `pickle` of a learner with a lambda
factory works too. A factory closing over something cloudpickle cannot pickle, such as an open
file or a lock, fails at `n_jobs>1` and at `save()`; the docs say so.

#### 3.5.3 Determinism and seeding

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

- equality with the default fit that S-c measured. The fit is a different learner (section 3.5.6);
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
  check what the function does with it (section 3.5.5).

#### 3.5.4 The module contract and prediction

`JointSpec(token_width, n_tokens, n_nodes, n_regimens, n_horizons, d_model, n_heads, n_layers,
d_ff)` (the last four from the learner's parameters; a frozen dataclass, public from
`cleverly.learners.torch`). The module maps a `TokenBatch` to `JointHeads` (section 3.5.8). The
`TokenBatch` a module receives holds the token values, the fixed type and node indices, and one
boolean `attention` tensor `(b, S, S)` that the package builds (causal and padding combined). It
holds no per-position follow, event or censoring indicator, because those carry later outcomes. The
package applies the TD loss of section 2.3, the reading positions and the regimen pass, checks the
output shapes on the first batch, and refuses with the expected and the received shape.

**Unit independence.** Cross-fitting needs each held-out unit's prediction to be a fixed function
of the training fold evaluated at that unit. A user module can break this (attention across the
batch axis, `x - x.mean(0)`, a normalization that reads the batch's statistics in `eval()`), and
its prediction would then depend on `predict_batch_size`. The second perturbation of the causality
probe (section 3.5.8) checks it, and refuses (`ValueError`): "The module that `module=` built gives
unit {i} a different output when the other units of its batch change, so a held-out unit's
prediction would read other held-out units. Make the module act on each unit separately." The
tolerance is `1e-5` relative to the output scale, since the outputs are `float32` and a batched and
a one-unit pass differ by rounding (the core's `check_row_independence`).

**Prediction.** The fitted state is `state_` (the module's `state_dict`, as NumPy arrays on CPU,
buffers included), the factory and `spec_`. Prediction rebuilds the module once per learner object
(factory, then `load_state_dict(strict=True)`), then runs `eval()`, `torch.no_grad()` and
`fit_threads`, in chunks of `predict_batch_size`; the output maps run in NumPy `float64`.
`__getstate__` drops the rebuilt module, which is a cache; this renames and backfills nothing, and
an artifact from another version still loads with `VersionMismatchWarning` only. A fitted
`TDTransformer`, and a result that keeps one under `keep_learners=True`, need PyTorch to unpickle;
`cleverly.load()` without torch raises the `ImportError` of section 3.6, which names torch. The
package refuses a non-finite parameter after training.

#### 3.5.5 The `train_fn` contract

```python
def train_fn(module, data, *, generator):
    """Train `module` in place on `data.train_rows`; return a TrainingRecord or None."""
```

`TrainingData` is a frozen dataclass, public:

| field | what it is |
| --- | --- |
| `tensors` | the fit's tensors indexed by row on axis 0, as `_core.train` takes them (`_core.py:315`): the `TokenBatch` fields |
| `weights` | `(n,)` `float32` observation weights, as passed to `fit` (raw, not normalized) |
| `train_rows`, `validation_rows` | `LongTensor` positions from the package's seeded split; `validation_rows` is empty when `validation_fraction=0` or fewer than ten rows would be held |
| `loss` | `loss(module, batch) -> (b,)`, the per-unit joint loss of section 2.3, with the TD targets built in |
| `batch_loss(rows)` | the normalized weighted batch loss the package's loop uses (`mini_batch_loss`, `_core.py:268`) |
| `settings` | the learner's high-level values (`lr`, `weight_decay`, `batch_size`, `max_epochs`, `patience`, `alpha`, `beta`), for the function to read or ignore |

Every row in `data` belongs to the training fold. A cross-fitted estimator passes only a fold's
training rows to `fit` (section 3.2 and the out-of-fold tests of section 4). Any split the
function makes for itself therefore stays inside the fold.

**Return value.** A `TrainingRecord` is stored as `training_record` and feeds `NetworkDiagnostics`.
`None` stores `training_record = None` and `n_epochs_ = best_epoch_ = None`, and the fold has no
entry in the result's `NetworkDiagnostics`: the joint fit site skips a learner whose record is
`None`. Any other return value is refused.

**After it returns** the package moves the module to CPU and to `float32`, calls `eval()`, runs
the causality probe of section 3.5.8 and the non-finite check of section 3.5.4, and extracts the
state.

#### 3.5.6 Support labels

The S-c row is keyed on `("joint_learner", "deep_ltmle")` (section 3.3), which reads neither
hyperparameters nor hooks, so a hooked or non-default joint fit keeps the row (Eric's decision,
section 3.5.12). The joint path is the library's estimator code, and the S-c row validates that
code; the theory it rests on needs one property that a user module can break: each head must read
only earlier tokens (section 2.3), or `Q̂_t` sees `Y_t`. The package therefore checks that property
on every fitted module (the causality probe of section 3.5.8) instead of trusting it. The probe
runs in `TDTransformer`'s own fit, and `_validate_joint_learner` accepts only an instance of
`TDTransformer` itself, no subclass (section 3.3), so no object reaches the row without the probe.
A user network enters only through `module=`. Docs wording, in "The Deep LTMLE joint learner": "A
network built by `module=`, or trained by your own `optimizer=`, `lr_scheduler=`, `train_step=` or
`train_fn=`, keeps the row, because the causality probe enforces the causal reads the construction
needs. The heads still estimate the sequential means and the mechanisms, and a `train_fn` that
minimizes another loss estimates something else; the targeting step then corrects only through the
mechanism."

#### 3.5.7 Fitted-object accessors

On a fitted `TDTransformer` (public, documented in the class docstring):

| accessor | what it returns |
| --- | --- |
| `build_module()` (method) | a **new** `torch.nn.Module` on each call, the factory's module with `state_` loaded, in `eval()` mode. Changing it does not change the learner. Needs torch. A method, not a `module_` property, because it builds a new object and may raise `ImportError`, which would break `hasattr` and `getattr(x, name, default)` probes |
| `to_tensor(tokens, *, device=None)` | the input map: the `TokenBatch` the module was trained on, from the arrays `panel_tokens` builds, on `device` when given |
| `predict_heads(...)` | the output map (section 3.5.8) |
| `training_record` | the `TrainingRecord`, or `None` after a `train_fn` that returned none |
| `optimizer_state_` | only with `keep_optimizer_state=True`: the optimizer's `state_dict` at the kept epoch, stored as NumPy and returned as tensors (needs torch), snapshotted with the best weights, so it matches `build_module()`; with `validation_fraction=0` it is taken at the end of training. It allows a warm restart |
| `spec_`, `state_` | what `build_module()` rebuilds from |

`JointSpec`, `JointHeads` and `TokenBatch` join the core's `ModuleSpec`, `TrainingData`,
`TrainStep` and `TrainingRecord` in `cleverly.learners.torch`. The docs show the GPU inference
route: `m = learner.build_module().to("cuda")`, then `m(learner.to_tensor(tokens, device="cuda"))`.

**Fold networks.** With `keep_learners=True` (section 3.6) the joint fit site files each fold's
fitted `TDTransformer` under `LearnerKey("joint")`, so `result.fitted_learners["joint"][k]` is fold
`k`'s network; the joint path adds no field of its own. PR C owns this filing. The docs do not
promise that refitting on `result.nuisance.folds` reproduces a fold bitwise, because the fold
learner's seed depends on the path that cloned it; the kept learner is the way to reach the fold's
fit.

#### 3.5.8 `TDTransformer`: module, heads and the causality probe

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
  `fork_rng` branch of section 3.5.3.
- **Multi-head outputs.** `JointHeads` (public dataclass) holds per-token outputs: `q` with shape
  `(b, S, R, K)` (the logits of each regimen and horizon), `treatment` with shape `(b, S)` and
  `censoring` with shape `(b, S)`, plus `hidden` with shape `(b, S, d_model)` when the module
  returns it. The package reads them at the positions in the heads table of section 2.3.
  `predict_heads(tokens, *, regimen_pass=None) -> JointHeads` returns them as NumPy, at every token,
  for the observed history or for one regimen's counterfactual pass. `predict_panel` (section 3.3)
  stays the reading the estimator uses. `cleverly.longitudinal.joint.panel_tokens(data)` is
  public, so a user can build the tokens of their own `LongitudinalData` and run a fold network
  from `result.fitted_learners["joint"]` (section 3.6) on them.
- **The causality probe.** It runs after every fit, whatever the hooks, default module included
  (a few forward passes per fold).
  - *Inputs only through the attention mask.* The module receives only the `TokenBatch` of section
    3.5.4: token values, fixed type and node indices, and the package-built `attention` tensor. No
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
    unchanged to the same tolerance (section 3.5.4).
  - Refusal (`ValueError`): "The joint learner's output at the {kind} token of node {t} moved when
    a later token or its mask changed, so a head reads its own target. Give the module the causal
    attention mask it receives (`TDTransformerModule` uses it)." The row-independence failure
    raises the text of section 3.5.4.

`TrainingData.loss` on the transformer is the full joint loss of section 2.3: regimen pass,
detached TD targets, followers only, the `α` and `β` heads and observation weights. A `train_fn`
gets the right loss without rebuilding the regimen pass.

#### 3.5.9 Scope and neutrality

PR C ships, from `main` after #934 merges: `TDTransformer` with every parameter of section 3.5.1,
`TDTransformerModule`, `JointSpec`, `JointHeads`, `TokenBatch`, `predict_heads`, a public
`panel_tokens`, the live-object refusal and `_validate_joint_learner`, the causality probe, the
accessors, the joint fit site's filing in section 3.6's store (if K has merged; otherwise K adds it,
section 3.6), the tests of sections 3.5.10 and 4, the docs of section 3.5.11, and the study of
section 5.1.

**Neutrality** (the invariant "Option defaults keep the shipped code path"). `joint_learner=None`
is the default, so every shipped `LTMLE` fit takes the shipped path. PR C changes shared
longitudinal code (`_fit_regimen_crossfit`'s optional precomputed initials, the support key's
`options`, `_plan_outcomes`, the replay recipe), so it runs the invariant's exact command at its
`main` base and at its head, `replay --all --replicates 20 --jobs 4` under one thread per BLAS,
then `compare A B --rtol 0`; the output goes into the PR body and `progress.md`. Plumbing (CI):
`joint_learner=None` written out gives an `LTMLE` fit `np.array_equal` to the omitted form, with the
same support key (pinned on the sweep's shipped kinds, section 4). PR C uses the core as #934 left
it; if it changes a core function, `test_torch_core.py` must pass unchanged. No committed manifest
records the torch modules' hashes before S-c, so PR C adds no row to
`tests/canonical/provenance-revisions.md`.

#### 3.5.10 Tests

`tests/unit/test_torch_core.py` (#934) already holds the core's witnesses and controls for every
hook (factory calls, live instances, the fresh-tensor registry, row independence, optimizer and
groups, schedulers, `train_step`, `train_fn`, seeding under `fork_rng`, device, pickling). PR C's
`tests/unit/test_torch_joint_learner.py` (torch-marked) adds the wiring of each hook into the joint
fit and the transformer's own claims. Each has a nonzero witness and a control:

| hook or claim | witness | control |
| --- | --- | --- |
| live instances refused | `TDTransformer(module=nn.Linear(3, 1))`, `optimizer=SGD(...)` and `lr_scheduler=StepLR(...)` each raise the section 3.5.2 text from `LTMLE(joint_learner=...)` construction with zero counted fits, and from a direct `fit_panel` | `module=nn.Linear`, the class, passes the check |
| hooks reach the fit | a spy `module` factory is called once per fold of a cross-fitted `LTMLE`; an `SGD` spy's `step` count equals the non-empty batches times the epochs; a `train_fn` spy receives `data.weights` equal to the observation weights and `data.train_rows` from `validation_split` at the fit's seed | `partial(AdamW, lr=1e-3, weight_decay=1e-4)` gives predictions `np.array_equal` to the default |
| fresh modules | a closure that caches one module fits fold 1 and is refused at fold 2 | a factory that returns a new `TDTransformerModule` each call fits every fold |
| out-of-fold with a user module | flipping a held-out unit's outcome leaves that fold's recorded `state_` bitwise equal | the same flip on a training unit moves it |
| `train_fn` return | `None` gives `training_record is None` and no `NetworkDiagnostics` entry for that fold | a non-`TrainingRecord` return is refused |
| accessors | `build_module()(to_tensor(tokens))` read at the head positions equals `predict_heads` to `float32` rounding; two `build_module()` calls return distinct objects | `optimizer_state_` at an overfitting fixture's best epoch has a `step` count equal to the steps up to `best_epoch_` |
| pickling | with a lambda factory, the cloudpickle round-trip predicts bitwise | `cleverly.load()` of a saved joint result with torch hidden raises an `ImportError` that names torch |
| `predict_batch_size` | a value of 7 and the default give `np.allclose(rtol=1e-5, atol=1e-6)` predictions | a non-positive value is refused |
| C: causality probe, values | a user module with no causal mask (a plain `nn.TransformerEncoder` called without the mask) is refused with the probe text | `TDTransformerModule` passes, and so does a user `encoder` that keeps the mask |
| C: causality probe, masks and passes | a module that reads `attention[:, s + 1]` in its `q` head is refused; a module whose dependence on a later token appears only when `A_s` is overwritten (it compares the regimen-pass token with an observed copy it carries) is refused by the regimen-pass probe | `TDTransformerModule` passes with the masks perturbed (every perturbed output finite, since each query row keeps its own entry) and on every regimen pass; a module that returns `NaN` at `s` is refused, not passed; on a fold with events and censoring, the probe batch holds at least two units of each stratum |
| C: row independence | a module that mixes units across the batch axis is refused | `TDTransformerModule` passes |
| C: default initialization | a default fit leaves `torch.get_rng_state()` unchanged and two fits with one seed are bitwise equal under a global `torch.manual_seed` between them | mutation control: building the encoder without `skip_init` moves the global state and fails |
| C: heads | `predict_heads(...).q` read at the `C_t` positions equals `predict_panel`'s observed-pass `Q̂`, and with `regimen_pass=r` its regimen-pass `Q̂` | `encoder=` swaps only the body: the embedding and head parameter names in `state_` match the default's |

#### 3.5.11 Docs

- `docs/technical-reference/longitudinal-tmle.md`, "The Deep LTMLE joint learner": the parameters
  of section 3.5.1, the factory rule and why (3.5.2), the guarantees and non-guarantees (3.5.3),
  the module contract, unit independence and pickling (3.5.4), the `train_fn` contract (3.5.5),
  the label paragraph of 3.5.6, the accessors and the GPU-inference example (3.5.7),
  `TDTransformerModule`, `JointHeads`, `predict_heads`, `panel_tokens`, the causality probe, and
  `fitted_learners["joint"]`.
- `docs/user-guide/methods-learners.md`: two worked examples on a joint fit. High level: SGD with a
  cosine schedule through `optimizer=` and `lr_scheduler=`. Low level: a `module=` factory with a
  user `encoder`, then `build_module()` and `predict_heads` after the fit.
- `docs/technical-reference/scope-and-refusals.md`: the refusals of sections 3.5.2, 3.5.4, 3.5.5
  and 3.5.8.
- `docs/api/learners.md`: the new public names. The `docs` job runs without torch and with `-W`,
  so autodoc cannot import `TDTransformerModule` (section 3.5.8). Its entry is hand-written (the
  signature and the docstring's summary), unless the docs config can mock torch for that page
  alone (`autodoc_mock_imports = ["torch"]` scoped to it), which the implementation checks first.
  `tests/docs_map.py`: `transformer.py`, `_transformer_module.py` and `longitudinal/joint.py` join
  the areas of the torch core and the longitudinal estimators.
- `docs/user-guide/run-time-and-memory.md`: the joint fit's cost, a kept fold network's size, the
  `optimizer_state_` cost (about twice the parameters for Adam) and `predict_batch_size`.
- The S-c method-evidence page, "Limitations": "measured at the defaults, with no hook set; a
  hooked joint fit keeps the row because the causality probe enforces the causal reads the
  construction needs; the rate condition is the user's, as for any learner".

#### 3.5.12 Decisions (Eric)

- **No nuisance learner code** (2026-11-30): the MLP learners leave in #934 and no hazard network
  is built; the core stays for part (c) (section 0).
- **No high-level `device=`** (2026-11-29). CI cannot test a GPU and the reproducibility claim is
  CPU-only; a `train_fn` trains on any device, and `build_module()` with `to_tensor(...,
  device=...)` gives GPU inference.
- **Fold learners stay in X94** (coordinator, 2026-11-30): an estimator-wide `keep_learners=`, for
  every learner, ships as PR K (section 3.6), and the joint path uses its store.
- **A hooked joint fit keeps the S-c row**, with the causality probe of section 3.5.8 (masks,
  strata, both passes, other units) enforcing the causal reads the construction needs, and
  `_validate_joint_learner` (section 3.3) making sure the probe runs.
- **`optimizer_state_` is opt-in** (`keep_optimizer_state=True`).
- **No loss options.** Each would change the function a head estimates; `train_fn` remains the
  explicit route.

### 3.6 Fold learners on the result: `keep_learners=` (PR K)

Code read for this section: cleverly-tmle `main` @ 5f1555d56 (no file under `src/` differs from
bee56c35e); a bare `file:line` here is at that commit. Today no estimator keeps a fitted fold
learner (R6-m2, `impl-review-a.md`). `cross_fit_companion` (`estimators/_nuisance.py:1247`) fits
each fold in `run_fold` (`:1431`) under `map_parallel` and hands back predictions, companion
values, Super Learner diagnostics and a `MechanismFit`, never the model, "which a process pool
does not hand back" (`:1466`). Its `models=` keeps only the in-sample fit of a stacked equation
(`:1328`), and the longitudinal `keep_models=` (`longitudinal/sequential.py:1376`) keeps
in-sample mechanism models for the baselines. Both stay as they are. So a user cannot reach the
trained network, or any learner, of a cross-fitted fit, which is where Eric's requirement
(section 3.5) is met.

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
   Part C adds one more, the joint fit site, whose `TDTransformer` fits through its own
   `fit_panel`; it calls `file_fit` per fold.

**Coverage tests** (the gate that a new fit site cannot keep nothing):

- *Static fit sites.* `tests/unit/test_keep_learners_sites.py` walks the AST of `src/cleverly`
  and lists every call of a learner fit method: `fit`, `partial_fit`, `fit_transform`,
  `fit_predict`, and the fit methods of the learner protocols in `learners/_fitting.py`, read from
  the protocols, and `fit_panel` once PR C adds it. A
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
the translation serves results without the option too. This replaces section 3.5.4's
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

**Part C uses the same store.** Under `keep_learners=True` the joint path files each fold's
`TDTransformer` with `file_fit` under `LearnerKey("joint")` and adds no field of its own, so a
network is kept only when asked, like every other learner. Part C owns this filing. It does not
wait for K2: whichever of C and K2 merges second adds the joint site's `file_fit` and its label,
and the static test of PR K then fails a merged C site that files nothing.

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
| C (torch), in PR C or K2, whichever merges second | `result.fitted_learners["joint"][k]` predicts fold `k`'s held-out rows as stitched | the seam stub test of section 4 is unchanged |

The result-level control of R6-m3 (`load()` of a result holding a hooked torch learner, torch
hidden) lands with whichever of PR C and K2 merges second.

**Docs.** `docs/technical-reference/nuisance-learners.md`: a section "Fitted learners on the
result" (the option, the keys, fold labels and scopes, the Super Learner candidates, what is not
kept: supplied nuisances, fits inside a learner, model selection (EP's size step), the
package-internal fits (SurvivalDRTMLE's drift kernel smoother, the policy-variance regression,
SurvivalCTMLE's logistic mechanisms), A-TMLE's working `basis` and a `FittedPolicy`; the `"all"`
label; repeats, bootstrap and refits, save and load, the refusals), which the Deep LTMLE section
(section 3.5.11) points to for `fitted_learners["joint"]`; `docs/user-guide/methods-learners.md`: one worked example on a named fixture (a
cross-fitted binary-treatment TMLE with `outcome_by_arm=False` and no intermediate levels, so
`fitted_learners["outcome"][0]` names one key);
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
  the later release. K1 goes on the row branch `claude/project-thread-uaoq5d` after #934 merges.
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
need no torch run in the fast suite everywhere. The access hooks' tests are in section 3.5.10, PR
K's in section 3.6.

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
  `joint_learner=`, whose validator refuses a stub, section 3.3), so the stub's output passes
  through the stitching, the `1 − ĉ` flip and the read positions. `LTMLE(joint_learner=
  TDTransformer())` with the patch then reproduces `LTMLE(outcome_learner=...)` estimates and
  influence curves to `rtol=1e-12` (the stub is a test double, not shipped). Mutation control:
  dropping the `1 − ĉ` flip, or reading the treatment head one token late, breaks the
  reproduction;
- stub witness of the X mutations (S-c's design test, section 5.1): the seam stub above gains an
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
  section 3.3 text and zero counted fits; a `TDTransformer(module=f)` passes (the live-object
  refusals are in section 3.5.10);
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

**Torch sweep kind.** `tests/unit/_capability_sweep_support.py` keeps `KINDS` unchanged (#934 left
it torch-free) and gains a separate `TORCH_KINDS = ("ltmle_joint",)`, built only when torch is
importable. Torch-marked parametrisations of the capability sweep, the plot result matrix
(`tests/unit/test_plotting_result_matrix.py`) and the planned-fits test (`test_planned_fits_refit.py`)
run over `TORCH_KINDS` in the torch job. `test_sweep_coverage.py` scans `OPTION_AXES`, which leaves
out `options`, so it does not see `joint_learner`; this row does not change that guard. The
shared-test edits are named in the PR body for the implementation review to confirm.

## 5. Studies

**What studies this row runs, and why.** Under the policy of section 0 no study certifies a
learner, and the package ships none. The joint path of part (c) is estimator code shaped like a
learner (kind 3: it fills `StitchedInitial`, builds regression targets from the network, overrides
the fold constants and runs its own regimen pass), so it keeps its support-key option and is
validated by a reduced S-c (section 5.1). The standing study rule (`guide/decisions.md`,
2026-11-29) applies to S-c: an estimator study fits a correctly specified arm, which isolates the
estimator, and, where the claim covers adaptive fits, a default arm. No study of this row is a
learner study. The core and PR K are gated by tests only.

S-c is a Python study, run on cloud runners (section 5.2). It is declared, then design reviewed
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

### 5.0 cleverly-tmle branches

The row keeps no branch. `claude/x94-sa-run` (cab70c7e1, the S-a run of the removed MLPs) and
`claude/x94-sb-pilot` (70ab4d766, the dropped hazard network and its S-b pilot) were kept only
because the learners' documented limits were to cite their commits. No docs cite them now, so they
have no keep-list line in `tools/branch-keep.txt` and can be deleted at row close; until then this
file names them only as history.

### 5.1 S-c `deep-ltmle-crossfit` (gated; registers the joint-learner row at T = 5)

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
    of section 3.3. The claim covers adaptive fits, so the guide's rule asks for this arm.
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
  - No learner-comparison arm (a default Super Learner or a main-terms joint arm): the policy asks
    for no learner comparison.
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
  probability is below 0.90. A 400-draw pilot is likely the second case (400 draws cannot
  tell an SE ratio of 1.05 from 1.10). The design test computes which rule applies and the R it gives (planning
  figure R = 3,200; the twelve rows may raise it, and the guide forbids copying R from a sibling
  study). A failed X gate blocks registration as a red calibration row does, so under either
  rule the pass probabilities of the X gates at the declared R (up to two mutations times six
  targets for the shift, plus the coverage gates) enter the family product, which must reach 0.95
  over the gated calibration rows and the X gates together. Primary: planning figure 1,200 draws
  of J.
- **Cost.** Planning, from an earlier smoke of the joint learner (about 30 s per fold fit at T = 10, half at T = 5):
  about 75 s of network fitting per replicate (five fold fits), plus a few seconds each for the
  targetings of K, M and the two X mutations and for K0's fit, so about 85 s per replicate.
  Properties 3,200 × 85 s ≈ 76 CPU-h, primary 1,200 × 75 s ≈ 25 CPU-h, pilot 400 × 85 s ≈ 9 CPU-h:
  **about 110 CPU-h** at the planning R. The declaration re-estimates from a smoke of the real learner and the R the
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
  (section 3.5.6).

### 5.2 Where it runs

Python only, so the cloud is a candidate; torch is not installed on the local queue's machine.
The cloud estimate is work / (rate × runners) + 1 h per runner: S-c sharded over three runners,
about 10 wall-clock hours each on 4 cores. The brief records the smoke rate and the choice. Compute
left in the row: S-c, about 110 CPU-h.

## 6. Plots and assessment

The core and PR K add no estimator, engine, target, result class, fitted method or estimand; PR K
adds the result attribute `fitted_learners`, which no plot or operation reads (section 3.6). Part
(c) adds one option (`joint_learner=`) and one support-key option value. For a joint fit:

| operation / plot | status | how |
| --- | --- | --- |
| `support`, `score_equations`, `corrections`, `influence`, `curve`, `forest`, `notes`, `weights`, `overlap`, `balance`, `zipper` | supported, unchanged | they read the targeted result, the mechanism and the influence curves, which the joint path fills as the shipped path does; torch sweep kind `ltmle_joint` |
| `nuisance_models`, `plotting.learners` | supported | per-fold `NetworkDiagnostics` (train and validation loss, best epoch) in place of per-node Super Learner diagnostics; test on a joint fit |
| `calibration` (plot and operation) | supported | out-of-fold `Q̂_t` and mechanism predictions exist per node |
| `truncation_curve` | supported by replay | re-targets the retained stitched initials and mechanism at each bound (section 3.3); no network refit |
| `refute`, `targeting_curve`, `stability`, `risk_comparison`, bootstrap (`plotting.bootstrap`), `repeats` | supported through refit | each refits the estimator, which retrains the networks; cost is noted in the docs |
| `simulated_confounding` and other replays that read the replay recipe (`_LongitudinalReplayRecipe`, `estimator.py:1600`) | supported: the recipe stores the joint learner and the replay refits it on each replayed panel | test: one replay of a joint fit runs and its zero-strength replay reproduces the fit's estimate |
| `sensitivity` bounds (E-value, omitted-variable) | unchanged | they read the estimate and its SE |
| `targeting` plot | supported | the per-node fluctuation is the shipped one |

`TORCH_KINDS` gains `ltmle_joint`, and the torch-marked plot result matrix and planned-fits
parametrisations cover it. `test_sweep_coverage.py` does not scan the `options` axis, so it does
not require the new option; the torch kinds are what ask it.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md`: a new subsection "The Deep LTMLE joint
  learner" (section 2.3: tokens, heads, the regimen pass, the followers-only TD loss and why,
  cross-fitting, the theory gap of section 2.2 in its words, the refusals, the measured node count
  T = 5, and the access of section 3.5.11).
- `docs/technical-reference/scope-and-refusals.md`: the refusals of section 1.
- `docs/technical-reference/evidence.md`, `index.md` and a `method-evidence/` page for S-c;
  Python property evidence, no comparator.
- `docs/technical-reference/nuisance-learners.md`: the "Fitted learners on the result" section of
  PR K (section 3.6), and a row for S-c in "The checks that exist". #934 already says the package
  ships no neural nuisance learner and the user brings their own.
- The pages of sections 3.5.11 and 3.6.
- `docs/roadmap.md`: X94 leaves the roadmap in PR C and joins the delivered page; K1 and K2 edit the
  X94 section to say which parts shipped. #934 already rewrites (a) as the core and (b) as dropped.

## 8. Order of work and dependencies

Delivered: #927 (core, MLP learners, extra, torch CI job), merged.

1. **#934** (drop the MLP learners, keep the core), open from the row branch
   `claude/project-thread-uaoq5d`: CI, merge. When it merges, the X129 thread gets the hand-over
   message of section 3.4.
2. **K1** (`keep_learners=`, point family, section 3.6), on the row branch after #934 merges; it
   needs no torch. Code, tests, docs, the A/B replay, implementation review (`impl-review-k.md`);
   PR, merge on green CI.
3. **PR C** (part (c), built with the hooks), on its own branch from `main` after #934 merges:
   code, tests, implementation review, S-c declared, design reviewed, piloted, run and registered
   (section 5.1); then the PR, merge. C does not wait for K.
4. **K2** (`keep_learners=`, longitudinal family), on its own branch after K1 merges. Whichever of
   C and K2 merges second adds the joint site's `file_fit` and the C row of section 3.6's tests.

No dependency on another open row for merging. X129 (Path B with B2) ships the general Donsker
gate; this row ships no network qualifier for it to replace (section 3.4). X130
(learner-assessment tools) is where the docs' "check your own fit" sentences will point once it
ships; until then they point to the existing `refute` and `nuisance_models` checks.

## 9. Open questions, with recommendations

- **Q1. Followers-only TD loss or every history (section 2.3)?** Followers only, with the regimen
  pass setting `A_s = d_s` and `C_s = 1` and a seed per horizon: exact with one counterfactual pass
  per regimen, the same rows the shipped recursion regresses, and the only rows the targeting
  reads. Review 1 agreed.
- **Q2. What a red S-c row does to labels.** The guide's rule of section 5: a finite-sample red goes
  to `reporting` with an owner, a defect is fixed in the row, and no reading registers a
  learner-named row. Under the policy of section 0 no study of this row can.
- **Q3. Defaults of the transformer.** The values of section 3.3, with the epochs used per fold
  recorded. A later change of a transformer default regenerates S-c by CLAUDE.md's rule that a
  result-determining change regenerates the studies whose results it can move: S-c's J arm fits at
  those defaults. The defaults are not themselves tracked: `TDTransformer` accepts any `module=`,
  and a hooked or non-default joint fit keeps the row (sections 3.5.6, 5.1).
- **Q4. Node counts other than T = 5 for the joint learner.** Not in this row: joint fits at
  T ≠ 5 read experimental, and the docs say so. A T = 10 record (about 70 CPU-h more) can be added later if Eric wants the joint learner supported on
  longer follow-up; a T = 20 record would first need the law's positivity budget at 20 nodes.
- **Q5. Should fold learners be kept by default?** Decided (Eric, 2026-11-30): no. Learners are
  kept only under `keep_learners=True`, for every learner, so the default fit's memory, pickled size
  and code path do not depend on the learner class (section 3.6).
- The access decisions are in section 3.5.12.
