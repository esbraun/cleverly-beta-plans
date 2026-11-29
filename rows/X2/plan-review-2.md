# X2 plan review 2 (rev 2)

**Verdict: amend then implement.**

Plans commit read: `0d435dd3` (`rows/X2/plan.md` rev 2, `size.py`, `checks/grid2.py`, `checks/pcell.py`),
with the diff `3e0c4228..0d435dd3` and the rev-1 review's remediation table. Code read: cleverly-tmle
`305c37ce3`. This is a repeat review: unchanged sections were not re-reviewed. The new scripts cited
below are in `rows/X2/checks/r2_*.py`. Each one runs with `/home/user/cleverly-tmle/.venv/bin/python <script>`
(r2_t18, r2_a31m, r2_a31c and r2_timing need the cleverly-tmle working directory).

Counts: **1 blocker, 3 majors, 6 minors, 1 nit.**

## Rev-1 findings: are the fixes right?

| finding | status | note |
| --- | --- | --- |
| F1 df under calibration, T7, cell P | **partly** | Cell P and `p_not_recalibrated` are fixed: `pcell.py` reproduces `rec SE/sd 0.988 not/rec 1.627` at β=1. T7 can now fail for unit-level calibration. The df rule is still wrong, silently, when the calibration cells are made of whole PSUs (N1) |
| F2 groups, JKn rscales | fixed | The rules are right. T8b's mutation cannot fail as written (N7) |
| F3 PR-2 engines | fixed | Each inherited refusal matches its code: `study.py:1863-1885` (X6), `longitudinal/collaborative.py:215-221` (X51), `scope-and-refusals.md:330` (F40) and `:848` (X62) |
| F4 route R | **partly** | Shipping (R) on merit is right. The X54 precedent it rests on is misstated: at `305c37ce3` the jackknife is *refused* for in-sample TMLE (N2). The T18 equality is false for the default penalized `LogisticRegression` (N3) |
| F5 folds and (C2) | fixed | One wording contradiction remains (N8) |
| F6 repeats | fixed | The constructors are complete: `ParameterEstimate(` is built at `influence.py:2960`, `:3262`, `tmle.py:8916`, `_strata.py:910` and `atmle_result.py:1069`, and nowhere else. `restamp_parameter_statuses` is at `influence.py:3084` |
| F7 S1 levers | fixed | `grid2.py` reproduces (2.0, 1.2): iid/str 0.693, cl/str 1.559; and (2.5, 1.5): 0.677, 1.617. UW: bias 0.778, SD 0.18, bias/SD 4.33 (`r2_uw.py`) |
| F8 S2 GLMs | fixed for specification | The S2 law now makes the controls unreachable (N4) |
| F9 centring | **partly** | Rejecting the first remedy is sound. "Every admitted curve sums to 0" is false under the declared stopping rules (N5) |
| F10 F40 inheritance | fixed | |
| F11 dependence readers | fixed | Lines checked: `_support.py:838-850`, `:1965-1975`, `:2025-2032` and `:2288-2293` say what 3.4 says |
| F12 bootstrap `mse` | fixed | T4's new mutation cannot fail (N6) |
| F13 docs list | fixed | |
| F14 `cv_evaluation` | fixed | |
| F15 red-cell reading | fixed | |
| F16 operations and band | fixed | |
| F17 locators | fixed | Except one locator (N11) |

## Checks with no finding

- **Sizing.** `size.py` reproduces the plan's numbers:
  - at R = 5,600 and kurtosis 3.5, family10 0.9651 and the lowest cell 0.9870;
  - at kurtosis 4, 0.8987 (R = 5,600) and 0.9318 (R = 6,000);
  - bootstrap ν_eff 13.9 / 18.2 / 26.1 / 26.8 / 47.9;
  - S2 0.9993; G1 1.0.

  A Monte Carlo spot-check of the A15 G0 pass (`r2_size_mc.py`: t₁₆ estimates for kurtosis 3.5, SE² ~ χ²₁₅/15, 2,000 study replicates) gives `MC pass A15-like: 0.993 mean ratio 0.9836`. That is at or above the analytic 0.987. Taking each cell's worst arm is a close approximation, because arms share the SD denominator, which dominates the noise ((κ−1)/4 = 0.625 against 1/(2ν) = 0.016).
