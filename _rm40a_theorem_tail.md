## The remainder terms, and the rate conditions

The mechanism-misspecification branch, appendix B:

```text
R̃_{5,n} = P_0[ { (A/g_{1,0n,r})·g_{2,0n,r} − (A/g_{1,0,r})·g_{2,0,r} } · (Q̄_0 − Q̄_n) ]
R̃_{6,n} = P_0[ { (A/g_{1,0,r})·g_{2,0,r}   − (A/g_{1,n,r})·g_{2,n,r} } · (Q̄_0 − Q̄_n) ]
M̃_{2,n} = (P_n − P_0)[ D_Y(Q̄_n, g_{1,n,r}, g_{2,n,r}) − D_Y(Q̄_0, g_{1,0,r}, g_{2,0,r}) ]
R_{g,n} = R̃_{5,n} + R̃_{6,n} + M̃_{2,n}
```

The published displays carry the factor `(Q̄_0 − Q̄_n)`. The leading `A` makes
`(Y − Q̄_n)` give the same `P_0` value, because `E_0[A(Y − Q̄_n) | W] = E_0[A(Q̄_0 − Q̄_n) | W]`.

The outcome-misspecification branch, appendix A, `R_{Q,n} = R_{3,n} + R_{4,n} + M_{1,n}`:

```text
R_{3,n} = P_0[ { (Q̄_{0n,r} − Q̄_{0,r}) / g_0 } · (g_0 − g_n) ]
R_{4,n} = P_0[ { Q̄_{0,r}/g_0 − Q̄_{n,r}/g_n }  · (g_0 − g_n) ]
M_{1,n} = (P_n − P_0)[ D_A(Q̄_{n,r}, g_n) − D_A(Q̄_{0,r}, g_0) ]
```

with `Q̄_{0n,r}(w) := E_0{Y − Q̄(W) | A = 1, g_n(W) = g_n(w), g_0(W) = g_0(w)}` evaluated at the
*estimated* propensity as well as the true one, which is what makes `R_{3,n}` an approximation
error rather than a fitted one. The published display omits `A = 1` under the paper's "abuse of
notation". The first equality of the same display needs it, because it rewrites
`P_0{(A/g_0²)(Y − Q̄)(g_n − g_0)}` as `P_0{(Q̄_{0n,r}/g_0)(g_n − g_0)}`. Appendix A also carries
`R*_n = R_{1,n} + R_{2,n}`, the part that is second order whichever nuisance is right.

**The paper states these rates as sufficient conditions.** It states that it *generally suffices*
that, for `R_{g,n}`:

```text
‖Q̄_n − Q̄_0‖_2 = o_p(n^(−1/4))
‖g_{2,0n,r} − g_{2,0,r}‖_2 = o_p(n^(−1/4))
‖g_{2,n,r}  − g_{2,0,r}‖_2 = o_p(n^(−1/4))
```

and for `R_{Q,n}`, in the same "if, for example" form, `o_p(n^(−1/4))` on the reduced regression's
approximation error `‖Q̄_{0n,r} − Q̄_{n,r}‖_2`, on its fitted error `‖Q̄_{n,r} − Q̄_{0,r}‖_2`, and on
the primary propensity's error `‖g_n − g_0‖_2`. Both appendices add an empirical-process pair in
one shape: a `P_0`-Donsker class containing the *estimated* curve, plus `L_2(P_0)` convergence of
the estimated curve to its limit. The next subsection shows that two of these rates need not hold
when one nuisance is wrong.

**These are conditions on estimated functions that no fit can check for itself.**

### The conditioning terms are linear in one error

`R_{3,n}` and `R̃_{5,n}` are not products of two errors. Each one is linear in the error of the
consistent nuisance. The rates above make neither term negligible when the other nuisance is wrong.
The tables below state when each term vanishes.

The notation is for arm 1. Arm 0 replaces `g` by `1 − g` throughout. `Q̄` and `ḡ` are the limits of
`Q̄_n` and `g_n`. Write `Q̄_{0,r} = E_0[Y − Q̄ | A = 1, g_0(W)]` and `F = Q̄_0 − Q̄ − Q̄_{0,r}`.

