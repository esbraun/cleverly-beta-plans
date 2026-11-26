# Fix-18 plan review (Rev 1)

Reviewed against cleverly-tmle `e735eed9`. Probes are in the reviewer's scratchpad. They regenerate the registered `mtp-density-tails` longitudinal draws (`mtp_density_tails_properties._seed("interval_calibration", "longitudinal_<est>", rep)`) and evaluate `continuous_eif` on them. corr(P_n D0, estimate) = 0.94 confirms they are the same draws.

**Verdict: revise.** Stage 0's numbers reproduce. But Stage 1's decision variable is already known from committed artifacts, and it does not measure SE calibration. So the declared table routes to 2a or 2b whatever the cause.

## Findings

1. **Blocker: v_A is already known (about 0.79), and v does not measure the SE shortfall.**
   The efficiency SD of the scale contrast over sqrt(2000) is 0.00966 (`continuous_contrast_sd("scale at 2")`). The default route's empirical SD is 0.00881 (LTMLE) and 0.00898 (SDR), and its mean SE is 0.00856 and 0.00858 (`properties.csv`). So the estimator spreads *below* the bound, and its curve sits further below. Over 1,600 registered draws per estimator, the per-draw n·SE²/var_rows(D0) has median 0.786 (LTMLE) and 0.787 (SDR), with IQR 0.68 to 0.91. One refit (SDR, new seed) gives a fitted-to-exact contrast curve variance ratio of 0.685 (mean squared gap 0.12, correlation 0.945). `up` reads 1.17 (one refit: 1.046).
   SE²/Var(ψ̂) = v × σ²_eff/(n·Var ψ̂) = 0.79 × 1.20 ≈ 0.95 = 0.972². Two large factors nearly cancel. v sees only the first, so "v_A ≤ 0.95" is certain. A v_B ≥ 0.98 would only show that the oracle classifier's curve matches the EIF. It would not show that "the estimator's curve is right given its ratio", or that the shrinkage causes the SE miscalibration, because shrinkage lowers both factors. The `up` control is also uninformative: v reads 1.17 there, above 0.98, because the curve is *inflated* there.
   *Change:* read calibration directly. Per draw, record R_n = ψ̂ − ψ0 − P_n D0 and the fitted curve. Declare readings on Var(R_n), Cov(P_n D0, R_n), mean R_n and SE²·n vs Var(ψ̂). On the registered draws these already read: Var(P_n D0)/Var(ψ̂) = 1.20, Var(R_n)/Var(ψ̂) = 0.13 to 0.14, 2Cov/Var(ψ̂) = −0.33, mean R_n = +0.10 to +0.12 SD. On `up`: 0.86, 0.07, +0.07, −0.02. This is the second-order term that the plan's v cannot see. Here it is large and anti-correlated with the first-order term on the scale plan only.

2. **Major: Stage 1 arm A is redundant, and a zero-fit Stage 1 exists.** Everything in finding 1 comes from `property-replicates.parquet` plus regenerated frames, at about 0.4 s per draw and no refit. *Change:* make Stage 1a this computation over all 3,200 draws per estimator. Commit the probe and its CSV. Refit only for what needs the fitted curve itself or a changed learner (arm B), on far fewer draws (see 5).

3. **Major: arm B's premise conflicts with a registered cell the plan does not cite.** `longitudinal-mtp`'s `classifier_route__correctly_specified` (`tests/studies/longitudinal_mtp_properties.py:229-237`, `OracleLogOdds("up")`, both nuisances correct, two plans) reads SE ratio 0.968 (99% interval 0.931 to 1.011) and coverage 0.9395 (0.924 to 0.952). The default stack on `up` reads 1.022 and 0.951. So the correct classifier does not by itself give calibrated `up` intervals at n = 2,000, and the `up` negative control may read short under B. *Change:* cite this cell, read its per-draw R_n decomposition the same way (zero fit), and predeclare what B on `up` is expected to show.

