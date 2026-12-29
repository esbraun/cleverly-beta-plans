# Independent review of batch N

**Verdict: request changes.** The production repairs are narrowly scoped, and I found no unintended change to a numerical estimate or interval. I did reproduce a change to refusal precedence. I also found gaps in the evidence for three of the repairs, including two tests that pass under targeted faults.

| Severity | Count |
|---|---:|
| Blocker | 2 |
| Major | 3 |
| Minor | 2 |
| **Total** | **7** |

I reviewed `7a2fd5a9..927fc3be`, using the opening decision in `batch-n-plan.md` as controlling. X378 is assessed only for longitudinal fits. X366, X373 and X379 are excluded.

## Findings

### B1 — X365 — Two restricted-mean cases do not exercise the repaired path

**Blocker · High confidence**

`tests/unit/test_cumulative_bound_omission.py:780–786, 794–818`

**Input.** The new truncation fixture, `group_law(1500)`, `g_bounds=(0.2, 1.0)`, `restricted_horizons=[2]`, on both jackknife and replicate refit.

**Evidence.** The restricted mean selected for the test is `rmst_regimen[never @ t=2]`. Its complete risk-weight mapping is

```text
risk_regimen[never @ t=1]    -1.0    truncated_cumulative_plugin
```

There is no shown risk in that mean. This follows directly from the integration rule in `src/cleverly/longitudinal/estimator.py:3552–3569`. The terminal risk at time two has no weight.

I verified the mapping on the jackknife fit. I also replaced `_derived_refits` in memory with the direct calls to `shared_jackknife` and `shared_replicates` for precisely that restricted mean on the replicate-refit fit. The new test passed.

The mixed restricted **difference** in the same test does read a shown risk and a withheld risk. It can therefore make a mutation of the entire fit fail while the restricted-mean assertion itself remains insensitive to the repair.

The distinction matters for the requested twelve cases.

| Status | Jackknife mean | Jackknife contrast | Refit mean | Refit contrast |
|---|---|---|---|---|
| Truncated cumulative | **No mixed input** | Mixed | **No mixed input** | Mixed |
| Constant node | Mixed | Mixed | Mixed | Mixed |
| Out of range | Mixed | Mixed | Mixed | Mixed |

The two unavailable witnesses do establish that a wholly withheld mean returns a finite diagnostic. They do not establish that removing the repair breaks that mean.

**Smallest fix.** Keep the existing two-visit controls. Add a truncation fixture with a later integration horizon and a regimen whose positively weighted risks include both statuses. Require both kinds of input on the mean itself. Apply the direct-refit mutation separately to each selected mean and contrast.

### B2 — X377 — The balance-table gate passes with the affected visit deleted

**Blocker · High confidence**

`tests/unit/test_learner_assessment_longitudinal.py:1313–1329, 1333–1356`

**Input.** SDR, three categorical cells, the middle cell held exclusively by zero-weight rows, with the clustered nonuniform weights in `weightless_cell`.

**Evidence.** The test independently reconstructs the correct ratio at visit two. That is a useful check of `node_ratio`. Its sole assertion concerning `balance_components` is

```python
assert ll.balance_components(fit)
```

I intercepted that function in memory and removed **every visit-two row** from its return value. The original names were

```text
natural t=1
natural t=2
dose up t=1
dose up t=2
```

The test passed with only the two visit-one rows, both before and after serialization.

The censored, multiple-categorical-component test checks `node_ratio` directly and never inspects the resulting balance table. Consequently, neither test establishes that the corrected factor reaches the requested balance output on that input.

**Smallest fix.** Assert the ordered balance-row keys. Select the visit-two rows, check their row masks, and compare their actual ratio arrays against the independent column-index calculation already in the test. Include the censored fixture. Keep a mutation that removes or substitutes the affected row.

### M1 — X378 — The collision check changes the first refusal

**Major · High confidence**

`src/cleverly/longitudinal/regimen.py:1510–1522`  
`src/cleverly/longitudinal/estimator.py:9769–9772, 12683–12716`

**Input.** `lawq.sample(600, 11)`, the fitted regimen from `test_fitted_policy.py`, a fixed zero-shift regimen named `fitted, fold average`, three folds and `n_bootstrap=10`.