**The outcome branch.** On a level set of `(g_n, g_0)` the probability `P(A = 1 | W) = g_0` is
constant. Conditioning on `A = 1` therefore leaves the law of `W` unchanged there, and
`Q̄_{0n,r} = E_0[Q̄_0 − Q̄_n | g_n, g_0]`. The factor `(g_0 − g_n)/g_0` is a function of
`(g_n, g_0)`. The tower rule gives, with no approximation,

```text
R_{3,n} = P_0[ (Q̄_0 − Q̄_n − Q̄_{0,r})/g_0 · (g_0 − g_n) ]
```

The first factor tends to `F`. `F` is zero only when `Q̄_0 − Q̄` is a function of `g_0`. So
`R_{3,n}` is linear in `g_n − g_0`. The paper's own premise for `R_{4,n}` is that the fitted
reduction converges to `Q̄_{0,r}`. Under that premise `R_{3,n}` is the first-order leftover of the
estimator. The paper puts `o_P(n^(−1/4))` on `‖Q̄_{0n,r} − Q̄_{n,r}‖_2`. For an error of `g_n` that
breaks the level sets of `g_0`, that norm stays of order one. The implication is correct, and its
premise fails in the generic one-wrong case.

**Only the bias of the error moves the estimate.** The stochastic part of `g_n − g_0` has mean
zero. It changes the variance, as [the projection](#a-parametric-mechanism-makes-the-interval-conservative)
shows. A first-order bias needs a bias of `g_n` of order `r_n ≫ n^(−1/2)` along `F/g_0`.

**Finite support.** On a law with discrete covariates, an estimate can break a tie of `g_0`. The
exact reduction `E[· | g_n]` can then recover the whole residual, so that `R_{4,n} = −R_{3,n}` and
the leftover vanishes. The tables below are for laws where the conditional mean given `g` is
continuous in `g`.

**The mechanism branch.** Appendix B states the exact step
`P_0{(Q̄_n − Q̄_0)(g − g_0)/g} = −P_0{g_{2,0n,r}(Q̄_n − Q̄_0)}`. There `g_{1,0n,r}` and `g_{2,0n,r}`
condition on `(Q̄_n(W), Q̄_0(W))`. After equation (10) the leftover reduces to
`P_0[h·(Q̄_0 − Q̄_n)]`, with

```text
r = (g_0 − ḡ)/ḡ,    h = r − g_0·E[r | Q̄_0]/E[g_0 | Q̄_0],    E[h | Q̄_0] = 0
```

It is linear in `Q̄_n − Q̄_0`.

**When the term is `o_P(n^(−1/2))`.** The table is for the univariate reduction.

| condition | outcome branch (`Q̄` wrong) | mechanism branch (`g` wrong) | checkable from a fit |
| --- | --- | --- | --- |
| both nuisances consistent at the product rates | the first factor shrinks too | the same | no. This is the ordinary TMLE rate condition |
| H2: the consistent estimate keeps the level sets of its truth | `g_n = g_0`, or `g_n = φ(g_0)` | `Q̄_n = φ(Q̄_0)` | yes for a declared known mechanism. Otherwise no |
| H1 | `Q̄_0 − Q̄` is a function of `g_0` | `1/ḡ − 1/g_0` is a function of `Q̄_0`, which is `h ≡ 0` | no |
| negligible bias | the bias of `g_n` along `F/g_0` is `o(n^(−1/2))` | the bias of `Q̄_n` along `h` is `o(n^(−1/2))` | no |

For arm 0, the outcome-branch H1 is: `Q̄_0(0, ·) − Q̄(0, ·)` is a function of `g_0`. The
mechanism-branch H1 is: `1/(1 − ḡ) − 1/(1 − g_0)` is a function of `Q̄_0(0, ·)`. A limit `ḡ` that
is constant on the level sets of `Q̄_0` does not meet it. `tests/unit/test_drtmle_h1_symmetry.py`
pins a constant `ḡ` on law L below for which `L_2(h)` is 0.305.

`g_n = φ(g_0)` with `φ` not the identity is the one-wrong case where the DR-TMLE interval holds and
the plain TMLE interval does not. The plain TMLE leftover there is
`P_0[(g_0 − g_n)/g_n · E(Q̄_0 − Q̄ | g_0)]`, which is first order. Equation (9) removes it.

**The case table.** The rows are for the univariate reduction and a binary treatment. Above two
arms each row applies arm by arm.

| case | conditioning term | reported interval | evidence |
| --- | --- | --- | --- |
| both nuisances consistent at the product rates, plus the reduced-regression and solve conditions | second order | valid (Theorem 1) | the registered both-correct cells of the [canonical](../method-evidence/canonical-dr-tmle.md), [stratified](../method-evidence/stratified-dr-tmle.md) and [multi-arm](../method-evidence/multi-arm-dr-tmle.md) studies |
| `Q̄` wrong, `g` declared known | `R_{3,n} ≡ 0`. Equation (9) moves `g*` along `Q_r/g_0`, a function of `g_0` | valid. The ordinary TMLE interval is valid too | Theorem 1 at `g_n = g_0`, and the registered [known-mechanism DR-TMLE study](../method-evidence/known-mechanism-dr-tmle.md) with a wrong outcome regression |
| `Q̄` wrong, `g_n = φ(g_0)`, or H1 | zero | valid under the remaining rates | the derivation. The Section 5.1 law of the paper is H1 (`tests/unit/test_drtmle_h1_symmetry.py`) |
| `Q̄` wrong, `g` a correctly specified fixed-dimension parametric model fitted by maximum likelihood, in sample or cross-fitted | `O_P(n^(−1/2))`, linear in the score | **conservative**: asymptotically linear, with a reported variance too large by `c'I^(−1)c` | the derivation below. A non-registered probe measured an in-sample ATE SE ratio of 1.136 to 1.149 at n = 1,000 to 16,000, with coverage 0.969 to 0.984 |
| `Q̄` wrong, `g` with a bias of order `r_n ≫ n^(−1/2)` along `F/g_0` | of order `r_n` | **not established** | the identity. In the probe a constructed level-set-breaking error of order `n^(−1/3)` gave an ATE bias of −0.66, −0.84 and −1.22 SD, with coverage 0.928, 0.918 and 0.867, at n = 1,000, 4,000 and 16,000 |
| `g` wrong, `Q̄` a correctly specified parametric model | `O_P(n^(−1/2))` | not established. An extra first-order term of no fixed sign remains, because the target depends on the parameters of `Q̄` | the derivation only |
| `g` wrong, `Q̄` with a bias along `h` of order larger than `n^(−1/2)` | linear | **not established** | the identity. In the probe a constructed error gave an ATE bias of −0.88, −1.13 and −1.34 SD, with coverage 0.845, 0.752 and 0.680, at the same sizes |

No fit can tell which row it is in, except a declared known mechanism. The probe is
`reviews/rm40/drdr_sim.py`, with its numbers in `reviews/rm40/drdr_summary.log`. It is not a
registered study. The registered [multi-arm study](../method-evidence/multi-arm-dr-tmle.md) has a
law that is not H1 and a correctly specified multinomial mechanism. Its SE ratios of 1.00 to 1.04
do not contradict the conservative row. Its verdicts cannot detect a conservative interval, because
its coverage rule is a floor.

**No registered study's verdict can detect the term.** The canonical and stratified laws are H1 in
both branches by symmetry, as `tests/unit/test_drtmle_h1_symmetry.py` pins. The missing-data
studies give the consistent nuisance as an exact law table, which is H2.

**The routes.** DR-TMLE is the only shipped family that publishes an interval exposed to this
term. Its status stays `influence_curve` on every route, because a fit cannot tell which case it
is in, and the interval is valid when both nuisances are consistent.

| route | index of the conditioning term | one-wrong interval established when | non-registered evidence |
| --- | --- | --- | --- |
| complete outcome: binary, more arms, strata, fixed weights, clusters, both reductions | `g_n` with the outcome wrong, `Q̄_n` with the mechanism wrong | the case table above | `reviews/rm40/drdr_summary.log` |
| [randomized missing outcome](#randomized-trials-with-missing-outcomes) | the product `ĝ_A ĝ_Delta` | the product mechanism is known. A known `g_A` alone is not enough | `reviews/rm40/lra_summary.log` |
| [composite indicator](#observational-missing-data-the-composite-indicator) | the composite mechanism `g_c,a` | the case table above, applied arm by arm to `(W, C_a, C_a Y)` | the complete-outcome probe applies, because this route is the same theorem on a recoded treatment |
| results computed from a fit on these routes: `variable_importance`, E-values, truncation curves, the full-refit bootstrap | inherited from the fit | as for the fit | none |

#### A parametric mechanism makes the interval conservative

Take a logistic maximum-likelihood fit of `g` with the design `X`. Then
`g_n − g_0 ≈ g_0(1 − g_0)X'(β_n − β_0)` and `β_n − β_0 ≈ I^(−1)P_n S`, with the score
`S = X(A − g_0)`. So `R_{3,n} ≈ −c'I^(−1)P_n S`, with `c = P_0[F(1 − g_0)X]`. In the outcome-wrong
branch `D_Y` tends to zero, because `g_{2,0,r} = 0` at `g = g_0`. Then:

```text
Cov(D*, S)   = P_0[(1 − g_0)(Q̄_0 − Q̄)X]
Cov(D_A, S)  = P_0[Q̄_{0,r}(1 − g_0)X]
Cov(D^{*,#}, S) = c
```

The estimator's curve is therefore `D^{*,#} − c'I^(−1)S`. That is the `L_2` residual of `D^{*,#}`
after its projection on the score span. Its variance is `Var(D^{*,#}) − c'I^(−1)c`, and the
reported variance is `Var(D^{*,#})`. Arm 0 flips both signs, so the ATE curve is again a residual.
Equation (9) moves `g` along `Q_r/g`, a function of `g_n`, so it adds second-order terms only.

| fact | reason |
| --- | --- |
| the conservative case does not need a consistent reduction | `D* − D_A(Q_r)` has mean zero at every `g` in the model, for any fixed limit `Q_r` |
| cross-fitting gives the same projection | the fold scores average to the full-sample score: `(1/V) Σ_v P_{n,−v} S = P_n S` |
| the simultaneous band is conservative too | the reported covariance exceeds the true one by a positive semidefinite matrix. A symmetric convex set then has at least its nominal Gaussian probability (Anderson's inequality) |

The steps are standard: a linearization of the maximum-likelihood fit, a fixed-dimension stacked
equation, and an `L_2` projection. The derivation is this repository's. In the probe, the
in-sample SE ratio after the projection is 0.977 to 0.983 at n = 1,000 to 16,000. The
cross-fitted cell has an SE ratio of 1.231 and a projected SE ratio of 1.047 at R = 400. No
registered study measures this case yet.

#### The bivariate reduction

The bivariate reduction keeps `Q_r`, so its outcome branch is the one above. Its mechanism branch
has the same linear structure. Appendix A, in the display of `R_{5n}` for that construction, gives
`R_{5n} = −P_0{(g_{0n,r} − g_{0,r})/g · (Q̄_n − Q̄_0)}`, with `g_{0n,r} = E_0[A | Q̄_n, Q̄_0, g]`.
That conditioning set includes `g`, so its H1 condition differs from the one above. The H1 column
above is for the univariate reduction only.

#### The release claim

The interval is valid when both nuisances are consistent, under DR-TMLE's own reduced-regression
and solve conditions. With one nuisance inconsistent, the two extra equations remove the part of
the first-order remainder that is a function of the consistent nuisance. The rest, `R_{3,n}` or
`R̃_{5,n}`, can stay first order. The one-wrong interval is valid for a declared known mechanism and
conservative for a correctly specified parametric mechanism. It is also valid where the consistent
estimate keeps the level sets of its truth, or where H1 holds. No fit can check the last two. A
constructed level-set-breaking error produced a bias that grows with `n`.
