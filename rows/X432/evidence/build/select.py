"""Find route and guard tests by both reference and subject."""
import re
from pathlib import Path
root=Path(__file__).parent
matches=[]
selected=[]
for folder in ("tests/unit","tests/e2e"):
    for path in sorted(Path(folder).rglob("test_*.py")):
        s=path.read_text()
        calls=re.search(r"_policy_steps|classifier_ratio|preflight_declared_doses|preflight_mechanism_support|check_declared_atoms|check_component_atoms|fit_nuisances|plan_nuisances|positive_rows|_warn_outside_support|preflight_(point|vector)_policies|evaluate_by_classifier|_retained_steps|reviewed|REVIEWED|\b(Shift|Scale|Piecewise|JointPolicy|ModifiedPolicy|LTMLE|SDR|TMLE)\(",s)
        near=re.search(r"^test_(classifier_|density_ratio|density_bins_consistency|policy_|point_(policy|ratio|memory_guard)|ratio_(dose|route)|truncation_policy|mtp_|longitudinal_(mtp_|mixed_node_sites|ratio_trim|policy_|memory_guard)|baseline_memory_guard|vector_density_route|shift_|hazard_mtp|fitted_policy|planned_fits|planned_refits|point_vector_|vector_component_randomizer|two_phase$|pooled_longitudinal_policy_targeting|influence_gateaux_(longitudinal_(mtp|policy)|shift)|tuned_caps_atoms)",path.stem)
        if not calls and not near:continue
        matches.append(str(path))
        if not near and not re.search(r'_policy_steps|_retained_steps|check_declared_atoms|check_component_atoms|_warn_outside_support|evaluate_by_classifier|preflight_(point|vector)_policies',s):continue
        if re.search('study|registration|design|reference|reading|_tail_size|evidence|_oracle|_property|_properties|_gate$|_coverage|_shards',path.stem):continue
        selected.append(str(path))
for name,items in [('nearest',selected),('remaining',sorted(set(matches)-set(selected)))]:
    print(name,len(items))
    (root/(name+'.txt')).write_text(''.join(p+'\n' for p in items))
