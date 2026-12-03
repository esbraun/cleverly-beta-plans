# X130 Part D sources (remaining families)

Read first-hand on 2026-12-03 by the local reading thread, for the Part D plan, except where a
section says a source was not read. Statements without a tag are those of the source named.
**[derivation]** marks the reading thread's own reasoning, which the Part D plan review should
check.

## Summary

- **Continuous-time survival remainder.** Obtained, with its product structure and rate lemma
  (Section 1).
- **Díaz et al., mediation with intermediate confounders.** The paper is in **Biometrika**, not
  JRSS-B. The supplement's remainder theorem is typeset wrong. A 2024 correction fixes it, and the
  corrected form agrees with exact enumeration (Section 2).
- **Hejazi et al. (2023).** The stated rate conditions omit one product, and the supplement's
  exponential-tilt remainder has two typeset errors **[derivation]**, checked by enumeration
  (Section 3).
- **Sampling designs.** None of the sources read gives a subsampling theory. What a valid thinning
  of design units needs is derived from their sampling models (Section 4).

## What was read

| source | version read | page numbers cited | not read |
| --- | --- | --- | --- |
| Rytgaard, Eriksson and van der Laan, "Estimation of time-specific intervention effects on continuously distributed time-to-event outcomes by targeted maximum likelihood estimation", Biometrics 79(4), 3038-3049, DOI 10.1111/biom.13856 | published article (md5 `c78e81fd...`) and Supporting Information, 34 pp (md5 `f3f2da07...`), both from the publisher; arXiv 2106.11009v1 (md5 `57e7bc6c...`), which has no supplement | printed journal pages; printed supplement pages | supplement parts not cited below were not checked |
| Rytgaard and van der Laan, "One-step TMLE for targeting cause-specific absolute risks and survival curves" | arXiv 2107.01537v2, 2 Sep 2021 (md5 `68c1632b...`) | arXiv pages, only for how it cites the above | - |
| Díaz, Hejazi, Rudolph and van der Laan, "Nonparametric efficient causal mediation with intermediate confounders", Biometrika 108(3), 627-641, DOI 10.1093/biomet/asaa085 | published supplementary data, 11 pp (md5 `a1e357e8...`) | supplement pages | **the published main article (not open)** |
| Correction to the above, Biometrika 111(2), 723-726 (2024), DOI 10.1093/biomet/asae009 | publisher PDF (md5 `ce26dc76...`) | printed | - |
| Hejazi, Rudolph, van der Laan and Díaz (2023), Biostatistics 24(3), 686-707, DOI 10.1093/biostatistics/kxac002 | publisher PDF (md5 `936fa343...`), supplement (md5 `87ac8a61...`), arXiv 2009.06203v4 (md5 `952b7466...`) | printed journal pages; supplement pages | - |
| Hejazi, van der Laan, Janes, Gilbert and Benkeser (2021), two-phase sampling, Biometrics 77(4), 1241-1253 | author manuscript PMC8016405 (md5 `82c9b1a4...`) and its supplement (md5 `c739e7c8...`) | manuscript sections; supplement pages | typeset version |
| van der Laan (2008), Int J Biostat 4(1), Art. 17, DOI 10.2202/1557-4679.1114 | publisher PDF (md5 `4f71faff...`) | printed (PDF page minus 2) | - |
| Rose and van der Laan (2008), Int J Biostat 4(1), Art. 19 | publisher PDF (md5 `e681df13...`) | printed (PDF page minus 2) | - |
| Rose and van der Laan (2011), Int J Biostat 7(1), Art. 17, DOI 10.2202/1557-4679.1217 | publisher PDF (md5 `04507931...`) | printed (PDF page minus 2) | - |

Crossref lists no correction or update for Hejazi et al. (2023). Local copies are under
`cleverly-references\X130D`, `X5`, `X7`, `X6`, `X80` and `X91` on the Windows machine.

## 1. Rytgaard et al.: the continuous-time TMLE remainder

