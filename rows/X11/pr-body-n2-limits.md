## Give the learned-rule bound its limits (X11 part (n2), PR 2 of 3)

Claim: the point bound's $\hat\nu^2$ applies $V - 1$ of the fold rules to rows they were learned
on, so its curve needs a Donsker condition the contract excludes. The limits read instead the
fold-norm scale $\bar\nu = \sum_v \omega_v \nu_v$, with each $\nu_v^2$ the Lemma 3 score of fold
$v$'s rule averaged over that fold's held-out rows only. By the triangle inequality
$\bar\nu \ge \nu$ in the population, so the limits cover the exact endpoints at least as often as their own target,
and each fold mean is a mean over rows independent of $(d_v, \hat g_v)$, so no Donsker condition
and no margin rate enter (the fold-term step of van der Laan and Luedtke 2015, Theorem 6). This PR
ships those limits in every setting of PR 1, and the limits of the value of the optimal rule.

Read first: `fold_norm_scale` and `majorant_weights` in `src/cleverly/sensitivity/_rule_bound.py`,
then `_fold_norm_limit`, `_upper_limit_scale`, `_limit_scales` and `_bound_std_error` in
`src/cleverly/sensitivity/omitted_variable.py`, then `tests/unit/test_learned_rule_bound_limits.py`.

| piece | what it reads |
| --- | --- |
| fold-norm scale | curve $\omega_v n w_i(\varphi_v - \hat\nu_v^2)/(W_v 2\hat\nu_v)$ on fold $v$'s rows; the stacked report adds $n w_i(\hat\nu_{v(i)} - \hat{\bar\nu})/W$; a stratum adds its pooled share's term |
| optimal value, side `sup_side`, known mechanism | the exact $\nu^2_{\sup} = P_n h$, curve $h - P_n h$, no nuisance remainder (`limit_scale` `...+exact_known`) |
| optimal value, side `sup_side`, estimated mechanism | the doubly robust majorant $M_K = E[\sum_a \kappa_a c_a] - E[k_0] \ge \nu^2_{\sup}$, $\kappa_a = K(a)^2 + (1 - 2K(a))^+$, a sum of known-regime Lemma 3 scores (`...+majorant`) |
| variance rule | the estimate's own: `cross_validated_variance` of the fold curve for one fold-evaluated split, the second moment over $n^2$ across fold-evaluated splits, `influence_variance` otherwise. Zero-strength limits equal the estimate's interval exactly |
| reading | `cap_by_estimate`: a `learned_rule` or `optimal_rule` limit whose estimate is not `supported` prints unlicensed with `ESTIMATE_CAP_SENTENCE` |

Removed: `LEARNED_RULE_LIMITS`, `OPTIMAL_RULE_LIMITS`, their `_LEARNED_RULE_LIMIT_REFUSAL` and
`_OPTIMAL_RULE_LIMIT_REFUSAL` wrappers, and the `limits_withheld_learned_rule` and
`limits_withheld_optimal_rule` notes. The `learned_rule_bound` and `optimal_rule_bound` notes
append how the limits read. New fields: `SensitivityElements.nu_limit`, `psi_nu_limit`,
`max_bias_limit`, `psi_max_bias_limit`, `nu2_upper_limit`, `psi_nu2_upper_limit`,
`max_bias_upper_limit`, `psi_max_bias_upper_limit`, `limit_scale`, and
`SensitivityBounds.limit_scale`. Only learned-rule fits change their variance rule; every other
bound keeps `influence_variance`.

Witnesses (CLAUDE.md "exact-law checks are blind"): W7 rebuilds each fold's score by hand over its
validation rows. W8 on synthetic scores checks the curve of $\hat{\bar\nu}$ against a
finite-difference Gateaux derivative, and dropping the $\omega_v n w_i/W_v$ factor, the stacked
fold-weight term or the stratum share term misses it. W8 on fitted frames (stacked under weights,
repeats, strata, three arms, an intermediate, and the optimal value with a known and an estimated
mechanism) checks the curves of $\hat\sigma\hat{\bar\nu}$ and of the wide side's scale against
their Gateaux derivatives in one row's weight, with the nuisances held fixed; dropping the
$\sigma^2$ term or the upper stratum share misses them. The review's mutations (`drop_sigma2`,
`upper_no_share`, `fold_share_sign`, `upper_curve_x3`, `nu_curve_x3`) each fail tests. The
zero-strength limits equal the interval on fold-evaluated fits with equal and unequal folds, and
on stacked, repeated and clustered fits. W10 checks the majorant on a grid of mechanisms and
comparators, its declared values (3 and 5.25), its exact remainder, the positive part, and a
by-hand score on a fit. W16 checks coherence on a strength grid, W17 the cap, and W17 (c) its
scope on the shipped O2 row.

Guards: C6ν reads, per fold, the Kish effective count of the held-out units that carry the fold
norm (rows where the rule differs from the comparator, a value's rows in its population; clusters
on a clustered fit). Below `FOLD_DISAGREEMENT_MIN` (10, a necessary floor) the limits are refused
with `fold_norm`. The operative check is each fold's t-ratio: at or below `FOLD_T_MIN` (2) they are
refused with `fold_norm_precision`, and an estimate more than 2 standard errors below 0 with
`fold_norm_mechanism`. All three carry `inference_gap`, withhold both limits as a pair, and keep the
point bound. Each limit is clamped at its point end, because $\bar\nu \ge \nu$ and
$M_K \ge \nu^2_{\sup}$ hold only in the population; the clamp only moves a limit outward, the stored
limit scales stay paired with their curves, and `SensitivityBounds.limit_clamped` records which
limit it moved. A t-ratio of 3 would refuse the value limits of most test fits of 203 rows, whose
smallest fold t-ratios lie between 2.3 and 2.8. At 2 the only test fit it withholds is the
`intermediate_1` value (smallest fold t-ratio 1.16).

Not built here: the W17 (c) step that fits the O2 study's configuration and checks that its
estimate reads experimental. The test routes a stub fit with an experimental label through
`_limit_reading` instead, so the shipped path's features and label reach the cap.

No registry row licenses these limits: the study `learned-rule-ovb-limits` (plan section 5) is not
in this PR, so every learned-rule and optimal-value limit prints as descriptive. No registered
study's results move: the point bounds, every estimate, and every non-learned-rule limit are
unchanged.

Docs-waiver: docs/user-guide/estimands.md: it names no omitted-variable bound or limit of a rule
Docs-waiver: docs/user-guide/policies.md: it names no omitted-variable bound or limit of a rule
Docs-waiver: docs/user-guide/refutation.md: the cap reads only learned-rule and optimal-value limits, which this guide does not describe
Docs-waiver: docs/user-guide/sensitivity.md: the guide states no learned-rule setting and stays true

pytest (targeted): see the verification list in the progress entry.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Xubybzoynh4Wv4fyR