**Evidence.** I ran the same `_planned_fits` call in separate interpreters against the two worktrees, checking `cleverly.__file__` in each.

| Checkout | First refusal |
|---|---|
| `7a2fd5a9` | `CapabilityError` — the fold-average target refuses full-refit bootstrap |
| `927fc3be` | `DataError` — both regimens report as `fitted, fold average` |

The old composition check runs immediately after `_check_tuned_declarations`. Raising from inside that helper now precedes it. The same ordering issue applies by inspection to the fold-average MSM check and potentially to the validation-mass check immediately following it.

Raw duplicate declarations, invalid target mixtures and the one-fold refusal still precede the new check. The regression concerns declarations that are invalid on more than one axis.

**Smallest fix.** Collect the final names during declaration validation. Perform the collision refusal after the existing applicable composition and validation-mass refusals, before resolution, training or preview planning. Preserve the corresponding prior order in `_preflight_policies`. Add combined-invalidity tests in preview and fit.

### M2 — X363 — Refit tests do not establish preservation of the sparse reason

**Major · High confidence**

`tests/unit/test_cluster_jackknife.py:246–250`  
`tests/unit/test_replicate_weights_longitudinal.py:255–258, 296–300`  
`tests/unit/test_ltmle_bootstrap.py:840–845`  
`tests/unit/test_bootstrap_fast_path.py:152–154`

**Input.** A refitted estimate and its component both marked experimental, with different reasons, or a retained copy missing F44 while retaining another experimental reason.

**Evidence.** The new jackknife, survey and bootstrap assertions compare only `support.label`. A missing sparse reason, a reason copied from the opposite arm, and a stale sparse count can all survive that comparison.

This is a real distinction on the chosen fixtures. I ran the seven-PSU JK1 refit from `test_t24_jk1_refits_are_the_delete_one_psu_refits`. Both components had experimental support with empty evidence. Their corresponding reported levels had experimental support with `('F28',)`. Both new comparisons passed.

That difference is not itself proof of an X363 production defect. The levels received a refit-specific status, and the plan preserves independent component records. It demonstrates that the gate cannot distinguish the condition under review.

The fast-bootstrap addition compares the two parents' top-level support lists. It does not inspect their components. The pre-existing numerical draw comparison remains useful.

There is also no new sparse-component assertion on the failed-replicate fixture at `test_replicate_weights_longitudinal.py:327–345`, and no new dense SDR component control.

**Smallest fix.** Use a sparse and a dense side on the admitted refit paths. Assert component names, the presence and provenance of F44, and preservation of any independently justified evidence. Compare full records where the prior records matched. Include a failed refit and a dense SDR control. Avoid requiring unrelated refit-specific statuses to be identical.

### M3 — X368 — The trial comparison can pass after a writer discards readings or mutates the captured configuration

**Major · High confidence**

`tests/unit/_refuter_configuration.py:17–44`

**Input.** Any of the five trial writers returning only part of its readings, or deleting a configuration field in place before encoding it.

**Evidence.** `capture` saves a reference to the object returned by `trial_readings`. The expected configuration is subsequently read from that same object, after `_replicate` finishes.

Two faults escape the intended independent comparison.

- Returning one correctly encoded reading and dropping the remaining readings satisfies `assert rows` and every iteration of the checking loop.
- Removing another configuration field in place from the trial's mapping before encoding removes it from the expected object too. The explicit `uncounted_models` check protects that particular field, but the other fields have no independent snapshot.

The reading comparison also indexes by each emitted row's own name. It cannot establish completeness or multiplicity of the emitted rows.

The shared encoder itself is correct for the configuration values examined. This finding concerns the promised evidence that the writers preserve each field and reading.

**Smallest fix.** Snapshot the configurations and readings inside `capture` before returning the trial to the writer. Derive the expected reading keys and multiplicities independently from the selected cell, trial and stream, including sampled partners and the continuous-survival laws. Compare the complete collection before checking individual values.

### m1 — X377 — The expected-count assertion recomputes an identity

**Minor · High confidence**

`tests/unit/test_weight_calibration_longitudinal.py:954–973`

**Input.** A mixed visit with a weightless categorical cell where the calibration member computes or reports an incorrect expected count.

**Evidence.** The preceding assertions already establish

```python
s == scores[:, column]
w == result.data.weights[rows]
```

