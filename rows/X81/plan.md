# X81 plan: AdaptiveIPTW follow-ups

Rev 1, 2026-11-29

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
| (c) | `diagnostics.truncation_curve` | ships. Each point is the fit at that bound | at a bound pair that moves no declared value of a known mechanism | PR 4 |
| (d) | `simulated_confounding` of a regime | ships, through the frozen-regime replay of `TMLE` | as each cell's own fit | PR 5 |
| (d) | `simulated_confounding` of an MSM | stays refused, as `api_redirection`. `AdaptiveIPTW` never fits an MSM (R3) | n/a | PR 5 |

No part needs a new limit theorem, and no source records any step as open. The ε-path condition of
S5 stays open. It was open before X81, and no part depends on it in a new way. Two new registered
studies are needed: `adaptive-iptw-repeats` for (a) and `adaptive-iptw-regime-missing-crossfit`
for (b). Parts (c) and (d) add no parameter and no repeated-sampling claim. Each truncation point and
each confounding cell is bit-identical to a direct fit of a configuration that a registered study
already covers, and a unit test proves that identity. Section 5.3 argues this reading of the row's
acceptance clause, and open question Q1 asks the reviewer to confirm it.

## 0. Sources read

| source | locator | what it gives | how it was read |
| --- | --- | --- | --- |
| van der Laan (2012), *Statistical Inference when using Data Adaptive Estimators of Nuisance Parameters*, UCB Biostatistics WP302 | Theorem 1: the conditions "Empirical process condition", "Consistency conditions" and "Negligibility of second order terms" (three displays), the definition $\bar Q^r_{0,n} \equiv E_0(Y \mid A=1, \bar g_0(W), \bar g_n(W))$, the conclusion $\hat\Psi(P_n) - \psi_0 = (P_n - P_0) IC(P_0) + o_P(n^{-1/2})$, and the printed $IC = Y I(A=1)/g_0 - \psi_0 + H^r_0 (A - \bar g_0)$. Section 2.1: "The parametric IPTW-estimator is asymptotically linear with influence curve …" and the claim that super learning makes the IPTW estimator "as good as" a correct parametric model. No discussion of truncating $g$ (Theorem 1 assumes $\bar g^*_n$ bounded away from 0) and none of repeated splitting | The bepress PDF is behind a Cloudflare challenge for `curl` (403 "Just a moment…"). The WebFetch tool returned the text of the main body without page numbers or the appendix, so pp. 26-28 (proof preamble, Lemmas 1 and 2) **were not read** in this session. The printed plus sign confirms defect 1 of the contract page. The page numbers "pp. 5-6" and "p. 7" below come from the contract page (`docs/technical-reference/adaptive-iptw.md:110-118`), which records an earlier first-hand reading. Q6 asks the local research thread to re-read Lemma 2 |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey and Robins, *Double/debiased machine learning*, arXiv:1608.00060v6 (12 Dec 2017) | Section 3.4: Definition 3.3 (the coordinatewise median $\tilde\theta^{median}_0$), equations (3.13) and (3.14) (the median of $\hat\sigma^2_s + (\hat\theta_s - \tilde\theta^{median})^2$), the recommendation to use medians, and Corollary 3.3: "If S is fixed, as N → ∞ …, $\tilde\theta^{mean}_0$ and $\tilde\theta^{median}_0$ are first-order equivalent to $\tilde\theta_0$ … Moreover, $\hat\sigma^2_{median}$ … can replace $\hat\sigma$" | First-hand, arXiv v6 PDF, `pdftotext`. The published version (*Econometrics Journal* 21(1):C1-C68, DOI 10.1111/ectj.12097) was not read in this session. `docs/references.md:247-256` records a first-hand reading of it with the locators p. C29 (Section 3.4) and p. C30 (Definition 3.3, (3.13), (3.14), Corollary 3.3), and the arXiv text matches that record. The plan cites the published locators from that record |
| Zheng and van der Laan (2011), CV-TMLE | Sections 2 and 2.1, pp. 2-6, as cited by the contract (S5) | not re-read. The plan cites it only as the contract already does, for S5, which X81 does not change | not read in this session |
| `drtmle` 1.1.2 | `R/adaptive_iptw.R`. Neither repeated splits nor regimes | not re-read. `drtmle` has no regime or repeat aggregate, so it is no comparator for (a) or (b) | not read in this session. The statement relies on the contract table D1-D9 (`adaptive-iptw.md:318-330`) |

