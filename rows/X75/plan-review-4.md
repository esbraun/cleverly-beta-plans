# X75 plan review 4 (rev 4)

**Verdict: implement.**

Read at plans `1fe0206c` (`rows/X75/plan.md` rev 4; diff `git diff 32dc18a9 1fe0206c -- rows/X75/plan.md`; `rows/X75/plan-review-3.md` with its "Remediation in rev 4" table), code at cleverly-tmle `197a7f5c`. Guide file read: `guide/step-prompts.md` (plan review prompt). Narrow repeat review: the findings of review 3 and the text rev 4 added. Items accepted in reviews 1 to 3 were not re-raised.

Counts: blocker 0, major 0, minor 5, nit 3.

## Remediation items

| review 3 finding | fix verified? | note |
| --- | --- | --- |
| 1 (major) regimen gate and point preview | verified, with minor 3 and nit 1 | The regimen-level `declares_data_dependent` replaces `longitudinal.regimen.declares_tuned` at every caller that imports it (`estimator.py:369` for 2000, 6359 and 7062; `hazard.py:122` for 4853; `refute.py:2375, 5271` for 2390 and 5279). `_data_dependent` replaces `_tuned` at `resolve_tuned_plans` (`regimen.py:1435`) and `plan_tuned_fits` (1479). So a regimen whose only data-dependent node is fitted now reaches `_resolve_tuned_plan`, where `_regimen_target` returns `"fold_average"` and the one-fold refusal at 1496 applies. The `plan_tuned_fits` callers (`estimator.py:7476-7535, 7877`) are gated on `state.tuned_folds`, which is set inside the 7062 branch, so they see a fitted regimen too. The longitudinal preview's `_tuned_regimen` (2000, read at 7439-7442) makes a fitted regimen an `_UnresolvedPlan`, so a panel preview never calls `fit`. At the point, the new fitted branch at `tmle.py:2466` returns before `_tuned_policies` (2476), so the point preview never calls `fit` either. The site that writes `unpreviewed` is not named (minor 3) |
| 2 (major) post-fit fold maps | verified in substance, with minors 1 and 2 and nit 2 | Storing the fold maps on the fit is the right source: `finish` (`_tuned_policies.py:415-493`) keeps no policy objects, and the stored maps avoid a second call of `fit`. `PolicySet.subset` (`policy.py:4981-5014`) uses `replace`, so a per-policy tuple survives resampling. The `simulated_confounding` site list is incomplete: the reference check at 917 and the index at 954 also read the declared names (probe `sc.py`), and the rows the expected assignment is built on do not match what `shifted` stores (probe `cols.py`). The support check reads fewer rows than the fit's own check of each fold map (minor 2) |
| minor 1 T75-a4 (iii) | verified, with minor 4 | The new (iii) compares the reported distance with its longhand, and M75-a4b (dose units) breaks it. The 4-SE argument holds on Q2A: `θ0 = 1.0711`, `q = 0.8281`, SE `0.01777`, and the exact binomial probability that the sample quantile lands at or below atom 1 is `3.1e-5`, so the "above 0.9999" claim is right (0.99997). The same at 2 SE is 0.022, so the move was needed. M75-a4 keeps its power: at Silverman's bandwidth on the n = 2,000 doses (`h ≈ 0.097`), `(θ0 − b_0)/h ≈ 0.73` and `K(·)/h ≈ 3.1` times the atom contrast. The added 2.1 sentence (A4 is A1's no-atom condition at `a_j`) is right. Removing the old (iii) left `TuningEdgeWarning` with no test (minor 4) |
| minor 2 T75-s1 | partly | The cite is fixed (`test_mtp_route_operations.py:134-155`). The cross-fitted variant avoids R-e4, and the shipped panel already passes `time_varying=[[], []]`. The answers for `shift+tuned+strata` and for `shift+tuned+missing` with `observation_reads=` are given and added to T75-s1. A stratified fixed continuous `Shift` passes `simulated_confounding` at `197a7f5c` on the marginal and both stratum rows (probe `strata.py`), so "supported as the shipped stratified cells are" is plausible for the tuned kind. The atom variant cannot run as described (minor 5) |
| nit 1 Q2 floor | verified | Line 494 now cites the table's floor (coverage at most 0.88) |
| nit 2 kernel `/h` | verified | Line 138 now ends in `/h`, consistent with 147 and M75-a4 |
| nit 3 T75-a8 fold average | verified, with nit 3 | The fold-average case is added and cites `tmle.py:6100-6110` and 6002 correctly. As written it may not exercise the fold preflight (nit 3) |

