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

This section describes the study as implemented on `claude/x164-f5`
(`tests/studies/cumulative_bound_rate.py`, `_properties.py`, `_pilot.py`). Where the two disagree,
the code and `tests/unit/test_cumulative_bound_rate_design.py` decide. It applies the Opus design
review of the study (B1, M1-M7, m1-m9).

**Laws** (`tests/studies/_cumulative_bound_rate_law.py`):
- `law5` is the X164 A1 law.
- `law5_nv` is a near-violation variant with a per-step g floor of 0.06, so delta = 0.06^5, about
  7.8e-7. Here b_n is far above delta at every n, so the rate cannot reach the unbinding regime.

**Truth.** The exact quadrature. It is the same under both laws.

**Estimators.** LTMLE and SDR with the default stack, in sample (`n_folds=1`) and 5-fold. Each fit
uses the regimens `always` and `never` with `reference="never"`. The estimands are the never mean at
t=5 and the always-vs-never contrast at t=5.

**Arms.** All three run on the same draws, and every arm is a **fresh fit**. The replay shortcut of
the earlier draft was dropped, so no equivalence check is needed.
- `auto`: the new default.
- `old`: (0.01, 1).
- `ref`: (1e-8, 1), i.e. no truncation in effect.

**Keys and seeds.**
- A key is one draw of one cell under one fold setting. It fits every arm of its group and both
  estimators on that draw, so the arms are paired.
- `sample_seed(stream, cell, index)` is a 64-bit digest that names the cell, not the group. A cell's
  in-sample and 5-fold groups therefore read the same draws.
- `fit_seed` is shared by every fit of a key, so the 5-fold arms split the same folds. Across the
  roughly 16,000 declared, pilot and smoke keys, two keys share a fit seed with probability about 3%
  (the birthday bound at 2^32). That is harmless, because their draws differ.
- Streams are disjoint: `x164f5-<cell>` for the declared run, `x164f5-pilot` for the pilot and
  `x164f5-smoke` for smoke runs. A smoke draws at most n = 2,000.
- `SEED = 2026164505` and `RESAMPLING_SEED = 2026164506`. The design test checks them against every
  registered study's seeds and against more than 12,000 drawn sample seeds (12,085 are drawn).
- The primary phase is a sanity row: 400 in-sample LTMLE `ref` fits of `law5` at 32k, reading the
  never mean against its exact value. It is declared a reported scenario, and no verdict reads it.

**Cells.** C3 is dropped, because a dense law cannot move. The identity gate **I** replaces it.
Core-h is measured: the in-sample and 5-fold key times of key 0, unloaded, at one thread per
process, times R.

| cell | law | n | arms | role | R (is / 5f) | core-h (is + 5f) |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | `law5` | 32k | auto, old, ref | in-sample gated: absolute; relative vs ref; controls (old fails SE, ref passes). 5-fold: trend | 2000 / 2000 | 4.6 + 13.7 |
| C2 | `law5` | 128k | auto, ref | in-sample gated: absolute; bias vs ref. 5-fold: trend | 2000 / 500 | 11.7 + 8.5 |
| C4 | `law5` | 8k | auto, old, ref | in-sample gated: relative vs old (non-inferior). Shown-fit readings (paired against ref), the pre-registered T2 selectivity reading, and the absolute, old and ref readings are reported | 3000 / 3000 | 2.2 + 7.3 |
| C5 | `law5` | 2k | auto, ref | reported: auto = old by the cap, the clip share, the IC-Kish split | 2000 / 2000 | 0.5 + 1.8 |
| C6 | `law5_nv` | 8k | auto, old, ref | near-violation floor | 1000 / 1000 | 0.7 + 2.7 |
| C7 | `law5_nv` | 32k | auto, old, ref | near-violation floor | 1000 / 1000 | 2.2 + 7.5 |
| I | both | all | auto, old | identity, in every group that has old | (free) | 0 |

