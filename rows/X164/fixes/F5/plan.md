# X164-F5 fix plan: horizon-5 LTMLE/SDR under-coverage under the default cumulative bound

Base: origin/main 828bb2c7. This row blocks release 0.2.11. Revised to apply every finding of
review-f5plan (B1, M1-M12, minors).

## 1. Defect

With the default cumulative bound `g_bounds=(0.01, 1.0)` and a misspecified Q, the shipped plug-in IC
omits the first-order term (1 - g/g_b)(Q* - Q0) on clipped rows, and the IC's spread is also
understated where few followers carry large weights. The interval for `ey[never@t=5]` under-covers at
every n studied. The shortfall is almost all SE ratio, not bias.

Evidence: A1 artifacts in `rows/X164/studies/a1-results/`, law `_law5`, horizon 5, the default stack.
Truth is `_law5.truth()`; it agrees with the exact quadrature (`studies/review-probes/truth_exact.py`)
to 1e-4 (never@5: exact 0.561192, MC 0.561141). MCSE of coverage is 0.004-0.006.
Each cell gives coverage / SE ratio.

| n (file) | R | arm | est | never | contrast | always |
| --- | --- | --- | --- | --- | --- | --- |
| 2k (`fits-n2000-200000-202999.csv.gz`) | 3000 | in-sample | LTMLE | 0.866 / 0.759 | 0.873 / 0.797 | 0.933 / 0.932 |
| | | in-sample | SDR | 0.856 / 0.736 | 0.863 / 0.777 | 0.932 / 0.922 |
| | | 5-fold | LTMLE | 0.921 / 0.910 | 0.929 / 0.932 | 0.949 / 1.008 |
| | | 5-fold | SDR | 0.928 / 0.924 | 0.934 / 0.944 | 0.951 / 1.011 |
| 8k (`fits-n8000-210000-212999.csv.gz`) | 3000 | in-sample | LTMLE | 0.897 / 0.850 | 0.912 / 0.886 | 0.944 / 0.973 |
| | | in-sample | SDR | 0.897 / 0.848 | 0.912 / 0.884 | 0.945 / 0.972 |
| | | 5-fold | LTMLE | 0.916 / 0.896 | 0.925 / 0.928 | 0.950 / 0.993 |
| | | 5-fold | SDR | 0.914 / 0.900 | 0.925 / 0.932 | 0.950 / 0.994 |
| 32k (`fits-n32000-220000-223999.csv.gz`) | 4000 | in-sample | both | 0.921 / 0.892 | 0.925 / 0.904 | 0.948 / 0.989 |
| | | 5-fold | both | 0.922 / 0.906 | 0.931 / 0.916 | 0.951 / 0.997 |

- Bias: over all 4000 seeds at 32k, bias/sd for never@5 is about 0.005 (in-sample and 5-fold).
  The q05 bias of -0.00176 (about 0.09 sd; `probes/results/q05-n32000.txt`) comes from its first 800
  seeds (220000-220799), a -2.4 MCSE draw. The 5-fold case matches: -0.0016 on 800 seeds versus +0.00014
  on 4000. The earlier "|bias|/sd about 0.1" claim and the review's "cf |bias|/sd = 0.104" reading are
  both withdrawn.
- The bound causes the deficit at large n. On the same 800 draws at 32k, q05 gives these values
  (coverage / SE ratio):

  | arm | default (0.01, 1) | (1e-6, 1) |
  | --- | --- | --- |
  | in-sample | 0.926 / 0.914 | 0.953 / 1.016 |
  | 5-fold LTMLE (R=400, `q05-cf5-n32000.txt`) | 0.915 / 0.879 | 0.940 / 0.968 |
  | 5-fold contrast | 0.918 / 0.909 | 0.940 / 0.978 |

  About 5.7% of never rows have true cumulative g below 0.01. The median max weight unbounded is 362.
- Weight sparsity causes the deficit at small n. The IC-Kish flag (`variance_rel_sd > 0.125`,
  `cleverly.inference.sparse`) fires on 100% of 2k fits (median IC-Kish 14-24), on 62-76% of 8k never
  fits (median about 60), and on about 0% at 32k (median about 252). At 8k, LTMLE never@5 coverage
  splits by the flag as follows:

  | arm | flagged | unflagged |
  | --- | --- | --- |
  | in-sample | 0.861 (N=1865) | 0.958 (N=1135) |
  | 5-fold | 0.897 | 0.968 |