The next assertion compares `sum(w * s)` against the sum of those same arrays. It runs before the original member builder is called. A fault in that builder's expected count cannot affect the assertion.

The indicator, probability and weight checks are valuable. The final set of seen columns also detects omitted columns, although it cannot detect duplicate members.

**Smallest fix.** Read the expected count from the constructed member or resulting calibration table and compare it against the independent weighted sum. Verify the ordered member keys and their multiplicity.

### m2 — X363 — The independent-reason test accepts the wrong added evidence

**Minor · High confidence**

`tests/unit/test_arm_leverage_compositions.py:1055–1076`

**Input.** The synthetic component with `reason="Independent reason."`, combined with a sparse count of one.

**Evidence.** The test requires the old reason to remain and the new evidence tuple to be truthy. A mutation adding an unrelated evidence identifier or the sparse note for another level would satisfy those assertions.

The test does catch wholesale replacement of the independent record. It does not establish the identity of the added condition.

**Smallest fix.** Require the sparse status's actual `reopened_by` identifier, the relevant count and the preserved independent condition. Compare the dense component's complete record as the test already does.

## Production-code review

### X363 — Component support, retained draws and replay

The principal implementation is sound.

- `longitudinal/estimator.py:2281–2317` updates components by their own names. It preserves missing names and component order. Matching prior records take the completed level support.
- Differing records follow the independent-reason branch. The code computes a sparse addition from the corresponding level's count rather than copying the parent's support.
- `:2320–2349` records changed component support by contrast name and position. `_own_estimates` restores those records, including the second component after restoring the first.
- `:5525–5542` applies the component pass after the fit's sparse-history labelling.
- `:15783–15829` obtains the draw's original records before `_with_support_of`, recomputes replay labels and applies the component pass after the fitted-bound reason override.
- `:15875–15885` keeps the repeated median separate. Individual repeated replays do not synthesize median components.

The implementation changes component support through `replace`. It leaves component inference, design status, curves, bounded means and variance inputs alone. I found no change to the global `carry_support` contract.

An important qualification is that an already experimental retained draw need not acquire every reason on the final report. That is intentional under the plan. Its component follows the draw level it actually has.

I checked `make_longitudinal(n=140, seed=17)` with the truncation test's settings, including an in-memory serialization round trip. At the fitted default bound, the `never` component acquired F44. At `(0.25, 1.0)` it lost F44. The retained draw's already experimental level and component remained consistent with one another.

I also compared the base and patched versions of this fixture in separate interpreters. The ordered names, point estimates, standard errors where available, diagnostic errors, available intervals, statuses, top-level support and influence-curve bytes agreed for the fit, retained draw and alternate-bound replay. The warning category and text agreed. The identified fitted component evidence changed as intended.

**Remaining limitation.** The refit evidence in M2 is insufficient for a universal claim covering every independent support condition, failed draw and survey design.

### X365 — Diagnostic coverage

Commit `5ba5201bb` changes only

- `tests/unit/test_cumulative_bound_omission.py`
- `tests/unit/test_event_free_node.py`

Nothing under `src` changed for this row.

Extracting `_event_frame` preserves the former random-generation sequence. The tests obtain the statuses from fitted data and estimator options. They do not assign statuses artificially.

I verified the out-of-range replicate-refit boundary fixture. Its control mean genuinely combines withheld risks at times one and two with a shown risk at time three. The difference also includes shown treated risks.

The new `_withheld_diagnostic` is stronger than the old status-and-positive-error check. It additionally requires absence of supplied inference and refusal of `.ci`. The boundary tests require a joint record for the two shown treated risks unconditionally.

The production fallback remains in `inference/results.py:629–651`. It bypasses the inappropriate mixed jackknife requirement and clears partial survey covariance on local copies. `reads_refits`, `design_status` and the failed-refit rules remain untouched.

**Conclusion.** Twelve natural diagnostic returns are covered in the sense of producing the requested outputs. The stronger claim that all twelve individually fail without the repair is false for the two truncated restricted means. See B1.

### X368 — Configuration JSON and checkpoints

All five writers route their fit configurations through `tests/studies/evidence/replication.py:133–145`.

