# X75 plan review 3 (rev 3)

**Verdict: amend then implement.**

Read at plans `32dc18a9` (`rows/X75/plan.md` rev 3; diff `git diff 8cb5c45c 32dc18a9 -- rows/X75/plan.md`; `rows/X75/plan-review-2.md` with its "Remediation in rev 3" table), code at cleverly-tmle `197a7f5c`. Guide files read: `guide/step-prompts.md` (plan review prompt), `guide/studies.md` (Sizing, Design rules). Narrow repeat review: the findings of review 2 and the text rev 3 added. Items accepted in reviews 1 and 2 were not re-raised.

Counts: blocker 0, major 2, minor 2, nit 3.

## Remediation items

| review 2 finding | fix verified? | note |
| --- | --- | --- |
| 1 (blocker) DoseQuantile term 2 | verified, with minor 1 and nit 2 | 2.1 (lines 143-152) now says term 2 is identically zero for a constant boundary under A4, and no kernel is formed. The argument holds: the atom part of `Φ` steps only at `θ = b_k`, so it is flat near any `θ0 ≠ b_k`. `kernel_bandwidth` does raise on a zero spread (`tuning.py:343-350`). T75-a4 (i) and (ii) and M75-a4 can fail. Check (iii), the warning check, cannot (minor 1) |
| 2 (major) fold-average truth substitution | verified, with nit 1 | The P4 formula is right. `ψ̂ − Φ(θ0) ≈ P_n D_Φ + Φ' P_n IF_θ = P_n D_Ψ`, and the interval uses `σ_Φ`, so coverage is `2Φ(1.96 σ_Φ/σ_Ψ) − 1`. The threshold holds: coverage 0.88 needs `σ_Φ/σ_Ψ = 0.7933`, and 0.79 gives 0.8785. P5 and Q6 drop the population-truth control, for the right reason. Their kept-if-powered fold-map control will be dropped: `Φ(δ_n) − τ ≈ −P_n D_Φ`, so `ψ̂ − Φ(δ_n) ≈ P_n D_Φ` and coverage is nominal to first order. That is harmless, and the pilots will show it. The Q2 row of 5.2 still says `b ≥ 1.0` (nit 1) |
| 3 (major) callers | partly | The point target sites are fixed: `_policy_target` (`_tuned_policies.py:270-280`), the bootstrap and `repeats` refusals at 216-233, and R-e4 at 702. The in-sample deferral is fixed too: `_tuned_policies` at `tmle.py:6100-6110` already preflights `tuned.expanded` and every `by_fold` before `fit_nuisances` (6002). `_regimen_target` (`regimen.py:1382-1390`) is fixed in isolation. Still open: the regimen gate `_tuned` (`regimen.py:1379`) is kept, so a fitted regimen never reaches `_resolve_tuned_plan`. The preview gate `tmle.py:2466` is kept, so the preview calls `fit`. The post-fit readers have no fold maps to read (findings 1 and 2) |
| 4 (major) component atoms | verified | T75-a7 is the Q2A pattern on the component, with the size check. M75-a6, a6b, a7 and a7b each touch atom-specific code. `sequential.py:4821-4830` is the slot sum, as cited |
| minor 1 per-draw R-b3 | verified, with nit 3 | The trial law reproduces. The pseudo-true boundary runs from 0.564 to 1.129, against the plan's 0.56 to 1.14 from sample fits. The sample sup-error over 100 draws at n = 2,000 has mean 0.029 and 99th percentile 0.082, against the plan's 0.031 and 0.093. The margin 0.5 is more than five times either 99th percentile. A refused replicate counts as a failure |
| minor 2 M75-f1 | verified | `rule_thresholds` returns `1/n_units` for `sample_size` and `sd/(√n_u · min(log n_u, 10))` for `scaled_var` (`_score.py:430-449`). On the all-rows mean, `1/n_v` loosens the fold rule `V`-fold, as stated. The T75-f1 longhand matches the shipped form |
| minor 3 operations | partly | `covariate_balance` and `variable_importance` are answered, and so is `simultaneous=True`. The `simulated_confounding` fix names the wrong source for the fold maps and misses the label check (finding 2). T75-s1's longitudinal cells cannot run on the panel it names (minor 2) |
| nit 1 R ≥ 3,371 | verified | `brentq` gives 3,370.6 |
| nit 2 one floor | not verified | The floor table declares 0.88 (`b ≥ 0.77`), but the Q2 row of 5.2 (line 494) keeps "kept only where `b ≥ 1.0`" (nit 1) |

## New findings

### 1. Major: the regimen gate and the point preview are kept as tuned-only, so a fitted regimen is never resolved and the preview runs `fit`

