# X46 plan: repeated cross-fitting for longitudinal fits

Rev 2.2, 2026-10-15 (section 5 sizes, budget, red-cell reading and run procedure; section 9 "Rev 2.1 to rev 2.2"). Rev 2.1, 2026-10-14. Cloud session hmaaex. Code read at `cleverly-tmle` `300df99` (main after X38
#297 and RM43 #298). Every `file:line` anchor below is at that commit; rev 2 anchors at `bb7a0ce`
were mapped through the diff and the moved symbols re-read (`_x46/rem21/reanchor.py`,
`reanchor.log`). Rev 1 is kept as `_x46/X46-plan-rev1.md` and rev 2 as `_x46/X46-plan-rev2.md` for
diffing. Rev 2 remediated the Opus high review `X46-plan-review.md` (1 blocker, 4 major, 13 minor,
2 nits). Rev 2.1 remediates the second Opus high review `X46-plan-review-rev2.md` (0 blocker,
1 major, 8 minor, 8 nits) under the parent session's decisions. Section 9 is the remediation log,
one row per finding. Plans repo scratch: `_x46/` (rev 1 probes), `_x46/review/` and
`_x46/review2/` (review probes), `_x46/rem/` (rev 2 pilots and the sizing rule), `_x46/rem21/`
(rev 2.1 computations).

The roadmap row (`docs/roadmap.md:755-769`, milestone row `docs/roadmap.md:221`) asks for this:
point-treatment fits already repeat the fold draw and report the median over draws with the
split-adjusted median variance of Chernozhukov et al. (2018), Definition 3.3 and equation (3.14).
Longitudinal fits take `n_folds` only. X46 extends trajectory-level split provenance to repeated
fold draws for `LTMLE`, `SDR` and `IPSI` and applies the same fixed-repeat rule. The contract keeps
the joint covariance of paired policy contrasts within each draw. Acceptance: (i) a witness that
each draw reproduces a single-draw fit, (ii) a mutation control that reuses one draw, (iii) a
registered study of the median and its variance.

Decisions already made and not reopened here: the aggregation is the median with the eq. (3.14)
variance; comparator parity counts as acceptance evidence when labelled; a missing comparator never
blocks the row; no backward compatibility; plans never enter `cleverly-tmle`; the best theoretical
option wins over study cost. Parent decisions for rev 2 (2026-10-14): X46 stays longitudinal-only
(Q2); `IPSI` is in scope once law I is re-sized (Q3); the longitudinal even-`R` rule is the shipped
point-treatment rule (M4); transformed contrasts combine on the inference scale per draw (M1);
`CausalStudy._narrow_bands` takes the repeat-aware band rule (B1). A later coordinator message
(2026-10-14) supplied a first-hand read of the published pages C29-C30 and superseded the
`covariance()` refusal: `covariance()` now ships under the paper's matrix rule (2.5, 2.8).

---

## 0. Sources read

| source | locator | what it gives | read? |
| --- | --- | --- | --- |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey and Robins (2018), *Econometrics Journal* 21(1):C1-C68, DOI 10.1111/ectj.12097 | Section 3.4 (heading at the foot of p. C29); Definition 3.3, eqs. (3.13)-(3.14), the sentence "We recommend using medians", and Corollary 3.3, all on p. C30. Cite **pp. C29-C30**; p. C31 is Section 4.1 | Definition 3.3: `theta~median = median{theta~_0^s}`, "where the median operation is applied coordinate-wise". Eq. (3.14): `sigma^2,median = median{ sigma_s^2 + (theta_s - theta~median)(theta_s - theta~median)' }`, "where the median picks out the matrix with median operator norm, which preserve non-negative definiteness". Corollary 3.3: for fixed S, `theta~median` is first-order equivalent to `theta~_0`, and `sigma^2,median` can replace `sigma` in the theorems. Only fixed S is covered | **read first-hand from the published OUP PDF by the local session**, relayed by the coordinator on 2026-10-14; arXiv v6 Section 3.4 is identical. Rev 1's "Section 3.4, eq. (3.14), Corollary 3.3" locators hold; the page range is new. No docs gate on the source remains |
| arXiv:1608.00060v7 (same paper, preprint), HTML table of contents | Section 3.4 title | the title "Finite-Sample Adjustments to Incorporate Uncertainty Induced by Sample Splitting". This confirms the section number of the repeated-split rule, not its text | read by the reviewer (M4); preprint |
| arXiv:1608.00060v7 PDF | Definitions 3.1 (DML1) and 3.2 (DML2), pp. 23-24; Theorems 3.1 and 3.2, pp. 26-27 (corrected from rev 1's "p. 25", review n2) | the per-split linear expansion `sqrt(N)(theta_s - theta_0) = N^{-1/2} sum psi(W_i; theta_0, eta_0) + o_P(1)`, whose leading term does not depend on the split | read through p. 27 (WebFetch). Preprint, so it supports the argument in 2.3 and is never cited for a published locator |
| Bach, Chernozhukov, Kurz and Spindler, "DoubleML: An Object-Oriented Implementation of Double Machine Learning in R", arXiv:2103.09603 | Section 5.1, Remark 3 | cites Chernozhukov et al. (2018), **pp. 30-31**, for the aggregation of repeated sample splits. The published rule sits on pp. C29-C30, so the citation overlaps it by one page | read by the reviewer (M4) |
| Chernozhukov, Chetverikov, Demirer, Duflo, Hansen and Newey (2017), *American Economic Review* Papers and Proceedings, the MIT working-paper PDF "2017.01 Double DeBiased.pdf" | Section III | the median rule for a **scalar** parameter in **standard-error form**: `sigma_Median = median_i sqrt(sigma_i^2 + (theta_i - theta_Median)^2)`. No vector or matrix median | read by the reviewer (M4). Same authors, not the 2018 paper |
| arXiv:1608.00060v4 | Section 4.1, eq. (4.2) | the same scalar standard-error form as the AER P&P text | read by the reviewer (M4); preprint |
| DoubleML for Python, `doubleml/double_ml_framework.py` on `main` (GitHub, read 2026-10-14) | `DoubleMLFramework.__init__` (`_aggregate_coefs_and_ses`), `pvals`, `confint(joint=True)` | an independent implementation that aggregates repeated splits per repetition and takes coordinatewise medians of joint intervals. The body of `_aggregate_coefs_and_ses` was not shown, so I do not cite its variance rule | read through a WebFetch summary; not pinned. Design context in 2.5 only, never acceptance evidence |
| zEpid at `16a0f96`, `zepid/causal/doublyrobust/crossfit.py:1602-1641` | the median point and variance for repeated cross-fit TMLE | the aggregation-level corroboration the point-treatment row already cites | **not re-read here**; cited by `docs/technical-reference/method-evidence/repeated-cross-fitting.md` |
| Repository code at `300df99` | every anchor in section 3 | the shipped behaviour this plan extends | read |

**What the published rule is, and how the shipped code relates to it.** For a scalar parameter
the matrix in (3.14) is the 1x1 value `sigma_s^2 + (theta_s - theta_med)^2`, and its operator norm
is the value itself, so (3.14) is the median of the adjusted **variances**. That is exactly what
`median_estimates` computes per name (`src/cleverly/inference/influence.py:1219-1226`). The
standard-error form of the AER P&P text and arXiv v4 eq. (4.2) is an older variant; the published
rule is the variance form. So the shipped per-name rule is the scalar case of (3.14) applied to
each reported coordinate, and the point is Definition 3.3 exactly (coordinatewise median).

**The even-`R` convention.** The paper's wording ("the median", "the matrix with median operator
norm") names one element and does not say what an even count of splits does. The shipped code uses
`np.median`, which averages the two central values (points and adjusted variances). For a matrix,
X46 uses the same convention: the mean of the two candidate matrices with the central operator
norms (2.8). A mean of two nonnegative-definite matrices is nonnegative definite, so the paper's
reason for the operator-norm median holds, and for one name the convention is the shipped scalar
rule exactly. This is an implementation convention beyond the paper's text, and `cv-tmle.md`
states it as one. The point-treatment engine accepts every `repeats >= 1` (`crossfit.py:289-290`
refuses only `repeats < 1`), and X46 refuses no `R` either, so the two families keep one contract.
The study uses `R = 3` (odd), where the paper names one element and no convention enters a gated
cell. The unit witnesses at `R = 4` (4.2) pin the convention exactly.

No other source is cited. The argument in section 2 uses only the per-draw expansion of the
already-shipped single-draw estimators plus standard steps (finite maximum, Slutsky, continuous
mapping, the delta method), which the roadmap's Eligibility table admits without a further source
(`docs/roadmap.md:337-469`, section "Eligibility").

---

## 1. Scope

### 1.1 What ships

`repeats=R` (integer, default 1) on the shared constructor `_SequentialEstimator.__init__`
(`src/cleverly/longitudinal/estimator.py:2993-3049`), so `LTMLE`, `SDR` and `IPSI` all take it, and
through `CrossFitting(repeats=R)` on the `CausalStudy` route (remove the row
`("cross_fitting", "repeats", "repeats")` from `_LONGITUDINAL_POINT_ONLY`,
`src/cleverly/methods.py:540-560`). A fit with `R > 1`:

| part | rule |
| --- | --- |
| draws | `R` independent complete fold draws, seeds from `CrossFitPlan(...).seeds()` (`src/cleverly/learners/crossfit.py:1425-1455`): `SeedSequence(random_state)` spawning for `R > 1`. Under `random_state=None` each `None` seed becomes a fresh seed (`_fresh_seed`, `crossfit.py:1332-1343`) before the draw, as `TMLE._repeat_draws` does (`src/cleverly/estimators/tmle.py:2981-2993`). Each draw is `random_partition(n, n_folds, cluster=..., seed=seed_r)` (`crossfit.py:1205`), grouped under `id=`. The concrete seed of draw `r` also reaches every learner (`resolve_learner(..., random_state=seed_r)`, so a Super Learner's inner folds redraw) and the pseudo learner, as `TMLE._resolve_learner` does (`tmle.py:3058-3078`), and `LongitudinalRepeat.seed` records it |
| seeds at `R = 1` | unchanged, for bit identity: the fold seed is `random_state` or, under `None`, a fresh seed (`estimator.py:3882-3901`), and the learners and the band receive `self.random_state` (`estimator.py:3151`, `3355-3383`, `3787`). The point-treatment engine sends the fresh fold seed to its learners at `R = 1` (`tmle.py:2981-2993`); the longitudinal engine keeps sending `None`. Section 6 states this difference (review m11) |
| multiplier seed | one seed for the whole fit. It is `random_state` when that is an integer. Under `random_state=None` and `R > 1` the fit draws one fresh seed before the first draw and records it as `LongitudinalConfig.multiplier_seed`. Every draw's critical value `c_r` and the `CausalStudy` re-band (B1) use that one seed (review m11) |
| preflight | every draw is realized and passes `check_integrity`, `preflight_mechanism_support` and `preflight_terminal_outcomes` (today `estimator.py:3338-3372`) before the first learner of any draw, as `TMLE._repeat_draws` does (`tmle.py:2964-3011`) |
| per draw | the whole single-draw construction: mechanism (`fit_mechanism`, `estimator.py:3386`), SDR/IPSI training-fold mechanisms (`estimator.py:3408`), the recursion (`_run_recursion`, `estimator.py:3425`), and that draw's estimates from `_estimates`/`_msm_estimates` (`estimator.py:2761-2850`, `2917-2978`). Every in-fit contrast `ate_regimen[a vs ref]` is composed **inside the draw** from that draw's two fits, with curve `IC_a - IC_ref` (`estimator.py:2827-2848`). This is how the joint covariance of the paired contrast is kept: the draw's contrast variance carries `-2 cov(IC_a, IC_ref)` of the same draw |
| point | coordinatewise median of the per-draw points on each estimate's **inference scale**, per reported name (levels, contrasts, horizons, causes, MSM coefficients), via `median_estimates` (`src/cleverly/inference/influence.py:1136-1247`). Ratios already use the log scale. X46 extends the same function to an estimate that carries a `transform` (1.1 row "derived functionals"; M1) |
| variance | `median_r { sigma_r^2 + (t_r - t_med)^2 }` on the inference scale `t`, the same function, with `np.median` for every `R` (section 0, even `R`) |
| status | each parameter takes the **precedent** of its draws' statuses (`precedent_status`, `src/cleverly/_inference_status.py:385`) before the median. The same precedence runs on every per-draw route: `median_derived` (the `contrast()`, `ratio()`, `rmst()`, `rmtl()` and `incidence_total()` route), `median_covariance` and `median_bands` re-stamp each per-draw result with the precedent status over the draws before they combine it (review2 m1). Reason in 2.6 |
| derived functionals | `contrast()`, `ratio()`, `rmst()`, `rmtl()` and `incidence_total()` (`estimator.py:1210`, `1285`, `1483`, `1587`, `1782`) are computed **per draw** from that draw's estimates, then combined by the same median rule. Median of the contrast per draw, never the contrast of medians. A `contrast(..., transform=T)` combines `T(psi_r)` (each draw's `inference_value`, `influence.py:818-826`) by the median and (3.14) on the `T` scale, keeps `transform=T` on the result, and reports `psi = T.inverse(t_med)`; the interval is the inverse-mapped Wald interval, as for one draw (`influence.py:673-679`). `ratio()` applies `refuse_sdr_scale` (`estimator.py:230-262`) to **each draw's** level, not to the median (M1) |
| covariance | `covariance(names)` returns the (3.14) matrix rule over the selected names: each draw's candidate `Sigma_r[names] + d_r d_r'` (draw `r`'s `estimate_covariance` on the inference scales, `d_r` its displacement from the coordinatewise median), and the candidate with the median operator norm; at even `R` the mean of the two candidates with the central operator norms (2.8). Under repeats the matrix is (3.14) for the **selected** vector, so its entries, the diagonal included, depend on which names are selected (review2 m2). A one-name call routes through the same scalar helper as the reported variance, so `covariance([name])[0, 0] == result[name].variance` bit for bit (review2 m3). The refusal of rev 1 is withdrawn (coordinator, 2026-10-14) |
| bands | a simultaneous band over the reported parameters (the shipped default `simultaneous=True`) uses the split-adjusted marginal SE and the median of the per-draw multiplier critical values (2.5), with the one multiplier seed above. The same rule runs inside `CausalStudy._narrow_bands` on the narrowed family (B1) |
| result | `LongitudinalResult.repeats`: one `LongitudinalRepeat` per draw holding `folds`, `seed`, `fits`, `msm_fits`, `mechanism`, `fold_mechanisms` and `estimates` (each draw's full estimate mapping with its curves, which the per-draw derived functionals read; review n1). The existing fields `fits`, `mechanism`, `folds`, `fold_mechanisms`, `msm_fits` read through to draw 0, as `TMLEResult.nuisance` does (`src/cleverly/estimators/base.py:686-717`). New `n_repeats`, `split_plan`, `repeat_spread()` mirror `TMLEResult` (`base.py:715-800`). `converged` is true only when every draw converged. `influence_curves` returns the combined estimates' curves (the central draw's, `influence.py:1147-1152`), as `TMLEResult.influence_curves` does under repeats (`base.py:865-867`), and its docstring says so |
| provenance | `fold_fingerprint` over every draw in order (`src/cleverly/provenance.py:70-93`). For `R = 1` the digest is byte-identical to today's `fingerprint_array(folds.assignment)` (`estimator.py:3840`), because every `Folds.assignment` is `int64` (`crossfit.py:474`, `1187`, `1284`). `LongitudinalConfig` records `repeats` and `multiplier_seed`, and `LongitudinalConfig.describe()` (`estimator.py:831`; its cross-fitting line at `951`) adds "median over R draws" only when `R > 1`. On main `LongitudinalConfig` also carries `panel` (`estimator.py:820-822`, printed at `874-875`, set at `3471`), so a repeated fit of a long-panel container keeps that line |
| diagnostics | mechanism and stagewise diagnostics describe draw 1 and say so with `format_draw(REPORTED_DRAW, R)` (`src/cleverly/utils/text.py:46`, `src/cleverly/data/weighting.py:756`), as the point-treatment nuisance report does (`src/cleverly/validation/nuisance.py:548-552`). Score-equation rows are emitted per draw with a `[draw r]` suffix only when `R > 1`, as `src/cleverly/validation/score.py:592-677` does |
| sensitivity | `longitudinal_truncation_curve` (`estimator.py:4889`) replays every draw at each bound (`_refit_bound`, `estimator.py:4675`) and reports the median per bound. Every number-producing analysis follows all R draws, the point-treatment rule (`tmle.py:663-666`) |
| `CausalStudy` | `_estimate_longitudinal` (`src/cleverly/study.py:3813-3860`) narrows the combined estimates **and** each `repeats[r].estimates` to the identified target's prefixes, then `_narrow_bands` (`study.py:1946-1982`) rebuilds the band by the repeat-aware rule over the narrowed per-draw estimates (B1) |
| `R = 1` | bit-for-bit today's fit: same seed, same folds, same learner seeds, same digest, same warnings, `describe()` text and score rows. Enforced by the golden-record test (4.1), captured at the implementation base (at or after `300df99`, so it includes the X38 `panel` line), and a same-machine A/B (step 3) |

Families covered: every design a single-draw cross-fitted `LTMLE`, `SDR` or `IPSI` fit accepts at
the implementation base: end-of-study, survival, competing risks, static, dynamic, stochastic,
MTP and incremental plans, MSM, weights, clusters (grouped draws), known mechanisms, long-panel
containers (`LongitudinalData.from_long_panel` and the `CausalStudy` design `LongPanel`,
`study.py:1111`; X38), and few-cluster
t references (marginal intervals only; the band is not built under a t reference, unchanged,
`estimator.py:3777-3780`; `reference_df` is the minimum over draws, `minimum_reference_df`). A
design keeps the inference status it has with one draw. A repeated-outcome declaration (X32a,
not on main at `300df99`) is governed by the merge-order rule in section 7.

### 1.2 What is refused, with the text

| composition | where | exception | text |
| --- | --- | --- | --- |
| `repeats` not an integer or below 1 | `_validate_settings` (`estimator.py:3051`) | `ValueError` | `repeats must be an integer of at least 1; got {value!r}. It is how many independent draws of the cross-fitting split the fit combines by their median.` |
| `repeats > 1` with `n_folds = 1` | `_validate_settings` | `ValueError` | `repeats above 1 needs n_folds of 2 or more. One fold fits every nuisance on every row, so there is no split to draw again. Set n_folds to 2 or more, or set repeats=1.` (`CrossFitting(enabled=False, repeats>1)` is already refused at construction, `methods.py:241-255`) |
| `repeats > 1` with `n_bootstrap > 0` | `_validate_settings` | `ValueError` | `n_bootstrap is not combined with repeats above 1. No registered study measures a bootstrap of the median over fold draws, and each replicate would refit R complete draws. Fit with repeats=1 for the bootstrap, or with n_bootstrap=0 for the split-adjusted median interval.` (Q4. The point-treatment engine allows the bootstrap with repeats, as a diagnostic: since RM43 (#298) a cross-fitted point fit's bootstrap prints as a diagnostic, `POINT_BOOTSTRAP_INFERENTIAL` comment at `tmle.py:465-474`, and the repeat loop at `tmle.py:1626-1628`. The new page states the asymmetry) |
| `contrast(..., transform=T)` on `R > 1` where draw `r`'s value has no finite value or slope under `T` | `median_derived` (3.1), before any median | `ValueError` | `draw {r} of {R}: the contrast value {value:.6g} has no finite value or slope under the transform {T.name!r}. The median over draws is taken on the transform's scale, so the transform must be defined at every draw's value. Use a transform defined there, drop transform= for the natural scale, or read each draw in result.repeats.` (M1) |
| any other refusal that a per-draw functional raises inside one draw, for example `contrast(..., scale="ratio")` on an `SDR` fit whose draw-`r` value is not positive (`smooth_contrast`, `results.py:244`) | `median_derived`, which wraps every per-draw call | the original exception type, re-raised `from` the original | `draw {r} of {R}: {original message}`. One generic wrapper names the draw for every per-draw refusal, the transform refusal above included (review2 n4) |
| `ratio()` on an `SDR` or `IPSI` fit with `R > 1` where draw `r`'s level is outside the log or odds domain | `LongitudinalResult.ratio`, per draw, through `refuse_sdr_scale(..., draw=(r, R))` | `CapabilityError` | the shipped text with the draw named: `{name} is {value:.4g} in draw {r} of {R}, at or below 0. {cause}the log scale needs a positive level in every draw, because a repeated fit combines the ratio per draw on the log scale. Report the difference scale` (and the odds-scale sentence with the same insertion). The median level is not checked in place of the draws (M1) |
| any longitudinal surface that merges after X46's base and has no repeat witness | the registry test (4.4) | test failure | the test names the surface (keyword, result member, capability row, data declaration or `CausalStudy` step) and asks for a per-draw witness or a refusal by name |

`split_plan=` stays refused on the longitudinal engine (`methods.py:551`). X46 records the plan
(`result.split_plan`); accepting one back is not in the row.

### 1.3 Out of scope

- The point-treatment `TMLEResult` refusals of `contrast()`, `ratio()` and bands under repeats
  (`base.py:996-1092`, `tmle.py:455-462`). They stay as they are (parent decision Q2). After X46 the
  point refusal reason is still true of the point implementation, and `cv-tmle.md` states the
  asymmetry and its reason (section 6).
- A mean aggregation. The decision is median only.
- A longitudinal `split_plan=` input.
- Any change to the single-draw estimators, their statuses or their studies.

---

## 2. Theory

### 2.1 Estimand and identification

Unchanged from the single-draw fits: regimen means `E[Y^d]`, risks and incidences per horizon and
cause, their contrasts against the reference, MSM coefficients, and incremental plan values. Each
is identified by the sequential g-formula under sequential exchangeability, consistency and
positivity, as each single-draw row states. Repeating the split changes the estimator, never the
estimand.

### 2.2 Per-draw expansion

Fix `R`. Draw `r` uses fold assignment `B_r`, drawn from `(n, cluster labels, seed_r)` only, so it is
independent of the data given `n` and the cluster labels (`crossfit.py:1205-1217`). Conditional on
`B_r`, draw `r` is exactly the shipped single-draw estimator, so its validated expansion holds:

`psi_r - psi_0 = P_n D*(P_0) + Rem_r + o_P(n^{-1/2})`,

where `D*` is the efficient influence function of the target (the same for every draw) and `Rem_r`
is that estimator's second-order remainder: for `LTMLE` and `SDR` a sum over nodes of products of
outcome-regression and cumulative-mechanism errors; for `IPSI` the products of its training-fold
recursion (`estimator.py:4323-4336`). Each `Rem_r = o_P(n^{-1/2})` under the single-draw row's own
conditions. Nothing in X46 changes those conditions.

### 2.3 The median inherits the expansion

For each coordinate `j`, `min_r psi_{r,j} <= median_r psi_{r,j} <= max_r psi_{r,j}`, and the even-`R`
median (mean of the two central values) obeys the same bounds. With `R` fixed, `max_r |Rem_{r,j}|`
is `o_P(n^{-1/2})` (a finite maximum). So

`psi_med - psi_0 = P_n D*(P_0) + o_P(n^{-1/2})`, jointly over every coordinate.

The same holds on any inference scale `t = T(psi)` with `T` differentiable at `psi_0`: each draw's
`T(psi_r)` is asymptotically linear with curve `T'(psi_0) D*` (delta method within the draw), and
the bound argument applies to `t_r`. The justification is this argument itself: the per-draw
expansion of the shipped single-draw estimator plus a finite maximum. It needs no new limit
theorem. Corollary 3.3 (published p. C30: for fixed S the median is first-order equivalent to one
split's estimator) is the DML analogue, and the arXiv v7 per-split statement (Theorems 3.1-3.2,
pp. 26-27) is its per-split form. Neither is the licence here: `docs/references.md:217-223` records
that the corollary holds "under the paper's DML assumptions" and does not establish them for a
targeted plug-in (review2 n2). **Reading of the
roadmap sentence** "the median does not inherit an ordinary influence function": it holds as a
finite-sample statement (no single curve represents the median's split variability, and
`median_estimates` stores the central draw's curve for marginal diagnostics only,
`influence.py:1147-1152`). It does not hold asymptotically at fixed `R`. The docs in section 6
state it that way (Q8).

### 2.4 Variance

`sigma_med^2 = median_r { sigma_r^2 + (t_r - t_med)^2 }` on the inference scale. Each `sigma_r^2` is
consistent for `Var D*` (single-draw row). Each displacement `(t_r - t_med)^2 = (Rem_r - Rem_med)^2 =
o_P(n^{-1})`. So `n sigma_med^2 -> Var D*` and the Wald interval has asymptotic coverage `1 - alpha`.
The displacement term is the finite-sample split adjustment the source supplies. It is
nonnegative, and the median is monotone, so `sigma_med^2 >= median_r sigma_r^2` exactly. Strict
inequality is not guaranteed: when the central-point draw also holds the central variance, the
median can be unchanged (review m4a; the witness in 4.2 asserts `>=` always and `>` only on a
fixture checked to have it).

### 2.5 Vector targets, paired contrasts and bands

| object | rule | why |
| --- | --- | --- |
| in-fit contrast `ate_regimen[a vs ref]` | median of the per-draw contrast, variance by (3.14) on the per-draw contrast and its per-draw paired variance | the paired covariance of `a` and `ref` lives inside each draw. The contrast of medians would mix draws and lose that covariance. The median of differences is not the difference of medians (a witness, 4.2) |
| `contrast(f, names)`, `ratio()`, `rmst()`, `rmtl()`, `incidence_total()` | apply the single-draw delta method (`smooth_contrast`, `src/cleverly/inference/results.py:183-271`) to each draw's estimates, then the median rule on the derived scalar on its inference scale: the log scale for a ratio, the `T` scale under `transform=T` | each draw's derived estimate is asymptotically linear with curve `grad f' D*` (or `T'(f) grad f' D*`) within the draw, so 2.3-2.4 apply to the scalar unchanged. This is the estimator a fit would give if the functional had been an in-fit estimand. Combining on the natural scale while the variance sits on the `T` scale would mix scales (review M1). A monotone `T` commutes with the median for odd `R` only, so the even-`R` witness (4.2) separates the two rules |
| MSM coefficients | coordinatewise median of `beta_r`; (3.14) per coefficient; `contrast()` of coefficients per draw | 2.3 is coordinatewise. The projection is fitted inside each draw |
| `covariance(names)` | the (3.14) matrix rule over the sub-vector `names` (2.8): per draw the candidate `Sigma_r + d_r d_r'`, `d_r = t_r - t_med` on the inference scales, and the candidate with the median operator norm | the published rule (pp. C29-C30). It is nonnegative definite by construction, and for one name it equals that name's reported variance |
| simultaneous band | `psi_med,j +- c_med * sigma_med,j` on each estimate's inference scale, with `c_r` the multiplier max-t critical value of draw `r` (`multiplier_critical_value`, `src/cleverly/inference/multiplier.py:262-330`, called with draw `r`'s curves and SEs and the fit's one multiplier seed) and `c_med = median_r c_r` | 2.3 gives the vector `psi_med` the joint limit `N(0, Omega)`. Each `c_r` is consistent for `c(Omega)` (the single-draw band's own justification), so `c_med` is too (median of finitely many consistent estimators). With `sigma_med,j / sigma_j -> 1`, Slutsky gives `P(max_j \|psi_med,j - psi_0,j\| / sigma_med,j <= c_med) -> 1 - alpha`. Standard steps only. The review found no validity issue (row checks) |

The band forks three ways. The choice is the third.

| option | finite-sample split adjustment | asymptotic level | verdict |
| --- | --- | --- | --- |
| refuse, as point treatment does (`tmle.py:455-462`) | none | none | weaker: a default longitudinal fit with two regimens has `simultaneous=True` and would raise |
| median of per-draw band endpoints (DoubleML's `confint(joint=True)` shape) | none: each endpoint ignores displacement, and the result is not centred at `psi_med` | exact | weaker: its marginal width can fall below the published marginal interval |
| `psi_med +- c_med sigma_med` | yes, through `sigma_med` | exact | **chosen**. It contains every marginal interval whenever `c_med >= z_{1-alpha/2}`. That is not a guarantee: `multiplier_critical_value` takes an empirical quantile of the multiplier draws with no floor at `z` (`multiplier.py:307-330`). The containment witness (4.2) asserts it on its fixture only (review m1) |

A conservative alternative exists: the majority-vote set of per-draw bands at level `1 - alpha/2` has
finite-`R` coverage `>= 1 - alpha` by Markov's inequality. It is valid without 2.3 but wider at every
`n`, and 2.3 holds under the single-draw conditions, so it is not chosen.

### 2.6 Status across draws

`median_estimates` raises on a mix of statuses (`influence.py:1196-1203`; invariant
`docs/architecture-invariants.md:159`). A longitudinal parameter status is data-dependent per draw:
`_parameter_status` stamps `constant_node_plugin` when a node regression of that draw is constant
(`estimator.py:2852-2869`; `sequential.py:2007-2047`). A draw-dependent stamp needs a node whose
whole regression target is an exact 0 or 1 in one draw's training rows and not in another's. That
is rare but reachable (review, verified claims). Raising would stop a legitimate fit. The chosen
rule: re-stamp each draw's estimate with `precedent_status` over its draws, then take the median.
`median_estimates` itself is unchanged and still raises on a mix, because precedence runs before it
(review m5). A parameter whose any draw omitted a node's variance withholds its interval, and its
reason reads "in at least one draw". The fit status (`_inference_status`, `estimator.py:2696-2734`)
reads only cluster labels and weights, so it is the same in every draw (review, verified).

Precedence runs on **every** route that combines draws, not only on the combined estimates
(review2 m1). The per-draw route of `contrast()`, `ratio()`, `rmst()`, `rmtl()` and
`incidence_total()` calls `smooth_contrast` on `repeats[r].estimates`, and `smooth_contrast`
inherits each draw's own status (`results.py:234`). Without precedence a fit whose draw 1 stamps
`constant_node_plugin` on a level would raise "declares different inference statuses" from
`median_estimates` on a public `contrast()` call of a fit that succeeded. So `median_derived`,
`median_covariance` and `median_bands` each apply `precedent_status` over the draws to every
per-draw result before they combine it. The stored `repeats[r].estimates` stay as the draw
produced them, so 4.1's "draw `r` equals a single-draw fit, field for field" still holds; the
re-stamp is applied to a copy inside the helper. `median_covariance` reads the precedent status to
decide whether the matrix is a diagnostic (2.8, last paragraph).

### 2.7 Linear-remainder verdict

**Not exposed.** The repeat layer fits no regression or mechanism on an estimated index. It takes a
median of estimators each of which is the shipped single-draw estimator, and
`PLAN-SCREEN-LINEAR-REMAINDER.md` (rows X4, X19) and `LINEAR-REMAINDER-AUDIT.md` (LTMLE, survival,
IPSI, MSM, CV-TMLE rows) record no exposure for these intervals. The median's remainder is bounded
by the per-draw remainders (2.3), so it is a product remainder wherever the single-draw one is.
Intervals ship exactly where the single-draw fit ships them (both nuisances consistent at product
rates, or a known mechanism), and every withholding status carries over through 2.6. The study
keeps estimated mechanisms in every positive cell (5.1), so it sees any index term a future
single-draw change might add. The review confirmed the verdict and that no non-H1 cell is needed.

### 2.8 Joint covariance under repeats: the published matrix rule

The published (3.14) is a matrix rule (section 0). For draws `r = 1..R` and a selected vector of
names, let `t_r` be draw `r`'s estimates on their inference scales, `t_med` their coordinatewise
median (Definition 3.3), `d_r = t_r - t_med`, and `Sigma_r` draw `r`'s covariance of those names
(`estimate_covariance`, `src/cleverly/inference/results.py:163`, which reads inference scales, with the
draw's covariance rule and the fit's cluster labels). The candidate of draw `r` is
`C_r = Sigma_r + d_r d_r'`. Each `C_r` is nonnegative definite. `covariance(names)` returns the
candidate with the median operator norm (the largest eigenvalue, since each `C_r` is symmetric
nonnegative definite). Ties go to the lower draw index, so the choice is deterministic. At even `R`
it returns the mean of the two candidates with the central norms (section 0, even-`R` convention).
The docstring calls this "the mean of the two candidates with the central operator norms". It
does not say the result "has the median operator norm": the mean of `diag(1, 0)` and `diag(0, 1)`,
each of norm 1, has norm 0.5 (`_x46/review2/ulp.log`), so the even-`R` matrix can have a norm
below every candidate's. In any fixed direction `g`, `g' M g` is the mean of the two candidates'
quadratic forms, so it understates no direction relative to them (review2 n1).

**How the per-name standard errors relate to the matrix rule.** Two readings of (3.14) are possible
for a fit that reports many names.

| option | per-name variance | `covariance(names)` | verdict |
| --- | --- | --- | --- |
| A. scalar rule per name, matrix rule per call | (3.14) applied to that name alone: `median_r (sigma_r^2 + d_r^2)`, the shipped rule | (3.14) applied to the vector `names` | **chosen** |
| B. one matrix over every reported name | the diagonal of the full-family candidate with the median operator norm | sub-blocks of that one matrix | rejected |

Option A is chosen for four reasons. (1) Each reported name is a target in its own right, and (3.14)
applied to it is the published rule for that target. Under option B, a name's standard error would
depend on which other names the fit reports: adding a regimen changes the operator norms, so it
can change which draw is picked for `ey_regimen[never]`. A reported interval must not move when an
unrelated parameter joins the fit. (2) The operator norm is dominated by the largest-variance
coordinates, so under option B a small-variance coordinate's diagonal is picked by the ordering of
other coordinates and need not be its own median. (3) Option A is the shipped point-treatment rule,
so the two families keep one marginal rule. (4) Both options are consistent for the same limit
by the 2.3-2.4 argument: every candidate differs from `Var D*/n` by `o_P(n^{-1})`, and so does any
convex combination of two candidates. The choice between them is a finite-sample one. Corollary
3.3 states the same for DML estimators and is the analogue, not the licence (review2 n2).

Option A is coherent with itself where it must be. For one name, `covariance([name])` equals the
reported variance bit for bit, at every `R`. The 1x1 operator norm is the value and the even-`R`
convention is the same mean, so the two rules agree in exact arithmetic. They would not agree in
floating point if the one-name matrix were built by the matrix route: the scalar rule adds
`part.variance` (`influence_variance`, `np.var(ddof=1)/n`, `cluster.py:152`), while
`estimate_covariance` builds `Sigma_r` from `influence_covariance` (`np.cov(...)/n`,
`cluster.py:380`), and the two differ in the last bits on about half of random inputs
(`_x46/review2/ulp.log`, 100 of 200). So `median_covariance` routes a one-name selection through
the same scalar helper that `median_estimates` uses for the reported variance (one private
function, `_median_adjusted_variance(points, variances)`, called by both), and returns its value as
a 1x1 matrix. The identity is then exact by construction, not by tolerance (review2 m3).

For several names the matrix is (3.14) for the **selected** vector. Its entries depend on the
selection: the selected draw is the one whose candidate has the median operator norm, and that
draw changes with the names. So `covariance([a, b])[0, 0]` and `covariance([a, c])[0, 0]` can
differ, and both can differ from `result[a].variance`. This is the property that 2.8 reason (1)
rejects for the *reported* intervals; for the matrix it is the published rule, and the docs state
it (review2 m2). `estimate_covariance`'s sentence "an estimate's diagonal entry does not depend on
which other estimates are selected" (`results.py:172-173`) stays true of that one-draw helper.
`LongitudinalResult.covariance`'s docstring and `inference.md` do not inherit it: under repeats
they say that the matrix depends on the selection, and they say which number each consumer uses:

| consumer | variance it uses | why |
| --- | --- | --- |
| `result[name]`, `ci`, `summary`, `to_frame` | the per-name scalar rule | the target is that name |
| in-fit contrasts and `contrast()`, `ratio()`, `rmst()`, `rmtl()`, `incidence_total()` | the scalar rule on the derived scalar, computed per draw (2.5) | the derived scalar is its own target; the per-draw route keeps the exact paired covariance of each draw and any transform. A quadratic form `g' covariance(names) g` is the matrix rule's variance for the same linear contrast. It is also valid by Corollary 3.3 but is not the reported number, and the `contrast()` docstring says which route is reported |
| simultaneous band | `c_med * sigma_med,j` with the scalar `sigma_med,j` | the band's scale is the reported standard error. `c_med` comes from the per-draw curves (2.5), which a matrix alone cannot give; a band from the correlation of `covariance(names)` would need a Gaussian max-quantile routine the package does not ship and would add no first-order gain |
| MSM coefficient vector | point: coordinatewise median of `beta_r`; per-coefficient variance: scalar rule; joint: `covariance(msm names)` | Definition 3.3 is coordinatewise; a Wald test over several coefficients reads the matrix rule, which is the published vector rule |
| `CausalStudy` narrowed result | `covariance(names)` over the retained names, from the narrowed `repeats[r].estimates` | the narrowing (B1) keeps every draw's estimates, so the rule runs unchanged |

Status: as today (`estimator.py:1193-1208`), a selection containing a name that supplies no
inference returns the plug-in matrix as a diagnostic. Under repeats the precedence status of 2.6
decides that, and the matrix is still the (3.14) candidate, labelled as a diagnostic in the
docstring.

---
## 3. Code

### 3.1 Files and interfaces

| file | change |
| --- | --- |
| `src/cleverly/longitudinal/estimator.py` | (a) `repeats: int = 1` in `_SequentialEstimator.__init__` (`2993-3049`) and `_validate_settings` (`3051-3098`); docstrings of `LTMLE` (`3904`), `SDR` (`4103`), `IPSI` (`4323`). (b) Split `fit` (`3178-3537`) into the draw-independent prefix (prepare, plans, tilts, known-mechanism preflight, scaler, bounds, replay recipe, horizons, MSM evaluation: `3296-3335`, `3347-3369`, `3420-3424`), a `_draws(prepared)` method that realizes and preflights all draws (replaces `_folds`, `3882-3901`; `R = 1` returns today's single draw with today's seed rule), and `_fit_draw(prepared, folds, seed, ...) -> LongitudinalRepeat` (learner resolution at `seed`, mechanism, fold mechanisms, recursion, per-draw `_estimates`). (c) `_aggregate(draws)`: status precedence, `median_estimates`, bands by 2.5 with the one multiplier seed. (d) `_provenance` (`3807-3843`) takes all draws and uses `fold_fingerprint`. (e) `_pseudo_learner(seed)` in the base (`3145`) and the `SDR` (`4301`) and `IPSI` (`4567`) overrides. (f) `_warn_on_truncation` (`3697`) once over all draws, naming the draws that truncated. (g) `LongitudinalRepeat` dataclass (fields under `Parameters`, numpydoc); `LongitudinalResult` (`984-1129`) gains `repeats`, `n_repeats`, `split_plan`, `repeat_spread()`; `fits`, `mechanism`, `folds`, `fold_mechanisms`, `msm_fits` become read-through properties to draw 0; `converged` (`1711`) reads every draw. (h) `covariance` calls `median_covariance` when `R > 1` (2.8); `contrast`, `ratio`, `rmst`, `rmtl`, `incidence_total` route through a per-draw helper; `ratio` calls `refuse_sdr_scale` per draw; `refuse_sdr_scale` (`230-262`) gains `draw: tuple[int, int] | None = None` for the draw-named text (1.2). (i) `summary` (`2180`) prints the coordinatewise note and the split-noise lines that `TMLEResult.summary` prints (`base.py:1602-1625`), only when `R > 1`. (j) `_refit_bound` (`4675`) and `longitudinal_truncation_curve` (`4889-5014`) loop over draws; `_fitted_replay_matches` (`4787`) checks every draw. (k) `LongitudinalConfig` records `repeats` and `multiplier_seed` |
| `src/cleverly/inference/influence.py` | (a) `median_estimates` (`1136-1247`) learns the transform: when the parts carry a `transform`, `points` are `part.inference_value`, the median and the displacement use them, `psi = transform.inverse(median_point)`, and the output keeps `transform`. Parts that disagree on the transform raise `ValueError` (`{name} declares different transforms {names} across repeats; a median over draws needs one inference scale`). Untransformed and ratio estimates are bit-identical to today. Its per-name variance moves into a private `_median_adjusted_variance(points, variances)` that `median_covariance` also calls (d). (b) A public helper `median_derived(per_draw, function)` beside it: it evaluates `function` on each draw's estimate mapping inside one wrapper that re-raises any refusal as `draw {r} of {R}: {message}` with the original type (1.2; review2 n4), checks the transform before any median, re-stamps each per-draw result with `precedent_status` over the draws (2.6; review2 m1), and returns `median_estimates` of the results. (c) `median_bands(per_draw, combined, *, alpha, n_replicates, kind, random_state, cluster)` beside it or in `multiplier.py`: `c_r` per draw from `multiplier_critical_value`, `c_med = median_r c_r`, endpoints `combined[j] +- c_med * sigma_med,j` on the inference scale, mapped back as `simultaneous_bands` maps them; it applies the same status precedence before it selects the band family. (d) `median_covariance(per_draw, names, *, cluster)`: status precedence first (2.6); one name: `[[_median_adjusted_variance(...)]]`, the reported variance bit for bit (2.8; review2 m3); two or more names: each draw's `estimate_covariance` on the inference scales plus `d_r d_r'`, the candidate with the median operator norm (largest eigenvalue; ties to the lower draw index), and at even `R` the mean of the two candidates with the central norms (2.8). Its docstring says the matrix depends on the selection (review2 m2) and does not claim the median norm at even `R` (review2 n1). All three helpers are family-neutral |
| `src/cleverly/study.py` | **B1.** (a) `_estimate_longitudinal` (`3813-3860`) narrows each `raw.repeats[r].estimates` (and the per-draw MSM estimates) to the same prefixes as the combined estimates, through `replace` on each `LongitudinalRepeat`. (b) `_narrow_bands` (`1946-1982`): when `getattr(result, "n_repeats", 1) > 1`, the band over the retained family is `median_bands([{k: draw.estimates[k] for k in family} for draw in result.repeats], family, alpha=..., n_replicates=..., kind=..., random_state=result.config.multiplier_seed, cluster=result.data.cluster)`. The early return `set(family) == set(bands.bands)` stays, because the engine band was already built by the median rule. The `R = 1` and point-treatment paths are unchanged (the point engine refuses bands under repeats, `tmle.py:455-462`, so `result.simultaneous` is `None` there). (c) The docstring states the repeat rule |
| `src/cleverly/estimators/base.py` | move the body of `repeat_spread` (`719-800`) into a shared function both results call. No behaviour change on point treatment |
| `src/cleverly/methods.py` | delete the `repeats` row of `_LONGITUDINAL_POINT_ONLY` (`549`) and correct its comment count: the tuple holds 16 settings today, not the 18 the comment says (`540`; `len(_LONGITUDINAL_POINT_ONLY)` prints 16), so it becomes 15 (review m7); pass `cross.repeats` in the longitudinal branch (`740-760`); `SDRMethod` (`1021`) and `IPSIMethod` (`1105`) inherit it. `CrossFitting.repeats` docstring (`188-190`) names longitudinal fits |
| `src/cleverly/validation/longitudinal.py` | `_longitudinal_stagewise` (`567`, which also carries "support"), `_longitudinal_nuisances` (`906`), `_treatment_report` (`843`): draw-1 description with `format_draw`; `_longitudinal_scores` (`757`) and `_longitudinal_msm_scores` (`720`): per-draw rows with the `[draw r]` suffix when `R > 1`; repeat-spread rows from the shared helper, as `validation/nuisance.py:991-1012` |
| `src/cleverly/assessment.py` | the longitudinal replay route (`1193-1201`) reads per-draw recipes; capability rows (`394-455`) unchanged except the interpretation text of `truncation_curve` ("the median over draws at each bound"). `corrections` (not applicable) and `refute` (unavailable) keep their status and reason; the registry (4.4) records that |
| `src/cleverly/estimators/serialize.py` and `LongitudinalResult.save` (`estimator.py:1874`) | persist `repeats` and `multiplier_seed`. No migration |
| `src/cleverly/exceptions.py` | no change. `refuse_after_repeats` is not used by X46, since `covariance()` ships (2.8) |

### 3.2 Order inside `fit`

1. Everything that reads no split (unchanged order and refusals).
2. `_draws`: seeds, partitions, `check_integrity`, both preflights, for every draw; the multiplier
   seed under `random_state=None` and `R > 1`.
3. For each draw, `_fit_draw`. Draws run sequentially. `n_jobs` keeps its meaning inside a draw;
   no nested pool (AGENT-BRIEF "Cores").
4. `_aggregate`, `LongitudinalConfig`, warnings on the aggregated estimates (`_warn_parameter_statuses`,
   `_warn_parameter_space`), bands, result.

---

## 4. Tests

New file `tests/unit/test_longitudinal_repeats.py`, modelled on `tests/unit/test_repeated_crossfit.py`.
Fixtures: the discrete law `tests/discrete_law_longitudinal.py` (`law.CellMeans` everywhere, `n` about
2,000), and the incremental law `tests/discrete_law_longitudinal_incremental.py` for `IPSI`. Every test
named in this section is created by X46 unless the table says "exists"; the registry test (4.4)
asserts that each named test exists.

### 4.1 Identity and draw witnesses (acceptance item i)

| test | asserts |
| --- | --- |
| `test_one_repeat_is_bit_for_bit_today` | for `LTMLE`, `SDR`, `IPSI`, an MSM fit, a survival fit, a clustered fit and a long-panel fit: `repeats=1` equals a golden record captured at the implementation base before the refactor (psi, std_error, IC digest, fold digest, warnings text, `describe()` text, score-row names). Floats at `rtol=1e-12` (CI); digests and text by equality. The bit-exact same-machine A/B is step 3 of section 7 |
| `test_each_draw_reproduces_a_single_draw_fit` | for each estimator, draw `r` of a `repeats=3` fit equals `cls(..., repeats=1, random_state=seeds[r])` field for field: folds, psi of every name, IC, mechanism predictions, fold mechanisms. Learners see `seeds[r]` in both, because an integer `random_state` reaches the learners at `R = 1` too |
| `test_every_draw_gets_its_own_split_and_seed` | three distinct assignments, three distinct seeds, seeds equal `CrossFitPlan(...).seeds()` |
| `test_none_seed_draws_fresh_concrete_seeds` | under `random_state=None` and `R = 3`: three concrete recorded seeds, each reaching its draw's folds and learners; one recorded `multiplier_seed` used by every `c_r`; at `R = 1` the learners still receive `None` (review m11) |
| `test_every_draw_resolves_learners_at_its_seed` | monkeypatch `resolve_learner`; the four learner slots and the pseudo learner see `seed_r` in draw `r` |
| `test_all_draws_preflight_before_any_learner` | a sample whose third draw fails `preflight_mechanism_support`; `fit_mechanism` is never called |
| `test_grouped_draws_keep_clusters_whole` | with `id=`, every draw passes `check_integrity` and differs |
| `test_provenance_covers_every_draw` | `provenance.fold_fingerprint == result.split_plan.fingerprint`, and changes when one draw changes |
| `test_read_through_fields_are_draw_zero` | `result.fits is result.repeats[0].fits`, and likewise for the other four |
| `test_converged_reads_every_draw` | a fit whose draw 2 hits `max_iter` reports `converged` false while draw 0 converged |

### 4.2 Aggregation witnesses (nonzero by construction)

| test | asserts | can vanish at truth? |
| --- | --- | --- |
| `test_point_is_the_median_of_draws` | every reported name | no |
| `test_variance_is_median_within_plus_displacement` | equals the formula on `result.repeats`; `>= median_r sigma_r^2` always; `>` only on the declared fixture after the test first asserts that its central-point draw does not hold the central variance and that draws differ by at least `1e-4` in psi (`n = 500`, two folds) (review m4a) | the strict gap can vanish; the test checks its precondition first |
| `test_contrast_is_median_of_paired_draw_contrasts` | `ate_regimen[treat_if_l2 vs never]` equals the median of the per-draw contrasts **and** differs from `median(ey_treat_if_l2) - median(ey_never)` on the fixture (asserted gap `> 1e-8`) | yes; the asserted gap is the nonzero witness |
| `test_contrast_variance_keeps_the_paired_covariance` | on `treat_if_l2` vs `never`, each draw's contrast variance equals `var(IC_a - IC_ref)/n` and differs from `var(IC_a)/n + var(IC_ref)/n` by a relative gap above 0.25, asserted first. The population correlation of the pair is 0.653 (`_x46/review/joint_rerun.log`), so the unpaired form is about 2.9 times the paired one. Rev 1 used `always` vs `never`, whose correlation is 0.003 (review m4b) | yes; the declared gap floor is the witness |
| `test_ratio_is_per_draw_on_the_log_scale` | `ratio()` on `R = 4` (even) equals `exp` of the mean of the two central per-draw log ratios, and differs from the ratio-scale median | for odd R the two scales commute, so the witness uses even R |
| `test_transformed_contrast_combines_on_the_transform_scale` | `contrast(f, names, transform=Transform.logit())` on `R = 4`: `psi == expit(mean of the two central logit(psi_r))`, `std_error` equals (3.14) on the logit scale, `transform` kept, the interval equals the inverse-mapped Wald interval at `rtol=1e-12` (`T.forward(T.inverse(t_med))` differs from `t_med` in the last bits; review2 n8); and each differs from the natural-scale rule by an asserted gap (review M1) | for odd R the scales commute, so the witness uses even R |
| `test_transform_refusal_names_the_draw` | a transform undefined at one draw's value raises the 1.2 text naming that draw, before any median | no |
| `test_sdr_ratio_checks_every_draw` | an `SDR` fit whose median level is positive but one draw's level is not: `ratio()` raises the draw-named `CapabilityError` | no; the fixture is built to hit it (a crafted per-draw estimate map) |
| `test_rmst_and_contrast_apply_per_draw` | `rmst()` and `contrast()` equal the median of per-draw results | yes; asserted gap from the functional of the medians |
| `test_msm_coefficients_median_coordinatewise` | per coefficient | no |
| `test_band_uses_split_adjusted_se_and_median_critical_value` | band half-width `== c_med * sigma_med,j`; `c_med == median(c_r)`; the three `c_r` differ; on this fixture each band contains its marginal interval (asserted as a fixture fact, not a guarantee; review m1) | the `c_r` gap is asserted |
| `test_causal_study_band_under_repeats_uses_the_median_rule` | a `CausalStudy` with a `LongitudinalTreatment`, a `RegimeContrast` target (which narrows away the levels) and `CrossFitting(repeats=3)`: the result's band equals `median_bands` over the narrowed per-draw family, and differs from `simultaneous_bands` over the narrowed combined estimates by an asserted critical-value gap `> 1e-6`, checked first; every `repeats[r].estimates` holds only the retained names (B1) | yes; the gap is asserted first |
| `test_covariance_is_the_median_operator_norm_candidate` | `R = 3`: `covariance(names)` equals the candidate `Sigma_r + d_r d_r'` of the draw with the median largest eigenvalue; it is nonnegative definite; it differs from the elementwise median of the candidates by an asserted gap; `R = 4`: it equals the mean of the two central candidates | the gap is asserted first |
| `test_one_name_covariance_is_the_reported_variance` | `covariance([name])[0, 0] == result[name].variance` with `==`, no tolerance, on the inference scale at `R = 3` and `R = 4`, for a level, a contrast and a ratio. The test first asserts that the matrix route (`estimate_covariance` candidates) differs from the reported variance in the last bits for at least one of these names, so the exact equality witnesses the shared scalar route (review2 m3) | the last-bit gap can vanish on a fixture; the test checks it first |
| `test_covariance_can_differ_from_the_reported_diagonal` | on a fixture where the matrix rule picks a draw that is not each name's own median, the diagonal of `covariance(names)` differs from the reported variances; and two selections sharing name `a`, `[a, b]` and `[a, c]`, give different `[0, 0]` entries; all are pinned (documents 2.8 option A and the selection dependence, review2 m2) | the fixture is checked to have both differences first |
| `test_elementwise_median_can_be_indefinite` | a synthetic three-draw set whose elementwise median of candidates has a negative eigenvalue, while `median_covariance` returns a nonnegative-definite matrix | nonzero by construction |
| `test_status_is_the_precedent_of_the_draws` | synthetic mixed-status fit: one level stamped `constant_node_plugin` in draw 1 and `influence_curve` in draws 0 and 2 → the combined parameter is `constant_node_plugin` and supplies no interval; on the same fit `contrast()` over that level and another, `ratio()` of that level, and `covariance([that level, another])` all return without raising, carry the precedent status, supply no interval, and the matrix is labelled a diagnostic. The stored `repeats[1].estimates` keep their own status (review2 m1) | nonzero by construction |
| `test_median_of_monotone_curves_is_monotone` | if every draw's risk curve is nondecreasing, so is the reported one | property, exact |
| `test_truncation_curve_follows_every_draw` | each bound's row equals the median of per-draw replays | yes; asserted gap from draw 0's replay |
| `test_score_rows_cover_every_draw` | one `[draw r]` row per node and draw when `R > 1`; no suffix at `R = 1` | no |
| `test_repeat_spread_is_the_sd_of_draws` | log scale for a ratio, `nan` on a non-finite draw, raises on `R = 1` | no |

### 4.3 Mutation controls (acceptance item ii)

Run each by source mutation with the backup-and-sha256 rule (AGENT-BRIEF "Source mutations"). Each
must turn at least one named test red. The progress file records the result.

| mutation | must fail |
| --- | --- |
| M1 **reuse one draw**: every draw uses draw 0's assignment and seed | `test_every_draw_gets_its_own_split_and_seed`, `test_variance_is_median_within_plus_displacement` (displacement zero), and in the study the `repeat_stability` cell (ratio exactly 1, 5.3) |
| M2 contrast of medians in place of median of contrasts | `test_contrast_is_median_of_paired_draw_contrasts` |
| M3 drop the displacement term | `test_variance_is_median_within_plus_displacement` |
| M4 combine ratios on the ratio scale | `test_ratio_is_per_draw_on_the_log_scale` |
| M5 learners keep `self.random_state` in every draw | `test_every_draw_resolves_learners_at_its_seed` |
| M6 status of draw 0 only | `test_status_is_the_precedent_of_the_draws` |
| M7 band from draw 0's critical value and SE | `test_band_uses_split_adjusted_se_and_median_critical_value` |
| M8 preflight inside the draw loop | `test_all_draws_preflight_before_any_learner` |
| M9 truncation replay of draw 0 only | `test_truncation_curve_follows_every_draw` |
| M10 `_narrow_bands` uses the combined estimates (today's `simultaneous_bands` over the narrowed combined family) under repeats (B1) | `test_causal_study_band_under_repeats_uses_the_median_rule` |
| M11 `median_estimates` combines a transformed estimate on `psi` (the natural scale) (M1) | `test_transformed_contrast_combines_on_the_transform_scale` |
| M12 `ratio()` checks the median level instead of each draw's (M1) | `test_sdr_ratio_checks_every_draw` |
| M13 `median_covariance` takes the elementwise median of the candidates (2.8) | `test_covariance_is_the_median_operator_norm_candidate`, `test_elementwise_median_can_be_indefinite` |
| M14 `median_covariance` omits the `d_r d_r'` displacement on the several-name route | `test_covariance_is_the_median_operator_norm_candidate` (the one-name route no longer reaches that code, rev 2.1) |
| M15 the one-name `covariance()` call takes the matrix route (review2 m3) | `test_one_name_covariance_is_the_reported_variance` (the last-bit gap is asserted first) |
| M16 `median_derived` combines per-draw results without status precedence (review2 m1) | `test_status_is_the_precedent_of_the_draws` (`contrast()` raises) |

### 4.4 Refusals and the composition registry (review M3)

- One pre-fit test per row of 1.2, pinning type and message.
- `test_every_longitudinal_surface_has_a_repeat_witness` reads five tables. Each row maps a surface
  to a test, given as `module::function`, or to a named refusal. The test introspects the live
  surface, so a new member fails the test until someone maps it. It then imports each named
  module and asserts that the function exists and is a test (`callable`, name starts with
  `test_`). A row may cite an existing test only when that test runs on a repeated fit.

| table | introspected from | rows at `300df99` |
| --- | --- | --- |
| estimator keywords | `inspect.signature` of `LTMLE.__init__`, `SDR.__init__`, `IPSI.__init__` and their `fit` | every keyword; most map to `test_each_draw_reproduces_a_single_draw_fit` parametrized over that keyword, `n_bootstrap` maps to its refusal |
| result surface | `dataclasses.fields(LongitudinalResult)` plus public names of `dir(LongitudinalResult)`: `assess`, `assessment_family`, `bootstrap`, `coefficients`, `contrast`, `converged`, `covariance`, `curve`, `diagnostics`, `estimate`, `fitted_method`, `fold_mechanisms`, `get`, `identified_effect`, `incidence_total`, `inference_status`, `influence_curves`, `items`, `keys`, `method`, `msm`, `msm_fits`, `n`, `parameter_index`, `psi`, `ratio`, `replayability`, `rmst`, `rmtl`, `save`, `sensitivity`, `simultaneous`, `summary`, `to_frame`, `validate`, `values` | `covariance` maps to `test_covariance_is_the_median_operator_norm_candidate`; `contrast`, `ratio`, `rmst`, `rmtl`, `incidence_total`, `curve`, `coefficients` to their 4.2 witnesses; `save` to the serialization round trip; `converged` to `test_converged_reads_every_draw`; `influence_curves` to `test_influence_curves_are_the_combined_curves`; the mapping readers (`estimate`, `get`, `psi`, `items`, `keys`, `values`, `to_frame`, `summary`) to `test_readers_report_the_combined_estimates` |
| assessment capability rows | every `AssessmentCapability` with `result_family == "longitudinal"` (`assessment.py:394-455`) and every longitudinal `SensitivityRoute` | `support`, `nuisance_models`, `score_equations`: the validation witnesses; `truncation_curve`: `test_truncation_curve_follows_every_draw`; `corrections` (not applicable) and `refute` (unavailable): a test that the status and reason are unchanged on a repeated fit |
| data declarations | the outcome kinds `LongitudinalData` accepts (end of study, survival, competing risks; and, once X32a merges, its repeated-outcome container), read from the data class's own kind field on fixture fits; and the containers that build a `LongitudinalData`: the wide constructor, `LongitudinalData.from_long_panel` and the `CausalStudy` design `LongPanel` (`study.py:1111`; X38, review2 m7), introspected from the public constructors of `LongitudinalData` and the designs `CausalStudy` accepts | each kind and container maps to a repeated-fit witness or to a named refusal. The long-panel row maps to `test_long_panel_repeats_reproduce_the_wide_fit`: a repeated fit from `from_long_panel` equals the repeated fit of the equivalent wide frame draw for draw, and its `describe()` keeps the `panel` line. The merge-order rule (section 7) assigns the X32a row |
| `CausalStudy` post-processing | the fields that `_estimate_longitudinal` changes: the test fits a repeated `RegimeContrast` study and compares every field of the engine result with the returned result | `estimates`, `parameter_index`, `simultaneous`, `bootstrap`, `repeats`, `identified_effect` and any other changed field must have a row: `simultaneous` maps to `test_causal_study_band_under_repeats_uses_the_median_rule`, `repeats` to the same test's narrowing assertion |

- The tests the result table names and 4.2 does not list are created by X46:
  `test_influence_curves_are_the_combined_curves`, `test_readers_report_the_combined_estimates`,
  `test_unavailable_capabilities_keep_their_reason` and `test_long_panel_repeats_reproduce_the_wide_fit`.
- X14's monotone curve views and any later public member of `LongitudinalResult` enter through the
  result-surface table; nothing else is needed for them.
- `CausalStudy` route: `CrossFitting(repeats=3)` with a `LongitudinalTreatment` reaches the engine.
  Two existing tests change: `tests/unit/test_causal_study.py:1175-1190` uses `repeats=2` as its
  longitudinal refusal example, so it takes another point-only setting; and the test at `:1142`
  (`test_every_point_only_option...`) drops `repeats` from its list (review m6).
- Serialization round trip of a repeated result.

---
## 5. Study

Slug `longitudinal-repeated-crossfit`; modules `tests/studies/longitudinal_repeated_crossfit.py` and
`tests/studies/longitudinal_repeated_crossfit_properties.py`; artifacts
`tests/canonical/longitudinal_repeated_crossfit/`; page
`docs/technical-reference/method-evidence/repeated-cross-fitted-longitudinal.md`. Python only.
`draw_and_fit` returns `replication.PhaseResult` (`tests/unit/test_study_drivers.py`). The property
module declares the 0.01 property-phase failure bound the recent modules use. Publication policy
`reporting`, with owner `X46-finite-sample` declared in the declaration commit (red-cell rule).
Design test `tests/unit/test_longitudinal_repeated_crossfit_design.py` (5.4).

### 5.1 Laws, all with exact truth, and the size of each

Every positive cell estimates every nuisance with saturated cell means (`CellMeans`), refit in every
fold of every draw, five outer folds, `learner_folds = 2`. Each law's size `n` comes from the pilot
rule of 5.4, never from a sibling study.

| law | source | truth | fit | `n` (rule) |
| --- | --- | --- | --- | --- |
| D (discrete end-of-study, two decisions, censoring) | `tests/discrete_law_longitudinal.py` (`law.PROBS`, `law.TRUTH`, `law.eif`), sampled with `ltmle_crossfit_properties.sample` | closed form over the finite support | `LTMLE` and `SDR`, regimens `never`, `always`, `treat_if_l2`, reference `never` | 8,000 |
| I (incremental, three nodes) | `tests/discrete_law_longitudinal_incremental.py` `LAW_A`, plans `constant_plans(law.DELTAS)`, fit by `longitudinal_incremental_common.fit` (five folds) | `common.truth` | `IPSI`, tilts 0.5, 1, 2, reference natural course | **80,000** (rev 2.2; rev 2.1: 40,000; rev 1: 2,000) |
| S (survival, three horizons) | `LAW_D` of the same oracle (X19 S2's survival law), static plans `always = (arm(1),)*3`, `never = (arm(0),)*3` | `common.truth(LAW_D, ARMS, name)` at horizons 1-3 | `LTMLE`, `horizons=[1, 2, 3]`, reference `never` | 8,000 |
| C (clustered) | `LAW_CK` of the same oracle, `sample_clustered(n, 10, seed)` with `id=` (clusters of 10, so `n / 10` clusters, far above `FEW_CLUSTER_THRESHOLD = 40`, `src/cleverly/_inference_status.py:65`, and the normal reference applies) | `common.truth(LAW_CK.marginal, ARMS, name)`, exact (an average of two exact halves) | `LTMLE`, static arms, reference `never` | 8,000 (800 clusters) |
| M (MSM) | law D with the working model of `crossfit_longitudinal_msm_properties` (`REGIMENS`, `COLUMNS`, the declared projection weights), but with the duration term **centred**: `declared_msm({label: d - M_STAR for label, d in DURATION.items()}, PROJECTION_WEIGHT)`, `M_STAR = -cov(IC_b0, IC_b1) / var(IC_b1)` from the exact curves `longitudinal_msm_properties.influence_curves()` under `law.PROBS` (1.2304; `_x46/rem21/msm_centre.log`). Sampled with `longitudinal_msm_properties.sample` | slope: `TRUTH["msm_regimen[duration]"]` (0.180122), unchanged by a shift of the covariate; intercept: `b0 + M_STAR b1` (0.484322), the same exact projection evaluated with the shifted design. The study module computes both through its own projection operator on the shifted durations, and the design test asserts they match these closed forms to `1e-12` | `LTMLE`, `msm=` | 8,000 |

Law C changed from rev 1. Rev 1 named the X25 law of `clustered-crossfit-ltmle`, whose positive
cell uses the law's own known treatment and censoring mechanism and quasi-binomial node
regressions (`tests/studies/clustered_crossfit_ltmle.py:1-40`). A known mechanism would break the
"estimated in every positive cell" rule of 2.7, and its truth is a quadrature truth. `LAW_CK` has a
finite-sum truth and takes `CellMeans` in every slot. Law S is the oracle that rev 1 named; its
truth exists on the base, so no Monte Carlo oracle is needed.

Law M's duration term is centred in rev 2.1 (review2 m6). Under the uncentred design the exact
correlation of the two coefficient estimators is -0.941 (`_x46/rem21/msm_centre.log`; the pilot
reads -0.941 too, `_x46/review2/msm_corr.log`), so a pointwise 95% pair covers jointly about
0.934 and no band control has power. Centring at `M_STAR` makes the exact correlation 0 (pilot:
0.007 on the medians, `_x46/rem21/msm_centre_bias.log`), so the pointwise pair covers jointly
`0.95^2 = 0.9025`. The slope and its curve do not change under a shift of the covariate, so the
`duration` calibration cell is the same cell. The centred intercept reads a pilot bias of -0.016 SD
(primary pass 1.000 at 1,600), against +0.011 SD for the uncentred one. The M fits are the same in
number, so the change costs nothing.

### 5.2 Cells

`R_draws = 3`, `n_folds = 5`, `learner_folds = 2`, `g_bounds = (0.01, 1)` (the shipped default) in
every fit. Rev 1 kept law D's `G_BOUNDS = (1e-8, 1)` from `canonical-ltmle-crossfit`, which that
study needs for `lmtp` parity. Under it, the repeat pilot met one catastrophic single draw in 3,000
(sample seed 46100277, draw 0: `SDR` psi -64,178, `LTMLE` SE 35; `_x46/rem/pilot3_DS_2000.log`): a
training fold with no treated row in a cell gives a cell mean of 0, and the bound turns it into a
weight of 1e8. X19 met the same mechanism and chose 0.01 (`tests/studies/longitudinal_incremental_common.py:57-64`).
No true node probability of law D is below 0.25, and no cumulative product below 0.0156, so 0.01
never binds at the truth; the design test asserts that. X46 has no comparator that needs 1e-8.

| family | cells | role | gate |
| --- | --- | --- | --- |
| primary (1,600 replications) | D (n = 8,000): `LTMLE` and `SDR`, names `ey_regimen[never, always, treat_if_l2]`, `ate_regimen[always vs never]`, `ate_regimen[treat_if_l2 vs never]`, and the derived log `rr` (always over never); I (n = **80,000**, rev 2.2; published as the `ipsi_primary` property family because a study row has one n): `IPSI`, three plan values and two contrasts; S (n = 8,000): `LTMLE` risks and risk differences at horizons 1-3; C (n = 8,000): `LTMLE` levels and static contrast; M (n = 8,000): `LTMLE` MSM coefficients | positive | the shared bias, coverage-floor and SE-ratio-sanity verdicts |
| `interval_calibration` (**6,000** replications) | D-LTMLE static, D-LTMLE dynamic, D-SDR static, D-SDR dynamic, I `odds x2 vs natural course`, I `odds x0.5 vs natural course`, S risk difference at horizon **2**, C static contrast, M `duration` coefficient (9 cells) | positive | SE-ratio 99% bootstrap interval in [0.93, 1.07] and coverage 99% interval in [0.92, 0.98] |
| `interval_calibration` controls | `shrunken_se_control` (reported SE times 0.70) per law, read off the same fits | control | must fail. At a true SE ratio near 0.70 the 99% interval sits about 20 half-widths below 0.93 at 6,000 rows; the design test computes the power |
| `simultaneous_coverage` | `joint_cells(label)` (`tests/studies/evidence/simultaneous.py`) for D-LTMLE and D-SDR (5 names each), I-IPSI (5 names), S (all 9 names), C (3 names) and M (the 2 centred coefficients); read off the calibration fits with `simultaneous=True` | band positive; `pointwise_joint_control` control | band joint coverage interval in [0.92, 0.98]; the control's joint-coverage 99% upper bound must fall below 0.95 (the shared rule, `property_verdicts.py`; rev 2.2, design review n1). The design test declares only labels whose control power is at least 0.90 (5.4). The M band is declared in rev 2.1: with the centred duration term its pointwise pair covers jointly 0.9025, so the control fails with probability 1.000 at 6,000 rows (`_x46/rem21/band6000.log`; 1.000 also at 0.915, a residual correlation near 0.5), and the band passes with probability 1.000 at a joint coverage of 0.948 to 0.960 (review2 m6) |
| `repeat_stability` | one fixed law-D sample (n = 8,000) for `LTMLE` and `SDR`, one fixed law-I sample (n = **80,000**, rev 2.2) for `IPSI`, read on the named contrast `ate_regimen[odds x2 vs natural course]` (law D reads `ate_regimen[always vs never]` and `ate_regimen[treat_if_l2 vs never]`); 400 paired fold-seed trials each: `three_repeats` vs `one_repeat_control` (the first seed the three-repeat plan derives, asserted to reproduce draw 0) | positive and control | paired spread-ratio 99% bootstrap upper endpoint below 1, as `repeated_crossfit_properties.py:199-232`. Expected ratio about 0.67 (median of three conditionally independent draws; the review probe read 0.718, interval 0.603-0.851, at 150 trials; law D at 8,000 read 0.648 [0.531, 0.781] and 0.618 [0.512, 0.757] at 120 trials, `_x46/review2/stability_D8000.log`). Law I's named contrast read 0.769, 99% [0.630, 0.927] at 120 trials, projected upper end 0.852 at 400, so the gate passes with probability 1.000 (`_x46/rem21/stability_I40000.log`). `ey_regimen[natural course]` is excluded: its split spread is 0 to rounding (99.5% of pilot samples have zero displacement, `_x46/review2/split.log`), so its ratio is 0/0; the design test asserts a nonzero split spread on every stability name (review2 m5). Under M1 the ratio is exactly 1 and the cell fails |
| `repeat_increment` (new in rev 2.1; review2 MA1) | S risk difference `ate_regimen[always vs never @ t=3]`, read off the S calibration fits (6,000 replications; horizon 3 is in every S fit, so no extra fit). Statistic: the paired difference `median SE ratio - draw-0 SE ratio` on the same replications, each SE ratio being mean reported SE over the SD of the estimate. Control `inflated_se_control`: the same statistic with the median SE times 1.05 | positive; control | positive: the paired 99% bootstrap upper endpoint lies below the declared ceiling **0.03**; control: must fail (upper endpoint at or above 0.03). Declared reading in 5.6. Pass and power in 5.4 |
| `root_n_and_efficiency` and `root_n_rate` | D-LTMLE and D-SDR static contrast at n = 2,000, 8,000 and 32,000, 800 replications each. The 2,000 rung is a **control**, as the shared convention files the smallest rung (`cross-fitted-end-of-study-longitudinal-tmle.md:109,112`; review m12) | the 8,000 and 32,000 rungs positive; 2,000 control | the shared ladder verdicts, slope band [-0.625, -0.375] excluding -0.25 |

**What changed in the cells and why (M2).** Rev 1 put every law at n = 2,000 and law I there too.
The pilots (5.4) show three things at 2,000. (1) Law I's contrasts carry a single-draw
second-order bias of about 0.2 SD at 8,000 and more at 2,000, as X19 found. (2) On laws D, M, S and
C the **median's** interval is conservative at 2,000: its SE ratio reads 1.04 to 1.12, against 1.00
to 1.04 for one draw on the same samples. The cause is finite-sample: the median removes split
noise (its spread is 3% to 6% below one draw's), while the reported (3.14) variance does not
shrink with it. By 8,000 the gap is under 1.5%. This is a repeat-layer property, so the study is
sized where it no longer moves a gate, and the page states the 2,000 reading as a limitation.
(3) The survival risk difference at horizon 3 is conservative at 8,000, and the rev 2 reason for
moving its calibration cell was wrong (review2 MA1). The measured readings, from the same 2,000
samples at 8,000 (`_x46/review2/s_h3.log`, `s_h3_paired.log`):

| reading at horizon 3, n = 8,000 | SE ratio | coverage | `interval_calibration` pass, bias 0.03 SD (4,800 / 6,000 rows) |
| --- | --- | --- | --- |
| draw 0 (one draw) | 1.039 (Monte Carlo SE 0.016) | 0.959 | 0.636 / 0.756 |
| median of three draws (the X46 estimator) | 1.048 (0.016) | 0.960 | 0.302 / 0.391 |
| paired repeat increment (median minus draw 0) | +0.0094, 99% [-0.0005, 0.0206] | - | - |
| the same increment at horizon 2 | +0.0014, 99% [-0.0012, 0.0039] | - | - |

So a single-draw calibration cell at horizon 3 would pass with probability about 0.64 at 4,800
rows (0.76 at 6,000). It is the **median** reading that fails (0.30; 0.39). About four fifths of
the median's excess (0.039 of 0.048) is single-draw conservativeness, and one fifth is the repeat
layer (`_x46/rem21/increment.log` gives the same +0.0094). Rev 2's 0.000 and 0.211 in
`rule3.log` were median readings, and its "3,000 pooled samples" were 2,000 (review2 n3).

The S calibration cell stays at horizon 2 (median SE ratio 1.009), where the rule admits it. It is
not the horizon where the repeat layer shows: its increment there is +0.0014. So rev 2.1 adds the
declared `repeat_increment` cell at horizon 3 (table above; 5.3, 5.4, 5.6). It isolates the repeat
layer from the single-draw conservativeness on the same fits, at the horizon where the repeat
layer moves the interval most. The horizon-3 rows stay in the primary and band families.

**What the repeat increment is, and what theory says about it.** The increment splits into two
parts on the pilot (`_x46/rem21/increment.log`). The reported SE grows by +0.0025: this is the
displacement term (median displacement share 0.0021 of `sigma_med^2`) plus the gap between
`median_r sigma_r^2` and draw 0's variance. The SD of the median's error falls by about +0.0066 on the
ratio scale: the median averages out part of the split noise, and (3.14) does not shrink the
reported variance for that. Both parts are the finite-sample split adjustment of (3.14), which is
conservative by construction: 2.4 gives `sigma_med^2 >= median_r sigma_r^2` exactly, and (3.14)
never credits the median with its smaller split noise. Both parts are of the order of the
split-noise share of the variance, which 2.3-2.4 bound as `o_P(1)` relative to `Var D*` (each
`(t_r - t_med)^2 = o_P(n^{-1})`). So the increment tends to 0 as `n` grows at fixed `R`, and at a
fixed `n` it is at most about half the sum of the displacement share and the split-noise share.
No theory makes it exactly 0 at a finite `n`. The new page reports it per horizon, with the
horizon-3 single-draw and median readings above. It is reported, not hidden, and the gate bounds
it from above.

The horizon-3 single-draw conservativeness (draw-0 SE ratio 1.039) belongs to survival `LTMLE`,
not to X46. The parent files it as a TRACKER owner row, whose text is in section 9 (open items).
X46 does not diagnose the single-draw estimator.
### 5.3 The repeat-stability control and the failure each control targets

| control | failure it targets |
| --- | --- |
| `one_repeat_control` | a repeat layer that does not reduce split noise: reused draws (M1), the same seed per draw, or a median of identical copies |
| `shrunken_se_control` | a calibration gate too wide to see a 30% SE error |
| `pointwise_joint_control` | a band gate that a pointwise interval would also pass |
| `inflated_se_control` (rev 2.1) | a `repeat_increment` gate too wide to see a repeat layer that inflates the SE by 5% over one draw, about five times the pilot increment at horizon 3 |
| ladder smallest rung (control, review m12) and slope exclusion of -0.25 | a median that converges slower than root n |

The displacement share `median_r (psi_r - psi_med)^2 / sigma_med^2` is published per calibration
cell as a reported column, not gated. The pilots measured it at 0.5% to 2.2% (law D at 2,000) and at
0% to 1% at the declared sizes (`_x46/rem/pilot3_*.log`). A gate on it would have no power; 4.2
and 4.3 carry the exact check. For law I at 40,000 the three draws agree to the third decimal of
the standard error (share 0.000), so the law-I stability cell measures a ratio of very small split
spreads: on the named contrast one draw's split SD is 0.028 SE. The ratio is scale-free, so the
cell keeps its meaning and its power (0.769 at 120 trials), and M1 still gives exactly 1. The cell
reads `ate_regimen[odds x2 vs natural course]`, not the natural-course level, whose plan value does
not depend on the split.


### 5.4 Sizes, pass probabilities and the design test

**The sizing rule (declared; review M2, m3).** It is X19's declared projection
(`tests/unit/test_longitudinal_incremental_design.py` on `claude/project-thread-790g2z` at
`e288b730`, `projected`, `bias_pass_probability`), applied to X46's own replication counts, and
read on the X46 estimator itself. Those two helpers exist only on the X19 branch; main has
`tests/diagnostics/x19_sizing/` but not the functions. The X46 design test therefore owns its own
copies (about 20 lines, with a comment naming the X19 source) and does not wait for X19 to merge
(review2 n5).

1. A pilot reading of a gated name at size `n0` gives its standardized bias `b`, one Monte Carlo SE
   `m`, and its SE ratio `r`. At size `n` the bias is `(|b| + m) sqrt(n0 / n)` and an SE-ratio
   deficit is `(1 - min(r, 1)) n0 / n`; a ratio above one is not projected.
2. Every primary row passes its bias rule (99% Student interval of the mean error inside 0.25 SD)
   with probability at least 0.95 at 1,600 replications.
3. Every calibration cell passes the `interval_calibration` rule with probability at least 0.90
   (`calibration_pass_probability`, `tests/studies/canonical_full_refit_bootstrap.py:123`), and the
   nine cells pass jointly with probability at least 0.95, read as the **independent** product of
   the cells' pass probabilities (no credit for the D-LTMLE and D-SDR cells being one estimator).
   The calibration count is the smallest multiple of 1,200 that achieves both (review2 m4).
4. A calibration cell is chosen by its **median** (X46) reading. A cell whose median reading cannot
   pass at the chosen size is not declared there; the latest horizon or the next name the rule
   admits takes its place. Its median and single-draw readings are reported on the new page, and
   the repeat layer's own share is gated by the `repeat_increment` cell (5.2). Rev 2 said
   "single-draw" here; that was wrong for the only cell the rule moved (review2 MA1).
5. Band cells: the design test computes the joint coverage of `psi_med +- c sigma_med` and of the
   pointwise intervals, then each label's gate pass probability and its control power. A label is
   declared only when its control power is at least 0.90.
6. The `repeat_increment` cell: its pass probability at the calibration count, from the pilot's
   paired bootstrap SE scaled by `sqrt(2,000 / count)`, is at least 0.95, and the predictive pass
   probability, which adds the pilot's own error, is at least 0.95 too. Its control's power is at
   least 0.90.
7. Every pass probability above is also reported as a **predictive** probability: the pilot reading
   is replaced by a normal draw around it with its Monte Carlo SE, and the pass probability is
   averaged over that draw (review2 m4a). The declaration states both.

**The readings are the X46 estimator, not one draw.** `_x46/rem/pilot3.py` fits each sample at the
three seeds `CrossFitPlan(n_folds=5, random_state=seed, repeats=3).seeds()` gives and combines them
with the shipped `median_estimates`, so each row is the X46 point and (3.14) variance for an in-fit
name. Cell-mean learners draw nothing, so a draw differs from another only by its partition, as an
X46 draw would. `_x46/rem/pilot.py` gives single-draw readings; `rule3.py` and `family.py` apply
the rule (logs `rule3.log`, `family.log`).

| law | pilot (samples x 3 draws) | at the chosen n: worst bias (SD), SE ratio of the calibration cell | primary pass (worst row) | calibration pass at 3,600 / 6,000 |
| --- | --- | --- | --- | --- |
| D-LTMLE, n = 8,000 | 3,000 | bias -0.020; static 1.009, dynamic 0.988 | 1.000 | 0.995, 0.992 / 1.000, 1.000 |
| D-SDR, n = 8,000 | 2,600 (SDR equals LTMLE to three decimals under cell means) | bias -0.023; 1.007, 0.985 | 1.000 | 0.997, 0.985 / 1.000, 1.000 |
| I, n = 40,000 | 200 x 3 plus 400 single draws | bias +0.103 (x2 contrast); x2 0.976, x0.5 0.995 | 0.954 | 0.917, 0.998 / 0.995, 1.000 |
| S, n = 8,000 | 2,000 | bias -0.043; h2 risk difference 1.009 | 1.000 | 0.995 / 1.000 |
| C, n = 8,000 (800 clusters of 10) | 1,600 | bias -0.033; static contrast 1.005 | 1.000 | 0.998 / 1.000 |
| M, n = 8,000, duration centred | 2,000 | bias -0.018 (`duration`; centred intercept -0.016); `duration` 1.023 | 1.000 | 0.907 / 0.993 |

At 2,000, the same rule fails for every law: D's calibration cells pass with 0.02 and 0.48, C's
with 0.001, M's with 0.003, S's horizon-3 median cell with 0.000 (`rule3.log`). Law C at 2,000
also carries a contrast bias of -0.17 SD in the single-draw pilot. The 6,000 column is
`_x46/review2/fam2.log`. Its I x2 entry uses the plan's 0.976 reading; `rule3.log` prints 0.917 at
3,600 where `family.log` printed 0.921, a rounding difference in the bias input (review2 n3).

**Rev 2.2: law I is sized at n = 80,000** (parent decision 2026-10-15; pilot `i@80000`, 1,200 samples: contrast bias +0.067 and -0.077 SD, SE ratios 0.979 and 0.976; primary 0.9998 and 0.9993; calibration 0.998 and 0.996 at 6,000; `X46-progress.md`). The rev 2.1 text below records why 40,000 was first chosen; the 40,000 reading later failed the rule on 1,200 samples (`test_law_i_at_40000_fails_the_rule`).

**Law I (the review's M2, rev 2.1).** Law I was sized at **n = 40,000**, five folds. The rule from X19's and
X46's single-draw readings at 8,000 (1,200 draws pooled, contrast bias about 0.22 SD, SE ratio
0.96 to 0.98) projects a minimum of 28,000. The direct reading at 40,000 (600 samples: contrast
bias -0.091 and +0.103 SD, SE ratios 0.995 and 0.976) meets the rule with the primary at 0.954
and the calibration cells at 0.917 and 0.998 (3,600), 0.979 and 1.000 (4,800), or 0.995 and 1.000
(6,000). 40,000 is the size
read directly, so the declaration does not rest on an extrapolation; it costs 1.4 times the
28,000 minimum, and the best-option rule takes it. The fallback-read bound
(`longitudinal_incremental_common.fallback_bound`) is far below 0.1 SE at this size (X19 S1 found
it below 0.1 SE from 6,000 at two folds); the design test asserts it.

**Calibration replications: 6,000 (review2 m4; parent decision).** The family pass probability
over the nine cells, as the independent product, is 0.80 at 3,600, **0.94920** at 4,800 and
**0.98785** at 6,000 (`_x46/review2/fam2.log`). The effective product, which counts the D-LTMLE and
D-SDR pairs once, is 0.95009 and 0.98792. Rev 2 chose 4,800, where the independent product misses
0.95 and the effective one clears it by 1e-4, both at point readings. At 6,000 every cell passes
with probability at least 0.993 (M) and 0.995 (I x2). The binding cells rest on small pilots. At
one Monte Carlo SE from the reading, a cell's pass probability at 6,000 is 0.749 (M, true ratio
1.039) and 0.291 (I x2, true ratio 0.948); at 4,800 it is 0.629 and 0.210 (`fam2.log`). So the
design test reports the predictive family probability (rule 7). Replications do not rescue a true
M ratio of 1.04. So the implementer also pilots law M with 2,000 more samples (about 0.4 CPU-h,
`pilot3.py M 8000 2000`) before the declaration. The M reading moved between batches, 1.065 on the
first 600 samples and 1.006 on the next 1,400 (`pilot3_g01_M_8000.log`, `pilot3_g01b_M_8000.log`).
If the pooled 4,000-sample reading puts the M cell's predictive pass below 0.90, the implementer
reports to the parent before the declaration; the count does not shrink and the cell does not
move after a verdict.

**The repeat-increment cell (rev 2.1).** From the 2,000 paired S pilot samples at 8,000
(`_x46/rem21/increment.py`, `increment.log`): the horizon-3 increment is +0.0094 with a paired
bootstrap SE of 0.0041, so at 6,000 replications its SE is about 0.0024. The gate (99% upper
endpoint below 0.03) passes with probability 1.000 at the reading and 0.999 predictively. It
passes with 0.999 at a true increment of 0.015 and 0.949 at 0.02. The control (median SE times 1.05)
reads +0.062 and fails the gate with probability 1.000. The ceiling 0.03 is about 1.5 times the
pilot's 99% upper end (0.0206). By the bound in 5.2 it corresponds to a combined displacement and
split-noise share of about 6%, against about 1.5% on the pilot. At horizon 2 the same statistic
reads +0.0014 (SE 0.0010).

**Band cells.** The pilot joint coverage of `psi_med +- c sigma_med`, with `c` the 95% max-|z|
quantile under the pilot's correlation of the z statistics, is 0.948 (D, mcse 0.004), 0.952 (I,
0.009), 0.951 (S, 0.005) and 0.949 (C, 0.006). Rev 1's claim that a band with true joint coverage in
[0.930, 0.970] passes with probability at least 0.95 was wrong (review m2): at 3,600 rows the
pass probability is 0.363 at 0.930, 0.802 at 0.935 and 0.982 at 0.940, and at least 0.95 only from
about 0.939 to 0.968. At 4,800 rows the interval is narrower, so the region widens: 0.492 at 0.930, 0.914 at
0.935, 0.998 at 0.940, 0.968 at 0.970. At the declared 6,000 rows: 0.631 at 0.930, 0.971 at 0.935,
1.000 from 0.940 to 0.960, and 0.991 at 0.970 (`_x46/rem21/band6000.log`); above 0.99 at every
pilot coverage. The shipped band uses the median of per-draw multiplier
critical values from 1,000 draws, not the oracle `c`, and X25's clustered band read 0.933 for that
reason (`clustered_crossfit_ltmle.py`, module docstring). So the design test recomputes each band's
joint coverage from the smoke's own `c_med`, and a label whose pass probability falls below 0.90
is declared with that probability stated and its owner (`band-finite-sample`) named before the
run; its size is not raised to buy a pass. The pointwise controls cover jointly 0.83 (D), 0.84 (I),
0.73 (S) and 0.88 (C), so each control fails with power about 1. Under rev 2's uncentred M design
the pointwise pair covered 0.940 to 0.948 in the pilots (`rule3.log`; rev 2 wrote 0.954, which is the
band's coverage, review2 m6), so its control had no power. With the centred duration term the pair
covers 0.9025 and the control fails with power 1.000 at 6,000 rows; the M band is declared (5.1, 5.2).

**Primary and ladder.** The worst primary row is I's x2 contrast at 0.954; every other row passes
at 0.99 or more. The ladder's positive rungs (8,000 and 32,000) read biases near 0.02 SD; with 800
replications per rung the slope's 99% interval half-width is about 0.03, so the slope gate passes
with probability near 1 at a true slope of -0.5. The design test computes both from the smoke.

**The design test** (`tests/unit/test_longitudinal_repeated_crossfit_design.py`) pins: the
readings table (committed as `tests/diagnostics/x46_sizing/reading.csv`, with the pilot driver as
`run.py`, mirroring `tests/diagnostics/x19_sizing/`); every number of this section from it; the
law truths, including the centred M intercept `b0 + M_STAR b1` and `M_STAR` itself from the exact
curves; the `g_bounds` non-binding check for laws D, S, C and I (review2 check 4: the minimum
cumulative product is 0.0352 on law D and 0.0401 over the three-node conditionals of the incremental oracle that laws S, C and I share, `_x46/review2/gb.log`, `gbS.log`); the
fallback bound for law I; the joint-coverage control power for each band label, M included; the
`repeat_increment` pass and control power (rule 6); a nonzero split spread on the law-I stability
name (5.2); the predictive probabilities (rule 7); and that the rule binds (2,000 fails for every
law; 3,600 and 4,800 calibration replications fail the independent family rule).
### 5.5 Comparator

None. The pinned `lmtp` 1.5.4 (`tests/studies/canonical_ltmle_crossfit.py:32-35`) and `npcausal`
runners accept a supplied fold list through the repository's adapters
(`tests/canonical/lmtp_crossfit_adapter.R:80-171`, `tests/canonical/npcausal_ipsi_adapter.R:5-8`).
Per-draw parity with them is therefore the existing evidence of `canonical-ltmle-crossfit`,
`longitudinal-sdr` and `longitudinal-incremental` for any fold draw. Neither adapter passes a
repeat or aggregation option, and I did not audit the pinned packages for one; the implementer
greps the pinned tarballs before the declaration and records the result on the page. Running them
once per draw and applying this package's median would compare the aggregation with itself, so it
is not acceptance evidence. DoubleML aggregates DML models (2.5 context), not these estimators. The
study writes the zero-row equivalence artifact and the page states the absence.

### 5.6 Declared red-cell reading (declared before the run)

AGENT-BRIEF "Reading a red calibration row": a red calibration or band row is finite-sample only
when its SE-ratio 99% interval contains 1, its coverage is consistent with 0.95, and the diagnosis
finds no defect. Diagnosis compares the same cell's single-draw `one_repeat_control` rows (the
draw-0 estimate and SE, recorded in every calibration replicate as extra columns) with the median
rows. A red median row whose draw-0 row is green is a defect suspect in the repeat layer. A red
median row whose draw-0 row is equally red is a single-draw suspect, and it **still** has to pass
the three conditions: if it does not, it is a defect suspect, diagnosed and fixed (in whichever
layer holds the defect) or shown to be finite-sample by the diagnosis, and never parked on an
owner row (review m10). A red control (passes when it should fail) is a design defect and is fixed
before any rerun. A band cell whose pass probability the design test declared below 0.90 (5.4) is
read the same way; its declared probability is stated beside the verdict. Margins, sizes and laws
never move after a verdict.

**The `repeat_increment` cell (rev 2.1).** A green cell says the repeat layer's own finite-sample
conservativeness at survival horizon 3 is below 0.03 on the SE-ratio scale; the page reports the
reading and its two parts (5.2), with the horizon-3 single-draw and median calibration readings
beside it. A red cell (upper endpoint at or above 0.03) is a defect suspect in the repeat layer:
the increment is a paired statistic on the same fits, so no single-draw property enters it. The
diagnosis splits it into its SE part and its spread part, as `increment.py` does, and compares the
SE part with the published displacement share. It is fixed in the repeat layer, or shown
finite-sample by that diagnosis, and never parked on an owner row. A red control (the inflated SE
passes) is a design defect, fixed before any rerun. The horizon-3 single-draw conservativeness
itself is not an X46 cell. It is reported, and the parent's owner row holds it (section 9).

**Rev 2.2: the complete declared reading** is `RED_CELL_POLICY` in
`tests/studies/longitudinal_repeated_crossfit_properties.py` (design review MA3), with owner
**`X46-finite-sample`**. It adds four readings to the above. (a) A red calibration row whose SE-ratio
interval excludes 1, the most probable red mode, stays a defect suspect until the diagnosis reads a
draw-0 row off by the same amount, a displacement share below 0.01, agreement with the pilot within
its Monte Carlo error, and the 4.2/4.3 witnesses passing at the run commit; it is then reported
with the owner as a single-draw finite-sample shortfall. (b) A red `ipsi_primary` row is read
against the `calibration_i` median and draw-0 rows and the pilot bias. (c) A red `root_n_rate` row
is read against the per-rung rows and the pilot segment slope (-0.587); the 2,000 rung cannot fail
at 800 replications (the shared control rule's two regions cover every count) and is not
evidence. A red `repeat_stability` row is a repeat-layer defect suspect, as is a one-draw split
variance at or below the 1e-8 floor. (d) A recorded fitting failure costs one replicate; a cell
whose fit set lost more than floor(0.01 R) is red (MA2). `PASS_PROBABILITIES` declares each gated
cell's predictive pass probability, read beside its verdict: the nine calibration cells pass
jointly with probability **0.98 at the reading and 0.55 predictively** (correlated pilot errors,
MA4); bands 0.99-1.00; increment 0.96; stability 1.00; spread slopes 0.87 and 0.86.

### 5.7 Phases and where they run

| phase | R? | where |
| --- | --- | --- |
| design test, smoke (`--replicates 20`), declaration | no | cloud |
| primary, one invocation per law | no | cloud, saved per law |
| properties, one invocation per family; law I's calibration family split into five saved chunks of 1,200 | no | cloud, saved per part; `--skip-properties` reuses committed property artifacts for the final assembly |

**Approval to run in the cloud (review m8).** HANDOFF section 1 lets a cloud session run a study when
"the local thread has been unavailable for longer than the study's budget, or the user asks". Eric
asked the cloud threads on 2026-10-14 to run Python-only study parts themselves where feasible,
claimed in TRACKER first. That request satisfies condition 1. Condition 2 does not apply (the
study is Python only, no Docker image). Condition 3 holds: every part fits 4 vCPU and 16 GB (the
largest worker, an `IPSI` fit at n = 80,000, peaks at 825 MB, 3.3 GB at 4 workers), runs in the background, and
writes its own artifact before the next part starts. Rev 2.2: a reclaimed container loses its disk, so "at most one
part" holds only with the checkpoint push of `_x46/run/RUNBOOK.md` (design review MA1): the run uses a frozen pushed
declaration commit, a venv built from `uv.lock`, and a push of every finished replicate to the plans branch
`x46-checkpoints` every 15 minutes, so a reclaim costs at most 15 minutes of fits. Condition 4 holds: the manifest records Python module hashes, which no test gates, and no
container or R-runner hash. The session claims the run in TRACKER's study queue, with itself named
as the executor, before it starts. Nothing goes to the local queue unless the cloud run is
interrupted for longer than a part's budget.

If `tests/canonical/regenerate.py` cannot run one family alone, the property module exposes a
`--family` switch (and, for law I's calibration family, a `--chunk k/K` switch) that writes a part
file, and an assembly step merges the parts in declared order.

### 5.8 Budget (measured on this machine, 4 vCPU, single-threaded BLAS)

**Rev 2.2 (current), law I at n = 80,000.** Probe medians (`X46-progress.md`; law I 39.9 s CPU per
three-draw fit with band, peak 825 MB per worker):

| part | CPU-h | wall at 4 workers |
| --- | --- | --- |
| primary (1,600) | 2.3 | 0.6 h |
| calibration_d / _s / _c / _m (6,000 each) | 3.1 / 2.0 / 2.6 / 1.1 | 0.8 / 0.5 / 0.6 / 0.3 h |
| calibration_i (6,000; five chunks of 1,200) | 66.5 | 16.6 h (3.3-5.3 h per chunk) |
| ipsi_primary (1,600) | 17.7 | 4.4 h |
| rate_2000 / 8000 / 32000 (800 each) | 2.3 total | 0.6 h |
| stability_d / stability_i (400) | 0.3 / 5.9 | 0.1 / 1.5 h |
| **total** | **about 104** | **26-40 h** (the 70,000 pilot ran 900-1,600 s per 100 fits, so law I can run 60% slower than its median) |

104 CPU-h exceeds the 85 CPU-h report threshold; the parent ruled that threshold is not a cap
(2026-10-15). The rev 2.1 budget below is kept for its derivation.

**Rev 2.1 (superseded), law I at n = 40,000.**

CPU seconds per draw-fit, medians from the rev 2 pilots (`_x46/rem/pilot3_*.log`, `pilot_I_40000.log`):
`LTMLE` law D 0.06 (2,000) and 0.18 (8,000); `SDR` law D 0.12 and 0.39; M 0.22; S 0.38; C 0.34
(all at 8,000); `IPSI` law I 6.45 at 40,000 (6.51 single-draw). The 32,000 ladder rung is
extrapolated at 4.2 times the 8,000 time (0.75 and 1.6 s). Peak memory of one law-I fit at 40,000:
324 MB (`mem_I.log`).

| phase | draw-fits | CPU-h |
| --- | --- | --- |
| primary, 1,600 x 3 draws per law | D 2,736 s, I 30,960 s, S 1,824 s, C 1,632 s, M 1,056 s | 10.6 |
| calibration, bands and the repeat increment, **6,000** x 3 draws, +10% for the multiplier bands | D 10,260 s, I 116,100 s, S 6,840 s, C 6,120 s, M 3,960 s (143,280 s; 157,608 s with the 10%) | 43.8 |
| repeat stability, 400 x 4 draw-fits | D 912 s, I 10,320 s | 3.1 |
| ladder, 800 x 3 draws at 2,000, 8,000, 32,000 | 7,440 s | 2.1 |
| sampling, law C (`sample_clustered`, about 0.5 s per replication: `pilot_C_8000.log` reads 0.91 s per fit with sampling against 0.34 s per draw without; review2 n6) | 7,600 replications, 3,800 s | 1.1 |
| law M pre-declaration pilot, 2,000 samples x 3 draws (review2 m4c) | about 1,300 s | 0.4 |
| **total** | | **about 61 CPU-h; plan for 70** |

The repeat-increment cell and the M band read the calibration fits, so they add no fits. Sampling
time of laws D, S, M and I was not measured; the smoke measures it and the projection includes it.
Law I is 46.9 CPU-h of the total (77%): primary 8.6, calibration 35.5 with the band share, stability
2.9. Its calibration family runs in five chunks of 1,200 replications (about 7.1 CPU-h, under 2 hours
of wall time each on 4 workers), so a reclaimed container loses at most one chunk. At 4 workers the
whole study is about 16 to 18 hours of wall time, run in saved parts (5.7): one part per law for the
primary, one per family for the properties. Rev 2's 51 CPU-h rose by 8.8 CPU-h for the 6,000
calibration count and by 1.5 CPU-h for the sampling and the M pilot. Rev 1's 12 CPU-h rested on
n = 2,000 and 3,600 replications everywhere. No size was lowered to save time. If the smoke
projects more than 85 CPU-hours, the implementer reports before the declaration; sizes never
shrink.

---

## 6. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/longitudinal-tmle.md` | a "Repeated fold draws" subsection: the rule, per-draw contrasts and transforms, the band rule, `covariance()` under the matrix rule and how its diagonal relates to the reported variances (2.8), the status precedence, the seeds (multiplier seed; `R = 1` learners still receive `random_state`, unlike the point engine), the diagnostics that describe draw 1, the refusals; under repeats `covariance(names)` is (3.14) for the selected vector, so its entries depend on the selection, and `covariance([name])` equals the reported variance exactly (review2 m2, m3); status precedence also runs on `contrast()`, `ratio()`, `rmst()`, `rmtl()`, `incidence_total()`, `covariance()` and the band (review2 m1); every per-draw refusal names its draw (review2 n4) |
| `docs/technical-reference/cv-tmle.md` (repeat rule at lines 125-145 on `300df99`) | extend to longitudinal fits; state the 2.3 reading of the median's expansion; state that the published (3.14) is a variance-form matrix rule (pp. C29-C30), that the per-name rule is its scalar case, and the even-`R` convention as a convention; record that point-treatment fits still refuse post-fit contrasts, `covariance()` and bands, and why (Q2); state that the longitudinal engine refuses the bootstrap with repeats while the point engine allows it (Q4); scope the refusal sentences at `:142-145` ("Repeated fits therefore refuse joint covariance and post-fit contrasts. They also refuse simultaneous bands") to point treatment (review2 m8); state that the even-`R` matrix is the mean of the two candidates with the central operator norms, not a matrix of median norm (review2 n1); cite the 2.3-2.4 argument as the justification and Corollary 3.3 as its DML analogue (review2 n2) |
| `docs/technical-reference/scope-and-refusals.md` | add the new longitudinal refusals of 1.2 in the longitudinal section. Rev 1 named rows 139 and 359; row 139 is the `repeats` row of the missing-outcome natural-course contracts table (`:124`) and row 359 the point-treatment repeats refusal, and neither changes (review m6). Row 359's "joint covariance ... after `repeats=`" stays true of point treatment and gains "point-treatment" in its wording |
| `docs/technical-reference/inference.md` | the band under repeats; the refusal sentences scoped to point treatment, at their `300df99` lines: `:92` ("A repeated fit refuses `covariance()` and `contrast()` altogether"), `:425` ("A repeated fit also refuses bands"; rev 2's `:414`), `:462` (the "more than one repeat" band row; rev 2's `:451`) and `:490` ("A repeated cross-fitted fit reports no covariance."; rev 2's `:479`, missing from rev 2, review2 m8). A grep of `docs/` for a repeat sentence that mentions covariance, contrasts or bands (`_x46/rem21/docs_grep.sh`, run from the repository root) finds only these, `cv-tmle.md:142-145`, `scope-and-refusals.md:359` and `user-guide/methods-learners.md:129-132`; the implementer re-runs it on the implementation base. The covariance-rule table at `:83` and the status table at `:186` gain the longitudinal rows (review m5, m6); `covariance()` under repeats (2.8): the matrix depends on the selection, and a one-name call equals the reported variance exactly (review2 m2, m3) |
| `docs/architecture-invariants.md` | leave the `median_estimates` row (`:159`) as it is, because precedence runs before it; add a row "a longitudinal parameter under repeats": `precedent_status` over the draws, then the median; update the "a longitudinal estimator" row (the replay recomputes status per draw) and the "a band" row (`:164`: `LTMLE._bands` and `_narrow_bands` use the median rule under repeats); the `constant_node_plugin` reason reads "in at least one draw" (review m5) |
| `docs/technical-reference/validation-methods.md:478-503` | draw 1 and `repeat_spread` apply to longitudinal results too (review m6) |
| `docs/technical-reference/evidence.md` | the instrument row for the repeated longitudinal estimands and what no instrument sees (the displacement share is not gated; `covariance()` has unit witnesses only) |
| `docs/technical-reference/index.md` (cross-fitting row, line 37) | add the new study |
| `docs/technical-reference/method-evidence/repeated-cross-fitted-longitudinal.md` | new, generated by `python -m tests.studies.evidence.document --slug longitudinal-repeated-crossfit`; lists the designs not covered by the study (Q7) and the per-law sizes with their pilot reasons. It also states, from the committed artifacts and beside the pilot values of 5.2: the survival horizon-3 risk difference's single-draw and median calibration readings (pilot: SE ratios 1.039 and 1.048, coverage 0.959 and 0.960, 2,000 samples at 8,000); why the S calibration cell is horizon 2; the `repeat_increment` reading per horizon with its SE and spread parts, and what theory says about it (5.2); and that the horizon-3 single-draw conservativeness has an owner outside X46 (review2 MA1) |
| `docs/technical-reference/method-evidence/repeated-cross-fitting.md` | the limitation row "The scientific scope is point treatment" links the new page |
| optional links | the limitation rows that say "does not validate repeated folds": `cross-fitted-end-of-study-longitudinal-tmle.md:222`, `cross-fitted-survival-curve-longitudinal-tmle.md:234`, `cross-fitted-categorical-longitudinal-tmle.md:190` link the new page (review m6) |
| `docs/technical-reference/method-evidence/validation-grid.md` and the red-cell ledger | generated rows |
| `docs/user-guide/methods-learners.md` (129-132, 247-248) | longitudinal fits accept `repeats`; the band refusal at 130-132 is scoped to point treatment; line 248's example of a point-only control changes |
| `docs/user-guide/longitudinal.md` | the option, with a short working example (review m6) |
| `docs/user-guide/results-assessment.md` (212-230) | repeat spread on a longitudinal result |
| `docs/references.md:217-223` | the Chernozhukov entry: locators pp. C29-C30 (Section 3.4 heading on C29; Definition 3.3, eqs. (3.13)-(3.14) and Corollary 3.3 on C30), the coordinatewise point, the operator-norm matrix median, and the longitudinal use. Its sentence that Corollary 3.3 holds "under the paper's DML assumptions" stays (review2 n2) |
| `docs/roadmap.md` | delete the B4 row (`221`) and the X46 details (`755-769`, ending before `### X16` at `771`). No other page links `#x46-...` at `300df99` (grep: only the B4 row itself). The roadmap row names `LTMLE` and `SDR`; X46 also covers `IPSI` (parent decision Q3), and the PR body says so |
| numpydoc | `LTMLE`, `SDR`, `IPSI` `repeats` parameter; `LongitudinalRepeat` fields under `Parameters`; `LongitudinalResult` `repeats` field; `CrossFitting.repeats`; `covariance()` |

Then `python -m tests.prose`, judge each finding, `python -m tests.prose --update`, and `nox -s docs`.

---

## 7. Order of work and dependencies

| step | work | gate |
| --- | --- | --- |
| 1 | branch from current main (at or after `300df99`, which carries X38 #297 and RM43 #298). X19's code is on main (#286, `abd883a`); X32a is not (see the merge-order rule below) | none |
| 2 | capture golden `R = 1` records at the implementation base (4.1): psi, SE, IC and fold digests, warnings, `describe()` text (with X38's `panel` line on the long-panel fit), score-row names | committed as a unit fixture |
| 3 | refactor `fit` into prefix, `_draws`, `_fit_draw`, `_aggregate` with `R = 1` only | the golden test, plus a **same-machine A/B**: a script fits every longitudinal study's primary scenario on a few fixed seeds at the base commit and at the refactor, on this machine, and compares every float at `rtol=0` and every digest and text by equality. In CI the golden test reads `rtol=1e-12`. Rev 1 named `replay_committed replay ... --rtol 0`; `replay` takes no `--rtol` (`tests/canonical/replay_committed.py:216-233`) and the committed rows were produced on Windows (its docstring records 1.7e-15 differences), so it cannot give a bit-exact check here (review m7) |
| 4 | `repeats`, aggregation, transforms, covariance, bands, result API, refusals | 4.1-4.2 |
| 5 | consumers: validation, truncation curve, assessment, serialization, `CausalStudy` (`_estimate_longitudinal`, `_narrow_bands`) | 4.2, 4.4 |
| 6 | mutation controls M1-M16 | each turns its test red |
| 7 | the law-M pre-declaration pilot (2,000 more samples, 0.4 CPU-h; 5.4), then study modules, design test (5.4), smoke, declaration, cloud run in parts (5.7). Declare the I and S cells only after X19's S1 and S2 verdicts settle (TRACKER queue items 9a and 9b): those runs can still change `IPSI` or the helpers that laws I and S reuse (review m9) | 5 |
| 8 | docs, prose ledger, roadmap edit, fast suite, `nox -s docs` | CLAUDE.md handoff |

The X46 PR's CI stays red until X19 S1 lands, as every PR's does (TRACKER row 12: main's
runner-parity test needs that study's `manifest.json`).

**Merge-order rule with X32a (review M3).** X32a (cloud hk5ncx) adds a repeated-outcome
declaration through the existing `outcome=` argument, its horizon handling in `fit`, and result
members. It is not on main at `300df99`. Whichever of X46 and X32a merges **second** adds repeat
handling or an explicit refusal for the other's surface:

| X46 merges second | X32a merges second |
| --- | --- |
| X46 merges main, adds a data-declaration row for the repeated outcome to the registry (4.4), and handles it per draw with a witness (`test_each_draw_reproduces_a_single_draw_fit` on a repeated-outcome fit, plus the median of its horizon curve). If a part of X32a's result surface cannot be combined per draw, that part refuses `repeats > 1` by name: `repeats above 1 is not combined with {surface} yet. {reason}. Fit with repeats=1.` | X32a's PR adds the registry row for its declaration and every new result member, each with a repeated-fit witness or that refusal. X46's registry test fails X32a's CI until it does |

The rule goes into both rows' progress files and into TRACKER's log when this plan is accepted, so
the X32a session sees it.

Merge-conflict risk (`TRACKER.md` at this session):

| row | status | shared files | risk |
| --- | --- | --- | --- |
| X32a repeated-outcome curves | implementing, fourth declaration; property phase running | `estimator.py` (`fit`, `seed_carried`, horizons, result API), `sequential.py` | high. Governed by the merge-order rule |
| X19 IPSI part a | code merged; S1 running (queue 9a), S2 held (9b) | the incremental test helpers laws I and S reuse | medium. Declaration waits on its verdicts (step 7) |
| X33 fitting options d, e, j | implementing, waiting on X22 | `LTMLE.__init__`, `sequential.py` | medium. The registry test (4.4) forces a repeat witness for each new keyword |
| X14 hazard and monotone survival | implementing | `estimator.py` survival path, `curve()` | medium. Its curve views enter the registry through the result-surface table |
| X22 targeting options | waits on X32 | `LTMLE` targeting | medium, later |
| X39 three to five decisions | not started | studies only | low |

X38 merged (#297) before this revision; its long-panel container enters through the registry's data-declaration table (4.4). RM43 (#298) changed the point bootstrap licence, which only the Q4 sentence reads. No dependency on X39-X45.

---

## 8. Open questions, each with a recommended answer

| # | question | answer (rev 2) |
| --- | --- | --- |
| Q1 | Does the published Section 3.4 state the rule as `docs/references.md` records it, and does it define a vector or matrix median? | **Settled** by the coordinator's first-hand read (section 0): pp. C29-C30; coordinatewise point; variance-form (3.14) with the matrix of median operator norm; Corollary 3.3 for fixed S. `covariance()` ships under it (2.8). No docs gate on the source remains |
| Q2 | Lift the point-treatment refusals of `contrast()`, `ratio()` and bands under repeats? | **No** (parent decision). X46 stays longitudinal-only; `cv-tmle.md` states the asymmetry and its reason. The point engine also keeps refusing `covariance()` under repeats, although the published (3.14) now gives a matrix rule (2.8); that is a candidate for the same future point-treatment row, recorded here and not planned. A future point-treatment row would need the B1 fix on the point `_narrow_bands` route and a full regeneration plus a `replay_committed relabel` identity check, since `regenerate.py` has no property-only mode (`regenerate.py:767-789`; review m13). Not planned here |
| Q3 | Include `IPSI`? | **Yes**, with law I re-sized by the pilot rule (5.1, 5.4) |
| Q4 | Bootstrap with `repeats > 1`? | Refuse (1.2), and state the asymmetry on the page: the point engine allows the bootstrap with repeats, as a diagnostic (`tmle.py:465-474`, `1626-1628`; RM43) |
| Q5 | Which `R` does the study use? | 3, matching the point-treatment row. Odd, so no even-`R` convention enters a gated cell; even `R` stays allowed (section 0) |
| Q6 | Status precedence changes an invariant. Accept? | Yes, with the complete invariant edit (section 6, review m5) |
| Q7 | Compositions outside the study laws? | Ship with each single-draw status. Weights, competing risks, MTP numerators, known mechanisms and few-cluster `reference_df` (minimum over draws) all compose per draw. The new page lists them as not covered by this study |
| Q8 | The roadmap sentence "the median does not inherit an ordinary influence function" | Keep the decision; the docs state it as finite-sample, not asymptotic at fixed `R` (2.3) |
| Q9 (new) | The `covariance()` diagonal can differ from the reported variances (2.8, option A). Accept? | Yes: per-name intervals must not depend on which other names a fit reports, and both readings are consistent for the same limit by the 2.3-2.4 argument (Corollary 3.3 is the DML analogue). The matrix itself depends on the selection, and a one-name call equals the reported variance bit for bit (rev 2.1). The docstring and `inference.md` say so, and say which number each consumer reads |

---
## 9. Remediation log

### Rev 1 to rev 2

Review: `X46-plan-review.md` (Opus high, 2026-10-14). Parent decisions applied as given. One later
coordinator message (2026-10-14) added a first-hand read of the published pp. C29-C30, which
supersedes the M4 decision on `covariance()`; its effect is logged under M4.

| finding | severity | what changed in rev 2 (or why not) | where |
| --- | --- | --- | --- |
| B1 `CausalStudy._narrow_bands` rebuilds the band from the central-draw curve | blocker | `study.py` is in the code table. `_estimate_longitudinal` narrows every `repeats[r].estimates`; `_narrow_bands` uses `median_bands` over the narrowed per-draw family with the recorded multiplier seed when `n_repeats > 1`. New witness `test_causal_study_band_under_repeats_uses_the_median_rule` (gap from `simultaneous_bands` asserted first) and mutation M10. The invariant row "a band" and `inference.md` change to match | 1.1, 3.1, 4.2, 4.3, 6 |
| M1 `contrast(transform=)` would mix scales and drop the map; SDR `ratio()` checks the median level | major | Theoretically correct option taken (parent): `median_estimates` combines a transformed estimate on its inference scale (median and (3.14) on the `T` scale, `psi = T.inverse(t_med)`, `transform` kept); a draw where `T` is undefined raises a draw-named `ValueError` (text in 1.2); `refuse_sdr_scale` runs per draw with a draw-named `CapabilityError` (text in 1.2). Witnesses at even `R = 4` with a logit transform; mutations M11, M12 | 1.1, 1.2, 2.3, 2.5, 3.1, 4.2, 4.3 |
| M2 law I at n = 2,000 is red for single-draw reasons | major | Every law is now sized by a computed pilot rule (X19's declared projection, X46's replication counts) from pilots run for this revision; the readings are the X46 estimator itself (three draws combined by the shipped `median_estimates`). Law I re-sized from 2,000 to **40,000** (rule minimum 28,000 from the 8,000 readings; direct reading at 40,000: contrast bias -0.091 and +0.103 SD, SE ratios 0.995 and 0.976). Laws S and C piloted the same way and set at 8,000 (C at 2,000 had a -0.17 SD contrast bias and SE ratio 1.08); laws D and M too, because the median's interval is 4-12% conservative at 2,000 on every law. Calibration replications 3,600 -> 4,800 by the family rule. Budget redone from measured timings: about 51 CPU-h (plan 60), law I 40 of it. Sizes were never shrunk. Not declared, because their single-draw reading fails before declaration: the S horizon-3 calibration cell (single-draw SE ratio 1.04; horizon 2 takes its place) and the M band (its pointwise control has no power). [Corrected in rev 2.1: the horizon-3 cell fails on its **median** reading (1.048, pass 0.30 at 4,800); its single-draw reading (1.039) would pass with probability 0.64. The M band is declared in rev 2.1 with a centred duration term. Review2 MA1, m6.] Law D's `g_bounds` moved from 1e-8 to the shipped 0.01 after one catastrophic draw in 3,000 | 5.1, 5.2, 5.4, 5.8 |
| M3 the registry does not force consumers to handle repeats | major | Five introspected tables: estimator keywords, the `LongitudinalResult` surface (fields and public members), longitudinal capability rows and sensitivity routes, data declarations, and the fields `CausalStudy._estimate_longitudinal` changes. Every named test is checked to exist. Missing tests are listed as created by X46. The X32a merge-order rule (whichever merges second adds handling or a named refusal for the other's surface) is in the order-of-work section | 4.4, 7 |
| M4 the Q1 source gate is unmet; even-`R` forms differ | major | Superseded by the coordinator's first-hand read (pp. C29-C30). Locators updated everywhere to pp. C29-C30. The published (3.14) is a variance-form **matrix** rule, so: the shipped per-name rule is its scalar case (no even-`R` disagreement with the published form; the standard-error form belongs to the AER P&P text and arXiv v4); the even-`R` "mean of two central" convention is stated as an implementation convention beyond the paper's wording, kept identical to the shipped code; even `R` stays allowed in both families. `covariance()` is **no longer refused**: it ships under the operator-norm median of the candidates `Sigma_r + d_r d_r'`, with the per-name variances kept as the scalar rule (option A, reasons in 2.8). New witnesses, mutations M13 and M14, and Q9. The "outstanding docs gate" of the first rev 2 draft is dropped | 0, 1.1, 1.2, 2.5, 2.8, 3.1, 4.2, 4.3, 6, 8 |
| m1 band containment is not a guarantee | minor | Reworded: it holds when `c_med >= z`, which `multiplier_critical_value` does not guarantee; the witness asserts it on its fixture only | 2.5, 4.2 |
| m2 band pass-probability claim wrong | minor | Rev 1's sentence is replaced by computed pass probabilities (0.363 at 0.930 and 3,600 rows, as the review found; 0.492 at 4,800) and the pilot joint coverages (0.948-0.952). The design test recomputes them from the smoke's `c_med`; a band label below 0.90 is declared with its probability and owner before the run, never resized | 5.4 |
| m3 compute nine-cell, primary and ladder pass probabilities | minor | The design test computes the family pass probability over every calibration cell, the primary bias pass probability per row, and the ladder pass probabilities, from the pilot readings and then from the smoke; the plan states the pilot values | 5.4 |
| m4 two witnesses can vanish | minor | (a) `>=` always, `>` only after the fixture is checked; (b) the paired-covariance witness uses `treat_if_l2` vs `never` (correlation 0.653) with a declared relative gap floor of 0.25 | 2.4, 4.2 |
| m5 invariant change incomplete | minor | The `median_estimates` row stays; new row for a longitudinal parameter under repeats; the "a longitudinal estimator" and "a band" rows and `inference.md:186` change; the `constant_node_plugin` reason reads "in at least one draw" | 2.6, 6 |
| m6 docs list incomplete | minor | Added `validation-methods.md:478-503`, `inference.md` refusal sentences, `user-guide/longitudinal.md`, the optional study limitation links; replaced the wrong `scope-and-refusals.md` row 139; the two `test_causal_study.py` tests | 4.4, 6 |
| m7 locators and the replay step | minor | `multiplier_critical_value` at `multiplier.py:262-330`; the point-only comment count becomes 15 (the tuple holds 16 today); step 3 uses a same-machine A/B (`rtol=0` locally, `1e-12` in CI) in place of the nonexistent `replay --rtol 0` | 2.5, 3.1, 7 |
| m8 where the study runs | minor | Eric asked cloud threads on 2026-10-14 to run Python-only study parts themselves where feasible, claimed in TRACKER first. That satisfies HANDOFF section 1 condition 1 ("or the user asks"); conditions 2-4 hold (Python only, parts resume, no machine-specific gated hash). Recorded in 5.7 | 5.7 |
| m9 sequencing | minor | The dependency is X32a (merge-order rule), not X19's code (merged). The I and S cells are declared only after X19's S1 and S2 verdicts settle; the PR's CI stays red until X19 S1 lands | 7 |
| m10 red-cell reading | minor | A red median row whose draw-0 row is equally red still must pass the brief's three conditions; otherwise it is a defect suspect, diagnosed and fixed or shown finite-sample, never parked on an owner row | 5.6 |
| m11 seeds under `random_state=None` | minor | One recorded multiplier seed for all draws; fresh concrete seeds per draw reach folds and learners at `R > 1`; `R = 1` unchanged (learners receive `None`), and the docs state the difference from the point engine. New witness | 1.1, 4.1, 6 |
| m12 the ladder's smallest rung | minor | The smallest rung is a control, as the shared convention files it | 5.2 |
| m13 if Q2 is taken | minor | Q2 is not taken (parent). Recorded in Q2 for a future point-treatment row | 8 |
| n1 `LongitudinalRepeat.psi` | nit | Renamed `estimates`, holding each draw's full estimate mapping with curves | 1.1 |
| n2 arXiv theorem pages | nit | Theorems 3.1-3.2 on pp. 26-27 | 0, 2.3 |
| Q1-Q8 answers | - | Applied as the review answered, with the parent's Q2 and Q3 decisions; Q1 settled by the first-hand read; Q9 added for the covariance diagonal | 8 |

### Rev 2 to rev 2.1

Review: `X46-plan-review-rev2.md` (Opus high, 2026-10-14; verdict "amend then implement"; probes in
`_x46/review2/`). Parent decisions applied as given: MA1 by a declared repeat-increment cell with
horizon 2 kept; the M band declared with a centred duration term; 6,000 calibration replications;
a named law-I stability contrast; status precedence on every per-draw route; an exact one-name
covariance identity through the shared helper; re-anchoring to `300df99`; the remaining minors
and nits fixed where cheap. Rev 2.1 computations: `_x46/rem21/`.

| finding | severity | what changed in rev 2.1 (or why not) | where |
| --- | --- | --- | --- |
| MA1 the S calibration cell moved to horizon 2 for a wrong "single-draw" reason, and horizon 2 hides the repeat layer | major | (1) The rationale is corrected with the measured numbers: at horizon 3 and n = 8,000 the single-draw SE ratio is 1.039 (pass 0.636 at 4,800, 0.756 at 6,000) and the median's is 1.048 (pass 0.302, 0.391); the median reading is what fails, and about a fifth of its excess is the repeat layer. Rule 4 now chooses cells by the median reading. (2) Horizon 2 stays the calibration cell. A declared `repeat_increment` cell at horizon 3 gates the paired difference "median SE ratio minus draw-0 SE ratio" on the same S calibration fits (no extra fit): 99% upper endpoint below 0.03; pilot +0.0094, SE 0.0024 at 6,000, pass 1.000 (predictive 0.999, 0.949 at a true 0.02); control `inflated_se_control` (median SE x 1.05) fails with power 1.000 (`_x46/rem21/increment.log`). Declared reading in 5.6. (3) Theory stated: the increment is the (3.14) finite-sample split adjustment, which adds the displacement and never credits the median's smaller split noise; on the pilot +0.0025 is the SE part and +0.0066 the spread part; both are of the order of the split-noise share, `o_P(1)` relative to `Var D*` by 2.3-2.4, so the increment vanishes as `n` grows; it is reported per horizon on the new page, not hidden. (4) The horizon-3 single-draw and median readings go on the new evidence page. (5) The single-draw conservativeness gets a TRACKER owner row (text below) | 5.2, 5.3, 5.4, 5.6, 6, 9 |
| m1 status precedence missing on the per-draw consumers | minor | `median_derived`, `median_covariance` and `median_bands` re-stamp each per-draw result with `precedent_status` before combining; stored per-draw estimates are not re-stamped. `test_status_is_the_precedent_of_the_draws` now runs `contrast()`, `ratio()` and `covariance()` on a mixed-status fit; mutation M16 | 1.1, 2.6, 3.1, 4.2, 4.3 |
| m2 `covariance(names)` depends on the selection | minor | Stated in 1.1, 2.8, the docstring, `longitudinal-tmle.md` and `inference.md`; `estimate_covariance`'s one-draw sentence is not inherited. `test_covariance_can_differ_from_the_reported_diagonal` adds two selections sharing a name, gap asserted first | 1.1, 2.8, 3.1, 4.2, 6 |
| m3 the one-name identity is false in the last bits | minor | Parent decision: no tolerance. The one-name call routes through the private `_median_adjusted_variance` that `median_estimates` uses, so the identity is exact by construction. The witness uses `==` after asserting that the matrix route differs in the last bits on its fixture. M14 retargeted to the several-name route; new M15 (one-name call takes the matrix route) | 1.1, 2.8, 3.1, 4.2, 4.3 |
| m4 the 4,800 family probability sits on the threshold and ignores pilot error | minor | Calibration replications 4,800 -> **6,000** (parent): independent product 0.98785, effective 0.98792, every cell at least 0.993. Rule 3 reads the independent product. Rule 7 adds predictive pass probabilities. The law-M pilot gains 2,000 samples before the declaration (0.4 CPU-h). Budget recomputed | 5.2, 5.4, 5.8, 7 |
| m5 the law-I stability cell needs a split-dependent name | minor | The law-I cell reads `ate_regimen[odds x2 vs natural course]`. New probe (`_x46/rem21/stability_I40000.py`, one fixed sample at 40,000, 120 trials): ratio 0.769, 99% [0.630, 0.927]; projected upper end 0.852 at 400 trials, power 1.000. `odds x0.5` reads 0.626 [0.504, 0.750]; the natural course has zero split spread and is excluded. The design test asserts a nonzero split spread on each stability name. Law D keeps its names (0.648 and 0.618 at 120 trials) | 5.2, 5.3, 5.4 |
| m6 the M band can have a powered control | minor | Law M's working model uses `duration - M_STAR`, `M_STAR` = 1.2304 from the exact curves (pilot 1.2274); exact correlation 0, pilot 0.007. The slope cell is unchanged; the intercept truth is `b0 + M_STAR b1` = 0.484322, exact. The M band is declared with `pointwise_joint_control`: pointwise joint 0.9025, control power 1.000 at 6,000 rows; `declared_msm` takes the shifted durations directly. The 5.4 range is corrected to 0.940-0.948 | 5.1, 5.2, 5.4 |
| m7 main moved (X38, RM43) | minor | Every code anchor re-mapped to `300df99` through the diff (`_x46/rem21/reanchor.py`, 62 changes) and the moved symbols re-read; docs anchors re-read by hand. `LongitudinalConfig.panel` noted; the golden record is captured at the new base with a long-panel fit. The registry's data-declaration table gains the long-panel containers (`from_long_panel`, the `LongPanel` design) with `test_long_panel_repeats_reproduce_the_wide_fit`. The Q4 sentence reads "the point engine allows the bootstrap with repeats, as a diagnostic". `serialize.py`'s `cloudpickle` writer needs no change to "persist `repeats` and `multiplier_seed`" | header, 1.1, 1.2, 4.1, 4.4, 6, 7, 8 |
| m8 `inference.md:479` missing from the docs list | minor | Added at its `300df99` line `:490`, with `:425` and `:462` (rev 2's `:414`, `:451`), `cv-tmle.md:142-145` and `methods-learners.md:129-132`. A grep for any other repeat sentence about covariance, contrasts or bands found no more; the command is `_x46/rem21/docs_grep.sh`, named in section 6 for the implementer | 6 |
| n1 the even-`R` matrix need not have the median norm | nit | Docstring wording: "the mean of the two candidates with the central operator norms" | 1.1, 2.8, 3.1, 6 |
| n2 Corollary 3.3 is the DML analogue, not the licence | nit | 2.3 and 2.8 reason (4) cite the plan's own argument and name the corollary as the analogue | 2.3, 2.8, 6 |
| n3 inconsistent numbers | nit | "2,000 samples" at horizon 3; the I x2 3,600 value is 0.917 (`rule3.log`) with `family.log`'s 0.921 explained. TRACKER line 134 cites "section 8" for the open items, which are in section 9: the parent corrects it | 5.2, 5.4 |
| n4 only the transform refusal names the draw | nit | One wrapper in `median_derived` re-raises every per-draw refusal as `draw {r} of {R}: {message}` with the original type | 1.2, 3.1 |
| n5 X19's sizing helpers exist only on its branch | nit | The X46 design test owns copies of `projected` and `bias_pass_probability` | 5.4 |
| n6 budget arithmetic; sampling time excluded | nit | Law C's sampling (about 1.1 CPU-h at 7,600 replications) is a budget row; the other laws' sampling is measured in the smoke | 5.8 |
| n7 the cloud-run request has no primary TRACKER record | nit | Not a plan change: the parent records the message id or a quotation of Eric's 2026-10-14 request in TRACKER's log | 5.7 (unchanged) |
| n8 the transform witness needs a tolerance | nit | `rtol=1e-12` on the interval comparison | 4.2 |
| check 4: laws S, C, I under `G_BOUNDS = (0.01, 1)` | review row check | The design test's non-binding assertion covers laws D, S, C and I | 5.4 |

**Budget after rev 2.1.** About 61 CPU-h (plan for 70; report above 85): primary 10.6, calibration
with bands and the repeat increment 43.8, stability 3.1, ladder 2.1, law-C sampling 1.1, the law-M
pilot 0.4. Law I is 46.9 CPU-h (77%). Rev 2 was about 51 (plan 60).

### Rev 2.1 to rev 2.2 (2026-10-15, pre-queue design review `X46-design-review.md`)

| finding | change | section |
| --- | --- | --- |
| law I size | n = 80,000 (parent decision); budget about 104 CPU-h, 26-40 h wall | 5.1, 5.2, 5.4, 5.8 |
| MA1 resume across a reclaim | frozen pushed declaration commit, venv from `uv.lock`, checkpoints pushed to plans branch `x46-checkpoints`; `_x46/run/RUNBOOK.md` | 5.7 |
| MA2 failure accounting | a recorded failure costs one replicate; over floor(0.01 R) is red | 5.6 |
| MA3 red-cell reading | `RED_CELL_POLICY`, owner `X46-finite-sample` | 5.6 |
| MA4 joint predictive family | 0.55 at 6,000, declared; 6,000 kept | 5.6 |
| mi3 ladder | the 2,000 rung cannot fail; slopes carry the check (pass 0.98 at the reading, 0.87 predictive) | 5.6 |
| n1 band control rule | upper bound below 0.95 (shared rule) | 5.2 |

### Open items for the parent session

| item | why it is open |
| --- | --- |
| single-draw finding: law S (`LAW_D` survival oracle), `LTMLE` static arms, risk and risk difference at horizon 3 | single-draw SE ratio 1.04 at n = 2,000 (1,000 samples) and 1.039 at 8,000 (2,000 samples), coverage 0.957-0.964; conservative, not anti-conservative. Its owner is outside X46 (survival LTMLE). X46 declares no calibration cell there; it gates only the repeat increment (5.2). The parent adds the TRACKER owner row below (rev 2.1, review2 MA1) |
| single-draw note: law D with `g_bounds = (1e-8, 1)` | one catastrophic draw in 3,000 (seed 46100277, draw 0). The registered `canonical-ltmle-crossfit` and `longitudinal-sdr` runs use fixed fold seeds and did not meet it; their verdicts stand. Worth a line on their pages, decided by the parent |
| the median's conservativeness at n = 2,000 | a repeat-layer finite-sample property (SE ratio 1.04-1.12 on D, M, S, C at 2,000; under 1.5% above one draw at 8,000). Stated on the new page as a limitation; no gate at 2,000 |
| X32a merge-order rule | needs to reach the X32a session (hk5ncx) through TRACKER when the plan is accepted |

**TRACKER owner row (exact text; the parent adds it to the TRACKER table after row 25):**

```
| 25a | B4 | Owner `survival-ltmle-h3-finite-sample`: survival LTMLE horizon-3 single-draw conservativeness (found by the X46 pilots) | OPEN; reporting only, not a defect suspect. Law S (the `LAW_D` survival oracle of `tests/discrete_law_longitudinal_incremental.py`), cross-fitted `LTMLE`, static arms always and never, `CellMeans`, five folds, `g_bounds` (0.01, 1): the horizon-3 risk difference has single-draw SE ratio 1.039 (Monte Carlo SE 0.016) and coverage 0.959 at n = 8,000 (2,000 samples), and about 1.04 at n = 2,000 (1,000 samples). Conservative, not anti-conservative. Evidence: plans `_x46/review2/s_h3.log`, `_x46/rem/pilot3_g01{,b}_S_8000.csv.gz`, X46-plan.md sections 5.2 and 9. Next step, outside X46: compare the last-horizon influence-curve variance with the Monte Carlo SD of the single-draw estimator, and decide whether the registered survival rows need a limitation line. X46 gates only the repeat increment there (`repeat_increment`, ceiling 0.03) and reports both readings on its page | - | branch: none yet | |
```
