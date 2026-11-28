# Review of rows/X11/plan-n2.md rev 1 (X11 part (n2))

**Verdict: amend then implement.**

Counts: blocker 0, major 3, minor 7, nit 3.

Code read at cleverly-tmle 415fca9 (`git rev-parse --short HEAD` printed `415fca9`). Scratch
scripts cited below are in
`rows/X11/scripts/review-n2/`, each run
with `/home/user/cleverly-tmle/.venv/bin/python <script>`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Refusal anchors: `_refuse_learned_rule_bound` `:452`, `_learned_rule_gap` `:503-600` (frozen branch `:589-600`), `_OPTIMAL_RULE_KNOWN_REGIMES_GAP` `:601`, `_optimal_rule_gap` `:614`, contrast refusal `:1552-1565`, natural-course refusal `:1541-1551`, `_LEARNED_RULE_LIMIT_REFUSAL` `:2005`, `_JACKKNIFE_LIMIT_REFUSAL` `:2015`, `_OPTIMAL_RULE_LIMIT_REFUSAL` `:2032`, `_combined_rule_regimes` `:2041` | verified (omitted_variable.py) |
| `_RULE_VALUE_STEMS` `:238`, `_FEATURE_MECHANISMS` `:1607`, `bound_features` `:1622`, `_limit_reading` `:1661` with the learned-rule early return `:1667-1673`, `_elements_for` `:1724`, DR refusal `:1752`, plug-in configuration refusal `:1865`, learned-rule limit branch `:1905-1912`, optimal branch `:1916-1931`, `_sup_rule_nu2` `:1961-1995`, `_restrict_to_stratum` `:2093`, `_riesz_representer` `:2210`, `_axis_m_alpha` `:2321`, `_bound_std_error` `:3070`, `_side_scale` `:3076`, `_limit` `:3095`, `_robustness_values` `:3150`, `benchmark_refusal` `:3499` (learned-rule block `:3523-3529`), `_axis_benchmark_refusal` `:3567`, `benchmark` `:3610` | verified |
| learned.py: `_X11_N2` `:229`, the five refusal constants `:241/:258/:273/:299/:315`, `OPTIMAL_RULE_DOUBLY_ROBUST_NU2` `:324`, `LearnedRule` `:410` (EP reads its modifiers only), `FrozenLearnedRule` `:667`, `freeze_learned_rule` `:777` (refuses `repeats` > 1), `frozen_rule_replay` `:857`, `fold_weights` `:1084`, `mean_over_splits` `:1492`, `fold_rules` `:1658`; tmle.py `:4071`, `:4111` | verified |
| Test anchors: `test_learned_rule_bound.py:371-470` frames, `:634` `TestThePointBoundOnly`; `test_optimal_rule_sensitivity.py:86` `Law`, `:573`; `test_learned_rule_refusals.py:866`; `test_learned_rule_optimal.py:770`; `..._compositions.py:1055`; sweep `:3171`, `:3175-3180`, `:3348`, `:3353`, M8 `:4001-4053` | verified |
| Shipped `gain_d = nu2_long/nu2_short - 1` (`:3353`), so the uniform gain is $\lambda^\star - 1$ | verified |
| $\nu \le \bar\nu \le \nu_{\rm diag}$ (Minkowski, Jensen) | verified. `nubar.py`: exact 4-point law `nu=1.175702 nubar=1.475893 nu_diag=1.488714 True`; `random laws violating nu<=nubar<=nu_diag: 0 of 10000` |
| No cross-fitted estimate of a cross term exists; fold means need C3ν, C4ν and positivity, no Donsker condition | verified by the argument: each fold mean is over rows independent of $(d_v,\hat g_v)$, and the fold term is the CV-TMLE step |
| Point bound (exact $\hat\nu$) stays inside its fold-norm limits | verified. `nubar.py`, n = 2,000, V = 10, 400 draws per law: `blip0=0.1: ... P(nubar<nuhat)=0.018, P(t<-1.96)=0.0000, min t=-0.12`; `blip0=1.0: ... P(nubar<nuhat)=0.072, P(t<-1.96)=0.0000, min t=-0.34`. $\hat{\bar\nu}<\hat\nu$ happens (fold Jensen gap) but never by $z$ standard errors, so no strength puts the point outside its limit |
| Exact-law numbers of section 0 | verified. `exactlaw.py`: `nu2 1.8842, sup 2.2113, static0 2.2112, M 3.0505, sig2 0.2273, natural-course nu2_c 0.8842` |
| Majorant $M_K \ge \nu^2_{\sup,K}$; 3 vs 2 and 5.25 vs 5; the positive part is needed | verified. `major.py`: `M>=sup violations: 0 ... without positive part violations: 88043` (of 200,000) |
| Lemma 3 arm score mean $E[\kappa/g_0] - E[\kappa g_0(1/\hat g - 1/g_0)^2]$ | verified by algebra |
| $\sup_\pi$ table of 2.6, contrast vertex $(1-2K_b)/g_b$, natural course $\nu^2_\pi - 1$ | verified (convexity; $E[\pi(A)/g(A)\mid W]=1$) |
| Dinkelbach gives the uniform sup | verified. `dink.py`: `max(brute-force ratio - Dinkelbach lambda*): 4.44e-16` over 300 random two-cell laws |
| Sizing table of 5.3 | verified except one cell. `pass.py`: `3200 0.996 0.8868 0.99223 0.7914`, `3600 0.99867 0.9608 0.99711 0.917`, `4000 0.99957 0.9872 0.99896 0.9693`. The plan's 0.81 at R = 3,200, c = 0.756 is 0.79 (nit 3) |
| Coverage band passes with probability > 0.9999 per row | verified (`pass.py`: `cov 4000 0.9999999999999997`) |
| Linear-remainder verdict: no reduced regression on an estimated index; remainders quadratic | verified against `guide/linear-remainder-audit.md` "The pattern". The `r_a` regression of the uniform benchmark regresses on $W_{-j}$, carries no interval, and does not bind |
| DR $\nu^2_{\sup}$ with an estimated mechanism refused rather than missing a witness | agreed (finding 5 rewords the reason) |
| Refusal 2 (benchmark of covariates the rule reads) | agreed; consistent with the shipped `_axis_benchmark_refusal` (`:3567`). Finding 6 rewords the reason |
| Uniform gains with $\rho = 1$ are standard steps | agreed: the gain is the shipped ratio taken uniformly over the regimes the short model defines, Dinkelbach is a computation, and $\rho=1$ is the worst case. Finding 7 lists spec gaps |
| CCNSS locators | Theorem 2, Lemma 3 and Theorem 4 are main-text locators read in v6 only; `docs/references.md:2104-2107` records that the published appendix titles "C.7. Proof of Theorem 2" and "C.10. Proof of Lemma 3 and Theorem 4" match v6, which corroborates the numbering. Remark 8 (Appendix E.5) was read in the published appendix. The premise "Theorem 2 needs $m$ to be a function of the short covariates" and Q6(b) lean on the v6 main text only (finding 6) |