- The LTMLE in-sample deficit, 1 - SE ratio, is 0.24 / 0.15 / 0.11 / 0.11 at 2k / 8k / 32k / 128k.
- Adding (1/g - 1/g_b)(Y - Q) to the IC overshoots (q05c), so a one-line IC patch does not fix it.

The always arm is never clipped and covers at 0.93-0.95 at every n, which isolates the defect to
regimens whose cumulative g falls near or below the bound.

## 2. Candidates

**(a) Linearized-variance correction for GLM nuisances.** Add the delta-method term for the bound's
effect through a parametric g. It fixes the variance only for GLM g, while the default stack is a Super
Learner. It still targets psi(g_b), whose bias is small on A1 but law-dependent, and it does nothing for
the small-n sparsity part. Cost: high (per-node score Jacobians for every learner, for SDR as well as
LTMLE). Reject.

**(b) n-rate default cumulative bound.** Let the bound shrink with n.
- Form: **min(0.01, 5/(sqrt(n_eff) ln n_eff))**, with Kish n_eff. It reuses the rule that
  `resolve_g_bounds("auto", ...)` ships for point treatment (`utils/bounds.py:123`; the code describes it
  as R tmle 2.1.1's sample-size default and attributes it to Gruber, Phillips, Lee and van der Laan 2022).
- The cap and the rate cross at n = 3,703.
- Values:

  | n | bound | A1 never rows below the bound at t=5 (true g) |
  | --- | --- | --- |
  | 2k | 0.01 (cap) | 5.7% |
  | 4k | 0.00953 | about 5% |
  | 8k | 0.00622 | 1.6% |
  | 32k | 0.00269 | 0.05% |
  | 128k | 0.00119 | 0% |

- What it buys, honestly (M1).
  - With a fixed bound, the omitted term is first order. With the rate, it vanishes only once b_n
    plus the g-estimation error falls below delta = the smallest cumulative g with positive mass.
  - That needs **strict cumulative positivity** (delta > 0). On A1, delta is about 1/760 = 0.0013,
    which the rule reaches only near n = 128k.
  - Without such a floor, the term is bounded by b_n times the Q error. sqrt(n) times it is
    O(5/ln n): about 0.48 at 32k, which is not small.
  - Admitted weights are then unbounded. E[1/g_hat] grows like log(1/b_n), and the variance
    estimate converges slowly. This is why the IC-Kish part of the defect can get worse at mid n,
    not better.
  - Near-violation laws (delta far below b_n at any realistic n) stay in the binding regime.
- What it does not buy.
  - It removes truncation bias and the omitted term asymptotically under strict positivity. It does
    **not** make the interval doubly robust.
  - Under a misspecified Q with a Super Learner g, the plug-in IC is valid only if g is estimated at
    a rate fast enough for the product remainder. The rule gives no such guarantee, and the docs
    must not suggest one.
- Horizon scaling (rate^(K/2), rate/K) is rejected because there is no theory either way, not because
  "K is priced in".
  - The rate rule helps only when n is large relative to delta^-2.
  - Its constant 5 was set for single-time propensities near 0.5.
  - A cumulative product over K nodes reaches small delta much faster than one propensity does.
  - Whether the constant should depend on K is an open question that the study cannot settle with
    one horizon. The docs say so.
- `max(0.01, rate)` is rejected: it widens clipping at small n, where A1 already under-covers.
- Cost: low code. The footprint is in section 3.

**(c) Full-refit bootstrap.** This already ships on LTMLE/SDR (`n_bootstrap`, `bootstrap_resampling`,
percentile/bca; refused with `repeats>1`). It is validated by full-refit-bootstrap-and-derived-contrasts
at n=2000.
- Merit: it captures the SE shortfall at fixed g_b. It still centres on psi(g_b). On A1 that bias is
  negligible, but it is law-dependent.
- Cost as a default: B ≈ 200 refits per fit, about 1000 s at 32k in-sample. That is unacceptable as a
  default. It stays the documented opt-in.

**(d) Inference status when the bound binds or the weights are sparse.** This is the guard where (b)
cannot help: small n, near-violations, user-set bounds, and the sparse-weight regime that (b) itself
opens. The full design is in section 5.

**(e) Collaborative or adaptive bound selection** (Ju, Schwab, van der Laan 2019; Bembom and van der
Laan 2008). These choose the bound by a CV bias-variance criterion. There is no longitudinal
implementation and no shipped theory for the resulting interval. Roadmap only (F33 narrows to this).

**Literature task for the local research thread (must read sources):**
1. Gruber et al. 2022: the exact rule text and section, its scope (point treatment, ATE), n or
   effective n, and the stated origin of the constant 5.
2. ltmle R docs: confirm that the `gbounds` default c(0.01, 1) applies to cumulative g, and that no
   n-rate exists there.
3. Any longitudinal or cumulative n-rate rule, or any K-dependent constant.

The rule in (b) extrapolates a point-treatment rule. The docs say so, with `cumulative-bound-rate` as
its evidence. Missing theory blocks only that claim, not the method.

**Recommendation: (b) as min(0.01, rate), plus (d) withholding the interval, with (c) as the
documented opt-in.**

## 3. Footprint

Sweep over 227 manifests: 85 study modules call longitudinal estimators. A study is "unmoved" only
when the dry run below shows it.

**Unmoved by (b) (explicit non-default bounds).** The status can still move these where the bound
binds.
- 1e-8 (G_BOUNDS/NO_TRUNCATION): canonical_ltmle, ltmle_crossfit, longitudinal_sdr, longitudinal_msm,
  categorical_longitudinal_common, long_horizon_common, weighted_longitudinal*, known_node_mechanisms,
  survival_node_bounds, _option_trim/markov laws, _isotonic_binding_law, clustered_few_cluster_tmle.
- 1e-3: mtp_* (pricing, tuning, boundaries, longitudinal_mtp), hazard_multinode,
  eliminated_competing_events, separable_effects, and mtp-policy-variance.
- (1e-6, 1): _inverse_weight_longitudinal_laws.

**Explicit (0.01, 1.0).** (b) does not move these, but the status can:
- canonical_sequential_baselines (8k)
- longitudinal_incremental_common (96k / 80k / 8k, IPSI)
- survival_dr_tmle (4k / 16k)
- _option_trim_hazard_law
- categorical_incremental_common (8k)
- longitudinal_repeated_crossfit (8k)

These join the dry run.

**Default bound with n ≤ 3,703.** These are identical in numbers by the cap. Their repr, summary and
`get_params` change. The status can move them only where clipping is above τ_clip.
- continuous-time-longitudinal (1000)
- deep-ltmle-stack (2000)
- learned-regimen-ltmle (2000, three-node 3200)
- point-treatment-survival family (2000)
- refuter-calibration-band (2000) and refuter-calibration-longitudinal (1000)
- replicate-weight-ltmle (2480, and Kish n is lower)
- structural-nested-mean (2000)
- survival-ctmle (1000)
- blip-projection-ladder (1000)
- option-stopping (2000)
- point-mtp-tuning (2000)

**Default bound with n > 3,703: may move (corrected list, M5).**
1. canonical_parametric_gformula: `LADDER = (2000, 4000, 8000)`, `PRIMARY_N = 8000`. It fits
   ParametricGFormula (NICE), SequentialGComputation (ICE), LTMLE, IPSI, and SequentialIPW through
   `_Baseline`. NICE and ICE use no g, but they share the comparison table. The bound is 0.0095 at 4k
   and 0.0062 at 8k.
2. blip_projection: N = 4000 and N_LARGE = 16000. The bound is 0.0095 and 0.0041. BlipProjection
   resolves the bound itself (section 6, M2).
3. canonical_hazard_msm: `RATE_SIZES = (1000, 2000, 8000)`.
4. canonical_hazard_time_varying: `RATE_SIZES` includes 8000. Its law asserts cumulative_min of
   0.0394 / 0.0644 / 0.0314 (> 2 × 0.01), so it is expected to be unmoved, but the dry run confirms.
5. hazard_time_varying_multinode_properties: `UNTARGETED_N = 8000`, with law cumulative_min 0.01356.
   Fitted g can fall below 0.01, so it **may move**.
6. point_survival_properties: `RATE_SIZES` up to 8000 and `POWER_N = 4000`.
7. canonical_point_survival: 8000.

**Dry run (PR 1, M6).** `tests/studies/f5_dry_run.py` (scratch, not committed) refits replicates 0-4
of every cell of every study above (the default bound at any n, plus the explicit-(0.01, 1)
studies), under main and under the PR. Each fit records:
- the minimum fitted cumulative g_hat on scored rows, per regimen
- the clipped share at the old bound (0.01) and at the resolved bound
- `inference_status`, under main and under the PR
- estimate and SE, and their difference against main

A study is **unmoved** only if every recorded fit has a min g_hat_cum of at least 0.01 × 1.25 (the
margin) and an unchanged status. Otherwise it is regenerated in PR 3. The estimated cost is 2-4
core-h. Blip-projection at 16k with 10-fold SL dominates.

**Unit tests that move.**
- Tests that use `DEFAULT_LTMLE_G_BOUNDS`: test_bounds, test_causal_study, test_hazard_time_varying,
  `_longitudinal_repeats_support` (repr at line 683), and the test_hazard_mtp / msm /
  time_varying_multinode / multinode / time_varying `_study_design` tests.
- Also any test that asserts `"(the default)"` or a status on a positivity-stress fixture.

**Docs moved.**
- longitudinal-tmle.md (bounds section)
- validation-grid.md (new row and the F5 note)
- evidence.md
- roadmap.md F33
- `_support.TRUNCATION_LONGITUDINAL_ALTERNATIVE`
- the `_summary.py` "(the default)" text
- data.py:2554-2560, methods.py:131/2911 and data/weighting.py:104
- the docstrings of LTMLE, SDR, IPSI, SequentialIPW, SurvivalDRTMLE, SurvivalCTMLE and BlipProjection

## 4. Declared check study: `cumulative-bound-rate` (new; tier per tests/tiers.py)

**Laws.**
- `_law5` (A1), promoted into `tests/studies/evidence/`.
- `_law5_nv`, a near-violation variant with a per-step g floor of 0.06, so delta = 0.06^5, about
  7.8e-7. Here b_n is far above delta at every n, so the rate cannot reach the unbinding regime.

**Truth.** The exact quadrature, ported from `truth_exact.py`.

**Estimators.** LTMLE and SDR, in-sample and 5-fold, with the default stack as shipped.

**Arms**, all on the same draws:
- `auto`: the new default.
- `old`: (0.01, 1).
- `ref`: (1e-8, 1), i.e. NO_TRUNCATION.

`old` and `ref` may come from `longitudinal_truncation_curve` replay of the `auto` fit, but only after
a declared equivalence check: on 20 replicates per cell, replay must equal a fresh fit to 1e-10 in
estimate and SE. Otherwise all three are fresh fits. The cost below assumes fresh fits.

**Seeds.** Use a fresh study `SEED` with `replicate_seed` (`tests/studies/evidence/seeds.py`).
`scenario_seed_owners` maps the three arms of a cell to one owner, so they share draws (as in
canonical_mtp_pricing_censored.py:167). The pilot uses its own scenario name, so its draws are
disjoint from the main run. "Block 300000+" is dropped; it recorded only disjointness from the probe
blocks, which a new `SEED` already gives.

**Cells.** C3 is dropped: a dense law cannot move. It is replaced by the identity assertion **I**.

| cell | law | n | role | arms | R | core-h |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | `_law5` | 32k | in-sample gated (absolute and relative); 5-fold trend (relative only) | auto, old, ref | 2000 | 2000×3×2×(5+25) s = 100 |
| C2 | `_law5` | 128k | in-sample gated R=2000; 5-fold trend R=500 | auto, ref | 2000 / 500 | 2000×2×2×20 s + 500×2×2×100 s = 100 |
| C4 | `_law5` | 8k | auto vs old gated (non-inferior); auto vs ref and absolute reported; shown-fit coverage gated | auto, old, ref | 3000 | 3000×3×2×7.5 s = 37.5 |
| C5 | `_law5` | 2k | auto = old by the cap; reports auto vs ref, the clip share and the IC-Kish split (is the 2k shortfall bound- or sparsity-driven?) | auto, ref | 2000 | 2000×2×2×2.4 s = 5.3 |
| C6 | `_law5_nv` | 8k | floor (below) | auto, old, ref | 1000 | 1000×3×2×7.5 s = 12.5 |
| C7 | `_law5_nv` | 32k | floor (below) | auto, old, ref | 1000 | 1000×3×2×30 s = 50 |
| I | both | all | identity: every fit whose min g_hat_cum ≥ 0.01 gives auto = old exactly | (free) | all | 0 |

- The total is about 305 core-h at full-fit cost, about 9.5 h on 32 cores. With validated replay, it
  is about 140 core-h.
- Per-fit times are the draft's per estimator, and the pilot re-measures them.
- At 128k the old arm is known from A1 (unpaired) and is not refit.

**Per-replicate records.**
- estimate, SE, CI
- `inference_status` and which trigger fired
- clipped share per regimen at both 0.01 and the resolved bound
- min g_hat_cum on scored rows
- max weight
- `variance_rel_sd` and IC-Kish

**Absolute pass lines** (C1 and C2 in-sample, never@5 and the contrast, LTMLE and SDR: 24 checks).
1. Coverage ≥ 0.935. At R=2000 the SD is 0.0049. P(fail | 0.950) = Φ(-3.08) = 0.0010, and
   P(fail | 0.945) = 0.020.
2. SE ratio (mean SE / MC sd): the point estimate lies in [0.955, 1.07].
   - At R=2000 the ratio's SD is about 0.0165, measured on q05 and slightly heavier than the normal
     0.0158.
   - P(fail | 1.00) = Φ(-2.73) + Φ(-4.24) = 0.0032, and P(fail | 1.016) = 0.0006.
   - Power: if auto behaved like old (0.914), P(pass) = 0.006.
   - This replaces "99% CI inside [0.93, 1.07]". That line needed a point estimate within [0.968,
     1.032], so it passed the reference's own 1.016 only about 79% of the time.
3. |bias|/sd: the one-sided 95% upper bound |obs| + 1.645/sqrt(R) is ≤ 0.10, i.e. |obs| ≤ 0.063 at
   R=2000. P(fail | 0) = 0.0047. At R=1000 it would be 0.13, which is why C2 keeps R=2000.

**Relative pass lines** (gated C1 in-sample against ref, and C4 against old). Each metric must satisfy
auto - comparator ≥ -max(2·MCSE_pair, η).
- η = 0.005 for coverage, 0.01 for the SE ratio, and 0.02 for |bias|/sd.
- MCSE_pair comes from the paired differences (discordance for coverage).
- At 32k, auto and ref differ on about 0.05% of rows, so MCSE_pair is far below η/2 and η governs.
  The false-fail rate is then near zero.
- Declared rule: if the pilot's MCSE_pair exceeds η/2 for any metric, that metric's multiplier becomes
  3 before the main run. At true equality a 2-MCSE line false-fails at Φ(-2) = 0.023 per check.
- At 8k, auto vs old is a non-inferiority check where auto is expected to be better.

**Trend cells** (C1 and C2 5-fold). Report absolute and relative numbers with MCSEs. The verdict is
"trend" and is not gated: 5-fold under the reference covers 0.940 / 0.968 at 32k, which is itself
below the absolute lines.

**Near-violation floor** (C6 and C7, each estimator). A cell passes if either condition holds:
- Among fits that show an interval: coverage ≥ 0.925 and point SE ratio ≥ 0.90.
  - Coverage: P(fail | 0.95) = 0.0001, and P(fail | 0.94) = 0.023.
  - SE ratio: SD about 0.026 with heavy tails. P(fail | 1.0) < 1e-4, and P(fail | 0.95) = 0.026.
- Or the status withholds the interval on ≥ 90% of fits.

Reported, not gated:
- clip share and min g_hat_cum by n at both bounds
- the 99th percentile of |psi - psi0|/sd
- the largest weight
- the RMSE ratio auto/old with a paired-bootstrap 95% CI

The claim in the docs is limited to the laws whose cells pass.

**Status calibration** (C4, C5, C6, C7).
- The thresholds are declared before the run: τ_clip = 0.05, and the IC-Kish threshold is the shipped
  0.125.
- The study reports coverage stratified by clip-share bin {0, (0, 1%], (1, 2.5%], (2.5, 5%], > 5%},
  and by the IC-Kish flag.
- Gated: in C4, the coverage of fits that show an interval is ≥ 0.925.
- If a declared threshold fails this gate, any change to it is a disclosed post-reading choice, as the
  X39 IC-Kish threshold was. It is confirmed on fresh seeds before it ships.
- The τ_clip rule is the largest bin edge at which fits with share ≤ edge keep coverage ≥ 0.935,
  with a one-sided 95% lower bound ≥ 0.925.

**Joint pass probability** (all gated checks true at the nominal: coverage 0.950, SE ratio 1.00,
bias 0).
- Per-check false-fail rates: coverage 0.0010, SE ratio 0.0032, bias 0.0047. The relative checks are
  near 0 when η governs.
- LTMLE and SDR are almost identical (they agree to the third decimal in A1), and never and the
  contrast are strongly correlated. That gives about 3 effectively independent checks per metric.
- Independent approximation: (1-0.0010)^3 (1-0.0032)^3 (1-0.0047)^3 = **0.973**.
- Bonferroni floor over all 24 absolute checks: 1 - 8(0.0010 + 0.0032 + 0.0047) = **0.928**.
- The near-violation floors add at most 4 × 0.0001 at the nominal.
- A correct method therefore passes with probability 0.93-0.97. A method that behaved like old at
  32k passes the SE line with probability 0.006.

**Pilot** (about 2.5 core-h).
- R=400 at 32k: LTMLE in-sample, three arms, on a disjoint pilot scenario. It stops the study if
  either rule fires:
  1. The paired auto - ref SE-ratio difference has a 95% upper bound below -0.03. The paired SD at
     R=400 is 0.0174, so the stop fires at diff < -0.0586. P(stop | 0) = 0.0004, and
     P(stop | -0.10) = 0.991.
  2. The ref arm's own SE ratio has a 95% upper bound below 0.97 (the law under-covers even
     unbounded): stop when obs < 0.909. P(stop | 1.016) = 0.002.
