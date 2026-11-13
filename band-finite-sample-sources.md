# band-finite-sample: source read (research session on Eric's machine, 2026-11-11)

This is a first-hand read of the sources listed in section 12 of `band-finite-sample-plan.md`
(branch `claude/project-thread-obrtl5`). For each source it records what the source proves, under
which conditions, and whether that supports the claim the plan rests on it. The files are in
`cleverly-references\band-finite-sample\`: the PDFs, `pdftotext` extracts (`*.txt` with layout,
`*_flow.txt` in reading order), and page images for the two scanned papers. **[derivation]** marks
this session's own reasoning.

**Access.** The Project Euclid papers were downloaded as the published PDFs. Montiel Olea and
Plagborg-Møller was read from the authors' copy dated 8 August 2018 (`mikkelpm.com`), because
Wiley returned 403 for the journal PDF. Seven items are closed to this machine and were **not
read**, and nothing below rests on them:

- the two books: Hall (1992) and van der Vaart (1998);
- Borgan and Liestøl (1990) and Bie, Borgan and Liestøl (1987), which need a JSTOR login;
- Newcombe (1998, both papers) and Zou and Donner (2008), where Wiley returned 403.

No shadow library was used. Eric can supply these through a library, if needed.

## Answers in brief

| plan claim (section) | source read | verdict |
| --- | --- | --- |
| identity Wald fails for a proportion; the logit is the remedy (3.1) | BCD 2001, 2002 | **Partly supported.** Both papers document the Wald failure. BCD 2002 traces its systematic bias to the studentized statistic W_n = (p̂ − p)/√(p̂q̂/n), whose numerator and SE estimate are coupled. That is the plan's error-SE coupling. BCD evaluate the logit interval: good coverage away from 0 and 1, but "unnecessarily long". They **recommend Wilson, Jeffreys or Agresti–Coull, not the logit**. |
| "logit and arcsine interval expansions" (12) | BCD 2002 | **Not supported.** BCD 2002 gives two-term expansions only for the Wald, recentred, Wilson, Agresti–Coull, likelihood-ratio and Jeffreys intervals. It sets the logit and arcsine intervals aside as "simply way too long". |
| arcsine is worse near the edges (3.1, the draws) | BCD 2001 | Consistent. BCD 2001 says the arcsine interval's coverage "has steep downward spikes near the two edges" and "drops to zero when p is sufficiently close to the boundary". |
| symmetric percentile-t has smaller-order coverage error than the normal interval (3.5) | Hall 1988 (AoS); Hall 1986 (AoS), section 3a | **Not the paper that shows it.** Hall 1988 AoS treats one-sided critical points and **equal-tailed** two-sided intervals. For the latter, every method, percentile-t and the normal interval alike, has coverage error of order n⁻¹ (eq. (4.15)). The symmetric percentile-t result is in Hall (1988, JRSS B, "On symmetric bootstrap confidence intervals") and Hall (1992, Sec. 3.6), neither read here. Hall 1986 (section 3a) gets O(n⁻²) for a two-sided interval only after an explicit skewness-kurtosis correction of the percentile-t; the plain equal-tailed percentile-t stays at n⁻¹. |
| empirical bootstrap matches the third and fourth cumulants; wild two-point weights match the third at most (3.5) | Mammen 1993; Deng and Zhang 2020; CCKK 2022 | **The moment facts hold, but the ranking is not supported for maxima.** Mammen's weights match the first three moments, and **[derivation]** no weight with those three moments can match the fourth. But Deng and Zhang prove the same rate for the empirical and the Mammen wild bootstrap, with a slightly weaker moment condition for the wild one, and their simulations rank Mammen first and empirical "a close second". CCKK 2022 prove one bound for the empirical and for every multiplier with weights satisfying their condition (12): Gaussian, Rademacher and Mammen. |
| multiplier and empirical bootstrap are valid for maxima of (studentized) sums (12) | CCK 2013, 2017; Deng and Zhang 2020; CCKK 2022 | **Valid for maxima of sums, which covers the plan's fixed k = 11 a fortiori. None of the four analyses a studentized maximum with the variance re-estimated on each resample** (the word "studentized" does not occur in any of them). CCK 2013 Theorem 3.2 covers a statistic that a maximum of exact means approximates, which is the route for an estimated SE in the original statistic. It does not cover the restudentized bootstrap. |
| the sup-t band is a rectangle in chosen coordinates, calibrated by a max-t quantile, which argues against MOVER (3.3) | Montiel Olea and Plagborg-Møller (2018 authors' version) | **Supported for the first half, not for the MOVER argument.** Their footnote 9 defines the band as {θ : maxⱼ \|θⱼ − θ̂ⱼ\|/σ̂ⱼ ≤ c}, so c is the quantile of max-t. But their own bootstrap band (Algorithm 2) is **asymmetric** and calibrated directly on the bootstrap draws. So a band that is not of max-t form can still be calibrated exactly, and their footnote 12 doubts that the bootstrap gives refinements over the plug-in sup-t. **[derivation]** A MOVER band is still a rectangle, since any Cartesian product of intervals is one. What it is not is a member of the common-c class B(c) in any fixed coordinates. |
| first-order validity of the delta method and the bootstrap (12) | van der Vaart 1998 | not read (closed). MOPM cite van der Vaart ch. 23 for bootstrap validity in smooth i.i.d. models. |
| transformed survival intervals and bands (3.1, 12) | Borgan and Liestøl 1990; Bie et al. 1987 | not read (closed) |
| MOVER for differences of proportions (3.3) | Newcombe 1998; Zou and Donner 2008 | not read (closed). A comment in the BCD 2001 discussion cites Newcombe 1998 for one fact: when 0 < x < n, the Wilson and Wald logit intervals have the same midpoint on the logit scale. |

## 1. Brown, Cai and DasGupta (2001), *Statist. Sci.* 16(2):101–133 (with discussion)

- **What it shows.** The Wald interval's coverage is "erratic" and "far more persistent than is
  appreciated". The paper evaluates exact binomial coverage, not asymptotics. There are two
  sources of error (p 104): "discreteness and skewness ... For a two-sided interval, the rounding
  error due to discreteness is dominant, and the error due to skewness is somewhat secondary, but
  still important for even moderately large n."
- **Logit interval (Sec 4.2.3, eqs (12)-(13)).** The paper builds it as a Wald interval for the
  log odds λ̂ = log(X/(n − X)), with variance estimate V̂ = n/(X(n − X)), and inverts it. It
  "performs quite well in terms of coverage for p away from 0 or 1. But the interval is
  unnecessarily long; in fact its expected length is larger than that of the Clopper–Pearson exact
  interval." The Anscombe-modified logit is shorter, but "the coverage of the new interval is not
  satisfactory".
- **Arcsine interval (Sec 4.2.2, eq (11)).** It uses Anscombe's p̌ = (X + 3/8)/(n + 3/4). It
  "performs reasonably well for p not too close to 0 or 1. The coverage has steep downward spikes
  near the two edges; in fact it is easy to see that the coverage drops to zero when p is
  sufficiently close to the boundary." With p̂ in place of p̌ it is "much worse".
- **Recommendation (abstract).** "the Wilson interval or the equal-tailed Jeffreys prior interval
  for small n and the interval suggested in Agresti and Coull for larger n".
- **For the plan [derivation].** The dominant error BCD document, lattice oscillation, comes from
  the binomial's discreteness. A TMLE or SDR estimate of a mean is not lattice-valued, so that part
  does not transfer. What transfers is the skewness and coupling part (section 2 below). BCD's
  evidence for the logit is "good coverage away from the boundary, at the cost of length". It is
  not an endorsement: they rank it below Wilson, Jeffreys and Agresti–Coull.

## 2. Brown, Cai and DasGupta (2002), *Ann. Statist.* 30(1):160–201

- **Source of the Wald bias (Sec 2.1, eq (2.1)).** The standard interval rests on
  W_n = n^{1/2}(p̂ − p)/√(p̂q̂) ⇒ N(0, 1). With Z_n = n^{1/2}(p̂ − p)/√(pq),
  W_n = Z_n/√(1 + (1 − 2p)Z_n/√(npq) − Z_n²/n). Then
  E W_n = (p − ½)/√(npq) · {1 + 7/(2n) + 9(p − ½)²/(2npq)} + o(n^{−3/2}). "W_n has negative bias for
  p < 0.5 and positive bias for p > 0.5", and "the variance, skewness and kurtosis of W_n often
  deviate significantly from their respective asymptotic values ... especially note the high
  kurtosis values". **[derivation]** This is the plan's mechanism: the estimated SE moves with the
  error, so the studentized statistic is biased and heavy-tailed. BCD's remedy is recentring
  (p̃ = (X + κ²/2)/(n + κ²)), not the logit.
- **Expansions (Thm 1, eqs (3.11)-(3.13); Thms 2-5).** Coverage decomposes as
  "C(p, n) = (1 − α) + 'O(n^{−1/2}) oscillation' + 'O(n^{−1}) bias' + 'O(n^{−1}) oscillation' + O(n^{−3/2})"
  (Sec 4.3). For the Wald interval, "the coefficient of the nonoscillating O(n⁻¹) term is
  significantly negative whenever p is not near 0.5". These are for a lattice variable; Theorem 6
  shows the oscillation integrates out to O(n^{−3/2}).
- **Logit and arcsine (Sec 3.1).** "In the binomial case, these transformations would be the logit
  or the arcsine transformation. BCD examined these intervals also, and it was concluded that they
  do not measure up to the Wilson, Jeffreys or the likelihood ratio interval; they are simply way
  too long." **No expansion for either is given.** The plan's row "logit and arcsine interval
  expansions" should be dropped or re-sourced.

## 3. Hall (1988), "Theoretical comparison of bootstrap confidence intervals", *Ann. Statist.* 16(3):927–953

The paper is scanned; it was read from page images.

- **Setting.** It compares seven bootstrap critical points for a univariate θ, including
  percentile-t (θ̂_STUD) and the normal-theory point, through Edgeworth expansions. The examples
  are the nonparametric mean (Example 1) and functions of means.
- **One-sided (Sec 4.5, eq (4.14)).** π(α) − α is of order n⁻¹ if and only if the critical point
  is second-order correct (s₁ ≡ q₁). Otherwise it is of order n^{−1/2}. Percentile-t and
  accelerated bias correction are second-order correct.
- **Two-sided, equal-tailed (eq (4.15)).** "the equal-tailed interval I(1 − 2α) ≡
  [θ̂(α), θ̂(1 − α)] has coverage π(1 − α) − π(α) = 1 − 2α − 2n⁻¹[...]φ(z₁₋α) + O(n⁻²)". "The issue
  of second-order correctness has relatively little influence on coverage in this circumstance ...
  it does not affect the order of magnitude of the coverage error." For the mean (Example 1),
  π_STUD(α) = α − n⁻¹(κ − (3/2)γ²)(1/6)z_α(2z_α² + 1)φ(z_α) + O(n^{−3/2}). **[derivation]** The n⁻¹
  term is odd in z, so it does not cancel in the two-sided interval. The equal-tailed percentile-t
  has two-sided error of order n⁻¹, and the normal interval does too (from π_Norm, also n⁻¹), with
  different coefficients.
- **Preference (p 929).** Hall favours percentile-t "based on third-order properties of two-sided
  confidence intervals (see Section 4.4)", where interval length is concerned, but adds that
  "percentile-t intervals fluctuate erratically ... unless the variance estimate σ̂² is chosen
  carefully".
- **For the plan.** The claim in 3.5 is about **symmetric** percentile-t (|t|). The plan's max-|t|
  statistic is symmetric, so that is the relevant construction. Hall 1988 AoS does not contain the
  symmetric result, so the citation should change to Hall (1988), *J. R. Statist. Soc. B* 50,
  "On symmetric bootstrap confidence intervals", or to Hall (1992), Sec. 3.6. Neither was read here.
  Hall 1988 AoS does support the weaker statement that percentile-t is second-order correct.

## 3a. Hall (1986), "On the bootstrap and confidence intervals", *Ann. Statist.* 14(4):1431–1452, and the 1988 rejoinder (added 2026-11-11)

Eric asked for an open Project Euclid substitute for the closed symmetric-interval sources. Both
items are scanned and were read from page images. Hall (1988b), *Ann. Probab.* 16(4)
("Rate of convergence in bootstrap approximations"), was also downloaded but not read for this
question.

- **Setting.** It takes the nonparametric percentile-t for the studentized statistic
  g = {f(Ȳ) − f(μ)}/σ̂ of a smooth function of vector means (Sec 2), with t_α the bootstrap
  α-quantile of the resampled studentized statistic.
- **Theorem 2.1, eq (2.5).** P{n^{1/2}g ≤ t_α} = α + n⁻¹ψ{z(α)}φ{z(α)} + o(n⁻¹), uniformly in α.
  For the mean, eq (3.2) gives ψ(z) = −(z/6)(1 + 2z²){μ₄ − 3 − (3/2)μ₃²}. "ψ(z) vanishes if
  kurtosis and skewness are both zero ... the bootstrap approximation may be noticeably in error
  for skew, platykurtic distributions. On the other hand, contributions of skewness and kurtosis
  have some tendency to cancel in the case of skew, leptokurtic distributions."
- **Bootstrapping with the true variance (p 1434).** If the bootstrapped statistic uses σ(·)
  instead of σ̂ (not pivotal), "a term of order n^{−1/2} would be introduced".
- **Two-sided intervals (Sec 3.3, p 1436–1437).** After a first-order correction of t_α by
  n⁻¹ψ̂ (eq (3.3)), the remainder is α + n^{−3/2}ψ₁(z)φ(z) + O(n⁻²) with ψ₁ even, so the
  corrected "symmetric, two-sided confidence interval" "covers f(μ) with probability
  1 − α + O(n⁻²)". A smooth variant uses a comparison distribution matched on the third and fourth
  moments (eq (3.4)). "a single correction which improves the bootstrap approximation to order
  n^{−3/2}, actually gives an error as small as order n⁻² in the case of two-sided confidence
  intervals."
- **Rejoinder to the 1988 discussion (p 981).** "pivotal methods (e.g., percentile-t) will tend to
  be favored for simple problems such as estimation of a mean ... and often after appropriate
  transformations to stablize variance or to put the parameter space into a more useful form."
- **For the plan [derivation].** This paper still does not prove the claim in 3.5 as written.
  - **Plain percentile-t.** ψ is odd, so ψ(z)φ(z) is odd and the n⁻¹ terms add across the two
    tails. The plain two-sided equal-tailed percentile-t keeps an n⁻¹ error, with coefficient
    2ψ(z₁₋α/₂)φ(z₁₋α/₂) ∝ (κ − (3/2)γ²). Only the **corrected** interval reaches O(n⁻²).
  - **The \|t\| construction.** That the plain symmetric interval built from the quantile of
    \|t*\| reaches O(n⁻²) is the JRSS B (1988) and 1992 result, still unread.
  - **What it says about the fourth moment.** The **empirical** percentile-t, which reproduces
    every sample moment, still has the n⁻¹ error ψφ driven by κ − (3/2)γ². Hall removes it only
    by an explicit correction built from μ̂₃ and μ̂₄, or from a comparison law matched on them. So
    reproducing the fourth moment in the resampling does not by itself remove the n⁻¹ term.
    This weakens the plan's 3.5 argument that the empirical bootstrap's fourth-cumulant match is
    what the two-sided term needs. Nothing here compares the empirical bootstrap with a Mammen
    wild bootstrap.
  - The rejoinder supports transforming before percentile-t.

## 4. Mammen (1993), "Bootstrap and wild bootstrap for high dimensional linear models", *Ann. Statist.* 21(1):255–285

The paper is scanned; it was read from page images.

- **What it proves.** For least squares in a linear model with random design and dimension p that
  may grow with n, Efron's (pairs) bootstrap and the wild bootstrap are consistent for linear
  contrasts "in the whole range of the validity of asymptotic normality" (Sec 2). The F-test
  results are in Sec 4. Accuracy is compared by "formal Edgeworth expansions and simulations"
  (Sec 3).
- **Wild bootstrap moments (eqs (1.9)-(1.11)).** E(Z|F̂ᵢ) = 0, E(Z²|F̂ᵢ) = ε̂ᵢ², E(Z³|F̂ᵢ) = ε̂ᵢ³.
  The two-point choice is Zᵢ = −(√5 − 1)ε̂ᵢ/2 with probability (√5 + 1)/(2√5), else (√5 + 1)ε̂ᵢ/2.
  Two continuous choices with E U = 0 and E U² = E U³ = 1 are also given. "The condition (1.11)
  has been introduced by Liu (1988) and Härdle and Mammen (1990) to improve the rate of
  convergence".
- **For the plan [derivation].** The paper states three-moment matching; it says nothing about
  fourth moments. Pearson's inequality (kurtosis ≥ skewness² + 1) gives E U⁴ ≥ 2 for any weight
  with E U = 0 and E U² = E U³ = 1. The wild bootstrap's fourth moment is then Σ ε̂ᵢ⁴ E U⁴ ≥ 2Σ ε̂ᵢ⁴,
  while the empirical bootstrap reproduces Σ ε̂ᵢ⁴. So "matches the third at most" is right.
  Whether the fourth moment matters for the max-t band is not shown by any source read here (see
  sections 5-7).

## 5. Chernozhukov, Chetverikov and Kato (2013), *Ann. Statist.* 41(6):2786–2819

- **What it proves.** It gives a Gaussian approximation for T₀ = maxⱼ n^{−1/2}Σᵢ xᵢⱼ (centered,
  independent, c₁ ≤ Ē[xᵢⱼ²] ≤ C₁) with p possibly ≫ n (Thm 2.2, Cor 2.1). The Gaussian multiplier
  bootstrap is valid for maxima of exact means (Thm 3.1) and of approximate means (Thm 3.2,
  conditions (14)-(15)), with error Cn^{−c} under, for example, B_n²(log(pn))⁷/n ≤ C₂n^{−c₂}
  (Cor 3.1).
- **Empirical bootstrap (Comment 3.2).** "other exchangeable bootstrap methods are asymptotically
  equivalent to this bootstrap ... the empirical bootstrap is asymptotically equivalent to the
  Gaussian multiplier bootstrap, by virtue of Theorem 2.2 (applied conditionally on the data)"
  (Appendix K of the supplement, not read).
- **For the plan.** This supports first-order validity of a multiplier or empirical critical value
  for a maximum over k = 11 estimands. **[derivation]** The plan's statistic uses an estimated SE
  in the original statistic, which fits Thm 3.2's approximation route. The restudentized bootstrap
  (s*_bj recomputed on each resample) is not treated.

## 6. Chernozhukov, Chetverikov and Kato (2017), *Ann. Probab.* 45(4):2309–2352

- **What it proves.** It gives a high-dimensional CLT over hyperrectangles (Prop 2.1), and over
  simple and sparsely convex sets (Props 3.1-3.2). The rate under (M.1)-(M.2) and (E.1) is
  D_n^{(1)} = (B_n² log⁷(pn)/n)^{1/6}. Multiplier bootstrap (Cor 4.2) and empirical bootstrap
  (Prop 4.3) for hyperrectangles hold with probability ≥ 1 − α and **the same rate D_n^{(1)}**.
- **For the plan.** Both kinds are valid, and neither is shown to be more accurate. A two-sided
  max-|t| band is a hyperrectangle event, so it is covered directly. The statistic is a normalized
  sum, not studentized.

## 7. Deng and Zhang (2020), "Beyond Gaussian approximation", *Ann. Statist.* 48(6):3643–3671

- **What it proves.** It treats Tₙ = maxⱼ √n(X̄ₙ,ⱼ − EX̄ₙ,ⱼ), one-sided and unstudentized.
  - Empirical bootstrap (Thm 1): Kolmogorov–Smirnov error bounded via γ = ((log p)²(log(np/δ))³M₄⁴/(nσ⁴))^{1/6},
    so it is consistent when n ≫ (log p)⁵, against (log p)⁷ for Gaussian approximation.
  - Wild bootstrap with third-moment weights, E W = 0, E W² = 1, E W³ = 1, eq (15) (Thm 2): "the
    conclusions of Theorem 1 are all valid for the wild bootstrap under weaker moment condition".
    It uses M₄,₂ ≤ M₄.
  - Rademacher (Thm 3): only under vanishing third and fifth moments.
- **Why third-moment matching helps (Sec 1, eq (2)).** "the average third moment tensor of Xᵢ is
  well approximated by its bootstrapped version". The comparison method controls up to the
  m*-th moment, but **no theorem ranks the empirical bootstrap above Mammen's**.
- **Simulations (Sec 5, gamma data).** "Mammen's wild bootstrap is the best among all four schemes,
  empirical bootstrap is a close second, while Gaussian and Rademacher wild bootstrap methods are
  clearly worse."
- **For the plan.** This supports the plan's choice of a third-moment-matching bootstrap over
  Gaussian and Rademacher. It **does not support "empirical over Mammen"**: the theory ties them,
  and the paper's simulations lean to Mammen. The plan's own draws (bootstrap-t 0.9430 against
  Mammen-t 0.9400) are the only evidence for the empirical choice, and section 3.5 should say so.

## 8. Chernozhukov, Chetverikov, Kato and Koike (2022), *Ann. Statist.* 50(5):2562–2586

- **What it proves.** For Tₙ = maxⱼ n^{−1/2}Σᵢ(Xᵢⱼ − μⱼ), Thm 2.2 gives
  |P(Tₙ > c^B₁₋α) − α| ≤ C(B_n² log⁵(pn)/n)^{1/4} "via either the empirical bootstrap or the
  multiplier bootstrap with weights satisfying (12)". Condition (12) covers Gaussian, Rademacher and
  Mammen weights. "we do not require the weights ... to satisfy (13)" (unit third moment).
  Thm 2.3 gives (B_n² log³(pn)/n)^{1/2} for Rademacher weights under symmetric distributions.
- **For the plan.** The improved theory puts the empirical and every multiplier bootstrap on one
  bound. Third-moment matching is no longer needed for the rate. Nothing here ranks empirical
  against Mammen for a studentized maximum.

## 9. Montiel Olea and Plagborg-Møller, "Simultaneous confidence bands: theory, implementation, and an application to SVARs" (*J. Appl. Econometrics* 34(1), 2019; authors' version of 8 August 2018)

- **Definitions (Sec 2).** A simultaneous band is "a confidence set for θ with rectangular
  structure", C = C₁ × … × C_k. The one-parameter class is B(c) = ×ⱼ[θ̂ⱼ − σ̂ⱼc, θ̂ⱼ + σ̂ⱼc].
  Footnote 9: "B(c) = {θ̃ ∈ ℝᵏ | maxⱼ |θ̃ⱼ − θ̂ⱼ|/σ̂ⱼ ≤ c}. This explains the terminology 'sup-t'".
  Lemma 1, eq (5): P(θ ∈ B(c)) → P(maxⱼ |Σⱼⱼ^{−1/2}Vⱼ| ≤ c), and the sup-t band takes c = q₁₋α(Σ).
  θ = h(µ) for any continuously differentiable h, so the band can be formed in any smooth
  coordinates.
- **Implementations.** The plug-in is Algorithm 1 (Gaussian draws from Σ̂). The bootstrap/Bayes
  band is Algorithm 2: equal-tailed percentile intervals whose tail level ζ is "calibrated" so
  that the rectangle covers 1 − α of the bootstrap draws. "the proposed band is generally
  asymmetric in finite samples, although ... it lies asymptotically in the symmetric one-parameter
  class". The plug-in, bootstrap and Bayes bands are first-order equivalent.
- **Footnote 12.** "The bootstrap band is not guaranteed to deliver asymptotic refinements relative
  to the plug-in sup-t band. As the sup-t critical value q₁₋α(Σ) depends on the unknown Σ, it
  appears difficult to achieve refinements through simple bootstrap procedures." Footnote 11 adds
  that in their simulations "the asymmetric band ... can perform better in finite samples than the
  symmetric plug-in band".
- **For the plan.**
  - **Supports** the logit or `atanh` band as the sup-t band B(c) in transformed coordinates, with
    c the max-t quantile, and the per-column scale invariance of c in 3.1 (B(c) depends on the
    scales only through t).
  - **Does not support** 3.3's objection to MOVER as worded. **[derivation]** A MOVER band is a
    Cartesian product of intervals, so it is a rectangle. Algorithm 2 shows that a rectangle
    outside the class B(c) can be calibrated exactly by its own coverage of the bootstrap draws.
    The fair objection is narrower: a MOVER band is not B(c) in any fixed coordinates, so the
    max-t quantile does not calibrate it, and it would need its own root-found calibration. The
    plumbing cost and the tie on the draws remain valid reasons to prefer `atanh`.
  - Footnote 12 is a caution on 3.5. The authors doubt that a simple bootstrap refines the sup-t
    critical value, which fits the plan's own statement that the higher-order rate for the max is
    not claimed.

## 10. Not read (closed to this machine)

| source | why | what the plan uses it for |
| --- | --- | --- |
| Hall (1992), *The Bootstrap and Edgeworth Expansion*, ch. 3 | Springer book | symmetric percentile-t coverage error; see section 3 for the right journal citation |
| van der Vaart (1998), *Asymptotic Statistics*, ch. 3 and 23 | CUP book | delta method, bootstrap validity (standard; MOPM cite ch. 23 for the same) |
| Borgan and Liestøl (1990), *Scand. J. Statist.* 17:35–41 | JSTOR login | transformed survival intervals and bands |
| Bie, Borgan and Liestøl (1987), *Scand. J. Statist.* 14 | JSTOR login | as above |
| Newcombe (1998a, b), *Statist. Med.* 17:857–872 and 873–890 | Wiley 403 | MOVER, the rejected option |
| Zou and Donner (2008), *Statist. Med.* 27:1693–1702 | Wiley 403 | MOVER, the rejected option |

## What this means for the plan (for the band thread, not decided here)

1. **3.1.** Keep the logit, and cite BCD 2002 eq (2.1) for the coupling mechanism. Do not cite BCD
   for logit or arcsine expansions, which do not exist there. Say that BCD prefer Wilson, Jeffreys
   or Agresti–Coull for one proportion, and that the plan's choice rests on the band's own draws.
2. **3.5, Hall.** Re-cite the symmetric percentile-t claim to Hall (1988, JRSS B) or Hall (1992,
   Sec 3.6), which need a local read if the claim stays. Hall 1988 AoS supports only one-sided
   second-order correctness, and shows equal-tailed two-sided errors are n⁻¹ for both percentile-t
   and normal.
3. **3.5, empirical against Mammen.** The read sources tie the two theoretically, and Deng and
   Zhang's simulations favour Mammen slightly. The plan should rest the choice on its own draws
   and state that no source read here ranks them for a studentized maximum.
4. **3.5, restudentization.** No source read here analyses the bootstrap of a maximum with the
   variance re-estimated per resample. First-order validity for fixed k follows from the
   smooth-function-of-means bootstrap (van der Vaart ch. 23, not read). The finite-sample benefit
   is what the registered study tests, which the plan already says.
5. **3.3.** Reword the MOVER objection as described in section 9.
