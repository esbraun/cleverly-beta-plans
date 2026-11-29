# X81 plan: AdaptiveIPTW follow-ups

Rev 5.3, 2026-11-29

cleverly-tmle base `197a7f5c` (detached `origin/main`). Every `file:line` below is at that commit.
Roadmap: `docs/roadmap.md` X81 (lines 1531-1548), with "Eligibility" (234-371), "Definition of
done" (373-412) and F21 (2430-2454).

## Summary

X81 lifts four refusals of `AdaptiveIPTW` and makes one change that moves no result:

| part | request | verdict | interval | PR |
| --- | --- | --- | --- | --- |
| cache | `fit_fold_mechanisms` fits `K(K-1)/2` leave-two-out models per mechanism, not `K^2` | ships. It is bit-identical, as section 4.1 proves | unchanged | PR 1 |
| (b) | a regime with missing data and `cross_fit=True` | ships, point estimates only | none. The composite response factor is estimated | PR 2 |
| (a) | `repeats > 1` | ships, with the package's median-over-draws rule | known complete-data mechanism only (H2), as for one draw | PR 3 |
| (c) | `diagnostics.truncation_curve` | ships as a descriptive curve. Each point is the fit at that bound. WP302 Lemma 2 covers a point only at a bound that does not clip $g_0$; at a bound that clips $g_0$ the point is the package's truncated functional, with no limit claim | known complete-data mechanism only, at admitted pairs, which never clip the declared mechanism | PR 4 |
| (d) | `simulated_confounding` of a regime | ships, through the frozen-regime replay of `TMLE` | as each cell's own fit | PR 5 |
| (d) | `simulated_confounding` of an MSM | stays refused, as `api_redirection`. `AdaptiveIPTW` never fits an MSM (R3) | n/a | PR 5 |

No part needs a new limit theorem, and no source records any step as open. The ε-path condition of
S5 stays open. It was open before X81, and no part depends on it in a new way. Two new registered
studies are needed: `adaptive-iptw-repeats` for (a) and `adaptive-iptw-regime-missing-crossfit`
for (b). Parts (c) and (d) add no parameter and no repeated-sampling claim. Each confounding cell
is bit-identical to a direct fit of a configuration that a registered study already covers. The
truncation curve is descriptive, as the longitudinal truncation replay is: each point is
bit-identical to the fit at that bound, and the only intervals it shows are those of
known-mechanism fits at bounds that leave the declared mechanism unclipped. Unit tests prove
both identities. Section 5.3 gives this reading of the row's acceptance clause, which Eric accepted (Q1).

## 0. Sources read

