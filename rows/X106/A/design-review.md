# X106 part A design review

Stage: **plan review** (procedure "Review the plan before implementation"). Reviewed:
`rows/X106/A/comparison-plan.md` rev 1. Binding context: `rows/X106/plan.md` rev 3 sections 2
and 3.1 (not reopened here), `external-review/scaling-assessment-2026-11-14/review-procedure.md`,
and the assessment fixture `estimators/probe.py` (`plot_conditional*` cases). Code: cleverly-tmle
`ace81996` (branch `claude/x106-part-a`). Reviewer: Opus design review, 2026-11-14.

A plan-review READY permits implementing the reviewed proposal. It accepts no optimization claim.

## Verdicts

| component | verdict | gating findings |
| --- | --- | --- |
| A1 projection constant-cell early exit | REVISE | 2, 3 |
| A2 Cox Breslow event counts | REVISE | 4, 5 |
| A3a weighted AUC | REVISE | 6 |
| A3b top-weight shares | REVISE | 7 |
| A4 duplicate-covariate digests | READY (implementation may start; finding 1 must be fixed before any run) | none specific |

Finding 1 is a harness gap that affects every component's runs. It does not block writing the
code, but no pilot or acceptance run starts until it is fixed.

Counts: **blocker 0, major 7, minor 10, nit 4.**

## How the checks were made

Small checks only. They ran on this container, not on the assessment's machine class, so the
numbers are diagnostic and count toward no pilot. Thread variables were set to 1. Scratch
directory `/tmp/claude-0/x106-a-dr` was deleted afterwards.

- Isolation: a copy of `src/` imported with `PYTHONPATH` set takes precedence over the venv's
  editable install, which is a plain `_editable_impl_cleverly.pth` path entry and not an import
  hook. `cleverly.__file__` pointed into the copy. The B1 design works on this venv.
- A1 baseline at 100k with the probe's fixture and `simultaneous=False`: identify 0.047 s,
  estimate 3.41 s, of which `_coefficients_on_constant_cells` took 3.18 s; `effect_curve` 0.018 s.
  At 10k: estimate 0.140 s, constant-cell check 0.099 s. The estimate stage calls none of the other
  four components' functions. `check_covariates` (A4) runs once, in the construction stage.
  `np.unique(signature, axis=0, return_index, return_inverse)` on 100k x 2 took 0.087 s.
- A2 baseline (4 covariates, exponential event and censoring times, about 66% events):
  `_risk_sets` 0.018 s against a `CoxHazard().fit` of 3.20 s at 10k. At 30k the figures were
  0.12 s against 10.06 s. The candidate's `np.unique(..., return_counts=True)` matched `times` and
  `deaths` bitwise on both.
- A3b at 1m (two arms of about 0.5m): the four `top_weight_share` calls took 13 ms in total and the
  two shared sorts 6 ms. The 15 `np.quantile` calls that `_binary_positivity_report` makes took
  102 ms.
- A3a: `_weighted_auc` on 1m unique predictions took 0.83 s, of which the stable argsort took
  0.10 s.
- A4 baseline at 200k, p = 20 (input 30.5 MiB): the `tracemalloc` peak was 64.9 MiB for
  `check_covariates` and 66.6 MiB for the whole `CausalData.from_arrays`, so the dedup keys
  dominate the stage. The expected reduction is about 8np bytes, roughly 152 MiB at 1m.

## Findings

### 1. Major (all components). Budgets, guards and stage RSS are not declared

The procedure requires wall and memory budgets declared before execution, with the guard type
named: RSS polling, address-space limit or cgroup limit. It also requires termination reasons and
partial records, and stage RSS labelled as absolute or incremental. The harness records only
`getrusage` max RSS and an optional `tracemalloc` peak. Only A1 at 1m and A2 at 100k get a wall
budget. No memory guard exists. The incremental stage RSS that plan 2.2's small-data
nonregression judges (ratio at most 1.05, 20 MiB floor) is not measured, so the 10k RSS limit
cannot be evaluated. `tracemalloc` is also named for the same runs that are timed. It slows
allocation-heavy code and would bias A4's wall nonregression.

Remediation:
- Declare a default wall budget per cell and an RSS guard, for example the assessment's 4 GiB
  polled guard. Give the polling interval and the process-tree coverage.