- The total is **63.1 core-h** of fits, plus about 1.45 for the pilot (of which `pilot` and
  `pilot_c4`, 0.64, are already fitted and are reread, not refitted).
- Under four parallel jobs expect 1.2-1.5x that, which is 4-6 h wall per shard of about 16 core-h
  on 4 cores.
- The earlier draft's 305 core-h came from draft per-fit times. The measured ones are 5-10x
  smaller: c1_is LTMLE takes about 1.6 / 1.3 / 1.4 s for auto / old / ref, and c4_is takes about
  0.45 s.

**Per-replicate records.**
- estimate, SE and CI, which are the plug-in values when the status withholds the interval
- `inference_status`, and which trigger explains it: T1, T2 or `inherited`
- the clipped share at 0.01 and at the resolved bound
- the minimum `g_hat_cum` on scored rows
- the largest weight
- `variance_rel_sd`
- the identity counts: applicable fits and broken fits
- seconds per fit

**Gates** (`gate_table`, published as `gates.csv`). Every gate is read for each estimator, and for
each estimand where it applies.

1. **Absolute** (C1 and C2, auto: 16 checks).
   - Coverage must be at least 0.935.
   - The SE ratio (mean SE over the MC sd) must lie in [0.955, 1.07].
   - The absolute standardized bias is a **reading, not a gate**. The unbounded reference carries a
     finite-sample TMLE bias of 0.076-0.093 SD at 32k (q05), which no bound causes. The former line
     |obs| <= 0.063 would fail the reference itself. That is review B1.
2. **Relative** (`RELATIVE_GATED`).
   - The rule is Delta >= -max(m * MCSE_pair, eta), with eta = 0.005 for coverage, 0.01 for the SE
     ratio and 0.02 for the bias. m is declared per cell by the pilot's multiplier rule (below):
     2/2/2 (coverage/SE ratio/bias) at C1 and C2, and 3/2/2 at C4.
   - Delta is auto minus the comparator for coverage and the SE ratio. For the bias it is the
     comparator's |bias|/sd minus auto's, so a positive Delta always favours auto.
   - What is gated:
     - C1 against ref, on all three metrics;
     - C2 against ref, on the bias only (its coverage and SE ratio are gated absolutely);
     - C4 against old, on all three metrics (non-inferiority, where auto is expected to be better).
   - MCSE_pair is the SD over the paired replicates of the difference of the two arms'
     per-replicate linearizations, divided by sqrt(R). For coverage that is the discordance; for the
     SE ratio and the bias it is the delta-method terms of a ratio of a mean to an SD.
   - The bias's linearizations are the **signed** ones, and the bias row's `mcse` is the MCSE of
     the signed difference d = b_auto - b_cmp. The reason is the reverse triangle inequality:
     Delta = |b_cmp| - |b_auto| >= -|b_auto - b_cmp| = -|d|. A red bias line therefore needs
     |d-hat| above the margin, so the signed difference's MCSE is the quantity that sets the
     false-fail rate and the multiplier rule.
   - The delta method of |b| is singular at 0. The earlier code multiplied each arm's term by
     sign(b), so where one arm's bias was near 0 and the two arms' signs differed, the paired
     difference became a sum and MCSE_pair was inflated. At C4 in the first pilot that gave a
     scaled bias MCSE_pair of 0.036, against 0.0024 now. A mutation witness
     (`test_the_bias_mcse_pair_reads_the_signed_bias_across_a_sign_flip`) fails if the sign
     factor returns.
3. **Controls** (`CONTROLS`). These make the design able to show the failure the fix addresses. A
   control that does not behave as declared is red.
   - At C1, old must fail the SE line (SE ratio below 0.955).
   - At C1, ref must pass the coverage and SE lines.
   - C4 has **no control**. The former one (old fails the SE line at C4) is dropped. At 8k in
     sample even ref's SE ratio is below 0.955 (0.89 never, 0.93 contrast in the first pilot), so
     old failing the line there cannot show the failure the fix addresses. Old's C4 SE ratio is a
     reading.
