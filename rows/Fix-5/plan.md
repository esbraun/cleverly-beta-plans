# Fix-5 plan: heavy inverse weights (`X40-sdr-heavy-ratios`, `mtp-pricing-calibration`)

Rev 2, 2026-11-12. Planner: Opus (cloud thread "Fix heavy inverse-weight intervals", rjlmr8).
Code read at cleverly-tmle `1136744` (origin/main). Every `file:line` below is at that commit.
Rev 1 review: [plan-review.md](plan-review.md) (replan: 1 blocker, 4 major, 5 minor).

Probe scripts and outputs are in `rows/Fix-5/probes/`. Rev 1 probes keep their names
(`committed.py`, `varratio.py`, `kappa_b_quad*.py`, `kappa_p.py`, `k*.log`, `probe_ic_boot.py`,
`primary.parquet`, `property.parquet`, `fullrefit.py`, `fullrefit.parquet`, `probe_proj.py`,
`analyze.py`, `timing.py`). Rev 2 probes start `b1_` (section 2.6, probe 5). `b1_runall*.sh` ran
them from a scratch directory, so their paths need editing to rerun. `b1_diag_learners.parquet` came
from the first version of `b1_diag_learners.py` (the d3, d5 and depth-8 learners, with and without
gap features), and `b1_diag_learners2.parquet` from the saved version (the `Q_5 (1 - Q_5)`
variants). The routes labelled `exact` and `learned` in the parquet files are d3. Section 4.7 commits a
diagnostic that rebuilds every reading the docs cite. Probe compute for rev 2 is about 3.7
CPU-hours on 4 vCPU, 0.6 of it lost to a start with oversubscribed threads (section 2.7).

## Changes from rev 1

| finding | rev 2 |
| --- | --- |
| B1: a low-dispersion variance was rejected without a probe, and the refusal text was false | Probe 5 measured a change-of-measure sequential plug-in of `Var D` on the committed `tau5` draws (exact and learned ratio) and on law B `p4` (section 2.6). It removes the dispersion and the coupling: the SE's CV falls from 0.22–0.28 to 0.03–0.05, and on law P lowest-SE-quartile coverage rises from 0.70–0.80 to 0.94–1.00. On law B it is calibrated, with SE ratio 0.97 to 1.04. On five-node law P it errs wide, by an amount the variance learner sets: SE ratio 1.08–1.11 (depth 5), 1.21–1.25 (depth 3), and 1.34–1.39 on the learned ratio. **Fix-5 is replanned as this correction**, shipped as the named option `variance="policy_weighted"` on `LTMLE` and `SDR`. It gets its own registered study, `mtp-policy-variance`, and the tail-size twins become that study's large-n checks (sections 1, 3, 4, 6). The rev 1 refusal text is gone. The text for the default interval now states measured numbers (section 1). Tran et al. (2023) is cited from the first-hand reading in [sources.md](sources.md). The plan says what a Tran-type targeted variant needs before it can replace the plug-in (section 3.4). |
| M2: "unbiased on average" overstated; `ey[p4]` rows omitted | The rows are added to 2.1, and the reading is restated: the pricing and calibration cells show no bias, while the committed primary-learner `p4` rows read RMS 0.93 to 0.94. A fresh 300-draw probe of the same configuration reads Wald RMS 0.998 to 1.016 and the option 0.990 to 0.999 (2.6). The new study runs these rows at R = 1,000 with both variances (6.1). A jackknife needs 5,000 refits per draw, and a cross-fitted variance belongs to a different estimator, so neither is run (2.6, disagreement). |
| M3: G39 `tau5` relabelled supported at 0.04–0.11 of the rule | Dropped. The default Wald kind of `G39.ltmle.tau5` and `G39.sdr.tau5` stays experimental. Only the new kind `wald_policy` can be licensed, and only if its cells pass (7.3). The stated-limit alternative goes to Eric as open question 5, with the facts. |
| M4: classifier twin cannot validate `G24.mtp.in_sample` | `G24.mtp.in_sample` gets only a measured note on its Wald kind. The option's law-B cells run on the density route with the oracle hazard, the key `G24` reads, and they license `wald_policy` there with the learners named (7.3). The classifier twin is cited for `G39.*.tau2` only. |
| M5: "not SDR-specific" and the `X40` retirement contradict probe 4 | Added reporting cell `sdr_default_pseudo/p4_sdr__superlearner`: `SDR` under `p4` at n = 4,000 with the unclipped `SuperLearner` regression pseudo learner as the default builds it, R = 600 (6.1). The caveat in `longitudinal-tmle.md` stays, qualified to unprojected pseudo learners. If the cell confirms the shortfall, a new fix row (next free **Fix-9**) is filed at the rank of "interval below level on an output labelled supported", and `X40-sdr-heavy-ratios` stays open until that row closes (7.3, open question 1). |
| m6: page and test list | Added: `tests/unit/test_longitudinal_repeats.py:831-838`, `tests/unit/test_long_horizon_design.py:690-708`, `mtp-pricing.md:301`, `canonical_mtp_pricing.py:61`, `support_cases.py:2726-2747`, `red-cells.md:232-240`, and `docs/user-guide/longitudinal.md:374-395`, which the warning edit touches (sections 4, 7). |
| m7: citations | `TRUTHS` at `mtp_pricing_common.py:340-363`; the two `p4` branches at `mtp_boundaries_common.py:592-594` (6.1, 5). |
| m8: Wald control power, budget | The Wald control shares its fits with the option's cells at R = 1,800. Its power is 0.9945 at a true coverage of 0.920 and 0.9815 at 0.923, and the design test recomputes it from the pilot. The BCa control cells (48 CPU-hours) are dropped, because probes 1 and 2 already measured BCa (2.6). Section 6.5 recomputes the budget from per-fit times measured in this round, including law B at n = 104,400. |
| m9: `SparseInfluenceWarning` edit deferred | Done in this row (4.4). For an in-sample end-of-study MTP fit, the warning advises `variance="policy_weighted"` in place of BCa, quoting the measured BCa number. The edit is conditional on the option's cells passing. |
| m10: `tau3` reaches the tutorial | The branch is stated in 7.4. The option is measured at three nodes as well (6.1). If `tau3` `price_down` classifies below the rule, the plan names the label and text changes for `G39.ltmle.tau3`, and the reader review runs on the tutorial. |
| coordinator: Fix-8 reserves T52–T54, C12, G55–G57 | This plan adds no support row. It adds a kind and notes on existing rows (7.3). |

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| [sources.md](sources.md), first-hand reading of Tran, Petersen, Schwab and van der Laan (2023), *J Causal Inference* 11: 20210067, doi:10.1515/jci-2021-0067, published version | §1 "What is targeted" (paper §3.1, displays (5)-(6), p. 6); §1 bullets (pp. 7-8); §1 "Closed form" (§3.1.2, pp. 8-9); §2 (Theorem 1, Appendix B, p. 26; no theorem for `σ̂²`); §3 "Not covered"; §4 "Variance", "Dispersion", "Coverage" (Figures 2-4, pp. 14-16) | for static and dynamic regimes, `σ² = Var D` is a sum over nodes of means under the intervened law with weight `1/g`, displays (5)-(6). The variance TMLE targets that representation with a weighted logistic submodel. No consistency theorem exists for it. Modified treatment policies and density ratios are not covered. At n = 500 under severe violation the robust variance is about 1.4 times the Monte Carlo variance, over-covers at 0.99 or more, and has a sampling variance about 30 times smaller than the empirical IC variance. The printed point-treatment closed form evaluates residuals at the observed `Y` for every unit |
| cleverly-tmle `docs/technical-reference/longitudinal-tmle.md` | 2180-2222 ("rate condition", "exact or known ratios", "The interval under heavy cumulative density ratios"), 2226 (SDR pseudo learner) | the shipped contract for MTP under `LTMLE` and `SDR`: product remainder, remainder 0 under an exact ratio, the SDR caveat, the unclipped default pseudo learner |
| cleverly-tmle `docs/roadmap.md` | 36-60, 455-485, 517, 533, 535, 536 | the owners' texts and the tail-size rule |
| `tests/long_horizon_sampling_sd.py` | 403-412 | `kappa = E D^4 / (E D^2)^2`, `n_kappa = ceil((kappa - 1) / C_KAPPA^2)` |
| `tests/discrete_law_longitudinal_horizon.py` | 55-57 | `C_KAPPA = 0.25` |
| `tests/long_horizon_design.py` | 63-68, 355-382 | `WALD_REGIME_FACTOR = 2`; Wald gated only at `n >= 2 n_kappa` |
| `tests/studies/longitudinal_sdr_properties.py` | 69-82, 222-225, 321-345 | the study-wide form of the rule (X4); `WALD_GATED_STEP = 400` |
| `src/cleverly/inference/sparse.py` | 1-41, 72, 219-246, 365-391 | `SparseInfluenceWarning`, the Edgeworth loss, the advice texts |
| `src/cleverly/longitudinal/sequential.py` | 646-760 (`SequentialStep`), 816-900 (`RegimenFit`) | `pseudo_outcome`, `targeted`, `clever` and `node_ratio`. Probe 5 checked that `sum_t clever_t (pseudo_outcome_t - targeted_t)` plus the first node's policy value minus `psi` reproduces `influence_curve_scaled` to 1e-14, for `LTMLE` and `SDR` |
| `src/cleverly/longitudinal/sdr.py` | 295-345, 852-876 | SDR's steps store `pseudo_outcome = Q^d_{t+1}` and `targeted = Q_t(A_t, H_t)`, so the same residuals serve both estimators |
| archived X4 plan, `git -C cleverly-beta-plans show 329f5d8:X4-finite-sample-plan.md` | sections 1-4 | the tail-size precedent |
| `band-finite-sample-sources.md` (plans root) | sections 3 and 3a | first-hand reading of Hall (1988), *Ann. Statist.* 16(3), and Hall (1986), *Ann. Statist.* 14(4). The percentile-t and normal intervals keep an `n^-1` two-sided error. Percentile-t intervals "fluctuate erratically ... unless the variance estimate σ̂² is chosen carefully" |