| source | locator | what it gives | how it was read |
| --- | --- | --- | --- |
| van der Laan (2012), *Statistical Inference when using Data Adaptive Estimators of Nuisance Parameters*, UCB Biostatistics WP302 | Theorem 1 (pp. 5-6): the conditions "Empirical process condition", "Consistency conditions" and "Negligibility of second order terms" (three displays), the definition $\bar Q^r_{0,n} \equiv E_0(Y \mid A=1, \bar g_0(W), \bar g_n(W))$, the conclusion $\hat\Psi(P_n) - \psi_0 = (P_n - P_0) IC(P_0) + o_P(n^{-1/2})$, and the printed $IC = Y I(A=1)/g_0 - \psi_0 + H^r_0 (A - \bar g_0)$. The remark after Theorem 1 (p. 6), the paper's only bound: the first second-order condition holds if $\bar g^*_n - \bar g_0 = o_P(n^{-1/4})$ in $L_2$ **and** $\bar g^*_n > \delta > 0$ with probability tending to 1. That is a sufficient positivity condition for one term, not an assumption of the theorem and not a truncation rule. Lemma 1 (p. 27) and Lemma 2 (p. 28): Lemma 2 takes any $g^*_n$ with $P_n D_{H^r_n}(\bar g^*_n) = 0$ and concludes $\Psi_1(g^*_n) - \Psi_1(g_0) = (P_n - P_0) D_{H^r_0}(\bar g_0) + R_{1,n} + R_{2,n} + R_{3,n}$, which is an expansion only when $R_{1,n}$, $R_{2,n}$, $R_{3,n}$ are $o_P(n^{-1/2})$. Each of them is a product with, or an empirical process in, $\bar g^*_n - \bar g_0$, so they need $\bar g^*_n \to \bar g_0$. Section 2.1: "The parametric IPTW-estimator is asymptotically linear with influence curve …" and the claim that super learning makes the IPTW estimator "as good as" a correct parametric model. No text on truncating $g$ (no "truncat" anywhere in the PDF), on several bounds or on repeated splitting. The sign chain of pp. 26-28 gives the minus sign of the influence curve's last term (Theorem 1 prints plus). Two further print errors that change no formula: Lemma 1's proof writes $(\bar g_0 - \bar g^*_n)$ where its statement needs $(\bar g^*_n - \bar g_0)$; Lemma 2's $R_{1,n}$ has the estimator $\bar Q^r_n$ where the identity needs $\bar Q^r_{0,n}$ | First-hand. Printed pp. 5-6 and 26-29 of the bepress PDF were rendered and read as images by the local research session on 2026-11-28, `rows/X81/sources.md` (plans #934); the page numbers here are the printed ones from that read. This cloud session read the main body through WebFetch (the PDF is behind a Cloudflare challenge for `curl`). The journal version (Int J Biostat 10(1), 2014) is closed and was not read |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey and Robins, *Double/debiased machine learning*, arXiv:1608.00060v6 (12 Dec 2017) | Section 3.4: Definition 3.3 (the coordinatewise median $\tilde\theta^{median}_0$), equations (3.13) and (3.14) (the median of $\hat\sigma^2_s + (\hat\theta_s - \tilde\theta^{median})^2$), the recommendation to use medians, and Corollary 3.3: "If S is fixed, as N → ∞ …, $\tilde\theta^{mean}_0$ and $\tilde\theta^{median}_0$ are first-order equivalent to $\tilde\theta_0$ … Moreover, $\hat\sigma^2_{median}$ … can replace $\hat\sigma$" | First-hand, arXiv v6 PDF, `pdftotext`. The published version (*Econometrics Journal* 21(1):C1-C68, DOI 10.1111/ectj.12097) was not read in this session. `docs/references.md:247-256` records a first-hand reading of it with the locators p. C29 (Section 3.4) and p. C30 (Definition 3.3, (3.13), (3.14), Corollary 3.3), and the arXiv text matches that record. The plan cites the published locators from that record |
| Zheng and van der Laan (2011), CV-TMLE | Sections 2 and 2.1, pp. 2-6, as cited by the contract (S5) | not re-read. The plan cites it only as the contract already does, for S5, which X81 does not change | not read in this session |
| `drtmle` 1.1.2 | `R/adaptive_iptw.R`. Neither repeated splits nor regimes | not re-read. `drtmle` has no regime or repeat aggregate, so it is no comparator for (a) or (b) | not read in this session. The statement relies on the contract table D1-D9 (`adaptive-iptw.md:318-330`) |

No source request is open.

## 1. Scope

### What ships

1. **Cache (PR 1).** `fit_fold_mechanisms` fits one model for each unordered pair $\{k, m\}$ of
   outer folds and reads it at the rows of both folds. Each estimated mechanism needs
   $K(K-1)/2$ fits, 45 at $K = 10$ where the current code runs 100. The $K$ diagonal entries,
   which `_solve_key` overwrites, become copies of the production arrays. Every estimate, curve,
   record and slab entry that a reader reads stays bit for bit the same for every learner whose
   fit is a deterministic function of its parameters and training rows (section 4.1). The
   `plan()` fit counts change, from `K` cross-fits per mechanism to `K(K-1)/2` fits.
2. **(b) (PR 2).** Lift R17 (`iptw.py:251-258`, raised at `iptw.py:1124-1129`). A deterministic
   or known stochastic regime with `delta=` and/or `treatment_delta=` and `cross_fit=True` runs
   the composite key on the fold-wise construction of S5. The status is
   `estimated_mechanism_plugin`, as for every composite key. A new support row covers it.
3. **(a) (PR 3).** Lift R16 (`iptw.py:243-249`, `iptw.py:427-428`). `repeats=R` runs the
   inherited repeat loop (`tmle.py:3756-3793`) and reports `median_estimates`
   (`inference/influence.py:3133`). Repeats need cross-fitting, through the inherited refusal
   "repeats combines independent cross-fitting splits, and cross_fit=False makes no split to draw or
   repeat. Enable cross-fitting or set repeats=1". The interval rule stays H2: a fit reports an
   interval only when every key's mechanism is known on complete data. New support rows carry the
   splitting key `("stacked", "repeated")`.
4. **(c) (PR 4).** Lift `OPERATION_REFUSALS["truncation_curve"]` (`iptw.py:288-294`, read at
   `sensitivity/positivity.py:1432-1433`). The curve calls the shipped `_retarget_detailed`
   (`iptw.py:1655-1802`) at each bound pair. That method already refits the reduced regression and
   reruns the whole targeting loop at the bounds it is given, also on the fold slabs. Repeats take
   the median, as for every curve (`positivity.py:1647-1665`). The curve is descriptive
   (section 2.4): it makes no limit claim at a bound that clips $g_0$ and no joint claim across
   bounds.
5. **(d) (PR 5).** Lift the `adaptive_iptw` branch of `fixed_replay_refusal`
   (`sensitivity/_simulated_confounding_fixed.py:55-71`) for `ey_regime` and `ate_regime`. The
   frozen-regime replay (`_freeze_regimes`, same file 237-289) copies the estimator, freezes each
   regime's density per row, and refits `AdaptiveIPTW` on each cell's perturbed data. A cell that
   flips the treatment of a known-mechanism fit declares the flipped mechanism, as the arm axis
   does (`docs/technical-reference/validation-methods.md:1984-1990`).

### What stays refused, and with which text

| request | error, code | text (exact) |
| --- | --- | --- |
| `simulated_confounding` of `msm` on an `AdaptiveIPTW` estimator | `CapabilityError`, `api_redirection`, no roadmap | the R3 record `target_refusal("an MSM")` (`iptw.py:340-358`): "AdaptiveIPTW reports arm means, the means of known regimes, the natural-course mean, and the targets built from them. For an MSM, use TMLE, which estimates it." with the alternative "Use TMLE, which estimates it." No `AdaptiveIPTW` result with an MSM can exist, because the constructor raises R3 (`iptw.py:409-410`). The branch is defensive, and it must not cite a roadmap item, because the row leaves the roadmap |
| `repeats > 1` with `simultaneous=True`, two or more estimates, and every key's mechanism known | `CapabilityError`, `inference_gap` | the inherited `_REPEATED_BANDS_TEXT` (`tmle.py:697-701`): "The multiplier construction would use a central draw's curve rather than the split-adjusted median estimator." with the alternative "Set simultaneous=False, report one estimate, or fit one split." PR 3 raises it **before any learner** when the fit would build a band, that is under H2 with two or more estimates. A fit with an estimated mechanism builds no band (`adaptive-iptw.md:277-280`), so it is **not** refused. Section 3.3 gives the narrowing |
| `covariance()`, `contrast()`, `ratio()` on a repeated fit | `CapabilityError`, `inference_gap` and `api_redirection` | inherited `refuse_after_repeats` texts (`estimators/base.py:899-910`, `1019-1027`, `1116-1124`) |
| `truncation_curve(mechanism=False)` on an `AdaptiveIPTW` fit that reports `ey_obs` alone with missing outcomes | `CapabilityError`, `api_redirection` | unchanged, the shipped `_refuse_natural_course` text (`positivity.py:1295-1314`): "NaturalCourseMean with missing outcomes fits no treatment propensity, so there is no g(W) bound to sweep." with the alternative "Pass mechanism=True to sweep the bound on P(Delta = 1 \| A, W), which is the only mechanism this fit truncates." Such a fit fits no treatment learner (`_is_natural_course`, `tmle.py:439-461`; `fit_treatment=not natural_course`, `iptw.py:1227-1235`), so the shipped rule already catches it, and `truncation_axis(None)` already resolves to the mechanism axis (`positivity.py:1234-1258`). X81 adds no rule |
| an explicit `truncation_curve` bound pair that moves a declared value | `CapabilityError` | unchanged, the shipped text at `positivity.py:1594-1611` |

**The study-route fallthrough is a mis-pointed refusal.** `CausalStudy._adaptive_iptw_refusal`
ends with an `implementation_gap` that cites X81 (`study.py:7261-7266`). It catches functionals
on axes none of the X81 parts names: `effect_modification`, `trial`, `dose`, and `dose_response`
on a discrete design. These axes belong to other estimators, and that is an API choice, not a gap.
PR 5 replaces the fallthrough with an `api_redirection` for each axis, in the R2b form
(`axis_refusal`, `iptw.py:319-337`). The text is "AdaptiveIPTW estimates arm means, the means of
known regimes, the natural-course mean, and the targets built from them. For {axis}, use TMLE,
which estimates it." The `trial` axis names the method that estimates it (`method='atmle'`).
A parametrized test over every axis value the functionals construct pins each record. A new axis
then fails that test until someone gives it a record.

### Out of scope

- The ε-path condition of S5 (`adaptive-iptw.md:149-153`). It stays open, and every cross-fitted
  interval keeps the `_AI_EPSILON_PATH` limit (`_support_rows.py:3238-3241`).
- The cross-fitted `DRTMLE` compositions of F21. X81 (b) changes no `DRTMLE` code, and F21's
  triage question stays as it is.
- Intervals with an estimated mechanism (X36), fold targeting and fold evaluation (X61), and the
  bootstrap (X55). Those refusals keep their texts and roadmap ids.
- An MSM under `AdaptiveIPTW`. R3 is an API choice: TMLE estimates the MSM.

## 2. Theory

The base for every part is WP302 Theorem 1 as the contract states it (`adaptive-iptw.md:106-118`):
$\psi_0 = E_0 E_0(Y \mid A = 1, W)$, $\Psi(g) = P_n D(g)$ with $D(g) = Y I(A=1)/g(1 \mid W)$, the
reduced regression $Q_{r,0} = E_0(Y \mid A = 1, g_0(W))$, and the influence curve
$IC = D(g_0) - \psi_0 - H_0 (A - g_0)$ with $H_0 = Q_{r,0}/g_0$. The minus sign is the contract's
correction of the printed plus, and the first-hand sign chain of pp. 26-28 confirms it
(`rows/X81/sources.md`, "Sign chain"). Each key kind is an indicator reduction of this result (S1, S3,
S9, S10, S11).

### 2.0 The linear-remainder verdict (all parts)

**The remainder has the linear-remainder form.** The reduced regression is fitted on the estimated
index $g_n(W)$, and Theorem 1 conditions on $(g_0(W), g_n(W))$. The middle "Negligibility" term is
exactly $P_0[(Q_0 - Q_{r,0})(g_0 - g_n)/g_0]$, which is linear in $g_n - g_0$
(`adaptive-iptw.md:202-241`; `guide/linear-remainder-audit.md`, "The pattern"). It vanishes under
H1 ($Q_0 = Q_{r,0}$), which no fit can check, or under H2 ($g_n$ a function of $g_0$; a known
mechanism). **X81 ships intervals only under H2: complete data with the whole treatment mechanism
declared (`_has_known_keys`, `iptw.py:1066-1072`).** Every other fit keeps
`estimated_mechanism_plugin`: an estimated $g$, every composite key (a known $g$ times an
estimated response factor is not H2), the natural-course key, and `treatment_covariates=`. No part
changes `_inference_status` (`iptw.py:1074-1111`). Study (a) carries a non-H1 cell with an
estimated, level-set-breaking index (`vl1`, section 5.1), which `guide/science.md` "The
linear-remainder check" requires because (a) ships an interval.

### 2.1 Cache

No estimator changes. Entry $k$ of a slab, at a row of fold $m \ne k$, is the prediction of a model
trained on the rows outside $\{k, m\}$ (`_nuisance.py:3829-3836`). Entry $m$ at a row of fold $k$
is the prediction of a model trained on the same row set. Training rows reach the learner as
`train[mask[train]]` (`_nuisance.py:1425`), and `train` is `np.flatnonzero(assignment !=
fold)` (`learners/crossfit.py:480-482`), so the row set arrives in the same order both times. Both
fits clone the same resolved learner with the same parameters (`learners/_fitting.py:261`), with
the same weights and the same cluster codes. So the two models are equal whenever the fit is a
deterministic function of (learner parameters, training rows, weights, groups). That covers every
learner with a fixed `random_state`, and a `SuperLearner` whose inner folds are seeded. The
predictions are equal when the prediction call receives the same row array. The cache predicts each
fold's rows with its own call, on the same `_design_rows` slice as before. The diagonal entries
(slab $k$ at fold $k$'s rows) are overwritten by the production mechanism in `_solve_key`
(`iptw.py:1594-1597`) and in `_tilt_fold_slab` (`iptw.py:864-866`). Every transform between
`at_fold` and that overwrite works row by row (`composite_state`, `bounded`,
`missingness_at_realised_arm`). So the diagonal entries are unread. The prototype in section 4.1
replaces them with NaN and gets bit-identical results.

**What changes.** (i) A learner whose fit is not a deterministic function of its inputs: an
unseeded `random_state=None` learner, or a multithreaded learner with nondeterministic floating
reductions. Today pair $\{k, m\}$ gets two independent fits. With the cache one fitted model
serves both entries, so the two entries agree by construction, as the construction defines them.
Such a fit was not reproducible before, and it is not reproducible after. (ii) The `plan()`
counts and the planned-fit totals. (iii) Wall-clock time.

### 2.2 Part (b): a cross-fitted regime with missing data

**Estimand.** For a deterministic regime $d$ with $B = 1\{A = d(W)\}$, $\psi_d = E_0 E_0(Y \mid
A = d(W), W)$. For a known stochastic regime $g^*$, $\psi_{g^*} = \sum_a E_0[g^*(a \mid W)
E_0(Y \mid A = a, W)]$.

**Identification.** Consistency, no unmeasured confounding, positivity of $g_d$ on the rows that
$d$ selects, and missing at random for $\Delta_A$ and $\Delta$ (C5; the composite contract,
`adaptive-iptw.md:126`, S3).

**Key.** The indicator is $I = \Delta_A \Delta 1\{A = d(W)\}$, already built in `_specs` as
`np.where(recorded, chosen, 0.0)` (`iptw.py:1468-1476`). Its mechanism is $g_{c,d}(W) = \sum_a
d(a \mid W)\, P(\Delta_A = 1 \mid W)\, P(A = a \mid \Delta_A = 1, W)\, \pi(a, W)$, the composite
propensity weighted by the density (`iptw.py:1749-1752`). A stochastic regime takes one composite
arm key per arm with $T = g^*(a \mid W) Y$ (`iptw.py:1483-1496`), summed by linearity (S11).

**The steps** are standard steps (`docs/roadmap.md:282-297`). The indicator reduction S9 to $B$,
the composite indicator S3 on $B$ (an indicator reduction to a composite indicator, which the table
names), and cross-fitting S5. S5 is the construction already shipped for the composite arm keys
(the `ma_crossfit` and `c_l1` cells) and for the complete-data regime keys. The regime key differs
from an arm key only in the known weights `arm_weights = density` that turn the `(n, K)` composite
mechanism into the key's mechanism. A known weight is the chain rule for a known weight, a
standard step. No step is open and no source records one as a defect. The F21 note
(`roadmap.md:2446-2452`) says that term [B] does not arise on the fold-wise construction, and the
regime key uses the same construction. **Verdict: natural extension.**

**Influence curve and remainder.** The point needs the mechanism factors and $Q_r$ to converge
(the S5 point-consistency statement, `adaptive-iptw.md:149-153`). Because $\pi$ (and $\pi_A$) are
estimated, the key is never H2. The linear term of 2.0 is present, and **no interval ships**: the
status is `estimated_mechanism_plugin`, and the Theorem 1 spread stays a diagnostic
(`plugin_std_error`). Nothing in the inference status changes.

**What the code needs.** Nothing beyond the refusal. A scratch run with R17 bypassed (section 4.2,
smoke) fits law C l1 at $n = 3{,}000$ with ten folds and saturated factor learners, and gives
$\hat\psi_d = 0.3858$ (truth 0.390), $\hat\psi_s = 0.4261$ (0.428) and $\hat{ate} = 0.0403$
(0.038), with status `estimated_mechanism_plugin`. The refusal is the whole gap, together with
evidence the release lacked.

### 2.3 Part (a): `repeats > 1`

**Estimand and identification.** Unchanged from the single-draw key of each kind.

**Aggregate.** Draw $r$ redraws the outer folds, and the leave-two-out slabs that follow them,
from its own seed (`_repeat_draws`, `tmle.py:5852-5861`, used per draw at `tmle.py:3737-3764`). The treatment and missingness learners are resolved with
the draw seed (`iptw.py:1248-1257`), so their inner Super Learner folds and any stochastic fit
vary with the draw too. The reduced regression does not: `_reduced_learner` resolves without a
seed (`iptw.py:1520-1524`) and so takes the estimator's own `random_state`
(`tmle.py:5952-5973`). That is the `DRTMLE` convention (`drtmle.py:733-740`, `1602-1607`), and it
is deliberate: `retarget` and the truncation curve refit $Q_r$, and an unseeded reduced learner
is what lets a refit reproduce its draw. Each draw fits and targets the whole construction and
gives $\hat\psi_r$, $\hat\sigma_r^2$. The report is
$\tilde\psi = \operatorname{median}_r \hat\psi_r$ on each estimate's inference scale (log for a
ratio) and $\tilde\sigma^2 = \operatorname{median}_r\{\hat\sigma^2_r + (\hat\psi_r -
\tilde\psi)^2\}$. This is Chernozhukov et al. (2018), Definition 3.3 and equation (3.14), p. C30
(as recorded in `docs/references.md:247-256`; read here in arXiv v6, Section 3.4).

**Why the median rule applies here (the part (a) decision).** The roadmap notes that no read source
states a repeat aggregate *for this estimator*. Two options exist: refuse, or ship the median rule
as a natural extension. The second is chosen, because each step below follows from the
single-draw result and elementary properties of the median:

1. *Per draw.* Under H2, Theorem 1 with S4 and S5 gives, for each fixed draw $r$, $\hat\psi_r -
   \psi_0 = (P_n - P_0) IC + \rho_r$ with $\rho_r = o_P(n^{-1/2})$. The same open ε-path
   condition applies as for a single draw. The influence curve $IC$ is evaluated at $(g_0,
   Q_{r,0})$, so it **does not depend on the draw**.
2. *Median of a fixed number of draws.* The median is monotone and translation-equivariant, so
   $\lvert \operatorname{median}_r(a + \rho_r) - a \rvert \le \max_r \lvert \rho_r \rvert$ for any
   real $a$. With $R$ fixed, $\max_r \lvert \rho_r \rvert = o_P(n^{-1/2})$. So $\tilde\psi$ has
   the same expansion and the same $IC$. This argument is complete in itself and carries the
   claim. Corollary 3.3 of Chernozhukov et al. (2018), p. C30, is the published statement of the
   same result under the DML assumptions; the paper prints it without a proof (arXiv v6), so the
   plan cites it as a statement, not as a proof to reuse. Each ratio is a smooth transform per
   draw (the delta method), and the median is taken on the log scale.
3. *Variance.* $\hat\sigma^2_r \to \sigma^2 = \operatorname{Var}(IC)$ for each $r$ (C2), and
   $(\hat\psi_r - \tilde\psi)^2 \le 4 \max_s \rho_s^2 = o_P(n^{-1})$. So $n \tilde\sigma^2 \to
   \sigma^2$, and the Wald interval at $\tilde\sigma$ has the single-draw asymptotic coverage.
   In finite samples the displacement term only adds width.

The shipped interval precedents are TMLE's `repeats=` (the inherited loop, `tmle.py:3756-3793`)
and `DRTMLE`, which has the same linear-remainder structure as `AdaptiveIPTW` (a reduced
regression on an estimated index) and reports the median interval over draws
(`drtmle.py:733-746`). The roadmap's standard-step table (`roadmap.md:270-282`) does not list a
split median, so the plan rests the step on its own three-step argument rather than on a table
entry. No source records the median over a fixed number of splits as open or as a
defect. **Verdict: natural extension.** The median is preferred to the mean (3.13) for the reason
the paper gives (robustness to an outlying split), and so that the package keeps one rule. Both
are first-order equivalent. The repeat step adds no condition. The H2 rule and the ε-path limit
carry over unchanged.

**Without H2** (an estimated mechanism, a composite key, the natural course) each draw carries its
own linear term $P_0[(Q_0 - Q_{r,0})(g_n^{(r)} - g_0)/g_0]$. The median of the draws is still
consistent when each draw is, but no interval is claimed. The status stays
`estimated_mechanism_plugin`, and `plugin_std_error` applies the same median rule to the plug-in
spreads, as a diagnostic.

**Joint objects.** A coordinatewise median keeps no cross-estimand identity: in the smoke run,
$\widetilde{ate} = 0.07484$ while $\widetilde{ey1} - \widetilde{ey0} = 0.07522$. So the inherited
refusals of `covariance()`, `contrast()`, `ratio()` and the simultaneous band apply. Every target
requested before the fit (`ate`, `rr`, `or`, `ate_regime[...]`) is a draw-level target and is
medianed directly.

### 2.4 Part (c): `truncation_curve`

At each bound pair $b = (l, u)$ the curve reports the `AdaptiveIPTW` estimator with `g_bounds=b`
(or the observation-mechanism floor `nuisance_bound=l` on the `mechanism=True` axis), from the
cached mechanism fits. For each key, `_retarget_detailed` clips the initial mechanism to $b$, refits
$Q_r$ on the clipped design, and solves the bounded score $P_n[w H \{I - \bar g_\epsilon\}] = 0$ at
the truncated tilt (`fluctuation/mechanism.py:644-685`) until the score rule is met. The cross-fit
slabs are clipped and tilted at $b$ too (`iptw.py:1712-1740`). So each point is the fitted
estimator at that bound, bit for bit (4.4 item 1). What a point estimates depends on whether the
bound clips $g_0$.

**What WP302 covers.** Lemma 2 (p. 28) states no bound and no loop (`rows/X81/sources.md`). Its
hypothesis is a $g^*_n$ that solves $P_n D_{H^r_n}(\bar g^*_n) = 0$, which the bounded solver
supplies at the clipped mechanism (`fluctuation/mechanism.py:644-685`). Solving the score is only
the hypothesis: the conclusion is an expansion only when $R_{1,n}$, $R_{2,n}$ and $R_{3,n}$ are
$o_P(n^{-1/2})$, and those need $\bar g^*_n \to \bar g_0$. The paper's only bound is the
positivity remark after Theorem 1 (p. 6), a sufficient condition for one second-order term.
Nothing in it concerns several bounds, choosing a bound, or a curve.

- *A bound that does not clip $g_0$*. For two arms on the simplex the clip acts on $g(1 \mid W)$
  only and sets $g(0 \mid W) = 1 - \operatorname{clip}\, g(1 \mid W)$ (`Propensity.truncate`,
  `_nuisance.py:303-311`), so the condition is $l \le g_0(1 \mid W) \le u$ almost surely, and
  arm 0's factor then lies in $[1 - u, 1 - l]$. For an explicit asymmetric pair that is not the
  interval $[l, u]$ for $g_0(0 \mid W)$. With three or more arms each column is clipped to
  $[l, u]$ on its own (`_nuisance.py:312-313`), so the condition is $l \le g_0(a \mid W) \le u$
  for every arm. On the `mechanism=True` axis it is each observation factor at or above its
  floor. **[derivation]** Four steps.
  1. *The mechanism factor.* Clipping to $[l, u]$ is the projection onto an interval that
     contains $g_0(1 \mid W)$, and a projection onto a convex set is non-expansive:
     $\lvert \operatorname{clip}(g) - g_0 \rvert \le \lvert g - g_0 \rvert$ row by row, for the
     clipped initial $g_n$ and for the final clip of the tilt alike (arm 0's factor moves by the
     same amount). The p. 6 positivity condition holds with $\delta = \min(l, 1 - u)$ for two arms and $\delta = l$ for more.
  2. *The reduced regression.* At a bound the reduced regression is a regression of $Y$ on the
     clipped index, so its target is $\bar Q^{r,b}_{0,n} = E_0(Y \mid A{=}1, g_0,
     \operatorname{clip} g_n)$. Split the error in two:
     $\bar Q^r_n - \bar Q^r_0 = (\bar Q^r_n - \bar Q^{r,b}_{0,n}) + (\bar Q^{r,b}_{0,n} - \bar
     Q^r_0)$.
     - *The target's distance.* Because $\sigma(g_0) \subset \sigma(g_0, \operatorname{clip} g_n)
       \subset \sigma(g_0, g_n)$, the tower property and the $L_2$ contraction of conditional
       expectation give $\lVert \bar Q^{r,b}_{0,n} - \bar Q^r_0 \rVert_2 \le \lVert \bar
       Q^r_{0,n} - \bar Q^r_0 \rVert_2$ in $L_2(P_0 \mid A{=}1)$, and positivity carries it to
       $L_2(P_0)$ at a constant. This term inherits the unclipped fit's rate.
     - *The learner's error on the clipped index*, $\lVert \bar Q^r_n - \bar Q^{r,b}_{0,n}
       \rVert_2$, is the learner's rate on a different covariate. It is not inherited from the
       fit on $g_n$: a `DesignBasisGLM` polynomial on $\operatorname{clip} g_n$ has its own
       approximation error, kinked where the clip binds on $g_n$. Its rate is an **assumption at
       that bound**, stated as such.
  3. *The clever covariate.* $1/\operatorname{clip}(g)$ is Lipschitz with constant $1/\delta^2$ on
     the clipped range, and $H^r_n - H^r_0 = (\bar Q^r_n - \bar Q^r_0)/g^*_n + \bar Q^r_0 (g_0 -
     g^*_n)/(g^*_n g_0)$, so $\lVert H^r_n - H^r_0 \rVert_2$ is bounded by a constant times
     $\lVert \bar Q^r_n - \bar Q^r_0 \rVert_2 + \lVert \operatorname{clip} g_n - g_0 \rVert_2$.
     The constant needs $\bar Q^r_0$ bounded, which a bounded $Y$ gives.
  4. *The remainders.* $R_{1,n}$ and $R_{2,n}$ are products in $\bar g^*_n - \bar g_0$ and the
     $\bar Q^r$ or $H^r$ errors. Steps 1-3 bound each factor in its $L_2$ norm, so they are
     $o_P(n^{-1/2})$ whenever the conditions at that bound hold **in their Cauchy-Schwarz
     (norm-product) form**: a product of the $L_2$ rates of the factors, with step 2's learner
     rate on the clipped index in place of the unclipped one. A product condition stated
     directly on the unclipped functions, such as a bound on $P_0[(\bar Q^r_n - \bar
     Q^r_0)(g_n - g_0)]$, is not monotone under the clip and does not transfer. $R_{3,n} = (P_n -
     P_0)\{D_{H^r_n}(\bar g^*_n) - D_{H^r_0}(\bar g_0)\}$ is an empirical-process term, not a
     norm product. It needs $L_2$ consistency of $D_{H^r_n}(\bar g^*_n)$, which steps 1-3 give
     under step 2's assumed rate of the learner on the clipped index, together with
     cross-fitting or a Donsker class that covers both nuisances in $D_{H^r_n}$: $g_n$ and the
     reduced learner $\bar Q^r_n$ fitted on the clipped index. For $g_n$ the clip preserves
     either: clipping is 1-Lipschitz, so a Donsker class of $g_n$ stays Donsker after the clip,
     and a cross-fitted fit stays cross-fitted. The clip says nothing about $\bar Q^r_n$, whose
     class (or cross-fitting) on the clipped index is an **assumption at that bound**, like
     step 2's rate. Given both, $1/x$ is Lipschitz on $[\delta, 1]$ and products and sums of
     uniformly bounded Donsker classes are Donsker, so the class of $D_{H^r_n}(\bar g^*_n)$ is
     Donsker (with $\epsilon$ in a bounded interval). The
     comparison also does not run through the final clip alone: the clipped fit has its own
     $\epsilon$, so the chain is the clipped initial $g$, then the refit $Q_r$ on
     the clipped index (step 2), then $\epsilon = O_P(n^{-1/2})$ from the bounded score, then
     the final clip (step 1).

  Lemma 2 then covers the point under the conditions at that bound: the norm-product form for
  $R_{1,n}$ and $R_{2,n}$, and $L_2$ consistency with cross-fitting or a Donsker class of $g_n$
  and of the reduced learner on the clipped index (the latter an assumption at that bound) for
  $R_{3,n}$. This includes a bound that touches $g_0$ ($l = g_0(1 \mid W)$ on a set of positive mass). There the
  bounded score is kinked at $\epsilon = 0$, and the rows of the touching set where $\epsilon H <
  0$ drop out of both the score's derivative and the estimator's; with $H = H^r_0$ the two
  drop by the same amount, so the influence curve is unchanged. 4.4 item 4 is an implementation
  witness of the touching case; it is not a witness of this argument, which no finite test can
  check.
- *A bound that clips $g_0$ on a set of positive mass*: $\bar g^*_n$ does not converge to
  $\bar g_0$ there, $R_{1,n}$ to $R_{3,n}$ fail in general, and Lemma 2 gives nothing. No source
  says what the point converges to. The point is the package's own descriptive step, a truncated
  functional (next paragraph), with no limit claim.
- *Across bounds*: the curve makes no joint statement, names no preferred bound, and does not
  clear positivity.

**What the curve shows differs from TMLE's.** The TMLE docstring says that truncation "cannot move
the estimand: the plug-in is an average of targeted predictions and contains no mechanism at all"
(`positivity.py:1535-1538`). That is false for a Horvitz-Thompson mean, which divides by the
truncated targeted mechanism. **[derivation]** A bound that clips $g_0$ on a set of positive mass
moves the point toward $E[I T / \operatorname{clip}_b(g_0)]$, a truncated functional, and the drift
along the curve is then first-order truncation bias as well as remainder. PR 4's docstring
paragraph says so for `AdaptiveIPTW`, attributes the points at such bounds to the package rather
than to WP302, and says that the curve is descriptive.

**Intervals.** The curve rows take each point's own status. A known complete-data mechanism keeps
`influence_curve`. The grid admits only pairs that move no declared value (`positivity.py:
1573-1611`; `_moved_known_count`, 1727-1738, counts the units `Propensity.truncate` moves), so at
every admitted pair the declared $g_0$ lies in $[l, u]$, touching pairs included. The first case
above applies, the key's mechanism is $\operatorname{clip}_b(g_0) = g_0$, H2 holds, and the
interval has the single-fit justification. At a pair that touches the declared mechanism the
targeted tilt can cross the bound, so the bounded branch of `solve_bounded_mechanism` runs
(`fluctuation/mechanism.py:644-685`). The interval there rests on the derivation above and on the
4.4 item 4 identity, exactly as a direct fit at that `g_bounds` does today. No registered cell
measured it: every cell runs `g_bounds=(0.01, 0.99)` on laws where the bound is inert, and the
solver then returns the unconstrained root (the branch at `fluctuation/mechanism.py:730-737`). On an estimated mechanism the package cannot tell
whether a bound clips $g_0$, so every point reports the plug-in columns (`spread_columns`) as a
diagnostic, as a selector-path C-TMLE curve does, and the docs copy the descriptive replay's
disclaimer (section 5.3). **No new interval claim is made**, so there is no study (section 5.3).

### 2.5 Part (d): `simulated_confounding` of a regime

The surface perturbs $A$ and $Y$ through a latent $U$, holds the declared density $q(a \mid W)$
fixed per row, and refits (`validation-methods.md:1992-1997`). For `AdaptiveIPTW` each cell is the
`AdaptiveIPTW` regime fit on the cell's empirical law, with the frozen density. It estimates the
same functional $E_W \sum_a q(a \mid W) E(Y' \mid A' = a, W)$ that the TMLE regime surface
targets. A regime with a 0 or 1 density takes the deterministic key S9, and any other takes S11:
`_FrozenRegime.density` returns the values that `_specs` reads (`iptw.py:1465-1468`), and it
carries the source declaration (`_simulated_confounding_fixed.py:140-150`). On a known-mechanism
fit, a cell that flips the treatment declares the flipped mechanism $(1 - k_A) g(a \mid W) + k_A
g(1 - a \mid W)$, as the arm axis does. That is the exact mechanism of the cell, so H2 holds and
the cell keeps its interval. No new claim is made: each cell is a direct fit of a configuration
that the registered `adaptive-iptw` rows `AI.known_regimes.*` and `AI.points_regime` already cover.
The MSM half is moot (section 1).

## 3. Code

### 3.1 PR 1: the cache

- `src/cleverly/estimators/_nuisance.py:3820-3955` (`fit_fold_mechanisms`). Replace the per-fold
  loop with the pair loop of `fit_inner_designs` (`_nuisance.py:3742-3773`). For each $k <
  K - 1$ call `cross_fit_companion` with `fit_mask = eligible & (assignment != k)`, `only =
  range(k + 1, K)`, the `predict_designs` it uses today, and `companion_designs = {name:
  _design_rows(design, held[k])}`. Write `slab[k][held[m]]` from the scattered prediction and
  `slab[m][held[k]]` from the companion stack. Do this for each of the three mechanisms: treatment
  `g` with `classes=arms`; $\pi_A$ ("pi_a"); and $\pi$ at each arm's `RowDesign`
  (`_mechanism_designs`, `_nuisance.py:2206-2233`; `_mechanism_columns`, 2236-2249). Initialise
  every slab as a copy of the production array (`nuisance.propensity.values`,
  `nuisance.treatment_observation`, `nuisance.missingness`). Then the diagonal holds the production
  values, as `fit_inner_designs` does (`_nuisance.py:3726-3733`). Keep the known-mechanism branch
  (`_nuisance.py:3953-3957`). Companion designs must stay `RowDesign` slices, because
  `tests/unit/test_counterfactual_row_designs.py:593-597` counts the readers that receive a
  `RowDesign`.
- Rewrite the docstring paragraph "Cost is `K` times the mechanism fitting" (`_nuisance.py:
  3849-3854`) and the `FoldMechanisms` docstring (`_nuisance.py:606-613`). The diagonal is now
  the production array.
- `src/cleverly/_planned_fits.py`. `FitCounter.cross(learner, target, folds, *, task, fit_mask,
  constant_skip, stack)` (`868-878`) and `count_cross_fit` (`660`) count every fold of a
  cross-fit and take no `only=`. Add a keyword `only: Sequence[int] | None = None` to both, which
  counts the folds it names and defaults to all of them, so every existing caller is unchanged.
- `src/cleverly/estimators/iptw.py:1273-1361` (`_plan_extras`). Count `K(K-1)/2` fits per
  estimated mechanism: one `counter.cross(..., only=range(k + 1, K))` per $k < K - 1$, mirroring
  the pair loop. Change the item texts "per outer fold" to "per pair of outer folds". 4.1 item 5
  pins the plan to the spy count.
- Parallelism. The pair pattern parallelises over `later` inside each $k$, as
  `fit_inner_designs` does. The results do not depend on `n_jobs` (section 4.1, check 4).

### 3.2 PR 2: part (b)

- `iptw.py:1124-1129`. Delete the R17 branch. Delete `R17` (`iptw.py:251-258`) and its export.
- `src/cleverly/_support_rows.py:3261-3504`. Add the row `AI.points_regime_missing.cross_fit`
  (engine `adaptive_iptw`, `splitting=_AI_STACKED`, kinds `_POINT`, the options of `cross`,
  families `("P5", "P6")`, `missing=("outcome",)`), with the cells
  `bias/{ey_d,ey_s,ate_s_vs_d}__regime_missing_crossfit` and the necessity rows of
  `rm_cf_rate`. Add the row `AI.points_regime_missing_treatment.cross_fit` with `missing=("outcome",
  "treatment")` and the cell `bias/ey_d__regime_missing_treatment_crossfit`. Both cite the new slug
  `adaptive-iptw-regime-missing-crossfit`, and their limits are `_AI_COMPARATOR` (reworded as "no
  comparator", section 5.2), `_AI_LEARNERS`, `_AI_PLUGIN` and `_AI_EPSILON_PATH`. Rename the
  existing `AI.points_regime_missing` (3476-3485) to `AI.points_regime_missing.in_sample`, for
  symmetry with the arm rows. Its owner map key at `_support_rows.py:2890` moves with it.
- `iptw.py:1013`. Update the comment.

### 3.3 PR 3: part (a)

- `iptw.py:427-428`. Delete the `repeats` rule and `R16` (243-249).
- `iptw.py:2162-2183` (`_fit_single`). `result.extra["adaptive_iptw"]` stays the record of draw 0,
  as `DRTMLE` documents for its record (`drtmle.py:738-740`). Each draw's own record stays on
  `result.repeats[r].fluctuations[group].record`, which `_fluctuation` (2111-2160) already
  attaches. The record docstring (`AdaptiveIPTWFit`, `iptw.py:602-713`) and `summary()` say so.
- **Seeds under repeats.** The `AdaptiveIPTW` class docstring gains a `repeats` paragraph that
  states the convention of 2.3: a draw varies the outer split and the treatment and missingness learners,
  which take the draw seed, and the reduced regression takes the estimator's `random_state`, so
  that `retarget` and the truncation curve reproduce each draw. No code changes; 4.3 item 2 pins
  it.
  The `summary()` line "Each estimate is the median of R cross-fitting repeats …" comes from
  `_method_summary.py:436`. Check that it prints for `adaptive_iptw`, and add it if it does not.
- **Band preflight.** `TMLE._preflight_fit_configuration` refuses a repeated fit with
  `simultaneous and len(estimands) > 1` (`tmle.py:3445-3458`). `AdaptiveIPTW` reaches that code
  through `super()` (`iptw.py:1146-1149`). The rule is too broad here: a fit with an estimated
  mechanism builds no band (`supplies_inference` at `tmle.py:3906`), so a default
  `AdaptiveIPTW(repeats=5)` with an estimated `g` would be refused for a band it never builds.
  Add a hook `TMLE._would_build_band(data, estimands) -> bool`, which returns True on TMLE.
  `AdaptiveIPTW` overrides it to return `self._has_known_keys(data)` unless
  `self._closed_form_only(...)`. Guard line 3445 with the hook. The construction-site check
  (`tmle.py:3919-3927`) stays as the backstop. A known, multi-estimand, repeated fit with
  `simultaneous=True` then refuses before any learner, and the spy learner of
  `test_adaptive_iptw_refusals.py` shows zero fits.
- The support key needs no change: `src/cleverly/_support.py:1197-1200` appends `repeated` to
  the splitting whenever `repeats != 1`, so a repeated `AdaptiveIPTW` fit already carries
  `("stacked", "repeated")`. The rows `AI.known_arms.targeted.repeated`,
  `AI.known_arms.one_step.repeated`, `AI.known_regimes.targeted.repeated`,
  `AI.known_regimes.one_step.repeated` and `AI.points.cross_fit.repeated`, all with
  `splitting=("stacked", "repeated")` and the slug `adaptive-iptw-repeats`, are added by the
  commit that registers the study, not by PR 3's code commit: a row cites a registered record.
  Until then a repeated fit matches no row and reads `experimental`, which the study module's
  docstring states and 4.3 item 9 pins. Each row carries `kinds` `point` and `wald` only: the single-draw
  `AI.known_arms.targeted` row's `band` kind and band cell (`_support_rows.py:3290-3301`) do not
  carry over, because a repeated fit refuses the band (section 1). Their limits are those of the
  single-draw rows, plus "the coverage of the
  median was measured at R = 5 draws". A repeated fit with weights, clusters, strata or missing
  data matches no row and carries `experimental`, as the TMLE repeated rows do
  (`_support_rows.py:776-777`).
- Clusters with repeats. `point_floor_family(..., repeated=True)` (`_support.py:1155-1161`)
  already selects the repeated floor family, and this PR changes nothing there. A test pins the
  status that results.

### 3.4 PR 4: part (c)

- `src/cleverly/sensitivity/positivity.py:1432-1433`. Delete the `adaptive_iptw` early return.
  Delete `OPERATION_REFUSALS["truncation_curve"]` (`iptw.py:288-294`).
- `positivity.py:1378-1398` (`refits_reduced_regressions`). Return True for
  `fitted_method == "adaptive_iptw"`. Each bound refits $Q_r$ per key per round, and per draw. The
  capability row (`assessment.py:1548-1560`) then prices the curve as refitting work, as for a
  guarded DR-TMLE. Check the guard at 1436: it applies to `DRTMLE` only, and `AdaptiveIPTW` must
  not reach `_reduction_configuration_refusal`.
- `positivity.py:1369-1375` (`_TRUNCATION_RULES`) and `truncation_axis` (1234) are unchanged. A
  missing-outcome `ey_obs`-alone fit fits no treatment learner, so `_refuse_natural_course` and the
  `None` resolution already handle it (section 1). A fit that also reports `par` or `paf` fits
  $g$, and a $g(W)$ bound moves its reference-arm key, whose composite mechanism contains $g$, so
  that curve runs. A complete-data `ey_obs`-alone fit reads no key (`_closed_form_only`,
  `iptw.py:1056-1064`), and its curve runs flat: every point equals the fitted estimate, the
  sample mean of $Y$. That answer is correct for the estimand, so it is not refused; if
  `_retarget_detailed` does not already return the closed form at every pair, PR 4 makes it. 4.4
  item 6 pins all three.
- `positivity.py:1535-1538`, the `truncation_curve` docstring. Add the `AdaptiveIPTW` paragraph of
  2.4: each point is the fit at that bound; at a bound that leaves $g_0$ unclipped WP302 Lemma 2
  covers the point under the conditions at that bound (the norm-product form for $R_{1,n}$ and
  $R_{2,n}$, with the learner's rate on the clipped index as an assumption; for $R_{3,n}$,
  cross-fitting or a Donsker class of $g_n$ and of the reduced learner on the clipped index, the
  latter an assumption at that bound), and at a bound that clips $g_0$ the point is a
  truncated functional of the package's, with no limit claim and no source; the curve makes no
  joint statement across bounds and names no preferred bound; intervals appear only on a known
  complete-data mechanism, at the admitted pairs. The paragraph says what the evidence is: the
  registered calibration cells measured bounds that do not bind; at a pair that touches the
  declared mechanism the interval rests on the derivation of 2.4 and the identity of 4.4 item 4,
  as a direct fit at that bound does.
- `_moved_factor` and `_clipped_fraction`. Confirm that they read the composite factors of an
  `AdaptiveIPTW` composite fit, through `nuisance.propensity`, `treatment_observation` and
  `missingness`. Test the `truncated_factor` column (section 4.4).
- The capability sweep (section 6) adds `truncation_curve` to every `iptw` kind's `must_run`.

### 3.5 PR 5: part (d), and the X81 references that remain

- `sensitivity/_simulated_confounding_fixed.py:55-71`. For `method == "adaptive_iptw"`: when
  `target == "msm"`, return `iptw_estimator.target_refusal("an MSM")`. Otherwise fall through to
  the shared checks (`declares_replay`, `_regime_item`), as `TMLE` does. Update the comment at 55-56.
- `_freeze_regimes` (237-289) copies `estimator.interventions` into `_FrozenRegime` items. Confirm
  that `AdaptiveIPTW._check_regime_learner` (`iptw.py:1135-1144`) and `_specs` read the frozen
  density through `self._regimes(data, None)`, with no callable re-evaluation, and that
  `density_kind` passes `check_regime_density`. A test covers this (4.5).
- The known-mechanism flip. The arm axis declares the flipped mechanism (`test_adaptive_iptw_
  refute.py`). Find where that declaration is built (grep `with_treatment` / `known_treatment` in
  `sensitivity/simulated_confounding.py`) and confirm that it is axis-agnostic. If it branches on
  the arm axis, extend it to the regime axis.
- `study.py:7221-7266`. The fallthrough fix of section 1.
- `iptw.py:1013` and `_nuisance.py:3852`. Remove the X81 comments, so that nothing under `src/` or
  `tests/` names X81.

## 4. Tests

The fast tier runs every test here. Each witness is computed on the test side, from the law or by
a longhand, and none is read back from the estimator.

### 4.1 PR 1: cache bit-identity (`tests/unit/test_adaptive_iptw_fold_mechanism_cache.py`, new)

A scratch prototype built for this plan
(`rows/X81/proto/cache_proto.py`)
already shows the identity at 197a7f5c on five configurations: law P with a correct logistic $g$; a
seeded `RandomForestClassifier`; law MA, cross-fitted with both factors; law CN, the natural course;
and law M with three arms. In every case the off-diagonal slab entries are bit-identical, the old
diagonal (a refit) equals the production array bit for bit, and the full fit's estimates and
curves are bit-identical. They stay identical when the diagonal is NaN.

1. Keep the current per-fold implementation in the test module as `_reference_fold_mechanisms`,
   copied from `_nuisance.py:3820-3955` at 197a7f5c. Assert `np.array_equal` (no tolerance)
   between the shipped and the reference slabs off the diagonal, for each of `propensity`,
   `treatment_observation` and `missingness`. Use five learners: `LogisticRegression`, a seeded
   `RandomForestClassifier`, a seeded `SuperLearner` with two candidates, a screened learner
   (`screen_treatment=True`), and a grouped fit with `cluster=`. Use six data shapes: complete,
   `delta=`, `treatment_delta=`, three arms, natural course, and weights.
2. The diagonal entries equal the production arrays bit for bit.
3. **The diagonal is unread (mutation control).** Monkeypatch the shipped function to write NaN on
   the diagonal. Every estimate, curve, `extra["adaptive_iptw"]` field and score is bit-identical
   to the unpatched fit. A deliberate-mutation control writes the **off**-diagonal entry
   `slab[k][held[m]]` from the model that left out only fold $m$, which is the pooled design. It
   must move at least one estimate by more than `1e-8`, which shows that the check has power. A
   second control swaps the companion and scattered entries for one pair. It must also move the
   estimate on law MA.
4. `n_jobs=1` and `n_jobs=2` give bit-identical slabs.
5. A spy learner counts `fit` calls: $K(K-1)/2$ per estimated mechanism (45 at $K = 10$, 3 at
   $K = 3$). The `plan()` totals equal the spy counts.
6. Update the pinned counts in the tests that read them: `test_counterfactual_row_designs.py:596`
   and any `plan()` snapshot that names `leave-two-folds-out`.

### 4.2 PR 2: part (b)

In `tests/unit/test_adaptive_iptw_regimes.py` and `test_adaptive_iptw_foldwise.py`. The law is the
exact finite law `tests/discrete_law_composite.py` (TWO), with the missingness depending on $A$ and
$W$, so that each factor is nonzero.

1. **Longhand equality.** For $d$ = `Rule(1{W != 0})` and the stochastic tilt (0.2, 0.8, 0.8), the
   cross-fitted fit with oracle factor learners (`mar.LawTreatment`, `mar.LawResponse`) equals a
   test-side fold-wise loop: the composite product per fold slab, the density weights, the
   leave-two-out designs and the pooled ε. Compare the estimate, the curve and each fold's $Q_r$
   to `1e-10`.
2. **Fold independence.** Perturb fold $k$'s $Y$ and $A$. Fold $k$'s $Q_{r,k}$ is unchanged at
   round 0 and at every replayed round, with the regime key, for $\Delta$ and for $\Delta_A$. A
   pooled-design mutation (the production `g` at the training rows) fails it.
3. **Nonzero witnesses, each a mutation that must fail the longhand by more than `1e-6`:**
   - (M1) drop $\pi_A$ from the regime key's mechanism, so the key divides by $g \pi$;
   - (M2) drop $\Delta$ from the indicator, giving $1\{A = d(W)\}$;
   - (M3) weight by arm 1's column in place of `density`;
   - (M4) for the stochastic regime, regress $Y$ in place of $g^*(a \mid W) Y$;
   - (M5) read fold $k$'s production slab at its training rows, the pooled design.
   The test asserts at the oracle law that each mutated quantity differs from the shipped one by
   at least `1e-3`, so none can vanish at the truth.
4. **Status.** `estimated_mechanism_plugin`. `std_error` raises `CapabilityError`, and
   `plugin_std_error` returns.
5. **Refusals.** Replace the R17 tests (`test_adaptive_iptw_refusals.py:318-345`) with tests that
   the same calls now fit, and that the arm fit still runs. The R21 and untrainable-pair refusals
   (`iptw.py:868-950`) hold for a regime key: two folds that hold every $\Delta = 0$ row are
   refused with zero fits.

### 4.3 PR 3: part (a)

In `tests/unit/test_adaptive_iptw_repeats.py` (new). Its structure follows
`tests/unit/test_longitudinal_repeats.py` and `test_repeated_crossfit.py`.

1. **`repeats=1` is bit-identical** to a record captured before `repeats` was admitted
   (estimates, curves, record and plan counts; `tests/unit/_adaptive_iptw_repeats_golden.py`,
   written at cleverly-tmle `331c033`) for the eleven single-draw fits of
   `test_adaptive_iptw_surface.py`: the nine of this plan's base and PR 2's two cross-fitted
   regime fits with missing data. A second test checks that the records cover every single-draw
   fit of the surface test, which gains the two repeated sweep kinds of section 6.
2. **Each draw is a single fit.** For R = 3, draw $r$ equals bit for bit a `repeats=1` fit built
   with that draw's split (the `SplitPlan` of `result.repeats[r]`), the draw seed for the
   treatment and missingness learners, and the estimator's base `random_state` for the reduced
   regression: known arms, known regimes, estimated arms, composite. One case uses a stochastic
   reduced learner, an unseeded `RandomForestRegressor()` (`random_state=None`) as
   `reduced_outcome_learner`, so that the resolver's seed decides its fit: `resolve_learner`
   keeps an explicit seed and seeds only an unset `random_state`
   (`learners/super_learner.py:817-860`, `seed_unset`), so a seeded forest would ignore both
   seeds and the leg could not fail. The test asserts that the learner's `random_state` is
   `None` before resolution, and pins the convention of 2.3 both ways: the draw equals the fit
   whose reduced learner takes the base `random_state`, and differs by more than `1e-8` from the
   fit whose reduced learner takes the draw seed. A second check on the same fit: `retarget` at the fitted settings reproduces each
   draw bit for bit.
3. **Median rule, nonzero witnesses.** On a small-$n$ law where the draws differ by more than
   `1e-4`:
   - an odd R = 3, where the point is the middle draw and a mean-of-draws mutation fails;
   - an even R = 4 on `rr`, where the median is taken of the logs, and the raw-scale median differs
     by more than `1e-6`;
   - the displacement term, where $\tilde\sigma^2$ exceeds the median within-draw variance by more
     than `1e-10` and a mutation without displacement fails;
   - the coordinatewise median, where `ate` differs from `ey1 - ey0` at the median by more than
     `1e-6` (this shows why `contrast()` is refused);
   - the reported curve, which comes from the central draw, or is the mean of the two central
     draws at even R.
4. **Status.** A known fit keeps `influence_curve`. An estimated fit keeps
   `estimated_mechanism_plugin`, and `plugin_std_error` is the median rule of the plug-in spreads.
   A composite fit stays withheld.
5. **Band preflight.** A known, two-estimate fit with `repeats=3` and `simultaneous=True` refuses
   before any learner (spy: zero fits) with `_REPEATED_BANDS_TEXT`. The same fit with an estimated
   mechanism runs and builds no band. A known one-estimate fit runs.
6. **Joint refusals.** `covariance()`, `contrast()` and `ratio()` raise the inherited texts.
7. **Record.** `extra["adaptive_iptw"]` is draw 0's record, and each `repeats[r]` record is its
   own (the epsilons differ).
8. **In-sample.** `cross_fit=False, repeats=2` raises the inherited text before any learner.
9. **Support.** The key's splitting is `("stacked", "repeated")`. Until the study registers, a
   repeated fit is `experimental`; the registration commit adds the rows (3.3) and changes this
   test to a known-arms fit that matches `AI.known_arms.targeted.repeated` and is `supported`. A
   weighted repeated fit is `experimental` either way.
10. **Clusters.** A clustered repeated fit takes the status that `point_floor_family(repeated=True)`
    gives, and the test pins it.
11. Delete `test_r16_repeats_are_an_implementation_gap` (`test_adaptive_iptw_refusals.py:278-283`).

### 4.4 PR 4: part (c)

In `tests/unit/test_adaptive_iptw_truncation.py` (new). Its structure follows
`test_longitudinal_truncation_refit.py`.

1. **Each point is the fit at that bound.** For every grid pair, the row's `psi` and its interval or
   plug-in columns equal bit for bit a fresh fit with `g_bounds=pair` (or `nuisance_bound=lower`
   on the mechanism axis), on the same seed. Cover known arms, estimated arms, composite (both
   axes), natural course (mechanism axis), regime, three arms, in-sample, cross-fitted, and
   repeats R = 3 (the median of the per-draw retargets).
2. **The fitted bound reproduces the fit**: `delta_from_fitted == 0.0` exactly where
   `is_fitted_bound`.
3. **Active bound (nonzero witness).** On law P at $n = 3{,}000$, the bound 0.2 binds on $g$: the
   smoke run moves `ate` by 0.0196. Three mutations must each move the 0.2 point away from the
   fresh fit by more than `1e-6`: (i) reuse the fitted mechanism, ignoring the bound; (ii) reuse
   the fitted $Q_r$ without the refit; (iii) skip the targeting loop and report the one-step
   value at the bound.
4. **Known mechanism.** The default grid omits every pair that moves a declared value. An
   explicit pair raises the shipped text. The rows carry `treatment_mechanism="known"` and
   intervals. **Touching pair (implementation witness of the touching case).** A declared mechanism whose value in one cell
   equals a grid lower bound exactly, so `_moved_known_count` is 0 and the pair is admitted. The
   law is chosen so that the targeting tilt pushes that cell below the bound: the test asserts
   that at least one row of the targeted mechanism sits at the bound, so the bounded branch of
   `solve_bounded_mechanism` runs. At that pair (i) the row equals the fresh fit with
   `g_bounds=pair`, interval included; (ii) the bounded score is below `tol`; (iii) the standard
   error equals a test-side longhand of the curve $D(g^*) - \psi - H(A - g^*)$ at the clipped
   targeted mechanism, to `1e-10`. A mutation that builds the interval at the raw (unclipped)
   tilt moves the standard error by more than `1e-8`. The item checks the implementation of the
   bounded branch at a touching pair; the asymptotic claim of 2.4 at that pair rests on the
   derivation, which no finite test witnesses.
5. **Columns.** `truncated_factor` names the composite factors that a mechanism-axis bound
   clips. An estimated fit carries `plugin_std_err` and no `ci_lower`.
6. **Natural course.** (i) A missing-outcome `ey_obs`-alone fit: `mechanism=False` raises the
   shipped `_refuse_natural_course` text (`api_redirection`), `None` resolves to the mechanism
   axis, and the fit records `fits_treatment=False`. (ii) A missing-outcome fit of `ey_obs` and
   `par` (and one of `ey_obs` and `paf`): the $g$-axis curve runs, and at a bound that clips the
   fitted $g$ the `par` point differs from the fitted value by more than `1e-6` (nonzero
   witness: the reference-arm key's composite mechanism contains $g$). (iii) A complete-data
   `ey_obs`-alone fit: the curve runs, and every point equals the fitted estimate, the sample mean
   of $Y$, to `1e-12`.
7. **Persistence and cost.** `save` → `load` → curve equal. The capability row reports the
   refitting cost, because `refits_reduced_regressions` is True.
8. Delete the refusal assertion for `truncation_curve` in `test_adaptive_iptw_surface.py`, and
   change the `OPERATION_REFUSALS` inventory test in `test_adaptive_iptw_api.py`.

### 4.5 PR 5: part (d)

In `tests/unit/test_adaptive_iptw_refute.py` and `test_simulated_confounding_gate.py`.

1. **Zero strength.** The `(0, 0)` cell of an `ey_regime[d]`, an `ey_regime[s]` and an
   `ate_regime[d vs never]` surface returns the fit bit for bit. Cover in-sample, cross-fitted,
   known and estimated mechanisms, and a baseline-stratum alias.
2. **Nonzero cell = direct fit.** For one nonzero cell, the value equals a direct `AdaptiveIPTW`
   regime fit on that cell's perturbed frame with the frozen densities, bit for bit. The densities
   are passed as `Stochastic(..., density_kind="known")` with the arrays.
3. **Known-mechanism flip.** The cell's fit declares $(1 - k_A) g + k_A g(1 - a)$ and fits no
   treatment learner (spy). It keeps `influence_curve`. A mutation that declares the unflipped
   mechanism moves the cell by more than `1e-6`.
4. **Nonzero witnesses for what is specific to `AdaptiveIPTW`:**
   - (D1) a replay that reuses the source fit's mechanism in place of refitting it moves a nonzero
     cell by more than `1e-6`;
   - (D2) the stochastic key's target reads the perturbed $Y'$, and a mutation that reads $Y$
     fails.
   The density freezing is shared code. Its own mutations M1-M3 live in the TMLE tests
   (`test_simulated_confounding_msm.py`, the regime tests). The surface changes only $A$ and $Y$,
   and a declared density reads only $W$. So freezing cannot change an `AdaptiveIPTW` cell on any
   exact law, and the plan says so rather than inventing a witness.
5. **MSM.** `fixed_replay_refusal(adaptive_estimator, "msm")` returns the R3 record
   (`api_redirection`, no roadmap). Change the parametrization at
   `test_simulated_confounding_gate.py:187-201`: `adaptive_iptw` leaves the X50/X51 list, and a new
   test pins that regimes run and that the MSM is redirected.
6. **Study fallthrough.** A parametrized test over every functional axis that `study.py`
   constructs asserts `_adaptive_iptw_refusal` returns either None (arm, regime) or an
   `api_redirection` with no roadmap.
7. **No X81 left.** `grep -rn X81 src tests docs` is empty after PR 5. Add this as an assertion to
   the roadmap-reference test, if one exists, and otherwise as one line in the new gate test.

## 5. Studies

Both studies are new registered records under `tests/studies/`, with their own named seed streams
(`stream_seed(STUDY, "property_sample", scene, r)`). Their laws and learners come from
`tests/studies/adaptive_iptw_laws.py` and the shared law modules. Neither changes the `adaptive-iptw`
gate study, its manifest or its red-cell owners. Both use the `reporting` publication policy
because they are property studies with no comparator, the same as the gate study. Their primaries
gate. Every fit uses the gate study's construction (`canonical_adaptive_iptw.py:346-375`):
`DesignBasisGLM(degree)` reduced regression, `g_bounds=(0.01, 0.99)`, `tol=1e-8`, `max_iter=100`
and `n_folds=10`. The design test of each study computes every R, every pass probability and every
control power from the declared numbers. The figures below are planning values from
`rows/X81/proto/sizing.py` (a normal approximation, for the bias and control rows) and
`rows/X81/proto/rem3_sizing_design.py` (the prototype of the sizing procedure of 5.1 over the
calibration family, from the gate study's committed replicates). The operating characteristics
of 5.1 at the declared frame counts are the sizing module's own
(`tests/studies/adaptive_iptw_repeats_sizing.py`, `OPERATING_CHARACTERISTICS`), simulated on the
study's seeds. The SE-ratio rule needs the 99% interval inside [0.93, 1.07]. The bias rule
needs the 99% interval of the standardized bias inside ±0.25. A control fails when its interval
lies wholly outside the margin.

Timings come from smoke fits on this 4-vCPU machine at 197a7f5c, with the refusals bypassed in
scratch: `smoke.py` and `smoke2.py`-`smoke4.py` in `rows/X81/proto/`. Those smokes ran with
threads unpinned. Review 2 re-timed the `pd_repeats` fits with one thread
(`review2_timing.py`), which is 1.10 times slower, and every CPU-hour figure below uses the
one-thread cost. Each budget below is 1.5 times that estimate.

### 5.1 `adaptive-iptw-repeats` (PR 3)

| scene | law, n | fits per draw | R | cells |
| --- | --- | --- | --- | --- |
| `pd_repeats` | PD with the declared known mechanism, n = 2,000 | four fits at `repeats=5`, `simultaneous=False`: arms targeted, arms one-step, regimes targeted, regimes one-step | the sizing rule's R (planning value 16,000, the mean R of the sizing module's simulated runs under the moment truth, rounded up to a multiple of 400) | `interval_calibration/{ey0,ey1,ate,rr,or}__known_arms_repeated__correctly_specified`, the same for `one_step_known_arms_repeated`, and `{ey_never,ey_d,ey_s,ate_d,ate_s}` for `known_regimes_repeated` and `one_step_known_regimes_repeated`. That is 20 positive calibration cells |
| `p_correct_repeats` | P, n = 3,000, correct logistic $g$ estimated | arms at `repeats=5` | 800 | `bias/{ey0,ey1,ate}__correct_repeated`, positive (point only) |
| `vl1_repeats` | VL1 (non-H1), n = 2,000 | `ey1` at `repeats=5`, under `ValidityLogistic("lsb")` and `ValidityLogistic("glm")` | 800 | `bias/ey1__level_set_breaking_repeated` (**control**: must fail); `spread/parametric_q_ne_qr_repeated` (diagnostic) |
| `repeat_stability` | PD known, one fixed sample at `stream_seed(STUDY, "repeat_stability", "sample")`, n = 2,000 | at each of 400 fold seeds, the `repeats=5` arm fit and draw 0 alone: a `repeats=1` fit at the first seed the five-draw plan spawns, which the trial checks equals the five-draw fit's draw 0 | 400 seeds | `repeat_stability/{ate,ey1}__{five_draws,one_draw}`: four diagnostic cells, the five-draw and the one-draw report of each key; the summary reads the across-seed SD of the first over the second |
| primary | PD with the declared known mechanism, n = 2,000, on the study's own replicate seeds | the arms targeted fit at `repeats=5` (scenario `known_arms_repeated`), estimands `ey0`, `ey1`, `ate` | 1,000, the project's floor for a primary | the study's primary rows, which gate. No comparator (below) |
| sizing stage | PD with the declared known mechanism, n = 2,000, fresh frames on the study's own `stream_seed(STUDY, "pilot", "pd_repeats", r)` | the gate's four single-draw `pd_known` fits and the four `pd_repeats` fits, on the same frame | 4,000 frames; 20,000 more only if stage 1 gives no R | the sizing input of the calibration family, not published |

**Controls and the failures they target.**

- `vl1_repeats/lsb` is the linear-remainder detecting cell. It targets the failure "the median hides
  the first-order term". On the non-H1 law VL1, with a learner whose error breaks the level sets
  of $g_0$, each draw carries $P_0[(Q_0 - Q_{r,0})(g_n - g_0)/g_0]$ and the median carries it too.
  The gate study's single-draw reading is a standardized bias of -0.69 (`ey1__level_set_breaking`,
  `tests/canonical/adaptive_iptw/properties.csv`). The planning power to fail at R = 800 is 1.000.
  If this control passes, that is a defect suspect, never a finite-sample red.
- `spread/parametric_q_ne_qr_repeated` shows that the plug-in spread stays conservative under a
  correct parametric $g$ on a non-H1 law (the projection, `adaptive-iptw.md:227-230`). It is a
  diagnostic and carries no verdict.
- No calibration-level control is declared for the median itself. Under H2 the draws differ by
  about 2 to 5% of an SE at n = 2,000: in the smoke run the draws of `ate` spread over
  0.0741-0.0761 against an SE of 0.024. So a wrong aggregation rule (a mean, no displacement, the
  raw scale for a ratio) moves coverage by far less than any feasible R can see. Those failures
  are caught exactly, by the unit mutations of 4.3. Declaring a repeated-sampling control that
  cannot fail would be gaming, so the plan declares none.

**Sizing input.** The 20 repeated cells mirror the gate study's 20 single-draw known-mechanism
cells, which read SE ratios 0.9695 to 1.0246 at R = 2,000 (`properties.csv`). Under H2 the median
of five draws differs from one draw by 2 to 5% of an SE (the smoke run of the last control
bullet), which moves an SE ratio by well under 0.01. So the input is the single-draw reading of
each cell, corrected by the paired repeated-minus-single shift where that shift is resolved. A
repeated reading on its own frames would be the wrong input: at 400 frames its SE-ratio SD is
about 0.038, half the 0.07 half-band. The single-draw reading plus the paired shift has the
precision of all the single-draw frames, because the paired difference is nearly free of data
noise (`ate` and `ey1` estimates correlate 0.9995 across the two fits, and
$\operatorname{sd}(se_5/se_1)$ is 0.004 to 0.005; `rows/X81/proto/review2_paired.py`).

The gate's 2,000 draws alone are too coarse. They are 7 distinct estimands (below) with
heterogeneous readings (GLS heterogeneity Q 12.84 on 6 df, p = 0.046; review 3,
`review3_heterogeneity.py`), and the rule for distinct settings, `per_arm_replicates`, finds no R
up to 40,000 at a 2,000-draw input (family 0.898 at 40,000): with $\sigma_P = 0.017$ a cell that
reads 0.970 keeps a predictive probability of a few percent of a true ratio below 0.94, and no R
passes such a cell. `guide/studies.md` "Sizing" prescribes extending the pilot of such a cell. The
sizing stage therefore adds fresh frames, and it publishes no row:

- *Frames.* `draw_frame("pd", 2000, seed)` at `stream_seed(STUDY, "pilot", "pd_repeats", r)`,
  with `STUDY` the new study's record, so no frame repeats a gate frame or a study frame.
- *Fits per frame.* The gate's four single-draw fits, called as the gate calls them
  (`canonical_adaptive_iptw.FITS["pd_arms"]`, `"pd_arms_one_step"`, `"pd_regimes"`,
  `"pd_regimes_one_step"`, the `pd_known` scene), and the four `pd_repeats` fits. Both fit the same
  frame with the same base seed.
- *Stage 1* is frames $r = 0, \ldots, 3{,}999$. *Stage 2*, frames $4{,}000, \ldots, 23{,}999$, runs
  only when stage 1 ends with no R from `per_arm_replicates` and no other stop. The procedure
  then reruns on all 24,000 frames. The frame counts are chosen below from the simulated chance
  of ending with no R.
- *Readings.* $y_j$ is the SE ratio of single-draw cell $j$ over the first 2,000 replicates of
  the gate's `pd_known` scene (`GATE_PILOT`: the design was fixed on those 2,000, so the
  procedure reads exactly them even where the gate commits more) and the stage's $F$ fresh
  replicates together (mean SE over the SD of the estimates), at pilot size
  $P = 2{,}000 + F$. $d_j$ is the repeated cell's SE ratio minus the single-draw cell's SE ratio on
  the $F$ fresh frames, with a paired bootstrap 99% interval (frames resampled jointly, 4,000
  resamples). The replicates are committed as `tests/canonical/adaptive_iptw_repeats/
  sizing-replicates.parquet`, and the design test reads them.

**The duplicate rows.** The 20 rows are read on the same frames, and 26 pairs correlate above 0.98
(targeted with one-step; `ey0` of the arms with `ey_never` of the regimes, which is the same
estimate; `ate`, `rr` and `or`, one estimate on three scales). They form 7 distinct cells, whose
members read within 0.0024 of each other, and the largest correlation between distinct cells is
0.647. An arm-pooled rule over the 20 rows reads the 13 duplicates as agreeing arms and dilutes
the spread: `tau_from_pilot` gives 0.0184 where the 7 distinct cells give 0.0274. That is why the
20-row `replicates_from_pilot` R (29,200 at the 2,000-draw input) sat at its edge (a uniform
shift of +0.005 left it with no R) and is not the declared rule.

**Sizing rule (declared).** At the end of each stage, on the readings above:

1. *Defect trigger.* A row whose paired interval lies wholly outside $[-0.01, 0.01]$ is a defect
   suspect of the repeat rule. Under H2 the median moves an SE ratio by well under 0.01 (2.3;
   review 2 read +0.0003 for `ate` and +0.0001 for `ey1`), so the trigger stops the procedure at
   the stage where it fires (step 5): no R is declared, and the plan returns to review with the
   readings and a diagnosis of the row. At stage 1 that means stage 2 does not run on the
   trigger's account: more frames would only sharpen an interval that already excludes the
   band H2 predicts. At stage 2 it is read on all 24,000 frames, with the same consequence.
2. *Shift only where resolved.* $z_j = y_j + d_j$ where the paired 99% interval of $d_j$ excludes 0,
   and $z_j = y_j$ elsewhere.
3. *R.* `per_arm_replicates` of `tests/studies/mtp_study_tools.py` over the 7 distinct cells at
   pilot size $P$, each cell represented by its member whose $z_j$ lies farthest from 1. It is the
   module's rule for distinct settings: it predicts each cell from its own reading with SD
   $\sigma_P$, without shrinkage, and takes the smallest multiple of 400 whose product over the
   cells reaches 0.95 with every cell at 0.90. The 7 cells are positively dependent, so the
   product understates the family's pass probability and the rule errs toward more R. Beside it
   the design test records the 20-row `replicates_from_pilot(z, P)`, and the declared R is the
   larger of the two R values that exist.
4. *Duplicate check.* At the declared R, on the readings $z_j$ and pilot size $P$, the check of
   the next paragraph must reach 0.95.
5. *Stops.* No R from step 3 after stage 1 runs stage 2, unless step 1 fired. The defect
   trigger at either stage, no R after stage 2, or a check below 0.95 at any stage marks the
   family a suspect: the study is not declared, nobody picks an R by hand, and the plan returns
   to review with the readings.
6. *Diagnosis triggers.* When step 5 does not stop, the stage that ends the procedure has
   declared an R, and two readings are then diagnosed before the declaration commit (below).
   Neither is a stop, and neither changes R.

**Diagnosis of a confirmed departure (declared).** `guide/studies.md` "Sizing" requires, for the
per-arm fallback this rule uses, that a confirmed departure be diagnosed before the declaration,
and the module says the same of its screen ("An arm outside the band is diagnosed alone",
`mtp_study_tools.py`, module docstring). The plan declares the guide's reading of "confirmed":

- *Cell trigger.* A distinct cell is diagnosed when the 99% interval of the reading of any of its
  rows, $z_j \pm 2.576\,\sigma_P$ with $\sigma_P$ the module's `pilot_sigma(P)`, excludes 1.
  This is stricter than the module's screen ($\lvert z_j - 1 \rvert \le 2.576\,\sigma_P +
  0.01$, `screen_half_width`), which tests the same thing with 0.01 of slack. Both test each
  cell against 1, not the cells against each other: neither is an exchangeability test, and the
  exchangeability assumption sits only in the pooled rule (`tau_from_pilot`), which no longer
  sizes R.