- **Config A calibration under the new law.** The plan-time evidence (`grid2.py`) is oracle. I checked fitted nuisances (`r2_a31c.py`, two processes × 700 draws, in-sample GLM TMLE at L=31): `TMLE SD 0.1901 oracle Hajek SD 0.1918 (L)-BRR SE 0.191 SE/SD 1.005 +- 0.018 kurt 2.87 bias/SD 0.009`.
- **A31m shows (R)'s gap.** `r2_a31m.py` (300 draws, outcome without W₁) gives `misspecified ... (L) SE/SD 1.576` against `correct ... 1.094` on the same draws. A 300-draw value carries about ±0.05 of noise, and the 1,400-draw check above gives 1.005 for the correct fit. So (L) is clearly conservative in A31m, and (R)'s arm there is a meaningful test of the nuisance term.
- **Budgets.** An in-sample GLM TMLE fit, including the data build, takes 0.012 s at n = 600 and 0.020 s at n = 2,520, single-threaded (`r2_timing.py`). The plan's 0.1 s per refit is generous, so 88 CPU-h of refits and about 260 CPU-h for S1 are plausible. The S2 arithmetic is right: 5,600 × 95 × 0.3 s = 44 h.
- **Linear-remainder verdict.** It holds. (R) re-solves the same stack and adds no reduced regression on an estimated index. DR-TMLE, C-TMLE and AdaptiveIPTW are refused under (R).
- **Where (R)'s intervals ship.** In-sample GLM TMLE (BRR, Fay, JKn) and LTMLE (BRR, JKn) carry registered rows. Bootstrap (R) and `"other"` are experimental. A failed replicate withholds the interval, with no dropping. This is consistent and correct.
- **The other rules, checked.** The bootstrap ν_eff Satterthwaite form, the `"replicate_refit_plugin"` status, the Gaussian band, and the refusal codes and roadmap ids in 1.2 and 6.1.
- **Plots and assessment (6.1, 6.2).** The (R) column covers every operation, each with a test or a reason.
- **Docs (7).** The list is complete once N2's method-page sentence is added.
- **Sources.** The changed locators match `sources.md` and `sources-local.md` (Kolenikov l. 846-848; Krewski-Rao C1-C6 and Theorems 3.3-3.5; Rao 1994 Sec. 3), with one wording exception (N9).

## New findings

### N1. blocker: under calibration on cells of whole PSUs the df still inflates, and the row-adjustment check cannot see it

Evidence.

- The rev-2 rule (3.3) refuses only when multipliers differ *within* a group. Otherwise it reports the QR rank of the G×R group-multiplier matrix minus 1.
- Post-stratification or non-response adjustment on a PSU-level variable (region, urbanicity, a PSU-level cell) is common in agency files. It keeps every multiplier constant within its PSU but still raises the rank.
- `r2_psucal.py` (BRR, each replicate post-stratified on a PSU-level binary) prints:
  - `L=4 R=8 max within-PSU multiplier spread 8.9e-16  df uncal 4  df cal (plan rule) 6  zero-pattern-indicator rank-1 4`
  - `L=8 R=16 ... df uncal 8  df cal (plan rule) 11  zero-pattern-indicator rank-1 8`
- `r2_psucal_jkn.py` (JKn, R = 2L) prints `JKn L=15 R=30 within-PSU spread 4.4e-16  df uncal 15  df cal (plan rule) 22`.
- So the fit reports t(22) for a design with 15 df, and t(6) for one with 4, with no refusal and no warning.
- T7's calibrated witness post-stratifies on a unit-level variable, so it never sees this case.
- Cell P cannot see it either: P declares `degf=31`, and BRR at R = L+1 caps the rank at L.
- Q2's reason, "No structural count recovers L without the design strata", is false for BRR and Fay: the rank of the zero-indicator pattern is unchanged by calibration (4, 8 and 15 above).

