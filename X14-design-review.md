# X14 pre-queue design review: studies H, C, X

I edited no repository file. The probes are in this directory: `p1_truths.py`, `p2_calib_pass.py`, `p3_survtmle_tol.py`, `p6_curve_joint.py`, `p7_dr.py`, `p8_conv.py`, `p9_saturated.py`, `p10_cell.py` and `p11_events.py`. Each probe uses fresh seeds that no study declares.

## Blockers

**B1. Every 1,600-replicate calibration positive cell passes with probability of only about 0.8, even when the estimator is correct.**
- The rule needs the 99% bootstrap interval of the SE ratio to lie inside (0.93, 1.07) (`property_verdicts.py`, `calibration_verdicts`).
- At R = 1,600, the half-width of that interval is about 2.576/sqrt(2R) ≈ 0.046. The point estimate must therefore land within ±0.024 of 1, which is |Z| < 1.38.
- `p2` runs the shipped `ratio_intervals` on 150 simulated cells per row. At a true ratio of 1.0 the pass rate is **0.78** (analytic estimate 0.83). It is 0.98 at 3,200 replicates and 1.00 at 4,800 and 9,600. Coverage and the efficiency band are not the binding rules.
- The committed X13 run shows the same mechanism. `weighted_t5` failed with a ratio of 1.027 and an interval of [0.981, 1.076] (`tests/canonical/point_survival/properties.csv`).
- These cells are exposed:
  - H: `competing_t4`.
  - C: `competing_t4`, `rule_t3`, `policy_t3`, `weighted_t5`, `weighted_t5_per_horizon`, `isotonic_t2`, and the two `clustered_*__cluster_robust` cells. The cluster-robust cells use the same two-sided rule (`_clustered_positive_rule`).
  - X: `survival_t5_per_horizon`, `competing_t4`.
- That is 11 cells. About 2.2 red cells are expected, and P(no red) ≈ 0.8^11 ≈ 0.09.
- The declared policy says "No re-run uses more replicates", so each of these reds would be permanent.
- **Fix:** declare at least 4,800 replicates for every calibration positive cell before the run (3,200 is the minimum for 0.98). From `_x14_budget.log`, this adds about 6 CPU-h, mostly C and X `competing_t4`. As an alternative, drop the duplicate cells listed in S1.

**B2. In study H, `survtmle` will almost never target, so the paired rows compare the subject against an untargeted GLM plug-in.**
- The runner passes `tol = 1/sqrt(n)` = 0.0224 (`point_survival_hazard_runner.R:127`). `survtmle` loops only while `any(|meanIC| > tol)`.
- `p8` fits H's own primary learners on 30 draws per scenario. The largest |`score_initial`| over all targets has a median of 0.0015–0.0031 and a maximum of **0.0096** at every horizon of both scenarios. 100% of fits are at or below the tolerance.
- The proxy |targeted − initial| (`p3`, 20 draws) gives the same answer: median 0.0025, about 0.15–0.21 SE.
- The reference's "targeted" estimate is therefore the initial plug-in in practice. The paired rows still pass, because the targeting move is about 0.2 SE with a random sign. They no longer test hazard targeting against `survtmle`.
- Plan A2/R3 would flag this at the smoke, because the final |meanIC|/SE is about 0.15, above 0.05. The runner and its hash are part of the declaration, though.
- **Fix now:** use the plan's pre-declared fallback, `tol <- 1 / n` (5e-4). In `p8`, 87–100% of fits sit above 1/n, so `survtmle` would iterate.
- Change it in these places together: the runner, `test_point_survival_hazard_study.py:154`, the study docstring, and `REFERENCE_METADATA`.
- Study C's `tmle3` stops at 1/n. Its paired rows do exercise targeting.

## Should-fix

**S1. With saturated learners in sample, the targeting step is inert. The per-horizon and one-step pairs cannot differ, and the double-robustness (DR) positive cells are one estimator.**
- `CellMeans` hazards are the NPMLE on this discrete law, so P_n D = 0 at the initial fit. `p9` shows the following on n = 2,000 draws:
  - `survival_t5`, `weighted_t5` and `rule_t3`: |`score_initial`| = 3e-17, `n_iter` = 0, and targeted equals initial.
  - When one W-cell is empty, the score is ≤ 4.6e-5 and the estimate moves by ≤ 4.6e-5, about 0.002 SE.
  - One-step minus per-horizon is ≤ 2e-10. For both clustered draws it is exactly 0.
  - `competing_t4` moves by ≤ 2.6e-4, about 0.015 SE.
- Consequences:
  - `weighted_t5_per_horizon` and `clustered_t5_per_horizon` re-measure the one-step estimator on new draws. All in-sample calibration cells of H and C test the NPMLE plug-in and its influence-curve SE, not the targeting algorithm.
  - DR (`p7`, 300 paired draws): `outcome_correct` equals `both_correct` exactly. `mechanism_correct` matches `outcome_correct` within 2.4e-5 (correlation 0.99999998). With a saturated g, the TMLE from an intercept-only hazard reaches the NPMLE.
  - The three DR positive verdicts are therefore one result.
  - The targeting algorithms run under nonzero scores only in `mechanism_correct`, `both_wrong`, `targeting_necessity` (the same configuration as `mechanism_correct`), the GLM primaries and study X (cross-fitting).
