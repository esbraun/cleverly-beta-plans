from pathlib import Path
import re

terms = re.compile(
    r"ParametricGFormula|parametric_gformula|_run_gformula|tilted_plans|_fit_draw|_longitudinal_stagewise|_regimen_record|_follow_arms|Incremental|longitudinal.*memory|reviewed functions|LTMLE|_estimates\(|_regimen_fit\("
)
near = set(
    """baseline_memory_guard categorical_ipsi_declaration gformula_policy_tilt gformula_rule_support known_mechanism_weights_longitudinal longitudinal_fit_configuration longitudinal_memory_guard longitudinal_mixed_node_sites parametric_gformula sequential_baselines_repeats longitudinal_at_risk_positivity longitudinal_markov_order longitudinal_node_bounds longitudinal_text_covariates longitudinal_classifier_outcome planned_fits_longitudinal sequential_baselines""".split()
)
for f in sorted(Path("tests/unit").rglob("test_*.py")):
    s = f.read_text()
    selected = f.stem[5:] in near
    if selected or terms.search(s):
        reason = "near" if selected else "other"
        if re.search(
            r"395701|935201|3963840[23]|40827031|41263017", s.replace("_", "")
        ):
            reason = "excluded"
        print(reason, f)
