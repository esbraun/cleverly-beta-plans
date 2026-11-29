# X2 local source read: replicate-weight variance estimators

Local research session on Eric's machine, 2026-11-28. **[derivation]** marks this session's own
reasoning. Files are in `cleverly-references\X2\`.

## What was and was not read

| source | read? | version |
| --- | --- | --- |
| Krewski and Rao (1981), Ann Stat 9(5):1010-1019, doi:10.1214/aos/1176345580 | yes, pp. 1011-1016 | published (Project Euclid scan) |
| Judkins (1990), Fay's method, J Official Stat 6(3):223-239 | yes, pp. 224-227, 229-230, 236-237 | published (SCB journal archive scan) |
| Fay (1989), replicate weighting, ASA Proc. Survey Research Methods, 212-217 | yes, pp. 212-214 and the degrees-of-freedom passage | proceedings |
| Rao (1994), resampling methods for complex surveys, ASA Proc. (a substitute) | yes, pp. 35-39 | proceedings |
| Ash (2014), successive difference replication, Survey Methodology 40(1) (a substitute) | yes, Sections 1 and 2.1 | Statistics Canada HTML |
| **Rust and Rao (1996)** | **no**: closed, no open copy found | |
| **Binder (1983)** | **no**: closed | |
| **Shao (1996)** | **no**: closed | |
| Rao, Wu and Yue (1992), Survey Methodology | **no**: Statistics Canada refused the download | |

So three of the five requested sources are unread, and **nothing below establishes the bootstrap
formula or the conditions for an M-estimator** from a first-hand source. Kolenikov (2010), which
the cloud thread is reading, is the place for the bootstrap.

## (a) Variance formulas, constants and centring

Notation: θ̂ the full-sample estimate, θ̂_r a replicate estimate, h strata, n_h PSUs.

| method | formula | centre | source |
| --- | --- | --- | --- |
| jackknife, one stratum | n^{−1}(n − 1) Σ_i (θ̂^i − θ̄)² | replicate mean | Krewski-Rao (2.2) |
| stratified delete-one-PSU, v_J^(1) | Σ_h ((n_h − 1)/n_h) Σ_i (θ̂^{hi} − θ̂^h)² | stratum replicate mean | Krewski-Rao (2.3), Jones |
| stratified delete-one-PSU, v_J^(2) | Σ_h ((n_h − 1)/n_h) Σ_i (θ̂^{hi} − θ̂)² | full sample | Krewski-Rao (2.4); Rao (1994) (3.2) |
| BRR, v_B^(1) | (1/S) Σ_j (θ̂^(j) − θ̂)² | full sample | Krewski-Rao (2.12); Rao (4.1) |
| BRR, complement forms | Σ (θ̂^(j) − θ̂_c^(j))²/(4S); and the average of the two half-sample squares | | Krewski-Rao (2.13), (2.14) |
| Fay | [1/(1 − k)²] (1/T) Σ_t (θ̂_t − θ̂)² | full sample | Judkins p. 225 |
| Fay, Rao's notation | (1/(ε² R)) Σ_r (θ̂^(r)(ε) − θ̂)² | full sample | Rao (1994) (4.2) |
| Fay with 1.5/0.5 factors | (4/k) Σ_r (Y(r) − Y(0))² | full sample | Fay (1989) (3.1) |
| successive difference | (1 − f)(4/k) Σ_r (Ŷ_r − Ŷ)² | full sample | Ash (2014), Theorem 1 and its proof |

- **Fay weights** (Judkins p. 225): within stratum h, replicate t, weights
  (1 + d_th(1 − k)) w_h1 and (1 − d_th(1 − k)) w_h2, d_th = ±1 from a matrix with orthogonal
  columns, 0 ≤ k < 1. So the factors are 2 − k and k, and BRR is k = 0. Judkins' k is the "rho"
  of common software **[derivation]**. 100(1 − k) is the "perturbation factor"; Rao's ε is 1 − k.
- **Successive difference** replicate factors (Ash, Theorem 1):
  f_{i,r} = 1 + 2^{−3/2} h_{a_i,r} − 2^{−3/2} h_{b_i,r}, with rows a_i, b_i of a Hadamard matrix of
  order k assigned to unit i. Factors are about 1.7, 1.0 and 0.3. All k replicates are needed,
  including those in which every factor is 1.
- **BRR design** (Krewski-Rao, Section 2.3): n_h = 2 in every stratum, a set of balanced half
  samples from Hadamard matrices, L + 1 ≤ S ≤ L + 4.
- **Mean versus full-sample centring** is what separates v_J^(1) from v_J^(2) above. Both are
  consistent under the conditions below, and in the linear case the jackknife and balanced BRR
  forms all reduce to the usual estimator (Krewski-Rao p. 1013). Rao (1994) and Fay centre at the full
  sample.
- JK1 is the one-stratum case and JKn the stratified one **[derivation]** (the names are
  software's, not these papers').

## (b) Consistency, and re-estimation versus linearisation

**Krewski and Rao (pp. 1014-1016).** Sequence of finite populations with L → ∞ strata; PSUs
selected **with replacement**, independent subsampling within them; θ = g(Ȳ).

- C1: Σ W_h E|y_hik − Ȳ_hk|^{2+δ} = O(1). C2: max n_h = O(1). C3: max W_h = O(1/L).
  C4: n Σ W_h² Γ_h/n_h → Γ, positive definite. C5: Ȳ → μ. C6: the first derivatives of g are
  continuous near μ.
- Theorem 3.3: linearisation variance consistent and the t statistic asymptotically N(0, 1).
  Theorem 3.4: the same for all six jackknife variances. Theorem 3.5 (n_h = 2): the same for the
  three BRR variances. Each replicate θ̂ is the **fully recomputed** g at the replicate means.

**Both are consistent for the same limit**, so asymptotically they agree. Where they differ:

- Rao (1994), Result 2: as the Fay perturbation ε → 0, the modified BRR variance tends to the
  Taylor linearisation variance; choosing ε_n = n^{−1/2} brings the two within O_p(n^{−2}). In the linear case it equals the usual estimator for every ε (Result 1; Judkins
  Section 2).
- Rao (1994), Section 3 (citing Yung and Rao): linearising the jackknife with post-stratified
  weights gives Rao's robust linearisation variance, equal to higher order when n_h = 2.
- Judkins' simulations (pp. 229-230, 236; his jackknife is the half jackknife): for ratios with a noisy denominator, BRR can be useless and
  the jackknife is better; for a regression coefficient BRR tends to over-estimate and the
  jackknife to under-estimate; for a median the jackknife "does not perform at all well". A
  perturbation factor of 50 to 70 per cent was the most robust.
- **None of the sources read treats replicating a linearised value (an influence function) under
  replicate weights for a data-adaptive estimator.** **[derivation]** For a linear statistic every
  scheme above reproduces its own variance formula, so replicating a fixed linearised total is a
  valid estimate of the variance of that total; it holds nuisance estimates fixed and so relies on
  the estimator's asymptotic linearity, which these sources do not address.
- **M-estimators:** not established here (Binder unread). Rao (1994), Section 1, says only that
  resampling handles linear and logistic regression with post-stratified weights.

## (c) Degrees of freedom

- None of the passages read states a degrees-of-freedom rule for intervals. Krewski and Rao give
  normal limits as L → ∞.
- Fay (1989, p. 214) counts "algebraic degrees of freedom" of a variance estimator as the number
  of non-zero eigenvalues of its quadratic form (two per grouping of strata in the example), and
  cautions that a variance from an arbitrary subset of the replicates may be unsatisfactory
  (p. 213).
- The "PSUs minus strata" convention is **not** confirmed by anything read here; Rust and Rao
  (1996) is the usual citation and was not obtained.

## (d) Re-calibrated and non-response-adjusted replicate weights

- Rao (1994), Section 3: with post-stratification or generalised regression calibration, **recompute
  the calibration weights for every replicate** (each time a cluster is deleted), then apply the
  usual formula to the recomputed estimates ((3.3), (3.4)). The same section notes that
  linearisation software then handled only totals, means and ratios under post-stratification.
- Judkins (p. 224): ideally each half-sample estimate "should have all stages of weighting
  performed on it in exactly the same manner" as the full sample. Small non-response or
  post-stratification cells make this fragile under BRR, which is why Fay perturbs gently.

## (e) Where a method fails

- **BRR** needs exactly two PSUs (or groups) per stratum; no general construction for arbitrary
  n_h (Krewski-Rao p. 1013). A replicate can be undefined when a denominator is zero (Judkins
  p. 226; Rao p. 39); Fay's method avoids this.
- **Jackknife on non-smooth statistics**: poor for medians (Judkins pp. 224, 236). Rao (p. 39)
  cites consistency of BRR for the median and low-income proportion (Shao and Wu; Shao and Rao,
  not read), and consistency of Fay's method for fixed ε; the delete-one-cluster jackknife might
  work as cluster sizes grow, with no theory then.
- **One PSU per stratum**: Judkins Section 5 gives a collapsed-strata Fay adaptation, which is
  conservative.
- **Finite population corrections and without-replacement sampling**: Krewski and Rao assume
  with-replacement PSU selection (except stratified simple random sampling, p. 1012). Rao (p. 36):
  treating without-replacement first stages as with-replacement generally over-estimates the
  variance, slightly when first-stage fractions are small. Ash's successive-difference formula
  carries (1 − f), for systematic sampling from an ordered list.
- **Fay with k near 1**: Judkins (p. 236) finds a very small perturbation factor worse than the
  jackknife for the median.
