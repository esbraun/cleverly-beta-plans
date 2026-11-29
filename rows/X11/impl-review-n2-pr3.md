# X11 (n2) PR 3, the benchmarks: implementation review

Reviewer: a fresh implementation reviewer. Code: `/home/user/cleverly-tmle-n2b`, branch
`claude/x11-n2-benchmarks`, head `a4070cc`, diff `1600256..a4070cc` (27 files). Plan: `plan-n2.md`
rev 5, sections 2.9, 4.5 and 6.2. Sources: `sources-n2.md` section 2. Draft body:
`pr-body-n2-benchmarks.md`. I read the code, not the summary. I made no code edits, commits or
pushes. My probes and mutation runs are in `rows/X11/scripts/review-n2-pr3/`. The mutated source
trees were scratch copies outside the worktree.

Counts: **0 blockers, 2 majors, 5 minors, 5 nits.**

## What I checked and found sound

- **Inner maximum for a value** (`_rule_bound.py` `_value_maximum`). If $\max_a c_a \ge 0$, then
  $\sum_a\pi_a^2c_a \le \max_a c_a\sum_a\pi_a^2 \le \max_a c_a$, so the vertex is the global
  maximum. If every $c_a<0$, the problem is concave and its maximizer is $\pi\propto 1/c_a$ with
  value $1/\sum_a(1/c_a)$. The two branches meet continuously at $\max_a c_a = 0$. Ties under
  `argmax` give equal values. A random search of 3,000 coefficient vectors against a 300-tick
  simplex grid found no gap (`probe_inner.py`, part 2).
- **Inner maximum for a contrast** (`_contrast_maximum`). On face $S$ the stationary point
  $\pi_a = K_a + \mu/(2c_a)$ and its value $(\mu/2)^2\sum_S 1/c_a$ are right, and so is the vertex
  formula $\sum_a c_aK_a^2 + c_a(1-2K_a)$. The global maximum of a quadratic on the simplex lies
  in the relative interior of some face, where it is a stationary point of the restriction. A
  singular face ($\sum_S 1/c_a = 0$) has either no stationary point or an affine set of them,
  and the value along that set reappears on a lower face, so skipping it is sound. The only gap is
  a face with a zero coefficient (nit n1). The same random search agrees to $7\cdot10^{-16}$, and
  the returned regime attains the returned value in every case.
- **Dinkelbach and the predicate bisection.** $F(\lambda) = \sup_\pi(\nu^2_{L,\pi}-\lambda\nu^2_{s,\pi})$
  because $\hat r$ and $\hat h$ are functions of $W_{-j}$, so taking the maximum row by row is
  the supremum over regimes of $W_{-j}$. $F \le 0$ holds iff the supremum ratio is at most
  $\lambda$. The value's bracket makes every $c_a \le 0$. For a contrast $F\ge0$ everywhere, so the
  predicate form is required, and the Brent mutation shows why. The regime is read at `low`, so
  the returned ratio lies in $(\text{low}, \lambda^\star]$, which is $10^{-13}$ wide.
- **Natural-course bracket.** $P_n r_d \le \hat\lambda_{\rm hi}P_n h_d \le \bar\lambda x$, and
  $\partial_x(\bar\lambda x - T)/(x-T) = T(1-\bar\lambda)/(x-T)^2 \le 0$. So the general-$T$ form in
  `_natural_bracket` is valid for strata too. $F$ is strictly decreasing with slope at most
  $-(m-T)$.
- **CCNSS mapping.** The learned-rule path uses the shipped Remark 8 forms at the combined
  representer: `cf_d = (1 - r2_riesz)/r2_riesz` $=\nu^2_{\rm long}/\nu^2_{\rm short}-1$, with
  $\rho$ from $\Delta\psi$. The uniform path sets `gain_d` $=\lambda^\star-1$ from `nu2_long/nu2_short`
  at $\pi^\star$, uses the same `cf_y`, and sets $\rho=1$ (Sec 5.2.3). `delta_psi` keeps the
  shipped sign, short minus long. The supremum over regimes is the plan's own step, and the docs
  say so.
- **Refusal 2.** `rule_inputs` matches modifiers by adjustment-column name. `Modifiers.columns`
  holds caller names, not indicator names (`adjustment_columns`, `_ep_modifier_refusal`), so an
  encoded categorical modifier is caught. An optimal-value fit cannot also report
  `ey_learned_rule` (the fit refuses that pair), so its non-uniform estimands cannot slip past
  `benchmark_refusal` and reach a relearning refit.
