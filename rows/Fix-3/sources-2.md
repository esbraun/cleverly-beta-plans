# Fix-3 source read 2: skew-aware and asymmetric corrections for IC Wald intervals

**Serves Fix-3 (small strata and skewed continuous targets; differences of bounded means near a bound)
and the band thread (its cells share the skew problem).** First-hand read on Eric's machine,
2026-11-13, for the coordinator's brief. This extends `rows/Fix-3/sources.md` (first read, 2026-11-12)
and `rows/Fix-2/sources.md` (df and t-reference rules). Files are in `cleverly-references\Fix-3\`.
**[derivation]** marks this session's own reasoning, never a source's claim. "Not read" means exactly
that, and nothing below rests on it.

## What was read directly, and what was not

| # | item | what was read | status |
| --- | --- | --- | --- |
| 1 | Johnson 1978, *JASA* 73:536-544 | nothing | **Not obtained** (JASA closed). Only a software-documentation description of the closely related Chen (1995) test (below). |
| 2 | Hall 1992, *JRSS B* 54(1):221-228; Hall 1992 book ch. 3 | nothing | **Not obtained** (closed). The earlier reading of Hall (1988, *Ann. Statist.*) in `band-finite-sample-sources.md` §3 is cited, not redone. |
| 3 | Zhou and Gao 2000, *Am Statistician* 54(2):100-104; Zhou and Dinh 2005, *Biostatistics* 6(2):187-200 | nothing | **Not obtained** (Taylor & Francis and OUP closed; no open copy found). |
| 4 | Boos and Hughes-Oliver 2000, *Am Statistician* 54(2):121-128 | nothing | **Not obtained.** One sentence about it is quoted from the discussion in Brown, Cai and DasGupta (2001), read earlier. |
| 5 | DiCiccio and Efron 1996, *Statist. Sci.* 11(3):189-228 | published PDF (Project Euclid, open access), all of §1-6 and the parts of §7-8 named below. | **Read.** |
| 6 | Zou and Donner 2008, *Stat Med* 27:1693-1702; Newcombe 1998, *Stat Med* 17:857-872 and 873-890 | nothing from the originals | **Not obtained** (Wiley closed). The MOVER formula is from Tang (2021, arXiv:2110.12636 v1, §2.1), which restates it from Howe (1974); Newcombe's hybrid-score interval's performance is from the tables of Agresti and Caffo. |
| 7 | Agresti and Caffo 2000, *Am Statistician* 54(4):280-288 | the author's own PDF on `users.stat.ufl.edu` (Internet Archive snapshot of 16 Jun 2025), read from page images for the tables | **Read** (pp. 280-288 of the JSTOR-scanned layout). |
| 8 | van der Laan 2017, arXiv:1708.09502 v1 | §1.2-1.3, §3 (bootstrap interval), §6 Discussion | **Read** for this question. No simulation and no Edgeworth correction. |
| 9 | Coyle 2017 dissertation, ch. 1 | §1.4-1.5 text and Figure 1.6 (page image) | **Read** again. The Springer chapter remains unread. |

## Verdict (read this first)

**1. No source read here gives a validated skew-aware or one-sided correction for an influence-curve
Wald interval of a TMLE-type estimator.** The three bodies of evidence that bear on the question are:
the bootstrap family for TMLEs (DiCiccio and Efron's BCa and bootstrap-t; Coyle's targeted bootstrap), the
classical skew-corrected t for means (Johnson, Chen; **not read**, one documentation page on Chen), and the
adjusted or score-type intervals for bounded means and their differences (Agresti and Caffo; Newcombe through
Agresti and Caffo's tables and Tang's formula). None was tested on an IC with heavy inverse weights, a skewed
continuous outcome, or a stratum of 100 to 400 rows.

**2. One-sided misses are a first-order effect and a symmetric repair cannot fix them.** Hall (1988 *AoS*,
read earlier, eq. (4.14)): a one-sided coverage error is `O(n^-1/2)` unless the critical point is second-order
correct; percentile-t and accelerated bias-corrected points are. The two-sided equal-tailed interval's error is
`O(n^-1)` either way ("the issue of second-order correctness has relatively little influence on coverage in this
circumstance"). **[derivation]** A pair of tails like 0.053 and 0.010 in a 0.05-nominal two-sided interval can
therefore hide a first-order one-sided error behind an acceptable two-sided total, and the t-reference or
`var(σ̂²)` corrections of the Fix-2 note, which are symmetric, do not move mass between tails.

**3. The one published closed-form handle on skew for a general IC is the BCa acceleration.**
DiCiccio and Efron's nonparametric acceleration is `â = (1/6) Σ U_i³ / (Σ U_i²)^{3/2}` with `U_i` the empirical
influence values of the estimator (their (6.6)): one sixth of the skewness of the empirical influence function.
**[derivation]** For an estimator with IC terms `D̂_i`, `U_i ≈ D̂_i`, so `â ≈ γ̂_D/(6√n)` with `γ̂_D` the sample skewness of
the IC terms. With their BCa definition (2.3), a normal bootstrap law and `z_0 = 0`, the endpoints reduce to
`θ̂ + σ̂ z_α/(1 - â z_α)`. For `γ̂_D = 2` and `n = 100` (`â = 0.033`) the 95% limits are `θ̂ - 1.84σ̂` and `θ̂ + 2.10σ̂`,
against ±1.96σ̂. This is an acceleration-only (`z_0 = 0`) specialization that DiCiccio and Efron do not state and
that no source validated for an IC; it ignores the bias term `z_0`.

**4. Which of these a plan can use (my reading).**
- **Skewed means (a):** BCa with `â` from the IC is the best-supported skew-aware interval, but it needs bootstrap draws of the
  estimator and, in Coyle's one study, only moved the two-sided coverage from about 0.92-0.93 to 0.94 at `n = 100`. Bootstrap-t
  over-covered and was longer. Chen's modified t (one documentation page only) is one-sided and aimed at `n` of 10 to 60.
- **Differences near a bound (b):** the Newcombe hybrid-score (MOVER with Wilson limits) and the add-two interval are the evidence
  for independent binomial arms. A TMLE difference has dependent, IC-weighted arms, for which neither is validated, and the
  correlated MOVER of Zou and Donner was **not obtained**.

## Table of corrections

| source (version read) | interval | conditions | validated in | coverage reported | general IC? |
| --- | --- | --- | --- | --- | --- |
| DiCiccio and Efron 1996 (published) | BCa: `G^-1(Φ(z_0 + (z_0 + z_α)/(1 - a(z_0 + z_α))))`; `ẑ_0 = Φ^-1(Ĝ(θ̂))`; nonparametric `â` from influence values; also bootstrap-t, ABC | smooth monotone-transformation model for BCa; `B >= 2000` replications; bootstrap-t needs a standard-error estimate per replication | correlation and eigenvalue examples at `n = 20`; no skewed-mean simulation | one-sided coverage `α + O(1/n)` against `α + O(1/√n)`; example: standard interval's tail coverages 0.12 and 0.99 against BCa near exact | **Yes** (nonparametric influence values); needs refits per bootstrap draw |
| Coyle 2017 ch. 1 | joint targeted bootstrap with Wald, percentile, bootstrap-t, BCa | TMLE of the variance consistent; joint targeting for non-Wald | TSM, binary `Y`, `n` = 100, 250, 1000, 1000 simulations | read off Figure 1.6: two-sided at `n = 100`: bootstrap-t 0.97, BCa 0.94, percentile 0.92, Wald 0.93 | **Yes** (TMLE) |
| Chen 1995 as documented in `EnvStats` | modified t `t_2 = t + a(1 + 2t²) + 4a²(t + 2t³)`, `a = √β̂₁/(6n)`; one-sided | iid sample; one direction only, matching the skew; not for two-sided | Chen's simulations (documentation only) | none stated in the documentation | **No** (iid mean; the IC of a mean is the centred observation, so a mean-of-IC analogue is natural **[derivation]**) |
| Agresti and Caffo 2000 | `p̃_i = (x_i + 1)/(n_i + 2)`; Wald with `n_i + 2` | independent binomial arms | `n_1, n_2` in {10, 20, 30} and (30, 10); `(p_1, p_2)` uniform | mean coverage at `n = 10`: Wald 0.891, add-two 0.960, hybrid score 0.954, approximate Bayes 0.952; share of cases below 0.93: 0.880 (Wald), 0.010, 0.072, 0.046 | **No** (binomial) |
| Newcombe hybrid score as tabulated by Agresti and Caffo; Tang 2021 formula | MOVER: `[δ̂ - √((θ̂_1 - l_1)² + (u_0 - θ̂_0)²), δ̂ + √((u_1 - θ̂_1)² + (θ̂_0 - l_0)²)]` | independent groups; a good one-sample interval `(l_j, u_j)` per group | tables above; Tang's stratified simulations | see above | **Partly**: any estimator with a one-sample interval, independent arms |
| van der Laan 2017 | bootstrap interval from `n^1/2(ψ(Q_n#) - ψ(Q_n))`; conservative sup-norm interval | HAL-TMLE | none (no simulation) | none | **Yes** (HAL-TMLE only) |

## 5. DiCiccio and Efron (1996), *Statistical Science* 11(3):189-228

Published version, open access.
- **Standard interval's flaw (§1, Tables 2-3).** For the correlation of 20 pairs the exact normal-theory 90% interval is `[0.47, 0.86]` with shape 0.52
  (left arm about twice the right); the standard interval `[0.55, 0.90]` has shape 1 and noncoverage probabilities 0.12 and 0.99 at the two endpoints instead of 0.05 and 0.95:
  "far too liberal at its lower endpoint and far too cautious at its upper endpoint. This kind of error is particularly pernicious". For the
  maximum eigenvalue the bootstrap intervals "extend much further to the right of the MLE than to the left". The paper measures right-left asymmetry by
  `shape = (θ̂_0.95 - θ̂)/(θ̂ - θ̂_0.05)`.
- **BCa definition (§2, (2.3)).** `θ̂_BCa[α] = Ĝ^-1( Φ( z_0 + (z_0 + z_α)/(1 - a(z_0 + z_α)) ) )`, with `Ĝ` the bootstrap cdf of `θ̂*` and two constants: the bias correction
  `z_0` (`ẑ_0 = Φ^-1(Ĝ(θ̂))`, (2.8)) and the acceleration `a`, "how quickly the standard error changes on the normalized scale". If both are zero it is the percentile
  endpoint. Motivation (2.5): there is a monotone `φ = m(θ)` with `φ̂ ~ N(φ - z_0 σ_φ, σ_φ²)`, `σ_φ = 1 + aφ`, and then (2.3) gives "exactly accurate and correct confidence limits". `z_0` and `a` are `O(1/√n)`, with estimates erring by `O(1/n)`; `â` is `SKEW_{λ=0}(l̇_λ(θ̂))/6`, one sixth of the skewness of the score of a one-parameter family ((3.9)-(3.10)).
- **Second-order accuracy (§2, (2.10); §8).** `Prob{θ < θ̂_BCa[α]} = α + O(1/n)`, against `α + O(1/√n)` for the standard interval; BCa, ABC, bootstrap-t and calibrated
  intervals are also "second-order correct" (§8). One-sided coverage is the property compared.
- **Nonparametric `â` (§6, (6.5)-(6.7)).** With `U_i = lim_{ε→0}[t((1-ε)F̂ + εδ_i) - t(F̂)]/ε` the empirical influence function,
  `â = (1/6) Σ U_i³ / (Σ U_i²)^{3/2}`; the delta-method standard error is `(Σ U_i²/n²)^{1/2}`; the jackknife `U_i = (n-1)(θ̂_(·) - θ̂_(i))` can replace the functional form. "The
  nonparametric BCa method is unfazed by complicated sample spaces."
- **Bootstrap-t (§5).** Interval `θ̂ - σ̂ T̂^(1-α)`; second-order accurate (Hall 1988; Babu and Singh 1983) and correct (DiCiccio and Efron 1992). Caveats stated: "the bootstrap-t
  algorithm can be numerically unstable, resulting in very long confidence intervals. This is a particular danger in nonparametric situations"; BCa "more conservative ... tending to stay,
  if anything, too close to the standard intervals"; "Bootstrap-t intervals are not transformation invariant. The method seems to work better if θ is a translation parameter, such as a
  median or an expectation"; it needs `σ̂*` for every replicate, "multiplies the bootstrap computations by a factor of at least p + 1". Both BCa and bootstrap-t carry "the large computational burden".
- **ABC (§4).** A second-order approximation to BCa from `p + 2` numerical second derivatives, without bootstrap draws; needs `â`, `ẑ_0` and a nonlinearity constant `ĉ_q`.
  The ABC endpoints were **not reproduced** from their displays (4.13)-(4.14).
- **Calibration (§7).** A one-sided 95% limit could need `α = 0.994` nominal ("This kind of extreme correction is worrisome"); recorded, not used.
- **Not in the paper.** A skewed-mean simulation; an IC with weights; strata of 100 to 400.

## 6. Coyle (2017) chapter 1, Figure 1.6 re-read

The joint targeted bootstrap (targeting the parameter and its asymptotic variance), `n` = 100, 250, 1000, 1000 simulations, treatment-specific mean, binary `Y`, `W` uniform,
kernel regression with CV-selected bandwidth, correct `g`; Figure 1.6 is the page-21 comparison of Wald, percentile, bootstrap-t and BCa. Values read off the figure
(approximate, dashed targets 0.95 two-sided and 0.975 per tail):

| statistic | n | bootstrap-t | BCa | percentile | Wald |
| --- | --- | --- | --- | --- | --- |
| lower coverage (target 0.975) | 100 | 0.985 | 0.968 | 0.947 | 0.942 |
| | 250 | 0.985 | 0.980 | 0.963 | 0.962 |
| | 1000 | 0.965 | 0.957 | 0.953 | 0.951 |
| upper coverage (target 0.975) | 100 | 0.987 | 0.971 | 0.981 | 0.978 |
| | 250 | 0.980 | 0.975 | 0.983 | 0.983 |
| | 1000 | 0.976 | about 0.98 | 0.980 | 0.980 |
| two-sided (target 0.95) | 100 | 0.972 | 0.938 | 0.920 | 0.928 |
| | 250 | 0.965 | 0.955 | 0.946 | 0.944 |
| | 1000 | 0.941 | about 0.93 | 0.933 | 0.931 |

At `n = 100` interval length is about 0.29 for bootstrap-t against about 0.25 for the others. **Reading:** the Wald and percentile intervals miss in one tail (the "lower" panel is
0.942 against 0.975, an upper-tail-equivalent miss of about 5.8% against the nominal 2.5%) while the other tail is slightly over-covered (0.978); BCa moves the deficient tail most of the way
(0.968 at `n = 100`, 0.980 at 250); bootstrap-t over-covers both. The text (p. 15) recommends BCa with the joint targeted bootstrap. The paper does not define the panel sign convention; the
"lower"/"upper" labels are the figure's. This is a binary outcome with a smooth mean, not a skewed continuous outcome.

## 7. Agresti and Caffo (2000)

Author copy, read from page images (pp. 280-288).
- **Single proportion (§1).** Wald interval after adding 2 successes and 2 failures: `p̃ = (X + 2)/(n + 4)`, standard error `√(p̃(1-p̃)/ñ)`, `ñ = n + 4`. Its midpoint equals the 95% score interval's.
  "For all n great improvement occurs for p near 0 or 1": with `p = 0.01` the `n` needed for Wald coverage at least 0.94 uniformly above that `n` is 7963 (Brown et al.), whereas the adjusted
  interval is at least 0.94 "for every n"; at `p = 0.10` the values are 646 and 11. The Wald interval "behaves especially poorly with small n for p near the boundary, partly because of the
  nonnegligible probability of having p̂ = 0 or 1 and thus the degenerate interval [0, 0] or [1, 1]".
- **Difference (§2, (2)).** `p̃_i = (X_i + 1)/(n_i + 2)` for each sample (t = 4 pseudo observations in total, one of each type per sample), then the Wald formula
  `(p̃_1 - p̃_2) ± z_{α/2} √(p̃_1(1-p̃_1)/(n_1 + 2) + p̃_2(1-p̃_2)/(n_2 + 2))`, truncated to `[-1, 1]`.
- **Evidence (Table 1, p. 282).** 95% intervals, `(p_1, p_2)` uniform on the unit square. Mean coverage at `n_1 = n_2 = 10`: Wald 0.891, `t = 2` 0.949, `t = 4` 0.960, `t = 6` 0.958, `t = 8` 0.945,
  Newcombe hybrid score 0.954, approximate Bayes 0.952. At `n = 20`: 0.924, 0.949, 0.956, 0.955, 0.948, 0.953, 0.951; at `n = 30`: 0.933, 0.949, 0.954, 0.954, 0.949, 0.950, 0.951; at `(30, 10)`:
  0.895, 0.948, 0.959, 0.959, 0.950, 0.950, 0.952. Share of cases with coverage below 0.93 at `n = 10`: Wald 0.880, `t = 2` 0.090, `t = 4` 0.010, `t = 6` 0.100, `t = 8` 0.235, hybrid 0.072, Bayes 0.046.
  Abstract: with 10 per sample the nominal 95% difference interval has coverage below 0.93 in 88% of cases for Wald and in 1% for the adjusted interval; mean distance from nominal 0.06 against 0.01.
- **Near a bound (Figures 4-6, p. 284).** "Only rarely does the adjusted interval have coverage significantly below the nominal level. On the other hand ... it can be very conservative when `p_1` and `p_2` are both close
  to 0 or 1, say with `(p_1 + p_2)/2` below about 0.2 or above about 0.8 for the small sample sizes studied. This is preferred, however, to the very low coverages of the Wald interval in these cases."
  For `n_1 = n_2 = 10` and `p_1 = 0.3` the Wald interval has the greater expected length for `p_2` between 0.11 and 0.89, so its poor coverage "does not occur because it tends to be too short".
- **Limits stated.** "There is no reason to expect an optimal interval to result" from adding the same number of pseudo observations to each sample. i.i.d. binomial arms only.
- **For the difference when one arm is near its bound (b).** The add-two interval is conservative there by the authors' own statement and not tested for dependent arms. **[derivation]** For an IC-weighted
  TMLE arm the pseudo-observation device has no direct meaning, because the arm's effective count is set by the weights.

## 8. MOVER and Newcombe's hybrid interval (read second hand)

The originals (Newcombe 1998; Zou and Donner 2008) were **not obtained**. What was read:
- **Formula (Tang 2021 arXiv v1, §2.1, display (1)).** For `δ = θ_1 - θ_0` with a `(1-α)` interval `(l_j, u_j)` for each group's `θ_j`, the MOVER interval is
  `[δ̂ - √((θ̂_1 - l_1)² + (u_0 - θ̂_0)²), δ̂ + √((u_1 - θ̂_1)² + (θ̂_0 - l_0)²)]`. "The underlying idea is that the variance can be recovered as `(θ̂ - l)²/z²_{α/2}` or `(u - θ̂)²/z²_{α/2}`." It is
  "asymptotically equivalent to the Wald CI, but generally has a better performance in finite samples"; one picks "a one-sample CI with good properties" (score for binary, Poisson, survival).
  Tang compares two alternative combinations and reports formula (1) "outperforms the two alternatives for binary outcomes" in unreported simulations. The groups are **independent**.
- **Performance of the hybrid-score case.** Agresti and Caffo's Table 1 above (hybrid score: 0.954 at `n = 10`, 0.072 of cases below 0.93).
- **Wilson and logit (BCD 2001 discussion, read earlier).** "Newcombe (1998) showed that when 0 < x < n the Wilson interval and the Wald logit interval have the same midpoint on the logit scale."
- **For TMLE arms (b).** **[derivation]** The treatment-specific means of one sample are not independent (they share `W`), so formula (1) needs a covariance term; the correlated version
  is the part of Zou and Donner that was not obtained. The one-sample intervals `(l_j, u_j)` would have to come from an IC-based interval that is itself asymmetric near the bound.

## 9. Chen (1995) and Johnson (1978): documentation only

Johnson (1978) was **not obtained**. The `EnvStats` manual page for `chenTTest` (CRAN documentation, not the paper) describes Chen (1995, *JASA* 90:767-772) as follows.
- **Problem.** For a positively skewed distribution and small `n`, the t statistic is negatively skewed under the null, so a test against the upper alternative has Type I error below nominal with a loss of power.
- **Statistic.** `t_2 = t + a(1 + 2t²) + 4a²(t + 2t³)`, `a = √β̂₁/(6n)`, `√β̂₁ = μ̂₃/σ̂³` with unbiased central moment estimates `μ̂₃ = n/((n-1)(n-2)) Σ(x_i - x̄)³`.
- **Use.** One-sided only: the upper alternative for positive skew, the lower for negative skew; "not applicable to testing the two-sided alternative"; critical values from `z`, `t_{n-1}` or their average
  (z or average for `n <= 10` or `α <= 0.01`; t or average for `n >= 20` or `α >= 0.05`, from Chen's simulations). Confidence intervals are obtained by inverting the test.
- **Not stated in the documentation.** Chen's coverage numbers, and the relation of the form to Johnson's. This is the iid sample mean.

## 10. van der Laan (2017) re-read for this question

- No Edgeworth-corrected interval and no simulation. §1.3: the higher-order influence-function expansions "can be directly incorporated in the construction of confidence intervals, thereby possibly
  leading to improved finite sample coverage. These higher order expansions rely on hard to estimate objects such as a multivariate density in a denominator, giving rise to enormous practical challenges
  to construct robust higher order confidence intervals" (citing Robins, Li, Tchetgen and van der Vaart, and the "higher order TMLE" of Carone et al. 2014, 2017 and Diaz et al. 2016, none read).
- §3 (display after the bootstrap interval): the bootstrap interval is `[ψ_n + q^#_{0.025}/n^1/2, ψ_n + q^#_{0.975}/n^1/2]` from the percentiles of `n^1/2(ψ(Q_n#) - ψ(Q_n))`; the studentized
  variant "could potentially dramatically improve the coverage relative to using the first order" Wald interval. It is for the HAL-TMLE with a bounded sectional variation norm.
- §6 Discussion: "one has to pay a significant price for using the computationally attractive influence curve based confidence intervals, by generally reporting overly optimistic confidence intervals."

## 11. What a plan can take, and what it must derive

1. **Take:** BCa as the skew-aware second-order interval, with the nonparametric acceleration `â = (1/6) Σ U_i³/(Σ U_i²)^{3/2}` taken from the IC, and check it against bootstrap-t's over-coverage (Coyle's Figure 1.6).
2. **Derive:** whether the acceleration-only closed form `θ̂ + σ̂ z_α/(1 - â z_α)` is adequate without bootstrap draws and without `z_0`; its tail coverage at `n` of 100 to 400 for a skewed, weighted IC.
3. **Derive:** an interval for a difference of two dependent, IC-weighted means when one arm is near its bound: MOVER with a covariance term and an asymmetric per-arm interval, or a transformed (logit or log-ratio) delta method. No source read gives one.
4. **Do not rely on:** Johnson (1978), Hall (1992) both items, Zhou-Gao, Zhou-Dinh, Boos-Hughes-Oliver, Zou-Donner, Newcombe: not read. Chen (1995) is known only from one documentation page.

## Not read

Johnson 1978; Hall 1992 (JRSS B and book ch. 3); Zhou and Gao 2000; Zhou and Dinh 2005; Boos and Hughes-Oliver 2000; Zou and Donner 2008; Newcombe 1998 (both papers); the original Chen (1995); Howe (1974);
the Springer chapter of Coyle and van der Laan; DiCiccio and Efron's ABC displays (4.13)-(4.14) and §7 in detail; Carone et al. (2014, 2017) and Diaz et al. (2016) on higher-order TMLE intervals.