- **Fix:** give the calibration and `outcome_correct` cells a correct but non-saturated hazard. For S1, `primary_learners()` is per-node logistic on (W1, W2, A), which is correctly specified. Otherwise drop the per-horizon duplicates in C and declare in the docstrings that these cells measure the NPMLE.

**S2. Each clustered IID control has power of only about 0.98–0.995.**
- My exact hazard-form EIF of `risk_regimen[arm0 @ t=5]` gives a total SD of 0.7595 and a between-W SD of 0.0793. That is ICC 0.0109, a design effect of 1.862 at m = 80, and an expected IID/empirical ratio of **0.733**. X13 observed 0.741 [0.708, 0.775].
- The control must reach `ratio.high ≤ 0.80`. With a half-width of about 0.033 and a point SD of about 0.013, the margin is 2.0–2.6 SD.
- There are two independent cells, so P(both pass) ≈ 0.96–0.99. Add the ~0.8 per cluster-robust positive cell from B1.
- **Fix:** use 3,200 or more replicates, or more clustering. For example, 20 clusters of 100 give an expected ratio of 0.69. Drop the per-horizon duplicate (S1).

## Nits

- **N1. `CONTROL_LIMITS` are in efficiency-SE units, but the verdict is in empirical-SD units** (`test_point_survival_hazard_study.py:39`, `..._curve_study.py:37`).
  - `p7` measures the H `both_wrong` cell at n = 2,000: bias 1.494 ± 0.058 empirical SD, which is 1.393 efficiency SE. The empirical SD is 0.932× the bound.
  - The pinned 1.377 ± 0.146 agrees, and the control clears 0.25 + 5/sqrt(1200) easily (power ≈ 1). Relabel the units.
  - X has no control-limit test for its cross-fitted `both_wrong` cell.
- **N2. The `targeting_necessity__untargeted` row cannot fail.**
  - Under `InterceptOnly`, the plug-in contrast is exactly 0 in every sample (`p7`: plug-in error 0.14053, SD 2.8e-17).
  - The spread is 0, so the margin is 0 and `bias_discriminated` is always true.
  - The family's real check is the positive arm plus `TARGETING_DISPLACEMENT`, which sits at about 6. Say so in the docstrings.
- **N3. The `root_n_and_efficiency__n_1000` control always resolves.**
  - At 800 replicates, the 99% Clopper–Pearson width is ≤ 0.048, which is less than the 0.05 gap between the 0.90 floor and 0.95.
  - So the cell cannot fail. This comes from the shared rule.
- **N4. The power cells are trivial.**
  - Design power at n = 2,000 is 0.99993 (the contrast is 5.77 SE). This cell repeats the 9,600 calibration fits on new draws.
  - It is harmless, but it adds no information.
- **N5. Saturated W-cells are often empty.**
  - At the smallest per-fit sizes (`p11`), arm-1 deaths in the smallest W-cell are expected at 1.1–1.3 per node at n = 2,000 (P(empty) ≈ 0.32). In an X training fold of 1,600 they are 0.9–1.0 (P ≈ 0.40). At the n = 1,000 rung of S1 they are 1.9 (P ≈ 0.15).
  - These cells are clipped, and they are the only source of the nonzero scores in S1.
  - **No arm-level cell can be empty.** The minimum is 16.6 cause-2 events per node for arm 1 in an n = 1,600 fold, and 27.5 per node for S1 arm 1 at n = 1,000. So `constant_node_plugin` cannot fire at the declared sizes.
- **N6. A first sample looked miscalibrated, but more draws cleared it.**
  - C and X `competing_t4` on 90 shared draws gave an empirical SD of about 1.18–1.20× the bound and an SE ratio of about 0.85.
  - 280 more C draws gave 0.977 and 1.023, and coverage of 0.957. I read the first sample as chance. All 6 X fits that I checked converged.

## Checks that held

- **Truths and bounds.** Independent recomputation from the documented hazard formulas, using the hazard-form EIF and no repository estimator code (`p1`), matches to about 1e-15:
  - S1 `ate@5`: truth −0.140526, bound 1.0884502.
  - S2 death `ate@4`: truth −0.130595, bound 0.8067435.
  - S3 rule: truth −0.0583378, bound 0.8508366.
  - S3 policy: truth −0.0597611, bound 0.7662820.
- **Positivity.** min g·G ≈ 0.2 on S1/S2, and arm shares are ≥ 0.25 on S3.
- **Shrunken-SE and noise controls.** Power is about 1 at 9,600 replicates.
- **Curve-band pointwise controls** (`p6`, from the influence curves of an n = 20,000 one-step fit):
  - Pointwise joint coverage is 0.844 (arm 1), 0.842 (arm 0) and 0.671 (`all_reported`).
  - The control rule is high < 0.95, so power is about 1.
- **DR controls and the n = 2,000 bias of the positive cells.**
  - `both_wrong`: power ≈ 1.
  - `mechanism_correct` and `outcome_correct`: bias −0.006 ± 0.058 empirical SD.
  - With an equivalence margin of 0.25 and a 99% CI half-width of 0.074 at 1,200 replicates, the pass probability is about 1.
- **Root-n positive rungs and rate cells.** The 800-replicate rungs pass with probability about 1.
- **Comparator C settings.** The estimand, the learners (per-visit GLM on A, W1, W2; logistic g on W1 + W2) and the stopping rule (1/n) make the paired rows meaningful.
  - The declared mismatches have negligible effect: censoring fits that include failure rows change G by less than 1%, and the bounds are inactive.