- *Family trigger.* The family is diagnosed when the mean of the 20 readings $z_j$ departs from 1
  by `OFF_MEAN` (0.015) or more.
- *Why neither is a stop.* Both protected the pooled rule from a mis-sized family: an outlying
  cell drags the pooled predictive. `per_arm_replicates` predicts each cell from its own reading,
  so a departed cell is sized for its own reading and that protection is moot. What remains is
  the guide's requirement that nobody size a cell confirmed off 1 without looking at why.
- *What the diagnosis reads*, per triggered cell and from the committed sizing replicates: the
  cell's single-draw SE ratio and its 99% interval on the gate's 2,000 frames and on the $F$ fresh
  frames separately, and on all $P$; its coverage reading on the $P$ frames; the paired $d_j$
  and its interval; and, for the family trigger, whether the mean departure is shared by every
  distinct cell or carried by one. It then checks that the sizing stage's single-draw fits are
  called as the gate calls them (the same `FITS` entries, keys and base seed) and that no fresh
  frame repeats a gate frame.
- *Defect.* A defect is a cause the diagnosis names in code or design: the sizing fits or
  readings do not reproduce the gate's (fix the sizing code and rerun the stage that ran, on
  the same frames and under this same declared procedure); a departure carried by $d_j$, which beyond $\pm 0.01$ is
  already the defect trigger and within it is a defect only if the diagnosis traces it to the
  repeat rule; or a defect of the single-draw estimator. The last two return the plan to review,
  and a single-draw defect goes to the `adaptive-iptw` gate's owner, since X81 cannot size a
  repeated cell on a defective base.
