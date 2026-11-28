# X11 part (n2): the learned-rule omitted-variable bound in every setting, with limits and benchmark (plan, rev 2)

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

## Rev 2

Rev 2 resolves every finding of `plan-review-n2.md` (0 blockers, 3 major, 7 minor, 3 nits):
twelve are adopted in full, and finding 7 is adopted except for one sub-point, rejected because
the surface it names does not exist at 415fca9.

| finding | verdict | what changed | sections |
| --- | --- | --- | --- |
| 1 (major): stratum share missing from the fold-norm, known and majorant curves | adopted. The pooled-share term enters every stratum curve: $-\bar\nu_s w(1\{S = s\} - p_s)/p_s$ on the fold-norm scale, $-2\nu^2_{\sup,s}w(\cdot)/p_s$ and $-2M_s w(\cdot)/p_s$ on the squared upper scales. The known upper scale is no longer called remainder-free under strata. W8's Gateaux check runs on stratified, intermediate and three-arm frames, with a mutation that drops the share term | 2.2, 2.7, 3.1, 4.2 |
| 2 (major): exact-endpoint gate fragile, missing from the sizing and the red-cell reading | adopted, through the diagnostic option. Exact-endpoint coverage becomes a declared diagnostic. Two gated checks measure what it targeted, a scale below $\nu$: a per-draw `scale_ordering` exactness gate on the truths ($\nu_n \le \bar\nu_n$, $\nu^2_{\sup} \le M$), and the calibration rows' bias rule, which resolves an undershoot of about 0.21 end SDs. The gated families together pass with probability 0.967 (pessimistic fit) to 0.986, computed in 5.3. Every family has a red-cell reading declared before the run | 5.2, 5.3, 5.5, 4.9 |
| 3 (major): a notebook and its guide missed; "no notebook change" false | adopted. `docs/examples/treatment-rules.ipynb` (`:1150-1165`) and `docs/development/example-notebooks.md:319` join section 7, split across PRs 1 to 3. The slow notebook test joins 4.11. Section 8 says that every PR touching the notebook coordinates with the 0.2.9 release thread before it merges | 4.11, 7, 8 |
| 4 (minor): pins, sources and docs missing from the lists | adopted: the eight test pins, `_summary/vocabulary.py:4445-4457`, `tests/unit/summary_fixtures/sensitivity.py:225`, `evidence.md:203`, `:206`, `hard-stop-review.md:159` and `roadmap.md:114` | 3.4, 4.10, 7 |
| 5 (minor): refusal 1 names only the plain value, and its reason overreaches | adopted. The text speaks of the setting's $\nu^2_{\sup}$ and majorant. The reason is now: at ties the estimated vertex rule has no limit (the exceptional-law obstacle of F27's first row), and near ties a margin condition on $g$ is an extra assumption the fit cannot check. JCI Lemma 1 transfers analytically to a blip of $1/g$, so the plan no longer says that no source gives a margin bound. The F27 row changes with it | 1.2, 2.8, 7 |
| 6 (minor): refusal 2's reason overstated and resting on the unread main text | adopted. The reason is now "another target": the short model estimates the value of the regime averaged over the dropped covariates given the rest. This matches the shipped `_axis_benchmark_refusal` (`omitted_variable.py:3567-3581`). "No meaning" is dropped, and Q6(b) stays a confirming read | 1.2, 2.9, 9 |
| 7 (minor): uniform-benchmark spec gaps | adopted except one sub-point. Adopted: the `BenchmarkResult` fields are specified; the inner maximum is restated (vertex of the largest coefficient when that coefficient is at least 0) and faces are enumerated for contrasts; W13 runs with K = 3; M8 reclassifies the optimal kinds by mechanism. Rejected: "`contour_data(benchmark_covariates=...)` cannot pass `nu_regressor`". At 415fca9 `contour_data` (`omitted_variable.py:3873-3884`) has no benchmark argument, and `plotting.confounding` draws marks from `BenchmarkResult` objects the caller computed. `SensitivityFacade.benchmark` binds `benchmark`'s own signature (`assessment.py:3331`, `_validate_benchmark_arguments`), so it forwards the keyword, and a test pins that. `assess()` never chooses benchmark covariates (`assessment.py:3535`), so it never runs the default library unasked | 2.9, 3.2, 4.5, 6.2 |
| 8 (minor): variance rule of a single-split clustered fit | adopted. The limit SE reads the estimate's own rule. A single fold-evaluated split uses `cross_validated_variance(curve, folds, cluster)` (`tmle.py:8786`); a single stacked split uses `influence_variance(curve, cluster)`; `repeats` above 1 uses the `mean_over_splits` rule (`tmle.py:4111`), whose fit refuses clusters. W8's zero-strength equality runs on a clustered fit | 2.3, 3.2, 4.2 |
| 9 (minor): scope statements that disagree | adopted. One plug-in reading: the shipped plug-in rule (`:1855-1905`) is unchanged in every branch. The in-sample aside is made true rather than deleted: scenario S10 (the in-sample optimal value, estimated $g$) is added, so the in-sample optimal limits get a registered row. Every unmeasured configuration prints the registry's unlicensed label | 1.2, 3.4, 5.1, 6.1 |
| 10 (minor): default regressor | adopted. The routing of finding 7 is done (facade signature binding, pinned by a test), so the library default stays. Statistical reason: a fixed parametric default biases $\lambda^\star$ when $r_a$ is nonlinear | 9 |
| 11 (nit): necessity displacements not in value SDs | adopted, with the cause corrected. Rev 1 used $S = \sqrt{c_Y^2c_D^2/(1 - c_D^2)} = 0.289$ in place of the package's $\lvert\rho\rvert\sqrt{c_Y c_D/(1 - c_D)} = 0.707$ (`omitted_variable.py:2845`). The values are now 2.59 and 9.78 value SDs, as the review's `exact.py` gives, and about 13 and 9 for the two proxies | 0, 5.2 |
| 12 (nit): coherence guard | adopted: W16 | 4.2 |
| 13 (nit): one sizing cell | adopted; the table is recomputed for 32 rows | 5.3 |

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
| control displacements | exact law non_exceptional at the limit rule $1\{0.1 + W_1 > 0\}$, strengths (0.5, 0.5, 1) | $\nu^2 = 1.884$, $\nu^2_{\sup} = 2.211$, $\nu^2$ of the contrast with `Static(0)` 2.211, of the natural-course contrast 0.884, $\sigma^2 = 0.227$, SD of the value at n = 2,000 0.0149. Displacements of the upper end at the package's multiplier $S = \lvert\rho\rvert\sqrt{c_Y c_D/(1 - c_D)} = 0.707$ (`omitted_variable.py:2845`), in value SDs: upper_scale and difference vs `Static(0)` 2.59, difference vs natural course 9.78 (both reproduced by the review's `exact.py`); stratum_share about 13 and level_mask about 9, proxies scaled from the marginal SD (the design test computes them in each estimate's own SD) |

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
| limits of the learned-rule bound (fold-evaluated, stacked, split mean, strata, arms, intermediate, contrasts) | ships | point bound keeps the exact $\nu$. Limits are about $\psi \mp S\sigma\bar\nu$, with $\bar\nu = \sum_v\omega_v\lVert\alpha_v\rVert$ and each $\lVert\alpha_v\rVert^2$ estimated by the Lemma 3 score on fold $v$'s validation rows only. Conservative for the exact endpoint, since $\nu \le \bar\nu$; the gap vanishes under C3 | the setting's representer, split into its fold pieces | W7, W8, W16 |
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
shipped plug-in rule for a plug-in $\nu^2$ with features (`:1855-1905`: `configuration_refusal`,
and the mechanism term and correction where the shipped code computes them), unchanged in every
branch; the known-treatment benchmark refusal
(`:3530-3545`); the `repeats` above 1 with clusters refusal of the fit itself (X11 (i2)); the
natural-course refusal. `_refuse_learned_rule_comparators` belongs to `plan-f4-j4.md`.

**New refusal 1: the doubly robust $\nu^2_{\sup}$ with an estimated mechanism.** Replaces
`OPTIMAL_RULE_DOUBLY_ROBUST_NU2` (`learned.py:324-335`). It is raised in every setting of 2.6
whenever a mechanism that the setting's $\nu^2_{\sup}$ reads (the treatment mechanism, and with
an intermediate its mechanism) is estimated:

