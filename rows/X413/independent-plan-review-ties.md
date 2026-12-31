# X413 §9, question 2 — Independent theory review

## Verdicts

| Use | Recommendation | Confidence |
|---|---|---|
| `tied_edge` | **No ordinary Wald interval at an unresolved population edge.** Retain `experimental` if the interval continues to be displayed. | High |
| `atoms` | **Remove `experimental` for this reason**, subject to the usual moment, nuisance-estimation and independent-evaluation assumptions stated below. | High for iid evaluation with a fixed or independently trained score |

I would amend the proposal in `rows/X413/plan.md:274` and the two entries in `rows/X413/mapping.md:58–59`.

The distinction is that a fixed-fraction targeting curve can have a kink at a population tie boundary. Its ordinary interval can actually undercover. The area statistics average over ranks, and their tie-averaged estimators admit an asymptotically linear expansion even for a mixture of continuous and discrete score distributions.

There is a further problem with `tied_edge`. The sample flag is a poor detector of the population condition responsible for the failure.

## 1. What the library estimates

I reviewed `cleverly-tmle` at `83bee4ba4e26bfa47c076001bf083963fe3badc5`. Below, `T` denotes `src/cleverly/targeting_curves.py` in that checkout.

Let \(S=s(W)\) be the priority score, with larger values ranked first. Write

\[
\tau(W)=E[Y^t-Y^r\mid W],\qquad \Delta=E[\tau(W)].
\]

Introduce an independent \(V\sim U(0,1)\), and define

\[
U=P(S'>S\mid S)+V P(S'=S\mid S).
\]