Q6 lists the one source request: WP302 Lemma 2, pp. 27-28.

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
   the median, as for every curve (`positivity.py:1647-1665`).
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
| `truncation_curve(mechanism=False)` on an `AdaptiveIPTW` fit that reports `ey_obs` (or `par`, `paf`) alone with missing outcomes | `CapabilityError`, `invalid_declaration` | new: "an AdaptiveIPTW natural-course mean divides by P(Delta = 1 \| A, W) and reads no treatment mechanism, so a g(W) bound does not move it." with the alternative "Pass mechanism=True to sweep the bound on P(Delta = 1 \| A, W)." `truncation_axis` (`positivity.py:1234`) resolves `None` to `mechanism=True` on such a fit, as it does for TMLE's natural course. The fit still runs a treatment learner (`iptw.py:1224-1226`), so `_refuse_natural_course` (`positivity.py:1295-1314`) would not catch it |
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
correction of the printed plus. Each key kind is an indicator reduction of this result (S1, S3,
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

**Aggregate.** Draw $r$ redraws every split (outer folds, the inner Super Learner folds and the
leave-two-out slabs, which follow the outer folds) from its own seed (`tmle.py:1179-1182`). It fits
and targets the whole construction and gives $\hat\psi_r$, $\hat\sigma_r^2$. The report is
$\tilde\psi = \operatorname{median}_r \hat\psi_r$ on each estimate's inference scale (log for a
ratio) and $\tilde\sigma^2 = \operatorname{median}_r\{\hat\sigma^2_r + (\hat\psi_r -
\tilde\psi)^2\}$. This is Chernozhukov et al. (2018), Definition 3.3 and equation (3.14), p. C30
(as recorded in `docs/references.md:247-256`; read here in arXiv v6, Section 3.4).

**Why the median rule applies here (the part (a) decision).** The roadmap notes that no read source
states a repeat aggregate *for this estimator*. Two options exist: refuse, or ship the median rule
as a natural extension. The second is chosen, because every step is a standard result:

1. *Per draw.* Under H2, Theorem 1 with S4 and S5 gives, for each fixed draw $r$, $\hat\psi_r -
   \psi_0 = (P_n - P_0) IC + \rho_r$ with $\rho_r = o_P(n^{-1/2})$. The same open ε-path
   condition applies as for a single draw. The influence curve $IC$ is evaluated at $(g_0,
   Q_{r,0})$, so it **does not depend on the draw**.
2. *Median of a fixed number of draws.* The median is monotone and translation-equivariant, so
   $\lvert \operatorname{median}_r(a + \rho_r) - a \rvert \le \max_r \lvert \rho_r \rvert$ for any
   real $a$. With $R$ fixed, $\max_r \lvert \rho_r \rvert = o_P(n^{-1/2})$. So $\tilde\psi$ has
   the same expansion and the same $IC$. This is the content of Corollary 3.3 of Chernozhukov et
   al. (2018), p. C30, which the paper states under its DML assumptions. Its proof uses only the
   first-order equivalence of each draw, which step 1 supplies here. Each ratio is a smooth
   transform per draw (the delta method), and the median is taken on the log scale.
3. *Variance.* $\hat\sigma^2_r \to \sigma^2 = \operatorname{Var}(IC)$ for each $r$ (C2), and
   $(\hat\psi_r - \tilde\psi)^2 \le 4 \max_s \rho_s^2 = o_P(n^{-1})$. So $n \tilde\sigma^2 \to
   \sigma^2$, and the Wald interval at $\tilde\sigma$ has the single-draw asymptotic coverage.
   In finite samples the displacement term only adds width.