```python
OPTIMAL_RULE_DOUBLY_ROBUST_NU2 = Refusal(
    RefusalReason.INFERENCE_GAP,
    "nu2_estimator='doubly_robust' on the bound of the value of the optimal rule with an "
    "estimated treatment mechanism: the upper side reads the setting's nu^2_sup, the mean over "
    "W of the largest second moment over arms, which belongs to the least likely arm. A doubly "
    "robust estimate scores the arm that the estimated mechanism ranks least likely. Where arms "
    "tie, as at every row of a balanced randomized design, that ranking has no limit, so the "
    "estimate has no limiting influence curve. Near a tie it falls short of nu^2_sup by the "
    "ranking's regret, which is negligible only under a margin condition on the treatment "
    "mechanism, an assumption the fit cannot check (F27 in docs/roadmap.md).",
    alternative=(
        "Pass nu2_estimator='auto', which reads the plug-in nu^2_sup for the point bound and, "
        "for the confidence limit, the setting's doubly robust majorant of it, which needs no "
        "ranking. Or supply the known treatment mechanism, under which the doubly robust "
        "estimate is exact."
    ),
    roadmap="F27",
)
```

Why it needs new theory (section 2.8). At a tie the vertex rule $\arg\min_a\hat g(a \mid W)$
has no limit. That is the exceptional-law obstacle of F27's first row, for which no read source
gives a CV interval. Away from ties, JCI Lemma 1 is an analytic bound that transfers to the blip
$1/g(1 \mid W) - 1/g(0 \mid W)$, so a margin condition on $g$ with a rate on $\hat g$ would make the
regret $o_P(n^{-1/2})$. That margin condition is an extra assumption that no fit diagnostic
checks, and it fails at the leading use, an estimated $g$ in a randomized design. There the
estimate is biased downward, which is the anti-conservative direction for an upper bound. The
majorant (2.7) gives a valid limit without the condition.

**New refusal 2: benchmarking covariates the learned rule reads.** Replaces the three benchmark
refusals above for every learned-rule fit, the in-sample one included, whenever a named
covariate is an input of the rule. Every loss but `"ep"` reads every adjustment covariate; `"ep"`
reads its `modifiers` only (`learned.py:410` and following):

```python
def learned_rule_benchmark_refusal(read: Sequence[str]) -> Refusal:
    names = ", ".join(repr(name) for name in read)
    return Refusal(
        RefusalReason.INVALID_DECLARATION,
        f"benchmark refits the model without {names}, and this fit's learned rules read "
        f"{'it' if len(read) == 1 else 'them'}, so the short model would estimate another "
        "target: the value of the rules averaged over the dropped covariates given the rest, "
        "not the value of the rules. The benchmark compares two fits of one parameter.",
        alternative=(
            "Benchmark covariates the rules do not read: fit LearnedRule(loss='ep', "
            "modifiers=...) with modifiers that exclude them, or benchmark the value of the "
            "optimal rule (OptimalRuleValue), whose gains are uniform over rules of the "
            "remaining covariates."
        ),
    )
```

The reason is the shipped `_axis_benchmark_refusal`'s (`omitted_variable.py:3567-3581`): "the
declared regime reads them, so the short model would estimate another target". With $W_j$
observed, $f \mapsto E\sum_a g^\star(a \mid W)f(a, W_{-j})$ is a continuous linear functional on
the short space, and its short value is the value of the averaged regime
$E[g^\star(a \mid W) \mid W_{-j}]$. That is another target, and its $\Delta\psi$ would mix the
rules' use of $W_j$ with confounding. This corrects the roadmap row, which says that holding
the rules fixed suffices and that the in-sample benchmark is well posed. Both hold only when no
rule reads the dropped covariates. The reason rests on the shipped refusal's argument and not on
an unread main-text passage, so Q6(b) only confirms it.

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

Stratum share. For a stratum parameter the shipped estimate is $\hat\nu^2_s = \hat F/\hat p_s^2$,
with the pooled weighted share $\hat p_s$ (`_restrict_to_stratum`, `omitted_variable.py:2093-2122`).
Its curve carries the share term $-2\nu^2_s w(1\{S = s\} - p_s)/p_s$ (`:1878-1883`,
`_conditioning_share_influence`, `:2402`). Each fold's stratum norm reads the same pooled share,
$\hat\nu_{v,s} = \hat F_v^{1/2}/\hat p_s$, and $\partial\nu_{v,s}/\partial p_s = -\nu_{v,s}/p_s$. So the
curve of $\hat{\bar\nu}_s = \sum_v\omega_v\hat\nu_{v,s}$ is $c_i$ computed from $\hat F_v$
(the fold term divided by $p_s$) plus the share term

$$-\bar\nu_s\,w_i(1\{S_i = s\} - p_s)/p_s.$$

