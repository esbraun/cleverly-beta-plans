# RM39b inventory: primary loops migrated onto `fit_primary`

Branch: cleverly-tmle `claude/rm39b-2cuzj7` (groups D fd866f6, C a5fd284, A 64f48f9, B d7157d3 + 5dd87a9, merged at dbd8f27).

Kinds:

| kind | meaning | failed subject fit |
| --- | --- | --- |
| independent | the reference input is built from the draw (`reference_input`) | the reference still fits the replicate; the subject's failure is recorded and costs the subject's bound |
| dependent | the reference input carries values from the subject's fit | the reference loses the replicate through an induced `paired_input_missing` record, which counts against the subject's bound |
| rows only | no R reference, or no samples | the subject's failure is recorded |

Identity: `tests/canonical/python_phase_identity.py` against base 227cf50b at 2 replicates, head prefix 1. Every study below printed `identical`.

## Group A

| module (slug) | kind | reason |
| --- | --- | --- |
| canonical_tmle (canonical-tmle) | independent | raw draw |
| canonical_drtmle (canonical-drtmle) | dependent | reference reads fitted qn0, qn1, gn1 |
| canonical_known_mechanism (known-treatment-mechanism) | dependent | fitted initial Qbar |
| canonical_known_mechanism_drtmle | dependent | fitted qn0..qn2 |
| canonical_mar_tmle (mar-tmle) | independent | oracle `DiscreteLaw` nuisances |
| canonical_mar_drtmle (mar-drtmle) | independent | oracle law and `RANDOMIZATION` |
| canonical_mar_attributable | dependent | `reference_sample` reads the fit's nuisances |
| canonical_mar_natural_course | dependent | fitted qn and pin |
| canonical_mar_natural_course_cvtmle | dependent | stitched qn, pin, fold assignment |
| canonical_mar_arm_indexed_cvtmle | dependent | cross-fitted q, g, pi |
| canonical_stratified_drtmle | dependent | fitted qn0, qn1, gn1 |
| canonical_stratified_tmle | independent | raw draw plus truth row |
| canonical_weighted_tmle | independent | oracle Q and G |
| canonical_learned_weighted_tmle | independent | raw draw plus truth rows |
| canonical_cde_tmle | independent | oracle nuisances; key spans both scenarios |
| canonical_clustered_tmle | dependent | fold assignment from the fit (could become independent: the partition is declared and asserted) |

## Group B

| module (slug) | kind | reason |
| --- | --- | --- |
| multi_arm_common: canonical-multi-arm-tmle, canonical-multi-arm-ctmle-oat | independent | drawn frame plus `A_code` |
| multi_arm_common: canonical-multi-arm-ctmle-selector | rows only | no reference |
| canonical_multi_arm_drtmle | dependent | `qn*`/`gn*` from the fit |
| canonical_multi_arm_mar_drtmle | independent | oracle tables |
| canonical_ctmle_oat | independent | frame copy |
| canonical_ctmle_oat_per_arm | dependent | `q*`/`g*` from the fit |
| canonical_ctmle_selector | dependent | `selection_fold` from the fit |
| canonical_cvtmle | dependent | `fold` from the fit |
| canonical_cvtmle.fitted_rows: repeated-crossfit-tmle, fold-evaluated-cvtmle, clustered-unequal-cvtmle | rows only | no reference |
| fold_targeted_cvtmle | independent | folds stored in the draw |
| _learned_rule_law: learned-rule-cvtmle, learned-rule-cvtmle-boundary | rows only | no reference. RM39b supersedes RM30 rule L4 for recordable errors only; the study's own RuntimeErrors still stop the run |
| calibration_slope_warning, default_bands, omitted_variable_bound, canonical_full_refit_bootstrap | rows only | no reference |
| clustered_few_cluster_tmle | independent | sample and truths need no fit |

## Group C

| module | kind | reason |
| --- | --- | --- |
| canonical_ltmle, canonical_ltmle_survival, canonical_longitudinal_msm | independent | frame plus row index |
| canonical_ltmle_crossfit, canonical_ltmle_competing, canonical_ltmle_competing_crossfit, canonical_ltmle_survival_crossfit | dependent | fit's `folds.assignment` |
| categorical_longitudinal_common (both studies), canonical_stochastic_categorical_ltmle | dependent | fold assignment from the fit |
| weighted_longitudinal_common: weighted-ltmle / weighted-ltmle-crossfit | independent / dependent | ordinary: frame; cross-fit: fold assignment |
| clustered_crossfit_ltmle | dependent | grouped fold assignment |
| few_cluster_crossfit_ltmle | independent | frame only |
| canonical_crossfit_longitudinal_msm | dependent | fold assignment |
| canonical_longitudinal_mtp | dependent | folds, shifted values, node ratios |

## Group D

| module | kind | reason |
| --- | --- | --- |
| canonical_point_msm, canonical_shift_policies, canonical_stochastic_regimes, canonical_deterministic_regimes, canonical_incremental_interventions, canonical_stratified_incremental_msm, canonical_stratified_msm_identity | independent | drawn frame |
| canonical_point_survival, canonical_point_survival_policies | independent | key spans both scenarios; no `seed_of` (records say seed NA) |
| canonical_known_node_mechanisms | independent | frame plus row ids |
| canonical_point_survival_crossfit | rows only | no reference |
| canonical_policy_point_mtp | dependent | policy dose and ratio from `result.nuisance.policies` |

Property loops stay on `map_parallel`; they move in RM39b2.

## Added after the main merge (8b41dfd)

| module (slug) | kind | reason |
| --- | --- | --- |
| drtmle_one_wrong (drtmle-one-wrong, RM40b) | rows only | no reference; identical to main 63c09c7 at 2 replicates, with and without a forced failure |
| canonical_composite_drtmle | independent | omitted from the group tables above (review F11) |
