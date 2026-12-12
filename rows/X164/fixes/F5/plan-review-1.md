# Review: X164-F5 fix plan (rows/X164/fixes/F5/plan.md), against cleverly-tmle 828bb2c7

Verdict: approve with fixes. Option (b) with the 0.01 cap is the right choice, and it can never clip more than today. But the study pass lines, the footprint, the blip and resampling touchpoints, the status design and W3 need the fixes below before PR 1.

## 1. Statistics of the rate default

- [major] The claim "the omitted term becomes o_p(n^-1/2) wherever positivity holds" is too strong. Restate it in the docs and the plan.
  - Under strict *cumulative* positivity (g_cum >= delta), the term is exactly 0 with probability tending to 1 once b_n + ||g_hat - g|| < delta. On A1, min g_cum is about 1/760 = 0.0013, so that only happens near 128k (b = 0.0012). This matches the table.
  - Without a floor, the term is about P(g < b_n) x |Q - Q0|. With a finite density at 0, sqrt(n) x term = O(sqrt(n) b_n) = O(5/ln n), which is 0.48 at 32k: not negligible at any practical n. If the density of g_cum diverges at 0, as a product of K factors does, the term is larger again.
  - The weights are then unbounded: E[1{g > b}/g] grows like log(1/b_n), so the variance has no finite limit and the plug-in SE runs low in finite samples.
  - Fix: the docs claim only "the truncation term vanishes once the bound is below the smallest cumulative probability, which the rate reaches at roughly n ~ (5/(delta ln n))^2". State that near-violation laws stay in the binding regime, which the study must measure.
- [major] Even unbounded, inference on A1 rests on a misspecified Q plus a Super Learner g. The plug-in IC is then not guaranteed: it is conservative only for a correctly specified parametric MLE g. q05 (1e-6) giving 1.016 in-sample is evidence, not theory.
  - Fix: word the docs claim as "removes the truncation bias and the omitted term". Do not let the rule be read as restoring double-robust inference.
- [minor] "K is already priced in" is the wrong reason for rejecting horizon scaling. The constant 5 was set for single-time propensities of order 0.5. A cumulative g has its whole distribution shifted toward 0 by P(regimen) (A1: 742 followers out of 32k), so the rule clips by absolute rather than relative size.
  - Keep the rejection, since no source supports scaling and the cap makes it no worse than today. Give the true reason instead: no theory either way, and the rule helps only when n is large relative to delta^-2.
- [minor] Numbers: the crossover is n = 3,703. The bound at 4,000 is 0.00953 (the plan says 0.0094 and 0.0095).

## 2. Byte-identity and the code touchpoints

All of the plan's line references check out: estimator.py 6115, 11303, 11643, 11969, 12256, 8038, 8072 and 14188; drift.py:1684, collaborative.py:1744, blip.py:901, methods.py:134 and 1956, _summary.py:1076, utils/bounds.py:38 and 214. min(0.01, rate) returns the literal 0.01 below n = 3,703, so the numbers are identical there. Missed:

- [major] blip.py never resolves the bound. It uses the raw `self.g_bounds` at 1114 (`tuple(self.g_bounds)`, passed to fit_prefix_retention), 1156 (`BlipConfig.g_bounds`), 1366 (passed to an inner estimator) and 1594 (refit settings); 2516 reads config.
  - With "auto", `tuple("auto")` gives ('a','u','t','o').
  - Fix: resolve once in `BlipProjection.fit` at the prepared n, and store the resolved pair. The blip projection `weights=` are not sampling weights, so Kish n must use only `prepared.weights`.
- [major] `_support.py:3714` (`longitudinal_bound_reason`) calls `resolve_cumulative_g_bounds(estimator.g_bounds)` with no n. It needs `data.effective_n`, or better the fitted resolved pair, so support classification and the fit cannot disagree.
- [major] Refits re-resolve "auto".
  - `_bootstrap_estimates` runs `self._replicate_estimator().fit(resample)`. A cluster bootstrap changes the row count, and a weighted resample changes Kish n, so each replicate can resolve a different bound near and above the crossover. So can the truncation-curve replay, `refit()`, derived contrasts and the CausalStudy and sensitivity replays.
  - Fix: decide this explicitly. Recommended: freeze the fitted resolved pair in `_replicate_estimator` and every replay. Add a witness.
- [minor] `sequential.at_risk_threshold` = max(lower, rate) (estimator.py:7503, validation/longitudinal.py:935). It goes from max(0.01, rate) to rate above n = 3,703, so the at-risk positivity warnings and the validation diagnostic loosen at large n. That is a behaviour change outside the main estimators. List it and decide whether it should be pinned at 0.01.
- [minor] Other edits the plan omits:
  - `_typing.CumulativeGBounds = float | tuple[float, float]` needs `Literal["auto"]`.
  - `LongitudinalConfig` must keep the spec beside the resolved pair, for the "auto -> (...)" summary.
  - `_summary.py:722/801` and `weights.py:440` read config. They are fine if config holds the resolved pair.
  - The repr text in `tests/unit/_longitudinal_repeats_support.py:683` changes.
  - `data.py:2554-2560` (the effective_n docstring) and `methods.py:131` and `:2911` docs change.
  - Other test users of `DEFAULT_LTMLE_G_BOUNDS`: test_bounds, test_causal_study and five hazard study-design tests, which use it as a numeric threshold. Replace it with a named 0.01, not with the deleted constant.