Rytgaard and van der Laan (2107.01537v2) state sup-norm conditions (i)-(iii) on p. 8, with
condition (iii) `sup_t |R_{2,t}(P*_n, P_0)| = o_P(n^{-1/2})`, and Remark 5 (pp. 8-9) says that (iii)
follows from the double-robustness structure, "see Rytgaard et al. (2021b, Supplementary
Material)". Their reference 2021b is arXiv 2106.11009. That arXiv version has no supplement; the
supplement is the Supporting Information of the Biometrics article.

Notation: `L` baseline covariates with density `mu_0`, `pi(a | l)` the treatment mechanism,
`pi^int` the intervention density, `S^c` the censoring survival function, `lambda_j` and
`Lambda_j` the cause-specific hazards, `S` the event-free survival, `F_1` the absolute risk of
cause 1, `tau` the horizon.

### 1.1 Definition and influence function

- Remainder, main eq. (15), p. 3044, and supplement III.1:
  `R(P, P_0) = Psi^{pi int}_tau(P) - Psi^{pi int}_tau(P_0) + P_0 D^{pi int}_tau(P)`.
- Efficient influence function, eqs. (4) and (5), p. 3041. The weight for cause 1 is
  `(pi^int / pi) (1 / S^c(t-)) (1 - (F_1(tau) - F_1(t)) / S(t))`, and for `j != 1` it is
  `(pi^int / pi) (1 / S^c(t-)) (-(F_1(tau) - F_1(t)) / S(t))`.

### 1.2 Exact remainder statements

**Survival** (one event type), supplement Part IV, p. 14:

```text
R = - int_L sum_a int_0^tau { pi_0(a|l) S_0^c(s-|a,l) / (pi(a|l) S^c(s-|a,l)) - 1 }
      S_0(s-|a,l) S(tau|a,l) / S(s|a,l) { Lambda(ds|a,l) - Lambda_0(ds|a,l) }
      pi^int(a|l) mu_0(l) dnu(l)
```

It is derived with the Duhamel equation (Gill 1994, p. 36) and allows jumps.

**Competing risks**, supplement Part V, p. 21; the same expression is in the main article,
pp. 3044-3045. With `ratio = (pi_0 / pi) (S_0^c(s-) / S^c(s-))` and `S`, `F_1` taken under `P`:

```text
R =   int sum_a int_0^tau S_0(s-) {ratio - 1} {1 - (F_1(tau) - F_1(s)) / S(s)}
        (Lambda_{0,1} - Lambda_1)(ds) pi^int mu_0 dnu
    - sum_{l != 1} int sum_a int_0^tau S_0(s-) {ratio - 1} {(F_1(tau) - F_1(s)) / S(s)}
        (Lambda_{0,l} - Lambda_l)(ds) pi^int mu_0 dnu
```

**[derivation]** With one cause this reduces to the survival form.

- Double robustness, p. 3045: `R = 0` if `pi` and `S^c` are correct on `(0, tau)`, or if all
  `lambda_j` are correct.

### 1.3 Conditions and rates

- Assumptions, p. 3041. A1: the nuisances are cadlag with finite sectional variation norm and `L`
  has bounded support. A2: `S^c(tau- | a, L) pi(a | L) > eta > 0` and `S(tau | A, L) > eta' > 0`.
- Theorem 1, p. 3042: under A1 and A2, with highly adaptive lasso nuisances, the estimator is
  asymptotically linear with influence function equal to the efficient one. Proof: supplement
  Part III, pp. 6-8, by (i) `R = o_P(n^{-1/2})` and (ii) a Donsker class with L2 consistency.
- Lemma 1, p. 3045: with `G(t | a, l) = S^c(t- | a, l) pi(a | l)`, `R(P*_n, P_0) = o_P(n^{-1/2})`
  when both `G_0` and `lambda_0` are estimated faster than `o_P(n^{-1/4})` in
  `L2(pi^int x mu_0 x rho)`, `rho` Lebesgue measure on `[0, tau]`. It is achieved with HAL.
