# X130 local source read: learner-assessment tools

Local research session on Eric's machine, 2026-11-29. **[derivation]** marks this session's own
reasoning. Files are in `cleverly-references\X130\`.

## What was and was not read

| item | requested source | read? | what was read |
| --- | --- | --- | --- |
| 1 | Politis and Romano (1994), *Ann. Statist.* 22(4):2031-2050 | yes | the published scan (Project Euclid): pp. 2032-2035, 2037 and 2039; Section 3 (time series) not read closely |
| 2 | Bertail, Politis and Romano (1999), *JASA* 94(446):569-579 | **no**: closed; the HAL records are notices without a file; Politis's page links no copy | substitutes below |
| 3 | Silverman and Young (1987), *Biometrika* 74(3):469-479 | **no**: Oxford refuses access; the DTIC scan site was under maintenance | De Angelis and Young (1992), a review by one author |
| 3 | Silverman (1986), *Density Estimation*, §6.4.1 | **no**: a book with no open copy found | nothing replaces its formula |
| 4 | Gneiting, Balabdaoui and Raftery (2007), *JRSSB* 69(2):243-268 | yes | the published open-access article (Oxford HTML), Sections 1-3 and Appendix A |
| 5 | Franklin et al. (2014), *CSDA* 72:219-226 | yes, **author manuscript** | PMC3935334, whole paper |
| 6 | Athey, Imbens, Metzger and Munro, *J. Econometrics* | **preprint only**: ScienceDirect refuses automated access | arXiv:1909.02210**v3** (22 Jul 2020) |
| 7 | Czado, Gneiting and Held (2009), *Biometrics* 65(4):1254-1261 (added 2026-12-02, section 7) | **manuscript only**: Wiley refuses automated access, and the University of Zurich repository copy sits behind a bot check that was not bypassed | the authors' technical-report manuscript of 5 September 2007 (TU Munich repository copy, 29 pages): Sections 1 to 3 and Appendices A and B; the case studies and the discussion only skimmed |

Someone with access would need to supply items 2 and 3 and the published PDF of item 6.

## 1. Subsampling validity (Politis and Romano 1994)

**Theorem 2.1** (i.i.d. case, pp. 2033-2034).

- Setup: `T_n` estimates `θ(P)`; `J_n(P)` is the law of `τ_n(T_n − θ)`. `L_n(x)` (2.1) is the share
  of all `C(n,b)` subsamples of size `b` with `τ_b(S_{n,i} − T_n) ≤ x`.
- **Assumption A:** `J_n(P)` converges weakly to a limit law `J(P)`.
- Conditions: `τ_b/τ_n → 0`, `b → ∞`, `b/n → 0`. The paper writes `b` where the request writes `m`.
- (i) `L_n(x) → J(x,P)` in probability at continuity points `x`.
- (ii) If `J(·,P)` is continuous, `sup_x |L_n(x) − J_n(x,P)| → 0` in probability.
- (iii) If `J` is continuous at its `1−α` quantile, the interval
  `[T_n − τ_n^{−1} c_n(1−α), ∞)` has asymptotic coverage `1−α`.
- (iv) With `Σ_n exp{−d[n/b]} < ∞` for every `d > 0` and `τ_b(T_n − θ) → 0` a.s., (i) and (ii)
  hold almost surely.

**Corollary 2.1** (p. 2037): the same holds with `s → ∞` subsamples drawn at random, with or
without replacement. This is the form code would use.

- Remark 2.1 (p. 2035): at `τ_n = √n` the conditions are `b → ∞`, `b/n → 0`; `b` of order `n` does
  not work in general.
- Section 2.3.1 (p. 2037): a studentised version, given a scale estimate with a positive limit.
- Section 2.4 (pp. 2038-2039): choosing `b` is a heuristic there; in regular cases it suggests
  `b = n^{2/3}`.
- The rate `τ_n` is taken as **known**.
- **[derivation]** For a learner-based estimator, Assumption A is the thing to be argued: the
  theorem does not supply a limit law.

## 2. Estimating the rate (Bertail, Politis and Romano 1999 not read)

**Restatement** by Dong, Otsu and Taylor, "Inference in the presence of unknown rates", STICERD
EM630 (PDF dated Sept 2023), Section 2, pp. 4-6. They credit the method to Bertail et al.,
including their Lemma 1 and Theorem 1, and add a logarithmic factor.

- Let `K_b` be the empirical distribution of the **unscaled** `T_{b,s} − T_n`. With a limit law at
  rate `n^β`, `log K_b^{−1}(t) = log K^{−1}(t) − β log b + o_p(1)`.
- Average over quantile points `t_1..t_J` and regress on `log b_i` over several sizes: with
  `y_i = J^{−1} Σ_j log K_{b_i}^{−1}(t_j)`, the least-squares slope of `y_i` on `log b_i` is
  `−β̂`. (Their rate `n^{β1} (log n)^{β2}` adds the regressor `log log b_i`.)
- Their Assumption (p. 5): i.i.d. data; the limit law at that rate; `K` continuous and strictly
  increasing on its support; `b → ∞`, `b/n → 0`.
- Their Theorem 1 (p. 6), "a generalization of Bertail, Politis and Romano (1999, Theorem 1)":
  with `b_i = n^{γ_i}`, `0 < γ_1 < … < γ_I < 1`, `β̂1 − β1 = o_p((log n)^{−1})`. Theorem 2:
  subsampling with the estimated rate stays uniformly consistent.

**Cautions.**

- **[derivation]** `log K_b^{−1}(t)` needs a positive quantile, so the `t_j` must sit above the
  median, or differences of quantiles be used. The restatement does not say which, and the original
  was not seen. **Do not code the 1999 estimator from this note alone.**
- McElroy and Politis, "Computer-intensive rate estimation…" (authors' draft of Oct 2006; later
  *Ann. Statist.* 35(4)), describe the 1999 method only in words: compare the statistic's
  distribution across subsample sizes; consistent under weak conditions; the subsample sizes must
  be chosen with care; it can fail under long-range dependence.
- Politis, Romano and Wolf, *Subsampling* (1999), Chapter 8, is the book treatment. Not read.

## 3. The smoothed bootstrap

**From De Angelis and Young (1992), *Int. Statist. Rev.* 60(1):45-56** (published scan),
Sections 2-3, pp. 46-49.

- Smoothed resampling (eq. (2.4), p. 47): `Y = x_I + h ε`, `I` uniform on the data indices, `ε`
  from the kernel `K`. `h = 0` is the ordinary bootstrap, and consistency needs `h → 0`.
- For a linear functional `α(F) = E a(X)` with smooth `a` (eq. (2.5), p. 47):
  `MSE(h) = C0/n + C1 h²/n + C2 h⁴ + …`, `C1 = cov(a(X), a''(X))`, `C2 = {E a''(X)}²/4`
  (printed without the kernel's second moment).
- **When it helps:** if `C1 < 0` some `h > 0` lowers the mean squared error; if `C1 ≥ 0` the best
  `h` is 0. They credit the full derivation to Silverman and Young (1987). The best `h` is of order
  `n^{−1/2}`, far smaller than the `n^{−1/5}` for estimating the density, and the gain is **second
  order** only (p. 48).
- Whether `C1 < 0` depends on the unknown `F`; they find no global rule (p. 48).
- Rescaling the kernel estimate (which they attribute to Silverman and Young) changes second-order
  terms, not the rate (p. 48).
- **First-order gains** can occur for quantities that depend on the density locally, such as the
  variance of a sample quantile: with `h` of order `n^{−1/5}` the relative error improves from
  `n^{−1/4}` to `n^{−2/5}`, given a smooth enough `F` (Section 3, p. 49).

**The shrunk, variance-preserving version.** Neither requested source for it was read.
**[derivation]** `Y = x_I + hε` has variance `s² + h² σ_K²` (`s²` the empirical variance with
divisor `n`), so

    Y = x̄ + (x_I − x̄ + hε) / √(1 + h² σ_K² / s²)

keeps the mean `x̄` and variance `s²`. Silverman (1986, §6.4.1) is the usual citation for this;
that attribution is **unverified** here.

## 4. The PIT check (Gneiting, Balabdaoui and Raftery 2007)

- Framework (Section 2): nature draws `x_t` from `G_t`; the forecaster states `F_t`; both
  continuous and strictly increasing.
- **Definition 1** (§2.1). `(F_t)` is **probabilistically calibrated** relative to `(G_t)` if
  `T^{−1} Σ_t G_t(F_t^{−1}(p)) → p` for all `p ∈ (0,1)` (condition (3)), almost surely. The same
  definition gives exceedance, marginal and strong calibration.
- PIT: `p_t = F_t(x_t)` (§3.1).
- **Theorem 2** (§3.1): if `x_t ~ G_t` form a *-mixing sequence, then
  `T^{−1} Σ 1(p_t ≤ p) → p` a.s. for all `p` **iff** `(F_t)` is probabilistically calibrated.
  Proof in Appendix A.2.
- Theorem 3 (§3.2) is the marginal-calibration counterpart. Theorem 1 (§2.4) is a variance bound
  under finite probabilistic calibration with one fixed `F`.
- **A uniform PIT histogram is necessary, not sufficient**, for the ideal forecast: Hamill's biased
  forecaster passes it (Section 1). Hence "maximise sharpness subject to calibration", a principle
  they call **conjectured** (§2.4).
- §3.1: histogram shapes (U for too narrow, hump for too wide, triangle for bias); 10 or 20 bins;
  formal uniformity tests are often undone by dependence.
- **[derivation]** The theorems take each `F_t` as the stated forecast for `x_t`. A predictive
  distribution fitted on the same rows it is checked against is not covered; use held-out rows.

## 5. Plasmode design (Franklin et al. 2014; manuscript numbering)

- **Principle** (Section 2): resample the observed covariates and exposure **unchanged**; simulate
  only outcomes, with a chosen true effect.
- 2.1 build the cohort. 2.2 choose outcome covariates `C1`.
- 2.3 fit two Cox models on the real data, for the event and for censoring.
- 2.4 take their Breslow baseline survivals and coefficients; **set the true effects by replacing
  coefficients** (also to strengthen confounding). 2.4.1: raise the baseline survival to a power
  `δ` so that the mean event probability matches a target.
- 2.5 draw `J` bootstrap samples of size `n ≤ N` of `(C, X)` with replacement; generate event and
  censoring times by inverting each subject's survival functions; keep the earlier one. Hiding
  some of `C1` from the analyst creates unmeasured confounding.
- 2.6 analyse the `J` datasets.
- Application (3.1): 236,314 statin initiators; 61 outcome covariates; 500 datasets of 100,000;
  hazard ratios 1.0 (event rate 1.7%) and 1.5 with other coefficients doubled (about 5%).
- Stated limits (Section 4): outcomes depend on the investigator's `C1`; conclusions are specific
  to the source cohort.
- **[derivation]** The truth set this way is the model's **conditional** hazard ratio; the paper
  itself notes that its propensity-score estimators target a different quantity under a non-null
  effect (3.3). An assessment tool must compute the truth for the estimand it reports.

## 6. WGAN simulation design (Athey et al.; arXiv v3 numbering)

**The published section numbers could not be checked.** Cite these as arXiv v3.

| topic | arXiv v3 | content |
| --- | --- | --- |
| bootstrap critique | §2.1 | kernel estimates do poorly in high dimension and with bounded support; the bootstrap cannot generate unseen observations, so in a large resampled population the propensity score would be 0 or 1 |
| conditional WGAN | §2.6, Algorithm 2 | generator `g(Z \| V; θ_g)` and critic `f(X \| V; θ_c)`; gradient penalty `λ = 5`, 15 critic steps per generator step |
| LDW population truth | §3.3 | WGAN for covariates given treatment and for `Y(0)`, `Y(1)` given treatment and covariates; one population of `10^6` units keeping the treated share; both potential outcomes drawn independently; the truth is the mean of `Y(1) − Y(0)` over the **treated** |
| robustness | §5: 5.1 sample (10 draws of 80% without replacement), 5.2 network architecture, 5.3 training-data size | rankings of estimators are reported with these variations |

- **[derivation]** Drawing `Y(0)` and `Y(1)` independently given covariates is a modelling choice
  about their joint law. It does not move an average effect, and would matter for any functional
  of the joint law.

## 7. Randomized PIT for a discrete or mixed forecast (Czado, Gneiting and Held 2009)

Added 2026-12-02 at the coordinator's request for X130 Part B. **[derivation]** marks this session's
own reasoning.

**Version read, and locators.** The read copy is the **September 5, 2007 manuscript** (University of
Washington technical report; the "Summary" begins "We discuss tools for the evaluation of
probabilistic forecasts"). The published *Biometrics* article could not be opened, so **its section,
equation and page numbers were not checked**. Cite the numbers below as the manuscript's, with page
numbers of the 29-page manuscript PDF, and do not assume the published equations carry the same
numbers.

| topic | manuscript location | page |
| --- | --- | --- |
| randomized PIT for counts, eqs (1), (2) | Section 2.1 | 4 |
| non-randomized PIT, eqs (3), (4); mean PIT, eq (5); histogram with `J` bins | Section 2.1 | 5 |
| coverage from the mean PIT; relation to the randomized form | Section 2.1, last paragraph | 5-6 |
| simulation: NB(5, 1/2) data against NB(5,0), NB(5,1/2), NB(5,1) forecasts, `J = 10`, Figure 1 | Section 2.4 | 7 |
| randomized PIT for any ordered discrete support, eq (B.1) | Appendix B | 23-24 |
| non-randomized PIT for ordered discrete support, eq (B.2) | Appendix B | 24 |

**Definitions** (Section 2.1, p. 4-5; the forecast `P` has CDF `(P_k)`). If `x ~ P` is a count and `v`
is standard uniform independent of `x`, the randomized PIT is

- `u = P_{x-1} + v (P_x - P_{x-1})` for `x ≥ 1` (eq (1)),
- `u = v P_0` for `x = 0` (eq (2)),

and the paper states that `u` "is standard uniform", citing Smith (1985, pp. 286-287),
Frühwirth-Schnatter (1996, p. 297) and Liesenfeld, Nolte and Pohlmeier (2006, pp. 819-820). For a
general countable ordered support `x_k` (`x_{k-1} < x_k`, any real values) Appendix B writes the same
thing as `u = P_{k-1} + v (P_k - P_{k-1})` when `x = x_k` (eq (B.1)).

The non-randomized form replaces `u` by its conditional CDF given the observed value (eqs (3), (4),
(B.2)): `F(u) = 0` for `u ≤ P_{x-1}`, `(u - P_{x-1}) / (P_x - P_{x-1})` for `P_{x-1} ≤ u ≤ P_x`, and `1`
for `u ≥ P_x` (for `x = 0`, `u / P_0` up to `P_0`). The mean over forecast cases is
`F̄(u) = (1/n) Σ_i F^{(i)}(u)` (eq (5)), each case with its own forecast `P^{(i)}` and observation
`x^{(i)}`. With `J` equally spaced bins the histogram height is `f_j = F̄(j/J) - F̄((j-1)/J)`. The
authors suggest `J = 10` or `J = 20`.

**The uniformity statements.**

- Under the ideal-forecast hypothesis `x^{(i)} ~ P^{(i)}` for every case `i`, "it is straightforward
  to verify that `F̄(u)` has expectation `u`" (p. 5). No proof is given.
- The plain PIT `P_x` is "no longer uniform" for a discrete forecast (p. 4), which is the reason for
  the randomization.
- The non-randomized coverage of a probability interval `[α, β]` is `F̄(β) - F̄(α)`, "the expected
  value of the empirical coverage computed on the basis of the randomized PIT, when the expectation
  is taken with respect to the randomization" (p. 6).
- Uniformity of the PIT histogram is "equivalent to all prediction intervals showing nominal
  coverage" (p. 5). For time series forecasts the paper adds that independence of the randomized PIT
  should be checked too (p. 4); no result is given.
- Formal tests of uniformity "require care in their interpretation" (p. 4, citing Hamill 2001 and
  Jolliffe 2007); the paper proposes none.

**What the paper does not give.**

- **No proof** of the uniformity of (1)-(2) or (B.1). It cites three earlier works, **none read here**.
- **No formula for a mixed forecast** (point mass plus a density). Appendix B is for a countable
  support only. It notes in passing that "Similar tools have been used" for precipitation forecasts
  that mix a point mass at zero with a density on the positive half-axis (Krzysztofowicz and Sigrest
  1999; Sloughter, Raftery, Gneiting and Fraley 2007), also not read.
- **No censoring**, no dependence structure beyond the time-series remark, and no treatment of a
  forecast estimated from the same data.

**Mixed forecast and the uniformity proof ([derivation]).** For a forecast `F` with any mix of atoms
and density, the same device is `u = F(x-) + v (F(x) - F(x-))`, with `F(x-)` the left limit. At a
point of continuity it reduces to the plain PIT `F(x)`, at an atom to eq (B.1) (and to eqs (1)-(2) for
counts). Uniformity: let `x ~ F`, `v ~ U(0,1)` independent, `u` as above, `0 < a < 1`, and
`q = inf{t : F(t) ≥ a}`. Then `u ≤ a` exactly when `x < q`, or `x = q` and
`F(q-) + v (F(q) - F(q-)) ≤ a`. If `F` has an atom at `q`, the probability is
`F(q-) + (F(q) - F(q-)) · (a - F(q-)) / (F(q) - F(q-)) = a`. If not, `F(q-) = F(q) = a` and
`P(x < q) = a`. With a different forecast `F^{(i)}` for each unit the argument holds conditionally on
the forecast and the covariates, so the randomized PIT is uniform conditional on `x_i`, and independent
across units whenever the pairs `(x_i, v_i)` are. The non-randomized `F̄(u)` is the average, over
units, of `P(u_i ≤ u | x_i)`, which is the paper's p. 6 statement. This is the standard
distributional-transform argument, not a result read in this source.

**Check run here** (`rows/X130/randomized_pit_check.py`, **[derivation]**). 400,000 units, each with
its own forecast, against the true forecast. Discrete: `x ~ Poisson(μ_i)` with `μ_i` gamma(2, 2). The
randomized PIT of (1)-(2) has decile masses 0.0989, 0.1000, 0.0996, 0.1004, 0.1004, 0.1004, 0.0999,
0.1005, 0.1001, 0.0999 (Kolmogorov-Smirnov p = 0.135). The plain PIT `P_x` has decile masses 0.041,
0.065, 0.078, 0.088, 0.097, 0.105, 0.114, 0.123, 0.134, 0.156. The non-randomized `F̄` at
`u = 0.10, 0.35, 0.70` has means 0.0993, 0.3492, 0.7000. Mixed: a point mass at 0 with probability
`π_i` drawn from `[0.1, 0.6]` plus an exponential density; the randomized PIT of the mixed form has
decile masses 0.0994, 0.1007, 0.1002, 0.0996, 0.0997, 0.1005, 0.0998, 0.0999, 0.1005, 0.0998
(Kolmogorov-Smirnov p = 0.826).

**Not obtained.** The published *Biometrics* article; Smith (1985), Frühwirth-Schnatter (1996),
Liesenfeld, Nolte and Pohlmeier (2006), Krzysztofowicz and Sigrest (1999) and Sloughter et al. (2007),
which the manuscript cites for the uniformity result and the mixed case. A source with a stated theorem
for the randomized (distributional-transform) PIT of a general forecast (Brockwell 2007, *Statistics
and Probability Letters*, is the usual one; **not read**) would replace the derivation above if the
plan needs a citable theorem.