- **The learned-rule guard.** `_frozen_fold_rules` picks the stored matrix by its folds. The
  `RuntimeError` guard compares the refit's matrices with the stored ones, and the mutation that
  relearns the rules trips it on one split, on two splits and in sample. A frozen replay of one
  realized rule per row refuses in `freeze_learned_rule(fold_rules=True)`.
- **Flag (a), the contour check** (`plotting/_confounding.py:343`). The uniform record's `gain_d`
  comes from `uniform_gains`, and `cf_y` comes from $\sigma^2$. Neither reads either side's
  $\nu^2$ or the `nu2_estimator` (`probe_nu2_estimator.py`: `auto` and `plugin` give identical
  records). So a $\nu^2$ comparison has nothing to catch, and the estimand and estimate checks
  still run. Every estimand of an optimal fit is an optimal stem, so no single-regime record
  carries the `optimal_rule` feature. A learned-rule record from the paired fit has the same
  $\hat\psi$ but another estimand, and it is refused. The mutation (`features=()`) refuses. The
  skip is sound.
- **Flag (b), the facade.** `_require_call` now passes `args[0]` as `covariates` for
  `benchmark`. The predicate test now checks the gated sentence on both routes and moves the old
  equality to the free function, which still raises the bare reason. This is a real behaviour
  change with its test updated, and nothing was relaxed.
- **Flag (c), the tutorial.** The check pinned behaviour that PR 2 removed (`ci_lower` raising).
  It now pins the limits as descriptive and pins refusal 2 on the tutorial's plug-in rule, which
  reads every covariate, so the main-path sentence is accurate. The Details dropdown keeps "read
  them as a description".
- **Flag (d), the roadmap.** Keeping the (n2) row for the limits' study is right on a branch cut
  from 1600256, which has no study. The delivered row links `16002565…`, which is on
  `origin/claude/x11-n2-limits`.
- **Shared-test edits.** The removed pins named deleted constants. The changes to the M8 list
  and its regex follow the plan (section 6.2). `learned_rule_ep_benchmark` joins M1's list for
  the same reason as the other EP kinds. I found no test that was loosened to pass.
- **Runs.** These all passed on `a4070cc`:
  - `test_optimal_rule_sensitivity`, `test_learned_rule_bound`, `test_plotting_confounding`,
    `test_learned_rule_refusals` and `test_capability_row_predicates`: 838 passed.
  - `test_capability_row_sweep -k "optimal_rule or ep_benchmark or learned_rule"`: 405 passed.
  - The documentation prose, links and capability-map tests, with `test_sensitivity_summaries`:
    5,773 passed.

## Majors

### M1. The fit-level uniform benchmark has no witness: two mutations of its plumbing pass every test

`src/cleverly/sensitivity/omitted_variable.py:4569-4644` (`_uniform_benchmark`).

The W13 tests call `uniform_gains` on exact $(r, h)$ arrays. The fit-level tests check only
identities: `gain_d == nu2_long/nu2_short - 1`, `rho == 1`, `cf_d` clipped, the note, and that
the keyword reaches the call (`test_optimal_rule_sensitivity.py:927-967`,
`test_plotting_confounding.py:1096`). Nothing checks what `_uniform_benchmark` feeds
`uniform_gains`. That input is the regression of the long per-arm moment on $W_{-j}$, the design,
the folds, the scale `rows/share**2`, the comparator density, the natural-course flag and the
mean over splits.

Mutations, run against scratch copies of `src`, with the 24 benchmark-related tests of
`test_optimal_rule_sensitivity.py`, `test_plotting_confounding.py` and
`test_learned_rule_optimal.py` (`-k "enchmark or uniform or Uniform or nu_regressor"`):

| mutation | effect on a fit (`probe_mutation_effect.py`) | tests |
| --- | --- | --- |
| `inverse * scale` in place of `regressed * scale` (:4617), so the long moment is never regressed on $W_{-j}$. This is the reading the docs say would be wrong | value `gain_d` 0.0461 → 0.0326 | 24 passed |
| `comparator=None` (:4620), so the contrast with `Static(0)` is benchmarked as a value | contrast `gain_d` 0.0146 → 0.0461, `nu2_long` 0.0102 → 1.63 | 24 passed |

The natural-course flag and the stratum scale are unwitnessed in the same way. CLAUDE.md asks for
a nonzero witness or a mutation control for each such component. The plan's W13 list stops at
exact laws, so this is a gap in the plan that the code inherits. It is not a deviation from the
plan.