- *Finite-sample (inherited) departure.* The departure sits in the single-draw reading, the fresh
  frames reproduce it within their interval, $d_j$ is unresolved or within $\pm 0.01$, and no
  defect is found. The declaration records the cell, its readings and "no defect found; cause not
  established", since no declared reading separates a finite-sample SE bias from a
  variance-estimator defect, and states that
  this is a reading about the `adaptive-iptw` gate's cell for that gate's owner. It does not
  re-gate the cell or change its verdict. The cell stays in the family and in
  `per_arm_replicates` (`guide/studies.md` "Red cells": no dropping), the declaration proceeds
  at the R of step 3, and the study's row is read under the declared red-row reading below.
- *A departure the fresh frames do not reproduce* (the gate's reading lies outside the fresh
  frames' 99% interval, or the reverse) is recorded with both readings. With no defect found it
  is treated as the finite-sample case, since the pooled $z_j$ already weights both.

No threshold, margin or verdict changes: the band, the family and per-cell targets, the R rule,
the P(no R) figures and the red-row reading are those of the shared rule and of this section.
The simulated operating characteristics below assume no diagnosis finds a defect, as they assume
H2 for the defect trigger. A diagnosis is the expected case, not an alarm: among the simulated
runs that end with an R, in the prototype's 500 runs per truth with a stage 2 of 8,000 frames,
at least one cell triggers in 370 of 491 (75%) under the moment truth, 411 of 461 (89%) under τ80
and 369 of 402 (92%) under flat, and the family trigger in 40, 19 and 11
(`rem3_sizing_design.py`, `SIMS=500`). These shares were not re-simulated at the declared stage
2 of 20,000 frames, which can only narrow the intervals of the runs that reach it. At 4,000 to
24,000 fresh frames the interval is narrow enough to confirm departures of 0.012 to 0.03 that
the band still certifies.

*At today's readings.* `ey_s` (single-draw 0.9695, targeted and one-step) already triggers at
stage 1: at $P = 6{,}000$, $\sigma_P = 0.0098$ and its interval is [0.944, 0.995]
(`review4_checks.py`; `rem3_sizing_design.py` prints the triggered rows). Its diagnosis reads
whether the 4,000 fresh frames reproduce a ratio near 0.97, whether $d_j$ for the two
`ey_s` rows is resolved (H2 predicts not), and whether the `ey_s` coverage reading on
the $P$ frames is consistent with an SE about 3% short. If they do and no defect is found, the
declaration records `ey_s` as an inherited finite-sample departure of the gate's `ey_s` cells,
for that gate's owner, and R stays at the rule's 13,200 (lowest cell pass 0.972). The repeated
`ey_s` rows are then expected to read near 0.97, which passes the band at that R. If stage 2
ran on readings like today's, the interval at $P = 26{,}000$ ($\sigma_P = 0.0047$, half-width
0.0121) would also exclude 1 for five more distinct cells: `ey1`, `ate` (with `rr` and `or`)
and `ate_s`, which read 1.018 to 1.025, `ey_d`, which reads 0.976, and `ey0` with `ey_never`,
which read 0.986 to 0.988; `ate_d` (0.988 to 0.990) would sit at the edge. Each would be
diagnosed the same way. The
family trigger does not fire at today's readings (mean 1.002).