- Proof, supplement VI.4, p. 31, bound (VI.16):
  `|R| <= eta'^{-1} eta^{-1} sum_{l=1}^J ||G_0 - G|| ||lambda_{0,l} - lambda_l||`.
  Two slips: the first inequality of (VI.16) lacks absolute values inside the integral, and the
  closing text names `L2(pi_0 x mu_0 x rho)` where the display and Lemma 1 use `pi^int`.
- arXiv v1, Section 4.2, p. 6 (survival only): same sign, with bound
  `eta^{-1} ||G_0 - G|| ||lambda_0 - lambda||` (it uses `S(tau) / S(t) <= 1`).

**A printed stopping rule is wrong.** Main p. 3042 stops at
`s_n = sqrt( P_n D(P_n)^2 / (n^{-1/2} log n) )`; arXiv v1 prints
`s_n = sigma_n / (n^{-1/2} log n)`. Both grow with `n`, which contradicts the requirement
`s_n = o_P(n^{-1/2})`. **[derivation]** The intended rule is evidently
`sigma_n / (n^{1/2} log n)`.

**[derivation]** Remark 5's uniform condition: at a horizon `t <= tau` the weights stay bounded by
`eta'^{-1}` and the integrals run over `[0, t]`, inside `[0, tau]`, with absolute integrands. So the
Cauchy-Schwarz bound holds uniformly in `t`, with norms taken at the targeted fit.

## 2. Díaz et al.: mediation with intermediate confounders

Notation of that paper: `g(a | w)` treatment, `q(z | a, w)` the intermediate confounder `Z`,
`r(z | a, m, w)`, `h(a | m, w)`, `b(a, z, m, w)` the outcome regression, `u`, `v` its two further
regressions, `kappa = q(z|a') h(a*|m) / {r(z|a',m) h(a'|m)}`. A subscript 1 marks the limit of an
estimator. The published main article was not read.

### 2.1 The published supplement

- **Theorem 4** (p. 2) is **weak convergence of the TMLE** for binary `Z`. It says "Assume (i) and
  (ii) as in Theorem 6 with eta-hat replaced by eta-tilde", and its proof (S5, p. 5) says "As in the
  proof of Theorem 6". Theorem 6 is the one-step theorem for high-dimensional `Z` (S7, p. 8).
  **[derivation]** The intended reference is evidently the main article's Theorem 2, corrected
  below. The correction notice does not mention Theorem 4.
- TMLE steps, S1, pp. 1-2: `H_Y = 1{A=a'} c* / g(a*|W)` and
  `H_Z = 1{A=a'} {u(1,A,W) - u(0,A,W)} / g(a'|W)`; two logistic tilts with no intercept; iterate
  until the score equations are solved to `{sqrt(n) log n}^{-1}` times their standard deviation;
  pseudo-outcome `sum_z b(a',z,M,W) q(z|a',W)`; then a third tilt with
  `H_M = 1{A=a*} / g(A|W)`.
- **Theorem 5, "multiple robustness of the EIF"** (S6, pp. 5-6) is the remainder, and it is
  **typeset wrong**, as in the arXiv supplement (its Theorem 4). The printed terms are
  `int {v1 - v}{1 - g(a*)/g1(a*)}`; `int g(a')/g1(a*) {kappa1 - kappa}{b - b1} p(m,z|a')`;
  `int g(a')/g1(a*) {u - u1}{q1 - q}` (wrong weight); and
  `int g(a')/g1(a*) kappa {b1 - b}{q1 - q} p(m|z,a')`. A product of the errors in `g` and `q` is
  missing. The proof's eq. (S7), p. 6, carries the weight `g(a')/g1(a*)` on `u1 {q - q1}`.

### 2.2 The 2024 correction

- p. 723: the weight in (S7) should be `g(a')/g1(a')`. The corrected Theorem 5, each term
  integrated against `dP_W dnu(m,z)`:

```text
  int {v1(a*) - v(a*)} {1 - g(a*)/g1(a*)}
