# X83 plan: DR-TMLE reduced-regression fold leak (rev 1)

Status: draft for Opus medium review. Owner: cloud aatzp5. Shares its construction with X21
(AdaptiveIPTW, thread cmsg_01SGEzGjUnRawkmyRzYxJfL9TUizRaHsTzcorrmbLWc6BF), which builds the
shared helpers and merges first.

Sources read: `X21-red-cell-diagnosis.md` (plans branch `claude/project-thread-alognj`,
20913b87); cleverly-tmle main 8e5dd02e: `src/cleverly/estimators/reduced.py`
(`fit_reduced`, `_roles`, `_pooled_column`, `_nested_column`), `_nuisance.py`
(`InnerDesigns`, `fit_inner_designs`), `targeting.py` (the alternation, `_retargeted_mechanism`,
`_reduction_inputs`), `fluctuation/mechanism.py` (`MechanismCarry`, `split_mechanism_carry`),
`drtmle.py` (the `reduced_crossfit` docs and refusals), `_support_rows.py` (`_d_rows`),
`docs/technical-reference/dr-tmle/targeting.md` ("Reduced-regression cross-fitting").

## 1. The defect

Under `cross_fit=True`, fold `k`'s reduced regressions (`qr`, `gr1`, `gr2`) must be functions of
the fold-`k` complement only, so that fold `k`'s empirical-process term has conditional mean zero.
Two channels break that.

| channel | where | what reaches fold `k`'s prediction |
| --- | --- | --- |
| C1 initial designs and targets | `_pooled_column` (`reduced_crossfit="pooled"`, the default) | fold `k` trains on rows `j` outside `k` at `g^(-m)(W_j)` and `Y_j - Qbar^(-m)(W_j)`, `m = fold(j)`. Those models trained on fold `k`. |
| C2 tilt covariates | `MechanismCarry` bare array; outcome-side `carry` | the alternation tilts every row `j` along the production covariate, for example `H_j = Qr_m(g_j)/g_j`. `Qr_m` trained on fold `k`. So after round 1 the tilted designs at `j` carry fold `k`'s outcomes. |