## Findings

### 1. major: the stratum share is missing from the fold-norm curve and from the known and majorant upper curves

Evidence. The shipped stratum $\nu^2$ is $F/\hat p_s^2$ with the pooled share
(`_restrict_to_stratum`, omitted_variable.py:2093-2122), and its curve adds the share term
$-2\nu^2 w(1\{S=s\}-p)/p$ (`:1883`, `_conditioning_share_influence` `:2402`). The masked
$\sigma^2$ is an unconditional mean $E[1\{S=s\}r^2]$ (`:1809`), so its curve
$1\{S=s\}r^2-\sigma^2$ covaries with $1\{S=s\}-p$ (covariance $\sigma^2(1-p)$). The plan's curve
$c_i$ (section 2.2) has no share term, and 2.7 calls the known upper scale "the mean of a known
function $h(W)$ ... exact, no remainder", which is false under strata because $1/\hat p_s^2$ is
estimated. The share term of $\nu$ and the share piece of $\sigma^2$ then enter
$\mathrm{curve}(\bar B)$ with the wrong relative sign, which changes its variance by a term of
order $S^2\sigma^2\nu^2(1-p)/p$. W8's Gateaux check runs only on the fold-evaluated, stacked and
split-mean fits, so no test sees this. S4 might catch it or might pass, depending on the law.

Remediation. In 2.2 and 2.7, add the share term to each fold's curve (for the pooled share,
$-\bar\nu_s w(1\{S=s\}-p_s)/p_s$ for the fold-norm scale, and the analogous
$-2\nu^2_{\sup}$ and $-2M$ terms on the squared scales), or state the fold-share variant and
derive its term. Run W8's finite-difference check on a stratified frame, and on the
intermediate and three-arm frames too, with a mutation that drops the share term and must fail.

### 2. major: the exact-endpoint gate is fragile and missing from the sizing and the red-cell reading