4. **Identity** (every group that has old, each estimator).
   - The rule: auto and old give the same estimate and plug-in SE, bit for bit, on every
     (regimen, horizon) level whose fitted cumulative g on the scored rows are all >= 0.01, and on
     every contrast at a horizon where both regimens qualify.
   - Red when fewer than **100** fits apply. On declared-n keys about 8-13 fits apply per key, so a
     group reads tens of thousands.
   - The mutation control (CLAUDE.md): `test_the_identity_fails_under_a_deliberately_perturbed_auto_bound`
     refits auto with a bound perturbed off 0.01. The identity must then count broken fits.
5. **Trigger** (every in-sample group except C5, each estimator). Every withheld status must be
   explained by T1 (clipped share > 0.05), by T2 (auto admits a bound below 0.01 and
   variance_rel_sd > 0.125), or by `inherited` (a contrast takes a withheld level's status through
   `precedent_status`).
6. **Near-violation floor** (C6 and C7, auto). The cell passes if either holds:
   - among the fits that show an interval, coverage is >= 0.925 and the SE ratio is >= 0.90;
   - or the status withholds the interval on >= 90% of fits.

   Under `law5_nv`, T1 withholds almost every auto and old fit, so the floor reads the status, not
   the rate. The plug-in readings of every arm are published.
7. **Shown-fit coverage is a reading, not a gate** (`shown_pair_reading`, kind `shown_coverage`,
   verdict `reading`; C4-C7, auto paired against ref, each estimator and estimand). On the draws
   where auto shows an interval it publishes auto's coverage minus ref's on the same draws, with
   its MCSE_pair. With at least 10 shown fits the line names where C4's relative coverage line
   would sit (-max(3 MCSE_pair, 0.005)). With fewer than 10 it names no line and no margin, so a
   reading on 1-9 fits carries no verdict-like text.
   - Why not a gate: with 50-80 shown fits per check at R = 3000, the paired comparison detects
     only gross narrowing of the shown intervals, and the C4 claim rests on the relative lines
     against old over all fits. A gate that can only fail on 10 or more one-way discordant
     intervals adds a verdict without adding evidence.
   - The earlier absolute line (shown coverage >= 0.925) stays withdrawn. The unbounded reference
     itself covers about 0.90 (never) and 0.94 (contrast) in sample at 8k in the first pilot, so
     an absolute line there gates a finite-sample deficit of the estimator that no bound causes.
     With 50-80 shown fits per check its pass probability per check was 0.22-0.75, and the joint
     pass of that design was about 0.03-0.25.
   - Every group with ref also publishes auto's shown coverage and ref's coverage on the draws
     auto shows and withholds. Each comes with a two-sided 95% Clopper-Pearson interval and its
     binomial MCSE, and the shown-minus-withheld difference comes with its MCSE.

**T2 selectivity, pre-registered** (`t2_selectivity`, one reading per estimand on C4 in sample at
R = 3000, pooled over LTMLE and SDR). T2 is **not selective at n_eff of about 8k** if either holds:
- auto's shown coverage has a two-sided 95% Clopper-Pearson upper bound below **0.925**;
- ref's coverage on the draws auto shows minus its coverage on the draws auto withholds is below
  **-2 MCSE** of that difference.

The consequence is declared now, before the run:
- If T2 is not selective, the X164 row fixes T2 inside F5 before F5 merges. That means an n-aware
  T2, a new plan, a review and a rerun of this study. It is **not** deferred to a follow-up row
  (project rule: fix within the row).
- Otherwise the docs describe the shown intervals as "not flagged", never as "validated". The
  study does not validate them.
- Pooling counts each draw once per estimator, and the two estimators' fits of a draw are close.
  The pooled intervals are therefore narrower than the draws support, which errs towards declaring
  T2 not selective.
