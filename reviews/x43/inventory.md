# X43 inventory: binary assumptions on incremental paths (cleverly-tmle cc34e6b7)

Paths relative to src/cleverly/. Collected by a read-only survey agent, 2026-10-16.

## Structural facts
- Point mechanism is already (n, K): `estimators/_nuisance.py:146-170`, fitted by `cross_fit_companion(task="classification", classes=arms)` :1357-1372; known: `KnownPropensity` :1323.
- Longitudinal `Mechanism.treatment_observed[t-1]` is (n, K_t): `longitudinal/sequential.py:1465-1515` (`_categorical_node`), known :1044, mixed :1074.
- Already arm-generic: `IPSISet.values/weights/observed/subset`; `fluctuation/submodel.py:638-760` (`_tilt_weights`, `ipsi_submodel`); `ipsi_means` mixture and residual term; `stratify_columns` :1548; `Plan.policy` densities.

## Binary sites
1. `interventions/incremental.py`: `refuse_multi_arm_tilt` :97-126 (callers tmle.py:177/:3211, evaluate :329); `multi_arm_tilt_refusal` :129-166; `Incremental` scalar delta :169-206; `IPSISet` propensity (n,) check :271-282, `derivative` (n,R); `evaluate` reads column 1 :347; `at` (n,) :359-390; `_tilt` :488-520; `blip_weight` :444-456; `IncrementalSupport` guaranteed/min_propensity :524-605, :655-656; module docstring :1-86.
2. `fluctuation/mechanism.py`: `ipsi_mechanism_covariate` blip arms[1]-arms[0] :209-223; `mechanism_score` :246-264 (flattened); `apply_mechanism_tilt` :313-336; `solve_mechanism` :339-403 logistic only; `solve_bounded_mechanism` :406-573 (not used by ipsi); `solve_armwise_bounded_mechanism` :576-651 is one-vs-rest unnormalised, DR-TMLE only (targeting.py:1429, :2473; reduced.py).
3. `estimators/targeting.py:787-897` `solve_with_mechanism` (:841-846 covariate, :859-861 solve, :863-864 retilt, :874-879 score).
4. `inference/influence.py:1912-2005` `ipsi_means`: :1991 blip, :1992 A - g, :1998-2000 mechanism term.
5. `estimators/_nuisance.py:593-603` `retilted`; :1341-1387 evaluate calls (pass (n,K) already).
6. `estimators/tmle.py`: :1093-1108 g_bounds refusal text binary; :3194-3224 `_check_incremental`; :4500-4547 `_solve_mechanism` (stratify_columns :4531).
7. `estimators/_strata.py:115-187` absent-arm refusal (binary separation rationale).
8. `targets/builtin.py:740-762` `requires_binary_treatment=True` on ey_ipsi/ate_ipsi; `_IPSI_ID` :190-205 text; gate `targets/base.py:336-338`.
9. `sensitivity/_simulated_confounding_incremental.py`: :51-64 `natural_incremental_means` (delta == 1.0), :108 shape (n, 2), :122-125 compares derivative/propensity; `_simulated_confounding_request.py:1258` binary family only (no categorical family exists).
10. `longitudinal/ipsi.py`: `tilt_propensities` :131-132 column 1; `_weights` :191-193; `_recursion` mechanism term :288-296; docstring :1-49.
11. `longitudinal/regimen.py`: `Plan.tilt_deltas` scalar :627-701; `with_tilts` :703-732; `_resolve_plan` :1010-1019; `refuse_multi_arm_tilt_node` :1053-1080 (pinned by tests/unit/test_longitudinal_mixed_node.py:535); mixed/continuous refusals :1207-1213 keep.
12. `longitudinal/estimator.py:3965-3969` known-mechanism LTMLE reads column 1; `IPSI` class :5383-5625.
13. `validation/longitudinal.py:697-722` `_ipsi_node_row` binary.

## Tests pinning the refusal
tests/unit/test_incremental.py:194, test_ipsi_fit.py:143, test_ipsi_e2e.py:196-217, test_longitudinal_mixed_node.py:535.

## Docs
roadmap.md:129, :622-640; technical-reference/scope-and-refusals.md:545, :552, :559; point-treatment-tmle.md:1134-1187; longitudinal-tmle.md:1393-1415; user-guide/estimands.md:171-175, :306-317; user-guide/longitudinal.md:680-737; api/interventions.md:30-46; method-evidence/incremental-*.md; natural-extension-verdicts.md; architecture-invariants.md.
