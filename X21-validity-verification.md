# X21 validity verification: is the Theorem 1 curve the influence curve of AdaptiveIPTW?

Verifier: independent scientific check, 2026-10-07. Scope: finding N2 of `X21-plan-review-rev33.md`,
the rev3.3 orchestrator decision on N2, the reviewers' probes `_x21_rev33_review_probe.py` and
`_x21_rev34_lawm_probe.py` with their logs, and the C3 gloss in `X21-plan.md` 1.2.

Artifacts beside this file:

| file | what |
| --- | --- |
| `_x21_validity_sim.py`, `_x21_validity_sim.log` | my simulation (own code, not the reviewers'), 463 s on 4 processes, under 1 GB |
| `_x21_validity_pdcheck.py`, `_x21_validity_pdcheck.log` | independent exact-quadrature check of one reviewer number (PD `always`, 1.060) |
| `_x21_verify_src/` | the open sources I downloaded (Benkeser et al. 2017 full-text XML and supplement from Europe PMC, Ertefaie et al. arXiv, Benkeser-Cai-van der Laan arXiv, Williamson et al. 2014 XML, equation images) |

## Verdict

**The claim is correct.** Two refinements, neither of which weakens it:

1. The exact condition is a *linear* functional of `g_n - g_0`, not a product. WP302's second C3
   term equals, identically, `P_0[(Q_0 - Qr_0)(g_0 - g_n)/g_0]` (section 2, step 3). No rate on
   `g_n` makes a linear term `o_P(n^-1/2)`. H1 (`Q_0 = Qr_0`) and H2 (`g_n` a function of `g_0`)
   are the sufficient conditions that can be guaranteed by design. For a parametric `g` the exact
   condition is `c = E[(Q_0 - Qr_0)(1 - g_0) X] = 0`. That can hold by accident, so "only when H1 or
   H2" is slightly too strong as mathematics but right as a shipping rule.
2. **Saturated discrete fits are not H2.** A saturated fit is a function of `W`, not of `g_0`. If
   `g_0` ties across cells with different `Q_0`, the Theorem 1 SE is conservative (the saturated
   IPTW is then efficient). If `g_0` is injective over the cells, H1 holds instead. Either way the
   user cannot verify which case applies, because `g_0` is unknown.

The reviewers' numbers reproduce where I checked them. My own law and code give the same
behaviour: a correctly specified GLM `g` gives SE/SD 1.08 to 1.11 against a predicted 1.114, with
coverage 0.96 to 0.97. A level-set-breaking `n^-1/3` perturbation gives bias/SD -0.61, -0.83,
-1.04, -1.25 at n = 1,000 to 64,000 against a predicted -0.66 to -1.33, and coverage falls from
0.93 to 0.82. Controls behave: a known `g` and an H1 law are calibrated, and a level-set-preserving
perturbation adds no bias.

**Consequence for the orchestrator rule.** The planned arm keys are affected, not only regime keys
(law M arm 0: predicted 1.033, `_x21_rev34_lawm_probe.log`; my law L1 is an arm key). The rev3.3
decision says to stop and report before further revision in that case. This verification confirms
that trigger.

**Collateral finding, shipped code.** The same term, with the same conditioning on
`(g_n(W), g_0(W))`, is `R_{3,n}` in the shipped DRTMLE contract
(`docs/technical-reference/dr-tmle/theorem.md:230-235`). AdaptiveIPTW is the special case of that
term with the misspecified outcome regression equal to 0. I did not simulate DRTMLE. See section 6.

## 1. Literature

| source | access | what it says on this point |
| --- | --- | --- |
| van der Laan, UC Berkeley WP 302, "Statistical Inference when using Data Adaptive Estimators of Nuisance Parameters", Nov 2012 (`_x21_src/wp302.txt`) | open (bepress) | Theorem 1 (pp. 5-6) states the condition explicitly: "Define `Qr_{0,n} = E_0(Y \| A = 1, g_0(W), g_n(W))`" and assume `P_0(Qr_{0,n} - Qr_0)(g_0 - g_n)/g_0 = o_P(1/sqrt n)`. The gloss (p. 6): "The second and third condition again require that `g_n` converges to `g_0` at fast enough rate `o(n^-1/4)` so that the products of the two terms is `o_P(1/sqrt n)`." Section 2.1 (p. 7) then claims that with a correctly specified parametric model in the library "all the consistency and second order term conditions for the IPTW-estimator using a targeted `g*_n` ... hold". The same section states that the *untargeted* parametric IPTW has influence curve `D(g_0) - psi_0 - Pi(D \| T_g)`, the projection result. The theorem as stated is correct. The gloss and the Section 2.1 claim are false when `Q_0 != Qr_0` |
| van der Laan (2014), *Int. J. Biostat.* 10(1):29-57, doi:10.1515/ijb-2012-0038, the published version | **paywalled**. Europe PMC record PMID 24516006: "Subscription required", no PMC copy. Crossref lists no license. The publisher page refused the fetch (HTTP 405). I did not read it | The published abstract (Europe PMC metadata) matches WP302's abstract in substance. **I could not compare the theorem, the gloss, or the locators.** One piece of indirect evidence says the published text may differ: Ertefaie et al. (below) cite van der Laan (2014) for the targeted IPW's "issues of irregularity", and WP302 contains no discussion of regularity (grep of `wp302.txt`). Someone with journal access must read the published Theorem 1 and Section 2.1 before the contract cites them. Until then the contract can only cite WP302 with WP302's locators, and must say so |
| Benkeser, Carone, van der Laan & Gilbert (2017), *Biometrika* 104:863-880, PMC5793673, with its supplement | open (Europe PMC full-text XML and supplementary zip) | **No IPTW discussion** in the main text or the supplement. The supplement contains additional simulations only. Appendix A has the same structure for the DR-TMLE. It defines `g_{0n,r}(Q_n, Q_0, g) = E_{P_0}{A \| Q_n, Q_0, g}`, conditioning on both the estimated and the true outcome regression. It then states: "If, for example, each of ... is `o_P(n^-1/4)` in the `L_2`-norm, then [the remainders] are `o_P(n^-1/2)`." Appendix B uses `g_{1,0n,r}(Q_n, Q_0) = E{A \| Q_n(W), Q_0(W)}`, which conditions the same way. Its extra targeting needs an outcome regression, so it is not available to an IPTW |
| drtmle 1.1.2 (`_x21_src/drtmle-*`): `R/adaptive_iptw.R`, `vignettes/using_drtmle.Rmd` l. 1296-1324 | open (CRAN tarball, GitHub) | The vignette says van der Laan (2014) "showed" that the IPTW based on `g*_n` "has an asymptotic normal distribution with an estimable variance". It states no condition. `cov.t` is `cov(DnoStar - DngoStar)/n`, which is the Theorem 1 curve. The GitHub tracker has no validity issue (only #18, stabilized weights). **Pairing with drtmle reproduces the same curve and cannot detect this** |
| Benkeser, Cai & van der Laan, "A nonparametric super-efficient estimator of the average treatment effect", arXiv:1901.05056v1, Appendix F | open (arXiv) | The same research group faces the mirror-image term, `G_0(. \| Q_n, Q_0)` against `G_0(. \| Q_n)`, and makes the missing step an **explicit assumption**. Condition (v) requires a uniformly bounded derivative of `pr(A = 1 \| Q_n(W) = u, Q_0(W) = v)` in `v`. Lemma 1 then gives `‖f_{0\|n0} - f_{0\|n}‖ <= C ‖X_n - X_0‖`. The text calls (v) "a technical condition needed to bound the convergence rate ... essentially a smoothness assumption", and "not necessary ... We leave exploration of these conditions to future work". For an estimator error `delta_n h` with `h` informative about the outcome, that derivative is of order `1/delta_n`. So (v) fails in exactly the reviewers' case. This is the open-literature form of the condition the WP302 gloss omits. I did not check the published version of this paper |
| Ertefaie, Hejazi & van der Laan, "Nonparametric inverse probability weighted estimators based on the highly adaptive lasso", arXiv:2005.11303v2 (journal version in *Biometrics*, listed in PMC as 2022; I read the arXiv text) | open (arXiv) | p. 2: "van der Laan (2014) proposed the targeted inverse probability weighted estimator ... While the targeted estimator is asymptotically linear, it has been shown to suffer from issues of irregularity (van der Laan, 2014)." Its Lemma 1, Assumption 2 and Theorem 1 (pp. 4-5) make IPW asymptotically linear with a flexible `g` only when `g_n` solves the score along the **full** `Q_0(1, W)/G_0`, not along `Qr_0/g_0`. That is the term targeting on `Qr` leaves open |
| Williamson, Forbes & White (2014), *Stat. Med.*, doi:10.1002/sim.5991, PMC4285308, Section 3.3 | open (Europe PMC) | For plain IPTW with a parametric propensity score: "sandwich variances ... do not allow for the estimation of the propensity score; they are typically conservative, sometimes greatly so." The naive estimator "will result in very high coverages for confidence intervals" |
| erratum search | web search | No erratum or correction to the 2014 paper was found |

Standard results cited from knowledge only, **not read in this verification**: van der Laan &
Robins (2003), *Unified Methods*, Theorem 1.3 (an estimating function unbiased over a parametric
nuisance model has influence curve `D - Pi(D | T_g)`); Henmi & Eguchi (2004, *Biometrika* 91,
929-941); Lunceford & Davidian (2004, *Stat. Med.* 23, 2937-2960); Hirano, Imbens & Ridder (2003,
*Econometrica* 71, 1161-1189). Their locators need checking before any of them is cited.

## 2. Mathematics (independent derivation)

Notation: binary key `A`, `g_0 = P(A = 1 | W)`, `Q_0 = E(Y | A = 1, W)`, `Qr_0 = E(Q_0 | g_0(W))`,
`H_0 = Qr_0/g_0`. The estimator is `psi*_n = P_n A Y/g*_n`, where `g*_n` solves
`P_n H_n (A - g*_n) = 0`.

**Step 1 (plug-in bias).** For any fixed function `g`, `P_0 D(g) - psi_0 = P_0[Q_0 (g_0 - g)/g]`.

**Step 2 (what the targeting removes).** Let `g*_n - g_0 = Delta_n`. Linearize the score equation
and the bias at `g_0`. The `Qr_0` part of `Q_0` cancels against the score:

```text
psi*_n - psi_0 = (P_n - P_0) IC_Th1  -  P_0[(Q_0 - Qr_0) Delta_n / g_0]
                 + O(‖Delta_n‖^2 + ‖Delta_n‖ ‖H_n - H_0‖) + empirical-process terms,
IC_Th1 = A Y/g_0 - psi_0 - H_0 (A - g_0).
```

The targeting removes only the `g_0`-measurable part of the first-order term. The rest,
`P_0[(Q_0 - Qr_0) Delta_n/g_0]`, is **linear** in `Delta_n`. It vanishes for a direction that is a
function of `g_0`, because `Q_0 - Qr_0` is orthogonal to every function of `g_0`.

**Step 3 (WP302's term is this linear term).** `(g_0 - g_n)/g_0` is a function of
`(g_0(W), g_n(W))`. So `P_0[Qr_{0,n} f] = P_0[Q_0 f]` for that `f`, and therefore, exactly:

```text
P_0[(Qr_{0,n} - Qr_0)(g_0 - g_n)/g_0] = P_0[(Q_0 - Qr_0)(g_0 - g_n)/g_0].
```

The gloss treats the left side as a product of two shrinking factors. The right side shows that it
is linear in `g_n - g_0`. For `logit g_n = logit g_0 + delta_n h`, it equals
`-delta_n E[(Q_0 - Qr_0)(1 - g_0) h] + O(delta_n^2)`. That is zero only if `h` carries no
information about `Q_0` beyond `g_0`. `Qr_{0,n}` does not converge to `Qr_0`: for every
`delta_n != 0` it equals `E[Q_0 | g_0, h]`. (The review says it tends to `Q_0 - Qr_0`. Strictly, the
limit is `E[Q_0 | g_0, h] - Qr_0`. Step 3 makes the difference immaterial.)

**Step 4 (parametric `g`: the projection).** For a logistic MLE with design `X`,
`Delta_n ~ g_0(1 - g_0) X'(beta_n - beta_0)` with `beta_n - beta_0 = I^-1 P_n S`, where
`S = X(A - g_0)` and `I = E[g_0(1 - g_0) X X']`. So:

```text
IC = IC_Th1 - c' I^-1 S,   c = E[(Q_0 - Qr_0)(1 - g_0) X].
```

A direct computation gives `Cov(IC_Th1, S) = E[(Q_0 - Qr_0)(1 - g_0) X] = c`. So `IC` is the
residual of `IC_Th1` after its `L_2` projection on the score space:
`Var(IC) = Var(IC_Th1) - c' I^-1 c <= Var(IC_Th1)`. **The Theorem 1 SE is conservative, with
equality if and only if `c = 0`.** The fluctuation step contributes nothing extra, because
`P_0[Q_0 H_0 (1 - g_0)] = P_0[H_0^2 g_0 (1 - g_0)]` cancels the `epsilon` term exactly. This
agrees with the reviewers' Part C formula and with `_x21_rev34_lawm_probe.py`.

Is this a standard known result? **Yes for the principle, no for this instance.** The principle is
the projection theorem for estimating functions with an estimated parametric nuisance. The
estimating function `A Y/g - psi - H(A - g)` has mean zero at every law whose mechanism is `g`, for
any `H`. So the theorem applies, and the influence curve is `IC_Th1 - Pi(IC_Th1 | T_g)`. WP302
Section 2.1 states that result for the untargeted IPTW. Williamson et al. (2014) Section 3.3 states
the conservative direction for plain IPTW. The "estimated propensity is more efficient than the
known one" paradox (Henmi & Eguchi 2004; Hirano, Imbens & Ridder 2003) is the same result. No source
I read states it for the *targeted* IPTW. That application is a direct one, not new theory.

Two conditions of the conservative direction:

- `Qr_n` must converge to `Qr_0`. A fixed `Qr` basis that misses `Qr_0` adds the first-order term
  `P_0[(H_0 - H_inf)(g_n - g_0)]`, already in the plan's C2 text, and that term has no sign.
- The parametric model must be correctly specified. Otherwise the estimator is inconsistent.

**Step 5 (saturated discrete `g`).** Project `IC_Th1` on all `f(W)(A - g_0)`. That gives
`IC = A Y/g_0 - psi_0 - (Q_0/g_0)(A - g_0)`, the efficient curve. When `g_0` ties across cells
with different `Q_0`, the Theorem 1 SE is conservative. When `g_0` is injective over the cells,
`Q_0` is a function of `g_0` (H1) and the curve is valid. Law MA (`TWO`) has distinct composites in
both arms (arm 0: 0.234, 0.094, 0.063; arm 1: 0.211, 0.141, 0.125), so it is an H1 law.

**Step 6 (flexible `g`).** A learner whose error has a deterministic component of order `r_n` in a
non-`g_0`-measurable direction gives bias of order `r_n`. With `r_n = n^-1/3`, the bias is of order
`n^(1/6)` SE, so coverage decays with `n`. A learner whose error is pure variance behaves like
step 4 instead, with a conservative SE. Neither case gives the Theorem 1 curve.

**H2 (known mechanism).** With `g_n = g_0`, `Qr_n` and `H_n` are functions of `g_0`, so `g*_n` is
too. Then `Qr_{0,n} = Qr_0` and the term is identically 0. Theorem 1 holds exactly. This needs the
**whole** mechanism of the key to be known. A known `g(a | W)` times an estimated response factor
(S4 with `delta=`) is an estimated composite, so it is not H2. Known-`g` regime keys (S9, S11) are
H2, because `g_d` and the S11 arm mechanisms are fixed maps of the known `g`.

## 3. Simulation (`_x21_validity_sim.py`)

**Estimator.** The drtmle 1.1.2 `adaptive_iptw` algorithm, re-implemented from `adaptive_iptw.R`
and `fluctuate.R`:

- `g_n` is truncated below at `tolg = 0.01`.
- `Qr` is a logistic GLM of `Y` on `(1, l, l^2, l^3)`, with `l = logit g`, among rows with `A = 1`.
- The fluctuation is `A ~ -1 + offset(trimLogit(g)) + Qr/g`, and `Qr` is refitted after each step.
- The loop stops when `|P_n Qr*/g*(A - g*)| <= 1/n`. I raised `maxIter` from drtmle's 2 to 25 so
  that the score equation is solved. Every replicate converged.
- The SE is `sd(curve)/sqrt(n)`, as drtmle's `cov.t` computes it. The one-step `iptw_os` is
  computed too.

**Laws.** `W1, W2 ~ N(0, 1)` iid and `g_0 = expit(0.6 W1 + 0.3 W2)`.

| law | `Q(1, W)` | H1? | `L2(Q - Qr)` | predicted Theorem 1 SD / true SD under the GLM |
| --- | --- | --- | --- | --- |
| L1 | `expit(-0.2 - 1.0 W1 + 2.0 W2)` | no | 0.329 | **1.1145** (0.7492 / 0.6722; efficient SD 0.6524) |
| L0 | `expit(0.1 + 1.5 (0.6 W1 + 0.3 W2))` | yes | 0 | 1.0000 |

The predictions use exact Gauss-Hermite quadrature on the rotated coordinates, so
`Qr_0 = E[Q | g_0]` is an exact inner sum.

**Learners**, all fitted on the same draw:

| learner | definition | role |
| --- | --- | --- |
| `known` | `g_0` | H2 control |
| `glm` | logistic MLE on `(1, W1, W2)`, correctly specified | part (a) |
| `lsb` | `glm` plus a logit offset `n^(-1/3) W2` | part (b): level-set breaking |
| `lsp` | `expit((1 + n^(-1/3)) x glm logit)` | control: preserves the fitted level sets |

For `glm`, the script also reports the **projected SE**: the residual of the Theorem 1 curve after
an empirical least-squares projection on the score columns `X(A - g_n)`.

The sample sizes are 1,000, 4,000 and 16,000 with R = 2,000, plus 64,000 with R = 500. The Monte
Carlo SE of coverage is about 0.005 at R = 2,000 and 0.010 at R = 500. The relative Monte Carlo SE
of the SE ratio is about 1.6% and 3.2%. The TMLE and one-step forms agree to the third decimal in
every cell, so only the TMLE form is shown below. The full output is in the log.

**(a) Correctly specified parametric `g`, law L1** (SE ratio = mean SE / empirical SD)

| n | `glm`: Theorem 1 SE ratio | `glm`: coverage | `glm`: projected SE ratio | `glm`: projected coverage | `known`: SE ratio | `known`: coverage |
| --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 1.084 | 0.963 | 0.973 | 0.942 | 0.975 | 0.944 |
| 4,000 | 1.093 | 0.968 | 0.981 | 0.949 | 0.978 | 0.942 |
| 16,000 | 1.112 | 0.969 | 0.998 | 0.948 | 1.009 | 0.950 |
| 64,000 (R = 500) | 1.102 | 0.972 | 0.988 | 0.948 | 0.977 | 0.960 |

The empirical `sqrt(n)` SD of `glm` is 0.673 to 0.686, which matches the predicted true SD of
0.672. The Theorem 1 curve's SD is 0.749. The known-`g` estimator is less efficient (0.742 to
0.767): this is the classic paradox. On the H1 law L0, `glm` is calibrated: SE ratios 0.994, 0.975,
1.015 and 0.975, coverage 0.944, 0.945, 0.958 and 0.932 (the last at R = 500).

**(b) Level-set-breaking `n^-1/3` perturbation**

| n | L1 `lsb`: bias/SD | L1 `lsb`: predicted | L1 `lsb`: coverage | L1 `lsp`: bias/SD | L0 `lsb`: bias/SD |
| --- | --- | --- | --- | --- | --- |
| 1,000 | -0.608 | -0.663 | 0.934 | -0.016 | +0.063 |
| 4,000 | -0.829 | -0.835 | 0.909 | -0.050 | +0.015 |
| 16,000 | -1.043 | -1.052 | 0.876 | -0.022 | +0.049 |
| 64,000 (R = 500) | -1.249 | -1.325 | 0.822 | +0.037 | +0.073 |

From n = 1,000 to 64,000 the bias/SD grows by a factor of 2.05. The `n^(1/6)` prediction is 2.0.
The prediction is the first-order term `-delta_n E[(Q - Qr)(1 - g) W2] sqrt(n)/SD`. Under H1 (L0)
the same perturbation produces no bias. A level-set-preserving perturbation (`lsp`) produces no
bias either. The first-order bias needs both `Q != Qr` and a level-set-breaking error.

**Reviewer number reproduced independently.** `_x21_validity_pdcheck.py` recomputes the PD
`always` arm by exact Gauss-Legendre quadrature over each `g_0` level-set pair, with separate code.
It gives SD 0.8032 / 0.7579 = **1.0599** and `psi_0` = 0.536965. The reviewers report 1.060 and
0.536965. I did not re-run the S11 key (1.238). Its formula is the one derived in section 2.

## 4. Assessment of each element of the claim

| claim | status |
| --- | --- |
| Theorem 1 needs `P_0(Qr_{0,n} - Qr_0)(g_0 - g_n)/g_0 = o_P(n^-1/2)`, with `Qr_{0,n} = E_0(Y \| A = 1, g_0, g_n)` | confirmed: WP302 pp. 5-6. Published locator unverified (paywalled) |
| the `o(n^-1/4)` gloss is false | confirmed. The term is linear in `g_n - g_0` (section 2, step 3). WP302 Section 2.1's parametric-`g` claim is false for the same reason |
| holds only under H1 or H2 | correct as a design rule. As mathematics, `c = 0` (orthogonality) also suffices. Saturated discrete fits are not H2 (section 2, step 5) |
| parametric `g`: the curve overstates the SE, so the interval is conservative | confirmed analytically (projection) and by simulation (1.08-1.11, coverage 0.96-0.97). Conditional on `Qr_n -> Qr_0` |
| slower learner: first-order bias | confirmed (bias/SD of order `n^(1/6)`, coverage 0.93 -> 0.82) |
| SE ratios 1.03 to 1.32 and coverage about 0.99 on the planned laws | the formula is confirmed and one value is reproduced exactly (PD `always`). The other values are law-specific and I did not re-run them |
| drtmle reports the same curve, so pairing cannot catch it | confirmed (`adaptive_iptw.R`, `cov.t`) |

## 5. Recommendation for AdaptiveIPTW

| option | theory | drtmle parity | verdict |
| --- | --- | --- | --- |
| point estimates only, for every estimated-mechanism key | consistent whenever `g_n` is. Root-n and asymptotically normal for a parametric `g` (with the projected curve), not root-n for a slow, biased learner | point estimates pair exactly | **adopt** as the default for every key whose mechanism is estimated, with a non-inferential status whose reason names the missing condition |
| intervals under H2: the whole mechanism of the key is known (S4 on complete data, and known-`g` S9/S11 keys) | Theorem 1 holds exactly: the C3 term is identically 0 | pairs, including SE, through drtmle's `gn=` argument | **adopt.** Calibration cells only here. A known `g` times an estimated response factor is not H2 |
| intervals under "saturated discrete fits" | not H2. Valid only under H1 (injective `g_0` over the cells), which the user cannot check | — | **reject** as a shipping condition. H1 laws such as MA can still serve as bias cells |
| Theorem 1 intervals labelled conservative, for a declared fixed-design parametric `g` | conservative only if the model is correct and `Qr_n -> Qr_0`. The degree is law-dependent (1.00 to 1.32 seen) | SE pairs, but pairing proves nothing | **not recommended.** It needs a new status and a new kind of study cell, and it gives the user an interval of unknown width inflation |
| change the variance to the projected curve, `IC_Th1 - Pi(IC_Th1 \| T_g)` (stacked M-estimation), for a declared fixed-design parametric `g`, in sample | standard step: the projection theorem applied to an estimating function unbiased over the parametric model. Calibrated in my simulation (0.97-1.00, coverage 0.942-0.949) | point estimates pair. The SE departs from drtmle as a declared difference | **viable follow-up row, not in X21.** It needs its own contract row, a witness, a Qr-basis-misspecification term (or a full stacked sandwich), and its own cells. It does not cover super learners or cross-fitting |
| the extra targeting of Benkeser et al. (2017) | applies to the DR-TMLE and needs an outcome regression. No source defines a `g`-only targeting that removes `P_0[(Q_0 - Qr_0)(g_n - g_0)/g_0]`, because that needs `Q_0` beyond `Qr_0` (Ertefaie et al. target `Q_0/G_0` with an undersmoothed HAL, which is a different estimator) | — | **reject** for X21 |
| drop intervals entirely | safe | point estimates only | **reject.** It discards the H2 case, which is valid and pairs |

**Recommended X21 scope.**

1. Every key reports its point estimate.
2. Intervals ship only for keys whose entire mechanism is known (H2). The status for every other
   key states the condition: "WP302 Theorem 1, second negligibility term; it is linear in
   `g_n - g_0` and holds only if `Q` is a function of `g` or `g_n` is a function of `g`."
3. Replace the C3 gloss with the exact condition and the step 3 identity. Record the gloss and the
   Section 2.1 parametric claim as WP302 defects, beside the sign defect.
4. Study design: calibration cells only on H2 keys. Truth cells for bias only on
   estimated-mechanism keys, on L1-type laws (`Q != Qr`) as well as H1 laws, so that a cell does
   not pass merely because the law hides the problem. Keep drtmle pairing on point estimates
   everywhere and on SE for H2 cells.
5. The contract must cite WP302, with the statement that the published *IJB* version was not
   available to check. Someone with journal access should read its Theorem 1, Section 2.1 and the
   irregularity discussion that Ertefaie et al. attribute to it, before the page ships.

## 6. Collateral finding for the orchestrator (shipped DRTMLE)

`docs/technical-reference/dr-tmle/theorem.md:228-235` lists
`R_{3,n} = P_0[{(Q̄_{0n,r} - Q̄_{0,r})/g_0}(g_0 - g_n)]` with
`Q̄_{0n,r} = E_0{Y - Q̄(W) | g_n(W), g_0(W)}`. The page lists `o_p(n^-1/4)` on
`‖Q̄_{0n,r} - Q̄_{n,r}‖_2` as a condition of the outcome-misspecification branch. By the step 3
argument, that norm does not shrink when `g_n`'s error breaks the level sets of `g_0` and
`Y - Q̄_inf` carries information beyond `g_0`. That is the generic case when the outcome regression
is wrong, which is the case the DR-inference claim is for.

The mechanism-misspecification branch conditions on `(Q̄_n, Q̄_0)` in the same way: Benkeser et al.
(2017) Appendix B, `g_{1,0n,r}`. Benkeser, Cai & van der Laan (arXiv:1901.05056) Appendix F needed
an explicit smoothness assumption, condition (v), for the mirror-image term.

The shipped contract states these as conditions, so it is not false as written. But the "doubly
robust inference" release claim rests on a condition that generically fails. **I did not simulate
DRTMLE.** I recommend a separate verification of DRTMLE coverage with a misspecified `Q̄` and a
correctly specified parametric or slow flexible `g`, on a law with `Q_0 - Q̄_inf` not a function of
`g_0`. That check should come before any further reliance on that claim.
