# Fix-15 PR 2: implementation review 2

Diff reviewed: `git diff 66c22f5..2660ec4` in `/home/user/fix15-sweep` (branch `fix15-sweep`).

## What I ran (serially, `OMP_NUM_THREADS=1`)

- `tests/unit/test_capability_row_sweep.py -k test_every_row_a_request`: all 90 kinds, 90 passed in 81 s.
  The slowest new kind is `ctmle_greedy` at 2.3 s. Every new kind is under 2.5 s.
- `TestEachMutationRestoresAMismatch` limited to the 26 new kinds: 260 passed in 151 s. The slowest
  single test is about 2.7 s (ctmle_greedy under each mutation).
- `tests/unit/test_sweep_coverage.py`, `test_conditional_contrast.py`, `test_marginal_reference_and_default.py`:
  110 passed in 13 s. The coverage test builds all 90 kinds in 8 s.
- `ruff check` and `ruff format --check` on the changed files: clean.
- Ad hoc probes, in the scratchpad: (a) row against call for `evalue` on both projection kinds,
  with and without an explicit estimand; (b) row against the facade and free calls for
  `refute` and `truncation_curve` on `learned_regimen`; (c) a mutation that makes
  `assessment_capabilities` see `learned_regimen_refusal` return `None`.
  Probe (c) makes the sweep report `truncation_curve` and `refute` both "declined" and both "reads
  available, and its call raised ... (F27)". So the sweep is a working nonzero witness for fix 2.
- Coverage attribution: every deleted exemption is covered by the kind its comment names.
  `covered()` read the tags from the fitted result's own `config.support_key` and estimands.
  Examples: `engine:collaborative_tmle/oat/per_arm/parametric_stack` comes from `ctmle_oat_stack`;
  `dependence:t` from `few_clusters`; `splitting:fold_targeted_evaluated` and `splitting:repeated`
  from `fold_targeted_repeated`; `treatment:mixed` from `mixed_mtp`; `family:learned` from
  `learned_regimen`. None of the claims is satisfied only by a docstring.

Runtime: there is no CI risk. The new kinds add roughly 30 s of serial time to the sweep and about
2.5 min to the mutation matrix, before xdist. No kind's build is slow: the longest build is
`separable`, about 2 s including its sweep.

## Medium

### M-1. Fix 1 moves the evalue row/call disagreement on a projection fit from the bare request to the explicit-estimand request instead of removing it

`src/cleverly/assessment.py:5201-5209` (the new `not _is_projection(...)` guard), together with
`src/cleverly/assessment.py:5666-5673` (`_dispatch`).

The row now always carries the declared R9 record (roadmap P1). That matches the bare call
`sensitivity.evalue()`, which goes through `_require`. But `_dispatch` skips `_require` whenever
the caller names an estimand, unless the family is structural or augmented-trial. The projection
fit is point-family, so an explicit call goes straight to `cleverly.sensitivity.evalue` and raises
that function's own refusal instead.

Probe results on both `cate_projection` and `log_crr_projection`:

| request | row (`_capability_for_arguments`) | call raises |
| --- | --- | --- |
| `evalue()` | unavailable, R9 / P1 | R9 / P1 (via `_require`) |
| `evalue(estimand="cate_projection[W1]")` | unavailable, R9 / P1 | `_EValueRefusal`: "an E-value needs an arm contrast, not the 'effect_modification' axis" (no roadmap) |
| `evalue("cate_projection[W1]")` (positional) | same | same as above |
| `evalue(estimand="ate")` | unavailable, R9 / P1 | "estimand 'ate' was not requested in this fit" |

Failure scenario: `result.assess(arguments={"evalue": {"estimand": "cate_projection[W1]"}})`
reports the evalue item as unavailable with R9 and "Run it on ATE() or RiskRatio()". The same
request made directly, `result.sensitivity.evalue(estimand="cate_projection[W1]")`, raises the
generic arm-contrast sentence with no alternative and no roadmap.

