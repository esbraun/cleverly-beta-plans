<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zqCgia7Y3wny5shHjyvr3WED)_

Row X11 (n2), PR 3 of 3: `benchmark()` on learned-rule values and a uniform benchmark of the value
of the optimal rule. With it the (n2) row leaves the roadmap.

## What this changes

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

The uniform gain is biased upward in finite samples: the supremum turns estimation error into a
gain, so an independent noise covariate read 0.060 at n = 400 against 0.052 for `W2`. The note
and both docs pages say so.

## Evidence

No study is registered here, and no registered study's results move: no estimate, bound or limit
changes, and the benchmark of every other fit is unchanged. The benchmark of a learned-rule value
reads the shipped gains at the combined representer, so it borrows the bound's evidence; the
limits of the bound it feeds read the `learned-rule-ovb-limits` rows of #894 as before. The
uniform benchmark carries no study, and its gain is a point reading.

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

S5 note (diagnosis only, no code change): at the S5 study's $z = 0$ the fold-norm scale runs low
by about 0.6% at n = 2,000, from the curvature of the square root and the doubly robust remainder
of each fold's norm, both $O(1/n)$. That moves the necessity end about 0.05 SD toward the
estimate, and the shift halves by n = 8,000 (`rows/X11/s5-bias-diagnosis.md`).

## Shared tests edited

- `tests/unit/_capability_sweep_support.py`: every estimated-$g$ optimal kind answers `benchmark`
  with a `LinearRegression` `nu_regressor`; the new kinds `learned_rule_ep_benchmark` and
  `optimal_rule+ep_sieve`; M8 keeps the known-$g$ optimal kind and the learned-rule kinds whose
  rules read `W1`, under the signature "this fit's learned rules read".
- `tests/unit/test_capability_row_predicates.py` pinned the old message of the positional
  `benchmark` call and now pins the gated sentence on both routes.
- `test_learned_rule_optimal.py`, `test_learned_rule_optimal_compositions.py` and
  `test_learned_rule_refusals.py`: the pins of the removed benchmark refusals now assert that the
  uniform benchmark runs, or that refusal 2 is the row's reason with no roadmap pointer.
- `tests/unit/test_sensitivity_summaries.py` names the new `uniform_benchmark` note.
- `tests/unit/tutorial_semantics/treatment_rules.py` pins refusal 2 on the tutorial's learned rule,
  beside PR 2's pin of the limits as descriptive.

## Docs

Updated: `validation-methods.md` (the benchmarks of learned-rule values and the uniform
benchmark), `point-treatment-tmle.md`, `scope-and-refusals.md`, `evidence.md`,
`hard-stop-review.md`, `user-guide/learned-rules.md`, `development/example-notebooks.md`, and the
markdown of `examples/treatment-rules.ipynb`. The tutorial keeps PR 2's sentence about the
coverage study and states refusal 2; its main path stays under the 2,000-word budget because the
limits sentence moved into the Details dropdown. `roadmap.md` drops the (n2) rows and the "part
(n2) remains" sentences, since this PR ships the last part, and `roadmap-delivered.md` records
X11 part (n2) whole: the limits, their study (#894) and the benchmark. Each other page
`docs_impact` lists is waived below.

## Checks

- `ruff format --check .`, `ruff check .`: clean. `mypy` on `src/cleverly/sensitivity`,
  `interventions/learned.py`, `assessment.py`, `plotting/_confounding.py` and
  `_summary/vocabulary.py`: no issues.
- Before the merge of main: the review fixes passed the targeted suites with the learned and
  optimal sweep kinds and every mutation (5789 passed, 1 skipped), and the re-review fixes 1310
  passed; the two M1 source mutations fail 8 and 2 tests, and the r2-m1 mutation fails 2.
- After the merge of main (#894's registration; the conflicts in `example-notebooks.md`,
  `roadmap.md` and `roadmap-delivered.md` kept both sides):
  - this PR's test files, the capability predicates, the `learned-rule-ovb-limits` registry and
    design tests, `test_check_summaries`, the limit-coverage registry, `test_rule_widened_interval`,
    `test_refusal_codes`, `test_support_rows`, the asymmetric and interval audits,
    `test_study_provenance`, the documentation tests and the tutorial semantics: 9093 passed;
  - `test_capability_row_sweep.py -k "learned or optimal"`: 435 passed;
  - `test_documentation_runtime.py -k treatment-rules -m slow`: passed.
- `nox -s docs` on a clean `_build` (and fresh autosummary stubs) succeeded.
  `python -m tests.prose` left no unjudged finding, and the ledger did not change.
- `python -m tests.docs_impact --worktree --body-file` on this body: PASS.
- The fast suite was not run in the cloud; CI runs it.

Docs-waiver: docs/api/plotting.md: the API page names no learned-rule contour and the confounding plot's signature is unchanged
Docs-waiver: docs/user-guide/assessment.md: the benchmark row still needs explicit covariates, and the guide names no positional call or learned-rule fit
Docs-waiver: docs/user-guide/estimands.md: it names no benchmark of a learned rule
Docs-waiver: docs/user-guide/plots.md: it describes benchmark marks on a contour in general, which stays true for the uniform record
Docs-waiver: docs/user-guide/policies.md: it names no benchmark of a learned rule
Docs-waiver: docs/user-guide/sensitivity.md: its benchmark text covers ordinary fits and stays true; learned-rules.md carries the learned-rule condition

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4Xubybzoynh4Wv4fyR
