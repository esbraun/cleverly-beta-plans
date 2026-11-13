# X70 part (c) implementation review

Branch `x70-part-c`, commits f7f8cb6..8a91b91 on base 0e614cf. Reviewer runs used `PYTHONPATH=/home/user/x70-c/src`, `OMP_NUM_THREADS=1`, 4 workers.

## Test counts

| file | collected | result |
| --- | --- | --- |
| test_hazard_mtp.py | 41 | pass |
| test_hazard_refusals.py | 48 | pass |
| test_hazard_node_bounds.py | 39 | pass |
| test_survival_ctmle.py | 68 | pass |
| test_longitudinal_mixed_node.py | 67 | pass |
| total, one run | 263 | 263 passed |

No-movement extras: test_hazard_msm, block_pin, empty/full cells, pooled, targeting_rules, survival_mutations, survival_law, survival_drtmle, separable*, survival_monotone gave 324 passed. Docs links, prose, refusal codes, roadmap layout, support rows and documentation API gave 5,164 passed.

## 1. Estimand and EIF: correct

- **ω.** `mtp_inputs` (hazard.py:1527-1532) sets ω = w·numerator/cumulative, using the plan's own cumulative. `_run_hazard` evaluates the mechanism at the MTP plan only (estimator.py:3618-3627). Level cumulatives are read only for the categorical cells.
- **Covariate κ.** In the weighted walk, `direction` drops q and `inverse` (hazard.py:1800-1805). `walk_loss` (1859-1865) and `_newton` (2129) weight by ω. `_score_parts` keeps r/G in `inverse` and sets `q_observed = 1`, so the score is P_n Σ ω κ R(dN − λ).
- **One walk per regimen.** The split at estimator.py:3587-3650 gives each MTP regimen its own walk, and the remaining regimens recurse into the shipped walk.
- **Plug-in.** `state.mixture(q)` mixes the branches: q = [0, p_b] on slots, and the per-unit policy carry on levels.
- **IC.** `influence` (hazard.py:1718-1746) computes (terms + plug − level)·w.
- **Iterative.** The secant step reads the weighted scores, and the `_newton` fallback reads ω.

I checked the whole chain independently. With saturated hazard learners and the true mechanism on the exact grid laws, the hazard IC equals the iterated-mean IC (which is the EIF at the truth) row by row, to 2.7e-15. This holds for categorical, continuous and mixed nodes, for "up" and the randomizer, and for contrasts against another MTP walk and against a static arm on the shared walk. The SEs are identical. The suite does not contain this check (finding M3).

## 2. Witnesses

The exact witnesses are strong. They cover: censoring with G ≠ 1; both ratio routes, with the ratio's range above 0.1 so the check is not a tautology; the randomizer, with a first-branch mutation; the mixed splice, with a mutation; per-regimen walks, with a shared-weight mutation; held empty cells at all three node kinds; competing causes; and cross-fitting against a manual refit. I ran two deliberate mutations in a scratch copy:

- `loss_weight = ratio` (w dropped, hazard.py:1532): **41/41 still pass**. A weighted exact fit also stays exact under this mutation, because the scores carry w through `inputs.weights`. The w factor in ω is read only by the loss routes: walk step acceptance, `_newton`, and the step-bound search.
- Slot `full` forced to zero (hazard.py:645): **41/41 still pass**. No law has a full cell.

## 3. Refusals

- H16, H19, H20, H24 and H25 each have exact text, `api_redirection`, and no roadmap entry.
- All but H25 are raised before any learner (`_refusing()`). H25 is raised before targeting.
- H7 and H11 are removed from the code, from the H-table, from architecture-invariants.md:765-768, and from the X70 tracking sentence. Their tests become fit tests.
- Allow-lists `_DISPATCHING` and `_LEVEL_READERS` are byte-identical to base.
- H1 still fires before the regimen loop.
- `SurvivalCTMLE` and `SurvivalDRTMLE` on categorical, continuous and mixed MTPs give the same refusal text at base and head.
- `ratio_trim` stays refused, and `markov_order=` is not an `LTMLE` keyword.
- No silent change of estimand found.

## 4. No movement

- Gate: base 0e614cf, head faf08c4. Both `meta.json` files record their heads, the compare is `--rtol 0` without `--same-source`, and 458 rows are equal, exit 0.
- The slug list matches the plan's grep. My broader grep for `survival_model`, `hazard_pooling` and `"hazard"` finds no further registered study.
- hazard-msm is unregistered at base and head, so it cannot be replayed. test_hazard_msm.py passes instead.
- The commits after faf08c4 change only formatting and a docstring.
- No behaviour changed outside (c).

## Findings