Remediation. Compute the df from the deletion structure, never from the multiplier values:

- **BRR:** rank of $1\{m_{ri}=0\}$ over groups, minus 1.
- **Fay:** rank of $1\{m_{ri}>1\}$, minus 1.
- **JK1:** the number of groups minus 1.
- **JKn:** groups minus declared `strata=` levels. Require `strata=` or `degf=`, because under calibration the strata cannot be read from the up-weighting pattern.
- **Bootstrap:** $n-L$ from `strata=`, or `degf=`.
- **`"other"`:** `degf=` required.

Keep the row-adjustment check, but use it only to reject a group split. Add T7 witnesses with PSU-level post-stratification for BRR and JKn, with the multiplier-rank rule as the mutation that must fail (6 ≠ 4, 22 ≠ 15). Rewrite Q2.

### N2. major: the X54 precedent is misstated. The in-sample TMLE jackknife is refused at `305c37ce3`

Evidence.

- `cluster_jackknife.py:134-153` (`JACKKNIFE_FAMILY_REFUSALS`): `"tmle_in_sample"` reads "cluster_variance='jackknife' is refused for an in-sample TMLE. The registered few-cluster-floor-tmle study finds it not non-inferior ... a leave-one-cluster-out refit withholds the interval on about one draw in ten, and the 99% lower end of the paired all-draw coverage difference is -0.07", roadmap F28. `"tmle_stacked"` is "not yet offered".
- `_jackknife_configuration_refusal` applies the refusal at `tmle.py:1687-1691`, which is inside the range the plan cites (`:1653-1701`). The plan's list of what that function refuses omits it.
- So for the point TMLE there is no shipped jackknife at all. These plan statements are wrong for TMLE: the Summary ("restricted to what the shipped delete-one-cluster jackknife covers ... on TMLE and LTMLE"), 1.1 and 8 ("reuses its learner rule, refit helpers and failure semantics without changing them").
- If (R) is built by reusing `_jackknife_configuration_refusal`, as 1.2 row 2 suggests, it refuses every TMLE refit.
- T18 compares against `cluster_variance="jackknife"` on an in-sample GLM TMLE. That call raises unless the test empties the table, as `tests/unit/test_cluster_jackknife.py:63` does.
- The theory (2.3) still stands as a natural extension. The refusal is a measured few-cluster floor (6 clusters of 10 rows), not a defect in the expansion. But the plan must say so, because the same failure mode applies to (R): withheld refits count as G1 misses. A BRR half-sample on A15 is 15 PSUs of 20 rows.

Remediation.

- Restate the precedent: X54's expansion ships for LTMLE, and its point-TMLE use was refused by measurement at 6 clusters.
- Say why that measurement does not bind at $L\ge15$ with 20-row PSUs, and have the S1 pilot measure the withheld-refit share per type.
- Size G1 with that share (the cell fails G1 if the share approaches 0.95 − 0.90 − the binomial margin).
- State that (R) does not apply `jackknife_family_refusal`.
- Build T18 on the monkeypatched jackknife, or on direct `refit(data.subset(keep))` calls.
- Add one sentence to the method page and to `inference.md` "Cluster jackknife" explaining why (R) ships for in-sample TMLE while the jackknife is refused.

### N3. minor: T18's "a scale the fit normalizes away" is false for the penalized `LogisticRegression` that the learner rule admits and config A uses

Evidence.

- `check_weights` normalizes to mean 1 over all rows, zeros included (`data/validate.py:568-583`). So under a zero-weight replicate the kept rows carry $n/n'$ times their weight under deletion.
- sklearn's default L2 penalty does not scale with the weights.
- `r2_t18.py` (J = 7, 30 rows each, in-sample TMLE, JK1-shaped zero-weight refit against deletion) prints:
  - `LogisticRegression() default C=1 ... rel diff 2.5741350531215314e-05`
  - `LogisticRegression(C=inf) ... rel diff 2.423273835659649e-15`