- [minor] The summary text "(the default)", the estimator repr and get_params change at every n, so "byte-identical" holds for numbers only. Say that.

## 3. Footprint

- [major] The "unmoved, n <= 3,700" list is wrong for several default-bound modules:
  - canonical_hazard_msm and canonical_hazard_time_varying (RATE_SIZES include 8,000)
  - hazard_time_varying_multinode_properties (UNTARGETED_N 8,000)
  - canonical_point_survival (8,000)
  - point_survival_properties (RATE 8,000, POWER_N 4,000)
  - canonical_parametric_gformula: LADDER is (2,000, 4,000, 8,000), so 4k moves too (b = 0.0095), and ParametricGFormula (NICE) and SequentialIPW/ICE read g_bounds through `_Baseline` as well as LTMLE and IPSI.

  The hazard laws are probably safe: their design tests assert a true cumulative minimum above 0.02. The point-survival law is not shown to be safe.
- [major] A dry run of 5 replicates cannot prove "unmoved" when clipping is rare.
  - Fix: have the script record min g_hat_cum on scored rows for every replicate it fits, and the clipped share at old and new bounds. "Unmoved" means min g_hat_cum >= 0.01 with margin, not equality on 5 seeds.
  - Have it also read `inference_status`, because (d) moves explicit-(0.01, 1) studies: canonical_sequential_baselines 8k, longitudinal_incremental_common, survival_dr_tmle 4k/16k, categorical_incremental_common and longitudinal_repeated_crossfit.
- Spot-checks confirmed: canonical_sequential_baselines G_BOUNDS = (0.01, 1.0); ltmle_properties, categorical_incremental_common, longitudinal_repeated_crossfit and survival_dr_tmle pass G_BOUNDS; StructuralNestedMean has no g_bounds (unaffected); blip_projection N = 4,000 and N_LARGE = 16,000 at the default.

## 4. The `truncated_cumulative_plugin` status

- [major] Shown versus withheld is inconsistent with the registry precedent, and the plan's evidence for "shown" is wrong.
  - `trimmed_ratio_plugin` (F30) is withheld for exactly this structure: a fixed share binds at every n and leaves a Q-error-sized term. Shown statuses in the table are cases where the interval is valid conditional on something (estimated_weight_plugin: "conditions on the weights"). A binding bound gives no such conditional validity.
  - Option C says 2k A1 coverage is "about 0.92, not broken". The A1 artifacts give, in-sample at 2k, `never@t=5` SE ratio 0.74-0.76 and coverage about 0.86 (0.82 in the pilot); cross-fit about 0.92. At 8k: in-sample about 0.90, SE ratio 0.85. (My reading of rows/X164/studies/a1-results, truth taken as the 32k mean plus the q05 bias.)
  - Fix: correct section 6 before it goes to Eric. If "shown" stays, justify why truncation differs from trimming, and add the `shown_reason`, `plain_reason`, `reopened_by` (a roadmap id, F33(e) or a new one) and `bootstrap_note` the registry needs.
  - Saying the bootstrap fixes the variance and not the bias is required: (c) centres on psi(g_b).
- [major] The 5% trigger guards truncation, not the new risk. Where the new default narrows the bound, clipping is below 5% by construction, so (d) never fires on fits where the larger weights (up to 1/b) under-cover.
  - The plan's fallback "if C7 fails, (d) labels those fits" does not follow. State it as a gap, or add a weight-based trigger: the existing SparseInfluenceWarning/IC-Kish metric is the natural candidate.
- [major] The threshold is not calibrated and is unstable on A1-like laws.
  - 0.05 sits on A1's own 32k share (5.7%; q05b: 10 of 12 fits flagged), so the label flips at random across draws of one law.
  - At 8k under the new default (1.6% clipped), the label is silent while the old-default coverage was about 0.90.
  - Fix: record the per-replicate clipped share in the study, report coverage stratified by share, and pick or justify the threshold from that. Keep 0.05 only as a declared heuristic tied to the warning.