**M1 (major). An all-continuous vector node crashes.** `treatment=[["D1","D2"]]` with both components continuous and a `JointPolicy` raises `ValueError: cannot reshape array of size 0` in `mtp_slots` (hazard.py:1432-1435), after the mechanism learners have run. Before this branch, H11 refused this design. The iterated-mean fit takes it.
*Fix:* when `labelled` is empty, set `keys` to zeros and `n_keys = 1`. With that patch in a scratch copy, the hazard fit runs and equals the iterated-mean psi to 1e-15. Add a test.

**M2 (major). No witness with w ≠ 1.** The grid laws replicate rows, so w = 1 everywhere. Section 4 of the plan specifies weighted law-as-data. The mutation above survives.
*Fix:* parametrize `test_the_loss_is_weighted_by_omega` and one exact witness on the deduplicated law with `weights=` (probe: exact to 9e-11 on both algorithms). The derivative identity with w ≠ 1 catches the mutation.

**M3 (major). No influence-curve witness.** No test reads `influence_curves` or `std_error` of a policy fit.
*Fix:* commit the saturated-learner comparison above: the hazard IC equals the iterated-mean IC within 1e-12, for a single MTP, an MTP-vs-MTP contrast and an MTP-vs-static contrast. Add a mutation that drops the plug-in term.

**M4 (major). The user guide is now false.** docs/user-guide/survival.md:302 says the hazard model needs "one categorical treatment". Lines 351-352 say it refuses "a continuous treatment, and a modified treatment policy". Section 6 of the plan also asks for a survival-guide section.
*Fix:* rewrite both statements in plain words, say the policy fit is experimental, link the new technical subsection, and run the prose procedure.

**m1 (minor). No witness for the slot full-cell hold.** The mutation survives.
*Fix:* add a continuous law with a node where every follower at risk has an event, and assert the hold.

**m2 (minor). Mixed policy that moves the categorical component.** Such a policy gives shifted slots a key different from the observed one. No test covers it.
*Fix:* add a `JointPolicy` that sets `F`. The exact witness plus the key assertion are enough.

**m3 (minor). Untested settings.** See section 5 below.

**m4 (minor). Gate provenance.** The PR should record that the gate ran at faf08c4 and that the later commits are formatting and a docstring.

**m5 (minor). Record the deviations in a plan revision.** Accept all seven:
1. Level state at a categorical node: the math is identical, and both the exact and the IC checks agree.
2. H20 before the companion check: documented in scope-and-refusals.md.
3. Mixed node on one node only: a held vector is not declarable.
4. Exact grid law in place of the statistical witness: the shipped density code runs through `exact_bins`. The study must still carry a genuinely continuous density cell, and the sign-reversed classifier mutation becomes redundant given the exact classifier witness.
5. Cap of 1,500 steps on the mutation walk.
6. No support row: fits read `experimental` (verified, nearest row G18), and a row belongs with the study.
7. hazard-msm unregistered at base and head.

**n1 (nit).** `isinstance(regimen, DynamicRegimen)` at hazard.py:3354 is redundant, because `declares_tuned` checks it.

**n2 (nit).** `mtp_inputs` builds `inverse` through `hazard_inputs` and then discards it (hazard.py:1534-1536).

**n3 (nit).** H24 is built inline (pooled_hazards.py:100-109). H16, H19, H20 and H25 each have a named refusal function. Add one for H24 to match.

## 5. Untested settings

I probed each one on the exact laws, categorical and continuous:

| setting | probe result |
| --- | --- |
| `node_bounds=` | exact to 7e-11 on both algorithms, including a positive floor |
| `iterate="best"` | exact on both algorithms |
| `stopping="scaled_var"` | runs, and stops early as designed |
| clusters (`id=`) | point estimate unchanged; SE grows by about √2 for paired duplicate rows, as expected |
| `step_bound=0.5` | categorical converges; continuous reports `converged=False` at error 2.5e-9 |

None of these needs a refusal. Test them before merge:

- One parametrized exact test covering `node_bounds` (including a slot-keyed excluded cell), `iterate="best"` and `step_bound`.
- Investigate the continuous `step_bound` case: either raise `max_iter` or explain it.
- A `scaled_var` test that checks the rule is met.
- A cluster check that the SE equals the cluster-summed IC.
- Then drop "no test checks them" from the settings row of longitudinal-tmle.md.

## 6. Code quality

- `_target` is shared cleanly by `target_regimens` and `target_mtp`, so it does not duplicate the (d) paths.
- No dead code beyond n2.
- The numpydoc API checks pass, and `MTPSlots` documents its fields under Parameters.
- No allow-list edits.

## 7. Docs

- The contract, evidence and refusal rows match the code, including the check order and H25 "before any targeting".
- Links and anchors pass.
- The roadmap says the part (c) rows stay `experimental` until the study passes.
- The only false text is M4.

## Verdict

**fix then merge.** Fix M1 to M4 and m3 before merge. m1, m2, m4, m5 and the nits can land in the same pass.