`reduced_crossfit="nested"` closes C1 with leave-two-out models (`InnerDesigns`), but its inner
arrays are carried along the **production** covariate (`mechanism.py`: "A bare array takes the
production covariate, which is what the nested reduced-regression construction wants"). So
nested closes C1 and leaves C2 open. The docs say this as "nested in the nuisance models and
pooled in the tilt", and they treat the pooled part as the scalar `epsilon` only. The covariate is
an `n`-vector built from fold-crossing fits, not a scalar.

X21 measured the same construction in AdaptiveIPTW (`X21-red-cell-diagnosis.md`): standardized
biases of 0.2 to 0.4 SD at n = 2,000, falling like `1/n` (0.39, 0.22, 0.04 at 2,000, 8,000,
32,000), and a known-mechanism interval with SE ratio 0.94. An independent fold-wise reference
removed them (0.05, 0.04; SE ratio 1.00, 0.99).

The `targeting.md` sentence "a measured dispatch put its consequence on `psi` at or below what a
redrawn fold split moves in every cell" is therefore not a general property of the construction.

## 2. DR-TMLE measurement (probe P1)

Probe: `/tmp/claude-0/x83/probe.py` (copied to `reviews/x83/` with its outputs). Law and fit
are the registered `canonical-drtmle` ones (`draw_scenario`, `_learners`, `FixedFoldDRTMLE`, GLM
reduced learners, ten folds), n = 2,000, draws 0 to 399, paired across constructions on the
same draws. Constructions: shipped `pooled`, shipped `nested`, and in sample
(`cross_fit=False`).

### 2.1 Results, scenario `treatment_correct` (outcome model wrong, mechanism right)

Standardized bias is the mean error over the Monte Carlo SD of the same construction (MC error
0.05). Paired differences are per-draw differences over the in-sample SD, with their MC error.

| construction | ate bias | ey0 bias | ey1 bias | ate SE ratio | ate coverage | s per fit |
| --- | --- | --- | --- | --- | --- | --- |
| in sample | +0.049 | -0.023 | +0.044 | 1.023 | 0.960 | 0.4 |
| nested (C1 closed, C2 open) | +0.125 | -0.091 | +0.083 | 0.975 | 0.943 | 3.5 |
| pooled (shipped default) | +0.339 | -0.247 | +0.216 | 0.947 | 0.915 | 2.8 |

| paired difference | ate | ey0 | ey1 |
| --- | --- | --- | --- |
| pooled - in sample | +0.326 ± 0.028 | -0.256 ± 0.028 | +0.193 ± 0.029 |
| nested - in sample | +0.085 ± 0.020 | -0.073 ± 0.020 | +0.044 ± 0.020 |
| pooled - nested | +0.218 ± 0.025 | -0.162 ± 0.023 | +0.136 ± 0.024 |

Reading. With GLM primaries the in-sample fit is the reference that has no fold leak (the GLM
classes are Donsker). C1 accounts for about two thirds of the pooled offset and C2 for the rest;
the nested residual (+0.085 SD, 4 MC errors) is the predicted C2 term. Pooled coverage is 0.915
on the registered law. The registered `canonical-drtmle` one-wrong truth cells are red and were
attributed to the linear-remainder flaw (RM18); this probe shows that most of their bias at
n = 2,000 is the fold leak instead. The fix must be re-read against those cells.

### 2.2 Results, scenario `outcome_correct` (outcome model right, mechanism wrong)

| construction | ate bias | ey0 bias | ey1 bias | ate SE ratio | ate coverage | s per fit |
| --- | --- | --- | --- | --- | --- | --- |
| in sample | -0.012 | +0.012 | -0.004 | 1.044 | 0.948 | 0.4 |
| nested | +0.028 | -0.010 | +0.026 | 1.034 | 0.955 | 3.4 |
| pooled | +0.116 | -0.060 | +0.093 | 1.027 | 0.950 | 2.0 |

| paired difference | ate | ey0 | ey1 |
| --- | --- | --- | --- |
| pooled - in sample | +0.129 ± 0.011 | -0.072 ± 0.010 | +0.096 ± 0.011 |
| nested - in sample | +0.040 ± 0.011 | -0.022 ± 0.010 | +0.030 ± 0.011 |
| pooled - nested | +0.089 ± 0.010 | -0.050 ± 0.008 | +0.067 ± 0.009 |

The same split: C1 about two thirds, C2 (nested residual, 3.8 MC errors on ate) about one third.
The offset is smaller with the correct outcome model, as expected: `qr`'s target is then a
residual near zero. Coverage is not moved at this n.

## 3. The fix: a fold-wise construction

### 3.1 Definition

For each outer fold `k`, keep a **slab** `S_k` of primary arrays at every fitting row:

| rows | `S_k` holds |
| --- | --- |
| `i` in fold `k` | the production arrays `Qbar^(-k)(a, W_i)`, `g^(-k)(a | W_i)` |
| `j` in fold `m != k` | the leave-two-out arrays `Qbar^(-k,-m)`, `g^(-k,-m)` (`InnerDesigns` entry `k`) |

Every array in `S_k` comes from a model that never saw fold `k`. Then, in every round of the
alternation:

1. Fold `k`'s reduced regressions train on `S_k`'s training rows (design and target from `S_k`,
   as `_nested_column` does now) and predict at **every** row of `S_k`.
2. Fold `k`'s covariates are built from `S_k` and fold `k`'s reduced regressions alone.
3. Each fluctuation solves one pooled `epsilon` per equation, on the production rows: row `i`
   reads `S_{fold(i)}` at `i`. This is the shipped `targeting_scheme="pooled"` solve, unchanged.
4. Every slab is tilted at that `epsilon` along **its own** covariate. This closes C2.

The production arrays are the own-fold entries of the slabs. So the estimate, the influence curve
and every downstream reader keep their shapes.

### 3.2 Why this is the right construction

Given the sequence of pooled `epsilon` values, `S_k` and fold `k`'s reduced regressions are
functions of the fold-`k` complement. So term [B] of `targeting.md` is identically zero, and
conditions (E) and (S) are no longer needed for the reduced regressions. The remaining dependence
on fold `k` is through the finitely many pooled `epsilon` values. That is the CV-TMLE structure
(Zheng and van der Laan 2010: fold-specific initial fits and covariates, one pooled fluctuation
parameter). It needs one condition, which this plan states as **(E-eps)**: for fixed training
data, the map from `epsilon` to fold `k`'s reduced-regression fit lies in a class with bounded
entropy (true for a fixed-basis GLM, which is Lipschitz in its design column; open for learners
that select structure). The plan review checks that (E-eps) is weaker than the old (E) plus (S).

Rejected alternatives:

| option | why not |
| --- | --- |
| in-sample slab: `S_k = g^(-k), Qbar^(-k)` at every row (X21 F1 as first written) | at training rows these are in-sample predictions, and `qr`'s target is an in-sample residual. For an adaptive learner both differ in distribution from the out-of-fold arrays the fit predicts at, which is a first-order covariate shift (`fit_reduced` docstring, `InnerDesigns` docstring). X21 adopted the leave-two-out slab instead (thread message 2026-10-22 04:46Z). |
| keep `pooled` as default and correct the claim only | the theory gives no rate for [B] beyond `o_p(n^(-1/2))` under (E) and (S), and X21 measured 0.4 SD at n = 2,000 in the same construction. The project rule is the best option on theoretical merit. |
| `targeting_scheme="fold"` (one `epsilon` per fold) | a different estimator, refused today for want of a derivation; not needed to close C1 or C2. |

### 3.3 Cost

`K` times the primary nuisance fitting at the initial fit (`fit_inner_designs`), plus one
prediction per fold per reduced regression per round at the training rows (`K` predictions of
`n` rows instead of one). The shipped nested construction was measured at 1.3x to 17x a pooled
fit's wall clock; P1 records the per-fit times of all three constructions.

## 4. API and scope

| item | change |
| --- | --- |
| `reduced_crossfit` | values `"foldwise"` (new default) and `"pooled"`. `"nested"` is removed: it is the leaky halfway construction (no compatibility kept, per CLAUDE.md). |
| `"pooled"` | stays, documented as the R `drtmle` `cvFolds` parity construction. Its fold-leak term [B] is open and measured (P1). The canonical `cvFolds` mapping in `targeting.md` names it explicitly. |
| `cross_fit=False` | unchanged. The reduced regressions there are cross-fitted on in-sample primaries, and the in-sample theory already assumes Donsker primaries. `foldwise` and `pooled` both reduce to today's in-sample path. The keyword is ignored, as `pooled` is today; refusing `foldwise` there would refuse the default. |
| `targeting="one_step"` with a guard | today refuses `nested` on cost. Decide in implementation whether the slabs follow the one-step walk; if not, refuse the default under one-step with a guard and name `reduced_crossfit="pooled"` as the alternative. |
| composite missing-treatment construction | refuses `nested` today. Cross-fitted composite fits: check what is reachable, then either carry the slabs or refuse `foldwise` there with the reason. |
| stratified fits, clusters, multi-arm, `evaluation=` companion, weights | the slab path must cover each: strata through `_stratified_column`, clusters through `groups=`, arms through the per-arm loop. The companion keeps its own per-fold arrays and is tilted along its own covariate already. |
| `refits_reduced_regressions`, `retarget`, `truncation_curve`, refutation refits | read every caller of `fit_reduced` and of `nuisance.inner`, and carry the slabs or refuse. |

## 5. Shared construction with X21

X21 builds, in a reusable module, the per-fold slab, the per-fold prediction at the slab's
training rows, and the slab tilt along its own covariate with one pooled `epsilon`. TMLE and
DRTMLE stay bit for bit on X21's branch. X83 then wires DR-TMLE onto those helpers: the
complete-outcome alternation in `targeting.py` (both update orders and the bivariate reduction)
and `fit_reduced`. If X21's helpers do not fit the two-sided DR-TMLE alternation (outcome and
mechanism tilts), X83 extends them in place rather than writing a second copy.