Here \(S'\) is an independent copy. Then \(U\) is uniform, including when \(S\) has atoms. The estimand averages over this independent tie-break.

### `tied_edge` — points of the curve

For a declared share \(0<q<1\),

\[
G(q)=E[\tau\,1\{U\le q\}],\qquad
T(q)=\operatorname{TOC}(q)=G(q)/q-\Delta.
\]

The group effect between two ranks \(a<b\) is

\[
\frac{G(b)-G(a)}{b-a}.
\]

These definitions appear at `T:3–16`.

If a tied block occupies empirical mass positions \((a,b]\) out of total mass \(N\), each row in it receives membership

\[
m_q=\left[\frac{qN-a}{b-a}\right]_0^1.
\]

The gain uses weight \(m_q\), the TOC uses \(m_q/q-1\), and group effects use differences of membership weights divided by the group width. See `T:300–311,348–371,412–426`.

The code distinguishes an interior split of a tied block from an edge. The latter includes a cut partway through an adjacent singleton, skipping zero-mass blocks (`T:1573–1636`). The reason propagates to points, groups and comparisons (`T:1850–1903,1924–1967,1988–2034`).

### `atoms` — areas

The two estimands are

\[
\begin{aligned}
A&=\operatorname{AUTOC}=\int_0^1T(q)\,dq
   =E[\tau(-\log U-1)],\\
Q&=\operatorname{Qini}=\int_0^1qT(q)\,dq
   =E[\tau(1/2-U)].
\end{aligned}
\]

The equalities follow by interchanging integrals.

For unweighted observations, the code's weights at rank \(k\), counting from the top, are

\[
c_{A,n}(k)=H_n-H_{k-1}-1,\qquad
c_{Q,n}(k)=\frac{n+1-2k}{2n}.
\]

A tied block receives the arithmetic mean of these weights over its ranks. The implementation also extends harmonic numbers to real observation masses (`T:263–297,369–370`).

The `atoms` diagnostic fires when the largest block contains at least 1% of rows and there are more than \(n/10\) distinct values. It is applied to AUTOC and Qini and their corresponding comparisons (`T:135–137,1639–1642,1969–1978,2035–2053`).

Those numerical thresholds have no special role in the limit theory.

### Common estimator and inference

The reported point estimate is a substitution TMLE,

\[
\hat\theta=\frac1N\sum_i w_i c_i
  \{\hat Q_t^*(W_i)-\hat Q_r^*(W_i)\}.
\]

One pooled logistic fluctuation targets the span of the rank-weight columns and the constant. Consequently, up to the targeting and span tolerances, it also equals the weighted average of

\[
\Gamma_i^*=\hat Q_t^*-\hat Q_r^*
+\frac{R_i1\{A_i=t\}}{\hat g_t\hat\pi_t}(Y_i-\hat Q_t^*)
-\frac{R_i1\{A_i=r\}}{\hat g_r\hat\pi_r}(Y_i-\hat Q_r^*).
\]

Here \(R\) indicates outcome observation and \(\pi\) is its conditional probability.

See `T:1243–1284,1432–1454,1499–1504` and `src/cleverly/_pooled_targeting.py:245–307`.

The interval is

\[
\hat\theta\ \pm\ z_{1-\alpha/2}\,
  \operatorname{SD}_b(\hat\theta_b).
\]

Each draw samples \(\lfloor n/2\rfloor\) units without replacement, keeps \(\Gamma^*\) fixed, and recomputes the ranks, cuts, blocks and weights. There are 2,000 draws by default and no additional scaling. Comparisons use paired draws.

The TOC band uses the appropriate order statistic of

\[
\max_{q<1}\frac{|\hat T_b(q)-\hat T(q)|}{\widehat{\rm SE}(q)}
\]

over the declared grid.

Relevant implementation locations are `T:625–645,663–706,800–875,1287–1290,1352–1361,1472,1688–1706,1855–1890` and `src/cleverly/inference/bootstrap.py:665–705`.

Subject to the separate guards, both diagnostics currently leave the interval visible.

## 2. Assumptions common to the arguments

I first establish results for iid, equally weighted evaluation observations and an oracle pseudo-outcome \(\Gamma\) with

\[
E[\Gamma\mid W]=\tau(W).
\]

Sufficient conditions are as follows.

- The usual causal identification conditions hold for the arm contrast, with positivity and, where applicable, identification of missing outcomes.
- The score is fixed or fitted independently of evaluation. For the latter, condition on training.
- For the bounds below, \(E[\Gamma^2\mid U]\le C\) almost everywhere. Bounded outcomes and bounded inverse probabilities suffice. This is a sufficient condition, stronger than some possible alternatives.
- The grid is fixed and finite. Fractions and group widths used as denominators are bounded away from zero.
- The limiting variance for a reported interval is positive.
- The estimated-score and targeting remainders discussed in §5 are negligible. Numerical solution error is \(o_p(n^{-1/2})\) on the reported scale.
- For nominal asymptotic bootstrap coverage, the number of draws tends to infinity. The default finite number introduces Monte Carlo error.

These assumptions isolate the tie issue. In particular, no continuity of the distribution of \(S\) is assumed for the area argument.

## 3. `tied_edge` — a genuine failure of ordinary inference

### 3.1 A fixed numerical threshold is regular

First suppose the rule is predetermined as

\[
h(W)=1\{S>c\}+\rho\,1\{S=c\}
\]

for fixed \(c,\rho\). Its gain estimator is \(P_n h\Gamma\), with influence function \(h\Gamma-P h\Gamma\).

If the target is the mean among selected people, the estimator is a ratio. With \(p=Ph>0\) and \(\mu_h=P(h\Gamma)/p\),

\[
\hat\mu_h-\mu_h
=(P_n-P)\frac{h(\Gamma-\mu_h)}p+O_p(n^{-1}).
\]

An atom at \(c\) causes no problem. Membership has been specified in advance.

The library ships a different calculation. It fixes the desired share \(q\) and estimates the threshold from the evaluation sample. Its fixed-cut option is a control used in testing (`T:663–706`).

### 3.2 A share strictly inside a persistent atom is regular

Suppose

\[
a=P(S>c)<q<a+p,\qquad p=P(S=c)>0.
\]

Let \(B=1\{S>c\}\), \(C=1\{S=c\}\), \(\rho=(q-a)/p\), and \(\mu_c=E[\Gamma\mid S=c]\).

With probability tending to one the cut stays in this block. The gain is exactly

\[
\hat G=P_n(B\Gamma)
 +(q-P_nB)\frac{P_n(C\Gamma)}{P_nC}.
\]

The ordinary ratio expansion gives

\[
\hat G-G=(P_n-P)
 \left[(B+\rho C)(\Gamma-\mu_c)\right]+O_p(n^{-1}).
\]

Center the expression inside brackets for its influence function. The TOC influence function is the gain influence function divided by \(q\), less \(\Gamma-\Delta\).

This proves the interior case directly. It requires a positive population margin to both edges for the stated fixed-law remainder.

### 3.3 At a population edge there are generally two derivatives

Let \(D\) denote membership in the population top group ending exactly at the boundary, so \(PD=q\).

Set

\[
\delta_n=P_nD-q,\qquad
\mu_-=\lim_{u\uparrow q}E[\Gamma\mid U=u],\quad
\mu_+=\lim_{u\downarrow q}E[\Gamma\mid U=u].
\]

A one-sided limit adjoining an atom is its block mean.

When \(\delta_n>0\), the empirical rule removes mass \(\delta_n\) from the selected side. When \(\delta_n<0\), it adds mass \(-\delta_n\) from the other side. Consequently,

\[
\boxed{
\hat G-G
=(P_n-P)(D\Gamma)
-\mu_- (\delta_n)_+
+\mu_+(-\delta_n)_+
+o_p(n^{-1/2}).
}
\]

For two adjacent positive-mass blocks this follows immediately by substituting their sample means. The error from replacing either sample mean by its population mean is \(O_p(n^{-1})\).

For a continuous neighboring side, assume the one-sided conditional mean is Hölder of order \(\beta>0\) in rank and the conditional second moments are bounded. The changed rank interval has length \(O_p(n^{-1/2})\). Its conditional-mean approximation contributes \(O_p(n^{-(1+\beta)/2})\). The centered local empirical sum contributes \(O_p(n^{-3/4})\) by the local empirical-process bound for nested intervals, or \(O_p(n^{-3/4}\log^{1/4}n)\) using a high-probability localization. Fractional final-row rounding is negligible for bounded outcomes. Mere one-sided continuity suffices for the little-oh conclusion.

If \(\mu_-=\mu_+=\mu\), the expansion reduces to

\[
(P_n-P)\{D(\Gamma-\mu)\}+o_p(n^{-1/2}).
\]

That is an important exception to the code's unconditional statement about non-normality at `T:200–202`.

Otherwise the limiting variable is generally a piecewise-linear transformation of jointly normal variables. The two slopes differ, and a single ordinary influence function does not exist.

The same argument applies to gain, TOC and group effects through their linear relationships. A particular contrast can cancel a kink, but this requires a separate argument.

### 3.4 Why recomputing the cut in each half-sample does not fix it

Write \(Z=\sqrt n\,\delta_n\). The corresponding conditional half-sample perturbation is asymptotically an independent Gaussian \(Z'\) on the same scale.

For a nonlinear directional derivative \(f\), the sampling limit contains \(f(Z)\). The centered resampling limit contains

\[
f(Z+Z')-f(Z).
\]

Its conditional distribution depends on the realized \(Z\). Neither the draw SD nor the resulting ordinary Gaussian critical value is generally valid.

There is a second problem. For a genuine population edge between two positive-mass groups, the probability of observing an exact sample edge is only \(O(n^{-1/2})\) on the appropriate lattice. Almost every sample puts the cut *inside* one of the two blocks.

Thus changing only the rows currently marked `tied_edge` cannot protect the user from this failure.

### 3.5 Shrinking ties

Let the atom mass be \(p_n\), with distances \(d_{-,n}\) and \(d_{+,n}\) from \(q\) to its population boundaries.

- If both distances times \(\sqrt n\) diverge, the cut remains interior with probability tending to one. The ratio remainder from estimating its block mean is \(O_p(1/(n\sqrt{p_n}))\) under uniform moment bounds. This is negligible under the stated margins.
- If a distance is \(O(n^{-1/2})\), switching sides has nonvanishing probability. A local, generally nonlinear limit results when the neighboring means differ.
- If a disappearing block has mass \(o(n^{-1/2})\), its entire bounded contribution is negligible on the root-\(n\) scale. Regular inference still requires regularity of the surrounding rank regression. A discontinuity of that regression can itself produce a kink.
- A fixed positive-mass atom with a matching adjacent mean admits the linear expansion above even at its edge.

A sample tie count by itself cannot establish these conditions.

## 4. Counterexample and seeded simulation

Take independent \(S\sim\operatorname{Bernoulli}(1/2)\), \(V_0\sim U(0,1)\), and randomized treatment \(A\sim\operatorname{Bernoulli}(1/2)\). Define

\[
Y^0=0.1+0.1V_0,\qquad
Y^1=Y^0+0.2+0.4S.
\]

Use the external score \(S\), the true outcome regressions and known treatment probability.

Outcomes vary within both treatment arms and both score groups, so the constant-outcome guards do not explain the failure. The oracle pseudo-outcome equals \(0.2+0.4S\).

At \(q=1/2\), letting \(\hat p\) denote the sample proportion with \(S=1\),

\[
T(1/2)=0.2,\qquad
\hat T(1/2)=0.4(1/2-|\hat p-1/2|).
\]

This is exactly the fractional-membership estimator.

Consequently,

\[
\sqrt n(\hat T-T)\Rightarrow-0.2|Z|,
\qquad Z\sim N(0,1).
\]

Its conditional bootstrap SD on the same scale converges to \(0.2\operatorname{SD}(|Z+Z'|\mid Z)\).

For a nominal 95% interval the limiting coverage is therefore

\[
P\left\{|Z|\le1.959964\operatorname{SD}(|Z+Z'|\mid Z)\right\}
\simeq 0.93848.
\]

For example, this number follows from the folded-normal mean

\[
m(z)=2\phi(z)+z\{2\Phi(z)-1\},
\]

variance \(1+z^2-m(z)^2\), and the positive crossing at approximately \(1.869706\).

### NumPy simulation

This simulates the exact sufficient statistics. Conditional on the full-sample count, a half-sample count has a hypergeometric distribution. Drawing it directly is equivalent to drawing the library's uniform half-sample masks for this law.

I also simulated the band on the allowed grid \((0.5,1)\), with no groups. Its only non-anchor point is \(0.5\). The rank of its critical value is \(\lceil0.95(2000+1)\rceil=1901\).

```python
import numpy as np

rng = np.random.default_rng(413)
n, B, R = 10000, 2000, 40000
k = rng.binomial(n, .5, R)

def toc(p):
    return .4 * (.5 - abs(p - .5))

se = np.empty(R)
band = np.empty(R, bool)

for i in range(0, R, 200):
    h = k[i:i+200, None]
    j = rng.hypergeometric(h, n-h, n//2, size=(len(h), B))
    d = abs(2*j-n//2)
    e = abs(h-n//2)
    band[i:i+len(h)] = (abs(d-e) < e).sum(axis=1) < 1901
    se[i:i+len(h)] = toc(j/(n//2)).std(axis=1, ddof=1)

hit = abs(toc(k/n) - .2) <= 1.959963984540054 * se
edge = k == n//2

print(hit.mean(), edge.sum(), hit[edge].mean(),
      hit[~edge].mean(), band.mean())
```

Output, NumPy 2.3.5:

```text
0.9355 311 1.0 0.9349945828819068 0.907825
```

| Measurement | Result |
|---|---:|
| Nominal 95% Wald coverage | 93.55% |
| Exact sample-edge occurrences | 311 / 40,000 |
| Coverage when the exact edge flag fires | 100% |
| Coverage without the exact edge flag | 93.50% |
| Nominal 95% single-point band coverage | 90.78% |

The Wald coverage simulation standard error is approximately 0.12 percentage points.

This example makes the diagnostic issue especially clear. The population cut is always at an edge. The sample edge flag fires in fewer than 1% of repetitions, precisely when the point estimate equals the truth.

## 5. `atoms` — the area argument closes

The documentation at `docs/technical-reference/natural-extension-verdicts.md:78` identifies the missing step as controlling the tie averaging for AUTOC's unbounded rank weight.

That step can be established by randomizing the ranks and projecting the resulting expansion back onto the observed data.

### 5.1 Exact finite-sample tie averaging

Temporarily attach independent uniforms \(V_i\) to all observations, and use their randomized ranks \(K_i\). Conditional on the observed rows, each permutation within a tied block is equally probable.

For either of the two area estimators,

\[
\hat\theta_{\rm block}
=E_V\left[
 \frac1n\sum_i\Gamma_i c_n(K_i)
 \,\middle|\,O_1,\ldots,O_n
\right].
\]

This equality is exact for unit masses. It is also why simply breaking ties once and calculating a variance for that realized random ordering would give a different procedure.

It remains to establish an expansion whose remainder is small in a norm preserved by conditional expectation.

### 5.2 Expansion for randomized ranks

Put

\[
w_A(u)=-\log u-1,\qquad w_Q(u)=1/2-u,
\]

and define \(\mu(u)=E[\Gamma\mid U=u]\). Write \(\theta=E[\Gamma w(U)]\).

An influence function on the augmented observations is

\[
\boxed{
\psi_w(O,V)=
\Gamma w(U)-\theta+
\int_0^1 \mu(v)w'(v)
  \{1(U\le v)-v\}\,dv.
}
\]

Both terms have finite second moments under the stated conditional moment bound. In the AUTOC case the integral is bounded in absolute value by a constant times \(1+|\log U|\), whose square is integrable.

To verify the expansion, let \(F_n\) be the empirical distribution of the randomized uniform ranks \(U_i\). Then \(K_i/n=F_n(U_i)\).

For Qini the rank weight differs from \(w_Q(K_i/n)\) by exactly \(1/(2n)\). The Taylor expansion of \(w_Q\) is exact. Its first-order rank correction is the V-statistic with kernel

\[
h_{ij}=\Gamma_i w'(U_i)
 \{1(U_j\le U_i)-U_i\}.
\]

The projection on observation \(i\) vanishes, since the indicator has conditional mean \(U_i\). The projection on observation \(j\) is the integral in \(\psi_w\). The diagonal and degenerate terms are \(O_{L^2}(n^{-1})\) under the moment bound.

This proves the Qini expansion even for a score distribution with arbitrary atoms.

### 5.3 Controlling the logarithmic weight

AUTOC needs a little more care near rank zero.

First, the harmonic approximation satisfies

\[
|H_n-H_{k-1}-1-w_A(k/n)|\le C/k.
\]

Summing over ranks produces \(O_{L^2}(\log n/n)\) error, by the uniform conditional second-moment bound and the triangle inequality.

Next, write \(x=F_n(u)\). On \(u\ge1/n\), the absolute Taylor remainder for the logarithmic part is

\[
r(x,u)=x/u-1-\log(x/u).
\]

Conditional on \(U_i=u\),

\[
nx=1+\operatorname{Binomial}(n-1,u).
\]

On \(x/u\ge1/2\), Taylor's inequality bounds the remainder by \(C(x/u-1)^2\). On the lower tail, the binomial exponential bound controls the logarithm, since \(x\ge1/n\).

The binomial fourth-moment bound therefore gives

\[
\|r(x,u)\mid U_i=u\|_2\le C/(nu),
\qquad u\ge1/n.
\]

The same bound, with another constant, holds after conditioning on one additional rank. For \(u<1/n\), omit the linear approximation and bound the log difference directly by a conditional \(L^2\) envelope \(C(1+|\log(nu)|)\).

Integrating these envelopes gives

\[
\int_{1/n}^1\frac C{nu}\,du=O(\log n/n),
\quad
\int_0^{1/n}C(1+|\log(nu)|)\,du=O(1/n).
\]

For completeness, in the squared empirical average the two-observation conditional bounds control the off-diagonal terms by the square of these integrals. The diagonal terms are bounded by

\[
\frac Cn\left[
 \int_0^{1/n}(1+|\log(nu)|)^2du
 +\int_{1/n}^1(nu)^{-2}du
\right]=O(n^{-2}).
\]

Thus the Taylor remainder is \(O_{L^2}(\log n/n)\).

For the linear term, use the same kernel as for Qini, truncated to \(U_i\ge 1/n\). Its second moment is bounded by

\[
C\int_{1/n}^1 \frac{v(1-v)}{v^2}\,dv
=O(\log n).
\]

The degenerate V-statistic term is consequently \(O_{L^2}(\sqrt{\log n}/n)\). The diagonal is \(O_{L^2}(\log n/n)\), using the first and second truncated inverse-rank moments. Removing the truncation from the projected influence function costs \(O_{L^2}(n^{-1})\) in its empirical average.

Combining the terms gives

\[
\hat\theta_{\rm randomized}-\theta
=\frac1n\sum_i\psi_w(O_i,V_i)+R_n,
\qquad
\|R_n\|_2=
\begin{cases}
O(n^{-1})&\text{Qini},\\
O(\log n/n)&\text{AUTOC}.
\end{cases}
\]

Both remainders are \(o(n^{-1/2})\).

### 5.4 Return to the estimator actually shipped

Take the conditional expectation over all tie-break uniforms.

\[
\hat\theta_{\rm block}-\theta
=\frac1n\sum_i\bar\psi_w(O_i)+\bar R_n,
\qquad
\bar\psi_w(O)=E[\psi_w(O,V)\mid O].
\]

By conditional Jensen,

\[
\|\bar R_n\|_2\le\|R_n\|_2.
\]

This is the missing uniform-integrability step. It also identifies the correct influence function for the block-averaged estimator.

A persistent tie integrates the influence function over the rank interval occupied by the atom. A shrinking tie integrates it over a shrinking interval. The randomized rank remains uniform in both cases. The bounds do not depend on the number of atoms, their masses or the existence of a continuous component, provided the conditional moment bound is uniform.

No continuity of \(\mu\) across atom boundaries is needed here. This is precisely where the area argument differs from the fixed-share argument.

### 5.5 Half-sample inference

Let \(m=\lfloor n/2\rfloor\), and \(I\) be a uniform subset of that size. The expansion just proved yields

\[
\hat\theta_I-\hat\theta_n
=(P_I-P_n)\bar\psi_w+o_{P_*}(n^{-1/2})
\]

in probability, with the corresponding conditional second-moment negligibility from the \(L^2\) remainder bound.

For simple random sampling without replacement,

\[
\operatorname{Var}_*((P_I-P_n)\bar\psi_w)
=\left(\frac1m-\frac1n\right)s_n^2
\sim \frac{\operatorname{Var}(\bar\psi_w)}n.
\]

The finite-population CLT applies under the usual no-dominating-observation condition, satisfied here under iid sampling and finite second moments.

That establishes the unscaled half-sample SD used by the library. Joint expansions give the paired-area contrasts immediately.

**Conclusion for `atoms`:** The theoretical gap attributed specifically to random tie averaging is closed under the stated assumptions. Finite-sample evidence for a particular mixture distribution would still be useful, but absence of that study does not meet the owner's definition of `experimental`.

## 6. Estimated scores and estimated nuisances

Two distinct estimation problems must be separated.

### Estimated priority score

The external and split routes are documented at `T:994–996`, `src/cleverly/study.py:7851–7861` and `src/cleverly/_curve_assessment.py:1021–1028`.

If the score is trained on independent observations, condition on that training set. The evaluation estimand is the performance of the realized fitted score. The arguments above apply conditionally, without requiring convergence to a unique limiting priority score.

For the area argument, it is enough that the moment conditions hold uniformly and the relevant conditional variances remain nondegenerate. For fixed-share points, the boundary and margin conditions must also hold along the sequence of fitted scores.

If the desired estimand instead refers to a population limiting score \(s_0\), there is an additional term

\[
\theta(\hat s)-\theta(s_0).
\]

The code's draws do not estimate its distribution. It must be negligible at root-\(n\) scale, or separately included in inference.

In particular, even uniform convergence of \(\hat s\) can be insufficient. Suppose \(s_0\) is constant and \(\hat s=\epsilon_n X\) with \(\epsilon_n\downarrow0\), where \(X\) predicts treatment effect. The limiting score breaks all ties randomly, but every fitted score ranks by \(X\). The area discrepancy can remain order one.

The same caution applies to scores learned using the evaluation outcomes themselves. The independent-score proof does not cover that case.

### Estimated AIPW scores and pooled targeting

For an oracle \(\Gamma\), the additional remainder to control is

\[
P_n c_n(\Gamma^*-\Gamma).
\]

Sufficient conditions include cross-fitting of the initial nuisances, consistency in the relevant weighted norms, overlap, and the usual second-order product-rate condition.

For example, with complete outcomes an arm's conditional AIPW bias has the form

\[
\frac{\hat g_a-g_a}{\hat g_a}(\hat Q_a-Q_a).
\]

For bounded point weights, the ordinary \(L^2\) product rate \(o_p(n^{-1/2})\) suffices with positivity. For AUTOC a convenient stronger sufficient condition is

\[
\log n\,
\|\hat g-g\|_2\|\hat Q-Q\|_2
=o_p(n^{-1/2}),
\]

together with sufficient weighted mean-square consistency for the centered term. Alternatively impose the product rate directly in rank-weighted norms. Missingness requires the analogous combined treatment and observation mechanism conditions.

The pooled update also requires a regular, stable finite-dimensional fluctuation, adequate span representation and negligible estimating-equation error. Under a root-\(n\) update and conditional orthogonality of the limiting score derivative, its contribution beyond the limiting pseudo-outcome is \(O_p(n^{-1/2})o_p(1)\). The same negligible-remainder condition is needed for the frozen-score half-sample draws.

With a known correct mechanism and a misspecified outcome regression, use the limiting targeted pseudo-outcome in this argument. With an inconsistent outcome regression and an estimated mechanism, the extra mechanism contribution need not vanish. The documentation itself distinguishes these cases at `docs/technical-reference/conditional-effects.md:614–622`.

These are assumptions about the underlying inference procedure. They are separate from the presence of score atoms.

## 7. Sources and recommendation to the plan owner

The pertinent source is Yadlowsky, Fleming, Shah, Brunskill and Wager, *Evaluating treatment prioritization rules via rank-weighted average treatment effects*, arXiv:2111.07966v2.

The library's bibliography at `docs/references.md:3067–3075` identifies the following locators:

- Definition 2, equation (2.2), Examples 2 and 3 for the estimands.
- Equations (2.8) and (2.9) for estimation.
- Theorem 3, Corollary 7 and Proposition 8 for area asymptotics.
- Lemma 4 and Corollary 5 for half-sample inference.
- Appendix A.2 for random tie-breaking.

I would distinguish the source's tie-breaking statement from the conditional-projection argument supplied above. The latter supplies the needed remainder control for the actual block-averaged estimator.

Other relevant established results are the ordinary empirical-process substitution argument in van der Vaart, *Asymptotic Statistics* (1998), Lemma 19.24, and the directional-differentiability and bootstrap analysis of Fang and Santos, *Inference on Directionally Differentiable Functions* (2019), especially their Theorem 3.1. The edge failure here also follows directly from the displayed counterexample.

### Proposed disposition

| Plan entry | Change |
|---|---|
| `tied_edge` | Retain the theoretical concern. Withhold ordinary inference when a nonregular edge cannot be excluded, or mark displayed intervals `experimental`. Explain that sample adjacency alone cannot identify the population edge. |
| Interior `tied_cut` | Explain fractional membership and the population-interior assumption. Avoid implying that an observed interior split establishes that assumption. |
| `atoms` | Remove the tie-specific `experimental` entry for AUTOC and Qini. Document the independent-score, moment and nuisance conditions and the conditional-projection proof. |
| Derived quantities | Propagate unresolved pointwise edge concerns to affected groups, comparisons and bands. Do not propagate them automatically to the areas. |

## What I could not check

- The network restriction prevented opening the original articles and books. The Yadlowsky result numbers above are the repository's arXiv-version locators. I could not independently check the paper's exact assumptions, Appendix A.2 wording or journal numbering.
- I established the area expansion for iid, unit-weight evaluation. I did not complete a corresponding proof for real-valued observation masses, dependent observations within sampled clusters, estimated sampling weights or informative missingness outside the stated nuisance conditions.
- The counterexample runs the exact oracle rank and half-sample calculation using sufficient statistics. I did not run the complete library fitting pipeline or establish its numerical tolerances uniformly over nuisance learners.
- I did not establish a uniformly valid replacement interval for population edges. The counterexample establishes the inadequacy of the current general claim.
- I verified the requested sparse checkouts, reviewed the plans on `main` at `58df3385` and the challenge at `fd744ffd`, and did not check out `tests/canonical` or push anything.
