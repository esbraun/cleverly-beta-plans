import sys, inspect, runpy, pytest, cleverly, warnings
from cleverly.longitudinal import estimator as E
from pathlib import Path
assert Path(cleverly.__file__).parents[2].name==sys.argv[1]
warnings.simplefilter("ignore")
tests=runpy.run_path("scratch/head/tests/unit/test_longitudinal_truncation_refit.py")
test=tests["test_the_levels_in_a_restricted_difference_follow_their_own_report"]
for mutant in (["control"] if sys.argv[1]=="base" else ["control","rows","main"]):
    with pytest.MonkeyPatch.context() as p:
        if mutant=="rows":
            code=inspect.getsource(E._refit_bound)
            code=code.replace("(estimate, *(estimate.components or ()))","(estimate,)")
            ns={}
            exec("from __future__ import annotations\n"+code,vars(E),ns)
            p.setattr(E,"_refit_bound",ns["_refit_bound"])
        if mutant=="main":
            from dataclasses import replace
            original=E._SequentialEstimator._with_restricted
            def broken(self,result):
                r=original(self,result)
                return replace(r,estimates={k:replace(v,components=None)
                    if k in r.restricted_index else v for k,v in r.estimates.items()})
            p.setattr(E._SequentialEstimator,"_with_restricted",broken)
        for count in [1,2]:
            try: test(count,p); print(mutant,count,"pass")
            except AssertionError: print(mutant,count,"fail")
