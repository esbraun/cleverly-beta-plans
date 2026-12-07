# X141 sources: LARS, feature-sign search, TSQR and lasso uniqueness

Read 2026-12-07 by the local research thread. Companion to `sources-ssnal.md`.

| tag | source | version read |
| --- | --- | --- |
| **EHJT** | Efron, Hastie, Johnstone and Tibshirani (2004), "Least angle regression", Ann. Statist. 32(2):407-499 (the article is 407-451, then discussion) | arXiv math/0406456v2, the IMS-typeset article. The discussion was not read. |
| **LBRN** | Lee, Battle, Raina and Ng, "Efficient sparse coding algorithms", NIPS 19 | the NeurIPS proceedings PDF |
| **DGHL** | Demmel, Grigori, Hoemmen and Langou, "Communication-optimal parallel and sequential QR and LU factorizations" | **arXiv 0808.2664v1** (2008), not the SIAM J. Sci. Comput. 34(1) text. Section numbers may differ in print. |
| **T13** | R. Tibshirani, "The lasso problem and uniqueness", Electron. J. Statist. 7:1456-1490 | **arXiv 1206.0313v2** (2012), not the journal text. Numbering may differ in print. |

**[derivation]** marks my own reasoning. Everything else is the source's.

## Short answers

- **EHJT Theorem 1 assumes more than "one at a time".** The paper also assumes linearly
  independent covariates, standardized to mean 0 and unit length, with a centred response. For a
  design with dependent columns, cite T13 Algorithm 1 instead.
- **LBRN claims finite convergence to a global optimum**, with a proof it calls a sketch. A
  singular active Gram matrix is handled only in a footnote.
- **DGHL section 2.1 does not state that `R^T R = A^T A`.** It follows in one line, and the paper
  uses the converse in its description of Cholesky QR.
- **T13 gives sufficient conditions for uniqueness**, and notes that non-uniqueness is the live
  case with discrete predictors.

## 1. Least angle regression and the lasso modification (EHJT)

**Standing assumptions.** Eq. (1.1): covariates have mean 0 and unit length, the response has
mean 0. Section 2: "We assume that the covariate vectors x1, x2, ..., xm are linearly
independent."

**The modification (section 3.1).** A lasso solution's nonzero coefficient has the sign of the
current correlation (eq. 3.1, Lemma 8). On a LARS step with active set `A`, direction `d` (eq.
3.2 onwards) and coefficients `beta_j(gamma) = beta_j + gamma d_j`, coefficient `j` changes sign
at `gamma_j = -beta_j / d_j`. Let `gamma_tilde` be the smallest positive `gamma_j`, for covariate
`j_tilde` (infinity if none). Then:

> **Lasso modification.** If `gamma_tilde < gamma_hat`, stop the ongoing LARS step at
> `gamma = gamma_tilde` and remove `j_tilde` from the calculation of the next equiangular
> direction: `mu_{A+} = mu_A + gamma_tilde u_A`, `A+ = A - {j_tilde}`.

**Theorem 1** (verbatim): "Under the Lasso modification, and assuming the "one at a time"
condition discussed below, the LARS algorithm yields all Lasso solutions."

**"One at a time"** means that increases and decreases of the active set "never involve more than
a single index j". The paper calls it the usual case for quantitative data, always obtainable by
jittering `y`. Section 5 (after the proof) says a path is still available with ties at extra
cost, by checking which subset gives the smaller `A_A`, and that the section 7 program does not
handle them.

**Computation (section 7).** Cholesky factor of the active Gram matrix, updated on entry and
downdated on removal. With many more variables than observations the algorithm stops at the
saturated fit after `n - 1` active variables.

## 2. Feature-sign search (LBRN)

**Problem (eq. 5):** `f(x) = ||y - Ax||^2 + gamma ||x||_1`. [derivation] This is
`(1/2)||y - Ax||^2 + lambda||x||_1` with `gamma = 2 lambda`.

**Algorithm 1**, with `theta_i in {-1, 0, 1}` the signs:

1. `x = 0`, `theta = 0`, empty active set.
2. Among the zero coefficients, take `i = argmax_i |d||y - Ax||^2 / dx_i|`. Activate it only if
   it improves the objective locally: if the derivative is `> gamma`, set `theta_i = -1`; if it
   is `< -gamma`, set `theta_i = 1`.
3. **Feature-sign step.** With `A_hat`, `x_hat`, `theta_hat` the active parts, compute
   `x_new = (A_hat^T A_hat)^{-1} (A_hat^T y - gamma theta_hat / 2)`. Do a discrete line search on
   the closed segment from `x_hat` to `x_new`: evaluate the objective at `x_new` and at every
   point where a coefficient changes sign, and move to the lowest. Drop zero coefficients from
   the active set and set `theta = sign(x)`.
4. **Optimality.** (a) For nonzero `x_j`: `d||y - Ax||^2/dx_j + gamma sign(x_j) = 0`. If it
   fails, return to step 3 without a new activation. (b) For zero `x_j`:
   `|d||y - Ax||^2/dx_j| <= gamma`. If it fails, return to step 2. Otherwise return `x`.