## New findings

### Minor

1. **The `simulated_confounding` metadata fix misses two name reads, and "each fold map on its fold's rows" does not match what `shifted` stores.**
   - **Evidence.** Rev 4 (lines 378 and 527) changes the assignment at `_simulated_confounding_request.py:903`, the names and descriptions at 915-916, and the shape at 918. Probe `sc.py` fits the fold-average tuned fit (`_fit_shift_policies`, `Shift(1.0, cap=DoseQuantile(0.5), target="fold_average")`) and applies exactly those three changes (expected assignment taken from the stored `shifted`, the 915, 916 and 918 checks dropped). `simulated_confounding(result, estimand="ey_policy[a, fold average]")` then still raises the "inconsistent structured policy metadata" error. The cause is line 917: `fitted_reference` is `'a, fold average'` while `declared_reference` is `'a'`. With 917 also relaxed, line 954, `declared_policies[declared_names.index(key.value)]`, raises a bare `ValueError` (`tuple.index(x): x not in tuple`), an unplanned error. The later checks (`check_registered_target`, `check_replay_declaration`, `check_alias`) pass. Separately, probe `cols.py` shows that stored column `v` of `shifted` is fold `v`'s map applied to every row. On that fit, 15 and 11 rows outside each fold are moved, against 60 rows in each fold. An expected assignment built "on its fold's rows", with the other rows left at the observed dose, would fail `np.array_equal` at 918. T75-s1's unmutated assertion would catch both problems, so this is a site list gap, not a test that cannot fail.
   - **Remediation.** In the section 3 row (line 378) and in section 6 (line 527), add the reference check at 917 and the selection at 954. Both read the declared names, so map each declared name to the fit's label (`FOLD_AVERAGE_SUFFIX`, `stratum caps`) before comparing or indexing. Replace "each fold map on its fold's rows" with "each fold map applied to every row, one column per fold map and branch, as `shifted` stores them".

2. **The support check reads each fold map on its fold's rows only, which is weaker than the fit's own check.**
   - **Evidence.** Section 3 (line 371) and section 6 (line 522) have `refute.py:5246` apply each stored map "on the rows of its fold (`component_rows`)". The fit checks every fold map over every row. `_tuned_policies` (`tmle.py:6100-6110`) runs `preflight_point_policies` on `tuned.expanded` and on each `by_fold` with the full `data`, because a fold's training rows take its map in the pseudo-outcomes and the classifier (`regimen.py:1408-1409` says the same of fold plans). The band check's own contract is "maps the smallest and the largest pooled position on every row" (`refute.py:5221-5222`). A fold map that leaves the declared support on another fold's pooled rows at a band extreme would pass the pre-check, and the placebo refit would then refuse mid-run.
   - **Remediation.** Apply each stored map to the band extremes on every pooled row (`bands.pool`), as the fit checks it. Drop "on its fold's rows" at lines 371 and 522.