Before this commit the mismatch was the other way round: the bare request was wrong and the
explicit request matched. The sweep cannot see either version, because `problems()` compares
row and call only for rows that read available.

Suggested fix: refuse the explicit call by the row as well. Add `or _is_projection(self._result)`
to the structural/augmented-trial exemption at line 5669; the comment there already gives the
reason ("declares every row refused, so an explicit estimand lifts none"). Alternatively, have
`cleverly.sensitivity.evalue` raise `projection_sensitivity_refusal("evalue")` on the
effect-modification axis. Then extend
`test_r9_the_evalue_row_a_request_resolves_is_the_declared_row`
(`tests/unit/test_conditional_contrast.py:184`) to cover
`_capability_for_arguments("evalue", {"estimand": <reported name>})` and the matching
`evalue(estimand=...)` call.

## Low

### L-1. The free `refute()` on a learned-regimen fit raises request refusals before F27, contrary to the new comment

`src/cleverly/assessment.py:986-987` says "the truncation call and a refutation's refit raise this
record before any other". That holds for `longitudinal_truncation_curve`
(`src/cleverly/longitudinal/estimator.py:9951`, first line), and for the facade
`fit.diagnostics.refute(...)`, whose `_require` raises the row's F27 record.

The free function `cleverly.validation.refute.refute` (`src/cleverly/validation/refute.py:5083`)
runs `_first_refusal` first, and reaches F27 only inside the refit. Probe:

- `refute(fit, n_replicates=1)` raises "estimand 'ate' was not requested in this fit".
- `refute(fit, estimand="ey_regimen[learned regimen]")` raises the placebo fixed-null refusal.
- Only `refute(fit, estimand=E, tests=("random_common_cause",))` raises F27.

So the row (F27) and the free call disagree on which refusal comes first. Both refuse, so no
caller is told something runs that does not. Either call `refuse_learned_regimen_result(result,
"a refit")` at the top of `refute()`, ahead of `_first_refusal`, or narrow the comment to the
facade.

### L-2. The refute half of the new unit witness is tautological

`tests/unit/test_marginal_reference_and_default.py:219-241`.

`fit.diagnostics.refute()` raises from the row itself, through `_require`, so
`condition.endswith(refute.refusal.condition)` holds by construction.
`refuse_learned_regimen_result(fit, "a refit") == refute.refusal` compares one helper's output with
itself. Neither assertion fails if the refutation's real refit path stops raising F27, for example
if `LTMLE.refit` (`src/cleverly/longitudinal/estimator.py:6636`) dropped its guard or changed the
`what` string. The sweep itself does catch the row reverting (probe (c) above), so this is not a
coverage hole for the row.

Suggested witness: call the free function on a request that reaches the refit,
`refute(fit, estimand="ey_regimen[learned regimen]", tests=("random_common_cause",), n_replicates=1)`,
and assert that its refusal equals `refute.refusal`. The truncation half of the test is a real
witness: it calls the free function and compares records.

### L-3. The StructuralNestedMeanResult exemption reason is slightly inaccurate

`tests/unit/test_sweep_coverage.py:96-106`.

The reason says the structural diagnostics rows "have no call for the sweep to ask". The structural
`refute` row (`src/cleverly/assessment.py:603-616`) declares itself available with
`execution="refit"`, and its call exists: `cleverly.validation.refute(structural_result)` runs, and
`structural.py:1704,1737` are its hooks. What is missing is a diagnostics facade and `assess()`, so
the sweep's instrument cannot reach the row. The result does have a `SensitivityFacade`
(`structural.py:2598`), and every one of its rows refuses, so a facade-level sweep could check it.

Suggested rewording: "no diagnostics facade and no assess(): the structural diagnostics rows
(refute available, refit) are declared but reachable only through the free functions, which the
sweep does not call". Consider recording that declared-but-facadeless refute row as a gap of its
own.

### L-4. The remaining exemptions are owned by "Fix-15"

`tests/unit/test_sweep_coverage.py:80-107`.