**Fix.** Add a fit-level witness that rebuilds the input by hand from the stored nuisances. Take
`_sup_moments` of both fits, regress the long moment with `cross_fit_predictions` on the short
design with the same learner and folds of split 0, and take the comparator from the stored regime
densities. Then compare `uniform_gains` on these arrays with the record, to `1e-12`. Run it on the
value, a `Static(0)` contrast, the natural course and a stratum parameter. Pair each with a
mutation control: an unregressed moment, a dropped comparator, a dropped natural flag, an omitted
share. A population witness would be stronger. Sample the TWO_CELL law with a discrete $W_{-j}$
at large $n$ with a saturated `nu_regressor` and assert that the fit's `gain_d` lands near $2/3$.

### M2. An optimal-value fit with a declared EP sieve advertises `benchmark` as available, and the call refuses

`src/cleverly/sensitivity/omitted_variable.py:4510-4533` (`_short_optimal_estimator`) and
`:4158-4200` (`benchmark_refusal`).

`OptimalRuleValue` admits `LearnedRule(loss="ep", modifiers=<all>, sieve=Sieve(...))`.
`benchmark_refusal` returns `None` for every optimal fit, so the capability row reads available.
The call then raises in `_short_optimal_estimator`. `probe_sieve_row.py` shows it:

```
ep+sieve benchmark_refusal: None
ep+sieve row available: True
ep+sieve call raised CapabilityError benchmark refits the value of the optimal rule without ['W2'], and this fit's EP rule declares a sieve, ...
```

