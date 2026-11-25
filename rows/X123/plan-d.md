# X123 part (d): a typed learned-rule contrast (plan, rev 1)

Findings: TR-14, TR-5, TR-1 (`rows/X121/reviews/ex-treatment-rules.md:40, :52, :61`). Code read at
cleverly-tmle `d30703e` (0.2.8). Every file:line below is at that commit.

## 0. Sources read

- cleverly-tmle `CLAUDE.md`; plans `guide/science.md`, `guide/studies.md` ("Sizing", "Design
  rules"); `rows/X123/scope.md`, `progress.md`; the three findings above.
- `src/cleverly/study.py`: `RegimeMean` 2507, `RegimeContrast` 2531, `LearnedRuleValue` 2581,
  `OptimalRuleValue` 2653, `LEARNED_RULE_ESTIMANDS` 2826, `PointEstimand` 3054, `_STRING_ESTIMANDS`
  3081, identification text of the learned-rule axis 3394-3420, `_declared_interventions` 4134,
  `_point_functional` 4308 (the rule rides in `interventions` at 4323-4326), `_identify_point`
  learned-rule checks 4921-4926 and 5028-5051, `refuse_mixed_interventions` call 4956,
  `_point_engine` 6890-6911 (`(kwargs["learned_rule"],) = functional.interventions` at 6900-6901),
  `_point_parameter_keys` 6958-7040 (the key/estimate equality guard at the end).
- `src/cleverly/interventions/base.py`: `Static` 212, `Rule` 267, `Stochastic` 351,
  `refuse_mixed_interventions` 517-575 (the `LearnedRule` branch at 545-560).
- `src/cleverly/interventions/learned.py`: `refuse_learned_rule_composition` 2812 (its table),
  `CONTRAST_TARGETS` 1997-2001, the contrast and optimal-configuration refusals 2260-2360.
- `src/cleverly/targets/builtin.py`: `_ey_known_regime` 758, `_ate_learned_rule` 778,
  `_learned_column_contrasts` 800, the `ey_known_regime` / `ate_learned_rule` / `ate_optimal_rule`
  targets 1166-1206.
- `src/cleverly/_support.py`: `_point_families` 705-722 (a known `Stochastic` regime is family
  `P6`, not `P5`, on the regime axis), qualifier `known_regimes` 890-894.
- `src/cleverly/_support_rows.py`: T19/T20 657-663 (dynamic rule and known stochastic regime are
  separate rows on the regime axis), T44 commentary 784-786, T44 rows 1191-1270, T57.known_regimes
  1490-1500.
- `docs/technical-reference/point-treatment-tmle.md` "Contrasts with known regimes" 2107-2183, the
  optimal-value table 2298, the learned-rule refusal table 2514;
  `docs/technical-reference/method-evidence/learned-rule-contrast.md` (whole page);
  `tests/canonical/learned_rule_contrast/README.md` (cost: ~0.38 core-s per property draw) and
  `run.log` (1,206 wall-s on 4 cores).
- `docs/examples/treatment-rules.ipynb`: its "random offer" is
  `Stochastic(random_chances, density_kind="known")` with `g*(1 | W) = 0.5·1{need > 0}`, a
  covariate-dependent known density, not a constant probability.
- Probes run with the venv (scratch only):
  - `CausalStudy(...).identify(RegimeContrast((Static(0), LearnedRule())))` raises the
    `CapabilityError` of base.py:548 (`api_redirection`). `RegimeMean` raises the same error.
  - `TMLE(learned_rule=LearnedRule(), interventions=[Stochastic(coin), Static(0), Static(1)],
    cross_fit=True, cv_evaluation=True)` reports `ey_known_regime[coin]` and
    `ate_learned_rule[learned rule vs coin]`, and the support column reads **supported** for every
    row. The T44 key does not tell a known stochastic regime from a static one, and the T44 limits
    name only "known dynamic Rule regimes and more than two known regimes"
    (_support_rows.py:1210-1213). That is a labelling defect, fixed here (section 1).
  - `TMLE(..., interventions=[Static(0)], estimands=["ate_learned_rule"])` reports
    `ey_learned_rule` and the contrast. With `reference="learned rule"` it reports
    `ate_learned_rule[always 0 vs learned rule]`.
  - `estimands=["ey_optimal_rule", "ate_optimal_rule"]` beside `Static(0)` with an estimated g
    reads experimental, as documented.

Unread and not cited: van der Laan and Luedtke (2015) and Nordland and Holst (2026) first-hand. The
theory below leans only on the statements that point-treatment-tmle.md:2126-2141 already records
from them, plus standard stacking.

## 1. Scope

### What ships

1. **`LearnedRuleContrast`**, a typed point estimand in `cleverly.study` (exported from
   `cleverly`):

   ```python
   LearnedRuleContrast(against, rule=LearnedRule(), intermediate=None)
   ```

   `against` is a non-empty sequence of comparators: treatment levels (read as `Static`),
   `Static`, `Rule(..., rule_kind="known")`, `Stochastic(..., density_kind="known")`, and
   `NaturalCourse()` (item 3). Target `ate_learned_rule`, axis `learned_rule`. Each contrast is
   the learned-rule value minus the comparator's value,
   `ate_learned_rule[<rule> vs <comparator>]`. The fit also reports `ey_learned_rule[<rule>]` and
   each comparator's value on the same folds (`ey_known_regime[...]`, or `ey_natural_course` for
   item 3), because the engine always reports the learned value and every contrast reads it. One
   table then shows "rule, random offer, gain", which is TR-5's request.