- R=200 on C7 checks run time and feasibility (failures, max weight). It has no stop rule on
  coverage.
- If the pilot stops, 0.2.11 falls back to Option B (section 7).

## 5. Status design: `truncated_cumulative_plugin` (withheld, parameter level)

**Shown or withheld: withheld, on the merits.**
- It is the F30 structure. A fixed bound binds on a share of rows and leaves a first-order term of the
  size of the Q error. `trimmed_ratio_plugin` withholds for exactly that.
- The interval has no conditional validity. Even against its own target psi(g_b), the SE ratio is
  0.89-0.91 at 32k.
- At small n the shortfall is large: 0.856-0.873 in-sample at 2k, and 0.861 at 8k among fits with
  sparse influence. "About 0.92, not broken" was wrong.
- The plug-in SE stays available as a diagnostic (`plugin_std_error` / `plugin_interval`, as for
  F30). The estimate is always reported.

**Record** (`_inference_status.py`).
- `code = "truncated_cumulative_plugin"`, `interval = "withheld"`, plus a `plain_reason`.
- `reason` names the omitted term (1 - g/g_b)(Q* - Q0) on clipped rows, or the sparse influence
  curve.
- `bootstrap_note`: the full-refit bootstrap repairs the variance at fixed g_b but centres on
  psi(g_b). It does not reopen the interval.
