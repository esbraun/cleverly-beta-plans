"""Mutate one piece in memory and run the row's tests. argv: index"""
import sys,pytest
from tests.studies import _learned_rule_fold_covariance_law as L, learned_rule_fold_covariance_properties as f, learned_rule_optimal_regret_properties as r
from tests.studies.evidence.inference import clopper_pearson
import dataclasses
i=int(sys.argv[1])
if i==0: L.coverage_upper=lambda row: float(row["coverage_ci_upper"])
if i==1: # OWN: a lost draw joins the shown denominator never (S, not S+L)
    import types,inspect; s=inspect.getsource(L.delivery_clause).replace("s + k","s + j"); exec(s,vars(L))
    for m in (f,r):
        for rule in m.PROPERTY_RULES:
            c=rule.clauses[0]
            if "band" in c.name or "below" in c.name: object.__setattr__(c,"candidates",vars(L)["delivery_clause"](c.name,statistic="S2",judge={True:f.pf.below_judge(lambda x:.92),False:f.pf.band_judge(lambda x:(.92,.98))}["below" in c.name],applies=c.applies).candidates)
if i==2: # OWN: withheld on any parameter withholds the whole draw's joint bit only via covered
    L.Measured.jointly_covered=lambda self,c: all(abs(x.estimate-x.truth)<=c*x.std_error for t,x in self.readings.items() if t.startswith("value"))
if i==3: # OWN: constant arm also accepted as withheld
    o=L._reported
    def g(e,*t):
        try: return o(e,*t)
        except RuntimeError:
            a=L.reported_inference(e); return float(e.psi),a[0],a[1],a[2],True
    L._reported=g
sys.exit(pytest.main(["-q","-x","--no-header","-p","no:cacheprovider","--tb=line","tests/unit/test_learned_rule_fold_covariance_design.py","tests/unit/test_learned_rule_optimal_regret_design.py","-k","withheld or reading or issuance or copied or gates or separation"]))