Sources not read, none blocking:

| source | why it would matter |
| --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542) | the MTP definition and EIF. The plan cites `longitudinal-tmle.md`, which states them, not the paper. The change-of-measure identity of 3.2 uses only the definition of the intervened law as the law of `d(A)` |
| Hall (1988), *JRSS B* 50; Hall (1992), Sec. 3.6 | only if a symmetric bootstrap-t were proposed. It is not |
| Rothe, IZA DP 8758 | `sparse.py:20-25` cites it. 2.5 uses `edgeworth_loss` only as an order-of-magnitude check |
| the `ltmle` R package's `variance.method` | how Tran's estimator is coded. It is not a comparator for an MTP |

## 1. Scope

**Diagnosis in one line.** At the committed n, both owners' cells sit far below the exact-law
tail size: `n / (2 n_kappa)` is 0.04 for the `p4` contrast and 0.04 to 0.11 for the five-node
`price_down` quantities. The Wald SE is right in level (RMS ratio 0.965 to 0.990 on the red cells),
but it varies a great deal from sample to sample (CV 0.27) and moves with the error
(corr -0.75 on law P). A fixed SE of the right size covers 0.946 to 0.957 (review finding 1). A
variance that reads the tail through the known or fitted ratio, not through the rows the sample
happens to hold, removes that dispersion (section 2.6, probe 5).

**What ships.**

1. **`variance="policy_weighted"`**, a named option of `LTMLE` and `SDR` (default
   `"influence_curve"`, unchanged). The option estimates `Var D` by the change-of-measure sequential
   plug-in of section 3.2. It changes the standard error and interval of every level and contrast
   of the fit, never the estimate. It is valid for in-sample (`n_folds=1`), end-of-study fits
   without clusters, with plans whose nodes are static, dynamic, shift or modified treatment
   policies. Section 4.2 lists the refusals.
2. **A new registered study, `mtp-policy-variance`** (gated). Paired cells at the user n put the
   option against the default Wald, which serves as the control, on law P at two, three and five
   nodes (exact and learned ratio) and on law B `p4` (calibration and primary rows). It adds the
   default-pseudo-learner reporting cell (M5) and the tail-size twins as large-n checks of both
   variances (section 6).
3. **The tail-size rule in `mtp-boundaries` and `mtp-pricing`** as bookkeeping. The rev 1 constants
   `BELOW_TAIL_SIZE`, `WALD_GATED_CELLS` and `TAIL_SIZE_NOT_COMPUTED` and the declared `n_kappa`
   computations stay, so the twins have sizes and a guard. No committed artifact or verdict moves.
   The red rows keep their owners until Eric accepts (open question 6).
4. **The `SparseInfluenceWarning` edit** (4.4) and a new support kind `wald_policy` on existing
   rows (7.3).
5. **A committed diagnostic** `tests/diagnostics/fix5_heavy_ratios/` (4.7) and one test helper, a
   law-B exact-ratio classifier for the twins (4.6).

**Default interval: why it stays the default, and the text it carries.** The option is not made
the default in this row, for three reasons. Its level on five-node law P depends on the variance
learner (SE ratio 1.08 to 1.39 across the three configurations probed). On light-tailed fits the
influence-curve variance is already calibrated and needs no extra regressions. And a default change
would move the committed SE of every MTP study. The heavy-ratio section of `longitudinal-tmle.md`
replaces the rev 1 refusal with measured text:

> "The default interval reads its variance from the influence curve of the fitted rows. When a
> few rows carry very large cumulative ratios, that variance is right on average but varies from
> sample to sample with the error. On the five-node `price_down` plan at n = 5,000 it covers 0.916
> to 0.923, and 0.70 in the quarter of samples with the smallest SE. `variance="policy_weighted"`
> reads the same variance through the ratio at each row's policy dose. On these fits it covers
> <study reading>, with SE ratio <study reading>."

The probe numbers that stand in for `<study reading>` until the study runs are in 2.6. If the
option fails its study, this text keeps the Wald numbers and states the option's measured failure
in place of the second half. The option then ships no license, and the warning edit does not land
(4.4).

**Refused, with the text the docs carry.**

| candidate | refusal text (docs, heavy-ratio section) |
| --- | --- |
| BCa, percentile or bootstrap-t intervals as the fix for these fits | "On the five-node `price_down` plan at n = 5,000 the linearized BCa interval covers 0.908 to 0.923 and the full-refit BCa about 0.92, no better than Wald (tail-size study diagnostic). The BCa interval is not validated for these fits." |
| weight truncation (`ratio_trim=`) as a fix | "Truncating the ratio changes the estimand; it is not a correction of the interval for the declared policy." |
| the option on a cross-fitted, clustered, survival, simultaneous-band or bootstrap fit | `CapabilityError` naming what is missing (4.2) |

**Out of scope.** `mtp-pricing-learned-density` (conservative, not fix work). The R comparator:
`lmtp` has no such variance, and a missing comparator blocks nothing
(`docs/architecture-invariants.md#theory-and-comparators`). Making the option the default, which
is open question 3. A Tran-type targeted variance (3.4). Any change to the margins, laws, budgets
or verdicts of committed cells.

## 2. Diagnosis

### 2.1 What the committed draws show (no new fits)

"RMS ratio" is `sqrt(mean(SE^2)) / SD(estimate)`, which reads the variance estimator's bias. The SE
ratio `mean(SE) / SD` also carries the Jensen gap of a dispersed SE. The 99% intervals come from a
percentile bootstrap over replications (`varratio.py`, `committed.py`).

| cell | R | coverage | SE ratio (99%) | RMS ratio (99%) | corr(error, SE) | misses above / below | coverage by SE quartile | CV of SE |
| --- | ---: | ---: | --- | --- | ---: | --- | --- | ---: |
| `pricing_ltmle_tau5` `ey[price_down]` | 1,000 | 0.917 | 0.948 (0.898, 1.005) | 0.983 (0.933, 1.039) | -0.77 | 0.078 / 0.005 | 0.70, 0.99, 1.00, 0.99 | 0.275 |
| `pricing_ltmle_tau5` `ate[price_down]` | 1,000 | 0.916 | 0.931 (0.881, 0.985) | 0.965 (0.916, 1.018) | -0.75 | 0.079 / 0.005 | 0.70, 0.98, 1.00, 0.98 | 0.272 |
| `pricing_sdr_tau5` `ey[price_down]` | 1,000 | 0.923 | 0.952 (0.905, 1.010) | 0.987 (0.939, 1.043) | -0.76 | 0.073 / 0.004 | 0.72, 0.98, 1.00, 0.99 | 0.273 |
| `pricing_sdr_tau5` `ate[price_down]` | 1,000 | 0.919 | 0.934 (0.888, 0.984) | 0.968 (0.921, 1.017) | -0.75 | 0.077 / 0.004 | 0.71, 0.98, 1.00, 0.99 | 0.271 |
| `pricing_*_tau5` `ey[price_up]` (passes) | 1,000 | 0.943 | 0.989 | 0.991 | -0.03 | 0.035 / 0.022 | 0.92 to 0.95 | 0.073 |
| `p4_sdr__correctly_specified` (n = 4,000) | 3,000 | 0.936 | 0.941 (0.907, 0.977) | 0.978 (0.947, 1.012) | +0.12 | 0.030 / 0.035 | 0.92, 0.93, 0.94, 0.96 | 0.283 |
| `p4__correctly_specified` (LTMLE, passes) | 26,400 | 0.939 | 0.957 (0.946, 0.968) | 0.990 (0.978, 1.001) | +0.11 | 0.030 / 0.031 | 0.91, 0.93, 0.95, 0.97 | 0.262 |
| `boundaries_ltmle` `ey[p4]` (n = 5,000) | 1,000 | 0.932 | 0.911 (0.860, 0.968) | 0.932 (0.880, 0.992) | +0.13 | 0.037 / 0.031 | 0.90, 0.92, 0.94, 0.96 | 0.216 |
| `boundaries_ltmle` `ate[p4]` | 1,000 | 0.929 | 0.917 (0.867, 0.976) | 0.942 (0.890, 1.001) | +0.14 | 0.036 / 0.035 | 0.90, 0.92, 0.93, 0.96 | 0.233 |
| `boundaries_sdr` `ey[p4]` | 1,000 | 0.936 | 0.911 (0.858, 0.970) | 0.934 (0.881, 0.996) | +0.13 | 0.034 / 0.030 | 0.92, 0.93, 0.95, 0.95 | 0.230 |
| `boundaries_sdr` `ate[p4]` | 1,000 | 0.937 | 0.916 (0.865, 0.978) | 0.944 (0.892, 1.007) | +0.15 | 0.035 / 0.028 | 0.92, 0.94, 0.94, 0.95 | 0.247 |

