"""Bias that the limits can leave in a score assessment: one row per estimate and arm, against its own standard error.

python score_bias.py   (PYTHONPATH = library source and root)
For a yes/no outcome. h is the derivative of the estimate in the arm's mean prediction, signed. The data are the six-cell law of tests/unit/test_score_assessment_tmle.py."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
import cleverly.effect_curves as ec
from tests.unit import test_score_assessment_tmle as T
keep={}; old=ec._SilentScores
def spy(*a,**k): keep["a"]=a; return old(*a,**k)
ec._SilentScores=spy
for scale in("difference","log_ratio"):
    for bounds in (None,(.2,.8),(.3,.7),(.4,.6),T.TIGHT_BOUNDS):
        kw={} if bounds is None else {"g_bounds":bounds}
        fit,data,frame=T.six(**kw); rep=ec.score_assessment(fit,data,T.six_scores(frame,("S","SB")),scale=scale)
        _,arm,w,q,arrays,load,_,pl,*_=keep["a"]
        g=np.asarray(fit.nuisance.propensity.values); lo,hi=fit.config.g_bounds; gb=np.clip(g,lo,hi); arms=list(fit.nuisance.arms); col=[arms.index(1.0),arms.index(0.0)]
        out={}
        L=load[0]; rows={"risk":L.risk}
        J=np.linalg.inv(L.jacobian)
        for j in(0,1): rows[f"cal{j} (centred)"]=tuple(L.sign*(x@J.T)[:,j] for x in L.slopes)
        rows["paired"]=pl.risk if hasattr(pl,"risk") else pl[0] if isinstance(pl,tuple) else list(vars(pl).values())[0]
        est=list(rep.estimates.items()); se={"risk":est[0][1].std_error,"cal1 (centred)":est[2][1].std_error,"paired":est[3][1].std_error}
        for k,hs in rows.items():
            if k not in se: continue
            for a in(0,1):
                v=w*hs[a]*(1-g[:,col[a]]/gb[:,col[a]]); qa=q[:,a]; p,m=np.maximum(v,0),np.maximum(-v,0)
                b=max(np.mean(p*(1-qa)+m*qa),np.mean(p*qa+m*(1-qa))); out[k,"tr"[a]]=round(b/se[k],2)
        print(scale,bounds,"n",data.n,"chances",g.min().round(2),g.max().round(2),{" ".join(k):float(v) for k,v in out.items()})