- The weight-dependent bound (Kish $n$, `tmle.py:6321-6329`) is scale-free and causes no difference.

Remediation.

- Run T18 at `rtol=1e-10` with unpenalized learners (`C=np.inf`, or the package GLM), and add a penalized case at a stated tolerance.
- In 2.3, say that the stack's GLM scores include the fixed penalty, and that this is O(1/n).

### N4. major: S2's controls cannot be met by the rev-2 law

Evidence.

- S2 has every node binary, with PSU dependence only through a PSU-level binary $V$ and a two-level stratum group $S$. It reuses S1's rules (`iid_control` upper end < 0.80; `cluster_ic_witness` lower end ≥ 1.05).
- A binary-outcome curve has a large within-PSU variance ($1/(g_1g_2)$ terms), while $E[D\mid V,S]$ is bounded by the risk-difference range. So the PSU intraclass correlation stays tiny.
- `r2_s2law.py` uses oracle curves of an S2-shaped law at L = 31, m = 20, γ = 0.8, 150 draws. It prints:
  - `bV=1.0 bVA=0.5: iid/str 0.948  cl/str 1.003`
  - `bV=2.0 bVA=1.5: iid/str 0.910  cl/str 1.001`
  - `bV=3.0 bVA=3.0: iid/str 0.888  cl/str 1.012`
- Even logit coefficients of 3 on $V$ leave both controls red. Under 5.1's reading, a red control is a defect suspect, so S2 cannot pass for a reason unrelated to the operator.
- The plan gives S2 no coefficients, no levers and no plan-time oracle. The pilot only "reads" the ratios.

Remediation. Choose one:

- Give S2 PSU dependence a saturated GLM still fits: a PSU-level categorical covariate with several levels, and a stratum score with several levels, both as dummies in every node. Then show with a plan-time oracle that the S1 thresholds are met.
- Or declare S2-specific controls that do not need strong PSU dependence: the paired mutations `fay_with_brr_constants` and `jkn_with_jk1_constants` are powered whatever the intraclass correlation is. Report the IID and cluster ratios.

Either way, compute their power in `size.py`.

### N5. minor: the declared stopping rules leave the curve unsolved, and the plan leaves their composition with (L) and (R) unstated

Evidence.

- `stopping="scaled_var"` or `"sample_size"` leaves the score unsolved by design and widens each interval by the remaining score (`tmle.py:1281-1284`, `:7889-7891`). The `scaled_var` threshold is $sd/(\sqrt{n_u}\min(\log n_u,10))$ (`fluctuation/_score.py:433-449`).
- Rev-1 F9 named "rule-widened fits", but the plan never mentions `stopping=` (grep finds only line 293).
- Under `scaled_var`, $|t_0|/\sqrt{\hat v}$ can reach about $1/(\text{deff}\cdot\log n)\approx0.1$. So the new $|t_0|\le0.01\sqrt{\hat v}$ warning fires on correctly converged fits.
- The plan does not say whether the rule widening is added to the replicate half-width.
- The bias itself is negligible: relative $(\bar\epsilon/\sigma)^2\mathrm{cv}^2$. It is the check's scale that is wrong.

Remediation.

- Either refuse declared stopping rules beside `replicates=` (`inference_gap`), or state that the widening adds to the replicate half-width as it adds to the IC half-width.
- Scale the check to the stopping threshold, or to the curve's SD, rather than to $\sqrt{\hat v}$.
- Add a T13 case with `stopping="scaled_var"`.

### N6. minor: T4's mutation "default `mse=True` for bootstrap" cannot fail on its witness

Evidence. With all $2^4$ half-samples enumerated and a mean-zero curve, the replicate mean equals $t_0=0$. T4's own text says so: "centred at the enumeration mean, which equals 0 there". The MSE and non-MSE forms are then identical (both $\frac{16}{15}\times$ T2). Flipping the default changes no number.