3. **Nothing named writes `unpreviewed` for a fitted point policy, and the fitted branch's return value is unstated.**
   - **Evidence.** `PlannedFits.unpreviewed` is written only by `_plan_deferred` (`tmle.py:2255-2261`), and only under `declares_tuned(...) and learner_backed_tuners(...)` (2258). Rev 4 keeps 2258 in the tuner-only list (line 371). Yet T75-e3 asserts that the classifier-route preview of a fitted policy is `unpreviewed`, and the row cites `tmle.py:5677-5679`, which is the preflight's `deferred` flag, not the builder. The new branch at 2466 "returns without calling `_tuned_policies`". It does not say which classifier count it returns: `expanded_branches` cannot count a fitted policy. Nor does it say whether a non-learner tuned policy declared beside a fitted one still gets the fold-map checks the shipped non-learner path runs (2476).
   - **Remediation.** Move 2258 to the `declares_data_dependent` list. Have `_plan_deferred` name the checks a fitted policy leaves to the fit: `fit_policy`, R75-6, and the preflight of each returned policy. Extend `unpreviewed_point_checks` and the profiler witness in `tests/unit/test_planned_fits_parity.py` to match. State that the fitted branch returns `(0, ())` with the classifier fits left to `unpreviewed`, and that the checks of the other tuned policies are deferred with it.

4. **`TuningEdgeWarning` is no longer tested, and (iii)'s "tuner SE" is not pinned to the sample or the population.**
   - **Evidence.** Rev 3's (iii) was the only test that the warning fires. Rev 4 replaced it, and no other row of section 4 names `TuningEdgeWarning` (grep: lines 217, 218, 560 and 588 only). The `diagnostics.tuning()` row (line 535) names a test file but not what it checks. On the T75-a4 sample, the distance is about 4 SE, so the warning should stay silent there. Under M75-a4b the dose-unit distance is about 0.07, below 2, so the warning would fire. T75-a4 defines SE with the population `f_c(θ0)` for placing `θ0`. (iii) checks a reported value "on that sample", where the code can only use the estimated `f̂_c(θ_n)` and `n_r`.
   - **Remediation.** Add to T75-a4 (iii) that no `TuningEdgeWarning` is raised on the n = 2,000 sample, which M75-a4b also breaks. Add a case at `θ0 = b_0 + 1` SE, or an edge distance below 2, that asserts the warning fires and names the condition. State in 2.1's diagnostics paragraph, and in (iii), that the reported SE is the sample one, `√(q(1−q)/n_r)/f̂_c(θ_n)` with `f̂_c` of 2.1, and write the longhand with it.

5. **The atom variant of the T75-s1 panel has no rows at its declared atoms, and its tuned map would move an atom off the declared set.**
   - **Evidence.** `_fixed_panel` draws `panel_law.sample_continuous(300, 0)` (`tests/studies/longitudinal_mtp_common.py:106-117`). Its doses are truncated normals on `[0, 6]` (`truncated_draw`, 97-103, an inverse-CDF draw inside `(low, high)`), with node 1 centred at 2.5 to 3.1 (`mean1`). No row sits at 0 or 1, so declaring `dose_atoms` at 0 and 1 meets the shipped refusal of a declared atom with no row at risk (R-b2, `sequential.py:1245`, `policy.py:5199`). With mass placed there, a dose quantile of these doses lies near 2.5 to 3. Under `Shift(1.0)`, atom 1 then moves to 2, which is undeclared, so R-b3 refuses the draw. Rev 4 says only "with declared atoms at 0 and 1 for the atom kind" (line 408).
   - **Remediation.** Specify the atom panel. Either set a share of the tuned node's doses to 0 and 1 and choose a map whose atom images stay on declared atoms at the sample cap (the Q2A pattern: a cap with atom 0 moving onto 1 and atom 1 held, so `θ_n < 2` on every fold), or follow `_atom_node_two_fit` (`tests/unit/test_mtp_tuned_compositions.py:482-497`), which places the atom at an untuned node. State the share and the map, and have the test assert that R-b3 holds on the fixture's folds.

### Nits