- Record the termination reason and keep partial stage records.
- Define incremental stage RSS (RSS at stage end minus RSS at stage start, sampled by a poller)
  and report it beside whole-process peak.
- Take `tracemalloc` peaks in separate runs that are never timed.

### 2. Major (A1). The saturated control does not exercise the loop

The plan's control is "a three-level categorical modifier at 100k (`P <= q`, loop still runs)",
but it names no basis. With the A1 fixture's `Linear(['W1'])`, a three-level `W1` gives `P = 3`
and `terms = 2`, which was checked on the baseline. The new exit fires, so the control measures
the fast path, not the unchanged loop. `Indicators('W1')` without declared levels is refused with
a `CapabilityError`.

Remediation:
- Specify `ConditionalContrast(Modifiers(['W1']), model=Indicators('W1', levels=(0, 1, 2)))` or
  a similar saturated model. Fix the seed and the level probabilities.
- Record P and `terms` in the stage record, and assert `P <= terms` and that `constant` was
  called, so the control cannot become vacuous.

### 3. Major (A1, A3a, A3b). The Fix-3 consumers are not re-located

Plan 3.1 (m8, M8) requires each comparison plan to re-locate, at its baseline, the Fix-3
consumers of A1's and A3's outputs. It also requires A1's public-level witness to read the status
after Fix-3 PR 2 if that has merged. The comparison plan does neither. At `ace81996`, the Fix-3
PR 2 merge `7cd04de1` is an ancestor of the baseline, so PR 2 appears merged.

The consumers found at the baseline:
- A1: `tmle.py:6446-6454` (`_modifier_cells` → `constant`) feeds the `constant_arm_cell_plugin`
  status.
- A3a: the `auc > 0.9` findings at `validation/nuisance.py:769, 779`.
- A3b: `weighting.py:649-650, 861-862` and `sensitivity/positivity.py:699-700, 791-792,
  921-922`.

Remediation: state that PR 2 is in the baseline. Name the status field that A1's public witness
compares, at coefficient level, on a constant-cell fixture where it is set. List the consumers
above in the semantics lines.

### 4. Major (A2). The primary benefit cannot pass, and the fallback rule is ambiguous

The diagnosis is source-only. A baseline check shows `_risk_sets` is about 0.6% of the fit at
10k and about 1.2% at 30k. The Newton iterations in `_loglik_parts` dominate. A lower bound of 2
on the fit wall ratio at 30k is therefore not reachable. The predeclared "under 5% of the fit"
fallback will fire, and the plan does not say which rule wins when the two disagree, for example
a share above 5% with a ratio below 2.

The quadratic term only becomes material near 1m. Extrapolating, `_risk_sets` would take about
130 s at 1m against a fit of a few hundred seconds.

Remediation: revise now, before any candidate run.
- Either move the primary cell to 300k or 1m, with the fit ratio as primary and a threshold
  sized for a stage share near 25-40%, such as 1.2.
- Or predeclare A2 as "bitwise simplification, performance assessed below practical threshold"
  and keep the 30k cell descriptive.
- State the precedence between the share rule and the ratio rule.

### 5. Major (A2). NaN event times are not bitwise

`CoxHazard.fit` (public, `cleverly.survival`) accepts NaN times without validation, which was
checked. The baseline counts deaths with `time == t`, so a NaN event time gets a count of 0. The
proposed `np.unique(time[events], return_counts=True)` collapses NaNs, because `equal_nan`
defaults to true. On `[1, nan, nan, 2, -0.0, 0.0]` the baseline gives deaths `[2, 1, 1, 0]` and
the candidate `[2, 1, 1, 2]`. The `times` arrays match. Signed zero agrees in both. The
log-likelihood multiplies `deaths` by `log(s0)`, so the fitted output can differ.

Remediation:
- Add NaN event-time witnesses.
- Either zero the counts at non-finite `times` so baseline semantics are kept, or treat a refusal
  of non-finite times as a separate behavior change outside E.
- Also cast the counts to float, since `deaths` is a float array.

### 6. Major (A3a). The entry point does not exist as written