- [minor] Scope. The trigger is a max over regimens (`_max_truncated` is per RegimenFit, despite the plan's wording). As a fit status it labels `ey[always]`, which covers 0.946. The registry has parameter statuses (`PARAMETER_STATUSES`, as constant_node_plugin uses). Stamp only the estimates that read a clipped regimen or node, and the contrasts that contain one.
- [minor] Precedence and interactions:
  - Name its position in STATUS_RECORDS among the shown statuses.
  - Confirm that the `_support` truncation condition still wins over the new status for user bounds narrower than 0.01, and that their texts do not contradict.
  - Apply the status in the truncation-curve replay as `_trimmed_status` is applied ("LTMLE.fit and the truncation-curve replay both apply it").
  - Repeated fits: use the max over draws, as the warning does.
- [minor] R ltmle parity. The default is no longer "R ltmle-compatible" above n = 3,703. Rewrite the docstrings, the summary "(package default, an R ltmle-compatible heuristic)" and the evidence/comparator text, and label the default as having no comparator.

## 5. Study design

- [blocker] The C1/C2 pass lines are set at or past what the unbounded reference already achieves on the cross-fit arm.
  - q05-cf5 at (1e-6, 1), 32k, 5-fold: SE ratio 0.968, while the effective window at R = 2000 is [0.971, 1.029] (99% half-width 2.576/sqrt(2*1999) = 0.041). |bias|/sd = 0.104 > 0.1, with an MCSE of about 0.022 at R = 2000.
  - So C1 cross-fit fails with high probability for reasons unrelated to the bound.
  - Multiplicity: about 16 checks in C1/C2 (2 estimators x 2 arms x 2 estimands x 2 n). Even at true coverage 0.945, P(observed < 0.935) is 2.3% per check (MCSE 0.0049). At 0.940 it is about 15%. A false fail of the whole study is likely.
  - Fix: before registration, compute the joint pass probability under the reference truth. Either make the 32k cross-fit cells "trend" cells judged against an unbounded reference arm run in the same study, or set lines relative to that reference (new default within 2 paired MCSE of unbounded). Write |bias|/sd as a CI test.
- [major] The pilot stop rule is not powered. At R = 200, the SE ratio's SE is about 0.05, so "stop if the 32k SE ratio < 0.97" fires about 30% of the time when the truth is 1.0.
  - Fix: stop only if the pilot's 95% upper bound is below 0.97, or run R = 400 per cell with the arm named. Expect the cross-fit arm to be near 0.97 anyway.
- [major] C6/C7 compare against a broken baseline, and nothing shows the control can fail.
  - "No worse than old by 2 paired MCSE" can pass while both under-cover.
  - Fix: add an absolute floor (coverage >= 0.925 or a declared label), an SE-ratio check, and the per-n clipped share at old and new bounds. The share proves the cell is in the binding regime: with a per-step floor of 0.06, delta = 0.06^5 ≈ 8e-7, so it binds at every feasible n.
  - Also report tail metrics (the 99th percentile of |psi - psi0|/sd, the largest weight), because the risk is heavy tails, and a 2-MCSE RMSE test at R = 1000 has low power for those.
  - Specify the paired MCSE for RMSE (a paired bootstrap of the difference).
- [minor] C3 measures nothing as written. At 32k on the dense law neither bound binds, so new equals old, and it is compared with the A1 dense cells at 2k, a different n. Replace it with a free identity assertion (min g_hat >= 0.01 on every fit implies identical numbers) or drop it, saving 8.3 core-h.
- [minor] C4 at 8k should also report absolute coverage and the SE ratio, not only non-inferiority, because the docs will make an 8k claim.
- [minor] Seeds. The library derives seeds from `record.seed` + SeedSequence by scenario (`tests/studies/evidence/seeds.py`), not raw integer blocks. Use a fresh study SEED, and `scenario_seed_owners` so old and new share draws in C4/C6/C7. "300000+" should only note disjointness from the probe blocks.
- The cost arithmetic checks out (16.7 + 66.7 + 8.3 + 12.5 + 4.2 + 16.7 = 125 core-h; pilot 8.3).

## 6. Witnesses

- W1 fails on main: the signature takes one argument, and "auto" raises IMPLEMENTATION_GAP. It is a formula pin, not a defect witness, which is acceptable for the finding's line. Get "LTMLE default at n = 32000 resolves below 0.01" from the resolver or a cheap fit, not a 32k Super Learner fit in the fast tier. [minor]
- [major] W3 is not yet a nonzero witness.
  - The difference between the auto and (0.01, 1) estimates comes from (1 - g/g_b)(Q* - Q0), which vanishes when Q is correct (the CLAUDE.md rule on terms that vanish at the truth). The plan does not specify a misspecified Q.
  - At n = 20,000 with g = 0.004 against b = 0.00357, an estimated g of about 80 followers has a relative SD of about 0.11, so g_hat crosses the bound in roughly 18% of seeds. The test is flaky. Declaring g known does not help: declared factors are not clipped.
  - Fix: use an intercept-only (misspecified) Q, a cell probability with margin (for example g = 0.006 against b = 0.0036 and 0.01), and compute the expected gap analytically so the 1e-3 threshold has margin.
- [minor] The mutation control is partly tautological: patching the helper to 0.01 trivially breaks a formula pin. Add mutants each witness must catch:
  - max instead of min (W2)
  - fold n instead of full n (a cross-fit witness)
  - row count instead of Kish (the weighted witness)
  - re-resolving inside the bootstrap (the freeze witness)
  - threshold 0.0 (the 1% case of W4) as well as 1.0

  Write them as parametrised `pytest.raises(AssertionError)` mutant cases rather than an xfail-strict pair.