2. **`OptimalRuleContrast(against, rule=LearnedRule(), intermediate=None)`**: the same
   declaration for the value of the optimal rule, target `ate_optimal_rule`
   (`Ψ_{d0} − Ψ_K`). The engine already fits it (targets/builtin.py:1194) and row
   `T57.known_regimes` covers it with known g under the fold-evaluated report. It shares every
   code path with item 1, so it ships beside it.

3. **`NaturalCourse()`**, a comparator in `cleverly.interventions`, default name
   `"natural course"`. It is accepted only beside a learned rule (in `against=` here, and in
   `TMLE(learned_rule=..., interventions=[...])`). Its column is the observed-course mean `E[Y]`,
   and its contrast is "gain over current practice" (TR-1). This is the learned-rule analogue of
   `PopulationAttributableRisk`, which already ships `E[Y] − E[Y^a]` for a static arm. On the
   merits, the interval follows from stacking two asymptotically linear estimators (section 2). It
   needs no new theory, so it ships and is not refused. It reads experimental until its study
   rows register.

4. **Engine and label fixes.**
   - `_point_functional` carries `(rule, *against)`. `_point_engine` passes the first item as
     `learned_rule=` and the rest as `interventions=`, with `estimands=None` for
     `LearnedRuleContrast` and `("ey_optimal_rule", "ate_optimal_rule")` for
     `OptimalRuleContrast`.
   - `_point_parameter_keys` keys the value, each comparator value and each contrast, so that the
     key/estimate guard holds.
   - The support key adds the qualifier `known_stochastic_regimes` when any known regime beside a
     learned rule is a `Stochastic`, and `natural_course` for `NaturalCourse`. That matches the
     regime axis's own P5/P6 split (_support.py:717-721). Neither T44 nor T57 declares either
     qualifier, so those fits read experimental until the new study's rows register.

### Support after the change (typed route = engine route, same key)

| comparator beside the rule | fold-evaluated or stacked, rows, pooled targeting, plug-in, `repeats=1` | other compositions |
| --- | --- | --- |
| a treatment level or `Static(a)` | supported, `T44.fold_evaluated` / `T44.stacked` (measured cells) | experimental, as today (point-treatment-tmle.md:2180) |
| `Rule(..., rule_kind="known")` | supported under T44 by its documented limit: witness W-c2, bit for bit against the regime fit of `Rule(1{W1>0})` | experimental |
| `Stochastic(..., density_kind="known")` | experimental now (qualifier `known_stochastic_regimes`); supported once rows `T58.stochastic.<report>` register | experimental |
| `NaturalCourse()` | experimental now (qualifier `natural_course`); supported once rows `T58.natural_course.<report>` register | experimental |
| `OptimalRuleContrast` against `Static` | supported with known g under the fold-evaluated report (`T57.known_regimes`); otherwise experimental | experimental |
| `OptimalRuleContrast` against `Stochastic` or `NaturalCourse` | experimental (qualifiers above; no T57 cell) | experimental |

T58 is the next free T id at `d30703e`. Check it against the other open plans before the
declaration commit.

### Refused, with exact text

All raise before any learner. Codes are `RefusalReason` values (`src/cleverly/_refusal.py:49-53`).

- **R-d1. A `LearnedRule` inside `RegimeMean`/`RegimeContrast`.** This stays a refusal,
  `CapabilityError`, `api_redirection`, with a new alternative (base.py:553-558):
  > {holder} accepts treatment levels and regimes, and item {k}, {item!r}, is a learned rule. A
  > learned rule has no fixed density, so it is not a regime, a shift or a tilt.
  >
  > alternative: LearnedRuleContrast(against=(...)) compares a learned rule with known regimes or
  > the natural course in a CausalStudy, and LearnedRuleValue() gives its value alone.
  > TMLE(learned_rule=..., interventions=[...]) takes both on the estimator, with
  > {LEARNED_RULE_CONFIGURATION}. The learned-rule refusal table in
  > docs/technical-reference/point-treatment-tmle.md lists the rest.

  `RegimeContrast` keeps "each regimen minus one reference regimen". With a learned rule in the
  set, that would include contrasts between two known regimes, which the learned-rule fit refuses
  (point-treatment-tmle.md:2144-2146). A separate estimand is the honest spelling.
