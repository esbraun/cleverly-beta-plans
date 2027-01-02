from pathlib import Path
import re,sys
files=Path(sys.argv[1]).read_text().splitlines()
near=r'^test_(msm_event_visits|constant_level|longitudinal_memory_guard.*|longitudinal_(msm.*|projection_.*|policy_msm|repeats|truncation_refit|incidence_total|summary|cluster_status|bound_refit_warning|parameter_names|masks|node_bounds|support_frame)|positive_weight_nodes|event_free_node|working_model_constant_cells|replicate_projection_fits|projection_(basis_longitudinal|deciding_outputs|deciding_units|guard|fold_rank)|sdr_(construction|e2e|bounds_and_clipping|known_mechanisms|exact_laws)|ipsi_(construction|fit|e2e|submodel|exact_laws)|inference_status_registry|simultaneous_cells|cross_fitted_longitudinal_msm|hazard_msm|coefficient_bound|boundary_node_mass|bootstrap_intervals|constant_arm_any_outcome|plotting_result_matrix|plots_guide|small_sample_scale|summary_contract|truncation_label|unseen_history_status|msm_(design_declaration|node_tiles|projection_weights)|results_cluster|influence_gateaux_longitudinal_msm|hazard_empty_cells|hazard_full_cells|clustered_cross_fitted_ltmle|interval_reference|rule_widened_interval|band_reference|hidden_flag|longitudinal_mixed_node_sites)$'
for f in files:
    p=Path(f)
    if re.match(near,p.stem) and 'unit/' in f:
        print(f)
