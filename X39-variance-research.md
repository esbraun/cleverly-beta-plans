# X39 variance research (local research session, 2026-10-15)

Source: the local research session on Eric's machine. The full file is
`cleverly-references\x39\variance-corrections.md`, and the PDFs are in `x39\variance\`. The coordinator
relayed this condensed version. Eric chose "Fix SE in X39" on 2026-10-15 at 18:40Z. The problem
diagnosis is in `X39-band-diagnosis.md`.

## Part 1

### Key fact: no bias term under a known mechanism

Rotnitzky, Robins and Babino, arXiv 1705.08582, Lemma 2, eq. (34), PDF pp. 34–35: with g known,
E_0 D̃(Q) = ψ_0 for every Q.

Both TMLE (weighted-intercept targeting) and SDR (lmtp `R/theta.R:5-6`) equal P_n D̃(η̂). So:

ψ̂ − ψ0 = (P_n−P_0)D̃(η_∞) + (P_n−P_0)[D̃(η̂)−D̃(η_∞)]

This holds exactly, with no bias term. HOTMLE, HOIF and drtmle corrections therefore have nothing to fix.

### The three causes

| cause | what it is | size |
| --- | --- | --- |
| (i) node-regression fitting | the second term above, of order Σ_k p_k/n_eff,k in relative variance | node 5 alone ≈ 4% of variance at p ≈ 10, n_eff ≈ 250 |
| (ii) skew | Edgeworth γ² term (see below) | loss 0.007–0.008 at n = 64k, ≈ 0.004 at 128k |
| (iii) band multiplier | Rademacher lumpiness, with ≈ 20–30 effective points | ≈ 0.005 |

- **Cause (i).** Only refitting (bootstrap, cross-fitting) or a linearized second-order term (a
  stacked or HC3 sandwich) sees it.
- **Cause (ii).** The two-sided Wald term is
  q2(z) = κ(z³−3z)/6 − γ²(z⁵+2z³−3z)/9 − (z³+3z)/2. At z = 1.96 this is
  0.275κ − 4.23γ² − 6.70. With γ = −48, n = 64k and κ from 2,300 to 6,000, the predicted loss is
  0.007–0.008. So skew explains about 0.8 points of the 3-point gap. Sources: Rothe, IZA DP 8758,
  Prop. 1 (printed p. 14); Hall (1992), cited through Rothe.
- **Cause (iii).** A Gaussian multiplier, given the data, is exactly max_j|Z_j| with Z ~ N(0, R̂).
  The fix is to compute the critical value with 10⁵–10⁶ draws in plan dimension, or by Genz
  integration, using the ⌈(1−α)(B+1)⌉ order statistic. Source: CCKK arXiv 1912.10529, eq. 4,
  PDF pp. 2–5.

### Ranked recommendation (known g, GLM Q, sparse followers)

1. **Exact N(0, R̂) critical value for the band.** This is a numerical fix, not inflation.
2. **Nonparametric bootstrap with full GLM refits** for all plans and K nodes. Use bootstrap-t
   plus percentile or BCa, and a joint sup-t of max_j|ψ*_bj − ψ̂_j|/SE*_bj.
   - It is the only option that addresses causes (i) and (ii) together.
   - Validity:
     - Shook-Sa arXiv 2404.16166 §2.3.3 (PDF p. 5): smooth stacked estimating equations.
     - Tran arXiv 1810.03030 §3.2 (PDF p. 7): the bootstrap is valid with parametric nuisances.
     - Coyle thesis pp. 11–13: Hall's second-order accuracy. Hall was not read, so the fit to the
       smooth-function model is inferred.
   - Risks: each resample has about Poisson(250) followers, so SE*_b is noisy and bootstrap-t may
     over-cover. There is no sparse-longitudinal evidence. It costs B × full fits. Pilot it first.
   - BCa acceleration: â = ΣD³/(6(ΣD²)^{3/2}) (Coyle pp. 11–13). Joint plus BCa did best in
     Coyle's point-treatment simulations.
3. **Cross-fitted SDR/AIPW with fold-honest variance**, σ̂² = Σ_v (n_v/n) var_v D̃(η̂^{−v}).
   - Under known g it is exactly unbiased conditionally. This removes the own-observation bias in
     cause (i). The derivation is not cited.
   - It is cheap and works for the band.
   - It does not fix cause (ii), and it changes the estimator: the true variance rises by about
     p/n_eff.
   - Avoid a pooled ε (CV-TMLE, Levy arXiv 1811.04573).
4. **Stacked M-estimation sandwich** (Stefanski-Boos, Mimeo 2528, eq. 10, p. 6), or its HC3
   delete-one variant.
   - Under known g, G = ∂_β P_0 D̃ = 0, so it is asymptotically identical to the IC SE whether or
     not the GLM is misspecified. The exact condition is known g, or a fluctuation that spans
     I/g_{0:k}.
   - Any gain comes from the empirical Ĝ, an O(n^{-1/2}) term of the same form as cause (i). This
     is a heuristic plug-in.
   - It is consistent and safe to ship, but it must not be claimed as a correction.
5. **Diagnostics to report:**
   - the lower and upper miss rates separately (the one-sided skew term is about ±1.6 points per
     tail);
   - the IF γ̂ and κ̂;
   - the Kish effective count (ΣD²)²/ΣD⁴;
   - the observed loss against the Edgeworth prediction 0.0584·q2/n.

## Part 2

### Not recommended

| option | why not | locator |
| --- | --- | --- |
| Tran et al. robust variance | It is conservative: coverage up to 1.00 in sims with K+1 = 3 and n = 500. In ltmle it supports binary Y only. Its in-sample squared-residual GLMs are blind to cause (i). | arXiv 1810.03030 eq. 7–8, PDF p. 5; §5.3.2, PDF pp. 13–14; ltmle `R/ltmle.R:883` (disabled at 632–639), 886–895 |
| targeting-only bootstraps | The initial Q stays fixed, so they omit cause (i). | Tran §4; tmle 2.1.1 B>1, `R/tmle.R:1696-1697, 1957-2090` |
| Coyle targeted bootstrap | No sequential version exists; it covers point treatment only. | Coyle thesis |
| t or df corrections | t with n_eff−1 df adds about +0.001. Rothe's IS,2 and IS,3 need a symmetric scale mixture, which γ = −48 violates. A kurtosis Satterthwaite df of 2n/(κ+2) (df ≈ 40, t ≈ 2.02) matches the gap numerically but is ad hoc. | Rothe Assumption 5, printed p. 18 |
| Johnson or Hall skew shifts | The centre shift is about 0.03 SE. They fix only the one-sided term. γ̂ is unreliable with about 25 effective points. | |
| Mammen third-moment multipliers | Blind to cause (i). The gain for two-sided max-\|t\| is unproven. CCKK's supplement shows a gain only for one-sided maxima under Gamma data. | Deng-Zhang arXiv 1705.09528 eq. 15–16; CCKK eq. 12–13, supplement PDF pp. 59–60 |
| Ma-Wang subsampling | m = n/log n leaves about 23 followers. Their Gaussian regime does hold, because g is bounded below. | arXiv 1810.11397 Algorithm 2 |
| truncation | It changes the estimand. | Petersen 2012, PMC4107929 §3.2.1 |
| HOTMLE, HOIF, C-TMLE | Under known g there is no remainder to correct. | |

### Packages

- **ltmle 1.3-0.** `variance.method` takes "tmle" (the default), "iptw" or "ic".
  - The first two report max(robust, IC): `R/ltmle.R:1343-1347`, and for the MSM `pmax` at
    1432–1437.
  - The documentation is at lines 208–219 and `ltmle.Rd:130`. It warns that "ic" may be
    anti-conservative under positivity issues.
  - t with n−1 df is used only when n < 100 (lines 1608–1615).
- **lmtp 1.5.4 and ife 0.2.5.** These report the IC SE only, with a normal critical value and no
  bootstrap. The default is folds = 10 (`R/estimators.R:100`).
  - The default `.trim = 0.999` caps the largest follower weights, which changes the estimand. Use
    `.trim = 1` for comparisons.
  - Locators: `R/lmtp_control.R:6-9, 26-27`; `R/utils.R:41-42`; ife `R/std_error.R:1-14`.
- **drtmle 1.1.2.** `se_cv` covers point treatment only.

### Caveat

No source found tests a corrected interval for a K ≥ 3 sequential estimator whose cumulative
follower probability is below 1%. The fix needs its own pilot evidence, and the docs must label
it as such.
