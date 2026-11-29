## Benchmark learned-rule values and the value of the optimal rule (X11 part (n2), PR 3 of 3)

Claim: with every fold rule of every split held fixed, a learned-rule value is the regime
functional of $g^\star = \sum_v \omega_v 1\{a = d_v\}$. When no rule reads a dropped covariate
$W_j$, $g^\star$ is a function of $W_{-j}$, so the value is also a functional of the short model,
which is what Assumption 2 of Chernozhukov et al. (arXiv:2112.13398v6, Sec 3.1, p. 14) asks of a
short parameter. Theorem 2 then covers the pair, and the shipped gains (Appendix E.1, p. 25;
Remark 8, p. 28) apply at the combined representer. The value of the optimal rule has an upper
side that holds for every regime, so its benchmark is uniform over the regimes of $W_{-j}$:
$\text{gain}_D = \lambda^\star - 1$, $\lambda^\star = \sup_\pi \nu^2_{L,\pi}/\nu^2_{s,\pi}$, solved
by Dinkelbach's method, with $\rho = 1$ (Sec 5.2.3, v6 pp. 32-33). The supremum over regimes is
this package's step.

Read first: `uniform_gains` and its inner maxima in `src/cleverly/sensitivity/_rule_bound.py`,
then `benchmark_refusal`, `_learned_rule_refit` and `_uniform_benchmark` in
`src/cleverly/sensitivity/omitted_variable.py`, then `FrozenLearnedRule.fold_rules` and
`_frozen_fold_rules` in `src/cleverly/interventions/learned.py`.

| piece | what it does |
| --- | --- |
| learned-rule refit | `freeze_learned_rule(result, fold_rules=True)` carries every split's $n \times V$ rule matrix and folds; the refit reuses the folds (`frozen_folds=`), and a matrix that differs from the stored one raises `RuntimeError`, a defect |
| refusal 2 | `learned_rule_benchmark_refusal(read)`, `invalid_declaration`, when a rule reads a dropped covariate: the EP loss reads its modifiers, every other loss and the plug-in rule read every covariate (`rule_inputs`) |
| inner maximum, value | the vertex of the largest coefficient when it is at least 0, else $\pi_a \propto 1/c_a$ with value $1/\sum_a 1/c_a$ |
| inner maximum, contrast with $K$ | the closed-form stationary point on every face of the simplex, plus the vertices; the predicate form of bisection, because $F \ge 0$ everywhere |
| natural course | deterministic rules of $W_{-j}$ only (over stochastic regimes $\lambda^\star = \infty$), $F = P_n\max_a c_a + \lambda - 1$, bracket $(\bar\lambda m - T)/(m - T)$ with $\bar\lambda = \max(\hat\lambda_{\rm hi}, 1)$ and $T$ the natural course's term (1 off strata) |
| zero short probability | every target refuses with `ZERO_SHORT_PROBABILITY_REFUSAL`, since a regime that offers the arm has an infinite short moment |
| short rule | the short refit relearns the optimal rule; an EP rule keeps its other modifiers and takes the default sieve, since the rule never enters the treatment gain |
| strata | a stratum value refuses a covariate of its strata, row and call alike |
| `nu2_estimator` | does not reach the uniform gains; `"doubly_robust"` reads as `"plugin"` there |
| $\hat r_a$ | a cross-fitted regression of the long per-arm second moment on $W_{-j}$, on the folds of the first split, with the new keyword `benchmark(nu_regressor=...)` (the default library when `None`); passing it off the optimal value raises `ValueError` |
| `BenchmarkResult` | `nu2_long`, `nu2_short` at $\pi^\star$, so `gain_d` $= \lambda^\star - 1$ by the shipped formula; `psi_short` the short refit's optimal value; `rho = 1`; the summary adds the `uniform_benchmark` note |
| plot | `plotting.confounding` marks a uniform record on either side's contour; it no longer compares that record's $\nu^2$ with the side's scale, which neither side reads |

Removed: `LEARNED_RULE_BENCHMARK_REFUSAL`, `LEARNED_RULE_IN_SAMPLE_BENCHMARK_REFUSAL`,
`OPTIMAL_RULE_BENCHMARK_REFUSAL` and the `_X11_N2` roadmap tag. New: `UniformGains`,
`uniform_gains`, `UNIFORM_FLOOR`, `ZERO_SHORT_PROBABILITY_REFUSAL`, `rule_inputs`,
`learned_rule_benchmark_refusal`, the fields `FrozenLearnedRule.fold_rules` and `.folds`, and the
keyword `nu_regressor`. A known treatment mechanism keeps the known-treatment refusal.

Also fixed: `result.sensitivity.benchmark(["W2"])` with the covariates passed by position was
gated on the default covariate, not the named one (`assessment._require_call`). The facade now
reads a positional argument as the keyword. `test_capability_row_predicates.py` pinned the old
message and now pins the gated sentence on both routes.