1. Section 3 (line 371) keeps `regimen.py:1379` and says "`_tuned` stays for the tuner-only readers". After the replacements at 1375, 1435 and 1479, `_tuned` has no callers left: those three were its only readers (`git grep "_tuned(" 197a7f5c`). Delete it, or name the reader that keeps it.
2. `PolicySet.fold_policies`:
   - The entry under strata is unstated. Section 3 defines `None`, the in-sample map, or the `V` fold maps, while lines 378 and 527 say "including stratum maps under strata". State the entry for a stratified policy (one map per stratum, or `V` by `S` for T75-b2).
   - The `PolicySet` docstring says it "Holds arrays and no callables" (`policy.py:4219-4223`), and a fitted policy's returned `ModifiedPolicy` holds a user callable. Name the docstring change and the new Parameters entry.
   - The serialization cite is wrong: `tests/unit/test_serialization.py` has no round-trip of a tuned fit. The shipped tuned round-trip is `tests/unit/test_mtp_tuned_compositions.py:527`, a panel fit that carries no `PolicySet`. Name a new point round-trip of a fold-average tuned fit and a fitted fit that asserts `fold_policies` survives `dumps` and `loads`, and that the support check and the metadata check run on the loaded result.
3. T75-a8's fold-average case may not reach the fold preflight. For a fold-average target, the preflight at `tmle.py:5711` also checks the map at `θ_n` (`in_sample_policies` resolves every tuned cap, whatever its target; `_tuned_policies.py:626-654`). If `θ_n ≥ 1` on the chosen draw, R-b3 fires there, and the fold preflight at 6100-6110 is never exercised. Also assert `θ_n < 1` on that draw, so that the refusal comes from the fold map.

## Checks with no finding

- The regimen-level caller list against `git grep "declares_tuned\|tuned_maps(\|_tuned(" 197a7f5c -- src/cleverly`: every importer of `longitudinal.regimen.declares_tuned` is listed. `estimator.py:6359` (`_preflight_policies`, read by the band placebo, `refute.py:5206-5211`) would call `fit` on a placebo panel, but the frozen-map refusals rev 4 extends stop a fitted regimen first.
- The `plan_tuned_fits` fold-average one-fold refusal (`regimen.py:1496`) applies to a fitted regimen through `_regimen_target`.
- The point preview path: `_plan_policies` (`tmle.py:2454-2480`) is the only preview caller of `_tuned_policies` outside the fit, and 2781 and 2798 are already in the `declares_data_dependent` list.
- `PolicySet` construction: the new field defaults through `finish`'s `replace` (`_tuned_policies.py:483-493`), and `subset` keeps it.
- The population-target expected assignment: the stored `shifted` is the map at `θ_n` on every row (probe `shape.py` in review 3: `(120, 1)`), so the in-sample map in `fold_policies` reproduces it.
- The `shift+tuned+missing` answer: `_observation_reads` (`_simulated_confounding_request.py:1271-1323`) admits a declared covariate-only mechanism, and `_MISSING_OUTCOME_REFUSAL` (170) stands without one, as stated.
- The 4-SE placement, its A3 probability and M75-a4's power (table row minor 1).
- Q2 row and kernel notation (nits 1 and 2 of review 3).

Commands (scripts in `/tmp/claude-0/x75/review4/`):