Remediation. Add a witness on a non-enumerated draw (for example R = 10 random Rao-Wu replicates, where $\bar t\ne t_0$), or assert the resolved `mse` attribute.

### N7. minor: T8b's rscale refusal is unreachable without `id=`

Evidence. In JK2-shaped columns, the second PSU of each stratum is never zeroed (`jk2.py`: `rows in all-nonzero group 30`). So 1.2's never-zeroed refusal fires before `jkn_rscales` runs, and the mutation "derive $(n_h-1)/n_h$ anyway" cannot change the outcome.

Remediation. Pass `id=` in T8b, and assert the JKn-derivation text and code specifically.

### N8. minor: the fold rule contradicts itself

Evidence. 1.1 *Folds* first reduces $V$ to $\min(n_\text{folds},\min_hn_h)$. It then says that a fit "with `n_folds` above $\min_hn_h$ ... keeps its folds and takes the qualifier `unbalanced_psu_folds`". T9 and config B (`n_folds=5` gives $V=2$, no qualifier) follow the first reading.

Remediation. State that with `strata=` the count is reduced and no qualifier attaches. The qualifier attaches only without `strata=` on a stratified type, or with a declared split plan that exceeds $\min_hn_h$. Fix 3.4's qualifier line to match.

### N9. minor: the order of (R)'s remainder, and the characterization of Krewski-Rao

Evidence.

- 2.3 states $\rho_r=O_p(n^{-1})$ and a remainder of "$O_p(n^{-2})$ against a variance of order $n^{-1}$". The asymptotics are in PSUs $J$, not rows. The leading omitted term is the cross term $2\,\text{scale}\sum_r\text{rscale}_r\,\ell_r\rho_r=O_p(J^{-3/2})$, which is relative $J^{-1/2}$, not $J^{-1}$. Consistency still holds, so the verdict is unchanged.
- "Krewski and Rao's Theorem 3.4-3.5 argument (Taylor expansion ... with the remainder controlled replicate by replicate)" describes a proof that `sources-local.md` (b) does not record. It records C1-C6 (C6: continuous first derivatives) and fully recomputed replicates.

Remediation. Restate the orders in $J$, including the cross term. Describe Krewski-Rao by what was read: the theorems' conditions and conclusion for a smooth $g(\bar Y)$.

### N10. minor: Q5's Fay pattern under recalibration

Evidence. A recalibration factor that moves $(2-\rho)m$ below 1, or $\rho m$ above 1, splits a PSU into two pattern groups. The fold draw can then split a PSU, and the within-group check cannot see it, because each half is internally constant. Requiring `id=` only when $1-\rho<0.2$ is an untested threshold. At $\rho=0.5$, an adjustment factor below 0.67 already flips.

Remediation. Require `id=` for every row-adjusted Fay design (they already need `degf=`), with a T8 witness.

### N11. nit

- `jackknife_learner` is at `cluster_jackknife.py:269-293`, not `:290-318`.
- 3.3 floors $\nu_{\rm eff}$ (13 at df 15), while 5.1 and `size.py` use 13.9. Use one value.

## Open questions

1. **`mse` default.** Agree.
2. **df under row-adjusted replicates.** Disagree with the stated reason (N1): use the structural df per type, and require `degf=` only for JKn without `strata=`, the bootstrap without `strata=`, and `"other"`.
3. **t at every df.** Agree.
4. **(R)'s scope.** Agree with not widening it, but restate the in-sample TMLE precedent (N2).
5. **Fay groups.** Agree for uncalibrated Fay. For row-adjusted Fay, require `id=` (N10).
6. **Folds.** Agree, with N8's wording.
7. **Successive-difference and ACS.** Agree.
8. **Paired controls.** Agree for S1. For S2, see N4.

## Remediation (plan rev 3, 2026-11-29)