The repository already treats "the median over splits" as an established step
(`docs/technical-reference/natural-extension-verdicts.md:45`, verdict (k)). It ships the rule for
`TMLE`, `CTMLE`, `DRTMLE`, `LTMLE`, `SDR` and `IPSI`. `DRTMLE` has the same linear-remainder
structure as `AdaptiveIPTW` (a reduced regression on an estimated index) and supports `repeats=`
(`drtmle.py:733-746`). No source records the median over a fixed number of splits as open or as a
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
slabs are clipped and tilted at $b$ too (`iptw.py:1712-1740`). This is the estimator of Theorem 1
at that bound. The loop's result is the one the contract takes from Lemma 2 (`adaptive-iptw.md:113`)
for any $g^*_n$ that solves the score. The bounded solver solves the score at the truncated
mechanism, so Lemma 2 covers each point. That is the step the roadmap names. Lemma 2 itself was
not re-read here (Q6).

**What the curve shows differs from TMLE's.** The TMLE docstring says that truncation "cannot move
the estimand: the plug-in is an average of targeted predictions and contains no mechanism at all"
(`positivity.py:1535-1538`). That is false for a Horvitz-Thompson mean, which divides by the
truncated targeted mechanism. A bound that binds on $g_0$ on a set of positive mass moves the
estimator's limit to $E[I T / g^*_b]$. The drift is then first-order truncation bias as well as
remainder. PR 4 adds a paragraph that says so for `AdaptiveIPTW`.

**Intervals.** The curve rows take each point's own status. A known complete-data mechanism keeps
`influence_curve`. The grid admits only pairs that move no declared value (`positivity.py:
1573-1611`), so at every admitted pair $g_0$ is unclipped. The point is then the H2 estimator, and
its interval has the single-fit justification. (If $g_0$ touches the bound exactly, the bounded
solver still solves the score.) Every other fit reports the plug-in columns
(`spread_columns`), as a selector-path C-TMLE curve does. **No new interval claim is made**, so
there is no study (section 5.3).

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
- `src/cleverly/estimators/iptw.py:1273-1361` (`_plan_extras`). Count `K(K-1)/2` fits per
  estimated mechanism, one `counter.cross` per $k$ with `only` set to the later folds, or the
  counter's equivalent. Change the item texts "per outer fold" to "per pair of outer folds".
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
- `src/cleverly/_support.py:1197-1200` adds `repeated` to the key. Add the rows
  `AI.known_arms.targeted.repeated`, `AI.known_arms.one_step.repeated`,
  `AI.known_regimes.targeted.repeated`, `AI.known_regimes.one_step.repeated` and
  `AI.points.cross_fit.repeated`, all with `splitting=("stacked", "repeated")` and the slug
  `adaptive-iptw-repeats`. Their limits are those of the single-draw rows, plus "the coverage of the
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
- `positivity.py:1369-1375` (`_TRUNCATION_RULES`). Add `("iptw_natural_course",
  _refuse_iptw_natural_course_g_axis)` with the text of section 1. Make `truncation_axis` (1234)
  resolve `None` to `True` on an `AdaptiveIPTW` result whose keys are only the natural-course key.
- `positivity.py:1535-1538`. Add the `AdaptiveIPTW` paragraph of 2.4 to the docstring.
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

1. **`repeats=1` is bit-identical** to a record captured at the PR's base commit (estimates,
   curves, record and plan counts) for the nine fits of `test_adaptive_iptw_surface.py`.
2. **Each draw is a single fit.** For R = 3, draw $r$ equals bit for bit a `repeats=1` fit at that
   draw's seed (`result.repeats[r].seed`): known arms, known regimes, estimated arms, composite.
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
9. **Support.** The key's splitting is `("stacked", "repeated")`. A known-arms fit matches
   `AI.known_arms.targeted.repeated` and is `supported`. A weighted repeated fit is `experimental`.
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
   intervals.