The DoseResponse and VariableImportance, EffectCurve, and SNMM entries keep owner `Fix-15`. Their
reasons describe a missing assessment surface, not a missing kind, and Fix-15 (the sweep row) will
not add a diagnostics facade to an SNMM or an `assess()` to a curve. When Fix-15 closes, the owner
names a finished row. Assign the row that would add the surface: X-row or roadmap ids, as the X101
entry does.

The reasons themselves check out. `DoseResponseResult` and `VariableImportanceResult` declare no
`assessment_family`. `EffectCurveResult` exposes only `CurveDiagnostics` (`capabilities`,
`capability`, `support`, `nuisance_models`, `score_equations`), with no sensitivity facade and no
`assess`.

### L-5. Nits

- `learned_regimen_refusal` is a new public function in a public module, but it is not added to
  `cleverly.longitudinal.learned.__all__` (`src/cleverly/longitudinal/learned.py:90-105`), while
  `refuse_learned_regimen_result` is listed there. No test gates this.
- `fit_learned_regimen` (`tests/unit/_capability_sweep_support.py:1257`) imports a test module
  (`tests.unit.test_longitudinal_learned_regimen`) for its `fit()`. That follows the existing
  `learned_rule_support` pattern, but it couples the sweep to a test file's helper. If that file
  ever changes `fit()`, the `learned_regimen` kind moves silently.
- The `_is_projection` guard in `SensitivityFacade._capability_for_arguments` is not restricted to
  the point family, unlike `_declared` (`assessment.py:4932`). Today only point fits carry
  `parameter_axis == "effect_modification"` and have a SensitivityFacade, so this is harmless.
  `family == "point" and _is_projection(...)` would mirror `_declared` exactly.

## Checked and found correct

- **Fix 2, ordering.** `_method_gated`, `_replay_gated`, `_estimand_gated` and `_request_gated` all
  return an unavailable row unchanged (`assessment.py:1893,1974,2414,2278`). The later
  `refits_reduced_regressions` block touches only available rows. So nothing downstream overwrites
  the F27 record. On the truncation call, the F27 refusal precedes `refuse_regimen_rules` and
  `longitudinal_truncation_refusal`, so F27 overriding the g-comp, g-formula, CTMLE or DRTMLE
  truncation refusals matches the call. On `refute`, the facade call matches the row through
  `_require`.
- **Fix 2, scope.** `learned_regimen_refusal` returns non-`None` only when a regimen is a
  `LearnedRegimen`. The branch sits inside `family == "longitudinal"`. All other longitudinal kinds
  (ltmle, hazard, isotonic, ipsi, sdr, gcomp, ipw, gformula, msm, competing, repeated, stochastic,
  mtp, eliminated, separable) still pass with `truncation_curve` and `refute` in `must_run` where
  they were before. No non-learned fit is marked unavailable.
- **Fix 1, scope.** The guard only drops the per-request rebuild. For a non-projection point fit,
  and for a longitudinal fit, behaviour is unchanged. For a projection fit the base path returns
  the `_declared` R9 row, which the gates leave alone. The bare-request witness
  (`test_conditional_contrast.py:184`) fails on the old code, because the old rebuild gave the
  generic refusal with no roadmap.
- **Widened fails_on sets.** M1 adds `learned_rule_known` and `optimal_rule`; M3 adds the tilt,
  policy and longitudinal-mean kinds and the Markov-kernel signature; M8 adds `learned_rule_known`.
  None of these hides a disagreement: each kind passes the unmutated sweep (M0 and
  `test_every_row...`). Membership in `fails_on` means the mutation is detected on that kind, and
  `test_the_sweep_fails_on_exactly_the_named_kinds` asserts the set both ways. So adding a kind
  strengthens the control. The new M3 alternative ("the longitudinal placebo has no Markov
  kernel") is what `refute_refusal` raises for `mixed_mtp`'s default placebo, which the
  unmutated `_refute_gated` reads too.
- **must_run snapshots.** They are plausible against the comments (F18 selectors without bound
  rows, R9 projections without sensitivity rows, atmle reading rows only, SDR without
  score_equations, learned_regimen with `_READ` only). All pass.
