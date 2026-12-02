# X94 source read: Deep LTMLE paper, `dltmle` code and `pytmle` code against our joint learner

Local research session on Eric's machine. **[derivation]** marks this session's own reasoning; every
other statement is read from the named source.

Asked by the "Fix joint learner interval width" thread (Eric: "have a local thread read the arxiv
paper for the model and see where we may be deviating, as well as the pytmle code").

## What was read

| item | version | how read |
| --- | --- | --- |
| Shirakawa, Li, Wu, Qiu, Li, Zhao, Iso and van der Laan, "Longitudinal targeted minimum loss-based estimation with temporal-difference heterogeneous transformer", ICML 2024 (PMLR 235) | arXiv 2404.04399**v2**, main text and Appendices A to F in full; Tables 1, 4 and 5 checked as page images | PDF in `cleverly-references\X91\` and `X94\` |
| `github.com/shirakawatoru/dltmle` | commit `2a27886`; `model/dltmle.py` (all 401 lines), `function/fit.py`, `function/tune.py`, `utils.py`, `ral.py` | cloned, read |
| `github.com/SCAI-BIO/pytmle` | commit `1ea45c8`; `get_influence_curve.py`, `tmle_update.py`, `predict_ate.py`, `estimates.py`, `bootstrap.py`, `pytmle.py`, and the medRxiv text's Section 2.4 | cloned, read |
| our branch `claude/project-thread-3i7y6h` | commit `89a26f7ed`; `src/cleverly/learners/torch/transformer.py`, `_transformer_module.py`, `_core.py`, `src/cleverly/longitudinal/joint.py`; plan `rows/X94/plan.md` section 2.3 | copied to `cleverly-references\X94\ours\`, read. `_core.py` was read at `train`, `validation_split`, `standardize`, `mini_batch_loss`, `build_optimizer` only |

Nothing was run. Every "could matter" below is a reading, not a measurement.

**`pytmle` is not a Deep LTMLE implementation.** It is a point-treatment survival and
competing-risks TMLE (SCAI-BIO, `concrete`-style), with no transformer, no temporal-difference
loss and no longitudinal treatment. The Deep LTMLE authors' reference code is `dltmle`. `pytmle`
is read only as a second interval construction (last section).

## Short answer

1. **The paper's Q learner is not what we cross-fit.** It trains on all at-risk, uncensored rows
   with a fixed number of epochs and no early stopping, a 16 to 64 unit network with dropout
   0 to 0.2, and a treatment-loss weight alpha of 0.01 to 0.1. Ours stops early on a 20% hold-out,
   trains only the followers of each regimen, and uses alpha = beta = 1 with the Q loss summed
   over every (regimen, horizon) head. Each is a way to move the Q heads' accuracy.
2. **Neither the paper nor `dltmle` does anything that makes the interval conservative.** There
   is no undersmoothing, ensembling, re-regression, cross-fitting, bound on the variance or
   finite-sample correction anywhere in either. The SE is `sqrt(mean(IC^2) / n)`, uncentered,
   on the same rows the network was fitted on.
3. **The 0.99 coverage of Table 1 does not follow from the table's own numbers.** It cannot be
   used as evidence that the method's interval is conservative, nor as a target. Details below.
4. **We already differ on cross-fitting, in the direction the theory prefers.** The paper
   fits and builds the IC on the same rows; ours cross-fits. That our joint interval is 8% to 16%
   too wide is not explained by anything in the paper or the code.

## Deviations that could move the Q heads' accuracy

Paper section and equation numbers are arXiv v2. `dltmle` locators are `dltmle/model/dltmle.py`
unless stated. Ours are `transformer.py` (T) and `joint.py` (J) on commit `89a26f7ed`.

| # | item | paper | `dltmle` code | ours | could matter for |
| --- | --- | --- | --- | --- | --- |
| 1 | TD target | `V_{t+1} = Q_{t+1}(L_{1:t+1}, a_{1:t+1})`, a counterfactual-action pass (Appendix E); loss BCE of `Q_t` on `V_{t+1}` (eqs 14, 46) | second pass with `A`:=`a`, `C`:=0 at **every** node and the observed `L`; `logit_V = self.logit_Q(z_V).detach()` (l. 169), so semi-gradient; no target network; terminal `V = Y_tau`; after an event `V`:=1 (`_set_deterministic_Q`, l. 206) | same shape: one regimen pass per regimen, `torch.no_grad()` (T 914), sigmoid of the later head (T 919), `Z = Y_t + (1 - Y_t) V` on survival (T 926 to 930), terminal `Y_k` | no deviation of substance. Both detach and neither uses a target network. Appendix D proves convergence for the alternating scheme where `V^k` is held fixed for a step; the code holds it fixed per mini-batch step |
| 2 | Which rows enter the Q loss | eq (14) sums the TD loss over nodes; the plan (2.3) reads eq (12) as defined on every history | all survivors and uncensored units, **whatever their treatment history**: `R (1 - C) BCE(Q, V)` (l. 241) | **followers of the regimen only**, per (regimen, horizon, node) (T 931 to 932; plan 2.3 "Why followers only") | Q accuracy. See the note below the table |
| 3 | Loss weights | Table 4: alpha 0.01 / 0.05 / 0.05 at tau 10 / 20 / 30 (complex synthetic); 0.1, 0.1, 0.05 (simple synthetic); alpha 0.1, beta 0.01 (real data). Total is `sum_t L^Q_t + alpha L^e_t (+ beta L^c_t)` | defaults `alpha = beta = 1` (l. 50 to 51) | `alpha = beta = 1` (T 617 to 618); the Q sum runs over all `R x K` heads, so the treatment and censoring terms carry a smaller share of the loss than in the paper's single-Q loss | the treatment and censoring heads, hence `J` and the SE. **[derivation]** a larger Q loss pulls the shared trunk toward Q and the g heads may be less trained at the stop point |
| 4 | Stopping and validation | Appendix F: hyperparameters tuned on a **30%** validation set by minimizing `L^Q + L^e`; final fits at fixed epochs, Table 4: 100 (400 once, complex tau = 30) | `fit()` trains on all data to `max_epochs` (fit.py l. 85), **no early stopping**; `tune()` uses an 80/20 random split (tune.py l. 69) and Optuna over categorical candidates, minimizing `val/GQ` (l. 105), the unweighted `Q + G_a + G_c` | early stopping, patience 20, max 300 epochs, on a 20% split of each training fold, best state restored (T 622 to 624; `_core.train`) | Q accuracy. **[derivation]** the validation loss of a TD fit has a moving target (the net's own later head), so it is not a held-out measure of Q error. It stops when the joint BCE (including the g terms) stops improving, which may be before the Q head is accurate. Holding out 20% also removes training rows from a n = 1000 fit |
| 5 | Size and optimizer | Table 4, complex tau = 10: embedding 16, hidden 64, 4 layers, 8 heads, dropout 0, lr 1e-3. tau = 20: 32, 32, 4, 8, 0, 5e-4. tau = 30: 32, 16, 4, 8, 0, 1e-4. Simple synthetic: embedding 16 to 32, dropout 0 to 0.2, hidden 16 to 32, 4 to 8 layers, 4 heads. Real: embedding 32, hidden 16, 8 layers, 4 heads, lr 5e-4, dropout not stated | README example: batch 64, 100 epochs, embedding 8, hidden 16, 2 layers, dropout 0.1, lr 1e-3 | `d_model` 32, 2 layers, 4 heads, `d_ff` 64, lr 1e-3, weight decay 1e-4, batch 64, **no dropout**, pre-norm blocks, AdamW (T 610 to 657; module file) | Q accuracy. The paper's own tau-dependent tuning moved lr by a factor of ten and epochs by four; a fixed default is a deviation from every row of its Table 4. The paper and the code use post-norm `nn.TransformerEncoderLayer`; ours is pre-norm |
| 6 | Inputs | no scaling stated | none | weighted standardization of every token column over the units that observe it (T `_token_scale` 1218, `_standardized` 993) | none known; unlike the other rows this is probably benign |
| 7 | Where the Q head is read | after the `A_t` token (main text); in code, the `C_t` token position (`z_Q`, l. 145, output order `G_a`, `G_c`, `Q`) | at `C_t` | at `C_t` (T `c_at`) | none |
| 8 | Which pass supplies `Q` for the estimate | not separately checked | `Q[:,0]` is set to `mean V[:,0]` (l. 178, 206); the IC uses `V*` (counterfactual pass) minus `Q*` (observed pass), weighted by `g` (l. 193); `est = Q_a_star[:, 0].mean()` (l. 387) | the regimen pass supplies `Q_t` on **every held-out row at risk under r**, including rows with `A_t != d_t` (J `_stitch_cell` 488 to 540), so the held-out prediction is read at token patterns that were not in that fold's training loss | **[derivation]** see the note under the table |

**Note on row 2 (followers only).** The plan already records this choice and its reason (plan
2.3: on followers the regimen pass is exact, and these are the rows the shipped recursion fits).
Two things to add from the code. First, `dltmle`'s pass sets **all** actions `A_{1:t+1}` to `a`,
past ones included, so its target `V_{t+1}` is the regime-consistent target only for units that
followed `a` through `t`. On a non-follower the `Q_t` head is regressed on a target built from
a history that is not the one the head is conditioned on. The paper does not say what this does
off the followers. So `dltmle`'s extra rows act as auxiliary training signal, not as an exact
loss, and whether they help our Q heads is an empirical question we cannot answer by reading.
Second, **[derivation]** under random-looking treatment the share of units that follow a static
regimen to node `t` falls geometrically (about `prod g_s`), so with one network shared across
regimens and horizons the followers-only loss at late nodes reads very few rows, while
`dltmle`'s reads every survivor. If the Q heads' RMSE of about 0.10 is concentrated at late
nodes, this is the first thing to test.

**Note on row 8.** The network is asked at held-out non-followers to evaluate a token pattern
(`A`:=`d` at every node, observed `L`) it never saw as an input with its own loss, because
training reads only followers. `dltmle` has the same pattern in its V pass but reads it only as
a target on rows the loss already covers. **[derivation]** the targeting reads these rows
only through the clever covariate, which is zero off the regimen, so they may not move the
estimate; the plan's witness for this (plan 1166 to 1175) tests the reading, not the accuracy.

## Targeting, SE and cross-fitting

| item | paper | `dltmle` code | ours |
| --- | --- | --- | --- |
| targeting form | one common fluctuation `eps` shared across nodes (eq 19), loss weighted by `I_t` (eq 20); Theorem 4.2: the derivative of the loss in `eps` at 0 is the EIF; Algorithm 2 (TD) iterates until `|P_n D*| < sigma_n / log n`; Algorithm 3 (sequential) is the alternative, Lemma 4.4 | `solve_canonical_gradient_common_eps` (l. 324): pools all `n x tau` cells with weight `r g` and runs a one-dimensional logistic fit until `abs(mean(IC) / se) < 1 / log n` or `abs(eps) < tol`, then sets `eps` := the **sum** of the iterates, the same for every node. `solve_canonical_gradient` (l. 300) is the sequential form | the shipped per-node pooled fluctuation over followers, network output as offset (Algorithm 3 form); no common eps |
| IC | `sum_t g_t (V*_{t+1} - Q*_t)` over nodes; the EIF | `IC = sum_t g (V_star - Q_star)` (l. 193); cumulative `g` is clipped to `[0, 100]` (l. 190) | the shipped LTMLE IC and variance; `g_bounds` on the cumulative product, no fixed clip |
| SE | `sigma_n = sqrt(n^-1 P_n D*^2)`, interval `psi +- 1.96 sigma_n / sqrt(n)` | `se = sqrt(mean(ic**2) / n)` (l. 388), **uncentered**; the printed interval is `est +- 1.96 se` (l. 391) | shipped variance on cross-fitted nuisances |
| sample splitting | none stated in the sections read for this question | none: one `trainer.fit`, one `trainer.predict` on the same loader (X91 code review d1) | `K >= 2` outer folds, one network each |
| `g` | the network's `pi_t` heads, detached in the weights | `G_a`, `G_c` heads, detached (l. 181, 185) | the same network's heads read in the regimen pass, then the shipped weights and bounds |

The stopping rule `|P_n D*| < sigma_n / log n` is the paper's own substitute for solving the
EIF equation exactly, and it is the same rule `pytmle` uses (below). Ours uses the shipped
per-node fluctuation, which solves each node's score, so the EIF equation holds to its tolerance.
X91's review already records d1 (no splitting), d2 (silent clip) and d3 (stacked score).

## What the paper says about conservative coverage

- The word is used about the baselines: LTMLE and DeepACE intervals were "notably
  over-conservative" in the paper's synthetic tables. Deep LTMLE's own coverage falls at long
  horizons: Table 1 at tau = 30 gives 0.75, 0.78 and 0.78 (initial, sequential, TD targeting);
  Table 5 (simple survival) gives 0.82, 0.87, 0.73 untargeted and about 0.91 targeted.
- Table 1 Deep LTMLE rows at tau = 10 (initial, sequential, TD): bias 0.0181, 0.0319, 0.0156,
  RMSE 0.0263, 0.0571, 0.0218, coverage 0.99 each, mean sigma-hat 0.17, 0.19, 0.17.
  **They do not agree with each other.** If sigma-hat is the per-observation SD of the IC, the
  SE at n = 1000 is about 0.17 / 31.6 = 0.0054, which is a quarter of the RMSE and cannot give
  0.99 coverage. If sigma-hat is already an SE of 0.17, the interval would be 0.33 wide against
  a bias of 0.02, which would cover essentially always and be absurd as a risk interval. I could
  not find a reading that reconciles the three columns and the text does not define the reported
  sigma-hat or the coverage's truth (population value or per-sample quantity). **Treat Table 1's
  0.99 as unexplained, not as evidence of a conservative construction.**
- Nothing in the text or in `dltmle` widens the interval: no undersmoothing step, no ensembling
  or re-regression, no truncation of the variance, no sandwich, no `t` quantile. `dltmle` also
  has no bootstrap. Appendix F says hyperparameters minimize `L^Q + L^e` on a 30% split, which
  is a selection step on the same data the interval is then built from; the paper does not
  discuss its effect on coverage.
- The 0.99 therefore should not be read as the paper's reason for a wide interval. Our interval
  being 8% to 16% too large is a property of our fit, not a published feature to match.

## `pytmle`: variance and influence curve

Different estimand and package, so what follows is only the interval construction.

- **IC** (`get_influence_curve.py`): the efficient influence curve of the cumulative incidence at
  each `(time, event)`, **centered** by subtracting its own mean (`- np.mean(f_j_t)`).
  `summarize_ic` returns `seEIC = sqrt(mean(IC^2))` (l. 245) and `seEIC / (sqrt(n) log n)`
  (l. 246 to 248).
- **SE and interval** (`estimates.py` l. 277): `SE = seEIC / sqrt(n)`, `CI = est +- norm.ppf(1 - alpha/2) * SE`.
  No `t` quantile, no finite-sample or projection correction, no cross-fitting. Risk ratio and
  risk difference use the delta method on the stacked ICs (`predict_ate.py`).
- **Targeting** (`tmle_update.py`): one-step updates with step `eps / norm(PnEIC)` (l. 140),
  stopping when `|PnEIC| <= seEIC / (sqrt(n) log n)` (l. 288, 392), the same stopping rule as
  Deep LTMLE's Algorithm 2.
- **Bootstrap** (`bootstrap.py`, `predict_ate.py`): an optional second-stage resampling that
  keeps the initial nuisance fits fixed and re-targets each draw, giving percentile and
  bias-corrected intervals alongside the analytic one. The docstring of `bootstrap.py` (l. 84 to
  88) cites Coyle and van der Laan (2018) and Tran et al. (2023) for bootstrapping only the
  second stage of TMLE. I read that docstring, not either work.
- So `pytmle` has **no** variance correction that a Deep LTMLE interval lacks, and no
  correction that would make a cross-fitted IC interval narrower.

## Not obtained, not resolved

- The Table 1 inconsistency above. I did not contact the authors.
- The paper's batch size and dropout for the real-data row (Table 4 omits them); the
  `dltmle` README example is the only stated batch size (64).
- Tran et al. (2023) and Coyle and van der Laan (2018): cited by `pytmle`'s docstring, not read.
- Whether `dltmle` reproduces Table 1: I did not run it. X91's code review (d5) records that it
  needs its own environment (`numpy<2`, `lightning`, `optuna`).

## What this suggests testing (all **[derivation]**, none from a source)

Ordered by how directly each reading points at the symptoms (Q heads off by 0.10, `J` biased by
0.3 to 0.5 SD, interval 8% to 16% wide, calibrated when the true `g` is declared).

1. **Treatment head.** Declared true `g` makes the interval calibrated, so the error enters
   through `pi_t`. The paper's alpha is 0.01 to 0.1 with one Q term; ours is 1 with `R x K` Q
   terms, and the stop is on a pooled loss. Test: alpha at the paper's range; train the g heads
   to their own plateau (a separate early-stopping criterion on `L^e` alone) with the Q loss
   unchanged.
2. **Followers-only loss** (row 2). Test: add the non-follower rows to `L^Q_t` as `dltmle` does
   (the plan's own listed mutation control) and compare the Q heads' RMSE by node.
3. **Early stopping** (row 4). Test: fixed epochs from the paper's Table 4 against the stop, at
   the same data and seed, and a validation criterion on `L^Q` against the true `Q` where the
   DGP supplies it.
4. **Capacity and dropout** (row 5). Test the Table 4 settings for the matching tau.

None of the four makes the interval narrower by construction. The paper gives no basis for
tuning the width. What it gives is a Q head that is trained differently, a g loss that is
weighted differently, and a stopping rule that is not used.