5. **Columns.** `truncated_factor` names the composite factors that a mechanism-axis bound
   clips. An estimated fit carries `plugin_std_err` and no `ci_lower`.
6. **Natural course.** `mechanism=False` raises the new `invalid_declaration` text, and `None`
   resolves to the mechanism axis.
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
`rows/X81/proto/sizing.py`, a
normal approximation. The SE-ratio rule needs the 99% interval inside [0.93, 1.07]. The bias rule
needs the 99% interval of the standardized bias inside ±0.25. A control fails when its interval
lies wholly outside the margin.

Timings come from smoke fits on this 4-vCPU machine at 197a7f5c, with the refusals bypassed in
scratch: `smoke.py` and `smoke2.py`-`smoke4.py` in `rows/X81/proto/`. Each budget below
is 1.5 times the smoke estimate.

### 5.1 `adaptive-iptw-repeats` (PR 3)

| scene | law, n | fits per draw | R | cells |
| --- | --- | --- | --- | --- |
| `pd_repeats` | PD with the declared known mechanism, n = 2,000 | four fits at `repeats=5`: arms targeted, arms one-step, regimes targeted, regimes one-step | 3,600 | `interval_calibration/{ey0,ey1,ate,rr,or}__known_arms_repeated__correctly_specified`, the same for `one_step_known_arms_repeated`, and `{ey_never,ey_d,ey_s,ate_d,ate_s}` for `known_regimes_repeated` and `one_step_known_regimes_repeated`. That is 20 positive calibration cells |
| `p_correct_repeats` | P, n = 3,000, correct logistic $g$ estimated | arms at `repeats=5` | 800 | `bias/{ey0,ey1,ate}__correct_repeated`, positive (point only) |
| `vl1_repeats` | VL1 (non-H1), n = 2,000 | `ey1` at `repeats=5`, under `ValidityLogistic("lsb")` and `ValidityLogistic("glm")` | 800 | `bias/ey1__level_set_breaking_repeated` (**control**: must fail); `spread/parametric_q_ne_qr_repeated` (diagnostic) |
| `repeat_stability` | PD known, one fixed draw at seed 0, n = 2,000 | `repeats=1` and `repeats=5` across 400 fold seeds | 400 seeds | `repeat_stability/{ate,ey1}`: the across-seed SD of the 5-draw report over the 1-draw report (diagnostic) |
| pilot | `pd_repeats` | as above | 400 draws, separate seeds | sizing input only, not published |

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

**Sizing.** The planning pass probability of one calibration cell at SE ratio 1 is 0.9974 at
R = 3,200 and 0.9992 at R = 3,600. The family of 20 cells, treated as independent (a lower bound,
because the cells share draws), is 0.949 at 3,200 and **0.984 at 3,600**. The plan therefore
declares R = 3,600, the smallest multiple of 400 with a family-wise pass probability of at least
0.95 (`guide/studies.md`, "Sizing"). The gate study's single-draw known cells read SE ratios up to
1.024. At 1.024 one cell's pass probability at R = 3,600 is about 0.86. So the arm-pooled predictive
rule must run on the 400-draw pilot before the declaration commit, and the design test reads the
pilot. If a pilot arm's pass probability is below 0.90, extend that arm's pilot, and diagnose a
confirmed departure before the declaration, as the guide says. The bias rows at b = 0 pass with
probability 1.000 at R = 800, and 0.999 at b = 0.05. Coverage at R = 3,600 has a 99% half-width of
0.009, well inside [0.92, 0.98].

**Comparator.** None. `drtmle` 1.1.2 has no repeat aggregate. zEpid at `16a0f96` implements the
aggregation formula for a different estimator (`docs/technical-reference/method-evidence/repeated-
cross-fitting.md`), so it could at most be an aggregation-level comparator, and the unit test of
4.3 already checks the formula against a longhand. A missing comparator blocks nothing. The record
declares `reference=None` and an empty equivalence artifact, and the support-row limit reads "no
comparator".