**Evidence.** Section 3 lists `longitudinal/estimator.py:2000, 6359, 7062`, `hazard.py:4853` and `refute.py:2390, 5279` as `declares_data_dependent` sites. All of them call `longitudinal.regimen.declares_tuned` (imports at `estimator.py:369`, `hazard.py:122`, `refute.py:2375, 5271`), which is `any(_tuned(regimen) ...)` (`regimen.py:1360-1375`). The plan keeps `_tuned` (`regimen.py:1379`) as `tuned_maps` only. It also defines `declares_data_dependent` only for policies (`interventions/policy.py`), so it gives no regimen version.

`_tuned` is also the gate of `resolve_tuned_plans` (`regimen.py:1435`): a regimen with no tuned map goes to `_resolve_plan(regimen, data, collapse=True)`. It is also the gate of `plan_tuned_fits` (1479). As specified, a regimen whose only data-dependent node is a `FittedPolicy` takes the declared-plan path. It never reaches the fitted branch the plan adds to `_resolve_tuned_plan`. So T75-e2, P5 and the `ltmle_fitted` kind cannot run.

At the point, `_plan_policies` (`tmle.py:2454-2480`) takes the counting branch only when `declares_tuned(...) and learner_backed_tuners(...)` (2466, kept). Otherwise it calls `self._tuned_policies(data, folds)` (2476), which calls `resolve_point_policies`. The plan makes that gate `declares_data_dependent` (767) and has it call `fit` per fold. A preview of a `FittedPolicy` would therefore run the user's `fit` V times, and P5's fitter fits an outcome regression. That contradicts the plan's own rule that the preview marks a fitted policy `unpreviewed`.

**Remediation.**

- Re-decide `regimen.py:1379`: add a regimen-level `declares_data_dependent` (a tuned map or a `FittedPolicy` node). Use it at 1375 for the callers listed, at 1435 so a fitted regimen reaches `_resolve_tuned_plan`, and at 1479 with a fitted count beside the tuner count.
- At `tmle.py:2466`, add a fitted branch that counts `plan_fitted_policies` and returns without calling `_tuned_policies`. State this in the section 3 row.
- Add to T75-e3 a preview of a point `FittedPolicy` whose `fit` raises if called. Add a regimen whose only data-dependent node is fitted, with its fold plans checked as in T75-e2.

### 2. Major: the post-fit readers of fold maps read from objects the result does not hold, and the `simulated_confounding` fix misses the label and shape checks

**Evidence.** Section 3 and section 6 say `refute.py:5246` reads "the fit's fold policies (each row's map from `PointTunedPolicies.expanded`)". They also say the `simulated_confounding` metadata check reads "each row's fold map from the fit's expanded policies". `PointTunedPolicies` lives only inside the fit (`tmle.py:6002-6060`). `finish` (`_tuned_policies.py:415-493`) returns a `PolicySet` that keeps the expanded `shifted` and `moved` arrays, `component_rows` and the labels, and no policy objects. The probe (`shape.py`, below) shows this. On the fold-average tuned fit, `result.nuisance.policies` has names `('a, fold average',)`, `shifted` of shape `(120, 2)` (one column per fold policy) and `component_rows` of `(120, 2)`. No attribute of the result or its nuisances holds expanded policies.

`_validate_continuous_policy_state` compares more than the assignment:

- `fitted_names != declared_names` (`_simulated_confounding_request.py:915`) fails on the fold-average label.
- `fitted_descriptions != declared_descriptions` (916) is checked as well.
- `np.array_equal(fitted_shifts.shifted, expected_shifted)` (918) compares a V-column array against one column per declared branch.

Replacing `branch.assign` (903) as the plan says therefore moves the fold-average failure from line 903 to line 915. It stays the "inconsistent structured policy metadata" error that M75-s1 expects from the mutation. For a `FittedPolicy`, re-deriving fold maps after the fit would call the user's `fit` again. Nothing guarantees that call is deterministic.

**Remediation.** Pick one source and state it in sections 3 and 6.

- **Recommended:** persist the fold policies of a fold-average or fitted policy on the fit's `PolicySet` (or the result), and make `refute.py:5246` and the metadata check read them. This adds a stored field, so name it in section 3 and in the serialization test list.
- **Alternative:** make the metadata check compare against the stored `shifted`, `moved` and `component_rows` masked by fold, and make `refute.py:5246` map each fold column on its `component_rows`. Neither then needs the policy objects.

Either way, have the check accept the fold-average label (`FOLD_AVERAGE_SUFFIX`) and the expanded column count. Add a T75-s1 assertion that the shipped fold-average tuned fit passes the metadata check unmutated.