## 6. Tests

| test | what it pins |
| --- | --- |
| fold-perturbation witness | perturb fold `k`'s `A` and `Y` (and `W` for the designs). Fold `k`'s `qr`, `gr1`, `gr2` predictions at fold `k`'s rows must not change, exactly, at **every round** of the alternation, given the same `epsilon` sequence (hold `epsilon` fixed by a test hook, or compare the slab's dependence directly). |
| mutation controls | (a) restore the pooled initial design: witness fails at round 0; (b) tilt the slab along the production covariate (today's nested): witness passes at round 0 and fails at round 1. Control (b) is the nonzero witness for C2. |
| production identity | the own-fold slab entries equal the production arrays at every round. |
| `pooled` bit for bit | `reduced_crossfit="pooled"` reproduces main's estimates exactly (R parity path). |
| refusals | every refusal in section 4, by reason code. |
| existing nested tests | `tests/unit/test_drtmle_crossfit.py` and siblings move to `foldwise`. |

## 7. Studies

Studies that pin `reduced_crossfit="pooled"` do not move: `canonical-drtmle`,
`canonical-multi-arm-drtmle`, `canonical-stratified-drtmle`, `multi-arm-drtmle-properties`.
Studies that use the default with `cross_fit=True` move: `clustered-unequal-cvtmle`
(D04), `clustered-few-cluster-tmle` (D05), `drtmle-one-wrong` cell `q_wrong_g_glm_cf` (D07), and
any `support_cases.py` case on the default stacked DR-TMLE. To be confirmed by a grep of every
`DRTMLE(` call in `tests/studies/` and `tests/canonical/`.

Proposal, for the study design review:

1. The studies that move get `reduced_crossfit` written into their configuration and are rerun
   at `foldwise` (a fresh declaration each). The support rows D04, D05, D07 then describe the new
   default.
2. One new Python study, `drtmle-foldwise` (reporting first, then gating), covers the stacked
   rows whose registered evidence is pooled (D01 to D03): the same laws and learners, foldwise,
   with the R parity cells left out. Its controls:
   - a leak witness law where pooled is measurably biased at the declared n (from P1, or from a
     DR-TMLE analogue of X21's WT law if the Benkeser law shows no leak). The control is the
     paired pooled-minus-foldwise bias, gated to exceed a declared margin, so the study can fail
     if foldwise and pooled coincide;
   - bias and interval calibration rows at foldwise on each law.
3. The pooled support rows keep their evidence under `reduced_crossfit="pooled"`, with a limit
   line naming the open term [B] and the P1 measurement.

Budget: from P1's per-fit times, before the design review.

## 8. Documentation

- `dr-tmle/targeting.md` "Reduced-regression cross-fitting": replace the nested-as-diagnostic
  text with the fold-wise construction, its argument (section 3.2), the removed sentence on the
  redrawn split, the P1 and X21 measurements, and the cost.
- `drtmle.py` `reduced_crossfit` parameter docs; `reduced.py` module and `fit_reduced` notes;
  `InnerDesigns` docstring ("used only by ... nested ... a reference construction").
- `targeting.md` canonical `cvFolds` mapping: unchanged mapping, now a non-default keyword.
- `docs/technical-reference/evidence.md`, the validation grid, and the support-row pages for D01
  to D07.
- Prose ledger (`python -m tests.prose`), `nox -s docs`.

## 9. Open questions for the review

| # | question |
| --- | --- |
| Q1 | Is (E-eps) the right and sufficient condition, and is it weaker than (E) plus (S)? |
| Q2 | Should `pooled` stay at all? It is the R parity construction, and every R comparator study of DR-TMLE uses it. |
| Q3 | One-step and composite: carry or refuse? |
| Q4 | Study plan in section 7: is the new study plus three reruns the right split, or should D01 to D03's studies gain foldwise cells in place? |