**Declared red-cell reading** (copied into the module's `RED_READING` before the run, as
`canonical_adaptive_iptw.py:979-1000` does):

- *calibration*: a red row is a finite-sample red only when the 99% interval of its SE ratio
  contains 1, its coverage interval contains 0.95 or lies inside [0.92, 0.98], the same cell's
  single-draw reading in the gate study is consistent, and the diagnosis finds no defect. It then
  goes to `reporting` with an owner;
- *bias*: a red positive row is finite-sample only when its interval contains the predicted b ≈ 0;
- *control*: a `level_set_breaking_repeated` row that does not fail is a defect suspect;
- *expected reds*: the design test computes the expected number of red rows from the pass
  probabilities (about 0.05 at the declared R), and the declaration records it.

**Budget.** Smoke fits at `repeats=5`: arms 1.45 s and regimes 1.87 s. The one-step fits are
assumed equal, so a `pd_repeats` draw costs 6.6 s. The P arms fit costs 3.16 s and the VL1 fit 2.66
s. The work is 3,600 × 6.6 s (6.6 h) + 400 × 6.6 s (0.7 h, pilot) + 800 × 3.16 s (0.7 h) + 800 × 2 ×
2.66 s (1.2 h) + 400 × (0.6 + 3.2) s (0.4 h), about 9.6 CPU-hours. The declared budget is
**15 CPU-hours**.

**Where it runs.** The study is Python only, with no R phase. Cloud estimate: 9.6 CPU-h over 4
cores is about 2.4 h, plus about 1 h of setup, so about 3.5 h with one runner, or about 2.2 h split
by scene across two runners. Local estimate: the Study queue's wait plus 9.6 CPU-h at the queue
thread's latest measured local rate for a comparable Python study. The row thread writes both
numbers into the brief when it writes the brief, and picks the smaller. If they are within 20%, it
goes local only when the queue can start the job within an hour without Eric. The planning default
is **cloud, two runners split by scene** (`pd_repeats` on one, the other scenes on the second). A
gate study blocks a merge, and the local slot is the scarcer resource. Check the rate at the first
checkpoint.

### 5.2 `adaptive-iptw-regime-missing-crossfit` (PR 2)

| scene | law, n | fits per draw | R | cells |
| --- | --- | --- | --- | --- |
| `rm_crossfit` | C l1 (missing outcome), n = 3,000 | regimes `d` = `1{W != 0}` and `s` = tilt (0.2, 0.8, 0.8), ten folds. (i) saturated `CellFrequency()` factor learners; (ii) the rule-aligned perturbation `CellFrequency(shift=_rule_shift, size=2.0, n=n)` of the in-sample `rm` scene (`canonical_adaptive_iptw.py:565-578`) | 800 | `bias/{ey_d,ey_s,ate_s_vs_d}__regime_missing_crossfit` (positive, fit i); `targeting_necessity/rm_cf_d__targeted` (positive) and `rm_cf_d__untargeted` (**control**), both from fit ii |
| `ma_regime_crossfit` | MA (missing treatment and outcome), n = 7,000 | regime `d`, saturated factor learners, ten folds | 800 | `bias/ey_d__regime_missing_treatment_crossfit` (positive) |

Each n matches the gate study's sibling in-sample or cross-fitted scene (`N_RM = 3,000`,
`N_MA_CF = 7,000`, `canonical_adaptive_iptw.py:108-110`), so that the readings are comparable. The
size of MA comes from its own design argument, that the leave-two-out complements must hold every
class of three factors, and is not copied as an R. The degrees are `DEGREE["rm"] = 2` and
`DEGREE["ma"] = 2`.