Witnesses (CLAUDE.md "exact-law checks are blind"):

- W12 (`test_learned_rule_bound.py`): on an EP rule of `W1`, with one split, two splits and in
  sample, the refit's fold rules and folds equal the fit's, and the gains equal the shipped
  formulas by hand, with a nonzero $\Delta\psi$. A refit that relearns the rules trips the guard
  (mutation control). Refusal 2 is pinned on the cross-fitted and in-sample EP rule, the plug-in
  rule, and the positional facade route.
- W13 (`test_optimal_rule_sensitivity.py`): $\lambda^\star$ against a grid search over the simplex
  with a Nelder-Mead polish. On the two-cell law the mixed regime gives $2/3$, and the
  vertices-only maximum gives $1/2$ (mutation). Three arms, a tied law (an interior row and a row
  with two positive coefficients at the root), static and stochastic contrasts and a three-arm
  contrast match. Brent's method stops at the bracket on the three-arm contrast (mutation).
- W13, natural course: enumeration over deterministic rules; the known roots 1.2 and 0.88. The
  value's bracket, an unclamped bracket at $\hat\lambda_{\rm hi} = 0.9$ (stops at 0.72) and
  stochastic regimes each miss (mutations), the stochastic ratio passes 100 as $\pi \to g_s$, and a
  zero short probability refuses at $m = 1$ and $m > 1$.
- The routing test: the facade forwards `nu_regressor` to the call.
- Fit level (review M1): the record equals `uniform_gains` on inputs rebuilt by hand from the
  stored nuisances (regressed long moment, stratum scale, comparator, natural flag), on the value,
  `Static(0)`, the natural course and a stratum value; each piece has a control, and the four
  source mutations fail it. A stratum law with $T = 2$, a zero-coefficient face, the declared EP
  sieve, the strata refusal, `nu2_estimator` and an unrelated covariate's positive gain each have a
  test.
- 4.7 (`test_plotting_confounding.py`): a learned-rule contour draws its benchmark at the gains,
  and a record with another $\nu^2$ refuses (mutation). The optimal-value contour draws the uniform
  record on the lower and the upper side, with the note, and the same record without its
  `optimal_rule` feature refuses (mutation). The two sides read different scales.
- Sweep: every estimated-$g$ optimal kind answers `benchmark` with a `LinearRegression`
  `nu_regressor`; the new kind `learned_rule_ep_benchmark` (an EP rule on `W2`) answers it.
  M8 keeps `optimal_rule` (known $g$) and the learned-rule kinds whose rules read `W1`, under the
  signature "this fit's learned rules read".

Deviation from plan rev 5, section 7: the plan removes the (n2) roadmap row in this PR, assuming
PR 2 brought the limits' study. This branch is cut from `claude/x11-n2-limits` (1600256), which
has no study, so the row keeps the limits' study and drops only the benchmark. The row leaves when
the study PR merges. `roadmap-delivered.md` gains "X11 part (n2), the benchmark".

Found on the base and fixed here: the treatment-rules tutorial's semantic check still expected
`bound.ci_lower` to raise, which PR 2's limits ended, so the slow notebook test failed on
1600256. The check now pins the limits as descriptive and the benchmark's refusal 2. The
tutorial's main path stood at 2,018 words against the 2,000 budget on the base; moving the limits
sentence into the Details dropdown brings it under with the new benchmark sentence.

S5 note (diagnosis only, no code change): at the S5 study's $z = 0$ the fold-norm scale runs low
by about 0.6% at n = 2,000, from the curvature of the square root and the doubly robust remainder
of each fold's norm, both $O(1/n)$. That moves the necessity end about 0.05 SD toward the
estimate, and the shift halves by n = 8,000 (`rows/X11/s5-bias-diagnosis.md`).

No registered study's results move: no estimate, bound or limit changes, and the benchmark of
every other fit is unchanged.

Docs-waiver: docs/api/plotting.md: the API page names no learned-rule contour and the confounding plot's signature is unchanged
Docs-waiver: docs/user-guide/assessment.md: the benchmark row still needs explicit covariates, and the guide names no positional call or learned-rule fit
Docs-waiver: docs/user-guide/estimands.md: it names no benchmark of a learned rule
Docs-waiver: docs/user-guide/plots.md: it describes benchmark marks on a contour in general, which stays true for the uniform record
Docs-waiver: docs/user-guide/policies.md: it names no benchmark of a learned rule
Docs-waiver: docs/user-guide/refutation.md: no refutation changes; the route is the shared learned.py module
Docs-waiver: docs/user-guide/sensitivity.md: its benchmark text covers ordinary fits and stays true; learned-rules.md carries the learned-rule condition

The uniform gain is biased upward in finite samples: the supremum turns estimation error into a
gain, so an independent noise covariate read 0.060 at n = 400 against 0.052 for `W2`. The note
and both docs pages say so.

pytest (targeted): see the verification list in the progress entry.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Xubybzoynh4Wv4fyR
