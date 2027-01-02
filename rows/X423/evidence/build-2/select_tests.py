"""List candidate modules and select the closest solver and guard checks."""
from pathlib import Path
from tests.tiers import tier_of
import re
direct=r'FreeBasis|_TermRule|_solve_one_step_free|_solve_fluctuation_bounded|\.direction\(state|walk_curve\(|_rule_state\(|_basis\.py|_bounded_step\(|joint_rule_ratio|_unit_weights\(|reviewed (set|function|site)|reviewed.*function|function.*reviewed'
area=r'TMLE\b|TMLEMethod|hazard\.|solve_fluctuation|solve_one_step|stopping=|targeting=|rule_thresholds|StopContext|_hazard_walk_support|_longitudinal_memory_guard_support'
for p in sorted(Path('tmle/tests/unit').rglob('test_*.py')):
    s=p.read_text()
    n=p.stem[5:]
    group='cut'
    if n in ['stopping_rule','stopping_rule_longitudinal','hazard_targeting_rules','estimator_invariances']:group='final'
    elif tier_of(p)=='static':group='static'
    elif re.fullmatch('(longitudinal|point|survival_ctmle)_memory_guard.*|survival_memory|planned_fits_longitudinal',n):group='guards'
    elif re.fullmatch('projection_basis.*|hazard_msm|hazard_walk_blocks|stopping_rule_engines|stopping_rule_report|step_bound|best_iterate',n):group='nearest'
    elif re.search(direct,s):group='direct'
    if group!='cut' and group!='static' or re.search(area+'|'+direct,s):
        print(group,p.relative_to('tmle'))