4. **Major: the branches are not exhaustive or decisive.** "for LTMLE or SDR" allows split verdicts, and 0.95 < v ≤ 0.98 together with mixed signs falls into "anything else". Given finding 1, the 2a/2b split rests only on v_B, and 2b ("defect candidate") would be triggered by a v_B shortfall that a cross-fitted parametric classifier can produce at n = 2,000 without any defect. *Change:* rebuild the table on the R_n decomposition. (a) Var(R_n) and the covariance shrink toward 0 with n, or under the oracle classifier: finite-sample ratio shrinkage, which is 2a/2c. (b) They persist at n = 8,000 on the oracle classifier: a missing term, which is 2b. Require both estimators to agree, and say what a split means.

5. **Major: sizing and cost are wrong.** The per-draw v spreads about 0.17 (IQR 0.68 to 0.91), not 0.05, so the "±0.005 at R = 400" claim is off by about 3×. One default-route SDR fit at n = 2,000 took 177 CPU-s here (4 cores, two other single-thread jobs running), not 90 s. 400 × 2 × 177 s ≈ 39 CPU-h for A alone. *Change:* drop A (finding 2). For B, size from the decomposition's SD with a design-test computation, not a borrowed spread. Time one fit per arm before the brief, and quote CPU-h from that timing.

6. **Minor: Stage 0 numbers are right, but two readings overreach.** Reproduced: kurtosis 0.011 and 0.012. MAD/IQR ratios 0.96 to 0.99. Misses 4.0/1.8% (LTMLE) and 4.7/1.9% (SDR). Correlations 0.778/0.792 and 0.784/0.791. Implied coverage 0.937 and 0.948 (normal arithmetic checked; the decomposition is order-dependent, SE alone gives 0.939). The correlation SE, (1−r²)/√R ≈ 0.0069, matches a bootstrap of the difference (0.0066 to 0.0070). But:
   - SDR's gap (0.007) is about 1 SE, so it is not evidence. Swapping components one at a time, SDR's contrast variance ratio is 0.946 from the scale arm's variance alone and 0.970 from the correlation alone. For SDR it is mainly an arm effect, not "a contrast effect".
   - The LTMLE natural arm's 4% excess barely moves the contrast (swap gives 1.001). The statement that "both push the contrast's SE down" is wrong.
   - "The `up` contrasts show the same pattern": SDR `up` reads 0.764 against 0.762, the opposite sign.

   *Change:* correct item 3, and add the efficiency-bound comparison of finding 1. That comparison is the Stage 0 reading that matters.

7. **Minor: the interval labels are wrong.** The plan's table header says "95% CI". The `properties.csv` intervals are 99% (`mtp-density-tails.md:231` says "99% interval"; the coverage half-width 0.0115 at R = 3,200 matches 99%). *Change:* relabel.