- On the first pilot (LTMLE only, R = 400) the reading is `not_refuted` on both estimands: never
  0.82 on 11 shown fits (Clopper-Pearson 0.48-0.98), ref gap -0.084 (MCSE 0.117); contrast 1.0 on
  7 (0.59-1.0), ref gap +0.064.

Every check has something to measure, and every other reading is published with its MCSE and gates
nothing: the 5-fold groups, C2's coverage and SE ratio against ref, C4's absolute, old and ref
readings, the shown-fit readings, the T2 selectivity reading (whose consequence is above), C5, and
the other arms of C6 and C7. With the shown-fit gate and the C4 control gone, every gated C4 check
is a relative line against old, and the C4 ref cells stay positive only through the trigger gate.
The 5-fold trend is not gated because 5-fold under the reference covers 0.940 / 0.968 at 32k,
which is itself below the absolute lines.

**Readings** (`readings.csv`). The claim in the docs is limited to the laws whose cells pass.
- the clipped share and the minimum fitted cumulative g at both bounds
- the 99th percentile of |psi - psi0|/sd
- the largest weight
- the RMSE ratio auto/old, with a paired-bootstrap 95% CI
- **status calibration for every group and arm**: coverage by clipped-share bin
  {0, (0, 1%], (1, 2.5%], (2.5, 5%], > 5%} and by the IC-Kish flag, and the tau_clip reading
  (the largest edge at which coverage is >= 0.935 with a one-sided 95% lower bound >= 0.925). The
  thresholds tau_clip = 0.05 and Kish = 0.125 were declared before the run. Any change after
  reading is a disclosed post-reading choice and is confirmed on fresh seeds before it ships.
- **C1 auto shown share against the band [0.55, 0.90].** At 32k T2 fires on the IC-Kish flag where
  plug-in coverage is nominal, so a withheld share there is a conservatism the docs state. In 80
  off-stream probe fits the shown share was never 0.76 and contrast 0.68.

**Joint pass probability** (review B1). The truth is the q05 probe: 32k in sample, R = 800, scaled
to R = 2000. The reference's readings there:

| estimator, estimand | coverage | SE ratio | abs bias / sd |
| --- | --- | --- | --- |
| LTMLE never | 0.9525 | 1.016 | 0.076 |
| LTMLE contrast | 0.9487 | 1.006 | 0.092 |
| SDR never | 0.9537 | 1.016 | 0.076 |
| SDR contrast | 0.9550 | 1.005 | 0.093 |

Per-check false-fail probabilities at R = 2000. The normal approximation uses each reading's
measured MCSE times sqrt(800/2000). The order is LTMLE never, LTMLE contrast, SDR never, SDR
contrast.
- Coverage >= 0.935: 0.00012, 0.00266, 0.00003, 0.00001.
- SE ratio in [0.955, 1.07]: 0.00054, 0.00130, 0.00052, 0.00139.
- The product over these 8 checks is 0.99934.

How the 8-check product combines:
- **C1 + C2 auto absolute** (16 checks). C2 is assumed to share C1's truth, so the result is
  0.99934^2 = **0.9869**.
- **C1 ref control** (8 checks, the same checks on ref): **0.9934**.
- **C1 old control** (4 checks: old must fall below 0.955).
  - Truth: the A1 (R = 4000) and q05 (R = 800) SE ratios pooled, which gives 0.9077, 0.9085, 0.8956
    and 0.8966.
  - P(old passes) = 0.00075, 0.00091, 0.000012 and 0.000017, so P(pass) = **0.9983**.
  - On q05 alone (old at 0.914 on the contrast) these are 0.0018, 0.0356, 0.0023 and 0.0405. The
    pooled truth is the better estimate, and the q05-only figures are the pessimistic bound.