+ int g(a')/g1(a*) {kappa1 - kappa} {b - b1} p(m,z|a')
+ int {g(a*)/g1(a*) - 1} b1(a',z,m) p(m|a*) {q1 - q}
+ int {g(a')/g1(a') - 1} u1(z,a') {q - q1}
+ int {u - u1} {q1 - q}
+ int {b1 - b} {q1 - q} p(m|a*)
```

  The notice writes `dnu(m,z)` on terms free of `m` too, and (C1), p. 725, prints a doubled
  `nu(m,z)`.
- Corrected Lemma 2, p. 724: robustness holds if (i) `v1 = v` and either `(q1,h1,r1) = (q,h,r)` or
  `(b1,q1) = (b,q)`; or (ii) `g1 = g` and one of `(q1,h1,r1) = (q,h,r)`, `(b1,q1) = (b,q)`,
  `(b1,u1) = (b,u)`. The original lemma claimed consistency whenever `v`, `b` and `u` are
  consistent; the correction withdraws that.
- Corrected Theorem 2, p. 724: positivity for the true **and estimated** `g(a*|W)`,
  `r(Z|a',M,W)`, `h(a'|M,W)`, and the rate

  `||g-g0|| {||v-v0|| + ||q-q0||} + ||b-b0|| {||q-q0|| + ||h-h0|| + ||r-r0||} + ||u-u0|| ||q-q0|| = o_P(n^{-1/2})`

  (here estimate minus truth). The product `||g-g0|| ||q-q0||` is new.
- Corrected Lemma 5 and Theorem 6 (high-dimensional `Z`), pp. 724-725. Theorem 6's rate
  `||g-g0|| {||v-v0|| + ||q-q0||} + ||b-b0|| ||r-r0|| + ||u-u0|| ||q-q0|| +` is printed with a stray
  final `+`. Proof, (C1)-(C12), pp. 725-726.
- The corrected statements appear only in the notice. Cite it with the article.

**[derivation], checked.** The corrected Theorem 5 matches cleverly's corrected closed form
algebraically (with `u = int b p(m|a*)`, and using
`g(a') kappa p(m,z|a') = g(a*) q(z|a') p(m|a*)`), and it matches exact enumeration on cleverly's
discrete mediation law: over 64 misspecification configurations and three parameter blocks the largest
`|correction - enumeration|` is `1.4e-16`, against `7.5e-3` for the typeset form. In the `g` plus
`q` configuration, block `(1,0)`: enumeration and correction `-2.7306e-3`, typeset `+8.4976e-4`.
Script: `part-d-checks/diaz_correction.py`.

## 3. Hejazi et al. (2023): stochastic and incremental effects with intermediate confounders

Notation of that paper: `Z` is the mediator and `L` the intermediate confounder (the letters are
swapped relative to Section 2). `m(a,z,l,w)` is the outcome regression, `g(a|w)` treatment,
`e(a|z,w)`, `b(l|a,w)` and `d(l|z,a,w)`.

| paper | cleverly (`tests/discrete_law_mediation.py`) |
| --- | --- |
| `m` outcome regression | `b` |
| `L` intermediate confounder | `z` |
| `Z` mediator | `m` |
| `b(l\|a,w)` | `q` |
| `d(l\|z,a,w)` | `r` |
| `e(a\|z,w)` | `h` |
| `q(a,w) = int u(z,a,w) dP(z\|w)` | `q2` |

The paper's effects are signed natural minus intervention.

### 3.1 Influence function and robustness

- Auxiliary regressions, eq. (3.8), p. 694: `u(z,a,w) = int m dP(l|a,w)`,
  `v(l,a,w) = int m dP(z|a,w)`, `s(l,a,w) = int m dP(z|w)`, and `ubar`, `vbar`, `sbar` their means.
- Theorem 3.1, p. 695: `H1 = (g_delta/g) p(z|a,w) / p(z|a,l,w)`,
  `H2 = (g_delta/g) p(z|w) / p(z|a,l,w)`; the `(Z, L)` score of `S1` is
  `(g_delta/g) [v - vbar + u - ubar]`, and of `S2` is `(g_delta/g) {s - sbar}`. Treatment
  components: Lemma 3.2 (modified treatment policies, MTP) and Lemma 3.3 (exponential tilt), p. 695;
  Lemma 3.4 (binary incremental propensity score) and Lemma 3.5 (low-dimensional `L`), p. 696.
- Table 1, p. 697, correct limits per condition: 1 `m,g,b`; 2 `m,g,v,s`; 3 `g,b,d,e`;
  4 `g,ubar,v,d,e`; 5 `m,b,ubar,q`; 6 `m,ubar,v,s,q`. Lemma 3.6 (MTP), p. 697, prints "one of the
  following conditions hold:" with no list (presumably Table 1). Lemma 3.7 (tilt), p. 698: any of
  Conditions 1-4, so `g` must be correct; the text says a rate of `n^{-1/4}` for `g` suffices.

### 3.2 Rate conditions as printed

Theorem 4.1 (one-step), pp. 698-699, and Theorem 4.2 (TMLE), p. 700:

- C1: the true and estimated influence functions are bounded.
- C2, three conditions, each `o_P(n^{-1/2})`: `||m^-m|| {||g^-g|| + ||e^-e|| + ||d^-d||}`;
  `||g^-g|| {||ubar^-ubar|| + ||q^-q||}`; `||b^-b|| {||v^-v|| + ||s^-s||}`.
- C3: a piecewise smooth invertible MTP.
- C4: an exponential tilt, and `P { int (g^-g) dkappa }^2 = o_P(n^{-1/2})`.

The conclusion needs C1, C2 and one of C3 or C4.

**[derivation]** C4 as printed (the same in arXiv v4, p. 11) is empty: `g^` and `g` are both
densities in `a`, so `int (g^ - g) dkappa = 0` identically. The remainder terms in `g` alone are the
`(c1 - c)` terms below. They are products of two integrals of `g^ - g`, against `exp(delta a)` and
against `exp(delta a)` times a pseudo-regression, so `||g^-g||^2 = o_P(n^{-1/2})` suffices for them.
That matches the `n^{-1/4}` rate in the text on p. 698.

### 3.3 The remainder, and two typeset errors

Supplement Lemma S1 (MTP, pp. 7-8) and Lemma S2 (exponential tilt, p. 9); arXiv v4's supplement
(p. 9, PDF page 26) is identical. With a subscript 1 for limits, `c(w) = {int exp(delta a) g
dkappa}^{-1}`, and integration over `w` implied, Lemma S2 prints:

```text
psi1 = int (g d/(g1 d1) - 1)(m - m1) b1 r g_d1  - int (g/g1 - 1)(ubar1 - ubar) g_d1
       + int (g/g1 - 1)(m1 - m) b1 r g_d1       - int (g/g1)(b1 - b)(v1 - v) g_d1
       + int (ubar1 - ubar)(g_d1 - g_d)
       - int (c1 - c)^2 {int exp(delta a) g1 ubar1} {int exp(delta a) g}
       + int (c1 - c) int exp(delta a) ubar1 (g - g1)

psi2 = int (e d/(e1 d1) - 1)(m - m1) b1 h g_d1  + int (g/g1)(b1 - b)(s1 - s) g_d1
       - int (q1 - q)(g_d1 - g_d)
       + the two (c1 - c) terms with q1 in place of ubar1
```

Here `g_d` is the tilted density, `r = p(z|a,w)` and `h = p(z|w)`.

**[derivation], checked by exact enumeration** (64 misspecification configurations, tilts
`delta` of 0.5 and 2 among the blocks; script `part-d-checks/hejazi_lemma_s2.py`):

1. In `psi1`, the fifth term must be **`- int (ubar1 - ubar)(g_d1 - g_d)`**. Lemma S1 already has
   the minus sign, and the algebra of S2's own proof gives it. Largest error: typeset `7.4e-3`,
   corrected `1.4e-16`.
2. In `psi2`, the `(g/g1)(b1 - b)(s1 - s)` term must be **negative**, and a term
   **`- int (g/g1 - 1)(b1 - b) s g_d1`** is missing. Together they are
   `- int {(g/g1) s1 - s}(b1 - b) g_d1`. The same applies to Lemma S1's `psi2`, to which S2's proof
   is "analogous". Largest error: typeset `1.1e-2`, sign fixed only `1.0e-3`, both fixed `7.2e-17`.

**[derivation] Consequences.**

- C2 needs **`||g^-g|| ||b^-b|| = o_P(n^{-1/2})`** as well (`b` is the intermediate-confounder
  density, cleverly's `q`). It is the same product the Díaz correction added. C2 as printed covers
  it only in special cases, such as every nuisance converging at `n^{-1/4}`.
- Lemma 3.7 (tilt) is unaffected, because it requires `g1 = g`.
- Under an MTP, Condition 6 of Table 1 (`g` and `b` wrong) leaves
  `- int (g/g1 - 1)(b1 - b) s g_d1` in `psi2`, so that robustness claim fails. This case was derived
  but **not enumerated**.
- Both `psi_D = theta_{1,0} - theta_{2,delta}` and the indirect effect involve `psi2`.

## 4. Sampling designs: what a valid thinning needs

### 4.1 What the sources assume

- Hejazi et al. (2021), two-phase. Section 2.1: `n` i.i.d. full-data units. Section 2.3:
  `O = (W, C, CA, Y)` i.i.d., `g_{0,C}(y,w) = P(C=1 | Y,W)`, and eq. (3)
  `D = C/g_{0,C} D^F - (C/g_{0,C} - 1) G_0`, `G_0 = E[D^F | C=1, Y, W]`. Section 3.1: the phase-two
  weighted empirical law of `(A, W)`, with `g_C` fitted on the whole sample. Section 3.2.2: the TMLE
  tilts `g_C` with covariate `G_n / g_{n,C}`; the reweighted estimator needs weights that are known
  or estimated at a parametric rate. Theorem 1 (Section 3.2.3), conditions in supplement pp. 3-4:
  C1 the influence-function equation is solved; C2 `g_{0,C}, g_{n,C} > zeta`; C3 `||G_n - G_0||` and
  `||g_{n,C} - g_{0,C}||` are `o_P(n^{-1/4})`; C4 the full-data remainder is `o_P(n^{-1/2})`; C5 L2
  consistency of `D`; C6 Donsker. The remainder is
  `R2 = R2^F + E[(g_{n,C} - g_{0,C}) / g_{n,C} (G_n - G_0)]`.
- Rose and van der Laan (2011), Section 3, p. 3: a random sample from the target population with
  `V` on each unit; phase-two selection may depend on `V`; `n` i.i.d. `O = (V, Delta, Delta X)`;
  missing at random, `g_Delta(delta | X) = g_Delta(delta | V)`, known or estimated.
- van der Laan (2008), case-control. Designs I and II, pp. 3-4: the experimental unit is the
  cluster of one case and `J` controls, `n` i.i.d. clusters; controls may be dependent if their
  marginal laws are right; in design II (matched), controls are drawn from the law given `Y = 0` and
  the case's matching value `M_1`. Extensions, p. 4: `J` may be random if the marginal laws given
  `J = j` do not depend on `j`; uncoupled case and control sets weight a case by `q_0` and a control
  by `(1 - q_0) / Jbar`; the model is sampling with replacement (a population large relative to
  `n`). pp. 4-5: `q_0` and `qbar_0(m) = q_0 q_0(0|m) / q_0(1|m)`, or a known `r_0(m)` with `qbar_0`
  estimated. Definition 1 and Theorem 1, p. 10: weights `q_0` for the case and `qbar_0(M_1) / J` for
  each control (design I: `qbar_0 = 1 - q_0`). Appendix, pp. 39-40: with `q_0` estimated from an
  independent sample the variance is `Sigma + sigma^2 a_0 a_0'`,
  `a_0 = -(d/dpsi H_0)^{-1} P_0 (D_1 - D_0)`.
- Rose and van der Laan (2008), p. 4, describes uncoupled sampling, with `J = n_controls / n_cases`
  used in practice; Section 3.2.6, pp. 9-10, variance `(1/n) sum D_{q0}^2` over the `n` case
  clusters.

### 4.2 Valid thinning **[derivation]**

None of these papers studies subsampling. Everything below is the reading thread's reasoning from
their sampling models, for the plan to adopt or reject.

1. **Two-phase.** The unit is the cohort member, including those with `C = 0`. Keeping units with a
   probability independent of all data gives i.i.d. draws from the same law, so `g_C`, `G_0` and `D`
   are unchanged, and a reference of `sigma^2 (1/m - 1/n)` at the realized count `m` has the same
   standing as for i.i.d. fits. A fitted `g_C` is refitted on the thinned cohort; a declared one is
   unchanged. Thinning only the phase-two rows, or only the others, changes the sampling law, and
   dropping rows with `C = 0` also changes the law of `V`. A second phase of fixed size drawn without
   replacement is not covered by these sources. Each share needs enough phase-two units in every
   stratum that positivity depends on.
2. **Case-control, design I (unmatched).** Take a uniform random subset **within each outcome
   stratum**, independent of covariates, and compute the weights from the kept counts
   (`J = n_controls,s / n_cases,s`). The matching reference is per stratum:
   `Var(theta_s - theta_n)` is about
   `q_0^2 V_1 (1/m_1 - 1/n_1) + (1 - q_0)^2 V_0 (1/m_0 - 1/n_0)`, with `V_1`, `V_0` the variances of
   the unweighted influence contribution among cases and controls. Thinning rows without regard to
   outcome is valid only conditionally on the realized counts.
3. **Case-control, design II (matched).** Keep or drop **whole matched sets**; the external
   `q_0(1 | m)` is unchanged and the reference counts sets. Thinning within sets changes `J` and can
   leave a set with no control.
4. **Prevalence estimated from an independent sample.** The term `sigma^2 a_0 a_0'` does not shrink
   with the share, and both the subsample and the full estimate use the same estimate of `q_0`, so it
   cancels in their difference to first order. The ladder's reference should leave it out.
5. **Drift's share refits** should draw their keys over the same design units: cohort members,
   outcome-stratified rows, or matched sets, and whole clusters when the fit is clustered. This is
   the analogue of Part B's global unit keys.

## What the Part D plan can rely on

- `continuous_survival`: the exact remainder of Section 1.2 and the product bound of Section 1.3.
  Cite the Biometrics article and its Supporting Information, and do not copy the printed stopping
  rule.
- `mediation` (intermediate confounders): cite the correction for the remainder, robustness cases
  and rates. Do not cite the supplement's Theorem 5 as printed.
- Incremental and stochastic mediation: add `||g^-g|| ||b^-b||` (paper's `b`, cleverly's `q`) to
  Theorem 4.1's rates, replace C4 by `||g^-g||^2 = o_P(n^{-1/2})`, and do not rely on Lemma S1 or S2
  as typeset. These are derivations and need the plan review's check.
- Sampling designs: Section 4.2 is a derivation only. A ladder or drift refit on a two-phase or
  case-control fit needs its own review and an exactness witness.

## Outside this row

**[derivation]** Two documentation statements in cleverly (origin/main `628f4134`) are affected. The
reading thread changed neither.

- `docs/references.md` says the Biometrika correction "was not read". It has now been read, and it
  agrees with cleverly's corrected remainder.
- `docs/technical-reference/mediation.md`, "Robustness and rate conditions" for the incremental
  effects, rests the interval on Theorem 4.1's product rates and C4. In cleverly's letters it should
  also list `||g^-g|| ||q^-q||`, which the static-effects section already lists. Its description of
  C4 does not match the printed condition (Section 3.2).

## Not read

- The published main article of Díaz et al. (2021) (Biometrika, not open). Its theorem numbers and
  the definitions of `c` and `c*` are therefore not cited from it.
- The typeset version of Hejazi et al. (2021).
- Gill (1994), cited by Rytgaard et al. for the Duhamel equation.