8. **Minor: missing user-facing context and priority.** Every estimate of this route is labelled `experimental` (the refit's repr). `_support_rows.py:7227` states that `mtp-density-tails` "licenses none and moves no label". `mtp-density-tails.md:219-237` already narrates the SDR scale row as "none is a coverage failure", which contradicts a coverage of 0.934 whose 99% interval excludes 0.95. *Change:* state the current label and that the shortfall does not change what users see. Set the priority accordingly. Make correcting the page's wording a deliverable on every branch.

9. **Minor: Stage 1 mechanics need two explicit checks.** (i) Each plan gets its own classifier (`sequential.py:2786-2813`), and the natural plan's stack is two identical blocks, so `OracleLogOdds(label)` gives slope 0, intercept 0 and ratio exactly 1. The planned unit check is right; also assert `result.config.ratio_route.route == "classifier"` (B passes `ratio=None` with a learner that declares no `bin_design`, which resolves to the classifier: `_ratio_route.py:130-170`). (ii) `result.influence_curves` gives the stacked out-of-fold curves, centred, with keys `ate_regimen[scale at 2 vs natural]`. Compare variances, not centred levels, because `continuous_eif` is centred at ψ0. Confirm SE² = var(curve)/n on the default (`repeats=1`, no `policy_weighted`) before using SE as a curve proxy.

10. **Nit: rules.** Seeds, commit-every-file, and "a default change needs its own study" are kept. Add: commit the zero-fit probe under `rows/Fix-18/evidence/`, and keep Stage 2a's `policy_weighted` reading out of any default change. The cited 0.971 comes from a different cell (`mtp-boundaries` p4, pseudo-outcome projection), so read it here before quoting it.

## Recommended design

Stage 1a, zero fit: the R_n decomposition and SE²·n vs Var(ψ̂) on all registered draws, for scale and `up`, both estimators, and on `longitudinal-mtp`'s `classifier_route` and density-route `scale at 2` cells. Stage 1b: about 200 draws of B only, if 1a leaves the cause open. Stage 2c's n = 8,000 run is then the decisive rate check (does Var(R_n)/Var(ψ̂) fall?), and its cost should be re-timed.

## Rev 2 re-review

**Verdict: revise Stage 2 only.** Stage 1b and the docs PR can go ahead as written. Rev 2 resolves the Rev 1 blocker and all four majors. Each finding of Rev 1 is resolved as follows:

- (1) The readings now rest on the R_n decomposition.
- (2) Arm A is gone.
- (3) The registered oracle cell is cited and decomposed.
- (4) Both estimators are read, and every branch has a "between" row.
- (5) Fits are re-timed before each brief. `decompose.log` matches my 1,600-draw probe to within 0.03 on every share.

**Reading 2 holds arithmetically.** On the oracle cell, Var(P_n D0)/V = 0.998 and the median curve-to-EIF variance ratio is 0.997. The SE ratio is therefore about 1/√(nV/SD0²) = 1/√1.065 = 0.969, against 0.968 observed. A 6.5% excess is about 2 SE of a variance ratio at R = 2,000 (√(2/2000) = 0.032), and the cell's 99% interval contains 1.

Its attribution is confounded, though. That cell fits the *correct* outcome regressions (`both_correct`), so its remainder vanishes whatever the ratio error. Reading 2 shows that the curve machinery is right when both nuisances are right. It does not show that the classifier alone removes the remainder, and reading 1's "only the default classifier stack produces it" goes too far. Stage 1b keeps the registered outcome learners, so it tests the classifier alone correctly. Reword both readings until it has run.

**Stage 1b thresholds are sound.** The claim "SE of Var(R_n)/V ≈ 0.01 at R = 400" is conservative: for a share s the SE is about s·√(2/R), which is 0.009 at s = 0.13 and under 0.001 at s = 0.007. The SE of mean R_n/SD is about √(s/R), at most 0.018. Both separate the 0.03/0.05 and 0.06/0.08 cut points. The rows are exhaustive through "between".

**Major, new: Stage 2's "halved" rule rests on the wrong rate and leaves out the bias.** Rev 2 assumes R_n = O_p(1/n), so that Var(R_n)/V falls by about 4×. The registered outcome learners are misspecified, though: `QuasiBinomialGLM` uses main terms and the law has an `a2²` term (`longitudinal_mtp_common.py:76-85`), and node 1 is a `LinearRegression`. With a wrong outcome regression the remainder is *linear* in the ratio error, as the project's own page says (`mtp-density-tails.md`, the paragraph before "The reported calibration rows"). Then Var(R_n)/V ∝ n·‖r̂ − r‖². That share falls only if the stack's ratio error falls faster than n^(-1/2), and it can grow at adaptive rates. Bias/SD grows like √n·‖r̂ − r‖ in the same way.

Two consequences follow:
- Halving (0.065) is lenient against the stated 4× and is not tied to any rate.
- The gate leaves out mean R_n/SD. A run in which the variance share halves while the bias grows would close the row as "finite-sample".

*Change:*
- Derive the expected shrinkage under both regimes: product-rate (correct-Q analogue) and linear-in-ratio-error (the registered Q).
- Gate jointly on Var(R_n)/V, 2Cov/V and mean R_n/SD.
- Make "closes as finite-sample" require that the bias/SD does not grow. Its SE is about 0.05 at R = 400, so declare a growth margin above that.
- If the reading is linear-remainder, the deliverable says the route claims consistency here, not calibrated intervals. That matches the page's existing wording, and the "documentation only, close the row" branch changes accordingly.
