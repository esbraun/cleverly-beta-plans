"""Search tests by symbol, builder and fit, and reduce to the nearest routes."""
import re
from pathlib import Path
here=Path(__file__).resolve().parent
symbols=r'constant_node_plugin|constant_arm_cell_plugin|constant_last_outcome|constant_levels|_parameter_status\(|stacked_gcomp_curve|_arms_read_by_code|_msm_estimates|_policy_estimates|_project_fits|_refit_bound|_warn_parameter_statuses|constant_node_parameters|_row_support|_warn_level_hits|_identity_maps|_observed_course|BOUNDARY_NODE_OUT_OF_REACH'
routes=r'LTMLE|SDR|IPSI|TMLE|SequentialGComputation|SequentialIPW|AdaptiveIPTW|RegimenFit|_estimates_for|_replicate_refit|_jackknife|_fit_draw|_targets\(|_estimates\(|_Reported|node_variance|reported_inference'
nearest=r'^(constant_|hazard_walk_blocks|longitudinal_learned_regimen|longitudinal_msm|ltmle_bootstrap|adaptive_iptw_regimes|regimes|regime_strata|sequential_baselines|separable_effects|longitudinal_policy|sdr_repeated|longitudinal_sdr|ipsi_fit|learned_rule_(contrast|fold_covariance|intermediate|natural_course|persistence|strata|stacked|targeting)$|point_policy|few_cluster_longitudinal_committed_record|few_cluster_point_estimands_record|estimand_floor_snapshot|plotting_result_matrix|replicate_weights|longitudinal_jackknife|jackknife|longitudinal_bootstrap|longitudinal_repeated_outcomes|truncation_curve|stochastic_regime_densities|inference_status_registry|hazard_msm|boundary_node|isotonic|joint_policy|longitudinal_joint|working_model_constant_cells|survival_drtmle|survival_ctmle|longitudinal_incremental|longitudinal_riesz)'
found=[]
keep=[]
for p in sorted(Path('tests').rglob('test_*.py')):
    if 'canonical' in p.parts or 'studies' in p.parts or p.name=='test_method_evidence.py':continue
    src=p.read_text(encoding='utf8')
    direct=re.search(symbols,src)
    near=re.search(nearest,p.stem[5:])
    guard='mixed_node_sites' in p.name or 'memory' in p.name or re.search('reviewed functions|REVIEWED_FUNCTIONS|reviewed sites|reviewed call',src,re.I)
    if direct or near or guard or re.search(routes,src):
        found.append(p.as_posix())
        if guard or direct or (near and not re.search('_design|_study|_stremr|_ltmle_r|_speed',p.name)):keep.append(p.as_posix())
for name,items in [('found',found),('near',keep)]:
    print(name,len(items))
    (here/(name+'.list')).write_text('\n'.join(items)+'\n',newline='\n')