*The check* keeps the joint bootstrap covariance of the readings (scaled by $2{,}000/P$), gives
each distinct cell its own departure with $\tau$ at its 80% upper bound under the correlated noise
(0.0300 at the gate's readings), conditions on each cell's reading, and reads the family at R.
It reads only the seven representatives of step 3, one row per distinct cell, with their joint
covariance, so it never sees the duplicate rows themselves. What it adds to `per_arm_replicates`
is the correlation between distinct cells (at most 0.647 at the gate's readings) and a
random-effects shrinkage of each reading toward the common mean: it is a second reading of the
seven-cell family's pass probability under that model, not a test of the duplicates.

**Frame counts and operating characteristics.** The procedure is simulated whole, sizing run by
sizing run. The cells' true single-draw ratios are drawn from three models fitted to the gate's
readings: *moment* (a flat common mean plus one departure per distinct cell, $\tau = 0.016$ at
its moment estimate, conditioned on the readings, the headline); *τ80* (the same at
$\tau = 0.030$, the check's bound); *flat* ($N(x, S)$, each cell about its own reading, the most
spread). The fresh readings are drawn about the truth with the gate's joint bootstrap covariance,
and the paired $d_j$ with SD 0.0015 at 400 frames (review 3) scaled to the stage. A run is
*sizeable* when every true ratio lies in [0.95, 1.05]. CPU per sizing frame is 7.26 s (the
repeated fits) plus 1.36 s (the gate's four single-draw fits, one thread,
`rows/X81/proto/rem3_timing.py`), 8.62 s.

**The declared criterion**, which the design test asserts before the declaration: P(no R) below
0.05 under the moment truth, and P(no R) below 0.05 under every truth among the sizeable runs.
The design test reads the second with Monte Carlo margin: the one-sided 95% upper bound of the
conditional rate (rate + 1.645 SE) must lie below 0.05.

*How the frame counts were chosen.* The prototype `rows/X81/proto/rem3_sizing_design.py` ran
500 sizing runs per case on its own stream:

| stages (frames) | truth | P(no R) | P(no R), sizeable | R mean (SD) | expected sizing CPU-h |
| --- | --- | --- | --- | --- | --- |
| 2,000 then 4,000 | moment | 0.028 | 0.024 | 19,529 (8,610) | 6.4 |
| 2,000 then 4,000 | τ80 / flat | 0.116 / 0.290 | 0.071 / 0.161 | 22,663 / 24,736 | 8.0 / 9.4 |
| 4,000 then 4,000 | moment | 0.030 | 0.022 | 16,289 (7,713) | 10.4 |
| 4,000 then 4,000 | τ80 / flat | 0.094 / 0.216 | 0.044 / 0.062 | 19,963 / 21,890 | 11.4 / 12.8 |
| 4,000 then 8,000 | moment | 0.018 | 0.010 | 16,165 (7,616) | 11.1 |
| 4,000 then 8,000 | τ80 / flat | 0.078 / 0.196 | 0.029 / 0.039 | 19,837 / 21,510 | 13.2 / 16.1 |

A single stage of 1,000 to 6,000 frames that kept the screen and `OFF_MEAN` as stops, tried
first with the same script, ended with no R in 0.12 to 0.65 of runs under every truth, and those
two tests caused most of those stops once $F$ exceeded 2,000: with more frames they confirm
departures that the band can still certify. So the procedure has two stages and no screen stop.
On the prototype's stream, 4,000 then 8,000 was the only pair in the table that met the
criterion (flat 0.039 among the sizeable runs), and it was chosen for that. Two stresses were
measured only there, at 4,000 then 8,000 on the prototype's stream, and the sizing module does
not implement them, so they say nothing direct about the declared 20,000: at τ80, twice the
paired SD and a true shift of +0.0003 gave 0.078 (0.029 sizeable), so the paired noise did not
matter at those frame counts; a real median shift of -0.005 in the lowest cell gave 0.130 (0.061
sizeable), which is the procedure stopping on a cell pushed toward the band's edge.

The study's sizing module reran the simulation on the study's own seeds, with 4,000 flat runs.
At 4,000 then 8,000 the flat truth read 0.075 ± 0.0047 among the sizeable runs, so that pair
fails the criterion. The same code reproduces 0.039 on the prototype's stream. The PR 3 design
review found no modelling difference between the module and `rem3_sizing_design.py`: the truth
samplers, the stage noise, the paired noise, the duplicate check, the procedure and the sizeable
flag agree. The prototype's 0.039 (about 15 events among about 386 sizeable runs, where 0.075
expects about 29, some 2.7 SD low) was most likely a lucky draw, which the plan then selected by
choosing the only pair of a table of 500-run estimates that met the criterion. That stream's gate
bootstrap covariance is also about 3% larger, which may carry a small part of the gap. The
criterion and the sizeable window stay as declared: changing either after seeing the failure
would choose the criterion from the result (Q9 asks the reviewer about the window for later
plans). Stage 2 counts of 12,000 and 16,000 frames were tried on the same truths, and no others:
the flat truth read 0.057 at 12,000, 0.046 at 16,000 (below 0.05 with no Monte Carlo margin) and
0.0345 ± 0.0033 at 20,000, the first count that passes with margin. **Stage 2 is therefore
20,000 frames**, frames 4,000 to 23,999, and the rule rereads all 24,000. The figure is not tuned
to its own seeds: the review reran the flat truth on unused seeds 9100 to 9103 (1,000 runs
each), which read 58 of 775 sizeable runs (0.075) at 8,000 frames and 28 of 775 (0.036) at
20,000.

*Operating characteristics at 4,000 then 20,000* (`OPERATING_CHARACTERISTICS` in
`tests/studies/adaptive_iptw_repeats_sizing.py`; each truth's runs come in shards of 1,000 at
`operating_seed(truth, shard)` with the counts of `OPERATING_RUNS`, and
`python -m tests.studies.adaptive_iptw_repeats_sizing --operating --jobs 4` rebuilds them in
about 25 minutes on four cores):

| truth | runs | P(no R) | P(no R), sizeable ± SE (upper 95%) | sizeable / events | P(stage 2) | R mean | R P95 | expected sizing CPU-h |
| --- | ---: | ---: | --- | --- | ---: | ---: | ---: | ---: |
| moment | 2,000 | **0.0185** | **0.0072 ± 0.0019 (0.0103)** | 1,957 / 14 | 0.091 | **15,978** | 33,200 | 13.9 |
| τ80 | 2,000 | 0.067 | 0.0133 ± 0.0027 (0.0177) | 1,805 / 24 | 0.202 | 19,585 | 36,000 | 19.3 |
| flat | 4,000 | 0.175 | 0.0345 ± 0.0033 (0.0399) | 3,071 / 106 | 0.381 | 21,975 | 37,200 | 27.8 |

The design test asserts the moment truth's P(no R) below 0.05 and each truth's upper bound below
0.05, recomputes each rate and bound from the recorded counts, and checks the first runs of a
recorded shard against the module's seed. Only the flat truth runs 4,000 times, because it is
the binding one. The unconditional no-R rate under τ80 and flat (0.067, 0.175) comes from truths
with a cell outside [0.95, 1.05] (9.8% and 23.2% of runs): the band cannot certify such a cell
at any R up to 40,000, so no R is then the correct outcome, not noise.

Under the moment truth the declared procedure gives R with mean 15,978 and 95th percentile
33,200, and stage 2 runs in 9.1% of runs. At today's readings, if the stage reproduced them
exactly, stage 1 would give R = 13,200 (family 0.953, lowest cell 0.972) with `ey_s` diagnosed,
the 20-row pooled rule would give no R, and the check would read 0.987. The coverage leg does
not bind: the gate's single-draw coverage readings are 0.940 to 0.955, and the 99% half-width of
a coverage reading is at most 0.0094, at the smallest R the rule can return (3,600), so each
interval lies inside [0.92, 0.98].

The prototype's output at today's readings (`SIMS=0`):

```
gate readings: min 0.9695 max 1.0246; groups 7; sims 0; tau moment estimate 0.0160
per_arm_replicates at the 2,000-draw input alone: R None, family at R_MAX 0.8978
the procedure at today's readings and a pilot of 6000: R 13200 (ok (diagnose ey_s__known_regimes, ey_s__one_step_known_regimes)); pooled 20-row rule R None; duplicate check at R 0.9874
```

The bias rows at b = 0 pass with probability 1.000 at R = 800, and 0.999 at b = 0.05.

**Comparator.** None. `drtmle` 1.1.2 has no repeat aggregate. zEpid at `16a0f96` implements the
aggregation formula for a different estimator (`docs/technical-reference/method-evidence/repeated-
cross-fitting.md`), so it could at most be an aggregation-level comparator, and the unit test of
4.3 already checks the formula against a longhand. A missing comparator blocks nothing. The record
declares `reference=None` and an empty equivalence artifact, and the support-row limit reads "no
comparator".

**Declared red-cell reading.** It is the reading of `guide/studies.md` "Red cells" and of the gate's
`RED_READING` (`canonical_adaptive_iptw.py:975-1000`), copied into the module's `RED_READING`
before the run:

- *calibration*: a red calibration row is a finite-sample red only when the 99% interval of its
  SE ratio contains 1, its coverage interval contains 0.95 or lies inside [0.92, 0.98], and the
  diagnosis finds no defect; it then goes to `reporting` with an owner. No declared row has a
  sizing-stage paired interval wholly outside $[-0.01, 0.01]$, because the defect trigger stops
  the procedure before any declaration. The 99% half-width of an SE ratio at R is $2.576 \times 0.0174
  \times \sqrt{2{,}000/R}$, below 0.035 for every R of 3,600 or more, and `per_arm_replicates`
  over 7 cells returns no R below that (a perfectly calibrated cell passes with 0.95 at 2,400,
  and 7 such cells with 0.70). At the planning R of 16,000 it is 0.0158, so a red row reads above
  1.054 or below 0.946 and its interval cannot contain 1. Every red calibration row of this study
  is therefore a defect suspect, and it is diagnosed as one. The design test asserts this at the
  declared R;
- *what the readings will look like*: the cells whose single-draw gate reading is 1.017 to 1.025
  (`ey1`, `ate`, `rr`, `or` and `ate_s`, in both forms) are expected to read about the same under
  the median. Such a row passes at the declared R, which admits a point reading up to 1.07 minus
  the half-width (1.054 at R = 16,000). This bullet changes no verdict;
- *bias*: a red positive bias row is a finite-sample red only when the 99% interval of its
  standardized bias contains the design-predicted b (about 0), the other rows of its scene are
  consistent with their own b, and the diagnosis finds no defect; it then goes to `reporting`
  with an owner;
- *control*: a `level_set_breaking_repeated` row that does not fail is a defect suspect in the
  instrument, never a finite-sample red;
- *expected reds*: the design test computes the expected number of red calibration rows from
  `per_arm_replicates`' per-cell probabilities at the declared R, each weighted by the rows its
  distinct cell holds, and the probability of at least one red (at today's readings and R =
  13,200 the 7 cells' expected count is 0.048, and the probability of at least one is 0.047).
  The declaration records both.

**Budget.** CPU time is measured with one thread (`OMP_NUM_THREADS=1` and its BLAS siblings,
`rows/X81/proto/review2_timing.py`): at `repeats=5` the arms fits take 1.63 s targeted and 1.44 s
one-step, and the regimes fits 2.20 s and 1.99 s. A `pd_repeats` draw therefore costs 7.26 s. The
other scenes were smoked with threads unpinned. They are scaled by the same factor, 7.26 / 6.6 =
1.10: the P arms fit costs 3.48 s, the VL1 fit 2.93 s and a `repeat_stability` pair 4.18 s.
The primary's fit is the `pd_repeats` targeted arms fit, 1.63 s. The
gate's four single-draw `pd_known` fits take 1.36 s together with one thread
(`rows/X81/proto/rem3_timing.py`), so a sizing frame costs 8.62 s. The work is:

| scene | draws | s per draw | CPU-h |
| --- | --- | --- | --- |
| sizing stage 1 | 4,000 frames | 7.26 + 1.36 | 9.6 |
| `pd_repeats` | 16,000 (planning) | 7.26 | 32.3 |
| `p_correct_repeats` | 800 | 3.48 | 0.8 |
| `vl1_repeats` | 800 | 2 × 2.93 | 1.3 |
| `repeat_stability` | 400 | 4.18 | 0.5 |
| primary | 1,000 | 1.63 | 0.5 |
| total (the rows unrounded) | | | 44.8 |
| sizing stage 2, only if stage 1 gives no R (9.1% of the simulated moment runs) | 20,000 frames | 8.62 | 47.9 |

The declared budget is 1.5 times the work, rounded up. The sizing stage is declared on its own
before it runs: **15 CPU-hours** for stage 1, and 72 more if stage 2 runs. The expected sizing
cost under the moment truth is 13.9 CPU-h. The study's budget is fixed at the declaration commit
from the R the rule returns, $1.5 \times (\text{the sizing CPU that ran} + 7.26\,\text{s}
\times R + 3.0\ \text{CPU-h})$ (`budget_cpu_hours`). The planning total, at stage 1 and
R = 16,000, is **68 CPU-hours**. At the simulated 95th percentile of R under the moment truth
(33,200) it is 120 at stage 1 alone and 192 with stage 2 ($1.5 \times (57.47 + 66.95 + 2.99)$
CPU-h), and the ceiling, both stages and R = 40,000, is 212. The design test recomputes each of
them from the module's numbers.

**Where it runs.** The study is Python only, with no R phase. The sizing stage runs first, on its
own, because it sets R: stage 1 on four cloud runners of 4 cores, 1,000 frames each (2.4 CPU-h,
about 0.6 h plus about 1 h of setup); stage 2, if it runs, on the same four runners, 5,000 frames
each (12.0 CPU-h, about 3.0 h on 4 cores plus about 1 h of setup, well inside the guide's
24-hour limit for one runner's share). The frame seed depends only on $r$, so the split changes
no reading. Cloud estimate for the declared run at the planning R: 35.3 CPU-h on four runners of
4 cores. `pd_repeats` splits into four shards of $R/4$ replicates (4,000 at the planning R, 8.1
CPU-h each), and the three small scenes and the primary (3.0 CPU-h) join the fourth shard. The
heaviest runner then takes 11.1 CPU-h, about 2.8 h, plus about 1 h of setup, so about 3.8 h. At
the ceiling R = 40,000 it takes 23.2 CPU-h, about 5.8 h, far below the guide's 24-hour limit. The seed of
replicate $r$ depends only on the scene and $r$, so the split changes no row. Local estimate: the
Study queue's wait plus the run's CPU-h at the queue thread's latest measured local rate for a
comparable Python study. The row thread writes both numbers into the brief when it writes the
brief, and picks the smaller. If they are within 20%, it goes local only when the queue can start
the job within an hour without Eric. The planning default is **cloud, four runners, for the sizing
stage and for the run**. A gate study blocks a merge, and the local slot is the scarcer resource.
Check the rate at the first checkpoint.

### 5.2 `adaptive-iptw-regime-missing-crossfit` (PR 2)

| scene | law, n | fits per draw | R | cells |
| --- | --- | --- | --- | --- |
| `rm_crossfit` | C l1 (missing outcome), n = 3,000 | regimes `d` = `1{W != 0}` and `s` = tilt (0.2, 0.8, 0.8), ten folds. (i) saturated `CellFrequency()` factor learners; (ii) the rule-aligned perturbation `CellFrequency(shift=_rule_shift, size=2.0, n=n)` of the in-sample `rm` scene (`canonical_adaptive_iptw.py:565-578`) | 800 | `bias/{ey_d,ey_s,ate_s_vs_d}__regime_missing_crossfit` (positive, fit i); `targeting_necessity/rm_cf_d__targeted` (positive) and `rm_cf_d__untargeted` (**control**), both from fit ii |
| `ma_regime_crossfit` | MA (missing treatment and outcome), n = 7,000 | regime `d`, saturated factor learners, ten folds | 800 | `bias/ey_d__regime_missing_treatment_crossfit` (positive) |

Each n matches the gate study's sibling in-sample or cross-fitted scene (`N_RM = 3,000`,
`N_MA_CF = 7,000`, `canonical_adaptive_iptw.py:108-110`). The necessity row reads the same
perturbed fit as the gate's in-sample `rm_d` necessity row, so those readings are comparable. The
bias rows read the saturated fit (i), while the gate's `ey_d__insample_regime_missing` reads the
perturbed fit, so those are not. The
size of MA comes from its own design argument, that the leave-two-out complements must hold every
class of three factors, and is not copied as an R. The degrees are `DEGREE["rm"] = 2` and
`DEGREE["ma"] = 2`.

**Controls.** `rm_cf_d__untargeted` targets the failure "the targeting does nothing on a
cross-fitted composite regime". Under the rule-aligned perturbation the untargeted Horvitz-Thompson
mean is biased. Its power comes from the declared contrast on the exact law, not from the
in-sample sibling's reading. The perturbation is `CellFrequency(shift=_rule_shift, size=2.0,
n=n)`: the fitted logit moves by $2 n^{-1/3}(2 d(W) - 1)$ with the *declared* $n$
(`adaptive_iptw_laws.py:453-488`), so a fold's learner, trained on the rows outside one or two
folds, converges to the same perturbed mechanism as the in-sample learner, and cross-fitting
changes neither the limit of the mechanism nor that of $Q_r$. The first-order untargeted
displacement of fit (ii) is therefore the exact-law displacement of the in-sample `rm` spec. The
gate's design machinery gives it (`tests/unit/test_adaptive_iptw_study_design.py`,
`necessity_table()` on `specs()["rm"]`, run here at 197a7f5c): displacement 1.110 targeted SDs,
untargeted-to-targeted SD ratio 1.235, so the untargeted arm's standardized bias is **0.899** of
its own SD, and the targeted arm's is $1.8 \times 10^{-13}$. The planning power to fail at
R = 800 is 1.000 (`sizing.control_fail_power(800, 0.899)`; also 1.000 at 400). The X81 design
test computes the same quantities with a cross-fitted spec of the population model and gates the
power at the declared floor. The targeted row must pass. A control that does not fail is a defect suspect.

*Measured (design review of PR 2, 2026-11-29).* The first-order argument is not exact. On 40 paired
draws the cross-fitted mean(U − T) is −0.0206 and the in-sample one −0.0217 on the same frames
and seeds (each ± 0.0002), the Jensen term of the held-out 1/ĝ; their ratio is 0.9475 ± 0.0038.
Scaled by the gate's committed in-sample reading (1.132 at R = 800, SE 0.028), the expected
cross-fitted displacement is **1.073 ± 0.027** (`MEASURED_DISPLACEMENT`,
`MEASURED_DISPLACEMENT_SE`), a margin of 0.07 SD over the 1.0 floor with a one-sided 95% lower
bound of 1.03: the prediction's uncertainty is the size of the study's own estimation SD. The
population model's SD ratio (1.235) and paired variance (0.473) treat ĝ as fixed and are
conservative upper bounds: the committed in-sample `rm_d` rows give 0.943 and 0.0042, the
cross-fitted probe 0.947 and 0.0037, so the declared control b of 0.899 is a lower bound
(measured about 1.13). The design test asserts the model values as the model's, checks that they
bound the measured ones, and asserts the untargeted error is negative. The sizing rule reads the
measured displacement beside the model's paired variance (a bound): the floor holds with 0.978 at
R = 800 and 0.923 at 400, so the floor needs 800 too. At the measured paired variance the point
value gives 0.997, and the predictive probability with the 0.027 SE gives 0.972. The first-order
1.110 is kept only where the design test reproduces this plan's reading.
**A red displacement stays a defect suspect, never a finite-sample red.** With no defect, a red
has predictive probability **about 0.03** (0.028; 0.003 at the point value). Near the floor the
estimate's SD is 0.025, so the 99% interval of any red ends below 1.065: it excludes the point
prediction, not its lower bound 1.03, so a diagnose-first clause ("a red whose 99% interval
reaches the prediction's lower bound") would fire. It is rejected on merit. It would excuse every
red reading in about [0.97, 1.0), which is where a defect that removes a tenth of the displacement
(one of ten folds without the perturbation) reads: it would excuse that defect's red with
probability about 0.41, some fifteen times the 0.028 false-suspect rate it saves. A defect suspect
is diagnosed anyway (paired arms on fresh seeds); one whose diagnosis finds no defect is a design
red, rerun under a fresh declaration that records the corrected prediction, never an owner row.
The strict reading costs a cheap diagnosis 3% of the time.
`test_a_red_displacement_stays_a_defect_suspect` pins the choice. R, n, the floor and the cells
are unchanged. No interval ships, so the study has no calibration cell and needs no linear-remainder cell (`guide/science.md`).

**Sizing.** Each bias row at b = 0 has a pass probability of 1.000 at R = 800. The 4 positive bias
rows and 1 necessity row together have a family probability of 1.000. R = 400 would give 0.985 per
row and 0.926 for the five rows ($0.9847^5$), and the composite-l3 history
(`docs/roadmap.md:626`) shows what a 400-draw red costs. R = 800 costs 0.4 CPU-h more and is chosen.

**Comparator.** None. `drtmle` 1.1.2 has no regime key.

**Red-cell reading.** The bias and necessity readings of 5.1, with the predicted b computed by the
design test from the exact law (b ≈ 0 for fit i).

**Budget.** Measured at the declaration (single thread, median of five draws): `rm_cf` 0.44 s,
`rm_cf_perturbed` 0.51 s, `ma_regime_cf` 0.89 s per fit; the design review reproduced them. The
work is 800 × (0.44 + 0.51 + 0.89) s plus the primary's 1,000 × 0.44 s, about 0.53 CPU-h. The
declared budget is 1.5 times that, rounded up to a tenth, **0.8 CPU-hours** (`BUDGET_CPU_HOURS`;
plan rev 5.1 declared 1.1 from smoke timings of 0.68 s and 1.57 s).

**Where it runs.** Python only. Cloud: about 0.2 h of work plus 1 h of setup. Local: the queue wait
plus about 0.2 h. Go local if the local Study queue can start it within an hour without Eric,
otherwise cloud. The setup cost dominates, so local is the planning default when the queue is idle.

### 5.3 Parts (c) and (d) have no study

The roadmap's acceptance line reads "a registered study for each request that ships"
(`roadmap.md:1547-1548`). Parts (c) and (d) add no parameter, no influence curve and no
repeated-sampling claim, and the plan reads the line accordingly. PR 4 and PR 5 do not edit the
line; Eric accepted this reading (Q1).

- **(c) is descriptive.** Each truncation point is the fit at that bound, bit for bit (4.4 item 1).
  At a bound that leaves $g_0$ unclipped, WP302 Lemma 2 covers the point under the
  conditions at that bound (2.4). At a bound that clips $g_0$, the point is the package's truncated functional,
  with no limit claim and no source, and no registered cell measures it: every registered cell
  uses `g_bounds=(0.01, 0.99)`, which does not bind on those laws. The curve's only intervals are
  those of known complete-data mechanisms at admitted pairs, which leave the declared mechanism
  unclipped (2.4). The `AI.known_*` calibration cells measured such fits only at inert bounds,
  where the bounded solver returns the unconstrained root (the branch at
  `fluctuation/mechanism.py:730-737`).
  At a pair that touches the declared mechanism the bounded branch runs (4.4 item 4), and
  touching pairs are common: a declared design probability of 0.05, 0.1 or 0.2 equals a canned
  grid value (`positivity.py:1610`). The interval there rests on the derivation of 2.4 and the
  4.4 item 4 identity, not on a measurement, as a direct fit at that `g_bounds` does today; the
  curve adds no exposure that a direct fit lacks. The support key does not read `g_bounds`, so the
  point carries the same row. This is the status of the descriptive longitudinal truncation replay
  ("adds no new parameter or influence-curve claim, so it has no registry row or coverage study",
  `docs/technical-reference/evidence.md:548-561`). PR 4 copies that page's disclaimer onto the
  `AdaptiveIPTW` curve: the tests do not establish interval coverage, a preferred bound,
  positivity clearance, or external implementation parity under active truncation, and the
  registered rows remain evidence for their fixed-bound points only.
- **(d) is a direct fit per cell.** A confounding cell is a direct fit on that cell's data (4.5
  item 2), with a known density, and with the exact flipped mechanism when the source mechanism is
  known (`simulated_confounding.py:2115-2135`). Each cell is a configuration that the registered
  `AI.known_regimes.*` and `AI.points_regime` rows cover, on the cell's law. That is the reading
  already applied to the arm-axis replay of the same estimator (X82 part I,
  `validation-methods.md:1984-1990`, unit tests only).

A study of either would re-measure registered configurations under another name, or, for (c) at a
binding bound, measure a functional the package makes no claim about.

## 6. Plots and assessment

The public plots (`cleverly.plotting.__all__`) that take a fit are `forest`, `curve`, `influence`,
`overlap`, `weights`, `balance`, `learners`, `calibration`, `repeats` and `bootstrap`, plus
`sensitivity` (a truncation curve) and `confounding` (a simulated-confounding surface). No part
adds a result class, a fitted method, an engine, a target family or an estimand. Every result is a
`TMLEResult` with `fitted_method="adaptive_iptw"`.

| part | plots | operations |
| --- | --- | --- |
| cache | unchanged: every plot reads estimates, curves and nuisances that are bit-identical | unchanged, for the same reason. `plan()` counts change (4.1 item 5) |
| (b) | `forest`, `curve`, `influence` draw, with points only and plug-in spreads labelled as diagnostics. `overlap`, `weights` and `balance` draw the composite mechanism, as for the in-sample regime. `learners` and `calibration` draw the factor models. `repeats` refuses ("this fit has one cross-fitting draw"). `bootstrap` refuses (R10 / no replicates). Each is tested through the new sweep kind (below) and `test_no_plot_crashes_on_a_capability_sweep_kind` | `refute`: supported (the point tests); test in `test_adaptive_iptw_refute.py` on the new fit. `validate`: refused, `api_redirection`, unchanged. `evalue`: refused, no interval (`inference_gap`, X36), unchanged. Omitted-variable, marginal bounds, missingness, `tipping_gamma`: refused, `api_redirection`, unchanged (no outcome regression). `truncation_curve`: supported after PR 4 (4.4 item 1 covers a composite regime). `simulated_confounding`: the regime replay after PR 5, under the shared missing-data rules (`_simulated_confounding_request.py:164-190`); 4.5 tests a cross-fitted missing-outcome regime cell or pins its shared refusal |
| (a) | `repeats` draws one point per draw and the median line. A new plot-matrix family pins this (below). `forest`, `curve`, `influence` draw the median report, with the central-draw curve labelled. The others are unchanged, because they read draw 0's nuisances, as for every repeated fit | `refute`: supported through `cleverly.validation.refute`. The refit repeats R draws, and a test runs one (`test_a_random_common_cause_refit_repeats_every_draw`). `result.diagnostics.refute()` refuses it on every `AdaptiveIPTW` fit, single-draw and repeated, a gap that predates X81 (Q8). `evalue`: supported on a known repeated fit, reading the median estimate and interval (`base.py:1603`); test in 4.3. `truncation_curve`: supported (median of per-draw retargets, 4.4 item 1). `simulated_confounding`: supported, since the surface takes "one or more cross-fitting draws"; zero-strength test in 4.5. `covariance`, `contrast`, `ratio`, simultaneous bands: refused with inherited texts (`inference_gap` / `api_redirection`, no roadmap id, because no established joint rule exists and the code is the package-wide one). `validate`, the bounds and the tilts: unchanged refusals |
| (c) | `plotting.sensitivity(curve)` draws an `AdaptiveIPTW` curve: estimated (plug-in band) and known (intervals). Test in `test_adaptive_iptw_truncation.py` | the operation itself; the capability row `truncation_curve` reads `truncation_refusal` and the refit price |
| (d) | `plotting.confounding(surface)` draws an `AdaptiveIPTW` regime surface. Test in 4.5 | the operation itself. MSM: refused, `api_redirection`, R3 text |

**`tests/unit/_capability_sweep_support.py` KINDS** (`3199-3213`):

- PR 2 adds `"iptw_regime_missing_crossfit": _kind(fit_iptw_regime_missing_crossfit, *_READ)`,
  where the fit is `fit_iptw_regime_missing` (973) with `cross_fit=True, n_folds=3`, and
  `"iptw_regime_missing_treatment_crossfit"` similarly.
- PR 3 adds `"iptw_repeats_known": _kind(fit_iptw_repeats_known, *_READ, "evalue")` (complete
  data, declared mechanism, `cross_fit=True, n_folds=3, repeats=3, simultaneous=False`) and
  `"iptw_repeats": _kind(fit_iptw_repeats, *_READ)` (estimated mechanism).
- PR 4 adds `"truncation_curve"` to the `must_run` of every `iptw*` kind, and the comment at
  3202-3204 changes ("the bound, tilt and refit rows refuse it by name; the truncation curve
  retargets").
- `test_sweep_coverage.py` must then pass, and each new kind's row snapshot is pinned.

**Plot result matrix** (`tests/unit/test_plotting_result_matrix.py`). `AdaptiveIPTW` has no family
there today. Its result class is `TMLEResult`, which `point_tmle` covers, and the sweep kinds reach
it through `test_no_plot_crashes_on_a_capability_sweep_kind` (1546-1553). PR 3 adds the family
`adaptive_iptw_repeats` (the `iptw_repeats_known` fit), with expected cells for all ten plots, and
a test modelled on `test_repeats_draws_each_longitudinal_draw` (1641-1659). The test checks that
`plotting.repeats` draws each draw's `psi` and the median line. PR 2's kind needs no family, because
it adds no plot behaviour beyond the in-sample regime fit. The exemption is the sweep-kind coverage
above.

**Support-key values added.** None new. PR 3 adds the combination `splitting=("stacked",
"repeated")` for engine `adaptive_iptw`. PR 2 adds `missing=("outcome",)` and
`("outcome", "treatment")` with regime targets under `stacked`. All are existing values.

## 7. Docs

Each PR runs `python -m tests.docs_impact --worktree --body-file <body>`, fixes every page the tool
lists, runs `python -m tests.prose`, `nox -s docs` and `ruff format` over the tree, and refreshes
`tests/prose-report.md`. The pages:

| page | PR | change |
| --- | --- | --- |
| `docs/technical-reference/adaptive-iptw.md` | 1 | line 155-158: "$K(K-1)/2$ further fits of each estimated mechanism factor, one per unordered pair of folds"; the diagonal; the 45-at-10 figure |
| same | 2 | S9 and S11 rows (132, 134): "in sample and cross-fitted, also with missing data"; the evidence table row for `test_adaptive_iptw_regimes.py` (no longer "refused"); Validation names the new study |
| same | 3 | a new subsection "Repeated splits" under Contract: the rule, the three-step argument of 2.3, the H2 statement, the band, and the refusals of joint objects; the S5 row's interval note; the result-surface table rows for `covariance`, `contrast` |
| same | 3 | the `repeats` seed convention of 2.3 (the reduced regression takes the estimator's `random_state`) in the new subsection |
| same | 4 | the targeting row (`adaptive-iptw.md:112`): Lemma 2's conclusion needs $R_{1,n}$, $R_{2,n}$, $R_{3,n}$ to be $o_P(n^{-1/2})$, which needs $\bar g^*_n \to \bar g_0$, so "the converged loop is covered" becomes "the converged loop is covered under the conditions at the fitted bound"; the base-result row's locators become Lemma 1, p. 27 and Lemma 2, p. 28, read first-hand. "Three defects of WP302" (284-290) adds the two print errors of `rows/X81/sources.md` (Lemma 1's proof sign; $\bar Q^r_n$ for $\bar Q^r_{0,n}$ in Lemma 2's $R_{1,n}$) as rows that change no formula, and becomes "Defects of WP302", with the one link to it (`adaptive-iptw.md:113`) updated. A truncation-curve paragraph: the curve is descriptive, Lemma 2 covers a point only at a bound that leaves $g_0$ unclipped, under the conditions at that bound (the norm-product form for $R_{1,n}$ and $R_{2,n}$, with the learner's rate on the clipped index as an assumption; $L_2$ consistency with cross-fitting or a Donsker class of $g_n$ and of the reduced learner on the clipped index for $R_{3,n}$, the latter an assumption at that bound; the four steps of 2.4; the remark after Theorem 1, p. 6, is the paper's only bound), the calibration cells measured inert bounds only, so at a touching pair the interval rests on that derivation, and the disclaimer of 5.3 |
| same | 4, 5 | result-surface rows 312 and 315 |
| `docs/technical-reference/scope-and-refusals.md` | 2, 3, 4, 5 | delete R17 (267), R16 (266), the `truncation_curve` row (279); fix the simulated-confounding row (282), which wrongly names X82 part F, to the R3 MSM redirect; add the band-preflight refusal. The natural-course axis needs no row: the shipped `_refuse_natural_course` covers it |
| `docs/technical-reference/natural-extension-verdicts.md` | 2, 3 | (am) and (ao) (73, 75): cross-fitted with missing data; a new verdict for "the median over repeated splits under `AdaptiveIPTW`" with base, steps, conditions and status; the conditions table rows (120-122) |
| `docs/technical-reference/method-evidence/adaptive-iptw-repeats.md`, `…/adaptive-iptw-regime-missing-crossfit.md` | 3, 2 | new generated study pages; `validation-grid.md`, `method-evidence/index.md`, `method-evidence/adaptive-iptw.md` "Support label" |
| `docs/technical-reference/evidence.md` | 2, 3, 4 | PRs 2 and 3: a row for each new study and its instruments, and what none can see (the ε-path condition). PR 4: a "Descriptive `AdaptiveIPTW` truncation curve" paragraph next to the longitudinal one (548-561), naming `test_adaptive_iptw_truncation.py` as the instrument and copying its disclaimer |
| `docs/technical-reference/validation-methods.md` | 4, 5 | the truncation section, with the `AdaptiveIPTW` paragraph of 2.4; 1984-1990 (regime replay, MSM redirect); the table row at 1974 ("binary … `ey_regime` … exact ordinary TMLE") adds `AdaptiveIPTW` |
| `docs/technical-reference/index.md` | 2, 3 | the `AdaptiveIPTW` validation entry |
| `docs/references.md` | 3, 4 | PR 3: the Chernozhukov et al. (2018) entry (247-256) records that `AdaptiveIPTW` uses the rule, and that Corollary 3.3 is printed without a proof. PR 4: the WP302 entry (2661-2672) adds the locator "the remark after Theorem 1, p. 6" (the positivity condition), corrects "Lemma 2, pp. 27-28" to "Lemma 2, p. 28", and records the two further print errors |
| `docs/user-guide/refutation.md` (395-401), `docs/user-guide/settings.md` (`repeats`, if it lists estimators) | 3, 5 | the estimators that support the operation, borrowed from the owning page |
| `docs/roadmap.md` | each | each PR deletes its part's line from the X81 table (1535-1540). PR 1 deletes the cost paragraph (1542-1545). PR 5 deletes the whole X81 section and every link to `#x81-adaptiveiptw-follow-ups`. F21 (2446-2452) adds "and the regime keys" to the `AdaptiveIPTW` sentence in PR 2 |
| `docs/development/release-notes-<next>.md` | each | one line per part |

Each PR touches `tests/docs_map.py` only if it adds a new `src/` module, and none does. The map's
scope is `src/` (`tests/unit/test_docs_map.py`, `test_every_file_in_scope_is_mapped`), and no
area lists `canonical_adaptive_iptw.py` or any other `adaptive_iptw` study module, so the new
study modules join no area. `docs_impact` routes the study through its generated page and the
evidence rows above.

## 8. Order of work and dependencies

1. **PR 1, the cache.** No study. It goes first, so that every later study runs at the lower cost
   and every later diff builds on the final `fit_fold_mechanisms`. It is result-neutral, so no
   study regenerates, and the manifests' module hashes need no declaration
   (`tests/canonical/provenance-revisions.md` only if a gated container or R-runner hash moves,
   which it does not).
2. **PR 2, part (b).** It needs PR 1 only for cost. Declare and run `adaptive-iptw-regime-missing-
   crossfit` on the PR 2 branch after the implementation review.
3. **PR 3, part (a).** Its implementation can proceed in parallel with PR 2's study. It merges after
   PR 2, because both edit `iptw.py`'s refusal block (243-258, 427-428), `_support_rows.py`
   `_adaptive_iptw_rows`, `test_adaptive_iptw_refusals.py`, `scope-and-refusals.md` and the X81
   table. Run sizing stage 1 (and stage 2, 20,000 frames, only if stage 1 gives no R and the
   defect trigger did not fire), apply the sizing rule of 5.1 with its duplicate check at the R it returns, diagnose
   each cell and the family that the diagnosis triggers of 5.1 name (`ey_s` at today's readings)
   and record the result, then the declaration commit at that R, with
   the design test's simulated no-R probability, then `adaptive-iptw-repeats`. A stop of the rule, or a
   defect the diagnosis traces to the repeat rule or the single-draw estimator, returns the plan
   to review before any study replicate runs. The frame-count check of 5.1 failed at a stage 2
   of 8,000 frames on the study's own seeds, before any sizing frame ran; stage 2 became 20,000
   frames under the unchanged criterion, and that sizing change went to a narrow review with PR
   3's design (`rows/X81/design-review-pr3.md`, no blocker; its plan items are in this
   revision). The review's code fixes are on `claude/x81-pr3`: `declare()` raises on a partial
   set of stage-2 frames, with a test; the design test pins the first runs of the flat truth's
   shard 0; `_would_build_band` now reads the same `supplies_inference` predicate as the band's construction site (the reviewer's premise did not hold: `estimated_weight_plugin` supplies inference, so the hook was already right on that fit); the sizing rows keep
   the gate's convergence columns. After those fixes, sizing stage 1 runs on four cloud runners
   (5.1 "Where it runs").