Evidence. `exact.py` and `pass.py`: a 99% Clopper-Pearson lower bound of at least 0.96 at
R = 4,000 needs at least 3,869 covers (one-sided coverage at least 0.9673). Results:
`true one-sided coverage 0.975 row pass 0.9989 30-row family 0.9674`,
`0.972 row pass 0.9667 30-row family 0.3621`, `0.97 row pass 0.85641 30-row family 0.0096`.
The plan says "above 0.999" per row, which is 0.9989, and never multiplies the 30 rows.
`SE-ratio family (c=0.756) 0.9693 x exact family at .975 0.9377`, so the gated families together
fall below 0.95 even under perfect calibration. A one-sided limit built on second moments of
$1/g$ at n = 2,000 can easily miss nominal by 0.3 points through skew, which the two-sided
calibration band absorbs and this one-sided property does not. The rows with no conservative
cushion are the S7 upper end (exact known scale) and every row whose fold rules nearly agree.
The fold gap shifts S1 by `shift/0.0149=0.160 cov=0.9830`, so the gap protects only some rows.
The red-cell reading in 5.5 covers calibration rows only, not this property or the necessity
family.

Remediation. Compute this family's pass probability in the design test. Size R, or set the
threshold from the design (for example a CP bound that a row at nominal 0.975 passes with
probability at least 0.998, so the 30-row family reaches 0.95), and include it in the family
product. Alternatively, read exact-endpoint coverage as a diagnostic. Declare the red-cell
reading for exact-endpoint and necessity rows before the run.

### 3. major: the docs list misses a tutorial notebook and its guide, and the "no notebook change" claim is false

Evidence. `docs/examples/treatment-rules.ipynb:1150-1165` says the rule's bound has "no 95%
limits", that "No benchmark is possible: leaving out a variable would change the rules", and that
"no simulation study covers this bound". It also quotes the heading "The point bound of a
learned-rule value", which section 7 renames. `docs/development/example-notebooks.md:319` says
"no confidence limits", "`benchmark()` refuses, because its refit relearns the rules" and "A
contrast of the rule with other options (`LearnedRuleContrast`) has no bound yet". Sections
4.11 and 8 say "No notebook or callback changes, so no slow run", and section 8 tells the
release thread the same. The owner has started release prep.

Remediation. Add both pages to section 7 and to PR 2, or to PR 1 for the contrast sentence.
Rewrite the notebook's reading and Details text, and consider printing the limits. Run
`pytest -q tests/unit/test_documentation_runtime.py -k treatment-rules -m slow`. Tell the
release thread that a notebook changes.

### 4. minor: incomplete pin, source and docs lists

Evidence. `grep -rn "(n2)"` and a grep of the removed constants find:
- pins missing from 4.10: `test_learned_rule_arms.py:734`, `test_learned_rule_intermediate.py:680-691`,
  `test_learned_rule_stacked.py:473`, `test_learned_rule_split_mean.py:22,460-466`,
  `test_learned_rule_strata.py:648`, `test_learned_rule_in_sample.py:198`,
  `test_learned_rule_contrast.py:303` (`limit_refusal is not None`), and
  `test_learned_rule_refusals.py:834` (the range starts before `:866`);
- source missing from 3.4: `src/cleverly/_summary/vocabulary.py:4445-4457`, the texts of the two
  `limits_withheld_*` keys, and `tests/unit/summary_fixtures/sensitivity.py:225`;
- docs missing from 7: `evidence.md:203`, `:206`, `hard-stop-review.md:159` and `roadmap.md:114`
  (the X11 summary row).

Remediation. Add them.

### 5. minor: refusal 1's text names only the plain value, and its reason overreaches

Evidence. The text quotes $E[\max_a 1/g]$ and "sum_a 1/g(a | W) less the arm count plus one",
but the refusal fires in every setting of 2.6, including strata, levels and contrasts, whose
sup and majorant differ. The reason "no read source gives a margin condition ... for this
functional" is weaker than it sounds. JCI Lemma 1 is an analytic bound for any blip function,
so it applies with blip $1/g(1\mid W)-1/g(0\mid W)$. The real obstacle is that the margin
condition on $g$ is an extra assumption that the fit cannot check. It fails at the leading use,
an estimated $g$ in a randomized design, where ties cover every row, and there the estimate is
biased downward. The refusal stays justified.

Remediation. Word the formula per setting, or say "the setting's $\nu^2_{\sup}$" and "the
setting's majorant". Restate the reason as above, in the refusal text and in the F27 row.

### 6. minor: refusal 2's reason is overstated and leans on the unread main text

