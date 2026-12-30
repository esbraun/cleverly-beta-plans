"""X394 independent review: validation/refute.py splits a level's label at ' vs '."""
import warnings; warnings.simplefilter("ignore")
from tests.unit.test_longitudinal_plasmode import _binary_panel,_ltmle
from cleverly.validation import refute
from cleverly.validation.refute import _longitudinal_plasmode_target
from cleverly.validation import _longitudinal_plasmode as pm
from tests.unit import test_longitudinal_plasmode as t
import inspect,re
col=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],censoring=["C1","C2"])
from cleverly.validation import GaussianAdjustmentOutcome
proc=GaussianAdjustmentOutcome(effect=1.0) if "effect" in inspect.signature(GaussianAdjustmentOutcome).parameters else GaussianAdjustmentOutcome()
for lab in ("switch","always vs never","switch vs usual"):
    m=_ltmle({"never":0,"always":1,lab:(1,0)}); m.reference="never"
    r=m.fit(_binary_panel(),**col)
    for nm in (f"ey_regimen[{lab}]",f"ate_regimen[{lab} vs never]","ate_regimen[always vs never]"):
        try:
            tg=_longitudinal_plasmode_target(r,nm,proc,"plasmode"); print(lab,"|",nm,"estimate",round(r.estimates[nm].psi,4),"plasmode truth",round(tg.truth,4))
        except Exception as e: print(lab,"|",nm,type(e).__name__,str(e)[:150])
print("## public refute(), 20 draws, simulated_outcome and plasmode")
import importlib; R=importlib.import_module("cleverly.validation.refute")
from cleverly.validation import refute
def run(lab,est):
    m=_ltmle({"never":0,"always":1,lab:(1,0)}); m.reference="never"
    q=m.fit(_binary_panel(),**col)
    try:
        o=refute(q,estimand=est,tests=("simulated_outcome","plasmode"),simulated_outcome=proc,n_replicates=20,random_state=1)
        for t_ in o.tests: print(lab,"|",est,"|",t_.name,"| passed",t_.passed,"|",t_.detail[:330])
    except Exception as e: print(lab,est,type(e).__name__,str(e)[:300])
def panel():
    run("switch","ey_regimen[switch]"); run("always vs never","ey_regimen[always vs never]"); run("switch vs usual","ey_regimen[switch vs usual]")
panel()
def scoped(result,label,estimand):
    ref=result.config.reference
    if result.estimates[estimand].scale=="level": return [label]
    return next([x.label,ref] for x in result.config.regimens if f"{x.label} vs {ref}"==label)
print("## with the smallest fix: sides by role and the fit's reference")
class L(str):
    parts=None
    def __contains__(self,x): return True if x==" vs " and self.parts else str.__contains__(self,x)
    def split(self,*a): return self.parts if self.parts else str.split(self,*a)
old=R._held_parameter
def new(result,estimand,name):
    label,c,h=old(result,estimand,name); l=L(label); l.parts=scoped(result,label,estimand); return l,c,h
R._held_parameter=new
for lab in ("switch","always vs never","switch vs usual"):
    m=_ltmle({"never":0,"always":1,lab:(1,0)}); m.reference="never"
    r=m.fit(_binary_panel(),**col)
    print(lab,[round(R._longitudinal_plasmode_target(r,nm,proc,"plasmode").truth,4) for nm in (f"ey_regimen[{lab}]",f"ate_regimen[{lab} vs never]","ate_regimen[always vs never]")])
