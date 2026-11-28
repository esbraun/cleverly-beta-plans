# Review of rows/X11/plan-n2.md rev 2 (X11 part (n2)), repeat review

**Verdict: amend then implement.**

Counts: blocker 0, major 1, minor 5, nit 1.

Narrow repeat review of rev 2 (`git diff b2137c5 666f5e8`). Code read at cleverly-tmle 415fca9.
Scripts are in `rows/X11/scripts/review-n2-r2/`, each run with
`/home/user/cleverly-tmle/.venv/bin/python <script>`. Unchanged sections were not re-reviewed.

## Previous findings

| # | resolved? | evidence |
| --- | --- | --- |
| 1 (major) stratum share | resolved for the fold-evaluated report. `fd.py` compares $c_i/(nw_i)$ with $\partial\hat{\bar\nu}/\partial w_i$ on a weighted three-fold frame: `stacked=False strata=True max abs(plan - FD) 1.03e-08`, and dropping the share term (the W8 mutation) gives `1.11e-01`, so the mutation can fail. The derivative $\partial\nu_{v,s}/\partial p_s = -\nu_{v,s}/p_s$, the known-upper stratum curve $(1\{S=s\}h-\hat H)w/\hat p^2 - 2\nu^2_{\sup,s}w(\cdot)/p$ and the majorant's $-2M_sw(\cdot)/p$ are correct (delta method on $H/p^2$). The pooled-share argument (Minkowski needs a common $p_s$) is right. W8 now covers stratified, intermediate and three-arm frames and the upper curves. The stacked report has a separate gap (new finding 2) |
| 2 (major) exact-endpoint gate | resolved through the diagnostic option. `fam.py` recomputes the 32-row families at R = 4,000: SE-ratio row 0.99957 and 0.99896, family `0.9864` and `0.9673`. The coverage band gives $1-3\times10^{-16}$ per row, and bias equivalence gives 1.0 at bias 0 and `0.99991`, `32 rows 0.9971` at 0.15. The total at nominal is `0.9864` and `0.9673`, matching 0.986 and 0.967. The bias-rule sensitivity claim reproduces: pass probability `0.506` at 0.209 and `0.481` at 0.21, an undershoot of `0.0172` to `0.0173` of $\bar\nu$ at the 50% point (plan: about 1.8%). The exact-family figure at coverage 0.972 is `0.338` (plan: about 0.34). Red-cell readings are declared for every family and agree with `guide/studies.md` "Red cells". The new `scale_ordering` gate is overstated (new finding 3) |
| 3 (major) notebook and guide | resolved: section 7 lists `treatment-rules.ipynb:1150-1165` and `example-notebooks.md:319`, 4.11 adds the slow run, and section 8 adds the release-thread coordination |
| 4 (minor) lists | resolved: every pin, source and docs locator of the finding is listed (4.10, 3.4, 7) |
| 5 (minor) refusal 1 | partly resolved: the reason is restated correctly, but the refusal text still describes the vertex wrongly outside the plain value (new finding 5) |
| 6 (minor) refusal 2 | resolved: the "another target" reason matches `_axis_benchmark_refusal`, and "no meaning" is gone |
| 7 (minor) benchmark spec | the adopted parts are resolved (fields, vertex wording, K = 3 in W13, M8 by mechanism), but the contrast root search has a gap (new finding 4). **The rejected sub-point is rightly rejected.** `contour_data` (`omitted_variable.py:3873-3884`) has no benchmark argument. `plotting/_confounding.py:498,516` takes `BenchmarkResult` objects from the caller. The facade binds `benchmark`'s own signature (`assessment.py:3326-3332`, `_validate_benchmark_arguments` `:3516`), so `nu_regressor` reaches it. `assess()` declines to choose benchmark covariates (`assessment.py:3528-3537`). The review's premise was wrong |
| 8 (minor) clustered single split | resolved: anchors `tmle.py:8722`, `:8786` (`cross_validated_variance(fold_curve, indices, cluster)`), `:8374-8381` and `omitted_variable.py:3070-3073` verified. W8 adds the clustered zero-strength equality and a row-rule mutation |
| 9 (minor) scope | resolved: one plug-in reading, and S10 added. S10 leads to new finding 1 |
| 10 (minor) default regressor | resolved, given that the routing is confirmed above |
| 11 (nit) value SDs | resolved: $S=\sqrt{0.5\cdot0.5/0.5}=0.707$, and 2.59 and 9.78 match the earlier `exact.py` |
| 12 (nit) coherence | resolved (W16) |
| 13 (nit) sizing cell | resolved: `fam.py` gives `3200 ... 0.8797 ... 0.7792`, matching 0.880 and 0.779 |

## New findings

### 1. major: S10 (and S9, S8) register limit rows for estimates whose own interval matches no registry row

Evidence. 5.1 (`plan-n2.md:746`) says each law "has already passed its estimate's study". 3.4
(`:586`) adds one `ovb_limit` row per gated scenario, and 6.1 (`:907`) reads the limits as
supported through S1-S10. At 415fca9, the value of the optimal rule with an estimated $g$ matches
no row: `_support_rows.py:754-757` says "every other composition of the optimal value, an
estimated g among them, matches no row". `docs/technical-reference/index.md:27` says the same:
"An estimated g ... read experimental". The in-sample optimal value is calibrated only with the
known treatment mechanism (`learned-rule-optimal-compositions.md:120`, `in_sample__declared`).
`_learned_rule_in_sample_law` fits no `OptimalRuleValue` and has no optimal truth $\theta_s$, so
S10 needs a new fit and truth. S9 (estimated $g$) is in the same position, and so is S8: the
three-arm row T45 was withdrawn and its study is reporting (`_support_rows.py:751-753`). The
plan never says how an `ovb_limit` row joins the estimate's own label. `_sg_rows`
(`_interpretation.py:1490-1530`) builds a self-contained `CalibrationScope`. So these rows could
license supported limits on a fit whose CI reads experimental, although W8 makes the two equal at
zero strength. A red in S9 or S10 would also confound the bound with an unvalidated estimate.