- **R-d2. An empty `against`.** `DataError` at construction:
  > LearnedRuleContrast(against=...) needs at least one comparator: a treatment level, a known
  > regime or NaturalCourse(). For the value of the learned rule alone, request LearnedRuleValue().
- **R-d3. `against` is a mapping, an iterator or a scalar.** The existing `DataError` of
  study.py:4936-4955, with holder `LearnedRuleContrast.against`. `_declared_interventions` returns
  `("against", "regime")` for both new estimands.
- **R-d4. A `Shift`, `Scale`, `Piecewise`, `ModifiedPolicy`, `RiskRatioTilt` or `Incremental` in
  `against`.** The existing `refuse_mixed_interventions(kind="regime")` text (base.py:562-575). A
  learned rule beside another axis is X11 (c2), and `refuse_learned_rule_composition` row 2 keeps
  the engine refusal.
- **R-d5. A `LearnedRule` in `against`** (two learned rules). `CapabilityError`,
  `implementation_gap`, roadmap X11:
  > LearnedRuleContrast.against holds a second learned rule, item {k}. A learned-rule fit holds
  > one learned column on its folds, so it cannot report a contrast of two learned rules.
  >
  > alternative: Fit LearnedRuleValue(rule=...) for each rule. Their intervals do not hold jointly.

  The theory is standard (two CV-TMLEs on shared folds, stacked). This is an implementation gap,
  so the plan adds part (c3) to X11's table in `docs/roadmap.md`.
- **R-d6. A comparator that carries the rule's name, or two comparators with one name.** The
  engine refusal (point-treatment-tmle.md:2146) and `RegimeSet` duplicate-name check, unchanged,
  reached by `identify`.
- **R-d7. `NaturalCourse()` with `intermediate=z`.** `CapabilityError`, `different_estimand`:
  > LearnedRuleContrast(intermediate={z:g}) holds {Z} at {z:g} in the learned rule's value, and
  > NaturalCourse() reads the observed course, in which {Z} is not held. Their difference mixes a
  > controlled value with an uncontrolled one, which is not a contrast of two interventions.
  >
  > alternative: Compare with a known regime at the held level, such as Static(0), or drop
  > intermediate= to compare with the natural course.
- **R-d8. `NaturalCourse()` anywhere but beside a learned rule.** This covers `RegimeMean`,
  `RegimeContrast`, and `TMLE(interventions=[NaturalCourse()])` without `learned_rule=`.
  `CapabilityError`, `api_redirection`:
  > NaturalCourse() is the observed course, not a regime: it assigns no distribution over the arms
  > from the covariates, so a regime fit has no column for it.
  >
  > alternative: NaturalCourseMean() gives its mean, PopulationAttributableRisk(reference=a) its
  > difference from a static arm, and LearnedRuleContrast(against=(NaturalCourse(),)) its
  > difference from a learned rule.

  Open question 2 asks whether to extend the natural-course column to known-regime fits.
- **Inherited and unchanged:** every row of the learned-rule refusal table
  (learned.py:2826-2849): CTMLE/DRTMLE, continuous treatment, a rule learner on more than two
  arms, missing outcomes, `strata=` or `repeats` with `id=`, bootstrap. The method refusals keyed
  on the axis (study.py:5975-5985, 6296-6297) and the longitudinal refusal (study.py:5084-5097)
  also stay. The longitudinal one names the new estimands too.

### Out of scope

- A contrast between two known regimes in the same fit (use `RegimeContrast`).
- A contrast between a known regime and the natural course without a learned rule (open
  question 2).
- The simultaneous band over known values and contrasts, X11 (c2), unchanged.
- The treatment-rules notebook rewrite that uses the new estimand (TR-1, TR-5). That is X121's docs
  work once this part merges; this part changes `estimands.md` only where the refusal fact moves.
- `reference=` on the new estimands. Contrasts are always rule minus comparator. The engine's
  sign-flip keeps its witness, but the typed route does not expose it (open question 3).

## 2. Theory

**Estimands.** Under the fold-evaluated (`ω_v = 1/V`) or stacked (`ω_v = n_v/n`) report:

- learned value `ψ̃_{0n} = Σ_v ω_v Ψ_{d_v}(P_0)`, data-adaptive (point-treatment-tmle.md;
  study.py:2584-2591);
