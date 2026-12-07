# X141 sources: the semismooth Newton augmented Lagrangian method (SSNAL)

Read 2026-12-07 by the local research thread.

## What was read, and what was not

| tag | source | version read |
| --- | --- | --- |
| **LST** | Li, Sun and Toh, "A highly efficient semismooth Newton augmented Lagrangian method for solving Lasso problems" | **arXiv 1607.05428v3** (3 May 2017), not the SIAM J. Optim. 28(1):433-458 text. Page numbers are the arXiv PDF's. Numbering may differ in print. |
| **R76a** | Rockafellar, "Augmented Lagrangians and applications of the proximal point algorithm in convex programming", Math. Oper. Res. 1(2):97-116 | author-hosted scan of the published article |
| **R76b** | Rockafellar, "Monotone operators and the proximal point algorithm", SIAM J. Control Optim. 14:877-898 | author-hosted scan of the published article |
| **R21** | Rockafellar, "Advances in convergence and scope of the proximal point algorithm", J. Nonlinear Convex Anal. 22(11):2347-2374 | author preprint of 9 July 2021. Used only for its statement of Luque's criterion. |

**Not read:** Luque (1984), Robinson (1981), Zhao, Sun and Toh (2010), Cui, Sun and Toh (2016),
Luo and Tseng (1992), Tseng and Yun (2010). Where LST rests on them, this file says so.

**[derivation]** marks my own reasoning. Everything else is the source's.

## Short answers

- **Global convergence needs neither full column rank nor a unique lasso solution** (LST
  Theorem 2).
- **The linear and superlinear rate needs an error bound, not uniqueness** (LST Theorem 3). It
  holds for the lasso because the operator is polyhedral (LST Proposition 1 and Remark 1). The
  rate is for the distance to the solution **set**, and it is asymptotic.
- **Rockafellar's 1976 rate theorems assume a unique solution.** Do not cite them for the rate
  when the lasso solution is not unique.
- **LST gives no value for any tuning constant** (line search, Newton tolerance, `sigma_0`, its
  update, or the summable error sequences). I found none in the text.

## 1. The problem and the algorithm (LST)

General form (pp. 5 and 10):

```
(P)  max  -{ h(Ax) - <c, x> + p(x) }
(D)  min  { h*(y) + p*(z) : A*y + z = c }
l(y, z, x)       = h*(y) + p*(z) - <x, A*y + z - c>
L_sigma(y, z; x) = l(y, z, x) + (sigma/2) ||A*y + z - c||^2
```

The lasso (LST eq. 1) is `min (1/2)||Ax - b||^2 + lambda ||x||_1`. [derivation] So
`h(w) = (1/2)||w - b||^2`, `h*(y) = (1/2)||y||^2 + <b, y>`, `c = 0`, `p*` is the indicator of
`||z||_inf <= lambda`, and at a solution `y = Ax - b`.

### Outer step (Algorithm Ssnal, p. 11)

```
1. (y^{k+1}, z^{k+1}) ~ argmin Psi_k(y, z) := L_{sigma_k}(y, z; x^k)
2. x^{k+1} = x^k - sigma_k (A* y^{k+1} + z^{k+1} - c);   sigma_{k+1} up to sigma_inf <= infinity
```

- This is the method of multipliers on (D), which is a proximal point iteration in the primal
  variable `x` for `T_f = subdifferential of f` (LST Theorem 3 is stated in those terms).
- [derivation] With `z` minimized out, step 2 is
  `x^{k+1} = Prox_{sigma_k p}(x^k - sigma_k (A* y^{k+1} - c))`.
- **Misprint:** the line after criterion (B2) on p. 11 writes `x^{k+1} := x^k + sigma_k(...)`.
  The sign in step 2 is the right one (it follows from the stationarity of `Psi_k`).

### Inner problem (pp. 12-13)

For fixed `sigma` and `x~`, minimizing out `z`:

```
psi(y)      = h*(y) + p*(Prox_{p*/sigma}(x~/sigma - A*y + c))
              + (1/(2 sigma)) ||Prox_{sigma p}(x~ - sigma(A*y - c))||^2 - (1/(2 sigma)) ||x~||^2
grad psi(y) = grad h*(y) - A Prox_{sigma p}(x~ - sigma(A*y - c))
z           = Prox_{p*/sigma}(x~/sigma - A*y + c)
V           = H + sigma A U A*,   H in d(grad h*)(y),   U in dProx_{sigma p}(x~ - sigma(A*y - c))
```

`psi` is strongly convex and `V` is symmetric positive definite because `h*` is strongly convex.
Nothing is assumed about the rank of `A`.

### Semismooth Newton (Algorithm Ssn, p. 14)

Constants `mu in (0, 1/2)`, `eta_bar in (0, 1)`, `tau in (0, 1]`, `delta in (0, 1)`.

