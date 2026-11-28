# X11 part (n2): the learned-rule omitted-variable bound in every setting, with limits and benchmark (plan, rev 1)

Roadmap X11 in cleverly-tmle `docs/roadmap.md` ("### X11. Learned-policy follow-ups"; the
omitted-variable paragraph at `:1086-1097` and the (n2) row at `:1102`). Base: cleverly-tmle
`main` 415fca9. Every code anchor is `file:line` at that commit. The readiness column says
"natural extension", and this plan treats it as one: each piece is built from the shipped
combined-representer bound by the standard steps of the roadmap's Eligibility section
(`roadmap.md:234`): linearity, a finite categorical sum with known weights, an indicator
reduction, a finite partition, the delta method on a fixed-dimension stack, and a one-sided
inequality.

A parallel plan, `rows/X11/plan-f4-j4.md` rev 2, owns parts (f4) and (j4). It also owns
`_refuse_learned_rule_comparators` (`src/cleverly/sensitivity/_simulated_confounding_request.py:388-418`),
the frozen `simulated_confounding` replay beside known regimes or a natural course. That refusal
cites (n2) today, but it is replay work, so this plan does not touch it. Section 8 says how the
two plans' PRs share lines.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| Chernozhukov, Cinelli, Newey, Sharma and Syrgkanis (2026), *Long Story Short*, REStat, doi:10.1162/REST.a.1705 ("CCNSS") | published online appendix (C.7, C.10, E.5) and arXiv:2112.13398v6, read for the library as `docs/references.md:2099-2107` records. The published main text was refused by the publisher and not read, so main-text locators follow v6 | Theorem 2 (Sec 3.2): the bias of a linear functional is $-E[\Delta\bar Q\,\Delta\alpha]$, so $\lvert\text{bias}\rvert^2 \le \rho^2 C_Y^2 C_D^2 \sigma^2\nu^2$ for the short representer. Equation (14) (Sec 4): the bounds. Lemma 3: the doubly robust $\nu^2$ score $2m(O,\alpha) - \alpha^2$, whose mean is $\nu^2 - \lVert\hat\alpha - \alpha\rVert^2$. Theorem 4: the curve of each bound and its one-sided limits. Appendix E.5, Remark 8: the benchmark gains are proxies for the two shares |
| van der Laan and Luedtke (2015), *J. Causal Inference* 3(1):61-95, doi:10.1515/jci-2013-0022 ("JCI") | Sec 6 Thm 5; Sec 7 and App B, Thm 6, Cor 3; Sec 7.2 last paragraph; Lemma 1; condition (6). Read first-hand in PMC4517487 (author manuscript of the published article) for the library (`docs/references.md:630-640`) and for X11 wave 2 (`rows/X11/plan.md` section 0) | Thm 5: the in-sample TMLE under a Donsker condition (C5a). Thm 6: the CV-TMLE of the fold-average value under a limiting rule (C3) and a product remainder (C4), with no Donsker condition (C5). Sec 7.2: the CV-TMLE estimates the optimal value when the limit rule is optimal and the fold-average regret is $o_P(n^{-1/2})$. Lemma 1: regret bounded by the blip error and the margin |
| Luedtke and van der Laan (2016), *Ann. Statist.* 44(2), with the 2021 correction | Sec 5.1 warning; Thm 8 (margin). As recorded in `rows/X11/plan.md` section 0 | no claim at an exceptional law; a margin condition bounds the regret of a plug-in rule |
| `rows/X11/plan.md` rev 2, section 2.6 | the derivation of the shipped asymmetric bound of the optimal value | the uniform reading of $(\rho, c_Y, c_D)$ over regimes measurable in $W$; the convexity of $\nu^2_\pi$ in $\pi$ and its vertex maximum $E[\max_a 1/g(a \mid W)]$ |

I did not re-read any source for this plan; the reads above are first-hand reads recorded by the
library and by the X11 wave-2 plan. Two steps would benefit from a re-read by the local research
thread before implementation, and section 9 lists them: the fold-term step of JCI Theorem 6
(Appendix B) as it applies to a second-moment functional, and CCNSS's benchmarking section
(main text Sec 5 in v6) on a target whose functional $m$ reads the dropped covariate. Neither
re-read blocks the plan: the first confirms a step the shipped CV-TMLE already uses, and the
second can only strengthen a refusal.

Pilots run for this plan (scratch scripts, not kept; numbers reproduced here):

| pilot | what it measured | result |
| --- | --- | --- |
| fit timing | one `LearnedRuleValue` fit, n = 2,000, V = 10, logistic learners (`_learned_rule_law`) | about 0.2 s; the bound about 1 ms |
| fold-norm gap | $\bar\nu/\nu - 1$ at the truth, 20 draws each, where $\bar\nu = \sum_v \omega_v\lVert\alpha_v\rVert$ | non_exceptional, GLM: +1.33% (rule disagreement 0.077). weak_blip, GLM: +13.95% (0.59). exceptional, GLM: +13.96% (0.51). non_exceptional, forest: +7.8% (0.41). $\bar\nu$ and $\nu_{\rm diag}$ agree to $10^{-6}$ in every row |
| fold-locality power | forest learner, 10 draws: the error of the mean of $\hat\nu_v^2$ against its fold target, held-out rows versus all rows | held-out 0.0012 (se 0.0040); all rows 0.0014 (se 0.0039). No study control can see fold locality, so a unit witness carries it |
| control displacements | exact law non_exceptional at the limit rule $1\{0.1 + W_1 > 0\}$, strengths (0.5, 0.5, 1) | $\nu^2 = 1.884$, $\nu^2_{\sup} = 2.211$, $\nu^2$ of the contrast with `Static(0)` 2.211, of the natural-course contrast 0.884, $\sigma^2 = 0.227$, SD of the value at n = 2,000 0.0149. Shifts of the upper end, in value SDs: upper_scale 1.06, difference vs `Static(0)` 1.06, difference vs natural course about 4.0, stratum_share about 5.4, level_mask about 3.7 |

## 1. Scope

### 1.1 Per sub-piece

Notation. $V$ outer folds, fold rules $d_v$ (learned on the training rows $T_v$), fold weights
$\omega_v$ (`LearnedRuleSplit.fold_weights`, `learned.py:1084-1095`: $1/V$ under the
fold-evaluated report, $W_v/W$ under the stacked report). The combined regime is
$g^\star(a \mid w) = \sum_v \omega_v 1\{a = d_v(w)\}$, and the shipped bound reads the
representer $\alpha = g^\star/g$ (`omitted_variable.py:2041-2066`, `_combined_rule_regimes`;
today with $\omega_v = 1/V$). $\alpha_v = 1\{A = d_v(W)\}/g(A \mid W)$ is fold $v$'s single-rule
representer.

| sub-piece | verdict | construction | representer | witness (section 4) |
| --- | --- | --- | --- | --- |
| limits of the learned-rule bound (fold-evaluated, stacked, split mean, strata, arms, intermediate, contrasts) | ships | point bound keeps the exact $\nu$. Limits are about $\psi \mp S\sigma\bar\nu$, with $\bar\nu = \sum_v\omega_v\lVert\alpha_v\rVert$ and each $\lVert\alpha_v\rVert^2$ estimated by the Lemma 3 score on fold $v$'s validation rows only. Conservative for the exact endpoint, since $\nu \le \bar\nu$; the gap vanishes under C3 | the setting's representer, split into its fold pieces | W7, W8 |
| benchmark of the learned-rule value | ships when no dropped covariate is a rule input; refused (INVALID_DECLARATION, text in 1.2) otherwise | the short model holds every fold rule of every split fixed at every row (an extended `FrozenLearnedRule`) and refits $\bar Q$ and $g$ without the named covariates | the regime representer $g^\star/g_s$ at the frozen fold rules | W12 |
| mean over splits (`repeats` above 1) | ships | one combined draw, not the median rule: $\bar g^\star = (RV)^{-1}\sum_{r,v} 1\{a = d_{rv}\}$, $\nu^2$ the mean over splits of the Lemma 3 score at $\bar g^\star/g_r$, $\sigma^2$ the mean of the $\sigma_r^2$, curves averaged. `repeat=r` still returns split $r$'s own bound | $\bar g^\star / g$ | W1, W14 |
| baseline strata (`strata=`) | ships | the shipped `_restrict_to_stratum` (`omitted_variable.py:2093`) on the combined representer, with the pooled share $\hat p_s$. The marginal value of a stratified fit reads the unrestricted combined representer | $1\{S = s\}g^\star/(g\,p_s)$; marginal $g^\star/g$ | W3 |
| stacked report (`cv_evaluation=False`) | ships | $\omega_v = W_v/W$ in the combined regime | $\sum_v (W_v/W)1\{a = d_v\}/g$ | W2 |
| contrasts (`ate_learned_rule[...]`) | ships | the regime-contrast representer (`_riesz_representer`, `:2210`) with the combined regime as the first column. Against the natural course, $m(O, \bar Q) = \sum_a g^\star(a \mid W)\bar Q(a, W) - \bar Q(A, W)$ | $(g^\star - K)/g$ against a known regime $K$; $g^\star/g - 1$ against the natural course, with $\nu^2 = \nu^2_{\rm LR} - 1$ | W6 |
| more than two arms | ships | the one-hot average over every arm, read from the shipped $n \times V$ arm-code matrix (`fold_rules`, `learned.py:1658`) | $g^\star/g$ over $K$ arms | W4 |
| intermediate (`intermediate=`) | ships | the shipped regime submodel at level $z$ with the level's fold rules $d^z_v$ | $1\{Z = z\}g^{\star z}(A \mid W)/(g(A \mid W)\,q(z \mid A, W))$ | W5 |
| optimal value in each of those settings | ships | lower side: the learned-rule bound of the same setting. Upper side: $\sup_\pi$ of the setting's $\nu^2_\pi$ (section 2.6) | lower: the setting's combined representer | W15, W9 |
| optimal value beside known regimes | ships | `ey_known_regime[...]`: the shipped regime bound. `ate_optimal_rule[...]`: lower side the learned-rule contrast bound, upper side $\hat\psi_c + S\sigma\nu_{\sup,K}$ with $\nu^2_{\sup,K} = E[c_K(W) + \max_b (1 - 2K(b \mid W))/g(b \mid W)]$, $c_K = \sum_a K(a)^2/g(a)$ | as for the contrast | W9 |
| limits of the optimal value | ships | lower: the learned-rule limits ($\bar\nu$). Upper with every mechanism the representer reads known: the exact $\nu^2_{\sup}$, a mean of a known function of $W$. Upper with an estimated mechanism: the doubly robust majorant $M_K \ge \nu^2_{\sup,K}$ (section 2.7) | as above | W10, W8 |
| `nu2_estimator="doubly_robust"` on the optimal value | ships with every mechanism known; refused with an estimated mechanism (INFERENCE_GAP, F27, text in 1.2) | known: the Lemma 3 score at the known vertex regime $d^\star_0(W) = \arg\min_a g_0(a \mid W)$ | $1\{A = d^\star_0\}/g_0$ | W11 |
| `benchmark()` of the optimal value | ships with an estimated $g$; the shipped known-treatment refusal stays | uniform gains over regimes measurable in the remaining covariates $W_{-j}$: $\text{gain}_Y$ as shipped, $\text{gain}_D = \lambda^\star - 1$ with $\lambda^\star = \sup_\pi \nu^2_{L,\pi}/\nu^2_{s,\pi}$ by Dinkelbach (section 2.9); $\rho$ reported as 1 with a note | $\pi/g$ and $\pi/g_s$ for $\pi$ measurable in $W_{-j}$ | W13 |

