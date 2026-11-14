# X35 plan: efficient known-score ATT and ATC

Rev 2.2, 2026-11-14. Code cited at cleverly-tmle `709e2207` (main after #645). Row thread: cloud
"Add efficient ATT with known propensity". Roadmap: `docs/roadmap.md:741` (X35).

## Rev 2.2

Records the study declaration's deviations from section 5 (`study-declaration.md`, "Deviations
from the plan"), adopted after the study design review. The rev 2.1 text below is kept as the
plan was reviewed; where it differs, the declaration governs.

| item | rev 2.1 | rev 2.2 |
| --- | --- | --- |
| paired gate | `paired_sd_ratio_below_one`; zero-gain control must read upper bound >= 1 | `paired_sd_ratio_below_boundary` at 0.98: at 1 the S0 control reads an O(1/n) term and passes or fails by chance (KS/AM correlation 0.9999); positives need a gain of at least 2% (exact 9.9% and 9.2%) |
| zero-gain controls | one | two (ATT and ATC) |
| sizes | about 2,800 for four calibration cells, 1,000 accuracy and root-n | six calibration cells at 4,800, accuracy 1,400, root-n 1,600, under the study-wide allocation of `repeated_sizing.py` |
| designed red chance (R2-7) | 0.031 | 0.025 |
| budget | 3-4 CPU-hours | about 0.2 CPU-hours (10 to 20 ms per fit) |
| claim scope | not stated | efficiency and calibration on Law S only; Law B cells license bias and coverage |

## Rev 2.1

Resolves `plan-review-2.md` (0 blocker, 2 major, 6 minor); all adopted. Theory and laws unchanged.

| finding | change |
| --- | --- |
| R2-1 (major) generated-outcome refutations | carry: `held_weights` (`validation/_point_generated.py`) weights every held row by the declared $g_0(c\mid W)$ on a known-score fit, so the dummy and simulated outcomes' ATT/ATC truth is the functional the fit estimates; test `test_generated_outcome_truths_weight_by_the_declared_score`. Row added to 2.5 |
| R2-2 (major) calibration controls | the four calibration cells take the shared `calibration_controls` / `DERIVED_CELLS` (deliberately invalid inference that must fail), as the registry's other calibration families do; the paired gate adds a zero-gain control cell: Law S with a constant effect ($\tau\equiv1$), where the exact SD ratio is 1, so the one-sided gate must not pass (99% upper bound >= 1) |
| R2-3 placebo | carries (the code keeps a constant declared mechanism, `refute.py:4617-4650`); 2.5 row corrected; the stale docs Readers row (`point-treatment-tmle.md:1295`) is corrected in section 6 |
| R2-4 six calibration cells | the arm-mean efficiency cells are also `interval_calibration` cells: six cells, family-wise pass 0.954 at R = 2,800; the declaration recomputes it, and a pilot of 400 draws per cell checks the SE ratios are in band before the run |
| R2-5 IMPLEMENTATION_GAP | no reader refusal uses it: all use `INFERENCE_GAP` (no roadmap item needed) |
| R2-6 CTMLE, DRTMLE | refuse a non-default `conditional_form` at construction (`known_score_engine_refusal`, `API_REDIRECTION`) |
| R2-7 red-cell reading | adds the guide's finite-sample-red route; designed chance of a red cell 0.031 recorded in the declaration |
| R2-8 stale refusal 4 references | removed from 3.2 and 6 |

## Rev 2

Resolves every finding of `plan-review.md` (0 blocker, 6 major, 9 minor, 4 nit); all adopted, none
rejected. Supersedes the rev 1 text of the sections named.

| finding | change | section |
| --- | --- | --- |
| 1 (major) readers | reader table: carry or refuse per reader, one test each | 2.5 (new), 4.9 |
| 2 (major) study API | `conditional_form` on the `Targeting` spec, `SHORTCUTS`, point translation, `_LONGITUDINAL_POINT_ONLY`; other method classes refuse | 3.5 |
| 3 (major) exact law for `delta=`, multi-arm | fixed-`G` functionals on `discrete_law_mar.py` and `discrete_law_multi.py` | 4.1 |
| 4 (major) variance witness | assert with the `N/(N-1)` factor; constant-tau is the zero-gain control, constant-G a positive case | 2.2, 4.3 |
| 5 (major) calibration | Law S correct-Qbar known-score cells are `interval_calibration` cells with `efficiency_bounds`; R sized to family-wise pass >= 0.95 (about 2,800) | 5 |
| 6 (major) efficiency gate | read through the two `efficiency_bounds` and one one-sided paired gate with a named verdict function | 5 |
| 7, 8.3 CDE | supported, with a fixed-`G` functional on `discrete_law_cde.py`; refusal 4 removed | 1, 4.1 |
| 8 weighted exact law | `baseline` weights (do not move `G`) with `G` fixed | 4.1 |
| 9 refusal 1 | corrected wording, `INFERENCE_GAP` | 1 |
| 10 constructor copies | option goes to config and estimate context only | 3.1 |
| 11 stacked `q_bounds` | Law S noise is bounded (uniform); declared `q_bounds=(-8, 8)` contains the support | 5 |
| 12 plug-in witness | sampled binary and three-arm frames: longhand plug-in and a floor on the difference from `"arm_mean"` | 4.4 |
| 13 Law B three-arm truths | added by quadrature in the study law module, with a design test | 5 |
| 14 verdict sentence | names the `delta=` product | 2.3 |
| 15 page list | added | 6 |
| 16-19 nits | Law S range, exact ratios 0.9014 / 0.9081, zero-gain condition, control constant 0.49 | 2.2, 5 |

The Hahn reading landed (`rows/X35/sources.md`, plans #609). Hahn (1998) itself was not obtained.
Chen, Hong and Tarozzi (2008) Theorems 1 and 2 (published, read on page images) and the Imbens
(2004) and Frolich (2002) restatements give the known- and unknown-score ATT bounds and their gap
exactly as section 2.2 derives them. The row cites those and says Hahn was not obtained; the
restatements suffice (decided by this thread, coordinator informed). The EIF itself is derived
here and checked by the exact-law test.

## 0. Sources read

| source | locator | what it gives | read |
| --- | --- | --- | --- |
| Chen, X., Hong, H. and Tarozzi, A. (2008). Semiparametric efficiency in GMM models with auxiliary data. *Ann. Statist.* 36(2):808-843 | Theorem 1 (p. 811, unknown score), Theorem 2 (p. 812, known score), Remark 1, p. 813 | the bounds for a parameter defined by a moment conditional on D = 1; the known-score bound has p(X)^2/p^2 where the unknown has p(X)/p^2 on the E[m given X] term; p. 813 states the ATT consequence and credits Hahn (1998) | read first-hand (local research thread, `sources.md` section 1) |
| Imbens, G. W. (2004), *Rev. Econ. Stat.* 86(1):4-29, as NBER TWP 294 | Section 2.5, pp. [10]-[11]; p. [17] | the ATT bounds with and without a known score, the gap $E[(\tau-\tau_T)^2e(1-e)]/E[e]^2$, and that the treated-mean imputation estimator is not efficient with a known score | read (working-paper pages) |
| Frolich, M. (2002), IZA DP 548 | p. 7, displays (8)-(10) | the same pair of ATT bounds; the ATE bound unchanged | read |
| Hahn, J. (1998), *Econometrica* 66(2):315-332 | none | the original result | **not obtained** (closed access); cited only through the restatements above |
| Moore, K. L. and van der Laan, M. J. (2009). Covariate adjustment in randomized trials with binary outcomes. *Stat. Med.* 28(1):39-64 | Sections 2 and 5 | already cited by the shipped known-mechanism section for consistency at $g_0$ and non-conservative inference with the true mechanism | read by the shipped known-mechanism row (references.md) |
| The shipped contract | `docs/technical-reference/point-treatment-tmle.md:1178-1290` | the known-mechanism remainder algebra for the ATT and the ATC, and the sentence "the package does not ship it" | code repository |

The section 2 derivation is self-contained (a Gateaux derivative and a projection), and the
exact-law test in section 4 checks it numerically with no library code in the truth. Its variance
equals the known-score bound of the sources above term by term.

## 1. Scope

**Ships.** An estimator option on `TMLE` that changes how the ATT and the ATC are summarized
when the treatment mechanism is declared (`CausalData.known_treatment`):

```python
TMLE(conditional_form="known_score")   # default "arm_mean", the shipped form
```

- `"arm_mean"` (default, unchanged): $\hat\psi_{\text{ATT}}=P_n\{\mathbb 1(A=a)(\bar Q^*_a-\bar Q^*_r)\}/P_n\mathbb 1(A=a)$.
- `"known_score"`: the g-weighted plug-in
  $\hat\psi_{\text{ATT}}=P_n\{g_0(a\mid W)(\bar Q^*_a-\bar Q^*_r)\}/P_n g_0(a\mid W)$, and for the ATC
  $P_n\{g_0(r\mid W)(\bar Q^*_a-\bar Q^*_r)\}/P_n g_0(r\mid W)$, with the influence curve of
  section 2. Same targeting step (same clever covariate, same score equation); only the plug-in
  and the last term of the curve change.

Covered compositions (each follows from the same algebra; see section 2.4):
binary and multi-arm treatment (one contrast per non-reference arm, as shipped), in-sample and
cross-fitted (stacked pooled) fits, `cv_evaluation=True`, `repeats`, `weights=`, clusters,
baseline `strata=`, `n_bootstrap=`, missing outcomes `delta=` on the in-sample path where the
shipped ATT already allows it, controlled direct effects (`intermediate=`), every
fluctuation/targeting/stopping option, `outcome_by_arm=True`.
Support rows cover only what the registered study measures; every other composition reads the
library's experimental status automatically through the support key (section 3.6).

**Refused** (before any learner, `CapabilityError` / `MethodConfigurationError` with
`RefusalReason`):

1. `conditional_form="known_score"` without a declared mechanism:
   > conditional_form="known_score" weights the ATT and ATC by the declared treatment mechanism,
   > and this fit estimates the mechanism. The weighting term then carries the first-order error
   > of g_n, which the reported curve omits, so no interval holds. Declare
   > treatment_probabilities=, or keep conditional_form="arm_mean".
   (`CapabilityError`, `RefusalReason.INFERENCE_GAP`.)
2. `conditional_form="known_score"` when the resolved estimands contain neither `att` nor `atc`:
   > conditional_form="known_score" changes only the att and atc estimates, and this fit requests
   > neither. Request att or atc, or drop the option.
   (`MethodConfigurationError`, `INVALID_DECLARATION`.) Reason: a declared option that changes
   nothing would be recorded on the result as if it had.
3. A value other than the two names: `MethodConfigurationError`, `INVALID_DECLARATION`.
4. (rev 1 refusal of `intermediate=` removed: supported, finding 7.)
5. Subclasses whose ATT is not this TMLE's: `DRTMLE` already refuses `att`/`atc`
   (`src/cleverly/estimators/drtmle.py:548`); `CTMLE` refuses a declared mechanism
   (`KNOWN_CTMLE_REFUSAL`, `tmle.py:2278`); `AdaptiveIPTW` gets a refusal of the option
   (non-TMLE estimator; the option is a TMLE plug-in choice). In the study API the method
   classes other than `TMLEMethod` refuse it (3.5).
6. Readers that recompute the ATT as an arm mean refuse on a known-score fit (2.5).

**Out of scope.** Making `"known_score"` the default (the roadmap contract keeps the shipped form
as default; see 8.1). An efficient ATT with an *estimated* score (that is the shipped form). The
longitudinal known-node ATT (no such target ships). A comparator (none implements it; roadmap).

## 2. Theory

### 2.1 Estimand and identification

Binary case, $p_0=P_0(A=1)=E_0 g_0(W)$, $\tau_0(W)=\bar Q_{1,0}(W)-\bar Q_{0,0}(W)$:

$$\psi_{\text{ATT}}=E_0[Y^1-Y^0\mid A=1]=\frac{E_0\{g_0(W)\tau_0(W)\}}{E_0 g_0(W)}$$

under consistency, no unmeasured confounding and $g_0<1$ where $g_0>0$. Unchanged from the
shipped target. In the model $\mathcal M_{g_0}$ where $g_0$ is known, the parameter is a
functional of $(Q_W,\bar Q)$ alone: $\Psi_{g_0}(P)=Q_W(g_0\tau_P)/Q_W(g_0)$. The shipped plug-in
evaluates the unknown-score mapping $P(\tau\mid A=1)$, which reads the empirical law of $A$.

### 2.2 Influence curves

Shipped (efficient in the nonparametric model; its variance is the unknown-score bound of the
sources):

$$D_{\text{AM}}=\frac{1}{p_0}\Big[A(Y-\bar Q_1)-(1-A)\frac{g_0}{1-g_0}(Y-\bar Q_0)+A(\tau-\psi)\Big].$$

Known score: the Gateaux derivative of $\Psi_{g_0}$ along the point-mass path at $P_0$, with
$g_0$ held fixed, is

$$D_{\text{KS}}=\frac{1}{p_0}\Big[A(Y-\bar Q_1)-(1-A)\frac{g_0}{1-g_0}(Y-\bar Q_0)+g_0(W)(\tau-\psi)\Big].$$

(The derivative of $\bar Q_a$ gives $\mathbb 1(A=a)(Y-\bar Q_a)/g_0(a\mid W)$, weighted by
$g_0/p_0$; the derivative of $Q_W$ gives $g_0(\tau-\psi)/p_0$.) $E[D_{\text{KS}}\mid A,W]
=g_0(\tau-\psi)/p_0$ does not depend on $A$, so $D_{\text{KS}}\perp T_g=\{h(A,W):E[h\mid W]=0\}$:
it is the canonical gradient in $\mathcal M_{g_0}$ (the tangent space of $\mathcal M_{g_0}$ is
$T_W\oplus T_Y$). Equivalently $D_{\text{KS}}=D_{\text{AM}}-\Pi(D_{\text{AM}}\mid T_g)$ with
$\Pi(D_{\text{AM}}\mid T_g)=(A-g_0)(\tau-\psi)/p_0$.

Variance gain at the truth:

$$\operatorname{Var}D_{\text{AM}}-\operatorname{Var}D_{\text{KS}}=\frac{E_0\{g_0(1-g_0)(\tau_0-\psi_0)^2\}}{p_0^2}\ge0,$$

zero exactly when $\tau_0=\psi_0$ on $\{0<g_0<1\}$. A constant $g_0$ (a completely randomized
trial) still gains $c(1-c)\operatorname{Var}\tau_0/c^2$: there the known-score form uses every
unit's covariates, the arm-mean form only the treated units'.
This is the gap between the known- and unknown-score bounds in Imbens (2004) Section 2.5,
Frolich (2002) displays (9)-(10), and Chen, Hong and Tarozzi (2008) Theorems 1-2: the last term
$e(X)^2(\tau-\tau_T)^2/P^2$ against $e(X)(\tau-\tau_T)^2/P^2$. The three summands of
$D_{\text{KS}}$ are uncorrelated and their variances are the three terms of the known-score bound.

ATC: replace $g_0$ by $1-g_0$ as the weight and the conditioning arm by $A=0$:
$D_{\text{KS}}^{\text{ATC}}=\frac{1}{1-p_0}\big[A\frac{1-g_0}{g_0}(Y-\bar Q_1)-(1-A)(Y-\bar Q_0)+(1-g_0)(\tau-\psi)\big]$.

Multi-arm (arms $a\ne r$): ATT$_a$ weights by $g_0(a\mid W)$, ATC$_a$ by $g_0(r\mid W)$; the
residual part is the shipped submodel column times the residual
(`src/cleverly/fluctuation/submodel.py:1017-1063`, `1066-1102`), the last term is
$g_0(c\mid W)(\tau_a-\psi_a)/\bar g_c$ with $c$ the conditioning arm and $\bar g_c=E g_0(c\mid W)$.

### 2.3 Expansion and remainder

With $\hat\psi=P_n\{g_0\tau^*\}/P_n g_0$ and the TMLE score equation
$P_n H(Y-\bar Q^*_A)=0$ ($H$ the shipped column, which carries $1/\hat p$ with
$\hat p=P_n\mathbb 1(A=1)$; a constant factor does not change the solved equation):

$$P_n g_0(\tau^*-\psi_0)=(P_n-P_0)g_0(\tau^*-\psi_0)+P_0 g_0(\tau^*-\tau_0),$$
$$P_0 g_0(\tau^*-\tau_0)=-P_0\Big[A(Y-\bar Q^*_1)-(1-A)\tfrac{g_0}{1-g_0}(Y-\bar Q^*_0)\Big]$$

exactly, because $g_0$ is the true mechanism (the identity at
`point-treatment-tmle.md:1252-1257`). Adding $p_0 P_n H(Y-\bar Q^*_A)=0$ gives
$\hat\psi-\psi_0=(P_n-P_0)D_{\text{KS}}(\bar Q^*,g_0)+o_P(n^{-1/2})$ with **no second-order
remainder** for any limit $\bar Q_\infty$; the only conditions are the empirical-process term
(out-of-fold $\bar Q$ or a Donsker class, as shipped) and $\hat p\to p_0$, $P_n g_0\to p_0$
(the ratio's delta method, standard).

**Linear-remainder verdict:** not of the linear-remainder form. No reduced regression or
mechanism is fitted on an estimated index; the remainder is zero on complete data, and under
`delta=` (or `intermediate=`) it is the shipped product of the second mechanism's error and the
outcome error. Intervals
ship only with a declared mechanism (that is the option's precondition); with an estimated $g$
the option is refused (refusal 1), because the weighting term would add
$P_0\{(g_n-g_0)(\tau-\psi)\}/p_0$, a first-order term.

With a wrong $\bar Q_\infty$ the curve is $D_{\text{KS}}(\bar Q_\infty,g_0)$, which is not the
projection of $D_{\text{AM}}(\bar Q_\infty,g_0)$ on $T_g^\perp$ (that projection would also remove
$E[H(Y-\bar Q_\infty)\mid A,W]-E[\cdot\mid W]$). So neither form's variance dominates in general
when $\bar Q$ is wrong; the efficiency claim is stated at a consistent $\bar Q$ only. On the
existing known-mechanism law (`tests/studies/known_mechanism_law.py`) with its wrong main-terms
regression, the known-score SD is still the smaller (1.140 vs 1.149 for the ATT, 1.208 vs 1.220
for the ATC; quadrature in scratch `/tmp/claude-0/var.py`, untargeted limit, planning only).

### 2.4 Compositions

- **Weights.** The tilted law's mechanism is the declaration (shipped convention,
  `point-treatment-tmle.md` "Weights"); every $P_n$ above is the weighted mean, the denominator is
  $\sum w g_0/\sum w$. The weighted Gateaux test covers it (section 4).
- **Clusters.** The curve is summed within cluster as shipped; nothing new.
- **Strata.** Each stratum's ATT is $E[g_0\tau\mid S=s]/E[g_0\mid S=s]$ for a baseline stratum;
  the context is restricted to the stratum's rows (`tmle.py:6168-6195` index slicing), and the
  declared $g_0$ must be sliced with it.
- **Missing outcomes (`delta=`).** The residual gets the shipped $1/\pi$; the weighting term reads
  $g_0$ on every row. The remainder is the shipped product of the observation-mechanism error and
  the outcome error; $D_{\text{KS}}$ is the canonical gradient of the model with $g_0$ known and
  $\pi$ unknown (the $\pi$ tangent space is orthogonal to $T_g$ and $D_{\text{KS}}$ projects off
  only $T_g$). Interval conditions are the shipped missing-outcome ones. The cross-fitted ATT with
  `delta=` is refused by the shipped stacked contract (`tmle.py:857-866`), unchanged.
- **Bootstrap, refit, replay.** Carry the option through the config.
- **Controlled direct effect (`intermediate=`).** The weighting term is unchanged; the residual
  carries the shipped intermediate-density factor; the remainder is the shipped product. Exact-law
  test on `tests/discrete_law_cde.py` (4.1).
- **Bounds.** The shipped refusal of a bound pair that moves a declared value
  (`tmle.py:2285-2323`) already checks the ATT pair; unchanged.

### 2.5 Readers

A reader that re-solves through `TMLE._estimates_for` carries the option automatically (the
option lives on the estimator and its `TMLEConfig`). A reader that rebuilds the ATT/ATC from the
arm indicator would report a different estimator; it refuses on a known-score fit with

> {reader} recomputes the ATT and ATC as the mean over the conditioning arm and is not derived for
> conditional_form="known_score". Refit with conditional_form="arm_mean" to use this reader.

(`CapabilityError`, `IMPLEMENTATION_GAP` for the MNAR tilt, marginal bound and mechanism stack;
`INFERENCE_GAP` for the omitted-variable bound, whose long-model counterpart of the known-score
functional weights by the short $g_0(W)$, not the long mechanism, and is not derived.) The refusal
fires only when the reader would report an ATT/ATC row; other rows of the same reader run.

| reader | known-score fit | why / test |
| --- | --- | --- |
| `retarget`, truncation curve (`tmle.py:4938`) | carry | through `_estimates_for`; test: retarget equals the fit |
| `n_bootstrap=`, `refit`, replay | carry | `copy.copy(self)` (`tmle.py:1914-1927`), `KnownMechanism.subset`; test: refit bit for bit, bootstrap replicates use the option |
| subset refutation, `random_common_cause`, measurement error, negative-control outcome | carry | refits with the declaration carried; test: one of them runs and records the form |
| simulated confounding | carry | each cell declares $g_s$ (shipped), so the option is valid; test: runs |
| E-value | carry | reads the reported estimate and interval |
| score check (`validation/score.py:935-1000`) | carry | the score columns are unchanged |
| placebo refutation | carry | the placebo law keeps a declared constant mechanism (`refute.py:4617-4650`); test: runs |
| `dummy_outcome`, `simulated_outcome` | carry, truth weighted by the declared score | `held_weights` (R2-1) |
| `variable_importance` | refit with `"arm_mean"`, report says so | each candidate is a treatment with no declaration (shipped) |
| MNAR tilt, plug-in and targeted (`sensitivity/missingness.py:983-991`, `_tilt_targeting.py:579`, `missingness.py:597`) | refuse ATT/ATC rows | arm-indicator arithmetic; test: refusal before any refit |
| omitted-variable bound (`sensitivity/omitted_variable.py:1623-1652`, `2018-2024`) | refuse ATT/ATC rows | see above; test |
| marginal sensitivity bound (`sensitivity/marginal.py:1017-1068`) | refuse ATT/ATC rows | test |
| mechanism stack (`sensitivity/_mechanism_stack.py:823`) | refuse ATT/ATC rows | test |
| omitted-variable `benchmark` | already refused with a declared mechanism (shipped) | none new |

Implementation greps every other reader of `"att"`/`"atc"` or the conditioning indicator and adds
it to this table before the implementation review.

## 3. Code

### 3.1 Option

`src/cleverly/estimators/tmle.py:1284-1374`: new keyword `conditional_form:
Literal["arm_mean", "known_score"] = "arm_mean"`, validated like `outcome_by_arm`
(`tmle.py:1340-1345`), stored on `self`, documented in the class docstring next to
`outcome_by_arm` (`tmle.py:1073`). It reaches the `TMLEConfig` build (`tmle.py:4795`) and the
estimate context only; the nuisance fits (`tmle.py:4501`, `4648`) do not read it. Copies made
with `copy.copy(self)` carry it.

### 3.2 Refusals

In the known-mechanism preflight (`tmle.py:2276-2283`, `_refuse_known_*` neighbourhood) and the
estimand resolution: refusals 1 and 2 of section 1, with refusal constants beside
`KNOWN_CTMLE_REFUSAL`. `AdaptiveIPTW.__init__` (`src/cleverly/estimators/iptw.py:1009`) refuses a
non-default value (or its signature omits the keyword; implementation picks whichever matches how
it treats `outcome_by_arm`).

### 3.3 Context and estimate

- `TargetContext` (`src/cleverly/targets/base.py:409-500`): new field
  `known_score: FloatArray | None = None`, the `(n, K)` declared mechanism in arm-code order, set
  only when the option is `"known_score"`.
- `TMLE._estimates_for` (`tmle.py:6118-6240`): set `known_score` from
  `data.known_treatment.values` (arm order as in `KnownPropensity(..., data.arm_codes)`,
  `tmle.py:2316`), sliced by `index` with the other arrays (`tmle.py:6168-6190`).
- `src/cleverly/targets/builtin.py:864-888` `_conditional`: pass `known_score=ctx.known_score`.
- `src/cleverly/inference/influence.py:3479-3559`: `att_estimate`, `atc_estimate` and
  `_conditional_effects` take `known_score: FloatArray | None = None`. When given, for each
  contrast arm with conditioning arm $c$: `weight = known_score[:, col(c)]`,
  `share_g = average(weight, weights=w)`, `psi = average(contrast, weights=w * weight)`, and
  `ic = w * (column * residual + (weight / share_g) * (contrast - psi))`. `None` keeps today's
  arithmetic character for character.

### 3.4 Config, summary, frame

`TMLEConfig` (`src/cleverly/estimators/base.py:118-192`): field `conditional_form: str =
"arm_mean"`. The summary setup (`src/cleverly/_summary/_setup.py`) prints
`ATT/ATC form: known score (g-weighted)` when non-default; `to_frame()` adds a
`conditional_form` column on att/atc rows only if the frame already carries per-fit config
columns such as `treatment_mechanism` (implementation follows that precedent).

### 3.5 Study API

`CausalStudy.estimate` takes a method name or an `EstimationMethod` (`src/cleverly/study.py:6210-6216`,
`6410-6438`). Add `conditional_form` to the `Targeting` spec (`src/cleverly/methods.py:626`; it is
a plug-in choice after the fluctuation), to `SHORTCUTS` (`methods.py:956`), to the point
translation to `TMLE` kwargs (`methods.py:1326`) and to `_LONGITUDINAL_POINT_ONLY`
(`methods.py:1017`). `DRTMLEMethod`, `CollaborativeTMLEMethod`, `AdaptiveIPTWMethod`, `EPMethod`,
IPSI and longitudinal methods refuse a non-default value. Tests: `study.estimate("tmle",
conditional_form="known_score")` on a declaring design equals the direct `TMLE` fit; each refusal.
The option table in `src/cleverly/estimators/_option_support.py:11-18` gains the row.

### 3.6 Support key

`src/cleverly/_support.py:807` options dict: add `"conditional_form": getattr(estimator,
"conditional_form", "arm_mean")`; `src/cleverly/_support_rows.py:85-95` default options: add
`"conditional_form": "arm_mean"`, so no existing row covers a `"known_score"` fit. New rows
(T-number assigned in implementation, next free) for the study cells of section 5, family `P3`,
qualifier `known_mechanism`, option `conditional_form="known_score"`, splitting in-sample and
stacked as measured, with a limit sentence naming what the cells do not measure.

## 4. Tests (fast tier)

New `tests/unit/test_known_score_att.py`:

1. **Exact law (Gateaux).** Fixed-`G` functionals, $\sum_w P(w)G_0(w)\tau_P(w)/\sum_w P(w)G_0(w)$
   with $G_0$ the module constant (never read from `probs`):
   - `tests/discrete_law.py`: `att_known`, `atc_known`;
   - `tests/discrete_law_multi.py`: `att_known[a vs r]`, `atc_known[a vs r]` (K = 3, weights
     $G(c\mid w)$);
   - `tests/discrete_law_mar.py` (`delta=`, fixed `G` at `:59`, `PI` at `:64`): `att_known`,
     `atc_known`;
   - `tests/discrete_law_cde.py` (`intermediate=`, `G` at `:74`): `att_known`, `atc_known`;
   - the weighted case on `discrete_law.py` with the `baseline` weight function, which tilts only
     $P(W)$ and leaves `G` unchanged, so the declaration and the fixed `G` agree.
   On each, the oracle TMLE with `treatment_probabilities` declared as the law's `G` and
   `conditional_form="known_score"` reports a curve equal to `gateaux_eif` at 1e-12 and an
   estimate equal to the functional.
2. **Nonzero witness and mutation control.** On `discrete_law.py`,
   $\max|D_{\text{AM}}-D_{\text{KS}}|=\max|(A-G)(\tau-\psi)/p|>10^{-2}$ ($\tau=(0.30,0.30,0.20)$,
   $G=(0.40,0.60,0.25)$), and the `"arm_mean"` curve does not match `eif("att_known")`.
3. **Variance witness (acceptance).** On the exact law,
   $(N-1)(\mathrm{SE}_{\text{AM}}^2-\mathrm{SE}_{\text{KS}}^2)$ equals the longhand
   $E\{G(1-G)(\tau-\psi)^2\}/p^2$ at 1e-10 (the reported variance is `np.var(ic, ddof=1)/n`,
   `inference/cluster.py:155`), and $\mathrm{SE}_{\text{KS}}<\mathrm{SE}_{\text{AM}}$. Zero-gain
   control: the constant-tau law `cell_counts(q=[[.4,.7],[.2,.5],[.6,.9]])` gives equal SEs to
   1e-12. Positive case: a constant-`G` law (G = 0.4) shows the gain $c(1-c)\operatorname{Var}\tau/c^2$.
4. **Plug-in witness on sampled frames.** On the exact law the two plug-ins coincide, so on a
   sampled binary frame and a sampled three-arm frame: the estimate equals the longhand
   $\sum w g_c\tau^*_a/\sum w g_c$ from `result.fluctuations[...]`, and differs from the
   `"arm_mean"` estimate on the same fit by more than a named floor (set from the frame, at least
   1e-3).
5. **Refusals.** Refusals 1, 2, 3, 5 and 6 fire before any learner (the
   `"before any learner is fitted"` sentinel of `test_known_treatment_mechanism.py:627`), with the
   stated reason codes.
6. **Plumbing.** Config records the form; summary line; strata and `cv_evaluation=True` slice the
   declared mechanism (estimate equals the longhand per-stratum or per-fold ratio).
7. **Default unchanged.** Existing ATT/ATC tests pass untouched.
8. **Study API.** 3.5's tests.
9. **Readers.** One test per row of the 2.5 table.

No docstring example is required (the option is not on `EXAMPLE_TARGETS`).

## 5. Study

New registered study `known-score-att` (modules `tests/studies/known_score_att_law.py`,
`known_score_att.py`, `known_score_att_properties.py`, canonical runner), truth-only, no
comparator. Every number below is recomputed and fixed in the declaration, with a design test,
before any run.

**Law S (new; the score carries information).** $W_1\sim U(-\sqrt3,\sqrt3)$, $W_2\sim
\text{Bernoulli}(0.5)$, $g_0=\operatorname{expit}(-0.3+W_1+0.5W_2)\in[0.116,0.874]$ (inside the
ATT `"auto"` pair (0.025, 0.975)), $Y=W_1+0.5W_2+A(1+1.5W_1)+\varepsilon$ with
$\varepsilon\sim U(-\sqrt3,\sqrt3)$ (unit variance, bounded), so $Y\in[-5.1,7.6]$ and the
declared `q_bounds=(-8, 8)` contain the support with probability one. Truth by quadrature.
Exact SD ratios known/arm-mean at a correct $\bar Q$: 0.9014 (ATT), 0.9081 (ATC) (review
`laws.py`; recomputed for the uniform noise in the declaration). Correct $\bar Q$: OLS on
$(1,A,W_1,W_2,AW_1)$; wrong $\bar Q$: OLS on $(1,A,W_2)$.

**Law B (reuse).** The binary law of `tests/studies/known_mechanism_law.py`, two and three arms,
with its wrong regression. The three-arm ATT and ATC truths are added by quadrature (weights
$g(c\mid W)$), with a design test.

| family | cells | rule |
| --- | --- | --- |
| `interval_calibration` | Law S, correct $\bar Q$, known-score ATT and ATC, in sample and stacked (5 folds, `q_bounds=(-8, 8)`): 4 cells | the two-sided `interval_calibration` rule (`property_verdicts.py:395-438`), with `efficiency_bounds` set to the exact SD of $D_{\text{KS}}$, so `efficiency_empirical_ratio` reads the attained known-score bound |
| `efficiency` | on the same draws as the in-sample calibration cells, the paired `"arm_mean"` ATT and ATC fits | (a) `efficiency_bounds` cells for the arm-mean fits at the exact SD of $D_{\text{AM}}$; (b) a one-sided paired gate, verdict function `paired_sd_ratio_below_one` in `known_score_att_properties.py`: the 99% paired-bootstrap upper bound of SD(KS)/SD(AM) is below 1. Pass probability from SE(log ratio) about $0.0138\sqrt{1000/R}$ against the log distance $-\log 0.908=0.096$, so near 1 at the calibration R; design test computes it |
| `accuracy` | Law S known-score ATT and ATC with the wrong $\bar Q$, in sample; Law B two-arm ATT and ATC, wrong $\bar Q$; Law B three-arm ATT[1], ATT[2], ATC[1], ATC[2], wrong $\bar Q$ | bias margin, coverage floor, SE-ratio band (shared rules) |
| `root_n` | Law S ATT known-score, correct $\bar Q$, n = 500, 2,000, 8,000 | the registry's root-n rule |
| `control` | Law S ATT, known-score, correct $\bar Q$, with a wrong declared mechanism: the constant 0.49 (the population $P(A=1)$) | must fail the bias margin. Population bias by quadrature (review: about -0.66, about 10 SD at n = 2,000 against a 0.25 SD margin); a constant inside the bounds passes the preflight |

Sizes: n = 2,000 except the root-n rungs. Replications: the calibration family is sized in the
declaration to a family-wise pass probability of at least 0.95 by the arm-pooled rule of
`guide/studies.md` "Sizing" (smallest multiple of 400; review estimate about 2,400 per cell for
one cell and 2,800 for four); accuracy and root-n cells sized the same way at their own rules;
the control's power computed. Budget: OLS learners; in-sample fit about 0.2 s, stacked about 1 s;
about 4 x 2,800 calibration (half stacked) + 2 x 2,800 paired + 10 x 1,000 accuracy + 3 x 1,000
root-n + 1,000 control, roughly 30,000 fits, about 3-4 CPU-hours: one cloud runner (Sonnet
medium), about 1 hour wall on 4 cores.

Red-cell reading, declared before the run: a calibration cell that misses its SE band or coverage
band reads as a variance or plug-in defect and blocks the row; an accuracy bias miss reads as an
implementation defect; the paired gate failing reads as a theory or implementation defect; a
control that passes is a dead control and the study is re-designed, not re-run.

## 6. Docs

- `docs/technical-reference/point-treatment-tmle.md`: the "ATT and ATC" paragraph of the known
  mechanism section (1250-1265) states the shipped option, its curve, the variance gain and the
  wrong-$\bar Q$ caveat; the table row "ATT and ATC" (1212); the estimator options table (606-623)
  gains `conditional_form=` ("yes, a different plug-in in the known-mechanism model"); the
  conditional-population section (73-81) links it; the refusals table gains refusals 1 and 2;
  the Readers table gets the known-score column of 2.5 and its stale placebo row is corrected.
- `docs/technical-reference/method-evidence/known-score-att.md` (new study page) and the
  implementation validation grid / `docs/technical-reference/index.md` and `evidence.md` rows.
- `docs/references.md`: Chen, Hong and Tarozzi (2008), Imbens (2004) and Frolich (2002) added
  with locators; Hahn (1998) recorded as not obtained and cited through them.
- `docs/technical-reference/method-evidence/known-treatment-mechanism.md:26-29` (ATT/ATC versus
  R `tmle`): one sentence linking the option.
- `docs/user-guide/conditional-effects.md` (the ATT/ATC reader page): when to use the option,
  including the constant-g gain and the sample-ATT sentence (8.4).
- `docs/user-guide/methods-learners.md` and the `Targeting` docstring: the study-API field.
- `tests/studies/known_mechanism_law.py:152`: the "Hahn 1998, Theorems 1 and 2 compared" comment
  re-cited to the sources read (test comment, no result change).
- `docs/roadmap.md`: X35 leaves (section 741-770 and the table rows at 72 and 150), and joins the
  delivered-items page.
- User guide: the randomized-trial / known-mechanism user page (grep `treatment_probabilities` in
  `docs/user-guide/` and `docs/examples/`) gains one short paragraph on when to use the option;
  no notebook change.
- Prose ledger (`python -m tests.prose`, `tests/prose-report.md`), `nox -s docs`.

## 7. Order of work

1. Done: the reading landed (plans #609); section 2 agrees with the restated bounds.
2. Plan review (Opus medium) and remediation.
3. Implementation on cleverly-tmle `claude/project-thread-hutgbn`, fast tests of section 4.
4. Implementation review and remediation.
5. Study declaration and design review; runner brief to the coordinator; run; register.
6. Docs; PR; merge after green CI.

No dependency on other open rows. Touches `_support_rows.py` and `tmle.py`, which X70, Fix-3 and
X6 also edit: add new rows in their own function and section, rebase only on conflict.

## 8. Open questions

1. **Default.** (Answered: keep `"arm_mean"`.) Should `"known_score"` become the default when a mechanism is declared? It is the
   TMLE of the model the declaration asserts and is efficient at a consistent $\bar Q$; with a
   wrong $\bar Q$ neither form dominates (2.3). Recommendation: keep `"arm_mean"` as the roadmap
   contract says, and document when to pick the option; revisit only with evidence across wrong-$\bar Q$ laws.
2. **Name.** (Answered: `conditional_form`, on `Targeting` in the study API.) `conditional_form` with `"arm_mean"` / `"known_score"`. Alternatives: `att_form`
   (misleading for the ATC), `conditional_weighting`. Recommendation: `conditional_form`.
3. **CDE (`intermediate=`).** Answered: supported, with the exact-law test on
   `tests/discrete_law_cde.py` (review finding 7).
4. **Sample vs population ATT.** Both estimate the population ATT. The known-score interval is
   calibrated for it; as an estimator of the sample-treated ATT the known-score form carries the
   extra term $-(A-g)(\tau-\psi)/p$. Answer (review agreed): the docs say to use `"arm_mean"` for
   a question about the treated units in the sample. No code consequence.