**Controls.** `rm_cf_d__untargeted` targets the failure "the targeting does nothing on a
cross-fitted composite regime". Under the rule-aligned perturbation the untargeted Horvitz-Thompson
mean is biased. The gate study's in-sample reading is -1.24 SD (`rm_d__untargeted`), so the
planning power to fail at R = 800 is 1.000. The targeted row must pass, and its in-sample reading
is -0.04 SD. A control that does not fail is a defect suspect. No interval ships, so the study has
no calibration cell and needs no linear-remainder cell (`guide/science.md`).

**Sizing.** Each bias row at b = 0 has a pass probability of 1.000 at R = 800. The 4 positive bias
rows and 1 necessity row together have a family probability of 1.000. R = 400 would give 0.985 per
row and 0.94 for the family, and the composite-l3 history
(`docs/roadmap.md:626`) shows what a 400-draw red costs. R = 800 costs 0.4 CPU-h more and is chosen.

**Comparator.** None. `drtmle` 1.1.2 has no regime key.

**Red-cell reading.** The bias and necessity readings of 5.1, with the predicted b computed by the
design test from the exact law (b ≈ 0 for fit i).

**Budget.** The smoke `rm` cross-fit costs 0.68 s per fit, two fits per draw. The `ma` cross-fit
at n = 7,000 costs 1.57 s. The work is 800 × (1.36 + 1.57) s, about 0.65 CPU-h, and the declared
budget is **1 CPU-hour**.

**Where it runs.** Python only. Cloud: about 0.2 h of work plus 1 h of setup. Local: the queue wait
plus about 0.2 h. Go local if the local Study queue can start it within an hour without Eric,
otherwise cloud. The setup cost dominates, so local is the planning default when the queue is idle.

### 5.3 Parts (c) and (d) have no study

The roadmap's acceptance line reads "a registered study for each request that ships"
(`roadmap.md:1547-1548`). Parts (c) and (d) add no parameter, no influence curve and no
repeated-sampling claim.

- A truncation point is the fit at that bound, bit for bit (4.4 item 1). A known-mechanism point at
  an admitted pair is an H2 fit that the registered `AI.known_*` calibration cells cover. The
  support key does not read `g_bounds`, so the point carries the same row. Any other point is a
  point-only fit that the `AI.points_*` rows cover.
- A confounding cell is a direct fit on that cell's data (4.5 item 2), with a known density, and
  with the exact flipped mechanism when the source mechanism is known.