**Claims.** Lemma 3.1 and 3.2: each feature-sign step strictly reduces the objective. **Theorem
3.3:** "The feature-sign search algorithm converges to a global optimum of the optimization
problem (5) in a finite number of steps." All three proofs are headed "Proof sketch". The
argument is that no pair of active set and signs can repeat, and that each pass of steps 3 and
4(a) either exits or shrinks the active set.

**Conditions.**

- **Singular `A_hat^T A_hat`** (footnote 3, "omitted from the algorithm for simplicity, as we
  have never observed it in practice"): with `q = A_hat^T y - gamma theta_hat / 2`, if `q` is in
  the range of `A_hat^T A_hat`, use the pseudoinverse; otherwise move to the first zero crossing
  along a direction `z` in the null space with `z^T q != 0`.
  [derivation] The decrease needs the sign of `z` chosen so that `z^T q > 0`.
- **Warm start:** initialize `theta` and the active set from the given point and begin at step 3.
- The conditions in step 4 are exact equalities. [derivation] An implementation needs a
  tolerance, which the paper does not give.

## 3. Sequential TSQR (DGHL section 2.1)

- For `A = [A_0; A_1; ...; A_{p-1}]` with `A_i` of size `m_i x n`, the `R` factor is obtained by
  repeatedly replacing stacked blocks by the `R` factor of the stack, over any reduction tree.
  `m_i >= n` is not required here.
- **Sequential TSQR** uses the "flat tree": factor the first block, keep `R_0`, then repeatedly
  read the next block, factor it stacked **below** the current `R`, and keep the new `R`. The `Q`
  factors are written out if wanted. The whole matrix is read once.
- Correctness: `A` is a product of orthogonal block factors and the final triangle, so by
  uniqueness of QR (up to the signs of the diagonal) it is the `R` of `A`.
- **Stability:** all variants "are numerically stable, since they just involve repeated
  applications of orthogonal transformations".
- The map from stacked blocks to their `R` factor is associative "modulo roundoff and the choice
  of the signs of the diagonal entries".
- The introduction notes that for one least squares problem only `R` is needed: adjoin the right
  hand side to `A` and factor the result.

**The Gram identity.** Section 2.1 does not state it. [derivation] `A = QR` with `Q^T Q = I`
gives `A^T A = R^T R`, in exact arithmetic and whatever the signs of the diagonal. With `b`
adjoined, `R^T R` also holds `A^T b` and `b^T b`. Section 2.3 describes Cholesky QR as forming
`A^T A` and taking its Cholesky factor as `R`, which "can obviously be unstable". So `R` from
TSQR carries the Gram matrix without forming it, and forming `R^T R` afterwards squares the
condition number again.

## 4. Lasso uniqueness (T13)

Problem (eq. 1): `(1/2)||y - X beta||^2 + lambda ||beta||_1`, `lambda >= 0`.

**Lemma 1.** For any `y`, `X`, `lambda >= 0`: (i) there is one solution or uncountably many;
(ii) every solution gives the same fit `X beta`; (iii) if `lambda > 0`, every solution has the
same l1 norm.

**Equicorrelation set** (eq. 4-5): `E = {i : |X_i^T (y - X beta)| = lambda}`, with signs `s`.
Both are unique, and every solution is zero outside `E`.

| result | statement |
| --- | --- |
| Lemma 2 | for `lambda > 0`, if `null(X_E) = {0}` the solution is unique: `beta_E = (X_E^T X_E)^{-1}(X_E^T y - lambda s)`, at most `min(n, p)` nonzeros |
| Lemma 3 | columns of `X` in **general position** (no affine subspace of dimension `k < n` holds more than `k + 1` of the `+-X_j`, antipodal pairs excluded) gives uniqueness for any `y`, `lambda > 0` |
| Lemma 4 | entries of `X` from a continuous distribution on `R^{np}` gives uniqueness with probability one |
| Lemma 5 | the same for any differentiable, strictly convex loss `f(X beta)`, including logistic and Poisson |
| Lemma 11 | any two solutions have the same signs on their common support |
| Lemma 16 | for fixed `X`, `lambda > 0` and almost every `y`, a unique solution implies `null(X_E) = {0}` |

**The path with dependent columns (section 3).** T13 says the earlier LARS algorithm assumes
`rank(X_E) = |E|` along the path, which "can lead to errors" when `rank(X) < p`. **Algorithm 1**
covers any `X`: use the minimum l2 norm solution `beta_E = (X_E)^+ (y - (X_E^T)^+ lambda s)`, and
move to the larger of the next joining time and the next crossing time. Lemma 6 bounds the number
of iterations.

[derivation] Indicator bases (as in the highly adaptive lasso) are discrete and can contain equal
columns, so Lemmas 3 and 4 do not apply to them. The fitted values and l1 norm are still unique
by Lemma 1.
