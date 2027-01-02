from pathlib import Path
import re
names='PolicyRecord _PolicyInterval _Mar _Surface _with_arm_components _mar_surfaces _estimates_for _mover_interval ratio_contrast observed_variance hidden_variance _level_difference _apply_bound _assemble_difference _resolve_level _pay_ratio _before_mar _mar_bound _split_withheld _tilt_factor _withheld_tilt _full_levels _replace_levels _level_hits _level_records _level_loss _before_level _mar_mode _mar_reach _mar_nonratio_reach _mar_link _mar_pool _mar_guard _mar_gram _mar_average _legacy_interval _pre_mar_std_error _policy_union _policy_grid _difference_of_means _stratum_estimates _arms_read_by_code'.split()
required='mar_hidden_design policy_ratio_interval hidden_flag hidden_variance_refits attributable_mar_capabilities tilted_attributable x399_design constant_level level_bound missingness_tilt_targeted interval_reference'.split()
for p in sorted(Path('tmle/tests/unit').glob('test_*.py')):
 s=p.read_text()
 hits=[n for n in names if re.search(r'\b'+n+r'\b',s)]
 if hits or 'memory_guard' in p.name or 'reviewed functions' in s.lower() or p.stem[5:] in 'attributable_mar_stack correlated_contrast_interval estimator_invariances fold_average_record tilt_sweep_reuse influence_gateaux_attributable_mar remainder_attributable_mar ctmle_search_memory'.split():
    print(p.relative_to('tmle'),'required' if p.stem[5:] in required else 'near',*hits)