Evidence. 1.2 says Theorem 2 "needs $m(W_s,\bar Q)$ to be a function of the short covariates",
and that with $g^\star$ reading $W_j$ "the short functional has no meaning". Because $W_j$ is
observed, $m(O,f)=\sum_a g^\star(a\mid W)f(a,W_{-j})$ is a continuous linear functional on the
short space. Its short representer is the projection of the long one, and the bias identity
still holds. The short target is the value of the $W_j$-averaged regime, so it is another
target. That is the shipped `_axis_benchmark_refusal` reason (`:3567-3581`). The premise is
cited at a v6 main-text locator only (`docs/references.md:2104-2107`).

Remediation. Give the "another target" reason (the short model estimates the value of the
regime averaged over the dropped covariate) and drop "no meaning". Keep Q6(b) as a confirming
read.

### 7. minor: gaps in the uniform-benchmark spec

Evidence and remediation.
- `BenchmarkResult` (`:3317-3330`) derives `gain_d` from `nu2_long` and `nu2_short` and reports
  `delta_psi`, `psi_short` and `rho`. The plan does not say what these hold for the uniform
  benchmark. Specify the argmax regime's $\nu^2_L$ and $\nu^2_s$ (so the ratio is $\lambda^\star$),
  $\rho = 1$, and what `delta_psi` means.
- 2.9 says "any positive coefficient makes its vertex the maximizer". The maximizer is the vertex
  of the largest coefficient when that coefficient is at least 0. `dink.py`:
  `instances where 'any positive vertex' wording gives a different lambda*: 8 of 300`. Fix the
  wording and test K = 3 in W13.
- `contour_data(benchmark_covariates=...)` and the `assess()` benchmark row cannot pass
  `nu_regressor`, so they fall to the default learner library, which takes 30 to 120 s per fit
  (CLAUDE.md, Docstrings). Route the keyword or state the default.
- M8 removes only `optimal_rule+estimated_g`. Re-classify `optimal_rule`,
  `optimal_rule+weights` and `optimal_rule+in_sample` by whether their mechanism is known.

### 8. minor: the variance rule of a single-split clustered fit

Evidence. The rule at tmle.py:4111 applies only to `repeats` above 1, which refuses clusters
(`:4096-4097`). `_second_moment_over_n_squared` (`tmle.py:8374-8381`) sums rows. Today
`_bound_std_error` (`:3070-3073`) uses the cluster-aware `influence_variance`. Learned-rule fits
with `id=` pass the bound (`:463-464`).

Remediation. Read the single-split estimate's own variance rule, cluster sums included. Run
W8's zero-strength equality on a clustered fit as well.

### 9. minor: scope statements that disagree

Evidence. 1.2 keeps the plug-in configuration refusal "except with a known mechanism", while
6.1 says it is "unchanged". 3.4 mentions "the S7 in-sample cell aside", but section 5 has no
in-sample cell. The in-sample optimal value gains upper limits (they are refused today,
`:1916-1931`), and no registry cell measures them.

Remediation. Pick one plug-in reading. Delete the in-sample aside, and state that the in-sample
optimal limits print the registry's unlicensed label.

### 10. minor: the open-question answer on the default regressor

Q4: keep the library default only if finding 7's routing is done. Otherwise default to a
declared linear regressor and document it. Q1, Q2, Q3, Q5, Q6 and Q7: agree with the
recommendations (Q3 with finding 5's rewording, Q6(b) with finding 6's).

### 11. nit: necessity displacements are not in "value SDs"

`exact.py`: `difference_known/upper_scale displacement 0.0386 = 2.59 value SDs (0.0149)`,
`difference_natural_course displacement 0.1458 = 9.78 value SDs (0.0149)`. The plan gives 1.06
and 4.0, the same ratio over a larger SD, probably the SD of the end estimate. Fix the label.
Either reading clears 0.25.

### 12. nit: add a coherence guard

Add a unit assertion that the point bound lies within the limits on a grid of strengths. The
simulation above shows this holds, and a test keeps it.

### 13. nit: one sizing cell

At R = 3,200, c = 0.756, the family probability is 0.79, not 0.81 (`pass.py`).

## Row checks

(a) Yes: $\nu\le\bar\nu\le\nu_{\rm diag}$ (0 of 10,000 random laws violate it). The fold-mean
estimator needs C3ν, C4ν and positivity, and no Donsker condition. The point bound stays inside
its limits at every strength in simulation, so the report is coherent (nit 12).
(b) The majorant is conservative in population and holds on every law tried. Its estimator has
the usual second-order downward remainder. Refusing DR $\nu^2_{\sup}$ with an estimated
mechanism is justified (finding 5).
(c) Refusal 2 is right and matches shipped practice (finding 6 rewords it). The uniform gains
are standard, and Dinkelbach matches brute force (finding 7).
(d) The table reproduces, except one cell (nit 13). The exact-endpoint family was left out of
the sizing (finding 2).