4. **PR 4, part (c).** After PR 3, so that its tests cover a repeated curve (4.4 item 1) in the PR
   that adds the curve. It touches `positivity.py`, and so does nothing else in X81.
5. **PR 5, part (d)**, the study-route fallthrough and the roadmap removal. Last, because it
   removes the row. The code is independent of PRs 2-4, so it can be built in parallel.

**Other rows.** No dependency blocks a part. X36 (projected variance) and X61, X55 keep their
refusals and their roadmap ids. X53 part (c) owns the composite mechanism from out-of-fold factor
fits (`roadmap.md:2450-2452`), and X81 (b) reuses the shipped construction unchanged. F21 stays open.
X82 part I is the arm-axis precedent for (d). If X106 (scaling) edits `_nuisance.py` near
`fit_fold_mechanisms`, PR 1 coordinates through a sync with main.

## 9. Open questions

- **Q1 (decided by Eric, 2026-11-29, decision card in this row's thread).** Parts (c) and (d)
  ship with unit tests only: (c) as a descriptive curve and (d) as direct fits of registered
  configurations. The acceptance line "a registered study for each request that ships"
  (`roadmap.md:1547-1548`) stays as written and is read as covering requests that add a
  repeated-sampling claim. Neither part gets a study.
- **Q3. The draw count in the study.** `repeats=5` matches TMLE's measured `repeats=5`
  (`_support_rows.py:776`), and an odd count makes the curve one draw's. *Recommendation:* 5. The
  support rows state "measured at R = 5", and other R values match the same row: the argument of 2.3
  holds for any fixed R, and the row is keyed on `repeated`, not on R.
- **Q4. The record under repeats.** The options are draw 0's record (the `DRTMLE` convention) or a
  tuple of every draw's record. *Recommendation:* draw 0 in `extra`, as `DRTMLE` does, and each
  draw's own on `result.repeats[r]`. A second convention would split readers.
- **Q5. The band.** Should a known repeated fit build the median-of-draws band (`median_bands`, as
  the projection does, `tmle.py:3915-3919`) rather than refuse? *Recommendation:* refuse, as
  point-treatment TMLE does. The projection's band rests on P1's own argument, and no source gives
  one for a coordinatewise-median point report. Reconsider only with a package-wide rule.
- **Q7. The MSM half of (d).** Should X81 add an MSM to `AdaptiveIPTW`, a fixed full-rank projection
  over known regimes, which is a standard step? *Recommendation:* no. R3 is an API decision (TMLE
  estimates it), the row asks for the *replay* of an MSM fit, and no such fit exists. If it is
  wanted, it is a new capability with its own study, which the coordinator would open.
- **Q8. `diagnostics.refute()` on `AdaptiveIPTW` (a gap to record).** On every `AdaptiveIPTW`
  fit, single-draw or repeated, `result.diagnostics.capability("refute")` reads "does not apply"
  and `result.diagnostics.refute()` raises `not_applicable` ("the fitted method 'adaptive_iptw'
  does not support this operation", from `_method_gated` in `assessment.py`), while
  `assessment_capabilities(result)` lists `refute` as available and `cleverly.validation.refute`
  runs it (`test_adaptive_iptw_refute.py`, and the repeated refit test of 4.3). The surface test
  passes because the facade's row and its call agree with each other. The gap predates X81 and
  part (a) does not touch it. *Recommendation:* fix it in PR 5, which already edits the
  `AdaptiveIPTW` refusal surface, by admitting `adaptive_iptw` to the facade's `refute` row, with
  a surface-test leg that fails while the two views disagree.
- **Q9. The sizeable window (for the narrow review of the sizing change).** The criterion of 5.1
  conditions on runs whose true ratios all lie in [0.95, 1.05]. That window includes truths near
  its edges, for example at 1.045 to 1.05, that the rule seldom certifies at any R, so they count
  as sizeable runs whose no-R outcome is close to correct. The criterion and the window are
  unchanged in this revision, since changing them after the flat truth failed at 8,000 frames
  would choose the criterion from the result. The question for the reviewer is whether
  [0.95, 1.05] is the right sizeable window, for this study's record and for later plans that
  copy the criterion. *Resolved (2026-11-29):* the review raised no objection to the window,
  and this study keeps [0.95, 1.05] as declared. Whether a later plan should narrow it is that
  plan's question, decided before its own runs.