Readings:

- **No variance bias detected on the pricing and calibration cells.** Each RMS-ratio interval there
  contains 1. The SE ratio sits lower by the Jensen gap `1 - CV^2/2`, which is 0.962 to 0.964 here;
  the measured ratio of SE ratio to RMS ratio is 0.962 to 0.966. **The primary-learner `p4` rows
  read RMS 0.93 to 0.94**, and two of their intervals exclude 1. Every point estimate of the RMS
  ratio lies below 1. The data fit a small downward bias as well as none. Probe 5 re-reads the
  configuration on fresh draws (2.6), and section 6.1 measures it at R = 1,000.
- **Pricing: one-sided misses tied to the SE.** corr(error, SE) is -0.75, all but 0.4 to 0.5% of
  misses fall above, and the lowest SE quartile covers 0.70.
- **A fixed SE of the right size covers nominally** (review `oracle_sd.py`). The empirical SD gives
  0.952 to 0.957 on the pricing cells and 0.948 to 0.949 on `p4`; the fixed RMS SE gives 0.946 to
  0.952. The skew of the estimate costs at most 0.005 at these n. The cost is the SE's noise and its
  coupling with the error.
- **`p4`: SDR and LTMLE read alike on the projected learner** (0.941 against 0.957, within the SDR
  interval). That is a statement about this learner only (M5, 2.6 probe 4).

### 2.2 Exact-law tail sizes, law B (quadrature)

Unchanged from rev 1, and verified independently by the review (`review-probes/kq.py`).

| plan | quantity | SD | skewness | kappa | `n_kappa` | `2 n_kappa` | committed n | n / (2 n_kappa) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `p4` | `ate[p4 vs natural]` | 1.6949 | 8.68 | 3,260.86 | 52,158 | 104,316 | 4,000 / 5,000 | 0.038, 0.048 |
| `p4` | `ey[p4]` | 1.7708 | 7.42 | 2,764.97 | 44,224 | 88,448 | 5,000 | 0.057 |
| `p1` | `ate` | 0.3790 | -0.06 | 4.92 | 63 | 126 | 2,000 / 5,000 | gated |
| `p2` | `ate` | 0.6264 | -2.32 | 16.89 | 255 | 510 | 2,000 / 5,000 | gated |
| `p3` | `ate` | 0.4997 | -0.54 | 14.90 | 223 | 446 | 2,000 / 5,000 | gated |

### 2.3 Tail sizes, law P (Monte Carlo own curves)

Unchanged from rev 1 (`kappa_p.py`, `k*.log`). The five-node `price_down` quantities have kappa
1,362 to 3,682 and `2 n_kappa` from about 43,600 to 118,000. One 10^6-row fit is noisy
(chunk range 833 to 3,342), which is why 4.5 declares a 10^8-draw computation. The own-curve SD is
1.39 to 1.49, against an empirical `SD(error) * sqrt(n)` of 1.44 to 1.49 on the committed draws.
Border quantities are `price_up` at five nodes (`2 n_kappa` 4,700 to 5,500) and `price_down` at
three nodes (about 5,030).

### 2.4 The warning fires, with in-sample kurtosis far below the law's

On the 1,000 committed `tau5` draws the in-sample kurtosis has a median of 451 to 479, against
1,362 to 3,682 for the law. `SparseInfluenceWarning` fires on 99.4 to 100% of the fits, and its
advice is BCa (`sparse.py:367-377`).

### 2.5 Edgeworth order-of-magnitude check

Unchanged: the predicted loss is 0.029 to 0.062 at n = 5,000 and 0.003 at `2 n_kappa`. At
n/kappa ≈ 1, law B is outside the expansion's range.

### 2.6 Candidates weighed

**Probes 1 and 2 (bootstrap intervals; rev 1, verified by the review).** On the committed `tau5`
draws, linearized percentile, BCa, bootstrap-t and logit/atanh Wald intervals cover at most 0.937.
The lowest SE quartile stays at 0.70 to 0.81. The full-refit BCa (B = 199) covers 31 of 81 Wald
misses and misses 1 of 30 covered draws, and extrapolates to about 0.92. Being built from the same
sample, these intervals keep the coupling.

**Probe 3 (correct learners, rev 1).** Wald covers 0.936 to 0.944 with corr -0.71 to -0.74. The
coupling is a property of the law's tail.

**Probe 4 (SDR pseudo learner, rev 1).** 240 paired draws of law B at n = 4,000. The projected rich
basis gives SE ratio 0.982 and coverage 0.950. Unprojected, it gives 0.799 and 0.904. This measures
`RichPseudo`, not the default `SuperLearner` (M5).

**Probe 5 (B1: change-of-measure variance; `b1_comvar.py`, `b1_summarize.py`).** Each draw is
refitted exactly as committed, or on fresh seeds for law B. From the fit's own steps the probe takes
the residuals `e_t = Q^d_{t+1} - Q_t(A_t, H_t)` and the cumulative ratio `clever_t`, which
reproduce the influence curve. It then computes the **diagonal form** of 3.2: a backward recursion
of Poisson-loss boosted-tree regressions (`HistGradientBoostingRegressor`, l2 1.0, learning rate
0.1). Each regression is fitted at the observed dose and evaluated at the policy dose `d(A_t)`. The
ratio at the policy dose is the exact one, or on the learned route the stacked classifier refitted
on the fit's own stack (`QuadraticLogistic` on law P, which reproduces the fit's `node_ratio`
exactly). The contrast adds the power-one cross recursion. "d3" is depth 3 with 60 iterations and
leaves of at least 50; "d5" is depth 5 with 200 iterations and leaves of at least 20.

| cell (n) | R | coverage, Wald → option | lowest SE quartile | corr(error, SE) | SE ratio | CV of SE | width / Wald |
| --- | ---: | --- | --- | --- | --- | --- | ---: |
| law P `tau5` LTMLE `ate[price_down]`, exact, d3 (5,000) | 1,000 | 0.916 → 0.980 | 0.70 → 0.99 | -0.75 → -0.26 | 0.931 → 1.214 | 0.272 → 0.028 | 1.30 |
| same, `ey[price_down]` | 1,000 | 0.917 → 0.984 | 0.70 → 1.00 | -0.77 → -0.37 | 0.948 → 1.245 | 0.275 → 0.029 | 1.31 |
| law P `tau5` SDR `ate[price_down]`, exact, d3 | 1,000 | 0.919 → 0.985 | 0.71 → 1.00 | -0.75 → -0.27 | 0.934 → 1.210 | 0.271 → 0.028 | 1.30 |
| same, `ey[price_down]` | 1,000 | 0.923 → 0.986 | 0.72 → 1.00 | -0.76 → -0.36 | 0.952 → 1.242 | 0.273 → 0.028 | 1.31 |
| law P `tau5` LTMLE `ate`, exact, **d5** (first 500 committed draws) | 500 | 0.930 → 0.964 | 0.74 → 0.94 | -0.74 → -0.52 | 0.957 → 1.080 | 0.269 → 0.050 | 1.13 |
| same, `ey` | 500 | 0.932 → 0.968 | 0.75 → 0.96 | -0.76 → -0.60 | 0.982 → 1.110 | 0.272 → 0.052 | 1.13 |
| law P `tau5` SDR `ate`, exact, d5 | 500 | 0.928 → 0.966 | 0.73 → 0.94 | -0.74 → -0.53 | 0.962 → 1.080 | 0.269 → 0.049 | 1.12 |
| same, `ey` | 500 | 0.938 → 0.966 | 0.77 → 0.95 | -0.76 → -0.60 | 0.988 → 1.112 | 0.270 → 0.051 | 1.13 |
| law P `tau5` LTMLE `ate`, **learned classifier**, d3 | 300 | 0.940 → 0.987 | 0.79 → 0.96 | -0.74 → -0.22 | 0.991 → 1.336 | 0.268 → 0.034 | 1.35 |
| law P `tau5` SDR `ate`, learned classifier, d3 | 300 | 0.943 → 0.987 | 0.80 → 0.96 | -0.73 → -0.22 | 1.007 → 1.349 | 0.268 → 0.034 | 1.34 |
| (both `ey`, learned) | 300 | 0.933 → 0.990 to 0.993 | 0.76 → 0.99 to 1.00 | -0.76 → -0.30 | 1.02 → 1.38 to 1.39 | 0.27 → 0.03 | 1.35 |
| law B `p4` LTMLE `ate`, `CorrectOutcome`, oracle hazard, d3 (4,000) | 800 | 0.929 → 0.940 | 0.88 → 0.95 | +0.13 → +0.02 | 0.944 → 0.970 | 0.271 → 0.038 | 1.03 |
| same, `ey[p4]` | 800 | 0.931 → 0.938 | 0.90 → 0.96 | +0.12 → +0.03 | 0.949 → 0.971 | 0.252 → 0.035 | 1.02 |
| law B `p4` SDR `ate`, `UnitRangePseudo`, d3 (4,000) | 800 | 0.946 → 0.956 | 0.93 → 0.98 | +0.04 → -0.04 | 0.978 → 1.041 | 0.280 → 0.040 | 1.06 |
| same, `ey[p4]` | 800 | 0.939 → 0.956 | 0.92 → 0.97 | +0.03 → -0.03 | 0.977 → 1.034 | 0.261 → 0.037 | 1.06 |
| law B `p4` LTMLE `ate`, primary learners, d3 (5,000) | 300 | 0.960 → 0.957 | 0.95 → 0.97 | +0.12 → +0.07 | 0.968 → 0.990 | 0.251 → 0.035 | 1.02 |
| same, `ey[p4]` | 300 | 0.960 → 0.950 | 0.93 → 0.97 | +0.12 → +0.05 | 0.979 → 0.997 | 0.234 → 0.032 | 1.02 |
| law B `p4` SDR `ate`, primary learners, d3 | 300 | 0.940 → 0.940 | 0.87 → 0.96 | -0.15 → -0.01 | 0.989 → 0.999 | 0.238 → 0.034 | 1.01 |
| same, `ey[p4]` | 300 | 0.940 → 0.937 | 0.88 → 0.95 | -0.11 → 0.00 | 0.983 → 0.990 | 0.222 → 0.031 | 1.01 |

