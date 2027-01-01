"""Independent expectations for the annotations of paired sweep cases, run inside tmle."""
import json
import sys
from pathlib import Path
from copy import deepcopy

import cleverly
from tests.caution_homes import check_home
from cleverly._inference_status import supplies_inference

print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
cases = dict(map(json.loads, Path(sys.argv[1]).read_text(encoding="utf8").splitlines()))
for records in cases.values():
    for _, status, row, reason, marks, notes in records:
        check_home(status, row, reason)

def has(records, code):
    if code == "withheld":
        return any(not supplies_inference(r[1]) for r in records)
    if code.startswith("note "):
        return any(code[5:] in n for r in records for n in r[5])
    return any(m[0] == code for r in records for m in r[4])

def pair(line, yes, no, code):
    a,b = cases[yes], cases[no]
    assert a and b and has(a,code) and not has(b,code), (line,yes,no,code)
    if code != "withheld":
        removed = deepcopy(a)
        for r in removed:
            r[4] = [m for m in r[4] if m[0]!=code]
            if code.startswith("note "):
                r[5] = [n for n in r[5] if code[5:] not in n]
        assert not has(removed,code)
    print(line,yes,no,code,"pass")

pair(8,"learned_rule","projection","experimental")
pair(9,"constant_arm_cell","binary","withheld")
pair(10,"ltmle_jackknife","ltmle","few_clusters")
pair(11,"replicate_ltmle_jk1","ltmle","few_clusters")
pair(12,"clustered+adaptive_nuisance","clustered","same_rows")
pair(13,"ordinary","known_score","few_rows")
pair(14,"riesz:direct-ate","riesz:analytic-ate","note No expected count exists")
pair(15,"dose_response","known_score","few_rows")
pair(16,"ltmle_boundary_node","ltmle_hazard","few_events")
pair(18,"continuous_survival","ltmle_hazard","few_events")
pair(19,"continuous_longitudinal","continuous_survival","few_rows")
pair(24,"atmle","ordinary","experimental")
pair(24,"atmle","ordinary","note one-follower shift")
for name in ("learned_rule","learned_rule+repeats","optimal_rule","learned_regimen"):
    pair(25,name,"natural_course","experimental")
pair(31,"ltmle","ltmle_hazard","same_rows")
pair(35,"drtmle+missing+multi_arm","drtmle","not_solved")
pair(37,"few_clusters","ordinary","heavy_tail")
pair(38,"clustered","ordinary","note sampled clusters")
pair(40,"optimal_rule","mtp/shift/classifier","experimental")
pair(41,"learned_rule","snmm","experimental")
pair(42,"learned_rule","dose_response","experimental")
pair(52,"learned_rule","ctmle_oat","experimental")
pair(71,"riesz:direct-ate","ordinary","note few_rows not checked")
pair(82,"learned_rule","continuous_survival+restricted","experimental")
for name in ("tmle_case_control","ctmle_derivative"):
    pair(83,"learned_rule",name,"experimental")
pair(85,"ordinary","binary","note No outcome bounds")
print("cases",len(cases),"records",sum(map(len,cases.values())))

# Scope controls. Change the status, remove a condition, or put a rule mark
# on the fixed value alongside it. Each should falsify the corresponding check.
for name in ("learned_rule_contrast_study","optimal_rule+known_regimes"):
    def localized(rows):
        return all(has([r],"experimental") != r[0].startswith("ey_known_regime") for r in rows)
    rows = deepcopy(cases[name])
    assert localized(rows)
    fixed = next(r for r in rows if r[0].startswith("ey_known_regime"))
    fixed[4].append(["experimental","leak",None,None])
    assert not localized(rows)
    print(27,name,"fixed leak caught")

for name in ("gcomp","learned_rule_ep_sieve","learned_rule_ep_learner"):
    rows = deepcopy(cases[name])
    assert rows and all(has([r],"note rate condition") for r in rows)
    rows[0][5] = []
    assert not all(has([r],"note rate condition") for r in rows)
    print(54,name,"lost condition caught")

rows = deepcopy(cases["constant_arm_cell"])
for r in rows:
    r[1] = "influence_curve"
assert not has(rows, "withheld")
print(9, "withholding removal caught")

for name in ("ctmle_oat","ctmle_ordered","shift","mtp/shift/classifier","tmle_case_control","ctmle_derivative"):
    rows = deepcopy(cases[name])
    assert rows and not has(rows,"experimental")
    rows[0][4].append(["experimental","old option",None,None])
    assert has(rows,"experimental")
    print(name,"spurious theory mark caught")