- known regime `Ψ_K(P_0) = E_0 Σ_a g*(a | W) Q̄_0(a, W)`. `Static(a)` and a known `Rule` are
  one-hot densities, and `Stochastic` is any fixed density of `W`;
- natural course `μ_0 = E_0[Y]`;
- contrasts `ψ̃_{0n} − Ψ_K(P_0)` and `ψ̃_{0n} − μ_0`; for `OptimalRuleContrast`, `Ψ_{d0} −
  Ψ_K(P_0)` and `Ψ_{d0} − μ_0`.

**Identification.** The known-regime values use the existing regime identification: no unmeasured
confounding given `W`, and positivity wherever `g*(a | W) > 0` (`_REGIME_ID`). The learned value
uses the existing learned-rule conditions (C1-C6 as recorded). `μ_0` is a feature of the observed
law and needs no causal assumption. The contrast "gain over current practice" equals
`E[Y^{d}] − E[Y^{g_0}]` under consistency, with `g_0` the observed mechanism. Its causal reading
needs the learned value's assumptions only. The identification text (study.py:3394-3420) adds one
sentence per comparator kind.

**Influence curves** (each on the fit's folds, `v(i)` the validation fold of row `i`):

- learned column `D_{L,i}`: shipped.
- known regime `D_{K,i} = g*(A_i | W_i)/g_{n,v(i)}(A_i | W_i)·(Y_i − Q̄*_{K}(A_i, W_i)) + Σ_a
  g*(a | W_i) Q̄*_{K}(a, W_i) − ψ_{K,v(i)}`: the shipped regime column (one ε per column,
  point-treatment-tmle.md:2121).
- natural course `D_{N,i} = Y_i − Ȳ_{v(i)}` under the fold-evaluated report (point `Σ_v (1/V)
  Ȳ_v`, which equals `Ȳ` at equal folds), and `Y_i − Ȳ` stacked or in sample. Under weights both
  the means and the curves are weighted. Under strata each stratum has its own mean, with the
  stratum share the learned column uses.
- contrast `D_L − D_K` or `D_L − D_N` on the same rows, with the report's variance rule
  (point-treatment-tmle.md:2122).

**Joint normality and remainder.** Each column is asymptotically linear with a fixed curve:

- the learned value by the recorded Theorem 6 / Corollary 3 step;
- a known regime by the regime TMLE, whose remainder is `P_0[(g_n − g_0)/g_n · g*/g_0 · (Q̄_n −
  Q̄_0)]` summed over arms, a product of two errors;
- `Ȳ` by the CLT, with no remainder.

The stack is jointly normal with covariance `P_0[φφ^T]`. A contrast is a fixed linear map of the
stack, which is linearity, so its curve is the difference. These are the "standard steps" of
`guide/science.md`. The new pieces (a stochastic column, a no-nuisance column) add no step that
T44's argument lacks. `Ψ_coin = pΨ_1 + (1 − p)Ψ_0` exactly for a constant `p`, so the constant
random offer's contrast equals `p·c_1 + (1 − p)·c_0` at the truth. The study uses this as a
cross-check on the truth computation, not as evidence.

Inherited limits, unchanged and restated in the docs:

- At an exceptional law the learned value can under-cover (study.py:2589-2591).
- With a misspecified Q̄ and an ML g in a correct model, the reported variance is conservative by
  the package's own projection step (point-treatment-tmle.md:2131-2141). The natural-course
  column has no g, so it adds no projection term, and the contrast's projection is
  `Π(D_L − D_N | T_g) = Π(D_L | T_g)`.
- A flexible or misspecified g has neither result.

**Linear-remainder verdict.** No column fits a reduced regression on an estimated index. The fold
rule `d_v` is learned on training rows and evaluated on validation rows. That defines the
data-adaptive target, and no regression is conditioned on it. The regime remainders are products
of the g and Q̄ errors, and the natural-course column has none. The remainder is therefore not
linear in one nuisance's error, the fit is outside the linear-remainder family, and no
withholding status is needed.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/interventions/base.py` | `NaturalCourse` dataclass (frozen; `name: str = "natural course"`), with a `density` that raises R-d8 so no regime path can evaluate it. `refuse_mixed_interventions` (517): the R-d1 alternative text, and an R-d8 branch for `NaturalCourse` in a regime set without a learned rule. `as_interventions` (the `interventions=` reader) refuses `NaturalCourse` unless the caller passes `learned=True` |
| `src/cleverly/interventions/__init__.py` | export `NaturalCourse` |
| `src/cleverly/interventions/learned.py` | `_LearnedRuleRegimes` (1619): the natural-course column at its code, with no density and no fluctuation. `refuse_learned_rule_composition`: R-d7 as a row in the table after row 6. `CONTRAST_TARGETS` (1997) adds `ey_natural_course`. `learned_rule_estimands` resolves it |
| `src/cleverly/estimators/tmle.py` | the regime fluctuation skips the natural-course code (its `ε` is fixed at 0; no score to solve). The known-regime record (3616) lists it by name. The fold-evaluated and stacked mean of that code follows section 2 |
| `src/cleverly/targets/builtin.py` | target `ey_natural_course` (axis `learned_rule`, `bounded="mean"`, `in_default_set=True`, identification "observed law alone"). `_ey_known_regime` (758) skips the natural-course code. `_learned_column_contrasts` (800) already differences every non-learned code, so the natural-course contrast needs no change |
| `src/cleverly/study.py` | `LearnedRuleContrast` and `OptimalRuleContrast` dataclasses after `OptimalRuleValue` (2653), with `__post_init__` running R-d2, R-d5 and the level check `_check_learned_rule_level`. Add them to `LEARNED_RULE_ESTIMANDS` (2826; its type widens), `PointEstimand` (3054), `__all__` (182), and `_STRING_ESTIMANDS` (`"ate_learned_rule": "LearnedRuleContrast(against=...)"`, `"ate_optimal_rule": "OptimalRuleContrast(against=...)"`). `_declared_interventions` (4134): `("against", "regime")`, then `refuse_mixed_interventions` with `learned=True` so `NaturalCourse` passes. `_point_target` maps the classes to `ate_learned_rule` / `ate_optimal_rule`. `_point_functional` (4323): `interventions = (actual.rule, *as_interventions(actual.against, learned=True))`. `_identify_point` (4921): `refuse_learned_rule_composition(..., optimal=isinstance(actual, (OptimalRuleValue, OptimalRuleContrast)))` and R-d7. `_point_engine` (6900): `rule, *known = functional.interventions; kwargs["learned_rule"] = rule; if known: kwargs["interventions"] = tuple(known)`, with the estimands above. `_point_parameter_keys` (6958): for the learned-rule axis with known codes, key `ey_learned_rule[<rule>]` (or `ey_optimal_rule`), each `ey_known_regime[...]`, `ey_natural_course`, and each `ate_*[<rule> vs <name>]`, plus stratum aliases. Identification text (3400): comparator sentences |
| `src/cleverly/__init__.py` | export both estimands (104, 170) |
| `src/cleverly/_support.py` | `point_key` (890-894): the `known_stochastic_regimes` qualifier when any `type(item).__name__ == "Stochastic"` beside a learned rule, and `natural_course` for `NaturalCourse`. The docstring at 343 lists both |
| `src/cleverly/_support_rows.py` | T44 commentary (784) and limits (1210-1213): name the excluded kinds. After the study passes, the rows `T58.stochastic.<report>` and `T58.natural_course.<report>` with the measured limits |
| `src/cleverly/sensitivity/omitted_variable.py` | the bound of `ey_natural_course` answers none, as for a complete-outcome natural-course mean (115, 786). The contrast bound keeps its X11 (n2) refusal |
| `src/cleverly/_summary/vocabulary.py` | the plain words for the two qualifiers (beside 484) |

## 4. Tests

New `tests/unit/test_study_learned_rule_contrast.py`. Extend `tests/unit/test_learned_rule_contrast.py`,
`tests/unit/test_atmle_refusals.py`-style spy checks, and the refusal-table tests.

| id | witness | what fails it |
| --- | --- | --- |
| W-d1 | typed route equals engine route, bit for bit: same data, folds and seeds, `LearnedRuleContrast((Static(0), offer))` against `TMLE(learned_rule=..., interventions=[Static(0), offer])`: every `psi`, `se`, influence curve and name | a mis-ordered comparator, a dropped column, or `estimands=` not passed |
| W-d2 | parameter keys cover every estimate: the guard at study.py:7036-7040 passes with 1, 2 and 3 comparators, with `strata=`, and for `OptimalRuleContrast` | a missing key (the guard raises) |
| W-d3 | a one-hot `Stochastic` density `1{W1 > 0}` gives the same column, bit for bit, as `Rule(1{W1>0}, rule_kind="known")` at a nonzero `ε` | the density path diverging from the rule path |
| W-d4 | a covariate-dependent `Stochastic` (`0.5·1{W1>0}`) at unequal folds with a misspecified Q̄: the contrast's point, curve and variance equal `D_L − D_K` rebuilt longhand under each report. The column's score is solved, and fluctuating only the learned column leaves the known score above 0.01 (nonzero witness: the `g*/g` ratio is neither 0 nor 1 on half the rows) | a fluctuation that skips the stochastic column; `g*` rounded to one-hot (mutation control: point moves by more than 1e-3) |
| W-d5 | natural course: the point equals `Σ_v (1/V) Ȳ_v` exactly under the fold-evaluated report with unequal folds, and differs from `Ȳ` there (nonzero witness that fold weighting applies). The curve equals `Y_i − Ȳ_{v(i)}`. Stacked, it equals `Ȳ` and `Y − Ȳ`. Under weights both are weighted. With a stratum, the stratum means | a stacked mean on the fold-evaluated report; an unweighted mean under weights |
| W-d6 | the contrast keeps the covariance: on the support law `|cov(D_L, D_N)| > 0.1·sd(D_L)·sd(D_N)`. The reported SE equals the report's rule on `D_L − D_N` exactly. Misaligning `D_N` by one row moves the SE by more than 25%. The independent-SE mutation (`sqrt(se_L² + se_N²)`) differs by more than 10% | a contrast SE built from the marginal SEs |
| W-d7 | sign, against a finite-law truth: a stub Q̄ whose blip has the sign of `W1` makes every fold rule `1{W1 > 0}`. On a law where that rule beats the comparator, every contrast is positive and equals (learned value − comparator value) from the regime fit of `Rule(1{W1>0})` and the comparator on the same folds | a flipped stem (comparator − rule) |
| W-d8 | `OptimalRuleContrast` reports `ey_optimal_rule`, the comparator values and `ate_optimal_rule[...]`, with the learned-rule fit's arithmetic, bit for bit | the optimal family mixed with `ate_learned_rule` |
| W-d9 | support labels: `Static`, a level, or a known `Rule` reads `T44.<report>`. `Stochastic` and `NaturalCourse` read experimental, with qualifiers named in `support_limits`. Mutation control: deleting the qualifier makes a `Stochastic` fit read supported, and this test fails | the qualifier missing again |
| W-d10 | each refusal R-d1 to R-d8: class, `reason`, roadmap, and the alternative text, with a spy engine showing zero learner calls | a refusal after a learner, or a wrong code |
| W-d11 | the docstring examples of both estimands and `NaturalCourse` run in the fast tier with explicit learners | — |

Terms that vanish at the truth:

- The stochastic column's clever covariate is covered by W-d4's nonzero `g*/g` plus its one-hot
  mutation.
- The natural course's fold weighting is covered by W-d5's unequal folds.
- The covariance is covered by W-d6.
- The sign is covered by W-d7.
- The natural course's zero `ε`: a test asserts that its score is not part of the fluctuation's
  stopping rule. A deliberate mutation that fluctuates it moves its point off `Ȳ` and fails W-d5.

## 5. Studies

**Needed: one new registered study, `learned-rule-contrast-comparators` (rows `T58.*`).**

- Static comparators reuse T44 unchanged: the estimator path is the same, and the typed route is
  W-d1 bit for bit.
- A known `Rule` keeps T44's documented limit.
- The new inference claims are a stochastic known-regime column and a natural-course column beside
  the learned rule, under each report. No registered cell measures either: T20 measures a
  stochastic regime without a learned rule. The regime axis's own rule (P5 vs P6) treats a
  stochastic regime as needing its own row, so these read experimental until the study registers.
- The study is chosen on the merits: the random offer and current practice are the two comparators
  the tutorial's reader asks for (TR-1, TR-5).

| setting | declaration |
| --- | --- |
| laws | RM30 `non_exceptional` (primary, `interval_calibration`) and `misspecified_limit` (`conservative_coverage`), as T44 (learned-rule-contrast.md "What was tested") |
| fit | `TMLE(learned_rule=LearnedRule(), interventions=[Stochastic(coin_0.5), Stochastic(offer: 0.5·1{W1>0}), NaturalCourse()], n_folds=10, targeting_scheme="pooled", g_bounds="auto")`, n = 2,000, `repeats=1`, both reports on one fold seed |
| learners | T44's: interaction logistic outcome model, correct logistic g by ML |
| truth | per replication, T44's fold-rule truth for the learned value. `Ψ_K = E Σ_a g*(a | W) Q̄_0(a, W)` by the same trapezoid rule. `μ_0 = E Q̄_0(A, W)` under `g_0`, integrated the same way. Cross-check: `Ψ_coin = 0.5(Ψ_1 + Ψ_0)` within 1e-10 |
| positives | per report: `ey_known_regime[coin]`, `ey_known_regime[offer]`, `ey_natural_course`, and the three contrasts (6). The learned value is T44's and not re-claimed. At ten equal folds the stacked point equals the fold-evaluated one, so the pilot sizes the 6 fold-evaluated arms, as T44 did |
| primary | 1,200 replications of `non_exceptional`, fold-evaluated, all 7 parameters. Framework defaults on the error: the 99% Student bias interval inside 0.25 SD, the lower end of the Clopper-Pearson coverage interval at or above 0.90, and the SE-ratio interval inside 0.80 to 1.20 |
| `interval_calibration` | SE ratio inside 0.93-1.07 and coverage inside 0.92-0.98 for each positive. R from a 4,000-draw pilot by the arm-pooled predictive rule (the smallest multiple of 400 with family-wise pass probability ≥ 0.95, computed in the design test). Planning value R = 5,600: under perfect calibration each cell passes with probability above 0.99, and the six-cell family above 0.95 |
| `conservative_coverage` | `misspecified_limit`, 3,200 replications, each contrast's bias inside the margin and coverage lower end ≥ 0.92. Control: SE × 0.60 must fall wholly below 0.92 |
| controls | shrunken SE × 0.80 and the one-SD noise control on each calibration positive (each must fall below the band). Correlation-one control: each contrast with SE `|se_L − se_K|` must cover wholly below 0.80. Independent-SE diagnostic: reported, no verdict |
| `targeting_necessity` | the `offer` contrast with RM30's `drop_w1` learner, 1,200 replications. The control is the untargeted contrast: its bias is outside the margin and 0.5 positive-arm SDs from the positive's. The `drop_w1` limit rule is `Static(1)`, which differs from `offer` on every row with `W1 ≤ 0`, so the contrast is not degenerate, unlike T44's Static(1) case. Confirm in the pilot that it is nonzero in at least 95% of draws |
| seeds | two new named streams (`seed`, `resampling_seed`), distinct from T44's 20263091/20263092 |
| policy | `gated`; one row per report per comparator kind (`T58.stochastic.fold_evaluated`, `.stacked`, `T58.natural_course.fold_evaluated`, `.stacked`), each conditional on its own labels' verdicts |
| comparator | none: no maintained package fits a CV-TMLE of a learned rule beside known regimes. Zero-row equivalence artifact |

**Budget.** 1,200 + 5,600 + 3,200 + 1,200 = 11,200 draws. At T44's measured 0.38 core-s per draw
with both reports, plus about 20% for two extra columns, that is about 0.46 core-s, or 5,150
core-s ≈ 1.4 CPU-h. The pilot (4,000 draws) adds 0.5 CPU-h. **Budget 4 CPU-h** with summaries and
bootstraps; 4 cores, about 1 h wall.

**Pass probability.** Primary cells at n = 2,000 pass T44's analogous cells. Calibration at the
declared R exceeds 0.95 family-wise under perfect calibration, computed in
`tests/unit/test_learned_rule_contrast_comparators_design.py` before the declaration commit.

## 6. Plots and assessment

The new estimands return the same `TMLEResult` as a learned-rule fit with known regimes. Each
operation keeps its behaviour on `learned_rule_known` (`tests/unit/_capability_sweep_support.py:2799`:
`_LIVE` and `_PLUGIN_BOUND`). The natural-course column adds the rows below.

| operation | `LearnedRuleContrast` (Static, Stochastic) | natural-course column |
| --- | --- | --- |
| every `cleverly.plotting` figure in the matrix | as `learned_rule_known` (draws or refuses with the same reason) | the same. `overlap` reads g only and ignores the column. Estimate and forest figures draw the row |
| `refute` (placebo, subset, random_common_cause) | runs. The placebo of a contrast runs against 0 (point-treatment-tmle.md:2467) | runs. Under the placebo every rule's value is `E[Y]`, so the contrast runs against 0 |
| `truncation_curve` | runs | runs. The column has no g, so it is constant along the curve |
| `nuisance_models`, `score_equations`, `support` | run. `score_equations` lists the stochastic column's score | run. `score_equations` lists no score for the column and says it has no fluctuation |
| `omitted_confounding`, `robustness_value`, `contour`, `elements` | the bound of each value runs, and the bound of a contrast refuses, X11 (n2), unchanged | the bound of `ey_natural_course` answers none (it reads the observed law), as for `NaturalCourseMean` |
| `benchmark`, `evalue` | not in the kind (as `learned_rule_known`) | same |
| `simulated_confounding` | refuses known regimes beside the rule with the X11 reason, unchanged | same refusal |
| `simultaneous_bands` | refuses, `inference_gap`, X11 (c2), unchanged | same |

Kinds added to `KINDS` (`tests/unit/_capability_sweep_support.py:2581`):

- `"learned_rule_contrast_study"`: the typed `LearnedRuleContrast((Static(0), offer))` fit, rows
  `*_LIVE, *_PLUGIN_BOUND`;
- `"learned_rule_natural_course"`: the engine fit beside `NaturalCourse()`, same rows;
- `"optimal_rule_contrast_study"`: `OptimalRuleContrast((Static(0),))` with known g, rows as
  `optimal_rule+estimated_g`.

`tests/unit/test_plotting_result_matrix.py` adds the first two to `FAMILIES` with `EXPECTED` pins
copied from the learned-rule-with-known-regimes family. A cell that differs gets its own pin and
reason. No owned exemption is needed.

## 7. Docs

- **API docstrings** (numpydoc, `name : type`): `LearnedRuleContrast`, `OptimalRuleContrast`,
  `NaturalCourse`. Each has a short example (the estimands are on the task spine, so `Examples` and
  `See Also` are required; add them to `EXAMPLE_TARGETS`). Each states the target, the reported
  rows, the support table by link, and the exceptional-law caveat. Update `LearnedRuleValue` See
  Also (2609-2614) and `RegimeContrast` See Also.
- **`docs/technical-reference/point-treatment-tmle.md`** "Contrasts with known regimes"
  (2107-2183): the typed spelling; a stochastic known regime as its own qualifier and label; the
  natural-course column (estimand, curve, variance rule, R-d7, R-d8); the support table; the
  witnesses W-d3 to W-d7. Update the composition table (2177-2183), the refusal table (2514), and
  the optimal-value row (2298).
- **`docs/technical-reference/method-evidence/learned-rule-contrast-comparators.md`**: the new
  study page, generated sections, on the T44 page's pattern. The method-evidence index and
  `docs/technical-reference/index.md` rows follow.
- **`docs/technical-reference/scope-and-refusals.md`**: R-d5, R-d7, R-d8 in the learned-rule rows.
- **`docs/user-guide/estimands.md:401-422`** (data-scientist page): replace the "not yet" sentence
  with the typed call and two plain sentences. The gain over a fixed plan or a random offer has an
  interval, and so does the gain over current practice (the observed average outcome), each with
  the label the support page gives. Link the technical reference for the label facts rather than
  copying them.
- **`docs/roadmap.md`**: X11 table gains part (c3), two learned rules in one contrast
  (implementation gap, standard theory). Note under X11 (c) that the typed spelling ships.
- Documentation procedure: `python -m tests.prose`, judge each finding, `--update`, record
  `accepted:` reasons; `nox -s docs`.

## 8. Order of work

1. Label fix first, so that no fit mislabels in between: the `known_stochastic_regimes` qualifier,
   the T44 limits text, and W-d9. It moves no registered study, because no T44 cell uses a
   stochastic regime.
2. `NaturalCourse` column in the engine, target, refusals R-d7 and R-d8, W-d5, W-d6.
3. Typed estimands, functional, engine adapter, parameter keys, R-d1 to R-d6, W-d1, W-d2, W-d7,
   W-d8, W-d10, W-d11. Sweep kinds and plot matrix.
4. Docs (section 7) with the experimental labels.
5. Study: design test, pilot, declaration commit, declared run, rows `T58.*`, then the evidence
   page and the support table flip to supported. This can be a second PR of the part. Steps 1-4
   ship correct experimental labels on their own.
6. X121 then rewrites the treatment-rules notebook's "gains" (TR-1, TR-5) on the typed call.

## 9. Open questions

1. **Ship the natural-course contrast, or refuse it?** The brief expected a refusal. On the
   merits it is a stack of two asymptotically linear estimators (linearity and CLT), the
   learned-axis analogue of the shipped `PopulationAttributableRisk`. Refusing it would rest on
   cost. *Recommendation: ship it, experimental until `T58.natural_course` registers.*
2. **Natural course beside known regimes without a learned rule** (for example random offer vs
   current practice). The theory is the same, and the column code would be shared. *Recommendation:
   refuse in this part (R-d8, redirecting to `PopulationAttributableRisk` for a static arm), and
   add it as an X123 follow-up only if a reader page needs it. It is outside this part's finding.*
3. **Expose `reference=` (comparator minus rule)?** *Recommendation: no.* The sign flip adds a
   declaration and two refusals for no new question. The engine keeps it.
4. **One study or two?** Stochastic and natural-course cells share laws, fits and draws.
   *Recommendation: one study with two row families, each gated on its own labels.*
5. **Values on the contrast fit.** `LearnedRuleContrast` reports the learned value and the
   comparator values beside the contrasts (the engine reports them anyway). `RegimeContrast`
   reports contrasts only. *Recommendation: keep all three, and say so in the docstring. It is the
   one-table answer TR-5 asks for.*
6. **`OptimalRuleContrast` in this part?** It reuses every path and has `T57.known_regimes`.
   *Recommendation: yes. Leaving it out would recreate the same API gap for the fixed parameter.*