A fold-specific share would break the exact ordering $\bar\nu_s \ge \nu_s$, which Minkowski
gives only for a common $p_s$, so the pooled share is the right choice. The masked $\sigma^2$ of a
stratum is the unconditional mean $E[1\{S = s\}r^2]$ (`:1809`), whose shipped curve needs no share
term. It covaries with the share term, and the delta method on the full stack carries that
covariance. No other setting has an estimated share: the intermediate's $q_z$ and the arms'
one-hot densities enter through the representer, and their curves are the fold scores.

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
where $\widehat{\rm se}^2$ is the variance rule that produced the estimate's own variance, applied
to the curve $D_\psi \pm {\rm curve}(\bar B)$, formed in the scaling that rule reads and passed with the
same folds and cluster. The fold-evaluated fit stores $\phi_i = (n/(Vn_v))D_i$ and applies
`cross_validated_variance` to the fold curve $D$ (`tmle.py:8374-8378`, `:8786`), so the bias
curve $c_i$ of 2.2 is put on the same scale as $D$ before the call. The rules are:

- one fold-evaluated split: `cross_validated_variance(curve, folds, cluster)` (`tmle.py:8786`,
  in `_average_over_folds`, `:8722`), cluster sums included;
- one stacked split: `influence_variance(curve, cluster)`;
- `repeats` above 1: the `mean_over_splits` rule (`tmle.py:4111`, `learned.py:1492`):
  `_second_moment_over_n_squared` (`tmle.py:8374-8381`) or `influence_variance`. Clusters
  cannot occur here, because the fit refuses `repeats` above 1 with clusters (`tmle.py:4096-4097`).

Today `_bound_std_error` (`omitted_variable.py:3070-3073`) uses `influence_variance` with the
cluster for every bound. Learned-rule fits with `id=` reach the bound (`:463-464`), so the
cluster-aware single-split rule above is required. At zero strength the limits equal the
estimate's CI exactly. The interval reference (t, range-logit, MOVER) is the one `_limit` already reads (`omitted_variable.py:3095`).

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
intermediate is present and declared known): without strata, $\nu^2_{\sup,K}$ is the mean of a
known function $h(W)$, estimated by $P_nh$ with curve $h - P_nh$ and no nuisance remainder. For
a stratum, $\nu^2_{\sup,s} = P_n[1\{S = s\}h]/\hat p_s^2$ with an estimated share, so its curve is
$(1\{S = s\}h - \hat H)w/\hat p_s^2 - 2\nu^2_{\sup,s}w(1\{S = s\} - p_s)/p_s$, by the delta
method. There is still no nuisance remainder.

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
$-\sum_a E[\kappa_a g_0(1/\hat g(a) - 1/g_0(a))^2]$. For a stratum,
$M_s = E[1\{S = s\}(\sum_a\kappa_a/g(a) - k_0)]/p_s^2$, and its curve adds
$-2M_s w(1\{S = s\} - p_s)/p_s$. At a balanced binary design $M = 3$ against
$\nu^2_{\sup} = 2$; at $g = (0.2, 0.8)$, $5.25$ against $5$. The point upper bound keeps the plug-in
$\nu^2_{\sup}$; only the limit reads $M$. The upper limit covers $\theta_s + S\sigma\nu_{\sup}$
under the regret condition of 2.6, and covers it conservatively.

In sample (`cross_fit=False`, scenario S10), the majorant's scores use the in-sample $\hat g$,
and its expansion needs the Donsker condition C5a that the in-sample estimate already needs.

Why a majorant rather than the exact $\nu^2_{\sup}$: section 2.8. Why not refuse the upper limit
with an estimated mechanism: the majorant is a valid conservative limit built from standard steps,
and refusing would withhold a supported claim.

### 2.8 The doubly robust $\nu^2_{\sup}$

With every mechanism known, the Lemma 3 score at the known vertex regime
$d^\star_0(W) = \arg\min_a g_0(a \mid W)$ has mean $E[1/g_0(d^\star_0)] = \nu^2_{\sup}$ exactly; ties are
broken by the lowest arm code, and the value does not depend on the choice. Each setting of 2.6
uses its own vertex: $\arg\min_a g_0q_z$ at a level, the stratum share as in 2.7, and the contrast
vertex $\arg\max_b(1 - 2K(b))/g_0(b)$. No nuisance is estimated, so
`nu2_estimator="doubly_robust"` ships there, on the point and on the limits.

With an estimated mechanism, the score at $\hat d^\star = \arg\min_a\hat g$ has mean
$\nu^2_{\sup} - R(\hat d^\star) - E[g_0(\hat\alpha - \alpha)^2]$, where $R \ge 0$ is the regret of the
vertex rule. Two obstacles stand in the way, and either one blocks an interval:

- **Ties.** Where two arms tie in $g_0$ on a set of positive mass (every row of a balanced
  randomized design), $R = 0$ there, but $\hat d^\star$ has no limit. Its score then has no
  limiting influence curve, which is the condition C3 that the CV-TMLE fold term needs. This is
  the exceptional-law obstacle of F27's first row, for which no read source gives a CV interval.
  Luedtke and van der Laan (2016) give a stabilized online estimator for the outcome value
  (Sec 4.2 and 5, as F27's first row records), which X11 (f2b) holds. No read source applies it
  to this functional.
- **Near ties.** JCI Lemma 1 bounds the regret of a plug-in rule by its blip error and the
  margin. It is analytic, so it transfers to the blip $1/g(1 \mid W) - 1/g(0 \mid W)$ (and to
  pairwise blips over $K$ arms). With a margin exponent $\gamma$ and an $L^2$ rate on $\hat g$, the
  regret is $o_P(n^{-1/2})$. That margin condition is an assumption on the design that the fit
  does not state and cannot check, and it fails at the leading use. The error is downward, which
  is anti-conservative for an upper bound.

So the request is refused (new refusal 1) under F27, and the majorant of 2.7 is the
alternative.

### 2.9 Benchmarks

Learned-rule value. The long model is the fit. The short model drops $W_j$ and refits $\bar Q_s$
and $g_s$, holding every fold rule of every split fixed at every row. When no rule reads $W_j$,
$g^\star$ is a function of $W_{-j}$, the functional is a regime functional of the short model, and
the shipped gain formulas apply at the combined representer (`benchmark`, `:3610`): $\text{gain}_Y$
from $\sigma^2$, $\text{gain}_D = \nu^2_{\rm long}/\nu^2_{\rm short} - 1$ (`:3353`), and $\rho$ from
$\Delta\psi$. When a rule reads $W_j$, the short model would estimate another target (new
refusal 2).

Optimal value. The upper side is uniform over regimes, so its benchmark is uniform over the
regimes for which the short model is defined, those measurable in $W_{-j}$:

- $\text{gain}_Y$ does not depend on the regime (shipped).
- With $r_a(W_{-j}) = E[1/g(a \mid W) \mid W_{-j}]$, $\nu^2_{L,\pi} = E\sum_a\pi(a)^2 r_a$ and
  $\nu^2_{s,\pi} = E\sum_a\pi(a)^2/g_s(a \mid W_{-j})$. $\lambda^\star = \sup_\pi\nu^2_{L,\pi}/\nu^2_{s,\pi}$
  solves $F(\lambda) = E\big[\max_{\pi\in\Delta}\sum_a\pi(a)^2c_a(\lambda)\big] = 0$ with
  $c_a = r_a - \lambda/g_s(a)$ (Dinkelbach). $F$ is decreasing and continuous, and a
  one-dimensional root search finds the root.
- Inner maximum for a value. If $\max_a c_a \ge 0$, the maximizer is the vertex of the largest
  coefficient, with value $\max_a c_a$. If every $c_a < 0$, the quadratic is concave and its
  maximizer is interior, $\pi_a \propto 1/c_a$, with value $1/\sum_a(1/c_a)$. (Rev 1's "any
  positive coefficient makes its vertex the maximizer" was wrong: the review's `dink.py` found 8
  of 300 laws where it gives another $\lambda^\star$.)
- Inner maximum for a contrast with $K$: $\max_\pi\sum_a c_a(\pi(a) - K(a))^2$ is indefinite in
  general. It is solved by enumerating the $2^{K_{\rm arms}} - 1$ faces of the simplex: on each face,
  solve the equality-constrained stationary point in closed form (one linear equation in the
  multiplier), keep the feasible points, and add the vertices. Then take the maximum. With all
  $c_a < 0$ the maximum is 0, at $\pi = K$.
- $\text{gain}_D = \lambda^\star - 1$.
- In each setting of 2.6, $1/g(a)$ becomes that setting's per-arm second moment, in the long and
  the short model alike: $1/(g(a)q(z \mid a, W))$ at a level, and $1\{S = s\}/(g(a)p_s^2)$ in a
  stratum (the short refit keeps the strata, which are not benchmark covariates).
- $\hat r_a$ is a cross-fitted regression of $1/\hat g(a \mid W)$ (the long fit's cross-fitted
  mechanism) on $W_{-j}$, through the new keyword `nu_regressor` (section 9, question 4).
  Reading $1/g(a \mid W)$ with $W$-measurable $\pi$ would overstate the gain, because
  $W$-measurable regimes are not defined in the short model.
- `BenchmarkResult` (`omitted_variable.py:3317-3330`) for the uniform benchmark:
  `nu2_long` and `nu2_short` hold $\nu^2_{L,\pi^\star}$ and $\nu^2_{s,\pi^\star}$ at the maximizing
  regime $\pi^\star$, so that `gain_d` $= \lambda^\star - 1$ by the shipped formula.
  `sigma2_long` and `sigma2_short` are as shipped. `psi_long` is the fit's estimate. `psi_short`
  is the short refit's estimate of the optimal value over rules of $W_{-j}$: the refit relearns
  the rule without $W_j$, which is well posed here because the optimal value's target is defined
  on any covariate set. `delta_psi = psi_long - psi_short` is reported and not read. `rho = 1`,
  the uniform worst case, because no single regime defines it. The summary says so in a note.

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
  with fold $v$'s rows only. For a stratum it divides by the pooled share and adds the share
  term of 2.2 through `_conditioning_share_influence` (`:2402`).
- `sup_rule_nu2(...) -> tuple[float, FloatArray | None]`: generalizes `_sup_rule_nu2`
  (`:1961-1995`) to the table of 2.6, with a comparator column, and returns the curve of 2.7 for
  a known mechanism, with the stratum share term.
- `majorant_nu2(...) -> tuple[float, FloatArray]`: section 2.7, Lemma 3 arm scores, with the
  stratum share term.
- `vertex_rule_nu2(...)`: the known-mechanism doubly robust score of 2.8.
- `uniform_gains(long, short, regressor, ...) -> UniformGains` (frozen dataclass: `lambda_star`,
  `regime: FloatArray`, `nu2_long`, `nu2_short`): section 2.9. It holds the closed-form inner
  maximum for a value and the face enumeration for a contrast.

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
  `_side_scale` (`:3076`). `_bound_std_error` (`:3070`) takes the estimate's own variance rule
  (2.3): `cross_validated_variance(curve, folds, cluster)` on one fold-evaluated split,
  `influence_variance(curve, cluster)` on one stacked split, and the `mean_over_splits` rule on
  `repeats` above 1. Every non-rule bound keeps `influence_variance` as now. The rule is read from
  the learned-rule record (`result.extra["learned_rule"]`, the scheme and the folds), so the
  limits at zero strength reproduce `estimate.ci`.
- `_robustness_values` (`:3150`): the confidence-limit robustness value reads the limit scale.
- `benchmark_refusal` (`:3499`): the learned-rule block (`:3523-3529`) returns new refusal 2
  only when a named covariate is a rule input, and `None` otherwise; the optimal value passes
  with an estimated $g$; the known-treatment refusal follows as now.
- `benchmark` (`:3610`): a learned-rule fit refits through `estimator.refit` with
  `learned_rule=FrozenLearnedRule(...)` carrying the fold-rule matrices and the fit's folds,
  asserts the refit's matrices equal the stored ones (a package defect if not), and reads the
  combined elements. The optimal value refits the short model as an optimal-value fit, calls
  `uniform_gains`, and fills `BenchmarkResult` as 2.9 says. New keyword `nu_regressor: Any = None`
  (section 9, question 4). Passing it to any other fit raises `ValueError`.
  `SensitivityFacade.benchmark` binds `benchmark`'s own signature
  (`assessment.py:3331`, `_validate_benchmark_arguments`), so it forwards the keyword unchanged.
  `contour_data` (`:3873-3884`) takes no benchmark argument, and `plotting.confounding` draws
  marks from `BenchmarkResult` objects the caller computed, so neither needs the keyword.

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
- `src/cleverly/_summary/vocabulary.py:4445-4457`: delete the texts of
  `limits_withheld_learned_rule` and `limits_withheld_optimal_rule`. Add a note text for the
  fold-norm scale and for the uniform benchmark's $\rho$. Update
  `tests/unit/summary_fixtures/sensitivity.py:225` (the `bounds_learned_rule` case), which now
  prints limits.
- `src/cleverly/validation/_interpretation.py`: `_LR_OVB_CELLS` and `_lr_rows()` beside
  `_SG_OVB_CELLS` (`:1428`) and `_sg_rows` (`:1490`), one `ovb_limit` `VerdictEvidence` per
  gated scenario of section 5, `rule` the feature-joined string, `CalibrationScope` with
  `cross_fitting={"on"}` (`{"off"}` for the in-sample cell S10), `n_min=2000`, the learners and arms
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
  in the row weights (rules and $\hat g$ held, the share recomputed) to $10^{-6}$. It runs on the
  fold-evaluated, stacked, split-mean, stratified (each stratum), intermediate (both levels) and
  three-arm frames. It also runs on the known-mechanism and majorant upper curves of the optimal
  value, marginal and per stratum. Mutations that must fail it: drop the $\sigma^2$ term, drop the
  $\omega_v n w_i/W_v$ factor, and drop the stratum share term (on the stratified frame, whose
  shares are 0.25, 0.35 and 0.40, so that the term is nonzero). At zero strength both limits
  equal the CI to $10^{-12}$ on the fold-evaluated, stacked and split-mean fits and on a clustered
  single-split fit (`id=` with unequal cluster sizes, where `cross_validated_variance` with the
  cluster differs from the row rule). A mutation that reads the row rule there must fail. On the
  in-sample fit the limit fields are `None` and the shipped limits are unchanged.
- **W16 coherence.** On the exact frames of W1 to W6 and on the optimal frames, for strengths on
  the grid $c_Y, c_D \in \{0, 0.05, 0.1, 0.2, 0.3\}$, $\rho \in \{-1, 1\}$: the lower limit is at
  most the lower point bound, and the upper limit is at least the upper point bound. The review's
  `nubar.py` found no violation by $z$ standard errors over 800 simulated draws; this test keeps
  the property on fixed frames.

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
  Mutation: vertices only return 0.5 and fail. The same check runs with three arms, on a law
  where the largest coefficient is not the only positive one (the case rev 1's wording got
  wrong), and for a contrast with `Static(0)` and with a stochastic $K$, against a brute-force
  grid on the simplex. The fields of `BenchmarkResult` satisfy `gain_d = nu2_long / nu2_short - 1
  = lambda_star - 1`, and `rho == 1`.
- **Keyword routing.** `fit.sensitivity.benchmark(..., nu_regressor=LinearRegression())` reaches
  `uniform_gains` with that learner, and `nu_regressor` on a non-optimal fit raises
  `ValueError`.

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

Computes each calibration row's pass probability (SE-ratio band, coverage band and bias
equivalence) and the products of 5.3, each necessity control's exact-law displacement and
power, the inflated control's power, and the product over every gated family. It asserts that
the declared R is the smallest multiple of 400 at which the calibration family reaches 0.95 and
every gated family together reaches 0.90 (section 5.3).