```text
$ git -C /home/user/cleverly-beta-plans fetch origin main   (32dc18a9..1fe0206c)
$ git diff 32dc18a9 1fe0206c -- rows/X75/plan.md
$ .venv/bin/python -I a4.py   (Q2A, DoseQuantile, n = 2,000)
F(1) 0.7927081014480846 theta0 1.0710940954331545 q 0.8281030703658497 SE 0.017773523858285126 fc(theta0) 0.4746655554411651
P(theta_n at or below atom 1) exact binomial 3.090920104636467e-05 1-P 0.9999690907989537
all doses h 0.09659592338259053 (theta0-b0)/h 0.7359947805620104 K/h 3.150105826383743
non-atom doses h 0.09775438425353186 (theta0-b0)/h 0.7272727047082377 K/h 3.132702036865654
2 SE: P land 0.022365285504115182
$ .venv/bin/python -I sc.py   (fold-average tuned fit; 903, 915, 916, 918 changed as rev 4 says)
names ('a, fold average',) reference 0.0
DBG ... fitted_reference 'a, fold average' declared_reference 'a' key.value 'a, fold average' in fitted_names True
  with 917 kept:    CapabilityError continuous simulated_confounding found inconsistent structured policy metadata
  with 917 relaxed: ValueError tuple.index(x): x not in tuple   (line 954)
$ .venv/bin/python -I cols.py   (same fit: stored shifted column v against component_rows)
col 0 rows in fold 60 moved rows outside fold 15 moved total 27
col 1 rows in fold 60 moved rows outside fold 11 moved total 23
$ .venv/bin/python -I strata.py   (fixed Shift(0.5, cap=3.0), strata=("S",), binary Y, two folds)
estimates ['ey_policy[up half]', "ey_policy[up half][S='small']", "ey_policy[up half][S='large']"]
ey_policy[up half] OK / ey_policy[up half][S='small'] OK / ey_policy[up half][S='large'] OK
$ git grep -n "declares_tuned\|tuned_maps(\|_tuned(\|_regimen_target\|plan_tuned_fits\|resolve_tuned_plans" 197a7f5c -- src/cleverly
$ git show 197a7f5c:src/cleverly/longitudinal/regimen.py | sed -n '1340,1445p;1470,1545p'
$ git show 197a7f5c:src/cleverly/longitudinal/estimator.py | sed -n '1990,2025p;6325,6362p;7055,7090p;7460,7485p'
$ git show 197a7f5c:src/cleverly/estimators/tmle.py | sed -n '2240,2270p;2395,2485p;2760,2800p;5660,5715p;6094,6111p'
$ git show 197a7f5c:src/cleverly/estimators/_tuned_policies.py | sed -n '360,500p;545,575p;626,654p;700,800p'
$ git show 197a7f5c:src/cleverly/interventions/policy.py | sed -n '4215,4330p;4985,5014p'
$ git show 197a7f5c:src/cleverly/validation/refute.py | sed -n '2355,2395p;5195,5300p'
$ git show 197a7f5c:src/cleverly/sensitivity/_simulated_confounding_request.py | sed -n '160,200p;820,965p'
$ sed -n '97,117p;50,96p' tests/studies/longitudinal_mtp_common.py; sed -n '120,160p' tests/unit/test_mtp_route_operations.py
$ sed -n '479,540p' tests/unit/test_mtp_tuned_compositions.py; grep -n -i tuned tests/unit/test_serialization.py   (no match)
```

## Remediation in rev 5

The verdict is implement. Rev 5 folds in every minor and nit, so the implementation starts from a plan with no open item.

| finding | rev 5 change |
| --- | --- |
| minor 1 metadata name reads | section 3 and section 6: the declared names are mapped to the fit's labels at 915-917 and 954; the expected `shifted` applies each fold map to every row, one column per fold map and branch |
| minor 2 support check rows | each stored map is applied on every pooled row (`bands.pool`), as the fit checks it |
| minor 3 `unpreviewed` writer | `_plan_deferred`'s gate at 2258 moves to `declares_data_dependent` and names the fitted policy's deferred checks; the fitted branch at 2466 returns `(0, ())`, deferring the classifier fits and the other tuned policies' checks; `test_planned_fits_parity.py` follows |
| minor 4 warning test and SE | T75-a4 (iii) uses the sample SE `√(q(1−q)/n_r)/f̂_c(θ_n)` and asserts no warning; new (iv) asserts the warning at distance below 2; 2.1's diagnostic names the sample SE |
| minor 5 atom panel | the T75-s1 atom panel sets 15% of node 2's doses to each of 0 and 1, `Shift(1.0)` with a `q` whose sample and fold caps lie in `(1, 2)` on the fixed seed (asserted) |
| nit 1 `_tuned` | deleted |
| nit 2 `fold_policies` | the stratified entry, the `PolicySet` docstring change, and a new point round-trip test in `test_point_tuned_caps.py` |
| nit 3 T75-a8 | also asserts `θ_n < 1`, so the refusal comes from the fold map |