On the 500 draws, the d5 rows' Wald coverage (0.928 to 0.938) is higher than on all 1,000 (0.916 to
0.923). The two variants are compared within the same draws. The law-B ratio route is the oracle
binned hazard, which matches the exact ratio to a median relative 0.001. The probe evaluates the
exact ratio at the policy dose.

Readings:

- **Dispersion and coupling.** On every cell the option's CV is 0.03 to 0.05, against 0.22 to 0.28,
  and lowest-quartile coverage is 0.94 to 1.00. On law B the coupling disappears (|corr| ≤ 0.07).
  On law P it shrinks to -0.22 to -0.37 with d3 and -0.52 to -0.60 with d5.
- **Level.** On law B the option is calibrated: SE ratio 0.97 to 1.04 and RMS 0.97 to 1.04, with
  coverage equal to the fixed-SD coverage the review computed (about 0.948), which is the skew limit
  at this n. On five-node law P it errs wide. The size of the excess depends on the variance learner,
  1.21 to 1.25 with d3 and 1.08 to 1.11 with d5 on the exact ratio, and on the learned ratio 1.34 to
  1.39 with d3. Tran et al. report the same direction for their robust variance under severe
  violation: about 1.4 times the Monte Carlo variance and coverage of 0.99 or more at n = 500
  (sources.md §4, Figures 2 and 4).
- **Why law P errs wide, and the trade-off** (`b1_diag_bias.py` on one fresh 5,000-row draw,
  `b1_diag_learners.py` on 24 committed draws; LTMLE, exact ratio). On law P the variance is
  almost all the last node's term: per node 0.000, 0.001, 0.004, 0.028 and 0.877 of an empirical
  0.909 on the fresh draw. That term lives
  where the cumulative ratio is large: low prices, purchase probability near 1, `Var(Y | A, H)`
  small. A smooth variance regression borrows the larger variance of higher prices into that region,
  and the ratio multiplies it. Against the diagonal's truth, `n Var(error)` = 2.07, the mean
  estimates are 3.20 (d3), 2.39 (d5) and 1.50 (depth 8 with 400 iterations), with
  corr(estimate, error) of -0.26, -0.59 and -0.90. Gap features
  `A_s - c(L_s)` in the design give 2.71, 2.09 and 1.05. A learner flexible enough to be unbiased
  in that region memorizes the rare rows and brings the coupling back. Replacing the last node's
  regression with the outcome model's `Q_5 (1 - Q_5)` at the initial fit (correct here: law P's
  outcome is logistic-linear in the main terms, `mtp_pricing_common.py:84-92`) gives 2.36 with corr
  -0.47 under d5. At the targeted fit it gives 2.44 with corr -0.98, because targeting with the huge
  weights reintroduces the rows.
- **Hybrid variant** (empirical off-diagonal terms with the change-of-measure diagonal): equal to the
  diagonal form within 0.004 coverage on law P and on law B `LTMLE`. On law B `SDR` it went negative
  on some draws and its lowest quartile fell to 0.84 to 0.85. The shipped form estimates the
  off-diagonal terms by change of measure too (3.2), not empirically.
- **M2.** On fresh draws the primary-learner `p4` configuration reads Wald RMS 0.998 to 1.016
  (R = 300, interval about ±0.08), so the committed RMS 0.93 to 0.94 is not reproduced. The option
  reads 0.990 to 0.999. **Disagreement with the jackknife or cross-fitted check:** a jackknife of
  one n = 5,000 fit is 5,000 refits, and a cross-fitted variance is the variance of a different,
  cross-fitted estimator. The study's R = 1,000 rows with both variances (6.1) settle the question
  at the precision the committed rows have.
- **M5 timing.** One `SDR` `p4` fit at n = 4,000 with `CorrectOutcome`, the oracle hazard and
  `SuperLearner(task="regression", clip=None)` as the pseudo learner took 39 s on one core under
  load (`b1_time_sl.py`). On that draw the contrast missed by 2.1 SE (estimate -0.069 against
  -0.111). One draw proves nothing; the cell of 6.1 measures it.

**Verdict on each candidate.**