### 4.10 Pins that change with the removed refusals

`tests/unit/test_learned_rule_bound.py:634` (`TestThePointBoundOnly`: becomes the limit tests),
`tests/unit/test_optimal_rule_sensitivity.py:573` (`TestTheBoundRefusals`),
`tests/unit/test_learned_rule_refusals.py:834-883`, `tests/unit/test_learned_rule_optimal.py:770`,
`tests/unit/test_learned_rule_optimal_compositions.py:1055`, `tests/unit/test_learned_rule_arms.py:734`,
`tests/unit/test_learned_rule_intermediate.py:680-691`, `tests/unit/test_learned_rule_stacked.py:473`,
`tests/unit/test_learned_rule_split_mean.py:22` and `:460-466`, `tests/unit/test_learned_rule_strata.py:648`,
`tests/unit/test_learned_rule_in_sample.py:198`, and `tests/unit/test_learned_rule_contrast.py:303`
(`limit_refusal is not None`). The implementer reruns `grep -rn "(n2)"` and a grep of each removed
constant over `tests/` before handoff and adds any further hit. Each pin of a removed text becomes a
test that the request runs; the pins of new refusals 1 and 2 are added.

### 4.11 Checks before handoff

`pytest -q -n auto --dist loadgroup` (the fast suite); `ruff format` and `ruff check` over the
tree; `mypy`; `nox -s docs`; `python -m tests.prose` and `--update`;
`python -m tests.docs_impact --worktree --body-file <draft>`. Each PR that edits
`docs/examples/treatment-rules.ipynb` (section 7) also runs
`pytest -q tests/unit/test_documentation_runtime.py -k treatment-rules -m slow`.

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
| S10 optimal, in sample, estimated $g$ | `_learned_rule_in_sample_law` | `OptimalRuleValue()`, `cross_fit=False` | lower (in-sample, $\bar\nu = \nu$, C5a), upper (majorant) | 2 |

32 calibration rows. The per-draw target of each end is the conservative endpoint at the
realized rules: $\theta_n \pm S\sigma_0\bar\nu_n$, with $\bar\nu_n$ from the law's known $g$ (and
$q$) and the fold rules refitted on a grid (`fold_rule`, `_learned_rule_law.py:468`), and
`truth_varies_by_replicate=True`. The upper ends of S7, S9 and S10 target $\theta_s + S\sigma_0\nu_{\sup}$
(S7) and $\theta_s + S\sigma_0\sqrt{M}$ (S9, S10), with $\theta_s$ the law's optimal value. The
stratum targets use the law's true shares $p_s$. Every configuration that no scenario measures
(three arms with strata, a level of an intermediate on the optimal value, and so on) prints the
registry's unlicensed label, as a feature-joined rule with no `ovb_limit` row does today
(`cv-tmle.md:157`).

### 5.2 Properties and controls

Gated families:

- `interval_calibration`: on each row, the SE-ratio band [0.93, 1.07] (99% bootstrap interval),
  the coverage band [0.92, 0.98], and the standardized-bias equivalence (99% Student interval
  inside $\pm 0.25$ empirical SDs, `Margins()` defaults, `tests/studies/evidence/registry.py`),
  through the shipped `calibration_verdicts`, as `ovb_limit_coverage_properties.py` does.
- `inflated_se_control` on every row (SE times 1.5). Target failure: an SE-ratio reading that
  cannot see a wrong standard error. It must rise above the band.
- `scale_ordering`, an exactness gate read by code in every draw: at the truth,
  $\nu_n \le \bar\nu_n$ for every learned-rule parameter (per stratum with the true share), and
  $\nu^2_{\sup} \le M$ on the upper ends of S9 and S10, each with the named floor $10^{-12}$.
  Target failure: a truth module or a setting in which the scale that the limits read falls
  below the exact scale.
- `rule_bound_necessity`, at strengths (0.5, 0.5, 1). Each control is paired with its positive
  arm on the same draw, and the shipped `necessity_verdicts` rule applies: the positive arm's
  bias is equivalent, the control's is discriminated, and the least displacement over labels is
  at least 0.25 positive-arm empirical SDs (the threshold of `ovb_limit_coverage_properties.py`).