- **C4 old control.** Dropped (gate 3), so it no longer enters. It had P(pass) of about 1.
- **Relative lines.**
  - At 32k, auto and ref differ on about 0.05% of rows, so for coverage and the SE ratio
    MCSE_pair << eta/2, eta governs and the false-fail rate is about 0.
  - The bias line against ref has an upper bound of P(fail) <= Phi(-0.02/0.0075), about 0.004 per
    check, where 0.0075 is the paired MCSE of default vs ref on q05 scaled to R = 2000. auto is far
    closer to ref than default is, so this bounds it from above.
- **Floors** (C6, C7). P(withheld < 0.90) is about 0, so they add nothing.
- **C4** (recomputed from the first pilot's `pilot_c4`, 400 LTMLE keys, scaled to R = 3000; SDR is
  taken as LTMLE). Scaled MCSE_pair against old: coverage 0.00327, SE ratio 0.00218, bias
  0.00238, so m = 3/2/2 and the margins are 0.0098, 0.01 and 0.02.
  - At the pilot's point estimates (auto minus old: coverage +0.0225 never / +0.0100 contrast,
    SE ratio +0.054 / +0.044, bias -0.0075 / -0.0078 SD) the 12 relative checks fail with
    probability below 1e-6.
  - At a zero true difference on every metric they still pass jointly with probability at least
    0.9946.
  - C4 has no other verdict. The shown-fit comparison is now a reading (gate 7) and the C4
    control is dropped (gate 3). Each had P(fail) of about 0, so removing them does not move the
    figure.
  - The risk is the bias against old. At the one-sided 95% lower bound of the pilot's difference
    (-0.018 SD), the normal approximation of Delta gives each of the 4 bias checks a failure
    probability of 0.16-0.23, and the four are strongly correlated. That is conservative by about
    2x. The arms share most of their Monte Carlo noise (about 1/sqrt(R) = 0.018 SD), and Delta is
    near -|d| only when both biases fall on the side where auto's is the larger. A simulation
    with that shared noise gives 0.08-0.12.

Joint:
- Independent product: 0.9869 x 0.9934 x 0.9983 = **0.9788**.
- Bonferroni floor: 1 - (3 x 0.00657 + 0.00183) = **0.9785**, where 0.00657 is the sum of the 8
  per-check probabilities (the unrounded script gives 0.9786).
- Treating the C1 ref checks as repeats of C1 auto (they read near-identical fits at 32k):
  0.9869 x 0.9983 = **0.9853**.
- With the relative bias lines at their upper bound, the C1 and C2 bias checks give
  (1 - 0.004)^8 = 0.968. Those 8 checks are LTMLE and SDR, never and contrast, at two cells, and
  they are strongly correlated. The joint is then **0.96-0.98**.

- C4 multiplies this by about 0.995-1 at the pilot's estimates (at least 0.9946 at a zero
  difference).
  The joint stays **0.96-0.98**.

A correct method therefore passes the gated table with probability about 0.96-0.98. Power against
the defect: if auto behaved like old at 32k (SE ratio about 0.90-0.91), the SE line passes with
probability below 0.001 per check.

**Pilot** (about 1.45 core-h: `pilot` 0.49, `pilot_c4` 0.15, `pilot_c7` about 0.8). Three stages run
on `x164f5-pilot`, in this order, and each writes `<stage>-run.json` and `<stage>-readings.csv`.
The command exits 0 when the stage proceeds and 3 otherwise.

| stage | keys | fits | stops |
| --- | --- | --- | --- |
| `pilot` | 400 of C1 in sample | LTMLE, three arms | (1) paired auto - ref SE-ratio difference with upper bound Delta + 1.645 MCSE_pair < -0.03; (2) ref's own SE ratio with upper bound q + 1.645 MCSE < 0.97 |
| `pilot_c4` | 400 of C4 in sample | LTMLE, three arms | (3) withdrawn: the stage publishes `c4_shown`, the paired shown-fit reading (auto minus ref on the draws auto shows), which cannot stop it |
| `pilot_c7` | 200 of C7 in sample (the first 50 with SDR too), plus 50 each of C7 5-fold, C6 in sample and C6 5-fold with both estimators | three arms | (4) auto's LTMLE withheld share at C7 < 0.85 on either estimand stops; 0.85-0.95 warns; > 0.95 is clear |