`cleverly.validation.nuisance_report` does not exist. The point-fit path is
`cleverly.validation.nuisance_diagnostics(result)`, defined at `validation/nuisance.py:903` and
exported from `cleverly.validation`. It reaches `_weighted_auc` through `_binary_report` at
`:1246`. The assessment facade reaches it as `nuisance_models()` on the diagnostics facade
(`assessment.py:3277-3300`). The names `nuisance_report` belong to the continuous-survival
(`survival/diagnostics.py:308`) and ATMLE (`atmle_result.py:574`) families, which do not call
`_weighted_auc`.

The kernel fixture exists as written: `plots/compiled_candidates.py` uses seed 721, uniform
predictions, `uniform(0.5, 2)` weights and 1m rows, and the 1.161 s figure is cleverly's own tie
loop.

Remediation: use `nuisance_diagnostics`. Name how many binary models are reported on the fixture,
so the public-call effect can be read against the kernel effect.

### 7. Major (A3b). Entry point and stage boundary are undefined, and the gain is probably too small

"`cleverly.data.weighting` weight summary through the positivity report" conflates two paths.
`positivity_report` (`sensitivity/positivity.py:594`) calls `top_weight_share` directly and never
calls `describe_weights`. `CausalData.weight_report()` → `describe_weights` (`weighting.py:627`)
is a separate path. The "summary stage" whose ratio must reach 1.3 is not bounded.

On this container the saving at 1m is about 6 ms. That is below 5% of a `positivity_report` call
whose quantiles alone take about 100 ms. Only a narrow `describe_weights`-sized boundary could
reach 1.3. "Strict simplification" in the fallback has no test.

Remediation:
- Name the public call, either `positivity_report(result)` or `data.weight_report()`, and the
  exact stage.
- Add an absolute floor, for example no claim below 50 ms saved at 1m, and report the
  public-call effect.
- Define "strict simplification" objectively: no new public name, fewer statements on the
  changed paths, bitwise witnesses pass. Record the performance claim as "assessed, not accepted"
  in that branch.

### 8. Minor (A1). The "Expected" sentence in the primary benefit is muddled

"(16.3 - 10.2 band) / (6.1 - 5.7) is not meaningful without the band, so the pilot sets the
observed ratio" mixes profiled cumulative times with the unprofiled fixture. It also reads as if
the pilot sets the claim.

Remediation: replace it with an expectation from an unprofiled baseline. On this container the
constant-cell check took 3.18 s of a 3.41 s estimate at 100k, so the expected ratio is roughly 10.
Say that the pilot ratio only sizes n under 2.2 and that 1.5 is the fixed minimum useful size.

### 9. Minor (A1). The 1m cell has no repetition count, and the baseline may complete

The constant-cell check grew 32-fold from 10k to 100k on this container. A quadratic
extrapolation puts the 1m baseline at about 300-400 s, inside the 600 s budget, so 1m may yield
a ratio rather than only capacity.

Remediation: declare the 1m pair count (for example 3, descriptive, not an acceptance cell), the
rule if one arm completes and the other stops, and runner-thread routing if the total exceeds
90 minutes.

### 10. Minor (all). The change, what remains expensive, and the supported configurations are missing

The procedure's second bullet requires the change, the expected dimensions and what remains
expensive. These live only in plan 3.1 and are not cited per component.

Remediation: add a line per component that cites its plan 3.1 row and states what remains:
- A1: `np.unique(axis=0)`, about 0.09 s at 100k, plus the nuisance fits. The MSM branch is
  unchanged and the exit covers the contrast branch only.
- A2: the Newton `_loglik_parts`.
- A3a: the stable argsort, about 0.10 s at 1m.
- A3b: quantiles and ESS.
- A4: the `matrix[:, keep]` copy of 8np bytes and the `isfinite` mask of np bytes.

### 11. Minor (all). Nonregression cells have no sizing rule or stage boundary

Plan 2.2's formula sizes acceptance cells and the 10k control. The extra limits (A1 categorical
1.05, A3a public 1.02, A4 wall 1.15 at 1m) state no pair count and, for A1, no stage. Each
component's 10k fixture is also unnamed.

Remediation: apply the 2.2 formula against each limit, with REVISE above 30 pairs, and name the
stage. State each component's 10k cell. A4 should also carry 2.2's default 100k wall bound, or
say why 1m replaces it.

### 12. Minor (A2). The fixture and ladder are underspecified