This is the reading the repository already applies to the descriptive longitudinal truncation
replay ("adds no new parameter or influence-curve claim, so it has no registry row or coverage
study", `docs/technical-reference/evidence.md:548-561`) and to the arm-axis replay of the same
estimator (X82 part I, `validation-methods.md:1984-1990`, unit tests only). A study here would
re-measure registered configurations under another name. Q1 asks the reviewer to confirm the
reading.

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
| (a) | `repeats` draws one point per draw and the median line. A new plot-matrix family pins this (below). `forest`, `curve`, `influence` draw the median report, with the central-draw curve labelled. The others are unchanged, because they read draw 0's nuisances, as for every repeated fit | `refute`: supported. The refit repeats R draws, and a test runs one. `evalue`: supported on a known repeated fit, reading the median estimate and interval (`base.py:1603`); test in 4.3. `truncation_curve`: supported (median of per-draw retargets, 4.4 item 1). `simulated_confounding`: supported, since the surface takes "one or more cross-fitting draws"; zero-strength test in 4.5. `covariance`, `contrast`, `ratio`, simultaneous bands: refused with inherited texts (`inference_gap` / `api_redirection`, no roadmap id, because no established joint rule exists and the code is the package-wide one). `validate`, the bounds and the tilts: unchanged refusals |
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
| same | 4, 5 | result-surface rows 312 and 315 |
| `docs/technical-reference/scope-and-refusals.md` | 2, 3, 4, 5 | delete R17 (267), R16 (266), the `truncation_curve` row (279); fix the simulated-confounding row (282), which wrongly names X82 part F, to the R3 MSM redirect; add the band-preflight and natural-course-axis refusals |
| `docs/technical-reference/natural-extension-verdicts.md` | 2, 3 | (am) and (ao) (73, 75): cross-fitted with missing data; a new verdict for "the median over repeated splits under `AdaptiveIPTW`" with base, steps, conditions and status; the conditions table rows (120-122) |
| `docs/technical-reference/method-evidence/adaptive-iptw-repeats.md`, `…/adaptive-iptw-regime-missing-crossfit.md` | 3, 2 | new generated study pages; `validation-grid.md`, `method-evidence/index.md`, `method-evidence/adaptive-iptw.md` "Support label" |
| `docs/technical-reference/evidence.md` | 2, 3 | a row for each new study and its instruments, and what none can see (the ε-path condition) |
| `docs/technical-reference/validation-methods.md` | 4, 5 | the truncation section, with the `AdaptiveIPTW` paragraph of 2.4; 1984-1990 (regime replay, MSM redirect); the table row at 1974 ("binary … `ey_regime` … exact ordinary TMLE") adds `AdaptiveIPTW` |
| `docs/technical-reference/index.md` | 2, 3 | the `AdaptiveIPTW` validation entry |
| `docs/references.md` | 3 | the Chernozhukov et al. (2018) entry (247-256) records that `AdaptiveIPTW` uses the rule |
| `docs/user-guide/refutation.md` (395-401), `docs/user-guide/settings.md` (`repeats`, if it lists estimators) | 3, 5 | the estimators that support the operation, borrowed from the owning page |
| `docs/roadmap.md` | each | each PR deletes its part's line from the X81 table (1535-1540). PR 1 deletes the cost paragraph (1542-1545). PR 5 deletes the whole X81 section and every link to `#x81-adaptiveiptw-follow-ups`. F21 (2446-2452) adds "and the regime keys" to the `AdaptiveIPTW` sentence in PR 2 |
| `docs/development/release-notes-<next>.md` | each | one line per part |

Each PR touches `tests/docs_map.py` only if it adds a new `src/` module, and none does. The new
study modules join the evidence area that already lists `canonical_adaptive_iptw.py`.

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
   table. Run the pilot, then the declaration, then `adaptive-iptw-repeats`.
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

- **Q1. Do (c) and (d) need a registered study?** The plan says no (5.3): each point and cell is
  bit-identical to a fit that a registered row covers, and no new claim is made, as for the
  longitudinal truncation replay and X82 part I. *Recommendation:* accept this, and reword the row's
  acceptance line in PR 4's roadmap edit to "a registered study for each request that adds a
  repeated-sampling claim".
- **Q2. R for `adaptive-iptw-repeats`.** 3,600 is the independence lower bound for 20 cells. If the
  400-draw pilot shows SE ratios near the gate study's 1.02, the predictive rule may ask for more.
  *Recommendation:* follow the predictive rule on the pilot. Do not cut cells to save draws, since
  each cell is a support row's evidence.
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
- **Q6. Source request (local research thread).** Re-read WP302 Lemma 2, pp. 27-28, and the proof
  preamble, p. 26, first-hand. The bepress PDF is behind a Cloudflare challenge from the cloud.
  Confirm that Lemma 2 holds for any $g^*_n$ that solves $P_n D_{H_n}(g^*_n) = 0$, including a
  $g^*_n$ that is clipped at a bound (the contract's reading, `adaptive-iptw.md:113`). Part (c)
  cites that reading. *Recommendation:* proceed on the contract's recorded reading. The bounded
  solver solves the score at the clipped mechanism (`fluctuation/mechanism.py:655-672`), so the
  lemma's hypothesis is met by construction. Record the re-read in `docs/references.md` when it
  arrives.
- **Q7. The MSM half of (d).** Should X81 add an MSM to `AdaptiveIPTW`, a fixed full-rank projection
  over known regimes, which is a standard step? *Recommendation:* no. R3 is an API decision (TMLE
  estimates it), the row asks for the *replay* of an MSM fit, and no such fit exists. If it is
  wanted, it is a new capability with its own study, which the coordinator would open.