| Writer | Encoding site |
|---|---|
| Point | `refuter_calibration_point_properties.py:149` |
| Longitudinal | `refuter_calibration_longitudinal_properties.py:149` |
| Band | `refuter_calibration_band_properties.py:149` |
| Continuous survival | `refuter_calibration_continuous_survival_properties.py:186` |
| Sampled | `refuter_sampled_properties.py:243` |

The shared encoder uses `json.dumps(..., sort_keys=True, default=encode)`. Both mutable and immutable sets become sorted lists, including when nested in otherwise JSON-serializable containers. Unsupported objects raise `TypeError`. The continuous-survival payload retains the law.

The sorting assumes mutually orderable set elements, which holds for the model-name sets in scope.

**Generation isolation is operational.** The reader does not attach a generation identifier to its rows. It checks consistency within each cell, or each estimand and law. Mixing old and new configurations in a common cell causes a mismatch when the added field differs. Separate cells or laws do not establish that the whole table came from one generation.

The checkpoint identity at `replication.py:297–309, 628–650` still contains implementation, label, cell and replicate without a configuration generation. Reusing a checkpoint root can therefore mix generations. The new docstring correctly requires fresh roots and one run per aggregation. That matches the plan's explicit decision to keep checkpoint identity unchanged.

I compared the Git tree IDs for `tests/canonical` directly. Both commits have the identical tree:

```text
a2d49963e14268a6ad7d4f2d00de0d21e6a1003c
```

No committed canonical artifact changed. I found no change to designs, seeds, thresholds or study decisions.

### X377 — Mixed categorical cells and moments

The production change matches the fitting path.

`longitudinal/sequential.py:1945–1949, 1997–2005` distinguishes the full risk mask from the rows used to train the learner. The full risk mask reaches `_mixed_node_density`. `_mixed_node_inputs` constructs the layout using zero-filled node values. `interventions/joint_density.py:488–513` extracts categorical columns in component order and sorts the observed integer tuples.

`validation/_learner_longitudinal.py:756–782` now reconstructs that same cell ordering using uncensored and event-free rows at the preceding visit. Positive weight no longer determines which columns exist.

The positive-weight mask remains in `_at_risk` at `:518–522`. It is still used by `node_ratio`, `balance_components` and `_weight_longitudinal._mixed_members`. The classifier and genuine single-cell omission paths remain in place.

This is the correct distinction for zero-weight observations, multiple categorical parts and later visits with censoring or missing follow-up. The lookup does not reevaluate a policy or construct new branches.

I found no change to fitted numerators, treatment mechanisms, cluster handling or point-estimator balance code. The shared reader's change is confined to mixed density nodes whose risk-set cell enumeration previously differed.

The direct ratio witnesses are strong. They independently select the fitted column on positive-weight rows, including a weightless middle cell. The table and expected-count evidence needs the corrections in B2 and m1.

### X378 — Final longitudinal declaration names

The final-label algorithm uses the same `_regimen_target` and `FOLD_AVERAGE_SUFFIX` as resolution. It includes ordinary regimens before their `continue`, population targets retain their names, and the owner map checks the complete ordered declaration list.

The check covers fitted nodes, quantile caps, learner-backed caps, joint tuned components and static companions. Both `_preflight` and `_preflight_policies` reach it on data-dependent declarations. The collision check precedes policy resolution and learner fitting.

I found no evidence of a false refusal for a distinct ordinary name containing the suffix as part of a longer string. Explicit reference resolution remains in its original place.

The new tests cover both declaration orders on LTMLE and SDR in preview and fit. The training sentinels provide meaningful protection. The accepted censored reference control checks stored mechanism labels, estimate names, balance names and policy-call counts across serialization.

The issue is refusal precedence on multiply invalid inputs, described in M1. No point-estimator or stratified working-model naming code changed, as required by the opening decision.

## Assertion audit

### Existing assertions that became weaker

I found **no existing direct assertion that was removed without an equivalent or stronger replacement**.

The formerly selected truncation pair changes from the first dynamically found withheld/shown pair to explicit risk names. The new test verifies membership and the shown status, then applies the stronger diagnostic helper. The old conditional joint-record assertion remains conditional on that fixture. The new boundary cases separately supply unconditional joint-record checks.

Extracting fixture construction into `_event_frame` and generalizing `mixed_fit` preserve their existing defaults.

### New assertions that can pass with wrong behaviour

