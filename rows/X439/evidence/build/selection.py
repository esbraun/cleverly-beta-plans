"""List candidate and omitted tests from the library root."""
import re
from pathlib import Path
pattern=r'LTMLE|ParametricGFormula|\bgformula\b|parametric_gformula|_run_gformula|_regimen_fit|_node_numerator|with_tilts|\.cumulative_numerator|tilt_propensities|node_ratios|tilted_plans|reviewed function|_run_recursion'
near={'repeated_outcome_subclasses','gformula_policy_tilt','parametric_gformula','gformula_rule_support','baseline_memory_guard','longitudinal_memory_guard','longitudinal_mixed_node_sites','unseen_history_share','planned_fits_longitudinal','keep_learners_longitudinal','longitudinal_fit_configuration','longitudinal_markov_order','sequential_baselines','known_mechanism_weights_longitudinal','longitudinal_text_covariates','longitudinal_classifier_outcome','longitudinal_node_bounds','policy_map_label','categorical_ipsi_declaration'}
for p in sorted(Path('tests/unit').rglob('test_*.py')):
    name=p.stem[5:]
    if name in near or re.search(pattern,p.read_text()):
        print('near' if name in near else 'other',p)
