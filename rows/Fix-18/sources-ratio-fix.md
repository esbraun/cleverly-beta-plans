# Fix-18 sources: log-density sieve theory and the second-order curve

Local research session on Eric's machine, 2026-11-29, for section 0 of `ratio-fix-plan.md`
(rev 1, plans PR #1048). **[derivation]** marks this session's own reasoning.

## Results

1. **Part C, as specified, has no covering theorem** (section 1.3). The published rates are for an
   unpenalized spline maximum-likelihood fit whose knot counts grow with `n` in the response and in
   each conditioning variable. The plan fixes both.
2. **Part B's estimator is the one-step estimator of E[r²S]** (section 2.2, [derivation]). Its
   `Ŝ ≡ 1` case is a published score. The weighted form with an estimated `S` was not found in the
   sources read.

## 0. What was read

| source | read | not read |
| --- | --- | --- |
| Stone (1991), *Ann. Statist.* 19(4):1832-1854, doi:10.1214/aos/1176348373 (published scan) | Section 1, pp. 1832-1837, which states the results | proofs, Sections 2-4 |
| Stone (1994), *Ann. Statist.* 22(1):118-171, doi:10.1214/aos/1176325361 (published scan) | pp. 118 and 121-130: the setup and Section 2, which states the theorems | proofs, Sections 3-5; discussion; pp. 119-120 |
| Stone, Hansen, Kooperberg and Truong (1997), *Ann. Statist.* 25(4):1371-1470, doi:10.1214/aos/1031594728 | Section 2, part of Section 1, and the rate passage of Section 9.1 | the adaptive methods and discussion |
| Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis, arXiv:2112.13398**v6** (21 Sep 2026; forthcoming, *REStat*) | the setup, Section 4 (pp. 22-26), the example scores | the rest |
| Rotnitzky, Smucler and Robins, arXiv:1904.03725**v2** | Sections 1-3 (pp. 1-5) | proofs; the Biometrika version |
| Tran, Petersen, Schwab and van der Laan, arXiv:1810.03030**v1** | Sections 3-4 | the journal version |
| Chernozhukov, Newey and Singh, arXiv:1809.05224v5 | as in `rows/R1/sources-econometrica.md` | |
| Robins, Li, Tchetgen Tchetgen and van der Vaart (2008), *IMS Collections* 2:335-421, doi:10.1214/193940307000000527 (arXiv:0805.3040v1, IMS typesetting) | parts of the introduction (pp. 335-338), the class, Theorem 3.2, Lemma 3.3, Examples 1a-2b (pp. 348-352) | the higher-order estimators and proofs |

Not read: Stone (1990), univariate logspline asymptotics (the download failed); Kooperberg and
Stone's logspline papers; Hansen's 1994 thesis; Stone (1991b), Berkeley Technical Report 320,
which holds the conditional-density proofs of Stone (1994).

## 1. A conditional log-density sieve

### 1.1 Stone (1994): several covariates, ANOVA structure. This is the one to cite

- **Setup** (pp. 123-128). `X ∈ [0,1]^M`, `Y ∈ [0,1]^N`, `φ = log f(y|x) = h − c(x;h)` with
  `h = Σ_{s∈S} h_s`. `S` holds the terms of a hierarchical collection that involve at least one
  coordinate of `y`. `φ*` maximises the expected conditional log-likelihood over that class, and
  `d = max #(s)`. `G` is built from tensor products of degree-`m` splines on `K` equal
  subintervals, `J` being the one-dimensional dimension. The estimate maximises
  `Σ_i [g(Y_i|X_i) − c(X_i;g)]` over `G`, unpenalized, from an i.i.d. sample.
- **Condition 1:** the joint density of `(X, Y)` is bounded away from zero and infinity on the
  cube.
- **Condition 2:** the components of `φ*` are `p`-smooth. In the conditional-density context
  `p > d/2`.
- **Condition 3:** `J^{2d} = o(n^{1−δ})` for some `δ > 0`.
- **Theorem 2.1:** with probability tending to one the maximum-likelihood estimate exists and
  decomposes uniquely.
- **Theorem 2.2:** `‖φ̂_s − φ*_s‖² = O_P(J^{−2p} + J^d/n)`, and the same for `φ̂ − φ*`.
- **Corollary 2.1:** with `J ~ n^{1/(2p+d)}`, `‖φ̂ − φ*‖² = O_P(n^{−2p/(2p+d)})`.
- The norm is `L2` under the joint density of `(X, Y)`. If the true log density is not in the
  ANOVA class, the limit is the projection `φ*`, not the truth.
- The paper proves the density case and says the conditional-density proofs are "a refinement"
  of it, with details in Stone (1991b) (p. 129).

### 1.2 Stone (1991) and the 1997 lecture

**Stone (1991)** treats scalar `x` and `y` in more detail.

- `f(y|x)` continuous and positive on compact intervals. Fixed design satisfying condition (1);
  the arguments also apply to random `X` with density bounded away from zero and infinity
  (p. 1837).
- Knot sequences are σ-quasi-uniform and may depend on `n`. (7): `JK = o(n^{1/2−ε})`.
- Bias: with `δ = inf_{t∈T} ‖log f − t‖_∞`, (3) `‖log f − log f*‖_∞ = O(δ)`.
- Variance: (9) `∫(f̂ − f*)² dy = O_P(JK/n)`; (10)
  `max|f̂ − f*| = O_P(√(JK log JK / n))`.
- With `δ = O(J^{−p1} + K^{−p2})`, `p = 2/(p1^{−1} + p2^{−1}) > 1` and matched `J`, `K`:
  (14) `∫(f̂ − f)² dy = O_P(n^{−p/(p+1)})`, and (15) sup-norm error
  `O_P((n/log n)^{−p/(2p+2)})`. The paper calls these rates optimal under reasonable further
  specifications.

**Stone et al. (1997)**, Section 2, restates `‖φ̂ − φ*‖ = O_P(n^{−p/(2p+d)})` under "various
reasonable additional conditions" it does not list, and points to Stone (1991, 1994) and Hansen
(1994) for conditional densities. It separates the **nonadaptive** procedures its theory covers
from the adaptive methods it implements (p. 1372). Cite Stone (1994) for the theorem, not this
lecture.

**Kooperberg and Stone:** Stone (1994, p. 130) describes their papers as developing "the practical
aspects of univariate logspline density estimation". They were not read, and nothing here rests on
them.

### 1.3 What separates part C from these theorems [derivation]

| part C as written | what the theorems need |
| --- | --- |
| 7 or 10 dose knots, chosen by the screen and then fixed | `J → ∞` at a stated rate |
| history basis `z(h)`: 1, columns, squares (or 4-knot additive splines) | splines in each conditioning variable whose dimension also grows. With a fixed `z(h)` the span never becomes dense in `h` |
| ridge `λ‖Θ‖²`, `λ` from five values | unpenalized maximum likelihood |
| knots at quantiles of the training doses | equal or quasi-uniform deterministic knots |
| linear tails beyond the 1% and 99% quantiles, plus `a` and `a²` | the full spline space; the tail bias of a restricted space need not vanish |
| binary history columns | the theorems are stated for continuous coordinates. Stone (1994, p. 122) says the techniques apply to mixtures with categorical variables, without stating the result |
| support declared, or the training range | a known compact support with the density bounded away from zero on it |

- So as specified the member is a **fixed-dimensional exponential-family model**. It can be
  expected to converge to its Kullback-Leibler projection, and to the truth only when the log
  density lies in its span. The plan's phrase "as the sieve grows" needs a growth rule for both
  factors before any consistency or rate statement.
- The structure `b(a)ᵀ Θ z(h)` is a dose main effect plus dose-by-one-column interactions, so
  `d = 2`. With growing splines in `a` and each column, and a truth of that form, Stone's rate
  would be `n^{−2p/(2p+2)}` in squared `L2`.
- Condition 1 bounds the density below on a compact set, which bounds the ratio. Nothing here
  speaks to an unbounded ratio.
- Passing from the log-density rate to a ratio rate also needs sup-norm consistency of `φ̂` (to
  linearise the exponential) and bounded policy slopes. Stone (1991) gives a sup-norm rate for
  scalar `x`; Stone (1994) states `L2` only. No source read states a ratio rate.

## 2. The second-order curve

### 2.1 Is "plug-in plus twice the balance residual" published?

| source | what it has | relation to part B |
| --- | --- | --- |
| Chernozhukov, Cinelli et al., Section 4 (pp. 23-25) | `E α² = 2E m(W,α) − E α² =: ν²`; score `ψ = 2m(W,α) − α² − ν²`, Neyman-orthogonal; cross-fitted estimator; Lemma 3: asymptotically linear with that influence function under Assumptions 3.1-3.2 of Chernozhukov et al. (2018a), nuisances learned at `o_P(n^{−1/4})`. Their examples include effects of transporting covariates | **Part B with `Ŝ ≡ 1`**, which is the screen's "second-order quantity with Ŝ ≡ 1". No weighting by `S`; their `σ² = E(Y − g)²` is a separate factor |
| Rotnitzky, Smucler and Robins, Theorems 1-2 | parameters with the mixed bias property, influence function `S_ab a b + m1(a) + m2(b) + S0 − χ` | **[derivation]** `a = b = α`, `S_ab = −1`, `m1 = m2 = m` gives `ν²`, with bias `−E(α̂ − α)²`. With a known weight, `S_ab = −S` and `m(·S)` give `E[r²S]`. An estimated `S` is outside this two-function form |
| Chernozhukov, Newey and Singh | the loss `−2m(α) + α²` fits the representer and tunes it (A.1.2) | its value is minus the `ν²` score above; no inference for it is given |
| Tran et al., Section 3 | a TMLE of the influence-function variance: the outcome `(residual)² / g` is formed with `g` held fixed and only its regression is targeted | **not** a source for the ratio correction. **[derivation]** For a static point treatment its error in `ĝ` is first order, `E[S (g − ĝ)/(g ĝ)]` |

No source read writes `P_n[r̂²e²] + 2{P_n[(r̂Ŝ)(A^d,H)] − P_n[r̂²Ŝ]}`. This was a reading of the
sources above, not an exhaustive literature search.

### 2.2 The estimator and its remainder [derivation]

Take `θ = E[r(A,H)² S(A,H)]`, `r = g^d/g`, `d(a,h)` a known policy whose pushforward of `A | H` is
absolutely continuous with respect to it, and `S = E[e² | A, H]`. In the nonparametric model the
efficient influence function is

    φ = r² e² − θ + 2 { (rS)(d(A,H), H) − r(A,H)² S(A,H) }.

The three pieces are the averaging law, `r²S − θ`; the dependence through `S`, `r²(e² − S)`; and
the dependence through `g(a|h)`, which enters `r` above and below,
`2{(rS)(d(A,H),H) − r²S}` (mean zero given `H`, because
`E[(rS)(d(A,H),H) | H] = E[r²S | H]`). The outcome regression has no first-order effect.

So **solving `P_n φ = 0` at fitted `r̂`, `Ŝ` gives exactly the plan's `θ̂`**: it is the one-step
estimator, not a substitution (TMLE) estimator, and it can be negative.

With nuisances fitted on other data and `e = Y − Q̂`,

    θ − E θ̂ = E[(r − r̂)² S] + 2 E[r̂ (r − r̂)(S − Ŝ)] − E[r̂² (Q − Q̂)²].

The first two terms confirm the plan's section 3. The third is the outcome regression's own
second-order term, absent from the plan because its derivation holds `e` at the truth.

- For a static point treatment the first term is `E[S (ĝ − g)² / (g ĝ²)]`, second order in `ĝ`.
- Consistency of `θ̂` still needs `r̂` consistent in `L2` and finite moments. What the correction
  removes is the order of the bias, not that requirement.
- A normal limit for `θ̂` itself would need each term `o(n^{−1/2})` and moments of `r⁴ e⁴`. The
  plan does not need one.

### 2.3 Robins, Li, Tchetgen Tchetgen and van der Vaart (2008): the quadratic functional

Their class (Section 3.1, p. 349) has first-order influence function `H(b,p) − ψ` with
`H(b,p) = b p h1 + b h2 + p h3 + h4`, `h1..h4` known functions of `O`, and `b`, `p` functions of
`X`.

- **Theorem 3.2** (double robustness): `E H(b,p*) = E H(b*,p) = ψ`.
- **Lemma 3.3**: `E H(b*,p*) − ψ = E[(B − B*)(P − P*) H1]`, and `ψ = E[−BPH1 + H4]`.
- **Example 1a** (p. 351) includes the case `b = p`: `ψ = E[b²(X)]` with `b = E[Y | X]`, so
  `H1 = −1` and `H2 = H3 = Y`.

So the first-order one-step estimator of that quadratic functional is `P_n[2 b̂ Y − b̂²]`, with
bias `−E(b̂ − b)²` when `b̂` comes from a training sample (**[derivation]** from the lemma and the
example). It is the same plug-in-plus-twice-the-residual form as part B, with a regression in the
place of the density ratio.

- **The policy-dose term is outside their class** (**[derivation]**). Part B needs
  `(rS)(d(A,H), H)`, which evaluates the unknown function at a different point from the observed
  `(A,H)`. Their `H(b,p)` is a pointwise combination of `b(X)` and `p(X)`. The two-function form of
  Rotnitzky et al. (section 2.1), with linear maps `m1`, `m2`, does cover it.
- **Their rates** (introduction, pp. 337-338), with `β` the average Hölder exponent of `b` and `p`
  and `d` the dimension: higher-order influence functions give `n^{−1/2}`-width intervals when
  `β/d > 1/4`, which they say cannot be improved; for `β/d ≤ 1/4` and a known design density the
  minimax rate is `n^{−4β/(4β+d)}`. A first-order estimator needs the squared error `E(b̂ − b)²`
  to be `o(n^{−1/2})`; at the rate `n^{−2β/(2β+d)}` that is `β > d/2` (**[derivation]**).
- Part B uses `θ̂` only inside a variance, so it needs `θ̂` consistent, not `√n`-normal. The
  higher-order machinery is not needed for that claim (**[derivation]**).

## 3. For the plan owner

1. **Part B** can cite Chernozhukov, Cinelli et al. for the `Ŝ ≡ 1` score, Robins et al. (2008)
   for the regression analogue `E[b²]` and its remainder, and Rotnitzky et al. for the mixed-bias form, and carry section 2.2 for the weighted case. It should not cite Tran et
   al. for the correction.
2. **Part C** can cite Stone (1994) for what a growing, unpenalized conditional log-density spline
   sieve attains. It cannot cite it for the member as specified (section 1.3).
