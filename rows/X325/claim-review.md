# X325 statistical claim review

Rev 2 at plans 8311bdb81972. Reviewed library b8da26d12e79 through 18f8199e37ca on codex/x325-folds against scope, plan, both plan reviews, six changed documentation pages, code, messages, tests and study declarations. Static review only. No studies or test runs.

**Remediate and repeat the affected claims.** One major finding, no blockers, minors or nits. The numerical changes and the stopping exclusion agree with the reviewed design.

## 1. Major — ratio bias in the new refusal

In src/cleverly/estimators/tmle.py lines 1233–39, 1364–66 and 1579–80, the new declared-mass case inherits an unsupported maximum and ambiguous claims of bias elimination. The new message pin in tests/unit/test_fold_evaluated_cluster_refusal.py lines 318–20 asks for the same maximum. The plan example also does so.

For iid clusters with numerator U and positive mass M, the leading bias of the ratio of sums over m clusters is

    (psi Var(M) - Cov(U,M)) / (m E[M]^2).

For similarly sized random folds with m about J/V, a nonzero leading term is about V times its pooled counterpart. This is an approximation under those conditions. Pooling can leave order 1/J bias. A t reference does not remove the effect. Different outcomes in larger clusters give no maximum. For example, let four-row clusters have constant within-cluster declared probabilities 1/4 or 1/2, so M is 1 or 2. Take potential outcomes M and M+1. Both outcome levels vary with M, yet the true conditional effect contribution U=M gives exactly zero ratio bias. Even randomness of fold mass is conditional on the sampling or splitting scheme. A balanced split can hold the sums fixed.

Say that equal fold weights **can amplify ratio bias when the effect varies with the declared mass**. The stacked alternative avoids that amplification. Qualify the V approximation in inference.md near 1456 and the affected docstrings. Distinguish the pooled ratio's own bias in cv-tmle.md near 689–718, where “never worse” and uniqueness do not follow from the expansion or the pooling identity. Update the affected message pin. No change to the refusal condition or studies follows.

## Other claims checked

- The mass table, randomized example, point-treatment and refusal pages match conditional_mass in estimators/base.py near 2740 and the guard, preflight and _known_score in estimators/tmle.py near 1282, 4720 and 10803. Default arm means use observed indicators even with a declaration. Known scores use each row's declared probability. Both apply weights, check each non-reference ATT and reference ATC and include positive-total clusters with zero arm mass. The tolerance, scale, learned exemption and remaining-target check for all agree. The conditional known-score bound stays excluded.
- In sensitivity/omitted_variable.py near 1212, 3815 and 3949 the curve sum precedes squaring, preserving the signed covariance. Undoing the full-sample scaling by V n_v/n cancels the squared fold factors for rows and lets inference/cluster.py near 416 use the correct fold partition and denominator shares for clusters. This is a variance convention at positive strength. No calibration inference follows.
- In estimators/tmle.py near 6321 and omitted_variable.py near 1100 and 1506 a learned fit averages across splits for every reported member including a known regime. The fold report takes the second moment of the mean curve divided by n, with repeated clustered learned fits excluded. The learned value and contrast keep their fold scales. The known value keeps its own scale and variance rule. Standalone agreement applies to matched single splits. Ordinary repeated standalone fits use the median, so there is no general numerical equality across repeated fits.
- The median variance includes squared displacement and applies leverage once. The central curve stays fixed in inference/influence.py near 3947 when no replacement is passed. A single draw supplies the signed curve. The reference retains the interval transformation and transports MOVER multiples. One-sided 0.975 matches two-sided 95% at zero where available. The guide's rounded endpoints match the displayed example. No default-level identity follows.
- The central pair's offset-adjusted scores can cancel. A changed rank can select a draw with larger residual, as the prior review witness shows. The all-strength exclusion in _combined_elements preserves the point and point root, suppresses both limit readings, respects prior exclusions and leaves the single fold margin and other median maximum rule separate. The new vocabulary and user guide convey this distinction.
- The registered omitted-variable, plug-in, coverage and known-score ATT settings cited in plan section 5 use in-sample or stacked reports. The learned study's known comparators in tests/studies/_learned_rule_ovb_limits_law.py near 466 are contrasts. No new coverage or support claim follows from the deterministic checks. The reference's conditional asymptotic statement preserves the existing theorem assumptions and distinguishes the measured normal-quantile version.

## Remediation at 29f6e4301360

| ID | Decision | Change |
| --- | --- | --- |
| 1 | Adopted | 7acb6cb5c18d and abcecf83054b replace the maximum claim and qualify the V approximation, distinguish residual pooled bias and remove dominance and uniqueness claims. The revised message supersedes the illustrative wording in plan section 1. No eligibility or variance changes. All 37 refusal tests pass, including exact messages. |