| control | scenario | defect it plants | exact-law displacement (section 0) |
| --- | --- | --- | --- |
| `stratum_share` | S4 | the marginal representer in a stratum (no $1\{S = s\}/p_s$) | about 13 value SDs (proxy) |
| `level_mask` | S5 | the representer without $1\{Z = z\}/q_z$ | about 9 value SDs (proxy) |
| `difference_known` | S6 | the value's $\nu$ for the contrast with `Static(0)` | 2.59 value SDs; the design test computes it in the contrast's SD |
| `difference_natural_course` | S6 | the value's $\nu$ for the natural-course contrast (the $-1$ dropped) | 9.78 value SDs |
| `upper_scale` | S7, S9 | the learned-rule $\nu$ on the upper side | 2.59 value SDs at S9's law; S7's computed by the design test |

What the exact-endpoint check of rev 1 targeted, a limit scale below $\nu$, is measured by two
gated checks. `scale_ordering` holds the truths' ordering in every draw. The calibration rows'
bias rule ties the estimated scale to $\bar\nu_n$. At the calibration strengths
($S = 0.274$, $S\sigma_0\bar\nu \approx 0.179$, end SD about 0.015), a row whose true standardized
bias is 0.15 passes the bias rule with probability 0.9999 and one at about 0.21 with
probability one half. So an estimated scale more than about 1.8% below $\bar\nu_n$ fails with
probability at least one half, and one 2.5% below fails with probability near 1. The rev 1
exact-endpoint gate would have failed only below about 2.3% (its 99% CP bound of 0.96 at
R = 4,000 needs one-sided coverage of at least 0.9673, and S1's own fold gap gives a cushion of
0.16 SDs). The gated reading is therefore at least as sensitive, without the one-sided skew
exposure the review measured: at a true one-sided coverage of 0.972 the 32-row exact family would
pass with probability about 0.34.

Diagnostic (no verdict): `exact_endpoint_coverage` on every row. It reports the one-sided
coverage of the exact endpoint $\theta_n \pm S\sigma_0\nu_n$ at the limit's nominal one-sided level
(0.975 at the default `level=0.95`) with its 99% Clopper-Pearson interval. Its reading is
declared in 5.5.

No study control for the stacked weights, the split mean or fold locality: equal folds give the
stacked weights no power, the split-mean convexity gap is below the study's resolution, and the
fold-locality pilot measured no difference (section 0). Unit witnesses W2, W1 and W7 carry them.

### 5.3 Ladder, sizing, pass probability, power

Ladder: a 400-draw pilot per scenario reads the SE ratios and the standardized biases before
the declaration (the guide's rule to read calibration cells at the declared size before
queuing), then the declared run. Per fit: n = 2,000, V = 10 (S4: 5; S10: in sample), with the
logistic nuisances each law module declares.

