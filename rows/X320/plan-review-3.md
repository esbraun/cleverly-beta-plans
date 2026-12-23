**Verdict: implement.** The two minor findings are one-line text changes that can be made with the implementation. No further plan review is needed.

Plan rev 3 read at plans commit `6c31b8cf0a86bbe4640cb70d17103eefb1e0a122`; code at cleverly-tmle `ac229ecbc`.
Counts: 0 blocker, 0 major, 2 minor, 0 nit.

**Scope.** Only the text changed since rev 2 and what it touches. Checked by reading the code and by short fits, with no repository edit. The scratch scripts
are deleted. `INT` is `src/cleverly/validation/_interpretation.py`.

## Checks that pass

| claim | result |
| --- | --- |
| 3.4, the direction argument | Each of the seven cells was fitted twice on one sample (n = 1,000), with each regimen as `reference`. The estimate, the placebo `t` (5 refits) and the control `z` change sign, and both p-values are equal to every printed digit. The `z` rule reads `_plugin_wald_test(0)` and passes on `pvalue >= 0.05` (`refute.py:7524-7600`), so direction cannot enter. L1 has no negative control. Every placebo row covers `ate_regimen` alone, so no ratio or level is affected |
| 3.4, predicates | They match `regimen.py:343-424`: `is_rule` is a callable that is not a modified policy, `is_policy` a `Stochastic` node, `is_mtp` a policy object, `is_tilt` an `Incremental`. All are false on a constant. Each takes a node counted from one. A mapping tilt is stored as a tuple of pairs, so the scalar test separates it |
| 3.4, the natural course in `IPSI` | It is `Incremental(1.0)` in `config.regimens` and reads `incremental x1`. The kind comes from `delta`, not the name. `NaturalCourse` nodes are refused in a regimen. `Incremental(2)` stores the integer 2, so the formatting rule for 2 and 2.0 is needed |
| 3.5, attributes | `config.isotonic` (`estimator.py:2111`) and `config.node_bounds` (`:2115`) are fields of `LongitudinalConfig` with defaults, which every result of the `longitudinal` family carries. `LTMLE` records the declared values on both survival models. `SDR`, `IPSI` and the baseline classes refuse a declaration. Structural and blip results have other configs and do not pass through `_longitudinal_configuration` |
| 3.5, the open question | **Settled: neither setting changes the initial hazards.** On E4's fit, `initial_hazards.hazards` and the observed-path hazards of the clocks are bit-identical with and without `isotonic=True`, bounds that bind (0 to 0.05, which moves an estimate by 0.32) and a positive floor; the binding bounds also with `hazard_pooling="pooled"`. In code, `InitialHazards` is built before `hazard_inputs` and `HazardState.from_hazards` apply a bound, and `_project_fits` runs after targeting. The settings belong in `_longitudinal_configuration`, as written |
| Other settings of `LTMLE` | On L1's fit, `ratio_trim=0.9`, truncating `g_bounds` and `variance="policy_weighted"` do not reach a verdict: the first two report no standard error and the third is refused with cross-fitting |
| 3.8, routes to E4 | `EValue.limit_reading` is set in one place (`evalue.py:1366`). Every pair on a time-to-event fit passes `_select_survival`, whose `static_pair` tests both levels. A non-static arm was refused as denominator and as numerator (F34). A separable plan is not in `static`. A continuous-time fit records another method. No route is open |
| Agreement of sections | 0, 1, 3, 4, 7 and 9 agree on the new values, on E4's `static`, and on isotonic and node bounds |

## Findings

### 1. Minor: the new `False` wording for `known_mechanism` is wrong on point-treatment fits

Section 3.3 changes the `False` phrase in `plain_mismatches` to "estimated treatment and censoring models". That phrase prints only when a row requires a
declared mechanism. The rows that do are the D1 placebo and negative-control rows and one learned-rule limit row, all point-treatment with
no missing or censored data. A `DRTMLE` fit nearest to D1 would then be told that it has an estimated censoring model it does not have.
The verdict does not change. The `True` phrase is correct everywhere.

**Remediation.** For `False`, print "no declared treatment or censoring model". Use it in the T6 case.

### 2. Minor: node bounds equal to the outcome range withdraw a verdict from an identical fit

`config.node_bounds` holds the declared bounds, and `_resolve_node_bounds` drops a bound equal to the range (`estimator.py`, `scaled == (0.0, 1.0)`). On L1's
sample, `node_bounds={1: (0, 1), 2: (0, 1)}` gives the same estimate, standard error and placebo statistic to every digit, reads `L2` today,
and would read `L0`. L1 and E4 are survival rows, whose range is 0 to 1, so the test is exact there.

**Remediation.** In 3.5, append `node bounds` only when some entry of `config.node_bounds` has `(lower, upper) != (0.0, 1.0)`. Add the case to T2.
Replace the sentence "Confirm that for `node_bounds` before relying on it; ..." by the result above.

A fit with `isotonic=True` whose projection moves nothing also loses its verdict. That is right: the projection can still move a refit, and no cell ran it.

## Remediation (plan rev 4)

| finding | decision | section changed |
| --- | --- | --- |
| 1 | adopted | 3.3 |
| 2 | adopted | 3.5, T2 |