### Minor

1. **T75-a4 (iii) cannot fail, because for a dose quantile `b_k` is the declared atom `a_j`.**
   - Under R-b3 the moved atom lands on a declared atom, and it moves exactly when its image is below the cap. So `b_k = a_k + δ = a_j` for `Shift`, and `b_k = a_k f = a_j` for `Scale`.
   - For `DoseQuantile`, `|θ_n − b_k|` in tuner SEs is therefore the distance from `θ_n` to the atom `a_j`. This is the same quantity, up to `o_P(1)`, as the edge distance `|F_n(θ_n) − F_n(a_j)|/√(q(1−q)/n_r)` that 2.1's diagnostic already reports (`f_c` cancels).
   - At `θ0 = b_0 + 1` SE both read about 1, so the warning fires through the edge rule whatever the A4 distance's units. A dose-unit distance (about 1 SE, far below 2 dose units at the test's n) also warns, so the control does not catch it.
   - The T75-a4 law is also about 2 edge units from A3 at atom 1. The sample tuner lands on the atom with probability near `Φ(−2)`.
   - **Remediation.** Replace (iii) with a check of the reported `min_k |θ_n − b_k|` against the longhand in SE units, which the dose-unit mutation breaks. Declare the n that defines "tuner SE" in T75-a4 and the bandwidth of M75-a4. Optionally note in 2.1 that for a dose quantile A4 is A1's no-atom condition at `a_j`.
2. **T75-s1's longitudinal cells and two point kinds have no runnable answer.**
   - The "fixed panel the MTP sweep already replays" is `_fixed_panel` (`tests/unit/test_mtp_route_operations.py:134-155`). The plan's cite `tests/unit/_mtp_route_kinds.py:135` is inside `fit_atoms`.
   - That panel is `n_folds=1` with no `dose_atoms`. `ltmle_fitted` there meets the one-fold refusal (R75-5, R-e4), and `ltmle_tuned_atoms` has no atoms to tune at.
   - The section 6 `simulated_confounding` row gives no answer for `shift+tuned+strata`. Stratified policy cells are a shipped case (`test_simulated_confounding_policies.py:58, 62`), and the metadata fix must read the stratum maps.
   - The row also gives no answer for `shift+tuned+missing` with `observation_reads=` declared. It answers only the case without, which meets F12.
   - **Remediation.** Give T75-s1's longitudinal cells a cross-fitted variant of `_fixed_panel`, plus a declared-atom variant for `ltmle_tuned_atoms`, with no time-varying covariate so `_LATER_COVARIATE_REFUSAL` does not fire. Fix the cite. State the answers for `shift+tuned+strata` and for `shift+tuned+missing` with `observation_reads=`, and add them to T75-s1 if they are supported.

### Nits

1. Section 5.2, Q2 row (line 494): "kept only where `b ≥ 1.0`" contradicts the one declared floor of the control-power table (coverage at most 0.88, `b ≥ 0.77`). Use the table's floor.
2. Kernel notation: line 111 and the new lines 147 and 394 write the kernel as `K_h(·)/h`, so `K_h(x) = K(x/h)`. The term 2 estimator at line 138 writes `K_h(c_t(H_t) − b_k)` with no `1/h`, which read literally is `h` times the surface integral. T75-a3 would catch it, but write `K_h(·)/h` at line 138.
3. T75-a8 tests the population target only, citing `tmle.py:5671-5672`. But `_tuned_policies` (`tmle.py:6100-6110`) preflights each fold map (`tuned.expanded` and `by_fold`) before `fit_nuisances` (6002-6004). So the fold-average R-b3 refusal also fires before any learner, and it can be pinned the same way. Review 2's minor 1 read only the docstring.

## Checks with no finding

- The S1 and S2 sizing: 7 rows need `R ≥ 3,226` (family 0.980 at R = 3,600), and 10 rows need `R ≥ 3,371` (family 0.9715).
- The coverage half-width at R = 3,600 and coverage 0.88 is 0.0140. The fixed-bias `b` for 0.88 is 0.769.
- The Q2A trial law and margin (table row minor 1). R-b3 on Q2A holds wherever `c_n < 2`: atom 1 is held and atom 0's image is the declared atom 1.
- The DoseQuantile term 2 zero argument, and M75-a4's power (a kernel term of size `K(2 SE/h)/h` times a nonzero contrast, far above `CAUGHT`).
- `_policy_target` and `_regimen_target` as target sites. The one-target rule raises the shipped `invalid_declaration` text (`regimen.py:1384-1389`).
- The in-sample deferral at `tmle.py:5687, 5711` against the existing fold preflight at 6109-6110.
- M75-f1's construction and T75-f1's `scaled_var` longhand (`_score.py:430-449`).
- The component cites `_tuned_policies.py:455-473` and `sequential.py:4821-4830`.
- The cited shipped `simulated_confounding` refusals: `_MISSING_OUTCOME_REFUSAL` (F12, `_simulated_confounding_request.py:170`), `_INTERMEDIATE_REFUSAL` (F15, 197) and `_LATER_COVARIATE_REFUSAL` (`_simulated_confounding_longitudinal.py:105, 213`).

