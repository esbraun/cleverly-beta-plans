# X11 (n2) PR 3, the benchmarks: re-review of the remediation

Reviewer: a fresh, narrow re-reviewer. Worktree `/home/user/cleverly-tmle-n2b`, branch
`claude/x11-n2-benchmarks`, head `e2e61eb`. Diff `a4070cc..e2e61eb`, reading only commit `e2e61eb`
(the merge `d604875` of `claude/x11-n2-limits` does not touch the files PR 3's fixes change). I made
no edits, commits or pushes in the worktree. I ran the source mutations on scratch copies under the
session scratchpad.

Runs on `e2e61eb`, all passed:

- `test_optimal_rule_sensitivity.py` and `test_plotting_confounding.py`: 226 passed.
- `test_capability_row_predicates.py`, `test_learned_rule_bound.py`, `test_learned_rule_refusals.py`
  and `test_learned_rule_optimal.py`: 687 passed.
- `test_capability_row_sweep.py -k optimal_rule`: 240 passed. `-k ep_sieve`: 30 passed.
- The documentation prose, links and capability-map tests, with `test_sensitivity_summaries.py`:
  5,773 passed.

## Findings of the first review

| finding | status | evidence |
| --- | --- | --- |
| M1, fit-level witness | fixed (one component left, see new minor r2-m1) | `tests/unit/test_optimal_rule_sensitivity.py:2161-2382`. `_uniform_inputs` calls the production `cross_fit_predictions` with a fresh `LinearRegression`, the stored first-split folds and the short design. It recomputes the stratum rows from `data.strata == parameter.stratum` and the share by hand, and checks the stored comparator against a hand-built `Static(0)` one-hot and the stored natural flag against the case. It does not call `_uniform_benchmark`. It does read `_sup_moments` for the unregressed per-arm moments, as the first review's fix asked. That moment's value is witnessed against the mechanism at `:511-551`. Source mutations on scratch copies: `inverse * scale` fails 8 tests, `comparator=None` fails 2, `natural=None` fails 2, and a share of 1 fails 2. This matches the remediation table |
| M2, the declared EP sieve | fixed | `omitted_variable.py:4556-4581` sets `sieve=None` and keeps the remaining modifiers' domains and levels. Statistically this is sound. The treatment gain reads $\hat h^s_a = 1/\hat g_s$ through `_sup_moments(short_result)`, and the rule does not enter it. The rule enters `psi_short`, which the record reports and no gain reads, and $\sigma^2_s$ through targeting, which is second order and is stated. `benchmark_refusal` returns `None`, and the call runs, so the row and the call agree (`test_a_declared_sieve_benchmarks_with_the_default_sieve`, and the new sweep kind `optimal_rule+ep_sieve`, `_capability_sweep_support.py:696-710,3375`, 30 sweep cases pass). The note (`vocabulary.py:4512`) and `validation-methods.md` say how `psi_short` was learned |
| m1, zero short probability | fixed | `_rule_bound.py:760-761` refuses any non-finite `h` before every target branch. The test is parametrized over the natural course, the value and `Static(0)`, at $m=1$ and $m>1$ (`test_optimal_rule_sensitivity.py:2134-2158`). The refusal is explicit, `invalid_declaration`, with an actionable alternative. Its wording and the stale `benchmark` docstring are nits r2-n1 and r2-n2 |
| m2, upward finite-sample bias | fixed | note `vocabulary.py:4509-4511`, `validation-methods.md:1474-1481`, `learned-rules.md:208-215`, and `test_an_unrelated_covariate_reads_a_positive_uniform_gain` (`:2420-2449`). The claim is true: $\lambda^\star$ is a supremum over regimes of a ratio of two independently estimated moments, so symmetric error raises it. The test reproduces 0.060 against 0.052 for `W2` at n = 400. The numbers for other seeds and n = 3,200 are uncited in the repo (r2-n3) |
| m3, strata covariate on a stratum value | fixed | `omitted_variable.py:4204-4207,4245-4272`. The refusal is scoped to `parameter_axis == "learned_rule"`, a named estimand that resolves to a stratum parameter, and a named covariate in `data.strata_names`. The facade predicate passes `arguments.get("estimand")` (`assessment.py:6858-6860`), and `benchmark` passes `estimand` (`:4429`). The row and the call agree: the test checks the row, the call and both controls (marginal value with `W2`, stratum value with `W1`). I also checked the facade call, which raises the same sentence. The reasoning holds: within $S=s$ the strata covariate is constant, and keeping it in $W_{-j}$ for other drops makes the uniform regression condition on $S$ |
| m4, `nu2_estimator` | fixed | `omitted_variable.py:4423-4437`: on an optimal fit `doubly_robust` is read as `plugin` for the uniform path only, and a non-uniform estimand gets the requested estimator back. My probe compared the whole `BenchmarkResult` (`dataclasses.asdict`), including `features`, `cf_d`, `cf_y`, `sigma2_long` and `psi_short`, under `auto`, `plugin` and `doubly_robust`: identical. Documented in `validation-methods.md:1474-1476` |
| m5, $T \ne 1$ | fixed | `_stratum_law()` with $T=2$ (`:2003-2015`). The test checks enumeration, the bracket and the general objective, with a $T=1$ control that misses by more than 0.01 (`:2102-2118`) |
| n1, zero-coefficient face | fixed | `_rule_bound.py:597-610`. On a face with some $c_a=0$, that arm's stationarity forces $\mu=0$, so the face's other arms sit at $K$, the zero arm takes $1-\sum K\ge0$, and the point is feasible with value $\sum_{a\notin S}c_aK_a^2$. The value is attained, so it is a valid candidate, and it is the only stationary value such a face has. Test `:1946-1955`. My own random check covered 2,100 cases over 2 to 4 arms, with zero coefficients and one-hot $K$, against a simplex grid. It found no case where the grid beats the returned value by more than $9\cdot10^{-16}$, and every regime is feasible and attains its value |
| n2, guard branches | fixed | comments at `_rule_bound.py:681,765` |
| n3, `regime` docstring | fixed | `_rule_bound.py:522-526` |
| n4, contour comment | fixed | `test_plotting_confounding.py:1102-1103` |
| n5, user guide and tutorial wording | fixed | `learned-rules.md:300-301`, `treatment-rules.ipynb:1162` |
| docs item 3, in-sample regression | fixed, and true | `validation-methods.md:1463-1465`. `Folds.single()` (`learners/crossfit.py`, the `cross_fit=False` path) trains and predicts on every row, so the in-sample fit regresses on every row |

The docs claims I was asked to check are all true per the code: the finite-sample upward bias, `nu2_estimator` read as plug-in, and the in-sample regression on every row.

## New findings

Counts: **0 blockers, 0 majors, 1 minor, 3 nits.**

### r2-m1 (minor). The mean over splits in `_sup_moments` is still unwitnessed

The first review's M1 listed "the mean over splits" among the unwitnessed components. The
remediation does not cover it. All four witness cases are single-split fits, and the witness reads
the averaged moment from `_sup_moments` itself. The mutation `return scales[0], scales[0].inverse`
(`omitted_variable.py:4604`) passes the 29 benchmark tests of `test_optimal_rule_sensitivity.py`. It
also passes the 74 benchmark, uniform and repeats tests of `test_plotting_confounding.py`,
`test_learned_rule_optimal.py` and `test_capability_row_sweep.py`.

Failure scenario: on a `repeats=2` optimal fit, a change that reads only the first split's moments
gives another `nu2_long`, `nu2_short` and `gain_d`, and no test sees it.

Fix: add a fifth case to `_UNIFORM_CASES` on `fit_optimal_rule_repeats`. Average the per-split
`_sup_rule_nu2(...).inverse` by hand, and add a "first split only" control.

### r2-n1 (nit). The zero-probability sentence names the value for every target

`ZERO_SHORT_PROBABILITY_REFUSAL` (`_rule_bound.py:500-510`) begins "benchmark of the value of the
optimal rule has no defined treatment gain". A contrast request (`ate_optimal_rule[...]`) gets the
same sentence. Consider "benchmark of the optimal rule's value or contrast".

### r2-n2 (nit). The `benchmark` docstring still scopes that refusal to the natural course

`omitted_variable.py:4399-4401` says "The contrast of the optimal rule with the natural course also
refuses when the short mechanism gives some arm probability 0". Every target refuses now.

### r2-n3 (nit). The docs cite seed and n = 3,200 figures that have no test or artifact in the repo

`validation-methods.md:1479-1480` says "on three seeds it read 0.03 to 0.06, and 0.012 to 0.017 at
n = 3,200". Those come from the first reviewer's `probe_null.py`, which lives outside the repo.
Either cite the probe as descriptive or keep only the n = 400 figure, which the test pins.

The zero-probability refusal is data dependent (it needs `g_bounds` with lower bound 0 and a short
refit), so the `benchmark` row cannot predict it. This was already the case for the natural course
before the fix. It is not new in kind, and I do not count it.

Verdict: clean

## Remediation (8e46afa on claude/x11-n2-benchmarks)

| item | fix | witness |
| --- | --- | --- |
| r2-m1 | `_UNIFORM_CASES` gains a `repeats` case on `fit_optimal_rule_repeats` (two splits). The witness now averages each split's `_sup_rule_nu2(...).inverse` by hand (`_split_moments`) for both fits and every case, rather than reading `_sup_moments`' mean. `test_the_moments_average_every_split` is the first-split-only control: it moves `nu2_long` and `nu2_short` by more than 1e-3 relative. | The mutation `return scales[0], scales[0].inverse` (`omitted_variable.py:4604`) fails 2 tests (`test_the_record_reads_the_hand_inputs[repeats]`, `test_the_moments_average_every_split`); source restored, sha256 3d1dcc9a… checked. |
| r2-n1 | `ZERO_SHORT_PROBABILITY_REFUSAL` now begins "benchmark of the optimal rule's value or contrast", and says the infinite moment is that of "a value or contrast whose regime offers that arm". | The existing zero-probability tests over natural, value and static0 pass. |
| r2-n2 | The `benchmark` Raises text says that the value of the optimal rule and each of its contrasts refuse at a zero short probability. The `nu_regressor` entry now says "value of the optimal rule or its contrasts", to match the ValueError. | Not applicable (docstring); numpydoc and `nox -s docs` pass. |
| r2-n3 | `validation-methods.md` drops the three-seed and n = 3,200 figures, and the exact 0.060 and 0.052, which the test does not pin. It now states what `test_an_unrelated_covariate_reads_a_positive_uniform_gain` checks: on one draw at n = 400, a gain between 0.01 and 0.1 and above half that of `W2`. The PR body repeats no figures. | The test pins the stated range. |

Validation: test_optimal_rule_sensitivity, test_learned_rule_bound, test_learned_rule_refusals, test_capability_row_predicates, test_learned_rule_optimal_compositions, test_documentation_api and test_plotting_confounding, 1310 passed. ruff check and format are clean; mypy is clean on the two changed modules. Prose ledger unchanged; docs_impact PASS; `nox -s docs` succeeded.