Rules for every stage:
- (5) The stage stops if any key failed (`failed_keys` > 0), because one lost fit turns a gated cell
  red.
- `pilot_c7` checks that every estimator and fold setting the floor reads is feasible.

Stop-rule operating characteristics:
- Rule (1): P(stop | 0) = 0.0004, and P(stop | -0.10) = 0.991.
- Rule (2): P(stop | 1.016) = 0.002.
- Rule (3) is withdrawn, because the shown-fit comparison it guarded is now a reading. The first
  pilot's rows give a difference of 0 on both estimands (never 11 shown fits, contrast 7).
- The first pilot's rule (3) (absolute shown coverage below 0.935) read **only the contrast**. It
  did **not** fire: the contrast showed 7 fits and covered 7 of 7, and `pilot_c4-run.json` records
  `stopped: false`. `pilot_c4` did not proceed only because of the multiplier mismatch: the rule
  asked for 3 on coverage (a real reading) and 3 on the bias (the MCSE defect in gate 2).
- Withdrawing the absolute gate and its stop was a **voluntary post-pilot design change**. It was
  prompted by never, which the old rule did not read: auto's shown fits covered 9 of 11 (0.82)
  there, against ref's 0.90 overall. Pilot draws come from their own stream (`x164f5-pilot`), so
  no pilot draw is a main-run draw and the change spends none of the main run's data.

**Multiplier rule** (scaled). It is read by `pilot` for C1 against ref and by `pilot_c4` for C4
against old.
- A relative metric whose MCSE_pair (the larger over the two estimands), scaled to the declared run
  as x sqrt(R_pilot / R_main), exceeds eta/2 takes m = 3 instead of 2.
- The rule is applied per cell: `pilot` governs C1 and C2 (C2 takes C1's), `pilot_c4` governs C4.
  The first pilot gives C1 and C2 2/2/2 (scaled MCSE_pair 0.0016 / 0.0021 / 0.0020) and C4 3/2/2
  (0.0033 / 0.0022 / 0.0024). These are the committed `RELATIVE_MULTIPLIER` values.
- When the rule's multipliers differ from the committed `RELATIVE_MULTIPLIER` of a governed cell,
  `proceed` is false.
  The row then commits the new values before the declared run starts, and the runner changes
  nothing.

**Run guard.**
- Each `run.json` records the head, whether the tree was clean, `smoke`, the stops, the
  multipliers, `bias_vs_ref`, the C1 shown share, `c4_shown`, the C7 withheld share, the library
  versions (`versions`: numpy, scipy, scikit-learn, pandas, cleverly), and how the rows were got
  (`rows`, `fitted_head`, `verify_keys`, `verify_differs`).
- **Resumable without refitting.** A stage whose output already holds `<stage>-rows.csv.gz` rereads
  those rows. It first refits 2 keys without the checkpoint and compares their rows with the saved
  ones (relative tolerance 1e-9, fit timings excluded). On agreement `rows` is `reread` and
  `fitted_head` names the commit that fitted them. On a difference it refits the whole stage into
  `refit-<head>` and `rows` is `refitted`. Checkpoint idents do not depend on the code, so the
  check is what guards a reread against stale rows.
- Before any shard launches, the runner brief checks the published pilot records: clean, head equal
  to the pushed head, not a smoke, no failed keys, `proceed`, and rows either fitted at the pushed
  head or reread and verified.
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
  already ships. The 8k A1 split is its evidence: 0.861 flagged against 0.958 unflagged. That
  split is **not replicated on `law5`**: in the first pilot at 8k, ref covered 0.82 on the 11 draws
  auto showed (Clopper-Pearson about 0.48-0.98) against 0.90 on the draws it withheld. The
  pre-registered T2 selectivity reading (section 4) decides what follows.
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