Seed, rate parameters, covariate law, `terms` and `penalty` are not given, so the share of events,
and with it the size of the M_event dimension, is unfixed. The 300k and 1m cells have no status.
Convergence and `n_iter` are not in the semantics: a check fixture hit the 100-step
`ConvergenceWarning` at 10k.

Remediation: fix these parameters. Record 300k and 1m as completed, censored or not attempted
with a reason. Add the converged flag and iteration count to the bitwise list.

### 13. Minor (A3a). NaN predictions need a witness and a block-boundary rule

The baseline treats each NaN as its own tie block, because `NaN == NaN` is false. A vectorization
that finds blocks by adjacent `!=` or by `np.diff` keeps that. A vectorization built on
`np.unique` collapses NaNs and changes the ranks. The rest of the accumulation (`below +
0.5 * block`, then `np.sum`) is bitwise, as plan 3.1 states.

Remediation: require boundaries from `p_sorted[1:] != p_sorted[:-1]` and add a NaN-prediction
witness.

### 14. Minor (A4). The collision witnesses and drop order need to be exact

Points for the witness set:
- Under a constant digest, include `[a, b, b]`. A design that compares only against the first
  column with that digest would wrongly keep the second `b`.
- Include a `0.0` / `-0.0` pair under the constant digest. The comparison must be on bytes, since
  `np.array_equal` treats signed zeros as equal.
- Include a column that is both constant and duplicated. It must be dropped in the constant pass,
  and constants must stay ahead of duplicates in `dropped`, as at `validate.py:621-643`.
- The semantics lines of A3a, A3b and A4 should also name the plan 3.1 witnesses, including A4's
  input-mutation test, as A1 and A2 do.

### 15. Minor (A4). The memory reporting is incomplete

Points to fix:
- Report whole-process peak RSS beside the `tracemalloc` peak.
- Say MiB or MB. The expected reduction of about 152 MiB passes either reading.
- Label the `tracemalloc` peak as absolute within the stage.

### 16. Minor (harness). One sentinel in A2's function is fragile

`_risk_sets.__code__.co_code` differs only if A2 is implemented on the candidate head. If A2 is
withdrawn under the plan's own rule, or implemented after a pilot of another component, every run
is refused. `co_code` also ignores constants.

Remediation: read back one sentinel per component, a hash of the changed function's code object
including `co_consts`. Require the one for the component under test to differ.

### 17. Minor (A3b). The change must cover every call pair

Five call pairs exist: `weighting.py:649-650` and `:861-862`, and `positivity.py:699-700`,
`:791-792` and `:921-922`.

Remediation: state which pairs the change covers and give each covered path a witness. A zero
total must still return NaN without sorting.

### 18. Nit (A1). The entry point should be written exactly as the probe

The probe uses `Modifiers(['W1'], domains={'W1': (-1, 1)})` and passes `random_state=721`. Copy
the probe's call.

### 19. Nit (harness). The in-pair order is fixed

"ABAB" with a seeded first arm puts the same arm first in every pair. ABBA, or a per-pair
seeded order, removes a systematic order effect.

### 20. Nit (all). Cold and warm runs are not mentioned

None of these paths has a cache. State that, so the procedure's cold and warm item is visibly
answered.

### 21. Nit (all). The review owner is not named

The implementation owner is named, but the implementation review owner is not.

## Checks with no finding

- A1 bitwise exit. `np.unique` already runs before the loop at the baseline (`tmle.py:7114`). In
  the contrast branch each pattern adds exactly one cell, `constant()` has no side effects, and
  `len(cells) != terms` returns `frozenset()`. An exit on `first.size > terms` is therefore
  bitwise and does not change whether `np.unique` runs, provided it reuses that call rather than
  adding a second one.
- A3b summation. The same sorted array and the same slice give the same pairwise sum.
  Computing `total` once instead of twice is identical.
- A4 drop order is preserved if the constant pass stays first (see finding 14 for the witness).
- The entry points `CoxHazard` (`cleverly.survival`), `CausalData.from_arrays` →
  `check_covariates` (`causal_data.py:811`), `ConditionalContrast` `.estimate(...,
  cross_fit=False, simultaneous=False)` and `.effect_curve()` exist and run at `ace81996`.
- The 1m citation for A1, "timed out at 180 s combined", matches the assessment's plots report.
- Study impact, the library decision and rollback are complete for a bitwise E part (plan 2.4).