Sizing. A normal model of the 99% bootstrap interval, with relative SD $c/\sqrt R$ of the SE
ratio, is fitted to the guide's quoted points. $c = 0.726$ reproduces 0.80 at R = 1,600, and
$c = 0.756$ reproduces 0.95 at R = 2,400. The SE-ratio rule then gives, per row and for the 32-row
family (the review's `pass.py`, re-run for 32 rows):

| R | row ($c = 0.726$) | family | row ($c = 0.756$) | family |
| --- | --- | --- | --- | --- |
| 3,200 | 0.996 | 0.880 | 0.9922 | 0.779 |
| 3,600 | 0.9987 | 0.958 | 0.9971 | 0.912 |
| 4,000 | 0.9996 | 0.986 | 0.9990 | 0.967 |

The other gated families at R = 4,000 and nominal behaviour:

- coverage band: above $1 - 10^{-12}$ per row;
- bias equivalence: 1.0 per row at a true standardized bias of 0, and 0.9971 for all 32 rows at
  0.15;
- inflated control: the SE ratio is about 1.5 with SD about 0.017, so the 99% interval leaves the
  band with probability above $1 - 10^{-12}$ per row;
- necessity: each control sits at least 2.59 SDs from its positive arm against a threshold of
  0.25, and the mean displacement's SE is about 0.016 SDs. The positive arm's bias is equivalent
  and the control's is discriminated, each with probability above $1 - 10^{-9}$, so each family
  passes with probability above 0.9999;
- `scale_ordering`: a theorem at the truth, so it passes with probability 1 unless there is a
  defect.

The product over every gated family is 0.967 under the pessimistic fit and 0.986 under the
other, above the 0.90 the review asks for and the 0.95 of the guide's calibration rule. R = 4,000
per scenario is the smallest multiple of 400 at which the calibration family reaches 0.95 under
both fits (3,600 gives 0.912 under the pessimistic one). The design test (4.9) recomputes all of
this and asserts it.

### 5.4 Diagnostics (no verdict)

- `exact_endpoint_coverage` on the 32 rows, from the same draws (5.2).
- 1,000 draws each, reported on the evidence page: `weak_blip` and `exceptional`
  (`_learned_rule_law`) with S1's fit, reading the gap $\bar\nu/\nu - 1$ and both coverages. At
  the exceptional law C3 fails, and F27 holds any shortfall.

### 5.5 Comparator, red cells, budget

- Comparator: none. No maintained package computes an omitted-variable bound for a learned-rule
  value. DoubleML's sensitivity analysis covers the interactive regression model's ATE and ATTE,
  not a regime value. The equivalence artifact is empty, and nothing is pinned. A missing
  comparator blocks nothing.
- Red-cell readings, declared before the run. Each red row is diagnosed first.
  - `interval_calibration`, SE-ratio or coverage band: a finite-sample red only when the 99%
    interval of the SE ratio contains 1, the coverage is consistent with 0.95 (its 99% CP
    interval contains 0.95), and the diagnosis finds no defect. It then goes to `reporting`
    with owner F27 in the Red-cell owners table, and its registry row is withheld. Any other red
    row is a defect suspect, diagnosed by paired arms on fresh seeds before any rerun of that
    cell alone.
  - `interval_calibration`, bias equivalence: a defect suspect (a scale, share or centring
    error). It is a finite-sample red only when a paired diagnosis on fresh seeds at n = 8,000
    shows the standardized bias falling at the rate of a second-order remainder (by about half
    or more) and finds no defect. It is then handled as above.
  - `inflated_se_control`: a red means the SE-ratio reading cannot see a 1.5-fold error, a
    harness defect. There is no finite-sample reading. Fix it and rerun under a fresh
    declaration that records the change.
  - `rule_bound_necessity`: a red (a non-equivalent positive arm, an undiscriminated control,
    or a displacement below 0.25) is a defect suspect in the component or the control, since
    every exact-law displacement is at least 2.59 SDs. There is no finite-sample reading.
  - `scale_ordering`: any violation is a defect in the truth module or in the theorem's
    application. There is no finite-sample reading.
  - Diagnostics carry no verdict. `exact_endpoint_coverage` is reported with its 99% CP interval.
    A lower bound below 0.96 is investigated as a defect suspect, by a paired diagnosis, before
    the evidence page narrates it. Under-coverage is narrated only as the guide allows, on at
    least 3,000 draws, which the 4,000 draws meet.
- CPU budget: per replicate index across the ten scenarios, about 6.2 s of fits and per-draw
  truths (S3 about 2 s with five splits; S5 about 1 s; S10 about 0.2 s). That is about
  7 CPU-hours at R = 4,000, plus 0.5 for the diagnostics and 0.8 for the pilots. Declared:
  16 CPU-hours.

## 6. Plots and assessment

### 6.1 Per operation, on a learned-rule fit and a fit of the optimal value

| operation | status | evidence |
| --- | --- | --- |
| `omitted_variable_bounds`, point bounds, every setting of 1.1 | supported | W1-W6, W9, W15 |
| one-sided limits and the confidence-limit robustness value, cross-fitted and in sample | supported | W7, W8, W10, W16, study rows S1-S10 |
| `robustness_value`, `contour_data`, `sensitivity_elements` | supported | W1-W15 through the shared elements |
| `benchmark` | supported when no dropped covariate is a rule input; refused otherwise, `invalid_declaration`, new refusal 2 | W12, W13 |
| `nu2_estimator="doubly_robust"` on the optimal value with an estimated mechanism, in every setting | refused, `inference_gap`, new refusal 1, roadmap F27 | W11 |
| `nu2_estimator="doubly_robust"` on the optimal value with every mechanism known | supported | W11 |
| `nu2_estimator="plugin"` limits with features | unchanged in every branch: the shipped plug-in rule (`omitted_variable.py:1855-1905`), the same reading as 1.2 | shipped |
| limits of a configuration no study measures (three arms with strata, a level on the optimal value, and so on) | supported, printed with the registry's unlicensed label | 4.6 |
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
  `optimal_rule_contrast_study` (`:3353`).
- Benchmark rows, classified by mechanism. `optimal_rule` (`fit_optimal_rule`, `:599-603`)
  supplies the law's treatment probabilities, so its benchmark keeps the known-treatment
  refusal and it stays in M8. Every optimal kind with an estimated $g$ adds `"benchmark"` with
  `arguments={"benchmark": {"nu_regressor": LinearRegression()}}`: `optimal_rule+weights`,
  `optimal_rule+in_sample`, `optimal_rule+estimated_g` (`:3348`), `optimal_rule+strata`,
  `optimal_rule+known_regimes`, `optimal_rule+intermediate` and the three new optimal kinds. The
  implementer confirms each kind's mechanism from its fit helper (`:605-633`) before
  classifying it. An EP kind whose modifiers exclude the covariate the sweep drops also adds
  `"benchmark"` (`learned_rule_ep_sieve` or `learned_rule_ep_learner`, whichever qualifies, or
  a new `learned_rule_ep_benchmark`). Update the comments at `:3130`, `:3170`, `:3172-3174` and
  in `_optimal_rule`'s docstring (`:576-582`).
- M8 (`:4001-4053`): remove every kind that now benchmarks (the estimated-$g$ optimal kinds
  `optimal_rule+weights`, `optimal_rule+in_sample` and `optimal_rule+estimated_g`, and the EP
  kind). Keep `optimal_rule` under the known-mechanism alternative and the learned-rule kinds
  whose rules read the dropped covariate. For those, the regex alternative
  `"|benchmark declined: .*this fit's learned rules read"` replaces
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

Each item names the PR that edits it (section 8).

- `docs/technical-reference/validation-methods.md`: "Omitted-variable bounds" (`:890`). The
  learned-rule section (`:1107`, heading "The point bound of a learned-rule value"; its table rows
  `:1149-1150` and conditions `:1158-1162`): PR 1 adds the settings of 1.1, and PR 2 renames it
  "The bound of a learned-rule value" and adds the fold-norm limits, the stratum share term, C3ν
  and C4ν. The heading is quoted at `omitted_variable.py:465` and in the notebook (below), and
  each quote is updated in the same PR. The optimal section (`:1198`; table `:1225-1234`): the
  settings and the known-regime contrast (PR 1), the majorant and the DR rows (PR 1 and PR 2),
  and the uniform benchmark (PR 3). The limits and evidence paragraph (`:1254`) names the new
  rows. The SE section (`:1360`) and its sources table (`:1449`) cite CCNSS Lemma 3 and
  Theorem 4 for the fold scale and JCI Theorem 6 for the fold term (PR 2).
- `docs/technical-reference/point-treatment-tmle.md`: the learned-rule contract (`:1579`; C1-C6 at
  `:1630-1635`, with C3ν and C4ν added as bound conditions in PR 2), the split mean (`:1685`),
  strata (`:1978`), stacked (`:2055`), in-sample (`:2150`), contrasts (`:2227`), natural course
  (`:2301`), arms (`:2345`), optimal (`:2435`), intermediate (`:2597`) and the refusal paragraph
  (`:2726`). Each omitted-variable row reads "runs" (PR 1) and then "runs, with its limits" (PR 2).
- `docs/technical-reference/scope-and-refusals.md:113`, `:116`; `hard-stop-review.md:159` (the
  F27 row's "the learned-rule bound refusal, since removed" cell, which gains the DR $\nu^2_{\sup}$
  refusal) and `:180` (PR 1).
- `docs/technical-reference/evidence.md`: `:203` (`test_learned_rule_arms.py`) and `:206`
  (`test_learned_rule_intermediate.py`), whose descriptions name the bound refusal, plus rows for
  the new tests (PR 1 to PR 3) and the study (PR 2).
- `docs/technical-reference/method-evidence/learned-rule-ovb-limits.md` (new, PR 2);
  `learned-rule-stacked.md:278` and `learned-rule-intermediate.md:249` drop "the bound refuses"
  (PR 1).
- `docs/technical-reference/cv-tmle.md:157`: the `fold_evaluated_strata` limits sentence, now
  that S4 registers a row (PR 2).
- `docs/user-guide/learned-rules.md:200`, `:278`: one plain paragraph for the data-scientist
  reader. The sensitivity bound works in every setting (PR 1). Its confidence limits are
  slightly wider than the bound, because each fold's rule is scored on its own held-out rows
  (PR 2). The benchmark needs covariates the rule does not use (PR 3). Link the technical page,
  with no list of cases.
- `docs/examples/treatment-rules.ipynb` (`:1150-1165`, cell `rule-sensitivity-reading`, and the
  bound cell before it). This is a data-scientist page.
  - PR 1: the Details sentence "The gaps of the comparison section, such as the gain over
    current practice, have no such bound yet" changes, because the contrasts are now bounded. It
    either says that the contrast has a bound or prints it.
  - PR 2: the bound cell prints the one-sided limits (`rule_bound.ci_lower` and `ci_upper`)
    beside the shift, and the reading replaces "with no 95% limits". The Details text replaces
    "No formula for the uncertainty of these shifts is worked out ... no simulation study covers
    this bound, so read it as a description". In plain words, the new text says: the limits treat
    each fold's rule as scored on rows it did not learn from, so they are a little wider than the
    bound; a simulation study covers them at its law; on this tutorial's law and learners they
    carry the label the output prints. The heading quote is updated.
  - PR 3: "No benchmark is possible: leaving out a variable would change the rules" becomes
    "No benchmark is possible here: the rules use every covariate, so leaving one out would
    measure another rule's value". The new refusal 2 gives that reason.
  - Each of these PRs runs `pytest -q tests/unit/test_documentation_runtime.py -k treatment-rules -m slow`,
    regenerates the notebook outputs as `docs/development/example-notebooks.md` prescribes, and
    checks the printed numbers against the reading.
- `docs/development/example-notebooks.md:319` (the learned-rule row of the sensitivity table).
  PR 1 deletes "A contrast of the rule with other options (`LearnedRuleContrast`) has no bound
  yet". PR 2 replaces "a point bound ... with no confidence limits". PR 3 replaces
  "`benchmark()` refuses, because its refit relearns the rules" with the rule-input condition.
- Docstrings: `omitted_variable_bounds`, `benchmark` (the new keyword, the rule-input refusal,
  the uniform gains, the `BenchmarkResult` fields), `sensitivity_elements` (the split mean),
  `SensitivityElements`, `FrozenLearnedRule`, the module docstring (`omitted_variable.py:90-97`)
  and the new module.
- `docs/roadmap.md`:
  - PR 1: the settings and contrasts leave the (n2) row (`:1102`) and the omitted-variable
    paragraph (`:1086-1097`). The "joins part (n2)" sentences (`:935`, `:967`, `:994`, `:1014`)
    become shipped prose.
  - PR 3: the (n2) row is removed. The X11 header list (`:877`), the X11 summary row's readiness
    cell (`:114`) and F27's "(i2) to (n2)" (`:2540`) drop (n2).
  - PR 1: F27 gains the row "a doubly robust $\nu^2_{\sup}$ with an estimated mechanism | adaptive-optimum
    inference | at a tie of the two least likely arms (every row of a balanced randomized design)
    the estimated vertex rule has no limit, as at an exceptional law; near ties, JCI Lemma 1
    transfers to the blip of $1/g$, but the margin condition on $g$ it needs is an assumption the
    fit cannot check. The conservative majorant ships for the limits".
- `docs/roadmap-delivered.md`: "X11 part (n2)" linking the roadmap at the last commit that holds
  it (PR 3).
- `src/cleverly/_support_rows.py:1025`, `:1405` (PR 1), and the summary vocabulary (3.4, PR 2).
- `tests/docs_map.py`: `_rule_bound.py` joins the sensitivity area (PR 1). `tests/prose-report.md`
  is refreshed in each PR.

## 8. Order of work and PR split

Three cleverly-tmle PRs, in order.

**PR 1: point bounds in every setting. No study.** `_rule_bound.py` (representers, sup scales,
known-mechanism DR); `_learned_rule_gap` and the contrast refusal removed; the split mean as one
draw; the optimal value in every setting and beside known regimes; new refusal 1; the
optimal-value point rows; tests W1-W6, W9, W11, W14, W15 and 4.10; sweep kinds (6.2, the bound
rows); docs for the point bounds, including the notebook's and the guide's contrast sentences;
roadmap: the settings leave the (n2) row, which keeps the limits and the benchmark.

**PR 2: limits.** `fold_norm_scale`, `majorant_nu2`, the exact known upper scale, the limit
fields, `_limit` and the variance rule (2.3), the stratum share terms; registry rows; summaries
and the vocabulary; tests W7, W8, W10, W16, 4.6 and 4.9; the study declaration, pilot, design
test, run and registration; the evidence page; docs for the limits, including the notebook's
limits text.

**PR 3: benchmarks.** `FrozenLearnedRule` matrices, new refusal 2, the uniform gains and
`nu_regressor` and its facade routing; tests W12, W13, the routing test and 4.7; the benchmark
sweep rows and M8; docs, including the notebook's benchmark sentence; the (n2) row leaves the
roadmap, and `roadmap-delivered.md` gains its row.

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
keeps the jackknife refusal. None blocks.

The release thread. Each of the three PRs edits `docs/examples/treatment-rules.ipynb`, a
tutorial notebook whose outputs the 0.2.9 release prep reads, and `example-notebooks.md`. Before
it merges, each PR must coordinate with the 0.2.9 release thread: merge after the release is cut,
or land with that thread's agreement and its slow notebook run. The parent session tells that
thread. No callback changes.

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
   published conditions. Its obstacles are the missing limit of the vertex rule at ties, which is
   F27's exceptional-law row, and an uncheckable margin assumption on $g$ near ties (2.8). If a
   source gives an interval that needs neither, for example an online estimator of the kind X11
   (f2b) holds, applied to $\max_a 1/g$, the request moves to X11.
4. **The benchmark's regressor for $r_a(W_{-j})$.** Recommendation: keyword `nu_regressor`,
   default `None` meaning the package's default continuous-outcome learner library, the library
   the fit would use for a continuous $\bar Q$. The routing condition of the review's finding 10
   holds. `SensitivityFacade.benchmark` binds `benchmark`'s signature and forwards the keyword
   (pinned in 4.5). `contour_data` takes no benchmark argument. `assess()` never chooses
   benchmark covariates, so the default library never runs unasked. Examples and the sweep pass
   a linear regression. A fixed parametric default would bias $\lambda^\star$ when $r_a$ is
   nonlinear.
5. **$\rho$ for the uniform benchmark.** Recommendation: report $\rho = 1$ with a note that no
   single regime defines it; the bound already takes $\lvert\rho\rvert \le 1$ uniformly.
6. **Readings for the local research thread.** (a) JCI Theorem 6, Appendix B: confirm that the
   fold-term step ($\sum_v(P_{n,v} - P)(\varphi_v - \varphi_1) = o_P(n^{-1/2})$ under C3) carries
   to a second fold mean with fold-specific $\hat g_v$. Recommendation: proceed; the step is
   the one the shipped CV-TMLE uses. (b) CCNSS main text Sec 5 (benchmarking), published
   version: confirm how it treats a target whose $m$ reads the dropped covariate.
   Recommendation: keep new refusal 2 either way. Its reason (the short model estimates the value
   of the averaged regime, another target) is the shipped `_axis_benchmark_refusal`'s, and it
   needs no main-text passage.
7. **Should the in-sample learned-rule bound also read $\bar\nu$?** Recommendation: no. With one
   rule $\bar\nu = \nu$, and its shipped limits rest on C5a; nothing changes.