- `alternative`: keep `g_bounds="auto"` or wider, add data, or use the opt-in bootstrap as a
  sensitivity check.
- `reopened_by`: F33 (adaptive bound selection with interval theory).
- `diagnostic_noun`: "plug-in interval".

**Parameter level.**
- Add the code to `PARAMETER_STATUSES`. It stamps only the estimates that read a regimen meeting a
  trigger, and the contrasts that contain one.
- The always@5 estimate of an A1 fit keeps its interval.

**Triggers**, evaluated per regimen at the **resolved** bound:
- **T1 (truncation):** the max clipped share over the regimen's scored nodes (read through
  `_clipped_prefix`, as `LongitudinalResult._max_truncated` does) exceeds τ_clip = 0.05.
  - This is the same number as `_TRUNCATION_WARN_FRACTION`, so the warning and the status agree.
  - It applies to any bound source, whether auto or user-set.
- **T2 (weight):** both conditions hold:
  - The resolved bound is below 0.01 and admitted scored g_hat_cum < 0.01, i.e. weights the
    studied bound would have clipped.
  - The estimate's `variance_rel_sd` exceeds `SPARSE_INFLUENCE_THRESHOLD` (0.125, IC-Kish below
    about 64).

  T2 reuses the shipped `influence_row` metric. Scoping it to newly admitted weights confines it to
  the risk that (b) introduces, so it never fires at n ≤ 3,703 or on wide user bounds that main
  already ships. The 8k A1 split is its evidence: 0.861 flagged against 0.958 unflagged.