Remediation. Either make S8, S9 and S10 `reporting` (diagnostic rows that license nothing), or
state, and test in 4.6, that an `ovb_limit` row never prints a better label than the estimate's
own resolution. The second option keeps the rows gated, but they license nothing until the
estimate has a row. Correct the sentence at `:746`. List the new S10 fit and truth harness in
the files of section 5.

### 2. minor: the stacked report's curve omits the fold-weight term, so W8 as written fails

Evidence. Under the stacked report $\omega_v = W_v/W$ depends on the row weights, so
$\hat{\bar\nu}$ has the extra curve term $n w_i/W\,(\hat\nu_{v(i)} - \hat{\bar\nu})$, which the
$c_i$ of 2.2 (`:241`) lacks. `fd.py`: `stacked=True strata=False max abs(plan - FD) 6.00e-03` and
`stacked=True strata=True ... 6.27e-03`. Adding the term gives `3.59e-09`. W8 (`:632`) takes the
finite difference "in the row weights" on the weighted exact frame with ParityRule fold rules
that differ, so it would fail at $10^{-6}$. The term vanishes asymptotically under C3, and it is
zero in variance on unweighted equal folds. So this is a specification error, not a coverage
risk.

Remediation. Add the term to $c_i$ for the stacked report (and to the split mean, if a stacked
split mean is reachable), or state that W8 holds $\omega_v$ fixed and say why the term is
negligible. Add a mutation that drops it.

### 3. minor: `scale_ordering` cannot see the scale the limits read

Evidence. 5.2 (`:781`, `:799`) says the gate measures "a limit scale below $\nu$", with target
failure "a setting in which the scale that the limits read falls below the exact scale". Both
sides are truths: $\nu_n \le \bar\nu_n$ holds for any fold representers by Minkowski, and
$\nu^2_{\sup} \le M$ holds pointwise (W10). So no setting can fail it. It catches only a truth
module that computes the two norms inconsistently. Even then it misses a wrong representer,
because Minkowski holds for any $\alpha_v$. It never reads $\hat{\bar\nu}$. Only the bias rule
ties the estimated scale to $\bar\nu_n$, so the claim rests on the bias rule alone.

Remediation. Relabel it as a truth-module self-check, with target failure "an inconsistent
truth computation". Say that the bias rule alone carries the estimated-scale claim, or move the
check to the design test.

### 4. minor: the contrast benchmark's root search has no sign change, and the natural-course contrast is unspecified

Evidence. For a contrast with $K$, $\pi = K$ gives $\sum_a c_a(\pi_a - K_a)^2 = 0$, so
$F(\lambda) \ge 0$ for every $\lambda$, and $F = 0$ on all of $[\lambda^\star, \infty)$. "A
one-dimensional root search finds the root" (`:449`) fails there, because a bracketing solver
needs a sign change. The ratio is also $0/0$ at $\pi = K$. The natural-course contrast's
$\nu^2_\pi - 1$ is not of the form $\sum\pi^2 c_a$: its Dinkelbach objective carries the
constant $\lambda - 1$. W13 tests `Static(0)` and a stochastic $K$ only.

Remediation. Define $\lambda^\star = \inf\{\lambda : F(\lambda) \le 0\}$ over $\pi \ne K$, and
bisect on $F > 0$. Specify the natural-course objective, or refuse that benchmark. Add it to W13.

### 5. minor: refusal 1's text names the least likely arm in every setting

Evidence. The text (`:138`) says $\nu^2_{\sup}$ "belongs to the least likely arm" and that the
estimate scores "the arm that the estimated mechanism ranks least likely". For a contrast, the
vertex is $\arg\max_b(1-2K(b))/g(b)$ (2.8). At a level, it is $\arg\min_a g\,q_z$. The
alternative (`:146`), "supply the known treatment mechanism", is not enough with an
intermediate, whose mechanism must be known too (2.7, 2.8).

Remediation. Say "the arm at which the setting's second moment is largest", and name every
mechanism the setting reads in the alternative.

### 6. minor: the sizing does not state which of the guide's budget rules applies

Evidence. 5.3 (`:828`) sizes from a normal model fitted to the guide's generic points (c = 0.726
or 0.756). Neither fit reproduces all three points: `fam.py` gives 0.12 and 0.034 at R = 800
against the guide's 0.16. A 400-draw pilot leaves a predictive SD of about $0.75/\sqrt{400}
\approx 0.037$, about half the 0.07 band half-width. For that case `guide/studies.md`
("Calibration budgets across arms") prescribes at-target sizing, which the plan does. The guide
also requires extending the pilot of any row whose plug-in pass probability is below 0.90, and
diagnosing a confirmed departure before the declaration. The plan states neither step.

Remediation. Name the at-target rule in 5.3 and in the design test (4.9). Add the
pilot-extension and departure steps to the ladder.

### 7. nit: wording

- `:854` says 0.90 is "the 0.90 the review asks for". The review asked for no such floor. The
  design test (`:711`) asserts 0.90 for the product, which reaches 0.967. Assert 0.95, the
  guide's figure, which holds.
- `:802`: $S\sigma_0\bar\nu = 0.1816$, not 0.179. The 0.179 is $S\sigma_0\nu$ (`fam.py`).
