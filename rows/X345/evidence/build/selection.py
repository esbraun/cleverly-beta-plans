"""Search builders, estimator calls, guard sites and reviewed functions."""
from pathlib import Path
import re
from tests.tiers import tier_of
here=Path(__file__).resolve().parent
symbols=re.compile(r'\b(?:TargetContext|targeted_rows|constant_arm_rows|constant_outcome_cells|one_value|constant_last_outcome|constant_nodes|constant_node_parameters|_parameter_status|_msm_estimates|_warn_parameter_statuses|_estimates_for|_modifier_cells|_pattern_has_constant_cell|_coefficients_on_constant_cells|_conditional|_static_estimates|_incremental_estimates|_targets|_assemble|fit_trial_effect|refit_trial_effect|_constant_nodes|_TargetingRows|targeting_fit|targeting_curve|assess_score|score_reason|score_verdict_support|_separated_outside_constant_arms|constant_arm|constant_arm_cell_plugin|constant_node_plugin|outcome_arms|WITHHELD|NO_CONSTANT_ARM_BANDS|STATUS_RECORDS|_score_equations|_trial_status|_carry_cell_status|score_rows|test_an_effect_among_the_treated_beside_a_free_arm_reads_experimental)\b|\.(?:reads|calibration)\b|reviewed.function|unreviewed|test_a_constant_cost_leaves_points|test_an_effect_among_the_treated_beside_a_free_arm')
calls=re.compile(r'\b(?:\w*TMLE(?:Method)?|LTMLE|SDR|IPSI|AdaptiveIPTW|MediationTMLE|SequentialIPW|SequentialGComputation|ParametricGFormula|CausalStudy|tmle|ltmle|fit_tmle|fit_ltmle|estimate|fit_trial_effect|assess_score|targeting_curve)\s*\(')
parts={'direct':[],'routes':[],'static':[]}
for f in sorted(Path('tests').rglob('test_*.py')):
    if f.name in {'test_method_evidence.py','test_constant_arm_any_outcome.py'}:continue
    src=f.read_text(encoding="utf-8")
    if 'memory' in f.name or symbols.search(src):group='direct'
    elif calls.search(src):group='routes'
    else:continue
    if tier_of(f)=='static':group='static'
    parts[group].append(f.as_posix())
for group,files in parts.items():
    (here/(group+'.txt')).write_text('\n'.join(files)+'\n',newline='\n')
    print(group,len(files))
(here/'tests.txt').write_text(''.join(f+'\n' for files in parts.values() for f in files),newline='\n')