# X123 part (d): a typed learned-rule contrast (plan, rev 5)

Findings: TR-14, TR-5, TR-1 (`rows/X121/reviews/ex-treatment-rules.md:40, :52, :61`). Code read at
cleverly-tmle `d30703e` (0.2.8). Every file:line below is at that commit. Review:
`rows/X123/plan-d-review.md` (rev 1: 1 blocker, 3 majors, 7 minors, 2 nits; "Rev 2 review":
2 majors, 3 minors).

## Rev 5 changes

From the implementation review (`impl-d-review.md`, merge after fixes: M1, m1 to m4, n1 to n4).

| finding | fix |
| --- | --- |
| M1 two rules size the calibration count | One rule, declared before the pilot: the per-arm rule (`mtp_study_tools.per_arm_replicates`), because the sixteen calibration cells are distinct parameters, not exchangeable arms. At ideal ratios it gives R = 6,400 (family 0.957), now `CALIBRATION_REPLICATES`. The design test applies the rule to the pilot's sixteen ratios; a larger R is copied into `CALIBRATION_REPLICATES` before the declared run, and R above `CALIBRATION_REPLICATES_CAP` = 26,400 (or none up to 40,000) stops the run. The plug-in family figure at the raw pilot ratios is printed, not asserted. The planning figures are pinned at `PLANNED_CALIBRATION` = 6,400: family-wise false red at a true ratio of 1 is about 3e-5 at perfect calibration and 0.021 at T44-like coverage. A pilot with one cell at 0.98 raises R above 6,400 and stays under the cap |
| M1 budget | Per draw about 0.5 core-s primary, 0.9 calibration and coverage, 0.3 necessity: about 4,760 + 0.9 R core-s, so 2.9 CPU-h at R = 6,400 and 3.0 at 6,800. A budget must not stop a well-behaved pilot: over 2,000 simulated pilots at a true ratio of 1 with pilot error (SD 0.012 per ratio), the per-arm R has median 12,000 and 95th percentile 26,400 (2% none). The cap is 26,400, and the study budget is **8 CPU-h** (7.9 at the cap), with the 4,000-draw pilot (about 1 CPU-h) outside it. This replaces the 5 CPU-h of rev 2 to 4. The design test pins the cap's budget and checks by a seeded 400-pilot simulation that about 95% of pilots fit |
| m4 brief step 3 | Reordered: raise R first, re-run, then require every design test to pass. The family test no longer gates |
| m1 user guide | `estimands.md` says the best-rule comparison reads supported only with the treatment chances supplied, linking the optimal-value table |
| m2 two items not built | `ScoreCheck.natural_course` and the note `natural_course_no_equation` (the natural course has no equation the correction step solves; only its estimate's equation is checked). `SupportReport.natural_course` and the note `natural_course_no_weights` (no row: no treatment weights). Both are tested in `test_learned_rule_natural_course.py`, and the score note has a summary fixture |
| m3 resumed pilot | The pilot ends the file with a newline before appending, so a cut line loses only its own draw (which is re-run). `--count` prints the valid draws; the brief counts those, not lines |
| n1 refusal texts | Recorded: R-d8b reads "the only comparator declared, on a fit without a learned rule", and R-d8a cites X11 (c4). Both kept |
| n2 | The no-comparator refusal names a known regime or `NaturalCourse()` as the comparator |
| n3 | The composition rows link the new heading "Stochastic regimes and the natural course beside a learned rule" |
| n4 | Recorded: `offer_grid`'s midpoint at W1 = 0 is an O(h) error of about 1e-4 relative in the bounds, which size controls only; noted in its docstring |

Section 5's sizing text below (R = 3,600, the arm-pooled rule) is superseded by this table.

## Rev 4 changes

| finding | fix |
| --- | --- |
| R3-m1 three more `interventions`-only checks | Section 3 adds `learned_rule_configuration_refusal` (learned.py:2112), `_contrast_refusal` (2169-2180) and `_reference_learned` (tmle.py:5980-5984; with no regime it would make the rule the reference and flip the sign). All read "has a comparator". tmle.py:5914 and 5924 are checked and changed where they gate the learned path. W-d7 adds the `(NaturalCourse(),)`-alone fit against the longhand stub-rule value minus `Σ_v (1/V) Ȳ_v` |
| R3-m2 red-cell reading | Both studies.md branches are declared before the run. (i) A defect is found: the row does not register and the label stays experimental. (ii) The 99% SE-ratio interval contains 1, coverage is consistent with 0.95, and diagnosis finds no defect: this is a finite-sample red, and the row goes to `reporting` with an owner in the roadmap's Red-cell owners table. The "near 0.98" trigger is the arm-pooled rule at the pilot's plug-in values (the smallest multiple of 400 with family pass ≥ 0.95), not a fixed number |
| R3-m3 efficiency bounds | the law module computes per-parameter efficiency bounds by quadrature for coin, offer, μ, the three fit-C contrasts and fit N's contrast, as T44's `TAG_BOUNDS`/`curve_variances`. The design test cross-checks μ (`μ0(1 − μ0)` = 0.2493) and one stochastic value by Monte Carlo |
| R3-n1 | the `T58.stochastic` limits say that the misspecified-law cells measure coverage only, and that the shared-g projection term is predicted negligible (the number comes from the design test) |

## Rev 3 changes

| finding | fix |
| --- | --- |
| R2-M1 regime columns coupled by the joint fluctuation | W-d12 is restated as what holds. The natural course never enters the joint fluctuation, so the combined fit's regime and learned columns equal those of `[Static(0), coin, offer]` bit for bit. `T58.combined` and `T58.stochastic` are therefore measured literally. The bit-for-bit harness check is dropped, since it would fail on every draw (probe4/probe5: regime columns move by up to 5.8e-4 when the set changes). `T58.natural_course` is measured by a second fit per draw, `LearnedRuleContrast(against=(NaturalCourse(),))`, the TR-1 call (section 5). Budget 5 CPU-h |
| R2-M2 natural-course-only call drops its contrast and mis-keys | "has a comparator" now means `interventions` or `natural_course` in `learned_rule_estimands` (learned.py:2043, 2051-2057), in the configuration refusal (2014-2016) and in `point_key` (_support.py:890-894). A natural-course-only fit keys `{known_regimes, natural_course}`, which is `T58.natural_course` (section 3). W-d1 and W-d10 add `LearnedRuleContrast(against=(NaturalCourse(),))` alone: it reports the value, `ey_natural_course` and the contrast, and its label names `T58.natural_course` |
| R2-m1 sizing figures | Per-cell false-red figures are replaced with the review's exact binomial/beta values (primary coverage 1.8e-5 at 0.95, 0.0058 at 0.94; conservative 2.1e-5 at 0.949, 0.011 at 0.942). The conservative and primary cells are now sized against T44-like realized coverage: R = 4,000 (0.0017 at 0.942) and R = 1,600 (0.00037 at 0.94). 0.041 is labelled as the perfect-calibration bound, with a second figure at T44-like values. Red-cell reading at an SE ratio near 0.98 added |
| R2-m2 entry-point order | The `NaturalCourse` check comes first in `as_interventions` (before the "any other value → Static" row, base.py:1036-1043), in `refuse_mixed_interventions` (before the bare-value branch, base.py:569-574) and in the longitudinal plan reader (`_resolve_plan`, longitudinal/regimen.py:1189). W-d10 adds `RegimeMean`, `RegimeContrast`, `TMLE(interventions=[NaturalCourse()])` and a longitudinal regimen node, and asserts that no `Static(NaturalCourse())` is built |
| R2-m3 budget | 5 CPU-h (section 5) |
| reader wording | 1.3, section 7 and open question 1 no longer compare the natural course with T44's flexible-g limit. They say it has no conservativeness result under a misspecified outcome model with an ML g, which differs from T44's static and stochastic contrasts (conservative there) |

## Rev 2 changes

| finding | fix |
| --- | --- |
| B1 natural-course projection step wrong | Section 2 now states the conditions correctly. The interval is exact when the outcome regression is consistent or g is known. With a misspecified Q̄ and an ML g there is no conservativeness result: the reported variance misses `Var(P) − 2Cov(D_N, P)`, `P = Π(D_L | T_g)`, which can take either sign (the review's probe gives a reported/true SE ratio of 0.9974 on `misspecified_limit`). The design test computes that ratio (section 5). The T58 limits, the docs and the docstrings carry the sentence, and the coverage cell is labelled as unable to see the term. Merits reconsidered in 1.3 and open question 1: ship, experimental until T58, then supported within the stated conditions |
| M1 row keys vs the fitted configuration | Section 5 "Rows and keys". Every row declares its qualifier set. There are three row families (stochastic, natural course, both). New witness W-d12 shows that a column's point and curve do not depend on which other columns are present, bit for bit, so one combined fit per draw measures all three sets. The harness checks that on a smoke subset (superseded in rev 3: see R2-M1) |
| M2 natural-course column storage | The natural course is never a column of the density array. It is a separate mean on the learned-rule state, built from `Y`, folds, weights and strata (section 3). Every `regimes.values` consumer is listed, with a test that its array is unchanged. The omitted-variable learned-rule path and the regime support report are added to sections 3, 4 and 6 |
| M3 registry gates | `_typing.EstimandName`, the oracle branch in `tests/discrete_law.py`, a Gateaux test and the evidence.md manifest row are added to sections 3, 4 and 7. Reuse of `ey_obs` was considered and rejected, with the reason in 1.1 |
| m1 `OptimalRuleContrast` estimands drop the values | the engine is passed `estimands=("ey_optimal_rule",)`, which reports the value, the comparator values and the contrasts (learned.py:2045-2050) |
| m2 default-report filter | `ey_natural_course` is listed only when a `NaturalCourse` is declared. An explicit request without one refuses (R-d9). W-d10 pins both |
| m3 qualifier by class name | whitelist: `known_stochastic_regimes` unless every known item is `Static` or a known `Rule`. W-d9 adds a user-written two-point density and a `Stochastic` subclass |
| m4 plot matrix and docs lists | plot pins are written fresh, each with a reason (section 6). Docs list adds `docs/api/estimands.md`, `docs/api/interventions.md`, `docs/api/object-index.rst`, the evidence.md test-file rows, `architecture-invariants.md:438-446`, and the `estimands.md:416-421` label sentence |
| m5 sizing | Section 5 sizing is recomputed with no number copied from T44. It gives each gated cell's pass probability and the family-wise false-red chance. The learned value stays in the primary because the rows label it |
| m6 R-d8 code | split: a regime set holding `NaturalCourse()` is now `implementation_gap` with a roadmap pointer (R-d8a). `TMLE(interventions=[NaturalCourse()])` alone stays `api_redirection` (R-d8b) |
| m7 natural-course sign witness; citations | W-d7 adds the longhand stub-rule value minus `Σ_v (1/V) Ȳ_v`. Citations corrected: 2122→2123, 2177-2183→2151-2157, 2467→2568 (placebo), 1210-1213→1207-1209 |
| n1 natural-course mean cell | kept as a variance-arithmetic check, and not counted as contrast evidence (section 5) |
| n2 why a study for `Stochastic` | sentence added in section 5 |

## 0. Sources read

- cleverly-tmle `CLAUDE.md`; plans `guide/science.md`, `guide/studies.md` ("Sizing", "Design
  rules"); `rows/X123/scope.md`; the three findings; the review and its probes
  (`/tmp/claude-0/x123/scratch-d/probe1.py`-`probe3.py`).
- `src/cleverly/study.py`: `RegimeMean` 2507, `RegimeContrast` 2531, `LearnedRuleValue` 2581,
  `OptimalRuleValue` 2653, `LEARNED_RULE_ESTIMANDS` 2826, `PointEstimand` 3054, `_STRING_ESTIMANDS`
  3081, learned-rule identification text 3394-3420, `_declared_interventions` 4134,
  `_point_functional` 4308 (rule in `interventions` 4323-4326), `_identify_point` 4921-4926,
  4936-4956, 5028-5051, `_point_engine` 6898-6911, `_point_parameter_keys` 6958-7043 (guard raises
  at 7039).
- `src/cleverly/interventions/base.py`: user-written `Intervention` with `density_kind` 40-45 and
  711-723, `Static` 212, `Rule` 267, `Stochastic` 351, `refuse_mixed_interventions` 517-575,
  `as_interventions` 1030.
- `src/cleverly/interventions/learned.py`: `_LearnedRuleRegimes` 1619 (its `values` is the
  `(n, K, R)` density array, 1625-1628), `CONTRAST_TARGETS` 1997-2001, `learned_rule_estimands`
  2010-2057, refusal table 2812-2849.
- `src/cleverly/targets/builtin.py`: `ey_obs` 1063, `_ey_known_regime` 758,
  `_learned_column_contrasts` 800, targets 1166-1206.
- `src/cleverly/_support.py`: `SupportKey.differing_axes` 411-436 (qualifier sets must be equal),
  `_point_families` 705-722, `point_key` 890-894. `src/cleverly/_support_rows.py`: T19/T20
  656-662, T44 1191-1270 (limits 1207-1209), `T57.known_regimes` 1490-1500.
- `grep -rn "regimes\.values" src/cleverly`: omitted_variable.py:1916, 1995, 2093, 3466;
  `_simulated_confounding_learned.py:87, 95`; missingness.py:944; datasets/treatment_rules.py:285;
  learned.py:1615, 1672, 1820, 1872; targeting.py:527; tmle.py:7634, 8383; iptw.py:1932;
  interventions/support.py.
- `docs/technical-reference/point-treatment-tmle.md`: 2107-2183 (variance rule 2123, projection
  argument 2126-2141 including "both columns share the one fitted g" 2135-2138, composition table
  2151-2157), placebo 2568, refusal table 2514, optimal-value row 2298;
  `method-evidence/learned-rule-contrast.md`; `docs/technical-reference/evidence.md:60-64`;
  `tests/unit/test_registry.py:83-104, 165-180, 569-620`; `tests/discrete_law.py:368-389`.
- `tests/canonical/learned_rule_contrast/README.md:83` and `run.log`: 1,205.8 wall-s × 4 cores
  over 11,200 draws is 0.43 core-s per draw.
- `docs/examples/treatment-rules.ipynb`: the random offer is
  `Stochastic(0.5·1{need > 0}, density_kind="known")`, run through `RegimeMean` (so the label fix
  leaves the notebook unchanged).
- Probes. Mine: the `RegimeContrast`/`RegimeMean` refusals, and a `Stochastic` beside a learned
  rule reading supported. The review's: probe1 (the label defect on both RM30 laws, the
  correlation-one and covariance magnitudes), probe2 (projection gap), probe3 (truths).
- Not read first-hand: van der Laan and Luedtke (2015) and Nordland and Holst (2026). The theory
  uses only what point-treatment-tmle.md:2126-2141 records, plus standard stacking.

## 1. Scope

### 1.1 What ships

1. **`LearnedRuleContrast(against, rule=LearnedRule(), intermediate=None)`** in `cleverly.study`,
   exported from `cleverly`. `against` is a non-empty sequence of comparators:
   - treatment levels (read as `Static`), `Static`;
   - `Rule(..., rule_kind="known")`, `Stochastic(..., density_kind="known")`, and a user-written
     known `Intervention`;
   - `NaturalCourse()`.

   Target `ate_learned_rule`, axis `learned_rule`, contrast rule minus comparator. The fit
   reports `ey_learned_rule[<rule>]`, each comparator's value and each contrast.
2. **`OptimalRuleContrast(against, rule=LearnedRule(), intermediate=None)`**, target
   `ate_optimal_rule` (`Ψ_{d0} − comparator`). The engine is passed `estimands=("ey_optimal_rule",)`,
   which reports the value, the comparator values and the contrasts (m1).
3. **`NaturalCourse(name="natural course")`** in `cleverly.interventions`. It is accepted only
   beside a learned rule (in `against=`, or in `TMLE(learned_rule=..., interventions=[...])`). Its
   value is reported as `ey_natural_course` and its contrast as `ate_learned_rule[<rule> vs
   natural course]`.

   The name follows the registry's one-axis-per-target design. The reported row is not called
   `ey_obs` because `ey_obs` is an arm-axis target (builtin.py:1063), and every learned-rule fit
   refuses arm-axis names with a redirection (learned.py:2290-2303). Sharing the name would make a
   target live on two axes. The precedent is `ey_known_regime`, which already sits beside
   `ey_regime` for the same kind of estimand on the learned axis. The docstring and
   evidence.md say that `ey_natural_course` is the estimand of `ey_obs`.
4. **Engine and label fixes.**
   - `_point_functional` carries `(rule, *against)`. `_point_engine` passes `learned_rule=` and
     `interventions=` (without `NaturalCourse`) plus `natural_course=<label>`.
   - `_point_parameter_keys` keys every reported name.
   - Qualifiers (m3, R2-M2): `known_regimes` when the rule has any comparator (a known regime
     or a natural course); `known_stochastic_regimes` unless every known regime beside the rule
     is a `Static` or a known `Rule`; `natural_course` when one is declared.
   - "Has a comparator" (R2-M2) is `interventions` or `natural_course` everywhere the engine
     asks: the estimand resolution, the contrast configuration refusal and the support key.

### 1.2 Support after the change (the typed route has the engine's key)

| comparator beside the rule | fold-evaluated or stacked, rows, pooled targeting, plug-in, `repeats=1` | other compositions |
| --- | --- | --- |
| a level or `Static(a)` | supported, `T44.<report>` | experimental, as today (point-treatment-tmle.md:2151-2157) |
| known `Rule` | supported under T44's limit, witness W-c2 | experimental |
| `Stochastic` or a user-written known density | experimental now; supported when `T58.stochastic.<report>` registers | experimental |
| `NaturalCourse()` | experimental now; supported when `T58.natural_course.<report>` registers, within section 2's conditions | experimental (known g reads `known_mechanism` and matches no row) |
| both of the above | experimental now; supported when `T58.combined.<report>` registers | experimental |
| `OptimalRuleContrast` vs `Static` | supported only with a declared mechanism, fold-evaluated (`T57.known_regimes` keys `known_mechanism`); else experimental | experimental |
| `OptimalRuleContrast` vs `Stochastic` / `NaturalCourse` | experimental | experimental |

T58 is free at `d30703e` and on the heads of the open PRs (review, "Verified plan claims").

### 1.3 Natural course: ship, on the merits (B1)

The interval follows from stacking. It is exact when Q̄ is consistent (`P = 0`) or g is known
(no projection). With a misspecified Q̄ and an ML g, the reported variance can be slightly small
or slightly large: the review's probe gives 0.9974 on `misspecified_limit`. T44 already ships
supported with stated conditions on g (point-treatment-tmle.md:2141), so a named condition
with a measured size is a limit, not missing theory. It is not the same limit, though. For T44's
contrasts, a misspecified Q̄ with an ML g has a conservative result. For the natural course it
has none, and the reported SE can be small. The label limits, the docstrings and the reader pages
say "no conservativeness result", and never compare it with T44's flexible-g case. Decision:
ship, experimental until `T58.natural_course` registers, then supported with the condition in the
label's limits.

### 1.4 Refused, with exact text

All raise before any learner, codes from `_refusal.py:49-53`.

- **R-d1. A `LearnedRule` in `RegimeMean`/`RegimeContrast`.** `api_redirection`, new alternative
  (base.py:553-558):
  > {holder} accepts treatment levels and regimes, and item {k}, {item!r}, is a learned rule. A
  > learned rule has no fixed density, so it is not a regime, a shift or a tilt.
  >
  > alternative: LearnedRuleContrast(against=(...)) compares a learned rule with known regimes or
  > the natural course in a CausalStudy, and LearnedRuleValue() gives its value alone.
  > TMLE(learned_rule=..., interventions=[...]) takes both on the estimator, with
  > {LEARNED_RULE_CONFIGURATION}. The learned-rule refusal table in
  > docs/technical-reference/point-treatment-tmle.md lists the rest.
- **R-d2. Empty `against`.** `DataError`:
  > LearnedRuleContrast(against=...) needs at least one comparator: a treatment level, a known
  > regime or NaturalCourse(). For the value of the learned rule alone, request LearnedRuleValue().
- **R-d3.** A mapping, iterator or scalar `against`: the existing `DataError` (study.py:4936-4955),
  holder `LearnedRuleContrast.against`.
- **R-d4.** A policy or `Incremental` in `against`: the existing `refuse_mixed_interventions` text.
- **R-d5. A second `LearnedRule`.** `implementation_gap`, roadmap X11 (new part (c3)):
  > LearnedRuleContrast.against holds a second learned rule, item {k}. A learned-rule fit holds
  > one learned column on its folds, so it cannot report a contrast of two learned rules.
  >
  > alternative: Fit LearnedRuleValue(rule=...) for each rule. Their intervals do not hold jointly.
- **R-d6.** A comparator named like the rule, or two with one name: the existing engine and
  `RegimeSet` checks. `NaturalCourse` takes part in the name check.
- **R-d7. `NaturalCourse()` with `intermediate=z`.** `different_estimand`:
  > LearnedRuleContrast(intermediate={z:g}) holds {Z} at {z:g} in the learned rule's value, and
  > NaturalCourse() reads the observed course, in which {Z} is not held. Their difference mixes a
  > controlled value with an uncontrolled one, which is not a contrast of two interventions.
  >
  > alternative: Compare with a known regime at the held level, such as Static(0), or drop
  > intermediate= to compare with the natural course.
- **R-d8a. `NaturalCourse()` in a regime set** (`RegimeMean`, `RegimeContrast`,
  `TMLE(interventions=[..., NaturalCourse()])` beside other regimes, no learned rule).
  `implementation_gap`, roadmap X123 follow-up row, named in `docs/roadmap.md` (m6):
  > {holder} holds NaturalCourse(), the observed course, beside known regimes. A regime fit has no
  > natural-course column, so it does not report a known regime's difference from current
  > practice.
  >
  > alternative: PopulationAttributableRisk(reference=a) gives E[Y] − E[Y^a] for a static arm,
  > NaturalCourseMean() gives E[Y], and LearnedRuleContrast(against=(NaturalCourse(),)) compares
  > a learned rule with it.
- **R-d8b. `TMLE(interventions=[NaturalCourse()])` alone.** `api_redirection`:
  > NaturalCourse() is the observed course, not a regime, and it is the only item of
  > interventions=.
  >
  > alternative: NaturalCourseMean() (estimands=['ey_obs'] on the engine) gives E[Y].
- **R-d9. `estimands=["ey_natural_course"]` without a `NaturalCourse`** (m2).
  `invalid_declaration`:
  > estimands= names ey_natural_course, and interventions= declares no NaturalCourse(), so the fit
  > has no natural-course mean to report.
  >
  > alternative: Add NaturalCourse() to interventions= beside the learned rule.
- **Inherited and unchanged:** the learned-rule refusal table rows (learned.py:2826-2849), the
  method refusals (study.py:5975-5985, 6296-6297) and the longitudinal refusal (5084-5097), which
  now names the new estimands too.

### 1.5 Out of scope

- A contrast of two known regimes in one learned fit (use `RegimeContrast`).
- Known regime vs natural course without a learned rule (R-d8a; open question 2).
- The simultaneous band, X11 (c2).
- The notebook rewrite (X121, after this part).
- `reference=` on the new estimands.

## 2. Theory

**Estimands.** Under the report's fold weights (`1/V` fold-evaluated, `n_v/n` stacked):

- learned value `ψ̃_{0n} = Σ_v ω_v Ψ_{d_v}(P_0)`;
- known regime `Ψ_K = E_0 Σ_a g*(a | W) Q̄_0(a, W)`;
- natural course `μ_0 = E_0 Y`;
- contrasts `ψ̃_{0n} − Ψ_K` and `ψ̃_{0n} − μ_0`, and with `Ψ_{d0}` in place of `ψ̃_{0n}` for
  the optimal contrast.

**Identification.** As in rev 1. Regime conditions for `Ψ_K` (positivity where `g* > 0`), the
learned-rule conditions for the value, and none for `μ_0`. "Gain over current practice" reads
`E[Y^{d}] − E[Y^{g_0}]` under consistency.

**Influence curves.**

- `D_L`: shipped.
- `D_K = g*(A | W)/g_n(A | W)·(Y − Q̄*_K(A, W)) + Σ_a g*(a | W) Q̄*_K(a, W) − ψ_K`: the shipped
  regime column, one ε per column.
- `D_N = Y − Ȳ_{v(i)}` under the fold-evaluated report (point `Σ_v (1/V) Ȳ_v`), and `Y − Ȳ`
  stacked or in sample. Weighted under weights, and per stratum with the learned column's
  stratum share.
- A contrast's curve is the difference, with the report's variance rule
  (point-treatment-tmle.md:2123).

**Joint normality.** Each estimator is asymptotically linear: the learned value by the recorded
Corollary 3 step, a regime by the regime TMLE (product remainder), and `Ȳ` by the CLT. A contrast
is a fixed linear map of the stack. `Ψ_coin = pΨ_1 + (1 − p)Ψ_0` for a constant `p` is used only
as a check of the truth computation.

**Variance conditions (B1 corrected).** Write `P = Π(D_L | T_g)`.

- **Q̄ consistent:** `P = 0` (and likewise for every regime column). The reported variance of
  every value and contrast is consistent.
- **g known** (`treatment_probabilities=`): no g is estimated and there is no projection. The
  reported variance is consistent.
- **Q̄ misspecified, g ML in a correct model, two columns sharing g** (the learned rule against a
  `Static`, a `Rule` or a `Stochastic`): the contrast's true curve is `(D_L − D_K) − Π(D_L − D_K |
  T_g)`. The reported variance is conservative by the package's own projection step
  (point-treatment-tmle.md:2135-2138; it extends the paper by analogy, as recorded there).
- **Q̄ misspecified, g ML, against the natural course:** `Ȳ` does not read g, so the true curve is
  `(D_L − P) − D_N`. The reported `Var(D_L − D_N)` exceeds the true variance by
  `Var(P) − 2Cov(D_N, P)`, which can take either sign, so there is no conservativeness result.
  The review's probe (N = 400,000, RM30 limit model) gives reported/true SE 0.9974 on
  `misspecified_limit` and 1.0000 on `non_exceptional`. On those laws the value alone reads 1.0002
  and 1.0000.
- **Flexible or misspecified g:** neither result, as T44 states.

The exceptional-law caveat of the learned value is inherited.

**Linear-remainder verdict.** No column fits a reduced regression on an estimated index. The fold
rule defines the data-adaptive target, regime remainders are products of the g and Q̄ errors, and
`Ȳ` has no remainder. So the remainder is not linear in one nuisance's error, and no withholding
status applies.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/interventions/base.py` | `NaturalCourse` frozen dataclass (`name`). It has **no `density` method**, so no regime path can take it (M2). `refuse_mixed_interventions` (517): the R-d1 alternative, and an R-d8a branch for `NaturalCourse` placed **first**, before the bare-value branch (569-574) (R2-m2). `as_interventions` (1030): a `NaturalCourse` check **first**, before the "any other value → `Static`" row (1036-1043). It raises R-d8a/R-d8b unless called with `learned=True`, which returns `(regimes, natural_course_label)` |
| `src/cleverly/longitudinal/regimen.py` | `_resolve_plan` (1189) and the regimen node readers refuse a `NaturalCourse` node first (R-d8a text with the holder named), so no path builds `Static(NaturalCourse())` |
| `src/cleverly/interventions/__init__.py` | export `NaturalCourse` |
| `src/cleverly/interventions/learned.py` | `_LearnedRuleRegimes` (1619) is **unchanged**: its density array holds the learned column and the known regimes only. New frozen `NaturalCourseMean` record on the learned-rule state (`label`, `psi_by_fold`, `curve`), built by `natural_course_column(data, folds, report, weights, strata)`. `CONTRAST_TARGETS` adds `ey_natural_course`. `learned_rule_estimands`: `known = bool(estimator.interventions) or estimator.natural_course is not None` (today `bool(estimator.interventions)` at 2043), so a natural-course-only fit keeps `ate_learned_rule` (R2-M2). `ey_natural_course` is listed only when a natural course is declared (m2), and R-d9 is raised otherwise. The configuration refusal of a contrast with no comparator (docstring 2014-2016) uses the same test. R-d7 joins the refusal table after row 6 |
| `src/cleverly/estimators/tmle.py` | the estimator takes `natural_course: str \| None` beside `interventions=`. After the pooled fluctuation it builds the record; the fluctuation and the stopping rule never see it. The known-regime record (3616) lists its label |
| `src/cleverly/targets/builtin.py` | target `ey_natural_course` (axis `learned_rule`, `bounded="mean"`, identification "observed law alone"). Its build reads `ctx.natural_course`. `_learned_column_contrasts` (800) appends the learned-minus-natural-course contrast from that record, with the same sign rule |
| `src/cleverly/_typing.py` | `EstimandName` adds `ey_natural_course` (test_registry.py:165-180) |
| `src/cleverly/study.py` | as rev 1: the two dataclasses (R-d2, R-d5, level check), `LEARNED_RULE_ESTIMANDS`, `PointEstimand`, `__all__`, `_STRING_ESTIMANDS`, `_declared_interventions` → `("against", "regime")` with `learned=True`, `_point_target`, `_point_functional`, `_identify_point` (optimal flag for `OptimalRuleContrast`; R-d7). `_point_engine` (6898-6911): `rule, *known = functional.interventions`; split off the natural course; estimands `None` / `("ey_optimal_rule",)`. `_point_parameter_keys` (6958): key the value, each known value, `ey_natural_course`, each contrast, and the stratum aliases. Identification text (3394-3420): one sentence per comparator kind |
| `src/cleverly/__init__.py` | export both estimands |
| `src/cleverly/_support.py` | `point_key` (890-894): `known_regimes` when `interventions` or `natural_course` is set (R2-M2), the whitelist rule (m3), and `natural_course`. Docstring at 343 |
| `src/cleverly/_support_rows.py` | T44 commentary (784) and limits (1207-1209): name the excluded kinds. After the study, the six T58 rows (section 5) with the measured limits and B1's sentence |
| `src/cleverly/sensitivity/omitted_variable.py` | the learned-rule path (1916, 1995, 2093, 3466) reads the density array and never sees the natural course. Add an explicit branch: the bound of `ey_natural_course` answers none (it reads the observed law), and the bound of its contrast refuses with the X11 (n2) reason, as every learned-rule contrast does |
| `src/cleverly/interventions/support.py` | regime support report: unchanged, because the natural course has no density. Its summary names the natural course as "no treatment weights" |
| `src/cleverly/_summary/vocabulary.py` | plain words for both qualifiers |
| `tests/discrete_law.py` | oracle branch for `ey_natural_course`: `Σ_cells p·y` (beside 368-389) |

Other `regimes.values` consumers need no change, and each is pinned by W-d13: targeting.py:527,
tmle.py:7634 and 8383, learned.py:1615, 1672, 1820 and 1872, iptw.py:1932,
`_simulated_confounding_learned.py:87, 95`, missingness.py:944, and treatment_rules.py:285.

## 4. Tests

| id | witness | what fails it |
| --- | --- | --- |
| W-d1 | typed route equals engine route, bit for bit: every `psi`, `se`, curve and name for `(Static(0), offer)`, `(offer, NaturalCourse())`, **`(NaturalCourse(),)` alone** (it reports `ey_learned_rule`, `ey_natural_course` and `ate_learned_rule[<rule> vs natural course]`; R2-M2), and `OptimalRuleContrast((Static(0),))` | mis-ordering, a dropped column, wrong `estimands=` |
| W-d2 | the key/estimate guard (study.py:7039) passes with 1-3 comparators, with strata, and for `OptimalRuleContrast` | a missing key |
| W-d3 | a one-hot `Stochastic` `1{W1>0}` equals `Rule(1{W1>0}, rule_kind="known")` bit for bit at a nonzero ε | density path diverging from rule path |
| W-d4 | `Stochastic(0.5·1{W1>0})` at unequal folds with a misspecified Q̄: point, curve and variance equal `D_L − D_K` longhand under each report. Its score is solved, and fluctuating only the learned column leaves it above 0.01. Mutation: rounding `g*` to one-hot moves the point by more than 1e-3 | a skipped stochastic column |
| W-d5 | natural course: the point equals `Σ_v (1/V) Ȳ_v` at unequal folds (fold-evaluated) and differs from `Ȳ`. The curve is `Y − Ȳ_{v(i)}`. Stacked it equals `Ȳ`. Weighted and stratum forms are checked too | a stacked mean on the fold-evaluated report; an unweighted mean |
| W-d6 | covariance: `corr(D_L, D_N) > 0.1` on the support law (the review measured 0.725 at RM30). The SE equals the report's rule on `D_L − D_N`. Misaligning by one row moves the SE by more than 25%. The independent-SE mutation differs by more than 10% | marginal-SE contrast |
| W-d7 | sign against a finite-law truth: a stub Q̄ makes every fold rule `1{W1>0}`. Each known contrast equals the regime fit of `Rule(1{W1>0})` minus the comparator on the same folds. **The natural-course contrast equals that stub-rule regime value minus `Σ_v (1/V) Ȳ_v`, computed longhand** (m7). Each contrast is positive on a law where the rule wins | flipped stem |
| W-d8 | `OptimalRuleContrast` reports `ey_optimal_rule`, every comparator value and `ate_optimal_rule[...]`, bit for bit with the learned-rule arithmetic (m1) | values dropped, or the optimal and learned families mixed |
| W-d9 | labels: a level, `Static` and a known `Rule` read T44. `Stochastic`, a `Stochastic` subclass and a **user-written known two-point density** read experimental with `known_stochastic_regimes`. `NaturalCourse` reads `natural_course`. Mutation: a class-name test lets the user-written density read supported, and this test fails | qualifier gap |
| W-d10 | each refusal R-d1 to R-d9: class, reason, roadmap and alternative, with a spy showing zero learner calls. A fit with known regimes and no `NaturalCourse` does not list `ey_natural_course` (m2). `LearnedRuleContrast(against=(NaturalCourse(),))` alone is not refused as "a contrast without comparators", and its label reads `T58.natural_course` once that row registers (experimental before). R2-m2: `NaturalCourse()` in `RegimeMean`, `RegimeContrast`, `TMLE(interventions=[NaturalCourse()])` and a longitudinal regimen node each refuses with R-d8a or R-d8b, and a spy on `Static.__init__` shows no `Static` built from it | late or mis-coded refusal; a natural course wrapped as a level |
| W-d11 | docstring examples run in the fast tier | — |
| W-d12 | the natural course stays outside the joint fluctuation (restated, R2-M1): on the same folds and seed, the fit with `[Static(0), coin, offer, NaturalCourse()]` and the fit with `[Static(0), coin, offer]` give the learned column and every regime column the same point, curve and SE bit for bit, under each report, at a nonzero ε. The natural course's point and curve equal the longhand `Ȳ` form whatever regimes are present. No claim is made between regime sets of different membership: the joint ε couples them (review probe4, up to 5.8e-4) | the natural course entering the fluctuation |
| W-d13 | the density array of a fit with `NaturalCourse` equals that of the same fit without it, bit for bit (shape `(n, K, R)` with K excluding the natural course). The regime support report and the omitted-variable learned-rule bound of each regime value are unchanged (M2) | the natural course leaking into the density array |
| W-d14 | Gateaux (M3): `test_influence_gateaux_learned_rule_contrast.py` adds the natural-course column and contrast, fold by fold at each fold's law, with a control that drops `D_N` from the contrast curve and fails | a curve that is not the derivative |
| W-d15 | oracle (M3): `TestOracleCoverage` (test_registry.py:83-104) finds the `ey_natural_course` branch. The evidence.md manifest test (569-620) finds its row | registry gate |

Terms that vanish at the truth:

- the stochastic clever covariate: W-d4;
- the natural course's fold weighting: W-d5;
- the covariance: W-d6;
- the sign: W-d7;
- the natural course's absence from the fluctuation: W-d12 (restated) and W-d13. Fluctuating it would move
  its point off `Ȳ` and fail W-d5.

## 5. Studies

**Needed: `learned-rule-contrast-comparators`, rows `T58.*`.** Static comparators reuse T44, since
the typed route is bit for bit (W-d1). A known `Rule` reduces bit for bit to a measured one-hot
column (W-c2). A non-one-hot `g*/g` changes the column's clever covariate, its variance and its
covariance with the learned column, and no bit-for-bit reduction to a measured one-hot column can
show that. The regime axis's P5/P6 split rests on the same reasoning (n2). The natural-course
column and its covariance with the learned column are also unmeasured.

| setting | declaration |
| --- | --- |
| laws | RM30 `non_exceptional` (primary, calibration) and `misspecified_limit` (coverage) |
| fits | two fits per draw on one fold seed, n = 2,000, both reports, `n_folds=10, targeting_scheme="pooled", g_bounds="auto"`. **Fit C (combined):** `TMLE(learned_rule=LearnedRule(), interventions=[Static(0), Stochastic(coin 0.5), Stochastic(offer 0.5·1{W1>0})], natural_course="natural course")`, the engine form of the typed `(Static(0), coin, offer, NaturalCourse())`. `Static(0)` anchors the fit to T44. **Fit N (natural course alone):** the engine form of `LearnedRuleContrast(against=(NaturalCourse(),))`, the TR-1 call |
| learners | T44's: interaction logistic outcome model, logistic g by ML |
| truth | the review's recomputation (probe3) is the reference. `non_exceptional`: Ψ0 0.51218, coin 0.52190, offer 0.54434, μ0 0.52657. `misspecified_limit`: coin 0.51151, offer 0.53341, μ0 0.51558. Per-replication fold-rule truth for the learned value as T44. Cross-check `Ψ_coin = 0.5(Ψ_1 + Ψ_0)` within 1e-10 |
| predicted SE ratios (B1) | the design test computes reported/true SE for every positive on both laws by the review's projection calculation (N ≥ 400,000), and pins the natural-course contrast on `misspecified_limit` at about 0.997 and the shared-g contrasts at 1 or above. The `conservative_coverage` cell measures coverage only. At 0.997 it cannot tell the term from zero, and the T58 limits say so |
| primary (gated) | R = 1,600 draws, `non_exceptional`, fold-evaluated. Fit C's 8 labelled parameters (learned value, Static(0), coin, offer, μ, and three contrasts) and fit N's 2 more (its learned value and its contrast; its μ is fit C's number), so 10 parameters, because the rows label every estimate (m5). Framework rules: bias, coverage floor, SE band |
| `interval_calibration` (gated) | positives under each report: fit C's coin, offer, μ and three contrasts, plus fit N's contrast, so 14 cells. SE-ratio 99% interval inside 0.93-1.07, and coverage inside 0.92-0.98. The learned value and Static(0) are calibrated in T44 and the learned-rule rows, and are not re-gated. The μ cell checks the variance arithmetic of a mean and is not counted as contrast evidence (n1) |
| `conservative_coverage` (gated) | `misspecified_limit`, R = 4,000. Fit C's 3 contrasts and fit N's contrast, × 2 reports, so 8 cells: bias inside the margin, and the Clopper-Pearson lower end ≥ 0.92. Control: SE × 0.60 must fall wholly below 0.92 |
| controls (gated) | each calibration positive: SE × 0.80 and one-SD noise, each falling below the band. Each contrast, both laws and reports: correlation-one SE `|se_L − se_K|` covering wholly below 0.80. Independent-SE: diagnostic |
| `targeting_necessity` (gated) | offer contrast, `drop_w1` learner, 1,200 draws. Positive bias inside the margin; the untargeted control outside it and 0.5 positive-arm SDs away. The review computed a limit control bias of 0.044, about 3 SEs, and the contrast is not degenerate |
| seeds | two new named streams, distinct from T44's |

**Rows and keys (M1).** Every row's qualifier set is declared:

- `T58.combined.<report>`: `{known_regimes, known_stochastic_regimes, natural_course}`. This is
  fit C's key. Cells: all of fit C's positives and controls.
- `T58.stochastic.<report>`: `{known_regimes, known_stochastic_regimes}`. Cells: fit C's coin,
  offer and their contrasts, with controls. This is measured literally: by the restated W-d12,
  fit C's learned and regime columns are those of `[Static(0), coin, offer]` bit for bit, because
  the natural course never enters the joint fluctuation.
- `T58.natural_course.<report>`: `{known_regimes, natural_course}`. This is fit N's key, and with
  R2-M2 also the key of `(Static(0), NaturalCourse())`. Cells: fit N's contrast and the μ cell,
  with controls. Limits carry B1's condition ("no conservativeness result"). A natural course
  beside a static or rule regime shares the key without being fitted. Its learned column differs
  from fit N's through the joint ε (review probe4: about 0.05 SE on `misspecified_limit`). The
  limits rest that composition on the stacking argument and on that measured coupling size, as
  T44 does for other regime sets.

There is no bit-for-bit harness check across configurations (R2-M1). Each row is conditional on
the verdicts of the cells it lists.

**Sizing (m5), computed in `tests/unit/test_learned_rule_contrast_comparators_design.py`; no
number copied.** SE-ratio cells use a normal approximation anchored to studies.md's stated pass
probabilities (0.95 at R = 2,400, at an SE ratio of 1), and coverage cells use exact binomial and
beta calculations. The design test replaces them with
the pilot's plug-in values (error kurtosis and SE ratio per cell) and the arm-pooled rule.

| gated cells | count | rule | per-cell false red at the planning size: at nominal / at T44-like realized values | how |
| --- | ---: | --- | --- | --- |
| primary bias (R = 1,600) | 10 | 99% Student interval inside ±0.25 SD | about 1e-12 / negligible at T44's realized biases | normal |
| primary coverage (R = 1,600) | 10 | CP lower end ≥ 0.90 | 7.7e-8 at 0.95 / 3.7e-4 at 0.94 | exact binomial and beta (at R = 1,200 these would be 1.8e-5 / 0.0058, the review's figures) |
| primary SE band | 10 | 99% interval inside 0.80-1.20 | below 1e-10 / below 1e-8 at 0.97 | normal |
| calibration SE ratio (R = 3,600) | 14 | 99% interval inside 0.93-1.07 | 0.0029 at ratio 1 / 0.070 at 0.98 | normal, SD scaled by k = 1.069 to match studies.md's 0.95 at R = 2,400 |
| calibration coverage | 14 | inside 0.92-0.98 | below 1e-15 | normal |
| conservative coverage (R = 4,000) | 8 | CP lower end ≥ 0.92 | 3.4e-7 at 0.949 / 0.0017 at 0.942 (T44's lowest realized contrast coverage on this law) | exact binomial and beta (at R = 3,200: 2.1e-5 / 0.011) |
| conservative bias | 8 | inside the margin | negligible at zero bias; design test from pilot SDs | — |
| controls (shrunken, noise, correlation-one, coverage × 0.60) | 14 + 14 + 16 + 8 | must fail | below 1e-6 each (correlation-one SE 0.18-0.36 of the joint SE, review probe1) | design test |
| necessity (R = 1,200, fit C only) | 3 verdicts | positive inside, control outside, separation | below 1e-4 | control bias about 3 SE |

R = 3,600 is the smallest multiple of 400 at which the fourteen calibration cells' family pass
probability at ratio 1 reaches 0.95 (Bonferroni 0.959; 3,200 gives 0.89). R = 4,000 and
R = 1,600 put each conservative and primary cell's false red at or below 0.002 at T44-like
realized coverage, so those cells add little to the family.

**Family-wise chance of at least one false red over every gated cell:**

- **perfect-calibration bound:** about 0.041 (14 × 0.0029, plus under 1e-5 from the rest);
- **at T44-like realized values** (coverage 0.942 conservative, 0.94 primary, SE ratio 1): about
  0.058.

The design test reports the family figure again at the pilot's plug-in SE ratios and coverages.

**Reading a red calibration cell near an SE ratio of 0.98.** At R = 3,600 a cell whose true ratio
is 0.98 fails with probability 0.070. Its 99% interval of half-width about 0.03 then sits partly
below 0.93, which reads as a reported SE about 2% small.

- **Before the declaration.** If the pilot's plug-in ratio for any cell is near 0.98, that cell's
  pass probability (0.93) is above studies.md's 0.90 extension threshold. The family pass
  probability falls to about 0.89 (13 × 0.0029 + 0.070), however. So the arm-pooled rule raises
  R in the design test: R = 4,400 gives 0.971 for that cell and about 0.966 for the family. R is
  fixed before the run.
- **After a declared run.** A red cell at about 0.98 is read as a real finding, not chance, and
  is not re-run on new seeds. The row it gates does not register, and the label for that
  parameter stays experimental. The cell is diagnosed first: a finite-sample variance term, the
  fold-evaluated rule, or, for the natural-course contrast, B1's `Var(P) − 2Cov(D_N, P)` term,
  which is zero on `non_exceptional` (review probe2). A coverage reading is confirmed on at least
  3,000 disjoint draws before it is narrated, per studies.md. The precedent is
  `T57.known_regimes`, which reads 0.977 inside its band and says so in its limits.

**Budget (R2-m3).** Draws: 1,600 + 3,600 + 4,000 + 1,200 = 10,400 declared, plus a 4,000-draw
pilot. Cost per draw: fit C at about 0.54 core-s (T44's measured 0.43, plus 25% for the extra
columns) and fit N at about 0.40 core-s, so 0.94 core-s (necessity draws fit C only). That gives
about 13,200 core-s ≈ 3.7 CPU-h. **Budget 5 CPU-h.**

**Comparator.** None maintained; zero-row equivalence artifact.

## 6. Plots and assessment

| operation | `LearnedRuleContrast` (Static, Stochastic) | with `NaturalCourse` |
| --- | --- | --- |
| each `cleverly.plotting` figure | draws or refuses as the engine fit with known regimes does today (sweep kind `learned_rule_known`, `_capability_sweep_support.py:2799`) | the same. `overlap` and the support figures read the density array, which excludes the natural course (W-d13). Estimate figures draw the row |
| `refute` | runs. The placebo of a contrast runs against 0 (point-treatment-tmle.md:2568) | runs. Under the placebo every rule's value is `E[Y]`, so the contrast runs against 0 |
| `truncation_curve` | runs | runs. The natural course is constant along it |
| `nuisance_models`, `score_equations`, `support` | run | run. `score_equations` lists no score for the natural course and says why |
| `omitted_confounding`, `robustness_value`, `contour`, `elements` | value bounds run; a contrast bound refuses (X11 n2) | `ey_natural_course` answers none; its contrast refuses (X11 n2) |
| `benchmark`, `evalue` | outside the kind, as today | same |
| `simulated_confounding` | refuses with the X11 reason, unchanged | same |
| `simultaneous_bands` | refuses, X11 (c2) | same |

`KINDS` adds:

- `learned_rule_contrast_study` (typed `(Static(0), offer)`): `*_LIVE, *_PLUGIN_BOUND`;
- `learned_rule_natural_course`: the same rows;
- `optimal_rule_contrast_study` (known g): as `optimal_rule+estimated_g`.

`test_plotting_result_matrix.py` `FAMILIES` adds the first two. `EXPECTED` pins are written fresh
for every plot, each with its reason (m4): no learned-rule-with-known-regimes family exists to copy
from (418-470).

## 7. Docs

- Docstrings for the two estimands and `NaturalCourse`, with Examples and See Also, added to
  `EXAMPLE_TARGETS`. Each states the rows reported, B1's conditions, the exceptional-law caveat,
  and the support facts by link. Update the See Also of `LearnedRuleValue` and `RegimeContrast`.
- `docs/technical-reference/point-treatment-tmle.md` 2107-2183: the typed spelling; the stochastic
  qualifier; the natural-course column with B1's variance paragraph replacing the shared-g argument
  for that column; the composition table (2151-2157); the refusal table (2514); the optimal row
  (2298).
- `docs/technical-reference/method-evidence/learned-rule-contrast-comparators.md` (new), the
  method-evidence index and `technical-reference/index.md`.
- `docs/technical-reference/evidence.md`: the manifest row for `ey_natural_course` (oracle law,
  Gateaux, remainder "none", exact identity W-d5, not covered "conservativeness under a
  misspecified Q̄"), and the test-file rows (199, 204).
- `docs/technical-reference/scope-and-refusals.md`: R-d5, R-d7, R-d8a, R-d8b, R-d9.
- `docs/api/estimands.md:24-26`, `docs/api/object-index.rst:57-59` (estimands);
  `docs/api/interventions.md:44-46`, `object-index.rst:176-178` (`NaturalCourse`).
- `docs/architecture-invariants.md:438-446`: the natural course sits on the learned-rule state,
  outside the regime set.
- `docs/user-guide/estimands.md:401-422`: the typed call, in plain words. `:416-421` "the three
  rows are marked supported" becomes true only for fixed plans; state the random-offer and
  current-practice labels by link to the support page. For current practice, one plain sentence
  with its condition: the interval is exact when the outcome model is right or the treatment
  chances are known. Otherwise no result says it errs on the safe side, and it is not described
  as the same caveat the fixed plans carry.
- `docs/roadmap.md`: X11 part (c3); the R-d8a follow-up entry under X123; and a note that X11 (c)'s
  typed spelling ships.
- Documentation procedure: `python -m tests.prose`, judge, `--update`, `accepted:` reasons;
  `nox -s docs`.

## 8. Order of work

1. Label fix (whitelist qualifier, T44 limits, W-d9). It moves no study.
2. Natural-course record, target, `_typing`, oracle, Gateaux, R-d7 to R-d9, W-d5, W-d6, W-d12 to
   W-d15.
3. Typed estimands, functional, adapter, keys, R-d1 to R-d6, W-d1 to W-d4, W-d7, W-d8, W-d10,
   W-d11; sweep kinds and plot pins.
4. Docs with experimental labels.
5. Study (design test, pilot, declaration, run, six rows, evidence page), possibly as a second PR.
   Steps 1-4 ship correct labels without it.
6. X121 rewrites the notebook gains on the typed call.

## 9. Open questions

1. **Natural course: ship, experimental, or refuse?** With B1 corrected, the interval is exact
   under a consistent Q̄ or a known g. Under a misspecified Q̄ with ML g it has no
   conservativeness result, and the gap is 0.3% on the study's law. *Recommendation: ship,
   experimental until T58.natural_course, then supported with the condition stated as "no
   conservativeness result". That is a different limit from T44's, whose static contrasts are
   conservative in that case.*
2. **Known regime vs natural course without a learned rule.** *Recommendation: R-d8a refusal
   (`implementation_gap`) with a roadmap entry. It is a separate extension of the regime fit, and
   no reader page asks for it yet.*
3. **`reference=`.** *Recommendation: no.*
4. **How many fits per draw?** *Decided (coordinator, R2-M1): two.* The combined fit measures
   `T58.combined` and, by the restated W-d12, `T58.stochastic` literally. A second fit,
   `(NaturalCourse(),)` alone, measures `T58.natural_course`. No row rests on a bit-for-bit
   harness check.
5. **Values beside contrasts.** *Recommendation: keep, for both estimands (m1 fixed).*
6. **`OptimalRuleContrast` here.** *Recommendation: yes. Supported only with a declared
   mechanism, as the support table says.*