This breaks `docs/architecture-invariants.md:634-636` ("Each row that a request resolves as
available must run"). The sweep has no optimal EP-sieve kind, so it does not see the break. The
refusal is also not in the plan, has no test (no test names it or calls
`_short_optimal_estimator`), and appears in neither `scope-and-refusals.md` nor
`validation-methods.md`. The EP branch of the short optimal refit, which reduces the modifiers,
domains and levels, is untested even without a sieve. My probe ran it and got `gain_d` 0.0461.

The refusal is also broader than it needs to be. The short refit is needed for $g_s$ and
$\sigma^2_s$, which do not depend on the rule. The relearned rule enters only `psi_short`, which
the docs call "reported and not read".

**Fix.** Choose one:

1. Move the sieve check into `benchmark_refusal`, so the row and the call agree. Add it to
   `scope-and-refusals.md`, pin its text, and add a sweep kind for the optimal EP-sieve fit that
   the benchmark row refuses.
2. Better: do not refuse. Refit the nuisances without the rule declaration, or with the default
   sieve over the remaining modifiers, and say in the note how `psi_short` was learned.

Either way, add a test of the EP branch of the short optimal refit.

## Minors

### m1. A zero short probability on the value or a known contrast gives `nu2_short = nan` and `cf_d = 1` without a refusal

`_rule_bound.py:762-768` and `omitted_variable.py:4627`.

With `g_bounds` lower bound 0, $\hat h_a=\infty$ at some entries. `uniform_gains` still returns
the right $\lambda^\star$, but `gap**2 * h` evaluates $0\cdot\infty = $ `nan`. `nu2_short > 0.0` is
false for `nan`, so `gain_d` becomes `inf`, `cf_d` becomes 1, and the record holds
`nu2_short = nan`. `probe_inner.py`, part 3, shows it: the value gives $\lambda^\star=1.375$ with
`nu2_short nan`, and the `Static(0)` contrast gives $1.25$ with `nan`. Only the natural course
refuses this case.

**Fix.** Compute the moments as `np.where(gap != 0, gap**2 * h, 0)`, or refuse every target at a
zero short probability with the natural-course sentence generalized. Pin the chosen behaviour.

### m2. The uniform gain is biased upward by estimation error, and an irrelevant covariate gets a gain as large as a real one

`probe_null.py` adds $W_3 \sim N(0,1)$, independent of everything, to the support law and
benchmarks it with `LinearRegression`:

| setting | `gain_d` of $W_3$ | `gain_d` of $W_2$ |
| --- | --- | --- |
| value, n = 400 | 0.030 to 0.060 | 0.032 to 0.052 |
| contrast with `Static(0)`, n = 400 | 0.018 to 0.034 | 0.019 to 0.031 |
| value and contrast, n = 3,200 | 0.012 to 0.017 | not run |

$W_2$ moves $g$. The supremum over regimes turns symmetric error in $\hat r$ and $\hat h$, which
come from two different learners, into a positive gain. The probe shrinks it roughly like
$n^{-1/2}$. The docs call the gains proxies, but nothing says this. The data-scientist page says
the benchmark "reports the largest strength that leaving out the named covariates shows".

**Fix.** Add one sentence to `validation-methods.md` ("Benchmarks of learned-rule values") and to
the `uniform_benchmark` note: estimation error biases the uniform gain upward, so even a covariate
unrelated to treatment gets a positive gain in a finite sample. Optionally add a fit-level null
control that bounds this at a stated $n$.

### m3. Benchmarking a stratum covariate on a stratum parameter regresses across strata

`omitted_variable.py:4595-4621`.

Strata must be adjustment covariates, and `benchmark` lets the user name one. `without_covariates`
drops the column but keeps `data.strata`. $\hat r_a$ is then regressed on $W_{-j}$ without $S$ and
multiplied by $1\{S=s\}$. That gives $E[1/g\mid W_{-j}]$ pooled over strata, where the
within-stratum $E[1/g\mid W_{-j},S=s]$ is needed. Within a stratum the stratum covariate is
constant. `probe_strata_drop.py` shows the result. Dropping `W2` on `ey_optimal_rule[...][W2=0.0]`
gives `gain_d` 0.0464, which is the marginal parameter's 0.0461.

**Fix.** Refuse naming a `strata=` covariate in the benchmark of a stratum parameter, with
`invalid_declaration` and a sentence, or regress on $(W_{-j}, S)$. Document the choice.

### m4. `nu2_estimator` is inert on the uniform benchmark, and `"doubly_robust"` refuses with the bound's sentence

`omitted_variable.py:4412`.

The uniform gains read plug-in moments. `auto` and `plugin` give identical records
(`probe_nu2_estimator.py`). `doubly_robust` raises `OPTIMAL_RULE_DOUBLY_ROBUST_NU2`, whose text is
about the bound's side, from `_median_elements`, which the uniform path uses only for
$\sigma^2$. Neither the docstring nor the field table says that the argument is ignored here.

**Fix.** State in `benchmark`'s docstring and in the field table that the uniform benchmark reads
plug-in second moments and ignores `nu2_estimator`. Then either accept `doubly_robust` (read
$\sigma^2$ with `plugin`) or refuse it with a benchmark-specific sentence.

### m5. No exact-law test exercises the natural course with $T\neq1$ (strata)

`tests/unit/test_optimal_rule_sensitivity.py:2007-2110`.

Every natural-course test passes `natural=np.ones(...)`, so $T=1$. The general bracket
$(\bar\lambda m - T)/(m-T)$, the objective's $(\lambda-1)T$ and the refusal `m <= T` are never
exercised with stratum weights. A mutation that hard-codes $T=1$ passes every test.

**Fix.** Add a stratum law, with $r=h=0$ off the stratum and $t=1\{S=s\}/p_s^2$, checked against
enumeration over deterministic rules, and assert the bracket on it.

## Nits

- **n1.** `_contrast_maximum` skips any face with a zero coefficient (`_rule_bound.py:591`), but
  such a face can hold an isolated maximum. With $c=(0,-1,1)$ and $K=(0.1,0.1,0.8)$ the code
  returns 0.63, and the maximum is 0.64 at $\pi=(0.9,0.1,0)$ (`probe_inner.py`, part 1). This
  happens only when $\lambda$ hits some $\hat r_a/\hat h_a$ exactly, so it is measure zero.
  Off-stratum rows, where every $c$ is 0, come out right. Fix: treat a zero-coefficient arm as
  slack, or solve the face's KKT system with `lstsq`, or state the measure-zero argument in the
  docstring.
- **n2.** The `m <= T` branch at `_rule_bound.py:740` cannot be reached with finite $\hat h$:
  every $\hat h_a\ge$ its $t$, with equality only when the other arms' $\hat h$ is infinite.
  Both refusal tests hit the `isfinite` branch. The `F(0) <= floor` exit of `_bisect` (`:650`)
  likewise returns $\lambda^\star=0$ while `gain_d` is read from the regime at 0. Drop the branches
  or say they are guards.
- **n3.** The `UniformGains.regime` docstring (`_rule_bound.py:521-523`) says "interior where
  every coefficient is negative". That is false for a contrast, whose maximizer can sit on a face.
- **n4.** The comment at `test_plotting_confounding.py:1102` says "the worst regime of W2", but the
  record drops `W1`, so it is the regime of the remaining `W2`. Reword it as "of the remaining
  covariate W2".
- **n5.** In `learned-rules.md`, "keeps each row's rule fixed" understates the claim: the refit
  holds every fold's rule at every row. The tutorial's "would measure another rule's value" is
  loose for "the rules averaged over the dropped covariate", which is a stochastic rule.
  Acceptable for that reader; consider "a different, averaged rule".

## Docs against code

The technical reference, scope table, roadmap and the summary note match the code, with three
exceptions:

1. M2's sieve refusal is not documented.
2. The ignored `nu2_estimator` (m4) is not stated.
3. "a cross-fitted regression … on the folds of the fit's first split" is literal only for a
   cross-fitted fit. I did not verify what `cross_fit_predictions` does with the in-sample fit's
   single fold.

The docs-waivers in the draft body hold. `docs/user-guide/sensitivity.md`, `assessment.md`,
`estimands.md` and `policies.md` say nothing about a learned-rule benchmark. No page or source
file still names a removed constant.

## Remediation (implementer)

On `claude/x11-n2-benchmarks` after merging `claude/x11-n2-limits` at 981fe5d, keeping PR 3's
notebook and semantic check.

| finding | change | evidence |
| --- | --- | --- |
| M1 | `TestTheUniformBenchmarkOnAFit` rebuilds the inputs by hand from the stored nuisances: the long moment regressed with a fresh `LinearRegression` on the short design and the first split's folds, the stratum rows and share, the stored `Static(0)` density and the natural-course flag. It checks the record against `uniform_gains` on them at a relative 1e-12, on the value, the `Static(0)` contrast, the natural course and a stratum value. Each piece has a control (unregressed, comparator dropped, flag dropped, share omitted). The population witness at large n was not added | the review's two source mutations: 8 and 2 tests fail. Natural flag dropped and share omitted in the source: 2 fail each |
| M2 | no refusal: `_short_optimal_estimator` gives the short EP rule `sieve=None`, the default sieve of the remaining modifiers. The rule enters only `psi_short` and, through targeting, $\sigma^2_s$, never the treatment gain. The note and validation-methods say so. New sweep kind `optimal_rule+ep_sieve` answers `benchmark` | `test_a_declared_sieve_benchmarks_with_the_default_sieve` checks the row, the short modifiers, domains, levels and sieve, the untouched fit estimator and the call. `probe_sieve_row.py` now runs |
| m1 | every target refuses a non-finite $\hat h^s$ with `ZERO_SHORT_PROBABILITY_REFUSAL`, which replaces `NATURAL_COURSE_BENCHMARK_REFUSAL` with a sentence for every target | the zero-probability test, parametrized over the natural course, the value and `Static(0)` at $m = 1$ and $m > 1$ |
| m2 | one sentence in the note and validation-methods, and a plain one in the user guide, tied to a new test | `test_an_unrelated_covariate_reads_a_positive_uniform_gain`: independent W3 reads 0.060 against W2's 0.052 at n = 400 |
| m3 | refuse: on a learned-rule fit a stratum value refuses a covariate of its strata (`invalid_declaration`). `benchmark_refusal` takes `estimand`, and the row predicate passes the request's estimand, so the row and the call agree. Keeping the strata covariate on $W_{-j}$ already conditions on $S$ for other drops | `test_a_strata_covariate_refuses_on_a_stratum_value` (row, call, and the marginal and W1 controls) |
| m4 | `nu2_estimator` does not reach the uniform benchmark: `"doubly_robust"` is read as `"plugin"` for its elements, and a non-uniform estimand on an optimal fit still reads the requested estimator. Documented in validation-methods | `test_nu2_estimator_does_not_reach_the_uniform_benchmark`, with the bound's own refusal as a control |
| m5 | `_stratum_law()`, T = 2: enumeration, the bracket and the general objective | `test_a_stratum_law_reads_its_own_term`; T read as 1 misses by more than 0.01 |
| n1 | a face with a zero coefficient puts the other arms at K and the slack on the zero arm, with value $\sum_{a\notin S} c_aK_a^2$ | `test_a_zero_coefficient_face_holds_its_maximum` (0.64 at (0.9, 0.1, 0)). A 2,000-case grid search with zero coefficients agrees to 4e-16 |
| n2 | both branches kept, with comments that they are guards | — |
| n3 | the `UniformGains.regime` docstring names the value, contrast and natural-course shapes | — |
| n4 | comment reworded: "the remaining covariate W2" | — |
| n5 | the user guide says "every fold's rule fixed at every row"; the tutorial says "the value of a different, averaged rule" | fast and slow treatment-rules checks pass |
| docs 3 | validation-methods: the regression is cross-fitted on the first split's folds, and in sample it is fitted on every row (one fold) | checked: in sample, `cross_fit_predictions` equals a full-sample fit |
