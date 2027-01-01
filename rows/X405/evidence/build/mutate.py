"""Mutate live functions in isolation and restore the original objects."""
from inspect import getsource
from unittest.mock import patch
from importlib import reload
from tests.unit import test_learned_rule_optimal_regret_design as r
from tests.unit import test_learned_rule_fold_covariance_design as f

law=f.law
cases=[
    (law.coverage_upper,'return float(row["shown_ci_upper"])','return float(row["coverage_ci_upper"])',lambda:r.test_withheld_endpoints("summary","curve",27400,30000,240,0)),
    (law.delivery_clause,'row["shown_ci_upper"]','row["coverage_ci_upper"]',lambda:r.test_withheld_endpoints("accounting","without",7268,8000,160,0)),
    (law.delivery_clause,'s + k, confidence_level','m + k, confidence_level',lambda:r.test_withheld_endpoints("accounting","without",7281,7992,8,8)),
    (law.delivery_clause,'m + k, confidence_level','s + k, confidence_level',lambda:r.test_withheld_endpoints("accounting","band",7415,7992,8,8)),
    (law.delivery_clause,'if s:', 'if s or k:',lambda:r.test_withheld_endpoints("accounting","without",0,7992,7992,8)),
    (r.properties.describe,'group.get("withheld", 0)','0',r.test_withheld_does_not_change_regret),
    (r.properties.summarize_properties,'columns = SUMMARY_COLUMNS','rows=rows.loc[rows.withheld==0].assign(requested_replicates=1900)\n    columns = SUMMARY_COLUMNS',r.test_withheld_errors_stay_in_calibration),
]
for fn,old,new,check in cases:
    check()
    source=getsource(fn)
    assert old in source
    scope=fn.__globals__
    local={}
    exec("from __future__ import annotations\n"+source.replace(old,new),scope,local)
    try:
        with patch.dict(scope,{fn.__name__:local[fn.__name__]}):
            if fn.__name__=="delivery_clause":
                reload(r.properties)
            try:
                check()
            except AssertionError:
                print(fn.__name__,old,"->",new,"detected")
            else:
                raise RuntimeError("survived")
    finally:
        reload(r.properties)
    check()