| candidate | merit | verdict |
| --- | --- | --- |
| (b1) change-of-measure sequential plug-in of `Var D` | removes the dispersion and most of the coupling on every probed cell; calibrated on law B; on law P it errs wide by an amount the variance learner sets; consistency comes from standard steps (3.3); TMLE-first holds, since the point estimator is unchanged and the variance is an auxiliary nuisance functional | **chosen**, as a named option with its own study; variance learner declared by a pre-registered screen (6.2) |
| (b1') Tran-type targeted variance extended to density ratios | the source has no theorem for it and no density-ratio form (sources.md §2, §3). Targeting buys a `sqrt(n)` rate for `σ̂²` that an interval does not need | not now; slots in under 3.4's conditions |
| (a) tail-size rule only (rev 1) | changes no interval users get at n = 4,000 to 5,000 | kept as bookkeeping, and its twins become large-n checks |
| (b2) BCa, percentile, bootstrap-t, logit/atanh | probes 1 and 2: at most 0.937, with the lowest quartile 0.70 to 0.81 | refused as the fix; the measured numbers go into the docs; no new cells |
| (c1) estimator defect in the red cells | `LTMLE`, `SDR` and `lmtp` agree to 1e-8; the fixed-SD coverage is nominal | none found |
| (c2) unprojected SDR pseudo outcome | probe 4 on `RichPseudo`; the default `SuperLearner` is not measured | reporting cell in 6.1, then a new fix row if confirmed (7.3) |
| ratio truncation; more replications at the committed n | change the estimand; game nothing | refused |

### 2.7 Probe compute

| probe | fits | CPU |
| --- | --- | --- |
| rev 1 probes 1 to 4, quadrature, Monte Carlo moments | | 2.2 h |
| probe 5, law P exact d3, 1,000 draws × 2 | 2,000 | 0.37 h |
| probe 5, law B `CorrectOutcome` d3, 800 × 2 | 1,600 | 0.93 h |
| probe 5, law P exact d5, 500 × 2 | 1,000 | 0.65 h |
| probe 5, law P learned classifier d3, 300 × 2 | 600 | 0.20 h |
| probe 5, law B primary d3, 300 × 2 | 600 | 0.40 h |
| learner screen, 24 draws × 2 runs; timing at twin sizes; one Super Learner fit | | 0.5 h |
| lost: first start with 16 OpenMP threads on 4 cores, killed | | 0.6 h |
| total rev 2 | | about 3.7 h |

## 3. Theory

### 3.1 Estimand, influence curve, remainder

Unchanged. `psi = E[Y^d]` for a modified treatment policy `d_t` applied at each node, identified by
the sequential g-formula with `r_t(a, h) = g_t^d(a | h) / g_t(a | h)`, where `g_t^d` is the law of
`A_t^d = d_t(A_t, H_t)` given `H_t` (`longitudinal-tmle.md`, "Modified treatment policies at a
node"). The cumulative ratio is `omega_t = prod_{s <= t} r_s`. The influence curve is
`D = b + sum_t omega_t e_t`, with `b = Q^d_1 - psi`, `e_t = Q^d_{t+1} - Q_t(A_t, H_t)`,
`Q^d_{t+1} = Q_{t+1}(A^d_{t+1}, H_{t+1})` and `Q_{tau+1} = Y`. The remainder is a sum of products of
the ratio error and the regression error (`longitudinal-tmle.md:2180-2186`). It is 0 under an exact
ratio, so then `psi_n - psi_0 = (P_n - P_0) D(Q_inf, r_0) + o_P(n^-1/2)`, and the target variance
is `σ² = Var D(Q_inf, r_0)`. This holds for `LTMLE` and for `SDR` (the analogous identity).

### 3.2 The change-of-measure representation of `σ²`

**Lemma (change of measure).** For `k >= 1` and integrable `f`,
`E[r_t(A_t, H_t)^k f(A_t, H_t) | H_t] = E[r_t(A^d_t, H_t)^(k-1) f(A^d_t, H_t) | H_t]`.
*Proof.* `g^d` is the push-forward of `g` by `d_t(., H_t)`, and `r_t = dg^d / dg` on the support,
which positivity (already assumed for identification) guarantees. So
`E_g[r^k f] = E_{g^d}[r^(k-1) f] = E_g[r^(k-1)(A^d) f(A^d)]`. This needs no invertibility of `d_t`.
`p4`'s two-branch map and `price_down`'s piecewise map are covered. □

**Full form.** Let `U_t = r_t (e_t + U_{t+1})`, `U_{tau+1} = 0`, so `sum_t omega_t e_t = U_1`. Let
`M_t(a, h) = E[e_t + U_{t+1} | A_t = a, H_t = h]` and `V_t(a, h) = E[(e_t + U_{t+1})^2 | A_t = a, H_t = h]`.
Iterated expectation and the lemma give, backwards from `M_tau = E[e_tau | .]` and
`V_tau = E[e_tau^2 | .]`:

- `M_t = E[ e_t + M_{t+1}(A^d_{t+1}, H_{t+1}) | A_t, H_t ]`
- `V_t = E[ e_t^2 + 2 ẽ_t M_{t+1}(A^d_{t+1}, H_{t+1}) + r_{t+1}(A^d_{t+1}, H_{t+1}) V_{t+1}(A^d_{t+1}, H_{t+1}) | A_t, H_t ]`
- `σ² = E[b^2] + 2 E[ b̃ M_1(A^d_1, H_1) ] + E[ r_1(A^d_1, H_1) V_1(A^d_1, H_1) ]`

where `ẽ_t` is `e_t` with `A_{t+1}` replaced by `A^d_{t+1}`, that is
`Q_{t+1}(d_{t+1}(A^d_{t+1}), H_{t+1}) - Q_t(A_t, H_t)`, and `b̃` is `b` with `A_1` replaced by
`A^d_1`. The cross terms come from
`E[e_t U_{t+1} | H_{t+1}] = E[e_t(A_{t+1}) r_{t+1}(A_{t+1}) M_{t+1}(A_{t+1}, H_{t+1}) | H_{t+1}]`,
to which the lemma applies with `k = 1`.

**Diagonal form.** When every `e_t` has conditional mean 0 given `(A_t, H_t)`, every `M_t` is 0.
That holds at the truth, and at any limit whose sequential regressions are exact. The full form
then reduces to `σ² = E[b^2] + E[r_1(A^d_1) S_1(A^d_1, H_1)]`, with
`S_tau = E[e_tau^2 | A_tau, H_tau]` and
`S_t = E[e_t^2 + r_{t+1}(A^d_{t+1}) S_{t+1}(A^d_{t+1}, H_{t+1}) | A_t, H_t]`. Probe 5 measured this
form. Under a misspecified outcome model the `M` terms are not 0, and the diagonal form is
consistent for a different number. The shipped estimator is the full form, and witness 4 (section 5)
shows that the `M` terms matter.

**Contrasts.** For `D^d - D^{d'}`,
`Var = σ²_d + σ²_{d'} - 2 Cov(D^d, D^{d'})`. The covariance takes the same recursion with the
product `e^d_t e^{d'}_t`, with one ratio applied by the lemma (`k = 1` for `d`, the `d'` ratio
evaluated at `A^d_t`). With the natural plan as reference (`r ≡ 1`), the reference variance is the
same recursion with `r ≡ 1`.

**Static and dynamic plans** are the case `g^d = 1(A = d) / ...`, and the representation is Tran
et al.'s displays (5)-(6) (sources.md §1, "What is targeted"). The density-ratio form above is
derived here from the lemma. The source does not cover it (sources.md §3).

### 3.3 Conditions and consistency

`σ̂²` replaces each conditional expectation of the full form with a fitted regression on the
observed `(A_t, H_t)` and evaluates it at `A^d_t`. It replaces `Q`, `r` with the fit's own `Q_n^*`
(or SDR's `Q_n`) and `r_n`, and the outer expectation with the sample mean. `σ̂² -> σ²` in
probability if:

1. `Q_n -> Q_inf` and `r_n -> r_0` (the point estimator's conditions; under an exact ratio,
   `r_n = r_0`);
2. each variance regression converges in `L1` under the law it is evaluated against. That law is
   the intervened law of `(A^d_t, H_t)`, weighted by `r_t(A^d_t)` for `V`. Where `r` is unbounded,
   this is stronger than `L2(P)` consistency, and it is exactly where probe 5 shows the
   finite-sample bias;
3. `σ² < infinity` (finite second moments of `omega_t e_t`), already needed for the Wald interval.

Then the continuous mapping theorem and the law of large numbers give consistency, and Slutsky gives
asymptotic coverage of `psi_n ± z σ̂ / sqrt(n)`. No rate for `σ̂²` is needed, and no new limit theorem.
The steps are standard: iterated expectation, change of variables for a push-forward, consistency of
regressions, continuous mapping, Slutsky. So this is a natural extension under `guide/science.md`.
Nothing in the probes or the source records any of these steps as open or defective.

**Linear-remainder verdict** (`guide/linear-remainder-audit.md`): **not exposed.** The point
estimator is unchanged ("Continuous and point MTP", "LTMLE ... longitudinal MTP", both "no"). The
variance regressions regress on the observed `(A_t, H_t)`, never on an estimated index, and their
error enters `σ̂²` only through consistency, not through the estimate's remainder.

### 3.4 Tran et al. (2023), and when a targeted variant replaces the plug-in

The source supports two things: a variance that integrates over the intervened law has much lower
dispersion than the empirical IC variance (sources.md §4, "Dispersion"), and it errs wide under
severe violation (§4, "Coverage"). Probe 5 reproduces both on MTPs. The source gives no theorem for
its targeted `σ̂²` (§2), uses a weighted logistic fluctuation with `1/g` weights (§1, p. 13), and
leaves density ratios out (§3). A Tran-type variant extended to density ratios would need the EIF of
`σ²` under an MTP with `r_t` weights, its submodel and loss, and a consistency or
asymptotic-linearity argument. That is new derivation, not a standard step taken from the source.
The plan therefore ships the plug-in.

The option's code isolates the variance regressions behind one function (4.2). A targeted variant
replaces that function, under the same tests and study cells, if a later reading or derivation
confirms three things: (1) the EIF of `σ²` under a density-ratio weight; (2) a consistency theorem
for the targeted `σ̂²` with estimated `(Q_n^*, r_n)` inputs; (3) evidence at n in the thousands with
heavy ratios, where it is no wider than the plug-in. The source also flags that its printed
point-treatment closed form evaluates residuals at the observed `Y` for every unit (§1, "Closed
form"). The recursion here regresses each residual at its own observed dose and evaluates only the
regression at `A^d_t`. Witness 3 checks that (section 5).

## 4. Code

### 4.1 Files and the API

- `src/cleverly/longitudinal/estimator.py`: `LTMLE.__init__` and `SDR.__init__` (`:4382`, `:7310`)
  gain `variance: str = "influence_curve"`, validated in the init checks beside `ratio`
  (`:4487-4491`) and documented in both docstrings (numpydoc, `name : type`). `GComputation` and
  `SequentialIPW` do not take it.
- `src/cleverly/longitudinal/policy_variance.py` (new): `policy_weighted_variance(data, fits,
  plans, mechanism, outcome_regressions, *, learner, seed) -> dict[fit_key, PolicyVariance]`. It
  holds the per-plan `σ̂²` and the pairwise covariances the contrasts need. The variance
  regressions sit behind one private function, `_fit_variance_regression(design, target,
  evaluate_at)`, so that a targeted variant can replace it (3.4).
- `src/cleverly/longitudinal/estimator.py:4100-4165` (`_reported`): when the option is set, pass
  each level's and contrast's `σ̂` to `make_estimate` (`src/cleverly/inference/influence.py:1349`)
  in place of the curve's empirical variance, and keep the influence curve (diagnostics read it).
  The interval is `psi ± z σ̂ / sqrt(n)` on the estimate's scale. The estimate carries
  `variance_method="policy_weighted"`, so `summary()` and `to_frame()` print it.

### 4.2 What the variance function needs, and the refusals

From each `RegimenFit` (`sequential.py:816-900`): `steps[t].pseudo_outcome` and `steps[t].targeted`
for `e_t`, `steps[t].clever` (checked equal to the cumulative product of `node_ratio`), and the first
node's policy value for `b`. From the mechanism: the ratio at `A^d_t`. On the classifier route that
is the fitted classifier's odds at the stacked label-1 rows, already built. On the density route it
is the fitted density evaluated at every preimage of `A^d_t` through each `Piece`'s inverse and
Jacobian, the computation `node_ratio` already makes at `A_t`, now called at `A^d_t`. From the node
outcome regressions: predictions at `d_{t+1}(A^d_{t+1})` for `ẽ_t`, and at `d_1(A^d_1)` for `b̃`.
The fitted node models already predict at arbitrary doses.

The variance learner is fixed, with no parameter: a Poisson-loss `HistGradientBoostingRegressor`
for the non-negative `V` and `S` targets and a squared-loss one for `M` and the covariance targets.
The hyperparameters are declared by the screen of 6.2 before the study runs, and `random_state` is
the fit's. No `variance_learner=` is exposed in this row, because an unscreened learner would be an
unvalidated variant of the interval.

`CapabilityError` (new codes, refusal texts beside the existing ones near `estimator.py:370-420`)
for `variance="policy_weighted"` with:

- `n_folds > 1`: "the policy-weighted variance needs fold-wise variance regressions, which no
  registered study measures";
- `cluster=`: "a cluster-level policy-weighted variance is not derived";
- a survival or competing-risk outcome: "the hazard recursion has no policy-weighted variance here";
- `simultaneous=True`: "a band needs the joint covariance of every estimate, which the option does
  not form";
- `n_bootstrap`: "the bootstrap interval does not read the variance option".

The refusals run before any learner, as `_reject_plans` (`:7657`) does.

### 4.3 Support kind

`src/cleverly/_support.py:87` gains the kind `"wald_policy"`, with label "Wald interval, policy-weighted
variance" in the label table (`:1224`). `support_for` (`:1286-1290`) reads `kind="wald_policy"`
when the estimate's `variance_method` is `"policy_weighted"`. A row licenses it only where 7.3 says
so. Everywhere else the existing machinery labels it experimental with "No registered study covers
this configuration" or the row's kind refusal.

### 4.4 `SparseInfluenceWarning`

`src/cleverly/inference/sparse.py:365-391`: add `_POLICY_VARIANCE_ADVICE`, which reads: "For a
modified treatment policy, refit with variance='policy_weighted' for a standard error that reads
the ratio at each row's policy dose; on the registered heavy-ratio cells it covers <reading>, where
the BCa interval covers 0.908 to 0.923." `warn_sparse_influence` gains `policy_variance: bool`. The
call site (`estimator.py:5330-5352`) passes `True` for an in-sample, end-of-study, unclustered
`LTMLE` or `SDR` fit with a policy node whose variance is the default. When the option is set, no
warning is raised for the estimates it covers: the warning's premise, that the variance is read
from a few rows, no longer holds, and the row's note carries the measured coverage. The other
advice texts are unchanged. **Conditional:** this lands only if the option's gated cells pass. If
they do not, the in-sample advice still loses BCa for these fits and quotes the measured BCa
number, because probes 1 and 2 already show BCa no better than Wald here.

### 4.5 Tail-size machinery (from rev 1, unchanged in substance)

`tests/studies/mtp_tail_size_common.py` (new): `law_b_moments`, `law_p_moments` (10^8 draws, 99%
chunk-bootstrap upper bound), and `classify`, as rev 1 4.1. The constants `BELOW_TAIL_SIZE`,
`WALD_GATED_CELLS` and `TAIL_SIZE_NOT_COMPUTED` go in `mtp_boundaries_properties.py`,
`canonical_mtp_boundaries.py`, `mtp_pricing_properties.py` and `canonical_mtp_pricing.py`. Each
gets a docstring paragraph, and `canonical_mtp_pricing.py:61` gets its owner line. `GATING_CELLS`
(`mtp_boundaries_properties.py:182-191`) does not change; the committed verdicts and owners stay.

### 4.6 Law-B exact ratio on the classifier route (test helper)

`tests/studies/mtp_boundaries_common.py`: `OracleRatio`, the law-B twin of
`mtp_pricing_common.OracleRatio` (`:549-580`). The stacked column order is now read from the code:
node 1 `[A1, W1, W2]`, node 2 `[A2, W1, W2, L2, A1]` (probe with a spy classifier). It serves only
the twins at n = 104,400, where the density route needs 4,471 bins.

### 4.7 Committed diagnostic

`tests/diagnostics/fix5_heavy_ratios/` (`run.py`, `reading.csv`), the pattern of
`tests/diagnostics/x4_both_correct/`. It holds the readings of 2.1, the law-B quadrature, probes 1
and 2 (the BCa numbers the refusal quotes), probe 4, and the probe 5 learner screen.
`tests/unit/test_heavy_ratio_reading.py` (new) rebuilds the cited numbers from `reading.csv` and
the committed artifacts. `run.py` takes about 3 CPU-hours and runs once, outside the fast tier.

### 4.8 Tests that read the changed rows (m6)

- `tests/unit/test_longitudinal_repeats.py:831-838` assumes `G39.ltmle.tau5` has a Wald shortfall.
  It stays true (M3), and the test keeps passing; add a line asserting that `wald_policy` is
  licensed there only after the study registers.
- `tests/unit/test_long_horizon_design.py:690-708` iterates every truth row of `REPORTING_ROWS`
  through a long-horizon tag map. No row moves into `REPORTING_ROWS` in this plan. If open question
  6 moves them, the test's map must skip the `mtp-pricing` and `mtp-boundaries` slugs, or `KeyError`
  follows.
- `tests/studies/support_cases.py:2726-2747`: add `wald_policy` cases for each row that gains the
  kind.

## 5. Tests

Exact-law witnesses (fast tier unless marked):

1. **Identity by quadrature.** On law B with the true `Q`, the true `M ≡ 0` and the exact ratio, the
   full form of 3.2 evaluated by quadrature equals `Var D` from `law_b_moments` to 1e-8 relative,
   for `ey[p4]` (3.1357) and `ate[p4]` (2.8727), and for `p1` to `p3`. This checks the lemma, the
   recursion and the two-branch push-forward.
2. **Nonzero witness for the shifted evaluation.** Evaluating each `S_t` at `A_t` instead of `A^d_t`,
   or dropping the `r(A^d)` factor, must move the quadrature value of `p4` by more than 50%. These
   are terms that vanish if the shift is lost.
3. **Residual at the observed dose (the closed-form issue of sources.md §1).** A mutation that
   computes `e_t` from `Q_{t+1}` at `A^d_{t+1}` in place of the stored `pseudo_outcome` must move
   `σ̂²` on a fixed 5,000-row law B sample by more than 5 SE of its Monte Carlo spread.
4. **`M` terms matter.** Under `WrongOutcome` on law B (`mtp_boundaries_common.py:769-776`), compute
   `Var D(Q_inf, r_0)` by quadrature at the population limit of the wrong model. The full form
   matches it to 1e-6 relative. The diagonal form must miss it by more than 1% (declare the observed
   miss). If law B's miss is below 1%, use `DoseBlindOutcome`, and if that is also below, construct
   a law whose miss is at least 1% and state it.
5. **Finite sample.** On one 200,000-row law B draw, `σ̂²` from the shipped code lies within 3
   Monte Carlo SE of witness 1's value (`study_design` marker if over the fast budget).
6. **Equality with the probe.** On the 24 committed law-P draws of `b1_diag_learners.py`, the
   shipped code's diagonal part with the probe's d5 hyperparameters reproduces the probe to 1e-10.
   This pins the implementation to the measured numbers.
7. **Refusals.** Each `CapabilityError` of 4.2 is raised before any learner fit.
8. **Kind.** `support_for` reads `wald_policy` for an option estimate, and the label is
   experimental on every row before the study registers.
9. **Rev 1 witnesses** for the tail-size machinery: quadrature convergence, the second `p4` branch
   (`mtp_boundaries_common.py:592-594`), the cumulative product, Monte Carlo against quadrature at
   `tau = 2`, the own curve against `cleverly` to 1e-8, law-B `OracleRatio` against `node_ratio` to
   1e-12 with its mutation control, and the guard that every gated twin size is the least multiple
   of 400 at or above `2 n_kappa`.
10. **Controls can fail.** The design test computes that each control of 6.3 shows its target
    failure with probability at least 0.95 under the pilot readings.

## 6. Studies

One new study, `mtp-policy-variance`: `gated`, Python only, no comparator. Fresh named seed streams
(`stream_seed(STUDY, ...)`). The paired cells read the committed source-study seeds only in the
diagnostic (4.7), never in the study.

### 6.1 Cells

Every fit writes two rows per estimand: the default Wald (the **control** where marked) and the
option (the **positive**). Truths come from `mtp_pricing_common.TRUTHS`
(`mtp_pricing_common.py:340-363`) and the law-B quadrature `truth("p4", "B")` and `contrast("p4")`.

| family / scenario | law, fit | n | R | role |
| --- | --- | --- | ---: | --- |
| `policy_variance/pricing_{ltmle,sdr}_tau5` | law P, plans `natural_prices`, `price_down`, primary learners, `PRIMARY_ALPHA` for LTMLE, `OracleRatio` | 5,000 | 1,800 | option rows gated (bias, coverage floor, SE screen); Wald rows are the **below-tail control** (6.3) |
| `policy_variance/pricing_{ltmle,sdr}_tau{2,3}` | same, two and three nodes | 5,000 | 1,000 | option rows gated; Wald rows reported |
| `policy_variance/pricing_learned_{ltmle,sdr}_tau5` | law P, `QuadraticLogistic` on the classifier route (`SCREENED_CLASSIFIER`, `mtp_pricing_properties.py:206`) | 5,000 | 1,000 | option rows gated; Wald rows reported |
| `interval_calibration/p4_{ltmle,sdr}__policy_variance` with `__shrunken_se_control`, `__noise_control` | law B `p4`, `CorrectOutcome`, oracle hazard, density route, SDR first node `UnitRangePseudo` (`mtp_boundaries_properties.py:285-298`) | 4,000 | pooled rule, about 2,800 | gated calibration of the option on the keys `G10.continuous` and `G24.mtp.in_sample`; Wald SE ratio reported per draw |
| `policy_variance/boundaries_{ltmle,sdr}_p4` | law B, plans `natural`, `p4`, primary learners, oracle hazard | 5,000 | 1,000 | option rows gated; Wald rows reported (M2) |
| `sdr_default_pseudo/p4_sdr__superlearner` | law B `p4`, `SDR`, `CorrectOutcome`, oracle hazard, pseudo learner `SuperLearner(task="regression", clip=None)` as `estimator.py:7378-7392` builds it | 4,000 | 600 | **reporting** (M5); both variances recorded |
| `tail_coverage/pricing_{ltmle,sdr}_tau5_tail` | law P, as the first row | `N_P` = least multiple of 400 ≥ `2 n_kappa,upper` (planner 43,600 to 118,000) | 1,000 | large-n check: Wald rows gated, option rows gated |
| `tail_coverage/p4_{ltmle,sdr}__primary` | law B, primary learners, law-B `OracleRatio` on the classifier route | `N_B` ≥ 104,400 | 1,600 | large-n check: both variances gated; cited for `G39.*.tau2` only (M4) |
| `interval_calibration/p4_{ltmle,sdr}__twin` with controls | law B, `CorrectOutcome`, law-B `OracleRatio` | `N_B` | about 2,800 | large-n Wald calibration twin of `p4` and `p4_sdr` (Wald only) |
| `interval_calibration/up_{oracle,learned_classifier}_tau5__twin` with controls | law P `price_up`, property learners | least multiple of 400 ≥ `2 n_kappa,upper` (planner 5,600) | about 6,400 | Wald twins of the passing below-rule cells (rev 1 open question 2, agreed by the review) |
| `tail_coverage/price_up_tau5_*`, `price_down_tau3_*` | law P, primary learners | as computed | 1,000 | **only if** 4.5 puts the committed rows below the rule |

### 6.2 The variance-learner screen (declared before any study run)

Candidates: d3 and d5 as in probe 5, and d5 with the gap features `A_s - c(L_s)`. The gap
features are law P's own summaries, so they are a candidate only if the shipped code can build the
same features for any law. It cannot, so they are dropped unless a law-free equivalent is found.
That leaves d3 and d5. The screen runs on the `diagnostic` stream: 400 draws each of
`pricing_{ltmle,sdr}_tau5` and `p4_{ltmle,sdr}__policy_variance`.

Declared rule: choose the candidate whose worst-cell SE ratio lies in [0.95, 1.15], whose
lowest-SE-quartile coverage is at least 0.92 in every cell, and whose largest `|SE ratio - 1|` is
smallest. If neither candidate qualifies, the option does not ship, and the refusal text carries the
screen's numbers. On probe 5's readings d5 qualifies on law P (1.08 to 1.11, 0.94 to 0.96). Law B
under d5 is not yet measured.

### 6.3 Controls and their target failure

| control | target failure | rule and power |
| --- | --- | --- |
| Wald rows of `pricing_{ltmle,sdr}_tau5` (same fits as the option) | the below-tail-size shortfall the option exists for | the 99% Clopper-Pearson upper bound of coverage lies below 0.95, which needs at most 1,684 of 1,800 covered. Pass probability 0.9992, 0.9945 and 0.9815 at true coverage 0.916, 0.920 and 0.923 (`binom.cdf`); the design test recomputes it from a Jeffreys posterior over the pilot and raises R by 400 until it is at least 0.95 |
| `__shrunken_se_control` (option SE × 0.70) | an SE too small | the SE-ratio interval lies wholly below 0.93 |
| `__noise_control` | an estimate noisier than its SE | the same; noise SD from 2.2 |
| a coverage-floor control on each gated coverage row: the option SE × 0.70 | a coverage clause with no power | coverage's 99% upper bound below 0.90 |
| `sdr_default_pseudo` | none (reporting) | R = 600 shows a shortfall (upper bound below 0.95, at most 554 covered) with probability 0.957 if the true coverage is probe 4's 0.904, and 0.788 at 0.915 |

### 6.4 Replications, pass probabilities, red-cell reading

- **Option truth rows.** The floor needs 1,653 of 1,800 or 925 of 1,000 (99% Clopper-Pearson lower
  bound ≥ 0.90). Pass probability is at least 0.9976 at 0.935 for R = 1,800 and 0.909 at 0.935 for
  R = 1,000; at the probed 0.964, both are 1.000. Bias `|bias| / SD ≤ 0.25 - 2.576 / sqrt(R)`. SE
  screen 0.1 to 10.
- **Option calibration (law B).** SE-ratio band [0.93, 1.07], with R from the pooled rule of
  `mtp_study_tools.replicates_from_pilot`. A wide reading, SE-ratio interval above 1.07 with the
  coverage floor met, is declared **conservative**: the cell publishes as reporting, and the kind is
  licensed with a stated limit (7.3).
- **Twins.** As rev 1 6.3: 925 of 1,000; 1,835 of 2,000 or 1,380 of 1,500 at R = 1,600.
- **Family-wise.** The design test states the joint pass probability of every gated clause, which
  must be at least 0.95.
- **Declared red-cell reading** (module docstring, before any run). A failed gated option row at the
  user n is a defect suspect for the option: diagnose with paired arms on fresh seeds, never rerun
  to change a verdict. The option then does not ship its license, and 4.4 lands only its BCa half.
  A Wald control that covers at nominal means the study's premise is wrong; diagnose before
  registering. The reporting cell's reading is stated before the run: probe 4 predicts 0.90 to 0.95.

### 6.5 Budget and where it runs

Per-fit seconds measured on one core (`b1_timing_large.py`, probe 5 outputs, `timing.py`). Law P
`tau5` at 5,000: fit 0.21 s (LTMLE) and 0.20 s (SDR), option variance 2.1 s with d5 and 0.44 s with
d3. The learned classifier fit takes 0.56 s. At 43,600: fit 1.1 s, variance 7.8 s. At 118,000: fit
2.7 s, variance 19.2 s. Law B at 4,000 to 5,000 on the density route: fit 1.9 to 2.2 s, variance
0.15 s (d3). At 104,400 on the classifier route: fit 1.3 s, variance 5.6 s. The `SuperLearner`
pseudo learner fit takes 25 to 40 s.

| part | CPU-hours |
| --- | ---: |
| declared `n_kappa` computations | 4 |
| learner screen and 400-draw pilots | 6 |
| `pricing_*_tau5`, R = 1,800, both estimators | 2.3 |
| `pricing_*_tau{2,3}`, R = 1,000 | 1.4 |
| `pricing_learned_*_tau5`, R = 1,000 | 1.5 |
| `p4` option calibration, about 2,800 each | 4.5 |
| `boundaries_*_p4`, R = 1,000 | 1.8 |
| `sdr_default_pseudo`, R = 600 | 6 |
| `pricing_*_tau5_tail` at up to 118,000, R = 1,000, both variances | 12 |
| `p4` coverage twins at 104,400, R = 1,600, both variances | 6.1 |
| `p4` Wald calibration twins at 104,400, about 2,800 each | 2 |
| `price_up` calibration twins at about 5,600 (oracle 1, learned classifier 14) | 15 |
| conditional `price_up` and `tau3` coverage twins | 1 |
| total | about 63 |

The run goes on the local 16-core machine through the local Study queue, about 4 hours wall. A
4-core cloud runner would need about 16 hours, which works but has little margin for restarts. The
brief is headed "PRIORITY: fix study". Memory stays below 1 GB per worker at 118,000 rows.

## 7. Docs and labels

### 7.1 Roadmap (`docs/roadmap.md`)

- Line 50: the fix row's text names the option and the study.
- Lines 463-468, 533 and 535: the two owners' texts state the option's readings and the default
  Wald readings. They stay open until Eric accepts (open question 6).
- Lines 480-485 and 517 (`X39-below-tail-size`): add the tail-size classification and the twins'
  readings as large-n checks. No row moves there in this plan.

### 7.2 Technical reference and reader pages

- `docs/technical-reference/longitudinal-tmle.md:2210-2222`: keep the heading. Rewrite the body
  with: the change-of-measure representation and its conditions (3.2, 3.3); the option; the default
  Wald text of section 1; the option's readings; the BCa refusal text; and the SDR caveat, qualified
  to unprojected pseudo learners, with probe 4's numbers and the `sdr_default_pseudo` reading.
  Add a row to "Choices that differ from LTMLE" (`:2226`) only if the reporting cell shows an SDR
  difference.
- New `docs/technical-reference/method-evidence/mtp-policy-variance.md` (statistician reader),
  with the generated sections; add it to the method-evidence index or toctree,
  `validation-grid.md` and `docs/technical-reference/index.md:30`.
- `docs/technical-reference/method-evidence/mtp-pricing.md:63-67` and the Limits row at `:301`: the
  four `tau5` `price_down` primary rows stay experimental under the default variance; name the
  option and link the new page.
- `docs/technical-reference/method-evidence/mtp-boundaries.md:218-221, 277-278`: the `p4` cells and
  rows are below the tail size; link the new page.
- `docs/technical-reference/method-evidence/red-cells.md` (owner table, rows, and `:232-240`):
  regenerates from `red_cells.py`.
- `docs/user-guide/longitudinal.md:374-395` (data-scientist reader): the warning paragraph and
  option table gain `variance="policy_weighted"`, with what it does in plain words: "reads the
  standard error from every row at the price the policy would set, so a few extreme rows no longer
  decide it". Its label comes from the support rows, linked to the owning page, not copied. Run the
  reader review on the changed section.
- The `LTMLE` and `SDR` docstrings: the `variance` parameter. `Examples` are needed only if the
  classes are on `EXAMPLE_TARGETS` (`tests/unit/test_documentation_api.py`). If they are, a small
  fast example with explicit learners.

### 7.3 Labels, stated plainly

| row | kind | before | after (option cells pass) |
| --- | --- | --- | --- |
| `G39.ltmle.tau5`, `G39.sdr.tau5` | `wald` (default) | experimental (`SHORTFALLS`, `_support_rows.py:2408-2419`) | **experimental, unchanged** (M3); the shortfall sentence gains the measured numbers and names the option |
| same | `wald_policy` | not a kind | supported; a stated limit "conservative: SE ratio <reading>" if the cell reads wide |
| `G39.{ltmle,sdr}.tau{2,3}` | `wald_policy` | | supported per its own cells |
| `G10.continuous` (LTMLE, two-node density) | `wald_policy` | | supported from `p4_ltmle__policy_variance` and `boundaries_ltmle_p4`, with a note naming the learners (`CorrectOutcome` or primary; oracle hazard) |
| `G24.mtp.in_sample` (SDR, two-node density) | `wald` | supported, `NO_SHORTFALL` (`support_dispositions.py:1656-1660`) | a **measured note** only: `p4_sdr` at n = 4,000 reads 0.936 below the tail size; the classifier twin is not cited (M4) |
| same | `wald_policy` | | supported from `p4_sdr__policy_variance` and `boundaries_sdr_p4`, the note naming `UnitRangePseudo` or `LinearRegression` first nodes. If `sdr_default_pseudo` reads a shortfall under either variance, a `SHORTFALLS` entry for the unclipped `SuperLearner` pseudo learner is not possible on this key, which declares no learners (`_support.py:1108-1125`). That gap goes to the new fix row |
| `bootstrap_bca` on any G39 or G24 row | | not licensed | not licensed |

The option adds no support row, so the Fix-8 reservations (T52–T54, C12, G55–G57) are untouched.

**`X40-sdr-heavy-ratios`** retires only if (a) `p4_sdr__policy_variance` passes, (b)
`sdr_default_pseudo` shows no shortfall or its new fix row closes, and (c) Eric accepts. **If
`sdr_default_pseudo` shows a shortfall** (upper bound below 0.95), file **Fix-9** "SDR default
pseudo learner under heavy ratios" in TRACKER at the rank of "interval below level on an output
labelled supported", above Fix-5's tier. Its scope: the unclipped default and a projected default
with its own registered pair. Keep the caveat. **`mtp-pricing-calibration`** retires only on Eric's
acceptance (open question 6). If an option cell fails, both owners stay as they are, and the docs
state the measured failure.

### 7.4 Procedure and the tutorial branch

`python -m tests.prose`, judge each finding, `python -m tests.prose --update`, record `accepted:
<reason>` in `tests/prose-report.md`; `nox -s docs` before hand-off. **Tutorial branch (m10):** the
sequential-pricing tutorial (`docs/examples/sequential-pricing.ipynb`, output at about line 628)
prints `supported` from `G39.ltmle.tau3` for `price_up` and `price_down`. If 4.5 puts the `tau3`
`price_down` rows below the rule, `G39.ltmle.tau3` gains a `SHORTFALLS` entry for
`ate_regimen[price_down vs natural_prices]` only if a twin at the gated size fails. The rule by
itself only adds a first note naming the gated n, as `_lh_note` does (`_support_rows.py:4613-4630`).
The label then stays supported, but the printed row changes, so the notebook is refit
(`pytest -q tests/unit/test_documentation_runtime.py -k sequential-pricing -m slow`) and the reader
review runs on any changed prose. If the rows classify as gated, the tutorial does not change.

## 8. Order of work

1. `policy_variance.py` with witnesses 1 to 7, and the API, refusals and kind (4.1 to 4.3).
2. `mtp_tail_size_common.py` with the rev 1 witnesses; compute and pin every `n_kappa`.
3. Law-B `OracleRatio`; the guard constants in the source studies (check that
   `git status -s tests/canonical/` is empty).
4. `tests/diagnostics/fix5_heavy_ratios/` and its reading test.
5. The study: module, properties, design test; the learner screen and pilots on the `diagnostic`
   stream; sizes and R fixed by the design test; declaration commit; design review
   (step-prompts section 7); smoke with two replicates per group; local-queue brief.
6. Run, read, register. Then, on the readings: the warning edit (4.4, either branch); support kind
   licenses and notes; `red_cells.py` text; docs; roadmap; the Fix-9 filing if the reporting cell
   calls for it. One PR, which merges once the gated cells pass.

Dependencies: none on other fix rows. Fix-8 part (e) (`ratio_trim=`) does not touch this design;
with `ratio_trim=` set the option is refused or labelled experimental per 4.3.

## 9. Open questions

1. **The SDR default pseudo learner (M5).** *Recommendation:* run the reporting cell inside Fix-5,
   and file Fix-9 only if it confirms a shortfall, per the TRACKER rule (Eric, 2026-11-11). Do not
   write "not SDR-specific" anywhere.
2. **Study-wide twins for passing below-rule cells.** *Recommendation:* keep them, as rev 1 had and
   the review agreed. They cost 17 of the 63 CPU-hours. Dropping them would leave the X39 rule
   applied to these studies with no in-regime evidence for those quantities.
3. **The option as the default later.** *Recommendation:* not in this row. Revisit once a second law
   with a different tail shape reads the option inside the band. Until then the learner dependence
   on five-node law P (SE ratio 1.08 to 1.39) is too large for a default.
4. **Classifier route for the law-B twins.** *Recommendation:* exact ratio on the classifier route,
   as rev 1, cited for `G39.*.tau2` only (M4).
5. **For Eric: a stated limit in place of experimental for the default Wald at `tau5`.** The facts:
   n / (2 n_kappa) is 0.04 to 0.11 at the sizes users run; measured coverage is 0.916 to 0.923; the
   in-sample kurtosis (median 451 to 479) is 3 to 8 times below the law's (1,362 to 3,682), so a
   user's own `n_kappa` estimate would be far too small; and `SparseInfluenceWarning` fires on 99.4%
   to 100% of these fits. Unlike the X4 precedent (`G23.in_sample` at 0.43 of the rule), a stated
   limit would sit on a fit whose interval does not change. *Recommendation:* keep experimental, and
   point users to the option.
6. **For Eric: the owners.** The 8 pricing rows and the `p4_sdr` cell measure the default Wald, and
   they stay published red as standing records. *Recommendation:* on green option cells, accept
   `mtp-pricing-calibration` as closed by the option, and move the rows to `X39-below-tail-size`
   with the default kind still experimental. That move needs `support_dispositions.py` to keep
   these keys in `FLAGGED_EXPERIMENTAL` while the owner is a `LIMIT_OWNERS` member, so the
   implementer adds an explicit per-key override and a test for it. Retire `X40-sdr-heavy-ratios`
   only under 7.3's three conditions. Tell the owner plainly that the option changes the interval a
   user can choose, and the default interval does not change.