1. Solve `V_j d = -grad psi(y_j)`, exactly or by conjugate gradients to
   `||V_j d_j + grad psi(y_j)|| <= min(eta_bar, ||grad psi(y_j)||^{1+tau})`.
2. **Line search:** `alpha_j = delta^m`, with `m` the first nonnegative integer such that
   `y_j + delta^m d_j` is in `int(dom h*)` and
   `psi(y_j + delta^m d_j) <= psi(y_j) + mu delta^m <grad psi(y_j), d_j>`.
3. `y_{j+1} = y_j + alpha_j d_j`.

**Theorem 4 (p. 14):** if `grad h*` and `Prox_{sigma p}` are strongly semismooth, `{y_j}`
converges to the unique solution and `||y_{j+1} - y_bar|| = O(||y_j - y_bar||^{1+tau})`. The
proof is deferred to Zhao, Sun and Toh (2010), Theorems 3.4 and 3.5.

### The Newton system for the lasso (section 3.3, pp. 15-17)

- With `H = L L^T`, the system is equivalent to
  `(I_m + sigma (L^{-1}A) U (L^{-1}A)^T)(L^T d) = -L^{-1} grad psi`. For squared and logistic
  loss `H` is diagonal. The text then writes `(I_m + sigma A U A^T) d = -grad psi`.
- With `x = x~ - sigma(A^T y - c)`, take `U = Diag(u)`, `u_i = 0` if `|x_i| <= sigma lambda`,
  else 1.
- With `J = {j : |x_j| > sigma lambda}` and `r = |J|`: `A U A^T = A_J A_J^T`.
- **Woodbury form, for `r << m`:**
  `(I_m + sigma A_J A_J^T)^{-1} = I_m - A_J (sigma^{-1} I_r + A_J^T A_J)^{-1} A_J^T`.
- Cost: `O(m^2 (m + r))` by Cholesky of the `m x m` matrix, `O(r^2 (m + r))` by Woodbury. When
  `r` is large at an early step, the paper uses a few conjugate gradient iterations.
- [derivation] `sigma^{-1} I_r + A_J^T A_J` is positive definite even with duplicated columns in
  `A_J`. Its smallest eigenvalue can be as small as `1/sigma`, so its conditioning worsens as
  `sigma` grows.

## 2. Stopping rules

**Theoretical (LST p. 11, from R76a p. 108):**

```
(A)  Psi_k(y^{k+1}, z^{k+1}) - inf Psi_k <= eps_k^2 / (2 sigma_k),                 sum eps_k < inf
(B1) Psi_k(y^{k+1}, z^{k+1}) - inf Psi_k <= (delta_k^2/(2 sigma_k)) ||x^{k+1}-x^k||^2,  sum delta_k < inf
(B2) dist(0, dPsi_k(y^{k+1}, z^{k+1}))   <= (delta'_k/sigma_k) ||x^{k+1}-x^k||,    0 <= delta'_k -> 0
```

**Implementable (LST p. 15),** with `psi_k` the reduced function, `r = A* y^{k+1} + z^{k+1} - c`,
and `grad h` `(1/alpha_h)`-Lipschitz:

```
(A')  ||grad psi_k(y^{k+1})|| <= sqrt(alpha_h / sigma_k) eps_k
(B1') ||grad psi_k(y^{k+1})|| <= sqrt(alpha_h sigma_k) delta_k ||r||
(B2') ||grad psi_k(y^{k+1})|| <= delta'_k ||r||
```

[derivation] `alpha_h = 1` for the squared loss above. For the logistic loss summed over rows,
`alpha_h = 4`; for a mean over `n` rows, `4n`.

**Rule used in the experiments (p. 18):** stop when
`eta = ||x - prox_{lambda||.||_1}(x - A*(Ax - b))|| / (1 + ||x|| + ||Ax - b||) < 1e-6`, with at
most 1000 iterations, and `lambda = lambda_c ||A* b||_inf`.

## 3. Convergence

### LST

**Assumption 2 (p. 10):** `h` is convex and differentiable with a `(1/alpha_h)`-Lipschitz
gradient, and essentially locally strongly convex. The paper names linear, logistic and Poisson
losses. [derivation] The Poisson loss does not have a globally Lipschitz gradient, so do not rely
on the paper for that case.

**Theorem 2 (p. 11):** Assumption 2, a nonempty solution set of (P), criterion (A). Then `{x^k}`
is bounded and converges to **an** optimal solution of (P), and `{(y^k, z^k)}` converges to the
**unique** solution of (D).

**Theorem 3 (p. 12):** Assumption 2, solution set `Omega` of (P) nonempty, `T_f` satisfies the
error bound for the origin with modulus `a_f`, criteria (A) and (B1). Then `x^k -> x* in Omega`
and, for large `k`,