| finding | outcome | sections changed | reason for any rejection |
| --- | --- | --- | --- |
| N1 | adopted | 1.1 (`degf`/`strata` fields, Fay adjusted groups, split check), 1.2 (the row-adjusted refusal replaced by `"other"` without `degf=`, JKn/bootstrap without `strata=` or `degf=`, adjusted Fay without `id=` and `degf=`, mixed zero patterns within a group), 3.1, 3.3 (structural df per type, from `r2_psucal.py` and `r2_psucal_jkn.py`), T7 (PSU-level witnesses for BRR and JKn; the multiplier-rank rule is the mutation), cell P (no `degf=`, so it reads the structural df), Q2 | none. One addition: adjusted Fay also needs `degf=`, because a factor that crosses 1 corrupts the up-weighting pattern the Fay df is counted from (N10's own mechanism) |
| N2 | adopted; (R) still ships | Summary, 0, 1.1 (where (R) reaches: `_jackknife_configuration_refusal(measured=False)` skips `jackknife_family_refusal`), 1.2, 2.3 (the precedent restated; why the 6-cluster measurement does not bind; plan-time measurement), 2.4, 5.1 (G1 sizing by withheld share; pilot rule), 7 (method page and `inference.md` sentence), 8, T18 (direct `refit(data.subset(keep))` calls) | none. `checks/r3_refit.py`, with fitted config-A nuisances and the default penalized logistic, refitted per replicate: A15 (1,200 draws × 63 fits) gave 0 withheld refits and (R) SE/SD 0.995 / 0.982 / 0.984 (BRR / Fay / JKn), against c4(15) = 0.9835. A31m (200 draws) gave 0 withheld refits and (R) 1.012 / 0.986 / 0.987, against (L) 1.393. `size.py`: G1 at R = 5,600 tolerates a withheld share up to 0.015 at coverage 0.93 |
| N3 | adopted | 2.3 (the penalty is O(1/n) in the full fit and every replicate), T18 (`rtol=1e-10` unpenalized, `rtol=1e-3` for the default penalized learner) | none |
| N4 | adopted (first option, plus a mutation) | 5.2 (new law, with an effect that changes sign with the PSU-level V, V's probability moving with the stratum, levers (c_V, c_S) = (2.0, 1.0); `BinaryCellLogistic` learner, correct per node; `jkn_with_jk1_constants` added), `size.py` (S2 control power) | none. Plan-time oracle (`checks/r3_s2law.py`): IID/stratified 0.721, cluster/stratified 1.141 |
| N5 | adopted | 2.2 (centring: the stopping rules, their widening added to the replicate half-width and under (R), the check scaled to the looser declared-rule threshold), T13 (`stopping="scaled_var"` case and its mutation), T2b | none |
| N6 | adopted | T4 (R = 10 Rao-Wu witness with t̄ ≠ t₀, and `rw.mse is False`) | none |
| N7 | adopted | T8b (`id=` passed; the test asserts the JKn-derivation text) | none |
| N8 | adopted | 1.1 *Folds* (a reduced fold count under `strata=` takes no qualifier; the qualifier attaches only without `strata=` or for a declared split plan beyond min n_h or unbalanced), 2.4, 3.4, T9, Q6 | none |
| N9 | adopted | 2.3 (orders in J, with the cross term: relative J^-1 for the jackknife types, J^-1/2 for BRR, Fay and bootstrap; Krewski-Rao described by the conditions and conclusion read), 2.4, 7 | none |
| N10 | adopted | 1.1 *Groups* (an adjusted Fay design needs `id=` at every rho), 1.2, Q5 | none |
| N11 | adopted | 1.1 (`jackknife_learner` at `cluster_jackknife.py:269-293`), 3.3 and T7 (nu_eff unrounded everywhere, 13.9 at df 15) | none |

Sizing changed: `size.py` adds the G1 tolerance to withheld refits and the S2 control power. The S1 G0 family is unchanged. New check scripts: `checks/r3_refit.py` and `checks/r3_s2law.py`.