The in-sample fit (`cross_fit=False`) keeps its shipped limits under C5a; every setting above
also applies to it with $V = 1$ and $\bar\nu = \nu$.

### 1.2 Refusals: removed, kept, new, with text

**Removed** (each now ships; their pins in section 4.10 change):

- `_learned_rule_gap` (`omitted_variable.py:503-600`): the intermediate, `n_arms > 2`,
  `n_splits > 1`, strata and stacked branches. The frozen-rule branch (`:589-600`,
  INVALID_DECLARATION, "...this fit evaluates a FrozenLearnedRule, which holds one realized rule
  per row and no fold rule") stays, reworded in PR 3 to name the fit the rule was frozen from,
  because a frozen fit still has no combined regime of its own.
- `_OPTIMAL_RULE_KNOWN_REGIMES_GAP` (`:601-612`) and `_optimal_rule_gap` (`:614-636`).
- The `LEARNED_RULE_CONTRAST_STEM` refusal in `resolve_parameter` (`:1552-1565`). The
  natural-course refusal at `:1541-1551` stays (INVALID_DECLARATION, nothing to bound).
- `LEARNED_RULE_LIMITS` (`learned.py:273-280`), `_LEARNED_RULE_LIMIT_REFUSAL`
  (`omitted_variable.py:2005-2012`), `OPTIMAL_RULE_LIMITS` (`learned.py:315-321`),
  `_OPTIMAL_RULE_LIMIT_REFUSAL` (`omitted_variable.py:2032-2039`), and the
  `limits_withheld_learned_rule` and `limits_withheld_optimal_rule` summary keys
  (`_summaries.py:222`).
- `LEARNED_RULE_BENCHMARK_REFUSAL` (`learned.py:241-255`),
  `LEARNED_RULE_IN_SAMPLE_BENCHMARK_REFUSAL` (`:258-271`) and `OPTIMAL_RULE_BENCHMARK_REFUSAL`
  (`:299-312`), replaced by the new refusal below.
- `_X11_N2` (`learned.py:229`) once no text cites it. `_support_rows.py:1025` and `:1405` drop
  their "(X11 (n2))" clauses.

**Kept**: the jackknife limit refusal (`_JACKKNIFE_LIMIT_REFUSAL`, `:2015-2030`, F28); the
plug-in limit refusal through `configuration_refusal` for a plug-in $\nu^2$ with features
(`:1865`) except with a known mechanism; the known-treatment benchmark refusal
(`:3530-3545`); the `repeats` above 1 with clusters refusal of the fit itself (X11 (i2)); the
natural-course refusal. `_refuse_learned_rule_comparators` belongs to `plan-f4-j4.md`.

**New refusal 1: the doubly robust $\nu^2_{\sup}$ with an estimated mechanism.** Replaces
`OPTIMAL_RULE_DOUBLY_ROBUST_NU2` (`learned.py:324-335`) and is raised only when the treatment
mechanism (or, with an intermediate, its mechanism) is estimated:

```python
OPTIMAL_RULE_DOUBLY_ROBUST_NU2 = Refusal(
    RefusalReason.INFERENCE_GAP,
    "nu2_estimator='doubly_robust' on the bound of the value of the optimal rule with an "
    "estimated treatment mechanism: the upper side reads nu^2_sup = E[max_a 1/g(a | W)], the "
    "second moment of the representer of the least likely arm at each W. A doubly robust "
    "estimate scores the arm that the estimated mechanism ranks least likely, and it falls "
    "short of nu^2_sup by the regret of that ranking, which is not negligible where arms tie or "
    "nearly tie, as at every row of a balanced randomized design. No read source gives a margin "
    "condition on g under which that regret is o_P(n^-1/2) for this functional, and the fit "
    "cannot check one (F27 in docs/roadmap.md).",
    alternative=(
        "Pass nu2_estimator='auto', which reads the plug-in nu^2_sup for the point bound and a "
        "doubly robust upper bound on it, sum_a 1/g(a | W) less the arm count plus one, for the "
        "confidence limit; or supply the known treatment mechanism, under which the doubly "
        "robust estimate is exact."
    ),
    roadmap="F27",
)
```

Why it needs new theory (section 2.8): $\pi \mapsto \nu^2_\pi$ is maximized at a $W$-dependent
vertex, so $\nu^2_{\sup}$ is pathwise differentiable only when $\arg\min_a g(a \mid W)$ is
unique on a set of probability one, which a randomized design violates everywhere. Away from
that, the regret of the plug-in vertex rule must be $o_P(n^{-1/2})$, which needs a margin
condition on $g$. JCI Lemma 1 and Luedtke and van der Laan (2016) Theorem 8 state such a margin
bound for the regret of a rule learned from an outcome blip. No read source states one for a
maximum of an inverse propensity. The error is downward, which is the anti-conservative
direction for an upper bound.

**New refusal 2: benchmarking covariates the learned rule reads.** Replaces the three benchmark
refusals above for every learned-rule fit, the in-sample one included, whenever a named
covariate is an input of the rule (every adjustment covariate for every loss but `"ep"`, which
reads its `modifiers` only; `learned.py:410` and following):

```python
def learned_rule_benchmark_refusal(read: Sequence[str]) -> Refusal:
    names = ", ".join(repr(name) for name in read)
    return Refusal(
        RefusalReason.INVALID_DECLARATION,
        f"benchmark drops {names} from the model, and this fit's learned rule reads "
        f"{'it' if len(read) == 1 else 'them'}. The benchmark compares the fit with a short "
        "model that omits the covariates as an omitted confounder is omitted, so the target "
        "must be a functional of the remaining covariates. The value of a rule that reads a "
        "dropped covariate is not, so the short model would estimate the value of another "
        "rule and the gains would compare two targets.",
        alternative=(
            "Benchmark covariates the rule does not read: fit LearnedRule(loss='ep', "
            "modifiers=...) with modifiers that exclude them, or benchmark the value of the "
            "optimal rule (OptimalRuleValue), whose gains are uniform over rules of the "
            "remaining covariates."
        ),
    )
```

It follows the shipped `_axis_benchmark_refusal` (`omitted_variable.py:3567`), whose
INVALID_DECLARATION says that a declared regime "reads them, so the short model would estimate
another target". Why this is not a gap: CCNSS's short model omits a variable that $m$ does not
read (Theorem 2 needs $m(W_s, \bar Q)$ to be a function of the short covariates). With
$m(O,\bar Q) = \sum_a g^\star(a \mid W)\bar Q(a, W)$ and $g^\star$ reading $W_j$, the short
functional has no meaning. This corrects the roadmap row, which says that holding the rules
fixed suffices and that the in-sample benchmark is well posed; both hold only when the rule does
not read the dropped covariates.

### 1.3 Out of scope

- (f4) and (j4), including `_refuse_learned_rule_comparators` (owned by `plan-f4-j4.md`).
- The bound with `repeats` above 1 and clusters (the fit refuses it, X11 (i2)).
- Limits at an exceptional law, where C3 fails (F27's exceptional-law row). The limits print
  there, labelled by the registry like the estimate's interval; the diagnostic cells of
  section 5 measure them.
- An E-value of a learned-rule contrast (F27, unchanged) and the missingness tilt (F27).
- A comparator implementation: none exists for a learned-rule omitted-variable bound.

## 2. Theory

### 2.1 Target and representer in each setting

Hold the fold rules of every split fixed. Each report is a linear functional of $\bar Q$:

- fold-evaluated and stacked: $\theta = \sum_v \omega_v E[\bar Q(d_v(W), W)] = E\sum_a g^\star(a \mid W)\bar Q(a, W)$, representer $\alpha = g^\star/g$ (the regime representer of a stochastic regime; CCNSS Theorem 2 for a regime functional is the shipped regime bound);
- mean over $R$ splits: $\theta = R^{-1}\sum_r\theta_r$, linear, representer $\bar g^\star/g$ by linearity;
- stratum $s$: $\theta_s = E[1\{S = s\}\sum_a g^\star\bar Q]/p_s$, representer $1\{S = s\}\alpha/p_s$ (the shipped stratum reduction); the marginal value $\sum_s p_s\theta_s = \theta$ keeps $\alpha$;
- $K$ arms: $g^\star(a \mid w) = \sum_v\omega_v 1\{a = d_v(w)\}$ over all $K$ arms, a finite categorical sum with known weights;
- level $z$ of the intermediate: $\theta_z = E\sum_a g^{\star z}(a \mid W)\bar Q(a, z, W)$, representer $1\{Z = z\}g^{\star z}(A \mid W)/(g\,q_z)$ with $q_z = q(z \mid A, W)$ (the shipped controlled-direct-effect submodel);
- contrast with a known regime $K$: $\theta - \Psi_K$, representer $(g^\star - K)/g$; with the natural course: $\theta - E[Y]$, $m(O,\bar Q) = \sum_a g^\star\bar Q(a, W) - \bar Q(A, W)$, representer $g^\star/g - 1$, and since $E[\alpha] = 1$, $\nu^2_c = \nu^2 - 1$. Its $c_D$ is the share of the contrast's own representer, as for every shipped regime contrast.

The bias of each is $-E[\Delta\bar Q\,\Delta\alpha]$ by CCNSS Theorem 2, so the shipped bound
formula applies with the setting's $\nu^2 = E[\alpha^2]$. The unit witnesses check each
representer on an exact law (section 4).

### 2.2 $\nu^2$ and $\sigma^2$: targets, estimators, curves

$\sigma^2 = E(Y - \bar Q(A, W))^2$ (masked as shipped), estimated by the mean of cross-fitted
squared residuals, curve $(Y - \bar Q)^2 - \sigma^2$ (shipped `psi_sigma2`). Under a split mean,
$\hat\sigma^2 = R^{-1}\sum_r\hat\sigma^2_r$ with the averaged curve.

Point $\nu^2$: the shipped Lemma 3 estimate with the setting's $\alpha$, evaluated at every row
with every fold rule (the fit stores the matrix). It reads $V - 1$ rules at rows they were
learned on, so it carries no curve, and the point bound needs none.

Limit scale $\bar\nu$. For each fold $v$ (of each split $r$), let
$\hat\nu_v^2 = \sum_{i \in v} w_i\varphi_v(O_i)/W_v$ with $\varphi_v = 2m(O, \alpha_v) - \alpha_v^2$,
$\alpha_v$ the setting's representer of rule $d_v$ alone, and $g = \hat g_v$, trained on $T_v$.
Both $d_v$ and $\hat g_v$ are fixed given $T_v$, and fold $v$'s rows are held out from both, so
each $\hat\nu_v^2$ is a cross-fitted Lemma 3 estimate of the data-adaptive target
$\lVert\alpha_v\rVert^2$, with remainder $-E[g_0(\hat\alpha_v - \alpha_v)^2] \le 0$ (Lemma 3) and no
empirical-process term. Then $\hat{\bar\nu} = \sum_v\omega_v\hat\nu_v$ (and $(RV)^{-1}\sum_{r,v}$
under a split mean), with row curve

$$c_i = \omega_{v(i)}\frac{n\,w_i}{W_{v(i)}}\cdot\frac{\varphi_{v(i)}(O_i) - \hat\nu^2_{v(i)}}{2\hat\nu_{v(i)}},$$

by the delta method on a fixed-dimension stack of $V$ fold means. The bias scale of the limits is
$\bar B = S\hat\sigma\hat{\bar\nu}$ with curve $S(\hat{\bar\nu}\,\psi_{\sigma^2}/(2\hat\sigma) + \hat\sigma c)$.

Why $\bar\nu$. (a) $\nu = \lVert\sum_v\omega_v\alpha_v\rVert \le \sum_v\omega_v\lVert\alpha_v\rVert = \bar\nu$
(Minkowski) $\le (\sum_v\omega_v\lVert\alpha_v\rVert^2)^{1/2} = \nu_{\rm diag}$ (Jensen), so $\bar\nu$
is never looser than the recorded option $\nu_{\rm diag}$. (b) $\bar\nu$ is the smallest bound on
$\nu$ that is a function of the fold norms alone: equality holds when the $\alpha_v$ are
collinear. (c) The exact $\nu^2 = \sum_{v,v'}\omega_v\omega_{v'}E[1\{d_v(W) = d_{v'}(W)\}/g(d_v(W) \mid W)]$
needs cross terms that read two rules at once; a row held out from both $T_v$ and $T_{v'}$ would
have to lie in folds $v$ and $v'$ at once, so no cross-fitted estimate of a cross term exists in
the fit's design, and the in-sample route needs the Donsker condition C5 excludes. A nested split
would change the fit's design and target. (d) The gap $\bar\nu - \nu$ vanishes when the fold
rules converge to one limit (C3), so the limits are asymptotically exact under the contract and
conservative in finite samples. The pilot measured +1.3% at the study law with GLM learners and
up to +14% at weak or exceptional laws (section 0).

### 2.3 Limits, and the fold term

Upper limit: $\hat\psi + \bar B + z_{1-\alpha}\widehat{\rm se}$, lower $\hat\psi - \bar B - z_{1-\alpha}\widehat{\rm se}$,
where $\widehat{\rm se}^2$ is the fit's own variance rule applied to the curve
$D_\psi \pm {\rm curve}(\bar B)$: $n^{-2}\sum_i\phi_i^2$ for the fold-evaluated report and
`influence_variance` for the stacked report (`tmle.py:4071`, `:4111`, `mean_over_splits`,
`learned.py:1492`). At zero strength the limits equal the estimate's CI exactly. The interval
reference (t, range-logit, MOVER) is the one `_limit` already reads (`omitted_variable.py:3095`).

Coverage. The target of the limits is $\theta \pm S\sigma\bar\nu_n$, with $\bar\nu_n$ the fold-norm
mean at the realized rules. Since $\bar\nu_n \ge \nu_n$, the one-sided limits cover the exact
endpoints $\theta \pm S\sigma\nu_n$ at least as often. Joint asymptotic linearity of
$(\hat\psi, \hat\sigma^2, \hat\nu_1^2, \ldots, \hat\nu_V^2)$ about their fold targets needs, beyond
what $\hat\psi$ already needs (C1-C4, C6):

- **C3ν**: $\lVert\varphi(d_{nv}, \hat g_v) - \varphi(d_1, g_0)\rVert_{2} \to 0$ in probability. With
  $g$ bounded away from 0 (the contract's positivity) and $\hat g_v \to g_0$, it holds when
  $P(d_{nv} \ne d_1) \to 0$, which C3 implies when ${\rm Var}(Y \mid A, W)$ is bounded below
  (C3's curve carries $1\{A = d\}(Y - \bar Q)/g$, whose $L^2$ distance between two rules is at
  least a constant times the mass where they differ). Otherwise C3ν is stated as its own
  condition. It is the step JCI Theorem 6 uses for $\hat\psi$'s fold term, applied to a second
  fold mean.
- **C4ν**: $\lVert\hat g_v - g_0\rVert^2 = o_P(n^{-1/2})$, already implied by C4's product rate
  with a consistent $\bar Q$ and the positivity bound.

No Donsker condition and no margin rate enter: each fold mean is a mean over rows independent of
$(d_v, \hat g_v)$. The sum over folds becomes a sum of means of the fixed function $\varphi(d_1,g_0)$
after C3ν, as in the CV-TMLE fold term.

### 2.4 Linear-remainder verdict

Not of the linear form. The $\sigma^2$ remainder is $\lVert\hat{\bar Q} - \bar Q_0\rVert^2$ (the
cross term has mean zero given the training rows); the $\nu_v^2$ remainder is
$-E[g_0(\hat\alpha_v - \alpha_v)^2]$, quadratic in $\hat g_v - g_0$; the majorant's remainder is
$-\sum_a E[\kappa_a g_0(1/\hat g - 1/g_0)^2]$, quadratic. No reduced regression is fitted on an
estimated index, and each rule is fixed given its training rows. So intervals ship wherever the
estimate's own interval ships, labelled by the registry, and H1, H2 and a known-mechanism
requirement do not apply. The uniform benchmark (2.9) carries no interval, so the check does
not bind there.

### 2.5 The mean over splits as one draw

The split mean is one target, $R^{-1}\sum_r\theta_r$, and one representer, $\bar g^\star/g$.
Treating it by the shipped median rule over draws (`_median_elements`, `:1426`;
`_combined_elements`, `:1462`) would bound the median of the split estimates, which estimates no
defined parameter (`mean_over_splits` says the same of the estimate). So the learned-rule bound
on `repeats` above 1 forms one draw: $\hat\psi$ the reported mean, $\hat\sigma^2$ the split
mean, $\hat\nu^2 = R^{-1}\sum_r P_n[2m(O, \bar\alpha_r) - \bar\alpha_r^2]$ with
$\bar\alpha_r = \bar g^\star/\hat g_r$ (each split's own cross-fitted mechanism), the curves the
split means, and $\bar\nu = (RV)^{-1}\sum_{r,v}\hat\nu_{rv}$. With a fixed $R$, the expansion is
the mean of $R$ split expansions by linearity, as for the estimate.

### 2.6 The optimal value: the upper side in each setting

Following `rows/X11/plan.md` section 2.6, the parameters are uniform over regimes $\pi$
measurable in $W$, and the upper side reads $\sup_\pi\nu^2_\pi$, attained at a vertex because
$\nu^2_\pi$ is convex in $\pi$:

| setting | $\nu^2_\pi$ | $\sup_\pi$ |
| --- | --- | --- |
| value, $K$ arms | $E\sum_a\pi(a)^2/g(a)$ | $E[\max_a 1/g(a \mid W)]$ (shipped) |
| stratum $s$ | $E[1\{S = s\}\sum_a\pi^2/g]/p_s^2$ | $E[1\{S = s\}\max_a 1/g]/p_s^2$ |
| level $z$ | $E\sum_a\pi(a)^2/(g(a)q(z \mid a, W))$ | $E[\max_a 1/(g(a)q(z \mid a, W))]$ |
| contrast with known $K$ | $E\sum_a(\pi(a) - K(a))^2/g(a)$ | $E[c_K(W) + \max_b(1 - 2K(b))/g(b)]$, $c_K = \sum_a K(a)^2/g(a)$ |
| contrast with the natural course | $\nu^2_\pi - 1$ | $E[\max_a 1/g] - 1$ |

For a deterministic $K$ at arm $k$ the per-$W$ maximum is $1/g(k) + \max_{a\ne k}1/g(a)$.
Lower side in each row: $\theta \ge \Psi_{g^\star} \ge \tilde\Psi_{g^\star} - B(g^\star)$, the
learned-rule bound of the setting, with no regret condition. Upper:
$\theta \le \theta_s + \sup_\pi B(\pi)$ and $\theta_s = \tilde\Psi_{g^\star} + $ regret, the regret
negligible under the fit's own condition (JCI Sec 7.2, the condition the optimal-value estimate
already needs). For the contrast, $\theta - \Psi_K = \Psi_{d_L} - \Psi_K \le \tilde\Psi_{d_L} - \tilde\Psi_K + B(d_L - K)$.
Beside known regimes, `ey_known_regime[...]` reads the shipped regime bound. The shipped
`_sup_rule_nu2` (`:1961`) builds a unit-density regime submodel; it generalizes by evaluating the
setting's per-row vertex maximum.

### 2.7 Optimal-value limits

Lower: the learned-rule limits of the setting (2.3).

Upper, every mechanism the representer reads known (a randomized design's $g$, and $q$ when an
intermediate is present and declared known): $\nu^2_{\sup,K}$ is the mean of a known function
$h(W)$, estimated by $P_n h$ with curve $h - P_nh$. Exact, no remainder.

Upper, an estimated mechanism: the doubly robust majorant. Write $x_b = 1 - 2K(b)$ and
$x^+ = \max(x, 0)$. Since $1/g(b) \ge 1$,
$\max_b x_b/g(b) \le \sum_b x_b^+/g(b) - (\sum_b x_b^+ - \max_b x_b^+)$, so

$$\nu^2_{\sup,K} \le M_K = E\Big[\sum_a\kappa_a(W)/g(a \mid W)\Big] - E[k_0(W)],\quad \kappa_a = K(a)^2 + (1 - 2K(a))^+,\ k_0 = \sum_b x_b^+ - \max_b x_b^+.$$

For the plain value ($K = 0$) $M = E\sum_a 1/g(a) - (K_{\rm arms} - 1)$; for the natural-course
contrast $M = E\sum_a 1/g(a) - K_{\rm arms}$; with an intermediate, $1/g(a)$ becomes
$1/(g(a)q(z \mid a, W))$, still at least 1. Each $E[\kappa_a/g(a)]$ is the $\nu^2$ of the known
regime that puts mass $\sqrt{\kappa_a}$ on arm $a$, so its Lemma 3 score is
$2\kappa_a/\hat g(a) - \kappa_a 1\{A = a\}/\hat g(a)^2$; $\hat M$ is a finite sum of those with
known weights, a standard step, with curve the centred score and remainder
$-\sum_a E[\kappa_a g_0(1/\hat g(a) - 1/g_0(a))^2]$. At a balanced binary design $M = 3$ against
$\nu^2_{\sup} = 2$; at $g = (0.2, 0.8)$, $5.25$ against $5$. The point upper bound keeps the plug-in
$\nu^2_{\sup}$; only the limit reads $M$. The upper limit covers $\theta_s + S\sigma\nu_{\sup}$
under the regret condition of 2.6, and covers it conservatively.

Why a majorant rather than the exact $\nu^2_{\sup}$: section 2.8. Why not refuse the upper limit
with an estimated mechanism: the majorant is a valid conservative limit built from standard steps,
and refusing would withhold a supported claim.

### 2.8 The doubly robust $\nu^2_{\sup}$

With every mechanism known, the Lemma 3 score at the known vertex regime
$d^\star_0(W) = \arg\min_a g_0(a \mid W)$ (ties broken by the lowest arm code; the value does not
depend on the choice) has mean $E[1/g_0(d^\star_0)] = \nu^2_{\sup}$ exactly: no nuisance is
estimated, so `nu2_estimator="doubly_robust"` ships there, on the point and on the limits.

With an estimated mechanism, the score at $\hat d^\star = \arg\min_a\hat g$ has mean
$\nu^2_{\sup} - R(\hat d^\star) - E[g_0(\hat\alpha - \alpha)^2]$ with $R \ge 0$ the regret of the
vertex rule. Root-n inference needs $R(\hat d^\star) = o_P(n^{-1/2})$. That is a margin condition on
$g$ (the mass of $W$ where the two least likely arms are within $t$ grows at most like $t^\gamma$)
combined with an $L^\infty$ or $L^2$ rate on $\hat g$, an argument that JCI Lemma 1 and Luedtke and
van der Laan (2016) Theorem 8 make for an outcome blip and that no read source makes for this
functional. At a tie (every row of a balanced randomized design) the functional is not pathwise
differentiable. So it is refused (new refusal 1) under F27, with the majorant as the alternative.

### 2.9 Benchmarks

Learned-rule value. The long model is the fit; the short model drops $W_j$ and refits $\bar Q_s$
and $g_s$, holding every fold rule of every split fixed at every row. When no rule reads $W_j$,
$g^\star$ is a function of $W_{-j}$, the functional is a regime functional of the short model,
and the shipped gain formulas apply (`benchmark`, `:3610`: $\text{gain}_Y$ from $\sigma^2$,
$\text{gain}_D$ from $\nu^2$, $\rho$ from $\Delta\psi$), all at the combined representer. When a
rule reads $W_j$, refused (1.2).

Optimal value. The upper side is uniform over regimes, so its benchmark is uniform over the
regimes for which the short model is defined, those measurable in $W_{-j}$:

- $\text{gain}_Y$ does not depend on the regime (shipped).
- With $r_a(W_{-j}) = E[1/g(a \mid W) \mid W_{-j}]$, $\nu^2_{L,\pi} = E\sum_a\pi(a)^2 r_a$ and
  $\nu^2_{s,\pi} = E\sum_a\pi(a)^2/g_s(a \mid W_{-j})$. $\lambda^\star = \sup_\pi\nu^2_{L,\pi}/\nu^2_{s,\pi}$
  solves $F(\lambda) = E\big[\max_{\pi\in\Delta}\sum_a\pi(a)^2(r_a - \lambda/g_s(a))\big] = 0$
  (Dinkelbach). $F$ is decreasing and continuous, so a one-dimensional root search finds it. The
  inner maximum is a per-row quadratic on the simplex, solved in closed form by enumerating
  faces: on a face with all coefficients $c_a = r_a - \lambda/g_s(a)$ negative the maximizer is
  $\pi_a \propto 1/c_a$ with value $1/\sum_a(1/c_a)$; any positive coefficient makes its vertex
  the maximizer. $\text{gain}_D = \lambda^\star - 1$. Contrasts replace $\pi$ by $\pi - K$ and the
  same enumeration runs on the shifted quadratic.
- $\hat r_a$ is a cross-fitted regression of $1/\hat g(a \mid W)$ on $W_{-j}$ through a new
  keyword (section 9, question 4). Using $1/g(a \mid W)$ with $W$-measurable $\pi$ would overstate
  the gain, because $W$-measurable regimes are not defined in the short model.
- $\rho$: the shipped formula reads one regime's $\Delta\psi$; uniform gains have no single
  regime, so the benchmark reports $\rho = 1$, the uniform worst case, with a note.

The gains are proxies (CCNSS Remark 8), as for every shipped benchmark. Known $g$ keeps the
known-treatment refusal.

## 3. Code

### 3.1 New module `src/cleverly/sensitivity/_rule_bound.py`

`omitted_variable.py` is 3,974 lines; the rule pieces move to one module that joins the
sensitivity area of `tests/docs_map.py`.

- `combined_rule_regimes(nuisance, weights: Sequence[float], splits: Sequence[NuisanceEstimates] | None) -> RegimeSet`:
  replaces `_combined_rule_regimes` (`omitted_variable.py:2041`); reads $\omega_v$ from
  `LearnedRuleSplit.fold_weights`, every arm code, the level's rules, and the mean over splits.
- `fold_norm_scale(result, parameter, repeat_indices) -> FoldNormScale` (frozen dataclass:
  `nu_bar: float`, `fold_nu2: tuple[float, ...]`, `curve: FloatArray`): section 2.2. Builds each
  $\alpha_v$ from column $v$ of `fold_rules` through the setting's representer
  (`_riesz_representer`, `:2210`; `_restrict_to_stratum`, `:2093`; `_axis_m_alpha`, `:2321`),
  with fold $v$'s rows only.
- `sup_rule_nu2(...)`: generalizes `_sup_rule_nu2` (`:1961-1995`) to the table of 2.6, with a
  comparator column.
- `majorant_nu2(...) -> tuple[float, FloatArray]`: section 2.7, Lemma 3 arm scores.
- `vertex_rule_nu2(...)`: the known-mechanism doubly robust score of 2.8.
- `uniform_gains(long, short, regressor, ...) -> tuple[float, float]`: section 2.9.

### 3.2 `src/cleverly/sensitivity/omitted_variable.py`

- `_refuse_learned_rule_bound` (`:452`) and `_learned_rule_gap` (`:503`): keep only the frozen
  branch; drop `_OPTIMAL_RULE_KNOWN_REGIMES_GAP` (`:601`) and `_optimal_rule_gap` (`:614`).
  Update the module docstring (`:90-97`) and the `LEARNED_RULE_CONTRAST_STEM` comment (`:224`).
- `resolve_parameter` (`:1514`): delete the contrast refusal (`:1552-1565`). Add
  `LEARNED_RULE_CONTRAST_STEM` and the optimal contrast stem to the stems that `_elements_for`
  combines (`_RULE_VALUE_STEMS`, `:238`). `ey_known_regime[...]` on a learned-rule or
  optimal-value fit keeps resolving to the regime bound (`axis_parameters`, `:741`), which the
  optimal value now reaches once `_OPTIMAL_RULE_KNOWN_REGIMES_GAP` is gone.
- `bound_features` (`:1622`) and `_FEATURE_MECHANISMS` (`:1607`): add `split_mean` (replaces
  `repeats` for a learned-rule fit), `stacked_report`, `rule_contrast` and `optimal_rule`. The
  `+`-joined rule is what the registry licenses.
- `_limit_reading` (`:1661`): drop the learned-rule early return (`:1667-1673`); every
  learned-rule configuration asks the registry.
- `SensitivityElements` (`~:909-970`): new fields, documented under `Parameters`:
  `max_bias_limit: float | None`, `psi_max_bias_limit: FloatArray | None`,
  `max_bias_upper_limit: float | None`, `psi_max_bias_upper_limit: FloatArray | None`,
  `nu_limit: float | None`, `nu2_upper_limit: float | None`, `limit_scale: str | None` (one of
  `"fold_norm_mean"`, `"exact_known"`, `"majorant"`; `None` when the limits read the point
  scale, as on every non-rule bound).
- `_elements_for` (`:1724`): the DR refusal at `:1752` raises only with an estimated mechanism,
  and reads `vertex_rule_nu2` otherwise; drop the `_LEARNED_RULE_LIMIT_REFUSAL` branch
  (`:1905-1912`) and set the limit fields from `fold_norm_scale` on every cross-fitted
  learned-rule parameter (the in-sample fit keeps `psi_max_bias`, since $\bar\nu = \nu$); the
  optimal branch (`:1916-1931`) sets `nu2_upper` from `sup_rule_nu2` and the upper limit fields
  from the exact known scale or `majorant_nu2`, and no longer sets a limit refusal. The jackknife
  refusal (`:1932`) and the plug-in configuration refusal (`:1865`) stay.
- Delete `_LEARNED_RULE_LIMIT_REFUSAL` (`:2005`) and `_OPTIMAL_RULE_LIMIT_REFUSAL` (`:2032`).
- `_bound_draws` (`:1349`) and `_consistent_draws` (`:1291`): on a learned-rule fit with
  `repeats` above 1 build one combined draw (2.5) in place of one draw per split. The bare
  `sensitivity_elements()` call returns it; `repeat=r` keeps split $r$'s own bound.
  `repeat_required_refusal` (`:1065`) no longer applies to a learned-rule fit.
- `_limit` (`:3095`): read `max_bias_limit` and `psi_max_bias_limit` (upper side:
  `max_bias_upper_limit`) when set, through a `_limit_scale(elements, side)` helper beside
  `_side_scale` (`:3076`). `_bound_std_error` (`:3070`) takes the fit's variance rule: the
  learned-rule record's rule (`_second_moment_over_n_squared` or `influence_variance`, as
  `tmle.py:4111` chooses), otherwise `influence_variance` as now.
- `_robustness_values` (`:3150`): the confidence-limit robustness value reads the limit scale.
- `benchmark_refusal` (`:3499`): the learned-rule block (`:3523-3529`) returns new refusal 2
  only when a named covariate is a rule input, and `None` otherwise; the optimal value passes
  with an estimated $g$; the known-treatment refusal follows as now.
- `benchmark` (`:3610`): a learned-rule fit refits through `estimator.refit` with
  `learned_rule=FrozenLearnedRule(...)` carrying the fold-rule matrices and the fit's folds,
  asserts the refit's matrices equal the stored ones (a package defect if not), and reads the
  combined elements. The optimal value calls `uniform_gains`. New keyword
  `nu_regressor: Any = None` (section 9, question 4); passing it to any other fit raises
  `ValueError`.

### 3.3 `src/cleverly/interventions/learned.py`

- Replace `OPTIMAL_RULE_DOUBLY_ROBUST_NU2` (`:324`) with new refusal 1 (1.2); add
  `learned_rule_benchmark_refusal` (1.2) and `rule_inputs(rule: LearnedRule, covariates) -> tuple[str, ...]`.
- Delete `LEARNED_RULE_BENCHMARK_REFUSAL` (`:241`), `LEARNED_RULE_IN_SAMPLE_BENCHMARK_REFUSAL`
  (`:258`), `LEARNED_RULE_LIMITS` (`:273`), `OPTIMAL_RULE_BENCHMARK_REFUSAL` (`:299`),
  `OPTIMAL_RULE_LIMITS` (`:315`), `_X11_N2` (`:229`), and their `__all__` entries.
- PR 3: `FrozenLearnedRule` (`:667`) gains `fold_rules: tuple[np.ndarray, ...] | None = None`
  (one $n \times V$ int8 matrix per split) and `folds`; `freeze_learned_rule` (`:777`) fills them
  and stops refusing `repeats` above 1 when called for a benchmark (`freeze_learned_rule(result, fold_rules=True)`);
  `frozen_rule_replay` (`:857`) evaluates the fold-evaluated or stacked report with the stored
  fold rules. The replay with one realized rule per row, which (f4)/(j4) reads, is unchanged.

### 3.4 Other source files

- `src/cleverly/sensitivity/_summaries.py`: `_learned_rule_note` (`:188`) says that the limits
  read the fold-norm scale and why they are wider than the point bound; `_limits_withheld`
  (`:222`) drops the two keys and keeps the jackknife and configuration keys.
- `src/cleverly/validation/_interpretation.py`: `_LR_OVB_CELLS` and `_lr_rows()` beside
  `_SG_OVB_CELLS` (`:1428`) and `_sg_rows` (`:1490`), one `ovb_limit` `VerdictEvidence` per
  gated scenario of section 5, `rule` the feature-joined string, `CalibrationScope` with
  `cross_fitting={"on"}` (the S7 in-sample cell aside), `n_min=2000`, the learners and arms
  measured, and sentences naming the law, n and strengths.
- `src/cleverly/_support_rows.py:1025`, `:1405`: drop the (n2) clauses.

### 3.5 Signatures that do not change

`omitted_variable_bounds` (`:2899`), `robustness_value` (`:3739`), `contour_data` (`:3873`) and
`sensitivity_elements` (`:998`) keep their signatures. `SensitivityBounds` (`~:2578-2830`) gains
nothing; its limits read the new element fields.

## 4. Tests

Exact-law frames follow `tests/unit/test_learned_rule_bound.py:371-470` (`P_U`, `G_LONG`,
`Q_LONG`, `g_short`, `q_short`, `TableTreatment`, `ParityRule`, whose fold rules differ at
$W = 1$ through the parity of the training size, and `exact_frame()` with weighted support points).
Each witness asserts at `abs=1e-12` unless it says otherwise, and each mutation control asserts a
named minimum displacement.

### 4.1 Representers (`tests/unit/test_learned_rule_bound.py`)

- **W1 split mean.** Two splits whose fold rules differ. The bias of the split-mean value under
  the long law equals $-E[\Delta\bar Q\Delta\alpha]$ at $\bar g^\star/g$, and $\hat\nu^2$ equals
  $E[(\bar g^\star/g)^2]$ at the true $g$. Mutation: split 1's $g^\star$ alone misses by at least
  0.01.
- **W2 stacked.** Weighted folds with unequal masses: representer $\sum_v(W_v/W)1\{a = d_v\}/g$.
  Mutation: $\omega_v = 1/V$ misses by at least 0.005.
- **W3 strata.** Three strata: the stratum bias at $1\{S = s\}g^\star/(g p_s)$, the marginal
  value of the stratified fit at the unrestricted representer. Mutation: dropping
  $1\{S = s\}/p_s$ misses by at least 0.05.
- **W4 three arms.** A three-arm exact frame with argmax rules that differ across folds at one
  support point. Mutation: collapsing to treated against untreated misses by at least 0.01.
- **W5 intermediate.** Both levels, with $q_z \ne 1/2$. Mutation: dropping $q_z$ misses by at
  least 0.05 at each level.
- **W6 contrasts.** Against `Static(0)` and a stochastic known regime: $(g^\star - K)/g$.
  Mutation: the sign of $K$ flipped misses. Against the natural course: $\nu^2_c = \nu^2 - 1$
  exactly, and omitting the $-1$ misses by at least 0.5.

### 4.2 Limit scale and curves (`tests/unit/test_learned_rule_bound.py`)

- **W7 fold-norm scale.** On the exact frame, $\nu < \bar\nu < \nu_{\rm diag}$ with each gap at
  least $10^{-3}$ (a nonzero witness; the ParityRule rules differ). Each $\hat\nu_v^2$ equals the
  hand-computed weighted mean of the Lemma 3 score over fold $v$'s rows with $\hat g_v$.
  Fold-locality mutation: summing over every row changes $\hat\nu_v^2$ by at least $10^{-3}$.
- **W8 curves and limits.** The curve of $\bar B$ matches a finite-difference Gateaux derivative
  in the row weights (rules and $\hat g$ held) to $10^{-6}$; mutations that drop the $\sigma^2$
  term or the $\omega_v n w_i/W_v$ factor fail it. At zero strength both limits equal the CI on
  the fold-evaluated, stacked and split-mean fits. On the in-sample fit, the limit fields are
  `None` and the shipped limits are unchanged.

### 4.3 The optimal value (`tests/unit/test_optimal_rule_sensitivity.py`, exact laws `Law` at `:86`)

- **W9 upper scale per setting.** The table of 2.6 on exact laws: strata, both levels, three
  arms, `Static(0)`, a stochastic $K$ and the natural course. Nonzero witness: a support point
  where the contrast's vertex maximizer differs from the plain value's. Mutation: the plain
  $\max_a 1/g$ used for a contrast misses by at least 0.05.
- **W10 majorant.** $M_K \ge \nu^2_{\sup,K}$ at each point of a grid of $g$ including ties and
  $g = 0.2$; the values 3 against 2 and 5.25 against 5. With $\hat g = g$ the score's mean equals
  $M_K$; with $\hat g \ne g$ it falls short by exactly $\sum_a E[\kappa_a g_0(1/\hat g - 1/g_0)^2]$.
  Mutation: $(1 - 2K)$ without the positive part breaks $M_K \ge \nu^2_{\sup,K}$ at $K(a) > 1/2$.
- **W11 doubly robust $\nu^2_{\sup}$.** Known mechanism: the score at $d^\star_0$ averages to
  $\nu^2_{\sup}$. Estimated mechanism: new refusal 1, text pinned.
- **W15 optimal in each setting.** The lower side equals the learned-rule bound of the same
  setting exactly, and the upper side reads the setting's sup, for each setting of 1.1.

### 4.4 Split mean as one draw (`tests/unit/test_learned_rule_bound.py`)

- **W14.** The bare elements on `repeats=3` equal the one-draw combination of 2.5; `repeat=r`
  equals split $r$'s own bound; the median rule is not used. Mutation: the median of the split
  bounds misses by at least $10^{-4}$ on a frame where the splits differ.

### 4.5 Benchmarks (`tests/unit/test_learned_rule_bound.py`, `tests/unit/test_optimal_rule_sensitivity.py`)

- **W12 learned rule.** An EP rule on modifier `W1`, benchmark of `W2`: the refit's matrices
  equal the stored ones; gains equal the shipped formulas at the combined representer, computed
  by hand. Benchmark of `W1`: new refusal 2, text pinned, on the cross-fitted and in-sample fits
  and on the default loss. Guard mutation: a refit that relearns the rule raises the matrix
  assertion.
- **W13 optimal uniform gains.** A two-cell law of $W_{-j}$ with binary $W_j$ where every
  deterministic rule has gain 0.5 and a mixed regime 0.667 (`rows/X11/plan.md` review finding 4):
  Dinkelbach returns the mixed regime's gain, matching a brute-force grid over $\pi$ to $10^{-6}$.
  Mutation: vertices only return 0.5 and fail.

### 4.6 Registry and summaries

- `tests/unit/test_sensitivity_limit_coverage_registry.py`: the `_lr_rows` cells recompute from
  the study artifact; each feature-joined rule of section 5 resolves; an unmeasured
  configuration (three arms with strata, say) prints the registry's unlicensed label.
- `tests/unit/test_sensitivity_summaries.py` (or the file holding `_learned_rule_note`): the new
  note and the removed keys.

### 4.7 Plots (`tests/unit/test_plotting_confounding.py`)

`confounding()` draws a learned-rule contour, an optimal-value contour with the asymmetric side,
and the uniform benchmark marks of the optimal value.

### 4.8 Capability sweep (`tests/unit/_capability_sweep_support.py`)

Section 6.2.

### 4.9 Design test (`tests/unit/test_learned_rule_ovb_limits_design.py`)

Computes each calibration cell's pass probability, the family product, each control's
exact-law displacement and power, and asserts the declared R (section 5).

### 4.10 Pins that change with the removed refusals

`tests/unit/test_learned_rule_bound.py:634` (`TestThePointBoundOnly`: becomes the limit tests),
`tests/unit/test_optimal_rule_sensitivity.py:573` (`TestTheBoundRefusals`),
`tests/unit/test_learned_rule_refusals.py:866-883`, `tests/unit/test_learned_rule_optimal.py:770`,
`tests/unit/test_learned_rule_optimal_compositions.py:1055`. Each pin of a removed text becomes a
test that the request runs; the pins of new refusals 1 and 2 are added.

### 4.11 Checks before handoff

`pytest -q -n auto --dist loadgroup` (the fast suite); `ruff format` and `ruff check` over the
tree; `mypy`; `nox -s docs`; `python -m tests.prose` and `--update`;
`python -m tests.docs_impact --worktree --body-file <draft>`. No notebook or callback changes, so
no `slow` run.

## 5. Studies

One study, `learned-rule-ovb-limits`, gated, with a diagnostic block that carries no verdict.
Files: `tests/studies/learned_rule_ovb_limits.py`, `..._properties.py`,
`tests/canonical/learned_rule_ovb_limits/` (manifest, README, regenerate), registered in
`tests/studies/evidence/registry.py` and `descriptions.py` as `ovb-limit-coverage` is, with its
own seed stream (`tests/unit/test_study_seed_roots.py`). Method-evidence page:
`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md`.

### 5.1 Laws and scenarios

All at n = 2,000 (one n for the record), strengths cf_y 0.3, cf_d 0.2, rho 1 for calibration.
Each scenario reuses a shipped law module, so each law has already passed its estimate's study.

| scenario | law module | fit | parameters (each with lower and upper end) | rows |
| --- | --- | --- | --- | --- |
| S1 fold-evaluated | `_learned_rule_law` non_exceptional, estimated logistic $g$ | V = 10 | `ey_learned_rule` | 2 |
| S2 stacked | `_learned_rule_stacked_law` | `cv_evaluation=False` | the value | 2 |
| S3 split mean | `_learned_rule_split_mean_law`, SPLITS = 5 | `repeats=5` | the value | 2 |
| S4 strata | `_learned_rule_strata_law`, V = 5, STRATA (0, 1, 2) | `strata=` | three strata and the marginal | 8 |
| S5 intermediate | `_learned_rule_intermediate_law` | `intermediate=` | both levels | 4 |
| S6 contrasts | `_learned_rule_contrast_law` with `Static(0)` | `interventions=[Static(0)]` | the value, the contrast with `Static(0)`, the contrast with the natural course | 6 |
| S7 optimal, known $g$ | `_learned_rule_optimal_law` non_exceptional | `OptimalRuleValue()` | lower (fold-norm), upper (exact known) | 2 |
| S8 three arms | `_learned_rule_arms_law` | three arms | the value | 2 |
| S9 optimal, estimated $g$ | `_learned_rule_law` non_exceptional | `OptimalRuleValue()` | lower, upper (majorant) | 2 |

30 calibration rows. The per-draw target of each end is the conservative endpoint at the
realized rules: $\theta_n \pm S\sigma_0\bar\nu_n$, with $\bar\nu_n$ from the law's known $g$ (and
$q$) and the fold rules refitted on a grid (`fold_rule`, `_learned_rule_law.py:468`), and
`truth_varies_by_replicate=True`. The upper ends of S7 and S9 target $\theta_s + S\sigma_0\nu_{\sup}$
(S7) and $\theta_s + S\sigma_0\sqrt{M}$ (S9), with $\theta_s$ the law's optimal value.

### 5.2 Properties and controls

- `interval_calibration`: each row reads the SE ratio band [0.93, 1.07] (99% bootstrap interval)
  and the coverage band [0.92, 0.98], through the shipped `calibration_verdicts`, as
  `ovb_limit_coverage_properties.py` does.
- `inflated_se_control` on every row (SE times 1.5). Target failure: an SE-ratio reading that
  cannot see a wrong standard error. It must rise above the band.
- `exact_endpoint_coverage` on every row: the one-sided limit covers the exact endpoint
  $\theta_n \pm S\sigma_0\nu_n$ at its nominal one-sided level (0.975 at the default
  `level=0.95`; the design test reads it from `bound_limits`), 99% Clopper-Pearson lower bound at
  least 0.96. Target failure: a
  scale below $\nu$.
- `rule_bound_necessity`, at strengths (0.5, 0.5, 1), each control paired with its positive
  arm, requiring a mean displacement of at least 0.25 positive-arm empirical SDs (the threshold
  of `ovb_limit_coverage_properties.py`):

| control | scenario | defect it plants | exact-law displacement (section 0) |
| --- | --- | --- | --- |
| `stratum_share` | S4 | the marginal representer in a stratum (no $1\{S = s\}/p_s$) | about 5.4 SDs |
| `level_mask` | S5 | the representer without $1\{Z = z\}/q_z$ | about 3.7 SDs |
| `difference_known` | S6 | the value's $\nu$ for the contrast with `Static(0)` | about 1.06 value SDs; the design test computes it in the contrast's SD |
| `difference_natural_course` | S6 | the value's $\nu$ for the natural-course contrast (the $-1$ dropped) | about 4.0 value SDs |
| `upper_scale` | S7, S9 | the learned-rule $\nu$ on the upper side | about 1.06 SDs at S9's law; S7's computed by the design test |

No study control for the stacked weights, the split mean or fold locality: equal folds give the
stacked weights no power, the split-mean convexity gap is below the study's resolution, and the
fold-locality pilot measured no difference (section 0). Unit witnesses W2, W1 and W7 carry them.

### 5.3 Ladder, sizing, pass probability, power

Ladder: a 400-draw pilot per scenario to read the SE ratios before the declaration (the
calibration cells are read at the declared size before queuing), then the declared run. Per fit:
n = 2,000, V = 10 (S4: 5), logistic nuisances as each law module declares.

Sizing by the guide's rule (smallest multiple of 400 with family-wise pass probability at least
0.95 under perfect calibration). A normal model of the 99% bootstrap interval with relative SD
$c/\sqrt R$ of the SE ratio, fitted to the guide's quoted points ($c = 0.726$ reproduces 0.80 at
R = 1,600; $c = 0.756$ reproduces 0.95 at R = 2,400), gives per row and for the 30-row family:

| R | row ($c = 0.726$) | family | row ($c = 0.756$) | family |
| --- | --- | --- | --- | --- |
| 3,200 | 0.996 | 0.89 | 0.993 | 0.81 |
| 3,600 | 0.9987 | 0.962 | 0.9971 | 0.916 |
| 4,000 | 0.9996 | 0.988 | 0.99896 | 0.969 |

The coverage band passes with probability above 0.9999 per row at these R. R = 4,000 per
scenario is the provisional size, the smallest multiple of 400 that meets 0.95 under both fits.
The design test computes the exact figure and may lower it to 3,600 only if its computation says
so. Every row passes with probability at least 0.90 well before that.

Control power. The inflated control's SE ratio is about 1.5 with SD about 0.017 at R = 4,000, so it
leaves the band with probability above 0.9999. Each necessity control's displacement is at least
about 1 SD against a threshold of 0.25, with the mean displacement's SE about $1/\sqrt{4000} = 0.016$
SDs, so the power is above 0.9999. The exact-endpoint property at a true coverage of 0.975 has a
99% CP lower bound above 0.96 with probability above 0.999.

### 5.4 Diagnostics (no verdict)

1,000 draws each, reported on the evidence page: `weak_blip` and `exceptional`
(`_learned_rule_law`), S1's fit, reading the gap $\bar\nu/\nu - 1$ and both coverages. At the
exceptional law C3 fails and F27 holds any shortfall.

### 5.5 Comparator, red cells, budget

- Comparator: none. No maintained package computes an omitted-variable bound for a learned-rule
  value; DoubleML's sensitivity analysis covers the interactive regression model's ATE and ATTE,
  not a regime value. The equivalence artifact is empty; nothing is pinned. A missing comparator
  blocks nothing.
- Red-cell reading, declared before the run: a red calibration row is a finite-sample red only
  when the 99% interval of its SE ratio contains 1, its coverage is consistent with 0.95, and
  diagnosis finds no defect. It then goes to `reporting` with owner F27 in the Red-cell owners
  table, and its registry row is not added. Every other red row is a defect suspect, diagnosed by
  paired arms on fresh seeds before any rerun of that cell alone.
- CPU budget: per replicate index across the nine scenarios, about 6 s of fits and per-draw
  truths (S3 about 2 s with five splits; S5 about 1 s), so about 7 CPU-hours at R = 4,000, plus
  0.5 for the diagnostics and 0.7 for the pilots. Declared: 16 CPU-hours.

## 6. Plots and assessment

### 6.1 Per operation, on a learned-rule fit and a fit of the optimal value

| operation | status | evidence |
| --- | --- | --- |
| `omitted_variable_bounds`, point bounds, every setting of 1.1 | supported | W1-W6, W9, W15 |
| one-sided limits and the confidence-limit robustness value | supported | W7, W8, W10, study rows |
| `robustness_value`, `contour_data`, `sensitivity_elements` | supported | W1-W15 through the shared elements |
| `benchmark` | supported when no dropped covariate is a rule input; refused otherwise, `invalid_declaration`, new refusal 2 | W12, W13 |
| `nu2_estimator="doubly_robust"` on the optimal value with an estimated mechanism | refused, `inference_gap`, new refusal 1, roadmap F27 | W11 |
| `nu2_estimator="plugin"` limits with features | unchanged: the configuration refusal, which this plan does not touch | shipped |
| `cluster_variance="jackknife"` limits | unchanged: `inference_gap`, F28 | shipped |
| `evalue` | unchanged: `LEARNED_RULE_EVALUE_REFUSAL`, F27; no E-value of a regime contrast ships | shipped |
| missingness tilt, `tipping_gamma` | unchanged: `LEARNED_RULE_TILT_REFUSAL`, F27 | shipped |
| `simulated_confounding`, `refute` (placebo) | unchanged here; `plan-f4-j4.md` owns their learned-rule compositions | that plan |
| `truncation_curve`, `marginal_bounds`, `nuisance_models`, `score_equations`, `support`, curve refits | unchanged: they do not read the bound | shipped |
| `assess()` | unchanged in code; its sensitivity block now prints the bounds and limits where it printed refusals | sweep kinds |
| `plotting.confounding` | supported: it draws `contour_data` and benchmark marks, both supported now | `tests/unit/test_plotting_confounding.py` (4.7) |
| `plotting.sensitivity` | unchanged: it takes `TruncationCurve`, `MarginalSensitivityBounds` or `MissingnessTilt` | shipped |
| `forest`, `curve`, `influence`, `overlap`, `weights`, `balance`, `learners`, `calibration`, `repeats`, `bootstrap`, `targeting`, `zipper`, `notes` | unchanged: no result class or fit changes | `tests/unit/test_plotting_result_matrix.py` |

### 6.2 Capability sweep (`tests/unit/_capability_sweep_support.py`)

- New kinds, each `_kind(..., *_LIVE, *_PLUGIN_BOUND)`: `learned_rule+stacked`,
  `learned_rule+repeats`, `learned_rule+strata`, `learned_rule+arms3`, `optimal_rule+repeats`,
  `optimal_rule+stacked`, `optimal_rule+arms3`. Fit helpers beside `fit_optimal_rule*`
  (`:599-633`).
- Changed kinds: add `*_PLUGIN_BOUND` to `learned_rule+level` (`:3171`), `optimal_rule+strata`,
  `optimal_rule+known_regimes`, `optimal_rule+intermediate` (`:3175-3180`) and
  `optimal_rule_contrast_study` (`:3353`); add `"benchmark"` to `optimal_rule+estimated_g`
  (`:3348`) and to an EP kind whose modifiers exclude the covariate the sweep drops
  (`learned_rule_ep_sieve` or `learned_rule_ep_learner`, whichever qualifies, or a new
  `learned_rule_ep_benchmark`). Update the comments at `:3130`, `:3170` and `:3172-3174`.
- M8 (`:4001-4053`): remove `optimal_rule+estimated_g` and the EP kind that now benchmarks;
  keep the learned-rule kinds whose rule reads the dropped covariate, with the regex
  alternative `"|benchmark declined: .*this fit's learned rule reads"` in place of
  `"...on a learned-rule fit the refit relearns the rule"`. Re-read the other failure lists
  (`~:3950`) for kinds whose bound rows now answer.
- Plot result matrix: no entry. The owned exemption is `confounding` in `OTHER_INPUTS` of
  `tests/unit/test_plotting_result_matrix.py`, which takes an omitted-variable contour rather
  than a fitted result; its tests are in `tests/unit/test_plotting_confounding.py`.

### 6.3 What is added

Result classes: none. New fields: the seven `SensitivityElements` limit fields;
`FrozenLearnedRule.fold_rules` and `.folds` (PR 3). New keyword: `benchmark(nu_regressor=...)`.
New features: `split_mean`, `stacked_report`, `rule_contrast`, `optimal_rule`. Registry rows: one
`ovb_limit` row per gated scenario.

## 7. Docs

- `docs/technical-reference/validation-methods.md`: "Omitted-variable bounds" (`:890`); the
  learned-rule point-bound section (`:1107`; its table rows `:1149-1150` and conditions
  `:1158-1162`) becomes "The bound of a learned-rule value" with the settings of 1.1, the
  fold-norm limits, C3ν and C4ν; the optimal section (`:1198`; table `:1225-1234`) gains the
  settings, the known-regime contrast, the majorant, the DR rows and the uniform benchmark; the
  limits and evidence paragraph (`:1254`) names the new rows; the SE section (`:1360`) and its
  sources table (`:1449`) cite CCNSS Lemma 3 and Theorem 4 for the fold scale and JCI Theorem 6
  for the fold term.
- `docs/technical-reference/point-treatment-tmle.md`: the learned-rule contract (`:1579`, C1-C6
  at `:1630-1635`: add C3ν and C4ν as bound conditions), the split mean (`:1685`), strata
  (`:1978`), stacked (`:2055`), in-sample (`:2150`), contrasts (`:2227`), natural course
  (`:2301`), arms (`:2345`), optimal (`:2435`), intermediate (`:2597`) and the refusal
  paragraph (`:2726`): each omitted-variable row reads "runs, with its limits".
- `docs/technical-reference/scope-and-refusals.md:113`, `:116`; `hard-stop-review.md:180`.
- `docs/technical-reference/evidence.md`: rows for the new tests and the study.
- `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md` (new);
  `learned-rule-stacked.md:278` and `learned-rule-intermediate.md:249` drop "the bound refuses".
- `docs/technical-reference/cv-tmle.md:157`: the `fold_evaluated_strata` limits sentence, if a
  registered row now covers the S4 configuration.
- `docs/user-guide/learned-rules.md:200`, `:278`: one plain paragraph (data-scientist reader):
  the sensitivity bound works in every setting, its confidence limits are slightly wider than
  the bound because each fold's rule is scored on its own held-out rows, and the benchmark needs
  covariates the rule does not use. Link the technical page; no list of cases.
- Docstrings: `omitted_variable_bounds`, `benchmark` (the new keyword, the rule-input refusal,
  the uniform gains), `sensitivity_elements` (the split mean), `SensitivityElements`,
  `FrozenLearnedRule`, the module docstring (`omitted_variable.py:90-97`), the new module.
- `docs/roadmap.md`: remove the (n2) row (`:1102`); rewrite the omitted-variable paragraph
  (`:1086-1097`) and the "joins part (n2)" sentences (`:935`, `:967`, `:994`, `:1014`) as shipped
  prose; update the X11 header list (`:877`) and F27's "(i2) to (n2)" (`:2540`). F27 gains a row:
  "a doubly robust $\nu^2_{\sup}$ with an estimated mechanism | adaptive-optimum inference | the
  maximum over arms of $1/g$ is not pathwise differentiable at ties, and no read source gives a
  margin condition on $g$ that makes the regret of the estimated vertex rule $o_P(n^{-1/2})$.
  The conservative majorant ships".
- `docs/roadmap-delivered.md`: "X11 part (n2)" linking the roadmap at the last commit that holds
  it.
- `tests/docs_map.py`: `_rule_bound.py` joins the sensitivity area. `tests/prose-report.md`
  refreshed.

## 8. Order of work and PR split

Three cleverly-tmle PRs, in order.

**PR 1: point bounds in every setting. No study.** `_rule_bound.py` (representers, sup scales,
known-mechanism DR); `_learned_rule_gap` and the contrast refusal removed; the split mean as one
draw; the optimal value in every setting and beside known regimes; new refusal 1; the
optimal-value point rows; tests W1-W6, W9, W11, W14, W15 and 4.10; sweep kinds (6.2, the bound
rows); docs for the point bounds; roadmap: the settings leave the (n2) row, which keeps the
limits and the benchmark.

**PR 2: limits.** `fold_norm_scale`, `majorant_nu2`, the exact known upper scale, the limit
fields, `_limit` and the variance rule; registry rows; summaries; tests W7, W8, W10, 4.6; the
study declaration, pilot, design test, run and registration; the evidence page; docs for the
limits.

**PR 3: benchmarks.** `FrozenLearnedRule` matrices, new refusal 2, the uniform gains and
`nu_regressor`; tests W12, W13 and 4.7; M8; docs; the (n2) row leaves the roadmap and
`roadmap-delivered.md` gains its row.

Sharing with the (f4)/(j4) PR. That PR and PR 1 both edit `scope-and-refusals.md:113`,
`point-treatment-tmle.md:2435-2436` and `:2597-2599`, `user-guide/learned-rules.md:200-207` and
`:271-285`, the X11 section of the roadmap (header `:877`, the sentences at `:1012-1014`), the
`learned.py` constants block, and the sweep's `learned_rule+level`, `optimal_rule_contrast_study`
and M8 entries. PR 1 rebases on the (f4)/(j4) PR where they touch the same lines, so it opens
after that PR merges or rebases onto it then. PR 3 lands after the (f4)/(j4) PR as well, because
both read `FrozenLearnedRule` and `freeze_learned_rule`; PR 3 adds fields and leaves the one-rule
replay that (f4)/(j4) reads unchanged. No code of either plan depends on the other.

Other rows: X11 (i2) keeps refusing `repeats` above 1 with clusters upstream; X28 (fold-evaluated
strata) and X82 part G (the `ovb_limit` registry) are shipped and only read; F27 gains a row; F28
keeps the jackknife refusal. None blocks. The release thread: no notebook or callback changes.

## 9. Open questions

1. **$\bar\nu$ or $\nu_{\rm diag}$ for the limits?** Recommendation: $\bar\nu$. It is never looser
   (Jensen), it uses the same per-fold estimates, and it is the tightest scale built from fold
   norms alone. The pilot shows them equal to $10^{-6}$ at the study laws, so the choice costs
   nothing either way and the tighter one is right in general.
2. **The optimal upper limit with an estimated mechanism: the majorant or a refusal?**
   Recommendation: the majorant. It is valid by standard steps, and its excess over $\nu^2_{\sup}$ for the plain value is
   $E[\sum_{a \ne a^\star(W)}(1/g(a \mid W) - 1)]$, 1 at a balanced binary design and 0.25 at
   $g = (0.2, 0.8)$. Refusing would withhold a supported limit.
3. **Where does the doubly robust $\nu^2_{\sup}$ with an estimated mechanism live?**
   Recommendation: F27 (adaptive-optimum inference). It is a learned-policy claim outside the
   published conditions, and its missing argument is a margin bound for a different functional.
   If the research thread finds a source giving that margin bound for $\max_a 1/g$, it moves to
   X11 as a natural extension.
4. **The benchmark's regressor for $r_a(W_{-j})$.** Recommendation: keyword `nu_regressor`,
   default `None` meaning the package's default continuous-outcome learner library, the library
   the fit would use for a continuous $\bar Q$. Examples and the sweep pass a linear regression.
   A fixed parametric default would bias $\lambda^\star$ when $r_a$ is nonlinear.
5. **$\rho$ for the uniform benchmark.** Recommendation: report $\rho = 1$ with a note that no
   single regime defines it; the bound already takes $\lvert\rho\rvert \le 1$ uniformly.
6. **Readings for the local research thread.** (a) JCI Theorem 6, Appendix B: confirm that the
   fold-term step ($\sum_v(P_{n,v} - P)(\varphi_v - \varphi_1) = o_P(n^{-1/2})$ under C3) carries
   to a second fold mean with fold-specific $\hat g_v$. Recommendation: proceed; the step is
   the one the shipped CV-TMLE uses. (b) CCNSS main text Sec 5 (benchmarking), published
   version: confirm that it assumes $m$ does not read the dropped covariate. Recommendation:
   keep new refusal 2 either way; it follows from Theorem 2's short-model functional.
7. **Should the in-sample learned-rule bound also read $\bar\nu$?** Recommendation: no. With one
   rule $\bar\nu = \nu$, and its shipped limits rest on C5a; nothing changes.