```
dist(x^{k+1}, Omega) <= theta_k dist(x^k, Omega),
theta_k = (a_f (a_f^2 + sigma_k^2)^{-1/2} + 2 delta_k)(1 - delta_k)^{-1}
       -> a_f (a_f^2 + sigma_inf^2)^{-1/2} < 1
```

If also `T_l` is metrically subregular at `(y*, z*, x*)` for the origin with modulus `a_l`, and
(B2) is used, then `||(y^{k+1}, z^{k+1}) - (y*, z*)|| <= theta'_k ||x^{k+1} - x^k||` with
`theta'_k = a_l (1 + delta'_k)/sigma_k`.

**Remark 2 (p. 12):** if `sigma_inf = infinity`, `{x^k}` converges Q-superlinearly (in the
distance to `Omega`) and `{(y^k, z^k)}` R-superlinearly, citing Cui, Sun and Toh, Proposition 4.1.

### The error bound without uniqueness

- **Definition 1 (p. 4):** `F` satisfies the error bound for `y` with modulus `kappa` if, for
  some `eps > 0`, `dist(y, F(x)) <= eps` implies `dist(x, F^{-1}(y)) <= kappa dist(y, F(x))`.
- **Proposition 1 (p. 4, Robinson 1981):** a polyhedral multifunction satisfies it at every `y`
  with `F^{-1}(y)` nonempty, with a common modulus.
- **Remark 1 (pp. 9-10):** for convex piecewise linear-quadratic problems, "such as the l1 and
  elastic net regularized LS problem", `T_f` and `T_l` are polyhedral (J. Sun's 1986 thesis;
  Rockafellar and Wets, Proposition 12.30). So the error bound holds for the lasso. For l1 or
  elastic net **logistic** regression it states the bound for `T_f` (Luo and Tseng; Tseng and
  Yun) and metric subregularity of `T_l` by Theorem 1.
- **Theorem 1 (p. 6):** under Assumption 1 (`h*` essentially smooth, `p*` an indicator or support
  function of a polyhedral set) and a second order sufficient condition for (D), `T_l` is
  metrically subregular at a KKT point. [derivation] The elastic net penalty's conjugate is
  neither kind, so Remark 1's use of Theorem 1 for elastic net logistic goes beyond the theorem's
  stated assumption.

**Luque's criterion, as R21 states it (preprint pp. 2-3):** in 1976 only a singleton solution set
`Z` had a linear-rate criterion. Luque (1984) replaced
`z in T^{-1}(w), ||w|| < delta => ||z - z_bar|| <= a||w||` by `... => dist(z, Z) <= a||w||`
(eq. 1.12), under the same stopping rule, and obtained linear convergence of `dist(z^k, Z)`, not
of `||z^k - z_bar||`. R21 Theorem 2.2 gives a local version with rate `a / sqrt(a^2 + c_inf^2)`,
superlinear when `c_inf` is infinite.

### Rockafellar (1976)

R76a's letters are reversed from LST's: its `x` is the variable minimized in the augmented
Lagrangian (LST's `(y, z)`), and its `y` is the multiplier (LST's `x`).

| result | needs | gives | unique solution? |
| --- | --- | --- | --- |
| R76b Theorem 1, p. 883 | criterion (A) `||z^{k+1} - P_k(z^k)|| <= eps_k`, summable; `c_k` bounded away from 0; a zero exists | weak convergence to **a** zero | no |
| R76b Theorem 2, pp. 885-886 | criterion (B) `... <= delta_k ||z^{k+1} - z^k||`; `T^{-1}` Lipschitz at 0 | linear rate `(mu_k + delta_k)/(1 - delta_k)`, `mu_k = a/(a^2 + c_k^2)^{1/2}` | **yes** |
| R76a Theorem 4, p. 109 | (A''); dual sequence bounded | multipliers converge to **a** dual solution | no |
| R76a Proposition 7 and Corollary (4.21), p. 110 | | KKT residual bound used in LST Theorem 3 | no |
| R76a Theorem 5, pp. 110-111 | (B1''), `T_g^{-1}` Lipschitz at 0; for the other variable also (B2'') and `T_l^{-1}` Lipschitz | linear rates | **yes** |
| R76a Theorem 6, p. 111 | polyhedral convex **program**, exact minimization | finite termination | no |

- R76b p. 885 gives a counterexample: with only `eps_k -> 0` instead of a summable sequence, the
  iterates need not converge when there is more than one solution.
- R76a states its multiplier results for inequality constraints `f_i(x) <= 0`. [derivation]
  SSNAL's constraint is a linear equality with a nonsmooth objective, so the general proximal
  point results of R76b are what apply directly; LST says it "adapts" both.
- [derivation] R76a Theorem 6 does not give finite termination for the lasso: its dual objective
  is quadratic, not polyhedral.
