"""Run from the library root with the evidence folder as argument."""
from pathlib import Path
import sys,re
from tests.tiers import tier_of
out=Path(sys.argv[1])
calls=re.compile(r'\b(?:DoseResponse(?:TMLE|Curve)?|fit_conditional_density|ConditionalDensity|MixedDensity|preflight_conditional_densities|plan_conditional_density|density_fit_memory|_density_checks|_table_free_density|_table_at|joint_density_inputs|branch_ratio|mixed_ratio|refined_bins|msm_rule|dose_response_preflight|positive_rows|fit_mixed_density|plan_mixed_density|_node_pass|_density_bytes|fit_nuisances|plan_nuisances|evaluate_joint_density|plan_joint_density|preflight_mechanism_support|_continuous_node_ratios|_mixed_node_density|_density_numerator|refuse_unsupported_doses|preflight_point_policies|preflight_vector_policies|plan_vector_treatment|build_submodel|_vector_density_setup|_continuous_components|_refuse_unaffordable|_CellRows|check_policy_support|_resolved_ratio|Shift|JointPolicy|continuous_treatment|density_bins|PooledHazardLogistic)\b|ratio=.*density|MSM[.].*doses|treatment_kind=.*continuous|reviewed functions|memory_guard')
priority='dose_response dose_response_tiles dose_response_assessment dose_response_study density_bins_consistency density_reconstruction density density_long_design vector_density_route vector_density_mutations mtp_atoms mtp_component_atoms continuous_msm_integral continuous_msm_weighted_fluctuation point_memory_guard baseline_memory_guard longitudinal_memory_guard mtp_route_operations positive_weight_nodes two_phase longitudinal_mtp_censored longitudinal_mixed_node point_density_learner_support pooled_hazard mtp_tuned_caps'.split()
groups={k:[] for k in ['primary','static','more','deferred']}
for directory in ('unit','e2e','integration'):
    for p in sorted(Path('tests',directory).rglob('test_*.py')):
        s=p.read_text()
        name=p.stem[5:]
        if name not in priority and not calls.search(s): continue
        if tier_of(p)=='static': key='static'
        elif name in priority:key='primary'
        elif tier_of(p)=='once' or re.search(r'tests[.]studies|tests[.]canonical|395_?701|935_?201|39_?638_?40[23]|40_?827_?031|41_?263_?017',s): key='deferred'
        else:key='more'
        groups[key].append(str(p))
for k,paths in groups.items():
    print(k,len(paths))
    (out/(k+'.txt')).write_text(''.join(p+'\n' for p in paths))