- Label flips near τ_clip are expected (A1's own share at 0.01 is 5.7%). The status is a bright line
  on a continuous risk, and the study's stratified table shows how coverage changes across it.

**Precedence.**
- Insert the record directly after `trimmed_ratio_plugin` in `STATUS_RECORDS`, in the withheld tier.
- The fit applies `precedent_status((fit_status, TRUNCATED_CUMULATIVE_STATUS))`, the constant-node
  pattern at estimator.py around line 5693. Any earlier withheld status therefore wins, and this one
  overrides every shown status.

**Where it is applied.**
- LTMLE.fit and SDR.fit, beside `_trimmed_status` (estimator.py 5156 / 9144).
- The truncation-curve replay (13599), at each replayed bound.
- Repeated fits (`repeats > 1`) use the max over draws, as `_warn_on_truncation` does.
- `_warn_on_truncation` names the status in its text.

**Interplay with `_support`.**
- The truncation support condition fires when a user bound is narrower than
  `DEFAULT_STUDIED_CUMULATIVE_G_BOUNDS` (lower > 0.01). It is an INFERENCE_GAP label about an
  unstudied configuration, independent of the status. Both can apply to one fit.
- The resolved auto bound is never narrower than 0.01, so the condition never fires on the default.
- Line 3714 reads the fitted resolved pair, or resolves with `data.effective_n` when it has no fit
  (M3).
- `TRUNCATION_LONGITUDINAL_ALTERNATIVE` becomes "Keep g_bounds='auto', or a bound at least as wide",
  which matches the status alternative.

## 6. Implementation (PR 1: rule + status + witnesses + docs)

1. `utils/bounds.py`.
   - `resolve_cumulative_g_bounds(spec, n, *, weights=None)`: "auto" gives (min(0.01, rate(n_eff)),
     1.0), sharing the Kish and rate helper with `resolve_g_bounds`, and refuses n < 3 as that does.
   - Tuples and floats pass through.
   - Other strings are refused with a message naming "auto".
   - Remove `DEFAULT_LTMLE_G_BOUNDS` and update every test that imports it (section 3).
2. `_typing.py:168`: `CumulativeGBounds = float | tuple[float, float] | Literal["auto"]`.
3. `longitudinal/estimator.py`.
   - Constructor default `g_bounds="auto"` (base 6115, LTMLE 11303, SDR 11643, IPSI 11969,
     `_Baseline` 12256).
   - Resolve once with n at 8072 and in `preflight_known_mechanisms` (8038).
   - Cross-fit fits use the full n.
   - `LongitudinalConfig` keeps `g_bounds_spec` (the user value) beside `g_bounds`, the resolved pair.
4. **Freeze the resolved pair (M4).** Every downstream use reads `config.g_bounds`, never the spec:
   - bootstrap replicates: `_replicate_estimator` (9761) sets the copy's `g_bounds` to the resolved
     tuple, because otherwise a weighted or subsampled replicate re-resolves with its own n_eff
   - `refit` (10070)
   - the truncation curve's fitted entry (14028 / 14237); its grid stays tuples
   - derived contrasts
5. `longitudinal/blip.py` (M2): resolve once in fit with n. Use the tuple for the inner estimator
   (1366), `BlipConfig` (1156), the refit settings (1594) and line 1114. Keep the spec for repr and
   `get_params`. Apply the same default in drift.py:1684 and collaborative.py:1744.
6. `methods.py:134/1956`: longitudinal "auto" maps to "auto", and `DEFAULT_LONGITUDINAL_G_BOUNDS` is
   deleted.
7. `longitudinal/sequential.py:893` `at_risk_threshold`: pass `max(resolved_lower, 0.01)`, so the
   at-risk positivity warning does not loosen above 3,703. It is a warning about the data, not about
   the bound.
8. `_summary.py:1076`: print "auto -> (0.0027, 1.0)" instead of "(the default)".
9. R ltmle compatibility text.
   - The comments at estimator.py:8070 and 10998 and the docs say that `auto` equals R ltmle's
     `gbounds` default only for n ≤ 3,703.
   - Above that there is no R comparator, so the parity claim narrows to that range.
10. `_support.py`: the changes in section 5.
11. `_inference_status.py` and `estimator.py`: the record and `_cumulative_truncation_status`, as in
    section 5.
    - Add the code to `PARAMETER_STATUSES`.
    - `tests/unit/test_inference_status_registry.py` checks Literal and table agreement.
12. Witnesses and mutants (`tests/unit/test_longitudinal_bounds.py`, fast tier). Each mutant runs as
    `pytest.raises(AssertionError)` around its witness, parametrised in one test.

    | witness | what it asserts | mutants it must catch |
    | --- | --- | --- |
    | W1 | `resolve_cumulative_g_bounds("auto", 32000)[0] == approx(5/(sqrt(32000) log 32000))`; the LTMLE default resolves below 0.01 there. Fails on 828bb2c7. | helper returns 0.01; rate with log10 |
    | W2 | n ∈ {500, 2000, 3600} resolves to exactly 0.01; a seeded n=2000 fit equals `(0.01, 1.0)` in estimate, SE and status (repr, summary and `get_params` differ by design) | min → max |
    | W3 | one-node law, intercept-only Q, known g_cum ∈ {0.006, 0.5} (half the rows each), n=20000, so b = 0.00357 < 0.006. Auto clips nothing and equals the (1e-8, 1) fit to 1e-10. The (0.01, 1) fit differs from auto by the analytic gap psi(g_b) - psi0, computed from the population score equation by a 1-D root solve, within 4 SE. | helper returns 0.01; clip at max(rate, 0.01) |
    | Kish | uneven weights: the resolved bound uses Kish n_eff and lies above the row-count value | row count instead of Kish |
    | Cross-fit | a 5-fold fit at n=20000 resolves with the full n | fold n |
    | Freeze | a bootstrap with weight-changing resampling, `refit`, a truncation-curve fitted entry and a derived contrast all carry the parent's resolved pair | re-resolve inside `_replicate_estimator` |
    | W4 (status) | a fixture with a 10% clip share gives `truncated_cumulative_plugin` on never and the contrast but not always, for auto and a user tuple; at 1% the status stays efficient; a T2 fixture (admitted g < 0.01, IC-Kish < 64) fires and stays silent at IC-Kish > 64 | τ_clip = 0.0 and τ_clip = 1.0; T2 without the admitted-g scope |
    | Support | the default never fires the `_support` truncation condition at n = 32000; (0.02, 1) does | resolve without n |
13. Docs.
    - longitudinal-tmle.md: the rule, the strict-positivity condition, no DR claim, no K theory, the
      extrapolation from Gruber et al. 2022, and the status.
    - validation-grid.md: the new row, then close F5.
    - roadmap.md: F33 narrows to (e).
    - Docstrings per `.claude/rules/docstrings.md`.
    - `python -m tests.docs_impact --worktree --body-file <body>` and `nox -s docs`.
    - The new evidence module joins `tests/docs_map.py` and a tier in `tests/tiers.py`, within
      `tests/ci-budget.json`.
14. Run the dry run (section 3) and fix the unit tests whose pinned reprs or statuses move.

**PR order (0.2.11).**
- PR 1: steps 1-14, with the fast suite green. The grid row is "pending".
- PR 2: `cumulative-bound-rate`: the pilot, then the main run, with the law, driver, manifest,
  artifacts and the grid verdict recomputed by the fast suite.
- PR 3: regenerate every study the dry run marked as moved (expect canonical_parametric_gformula and
  hazard_time_varying_multinode_properties, and possibly blip_projection and the explicit-(0.01, 1)
  studies whose status moves). Update their grid rows.
- 0.2.11 ships after PR 2 and PR 3. If the pilot stops, ship Option B instead.

## 7. Decision for Eric

- **A. Rate default plus a shown label.** Large-n A1 coverage should rise to about 0.95; fits that
  still clip, like A1 at 2k (in-sample coverage 0.86), keep a labelled interval that under-covers.
- **B. Withhold only, keep 0.01.** No study regenerates; A1-like fits clipping over 5% lose intervals
  at every n, including 32k, and fits under 5% still under-cover silently.
- **C. Rate default plus withhold (recommended).** Large-n coverage should rise to about 0.95;
  intervals are withheld where clipping or heavy weights remain (A1 up to about 8k), and studies the
  status moves must regenerate.

Recommendation: **C**. Withholding matches F30: a binding bound leaves a Q-error term with no valid
interval, and A1's small-n coverage is 0.86, not 0.92. The rate default restores intervals at large n.
The cost is about 305 core-h of study (about 140 with validated replay), plus the regenerations the
dry run finds.