| File and line | Wrong behaviour that escapes |
|---|---|
| `test_cumulative_bound_omission.py:783–786` | The selected mean has no shown contributor. The mixed-input requirement applies only to the difference. |
| `test_cumulative_bound_omission.py:895` | A non-null covariance can have the wrong entries. This is a presence check, not a numerical equivalence check. |
| `test_learner_assessment_longitudinal.py:1329` | The affected balance rows can disappear entirely. Demonstrated in memory. |
| `test_weight_calibration_longitudinal.py:968–973` | Incorrect computed expected counts or duplicated calibration members. |
| `_refuter_configuration.py:17–44` | Missing readings, duplicated readings or in-place loss of configuration fields. |
| `_refuter_configuration.py:69–83` | Duplicate output rows can survive the set comparisons. |
| `test_arm_leverage_compositions.py:1074–1075` | An unrelated evidence identifier can satisfy the independent-reason assertion. |
| `test_cluster_jackknife.py:246–250`, `test_replicate_weights_longitudinal.py:255–258, 296–300`, `test_ltmle_bootstrap.py:840–845` | Experimental labels agree while the sparse evidence or its reason is wrong. |
| `test_bootstrap_fast_path.py:152–154` | Both parents can have incorrect nested support while their top-level support lists agree. |
| `test_ltmle_bootstrap.py:853–873` | Dropping some contrasts can leave both labels represented. The test checks the copies it encounters without independently establishing the complete expected component census. |
| `test_longitudinal_truncation_refit.py:583, 1554` | Evidence-only or label-only comparisons do not establish the complete reason text. Other assertions in the same tests provide stronger component-to-level and restoration checks. |
| `test_fitted_policy.py:1175–1176` | A refusal mentioning both raw labels can pass without identifying both declaration positions. The new test also lacks a competing-refusal control. |

The most consequential cases are the demonstrated false passes in B1 and B2. The remaining observations describe the limits of particular assertions. Several have complementary protection elsewhere.

## Documentation and docstrings

The updated descriptions generally match the implementation.

- `inference/influence.py:2421–2425` correctly describes component support separately from the MOVER interval construction.
- `longitudinal/estimator.py:2254–2259, 5508–5509, 15844–15847` describes the restoration records, single-draw propagation and component-free median accurately.
- `validation/_learner_longitudinal.py:746–755, 1406–1412` and `docs/technical-reference/validation-methods.md:5102–5106` correctly distinguish fitted cell enumeration from positive-weight moments.
- `docs/user-guide/longitudinal-plans.md:215–225` accurately describes the longitudinal collision and gives a distinct alternative. Its mixed-node statement applies to the density route specified there.
- `tests/studies/evidence/replication.py:133–138` correctly identifies the fresh checkpoint and output directory requirement. Readers should understand this as a condition of safe regeneration, since the checkpoint key does not enforce it.

The sparse-history description should continue to be understood subject to the existing withholding, independent-reason and retained-draw rules. A retained experimental draw can legitimately have a different reason from the final report.

## What was sound

- The five commits have the intended production and test boundaries.
- X365 is tests only.
- X363 preserves the numerical inputs of estimates and contrasts in the implementation reviewed and in the paired fit and replay I checked.
- X368 repairs all five writers without changing the library's immutable configuration type or committed canonical artifacts.
- X377 uses the fitting population for categorical column enumeration and retains positive weights for moments.
- X378 compares the final longitudinal labels in both declaration orders before fitting the policies.
- The deliberate exclusions, including the narrower scope of X378, were respected.

## What I could not establish

I did not run a suite, sweep, study, canonical regeneration or filesystem-based serialization test. I used short, read-only scripts and individual test functions, with in-memory serialization and mutations.

The historical pre-repair source blob for `dd90e3d4` was unavailable locally. I inspected the current helper and used the direct shared-record calls described by the plan for the targeted mutation. I could not perform a literal historical-source reversal.

I did not independently execute every combination of the twelve diagnostic cases, all five writer trials, every refit design, or the complete frozen balance-table comparison against base. The paired numerical comparison was limited to the specified 140-row longitudinal witness. Consequently, I cannot certify universal bitwise neutrality across all fits, warnings, bands, covariance records and balance tables.

The requested changes above are supported by the inspected code, concrete fixture inputs and targeted executions. They do not depend on the builders' account.