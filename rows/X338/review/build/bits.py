"""points, curves, plug-in SE; statuses of non-hits. Run under two PYTHONPATHs."""
exec(open("base_defs.py").read())
import json,hashlib,time,cleverly
from cleverly.longitudinal import BlipProjection
out={}; H=lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]
def rec(nm,f):
    for k,e in f.estimates.items():
        try: ci=[float(x) for x in e.ci] if e.supplies_inference else None
        except Exception as x: ci=repr(x)[:60]
        out[nm+"|"+k]=[float(e.psi).hex(),H(e.influence_curve),float(e.plugin_std_error).hex(),e.inference,e.support.label,ci,e.bound_ratio is not None and e.bound_ratio<.95 and e.omission_reach>=.65]
    s=getattr(f,"simultaneous",None); 
    if s is not None: out[nm+"|band"]=[sorted(s.bands)]
def t(nm,fn):
    a=time.time()
    try: rec(nm,fn())
    except Exception as x: out[nm]=[type(x).__name__,str(x)[:80]]
    print(nm,round(time.time()-a,2),flush=True)
for b in ((.12,1.),"auto"):
    for c in (0,1):
        t(f"plans{b}{c}",lambda:go(LTMLE,3000,False,b,2,c,P,None,simultaneous=True))
        t(f"msm{b}{c}",lambda:go(LTMLE,3000,False,b,2,c,P,M,simultaneous=True))
        t(f"sdr{b}{c}",lambda:go(SDR,3000,False,b,2,c,P,ML))
        t(f"rep{b}{c}",lambda:go(LTMLE,3000,False,b,2,c,P,M,repeats=3))
        t(f"hz{b}{c}",lambda:go(LTMLE,4000,True,b,1,c,P,M,survival_model="hazard",targeting="one_step",horizons=[2,3]))
        d=data(4000,3,False,5)
        t(f"blip{b}{c}",lambda:BlipProjection(features={2:["W"],3:["W"]},g_bounds=b,n_folds=2,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=True,random_state=3).fit(d,outcome="Y",treatment=["A1","A2","A3"],censoring=["C1","C2","C3"],baseline=["W"],time_varying=[[],["L2"],["L3"]],**(dict(weights="w",id="id") if c else {})))
json.dump(out,open(sys.argv[1],"w")); print(cleverly.__file__)