Commands (scripts in `/tmp/claude-0/x75/review3/`):

```text
$ .venv/bin/python -I nums.py
rows 7 target 0.99270 R 3225.7 P3600 0.99711 fam 0.9800
rows 10 target 0.99488 R 3370.6 P3600 0.99711 fam 0.9715
ratio for cov .88: 0.7932518339779865  cov at .79: 0.8784739787681948
b for .88: 0.7689832435273647  cov at b=1: 0.8299341973214241
cov halfwidth 99% at .88 R3600: 0.01395168195356149
cond quantile range 0.49744254272022786 1.076995052082918 share of W with cond quantile at atom 1: 0.2725
beta0 [0.56420294 0.5648393 ] ee [7.89313059e-14 4.64571437e-14] c0 range 0.5642029378750668 1.1290422378869434
$ .venv/bin/python -I q2a.py   (100 HiGHS LP fits at n = 2,000, the trial law)
sup err mean 0.0294 p99 0.0820 max 0.0869; max c_n over draws 1.173
$ .venv/bin/python -I shape.py   (_fit_shift_policies, Shift(1.0, cap=DoseQuantile(0.5)), both targets)
population names ('a',) shifted (120, 1) component_rows None
  result attrs with 'tun' or 'expand': []
fold_average names ('a, fold average',) shifted (120, 2) component_rows (120, 2)
  result attrs with 'tun' or 'expand': []
$ git grep -n "declares_tuned\|tuned_maps(" 197a7f5c -- src/cleverly   (sites as in finding 1)
$ git show 197a7f5c:src/cleverly/longitudinal/regimen.py | sed -n '1360,1440p;1475,1490p'
$ git show 197a7f5c:src/cleverly/estimators/tmle.py | sed -n '2454,2480p;5674,5715p;5995,6111p'
$ git show 197a7f5c:src/cleverly/sensitivity/_simulated_confounding_request.py | sed -n '827,926p'
$ git show 197a7f5c:tests/unit/test_mtp_route_operations.py | sed -n '134,160p'
```

## Remediation in rev 4

| finding | rev 4 change |
| --- | --- |
| 1 (major) regimen gate and point preview | section 3: a regimen-level `declares_data_dependent` replaces `longitudinal.regimen.declares_tuned` at its callers; `_data_dependent` replaces `_tuned` at `resolve_tuned_plans` (1435) and `plan_tuned_fits` (1479), with a fitted count; `_plan_policies` (`tmle.py:2466`) gains a fitted branch that counts `plan_fitted_policies` and returns before `_tuned_policies`. T75-e3 adds a preview whose `fit` raises if called and a regimen whose only data-dependent node is fitted |
| 2 (major) post-fit fold maps | the recommended option: `PolicySet.fold_policies` stores the in-sample map or the `V` fold maps of each data-dependent policy; `refute.py:5246` and the `simulated_confounding` metadata check read it on each fold's rows; the check takes the fit's labels (`FOLD_AVERAGE_SUFFIX`, `stratum caps`) and expanded column count; serialization round-trip named. T75-s1 asserts the shipped fold-average tuned fit passes unmutated |
| minor 1 T75-a4 (iii) | (iii) is now the reported `min_k |θ_n − b_k|` against its longhand in SE units, with mutation M75-a4b (dose units); `θ0` moved to `b_0 + 4` SE at a declared n = 2,000; M75-a4's bandwidth is Silverman's on that sample; 2.1 notes that for a dose quantile A4 is A1's no-atom condition at `a_j` |
| minor 2 T75-s1 | longitudinal cells on a cross-fitted, atom-declaring variant of `_fixed_panel` (cite fixed to `test_mtp_route_operations.py:134-155`); answers for `shift+tuned+strata` and for `shift+tuned+missing` with `observation_reads=`, both added to T75-s1 |
| nit 1 | Q2 row uses the table's floor |
| nit 2 | term 2 estimator written with `/h` |
| nit 3 | T75-a8 also pins the fold-average R-b3 refusal before any learner |
