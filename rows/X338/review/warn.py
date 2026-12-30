import sys; sys.path[:0]=["/tmp/rv","/home/user/cleverly-tmle"]
import three
from three import *
from cleverly.exceptions import PositivityWarning
import cleverly.longitudinal.estimator as E
from lossc import few,fl,c
def info(f): 
    m=f.repeats[0].msm_fits[0]; return max(E.LongitudinalResult._max_truncated(x)[0] for x in m.fits)
def one(a):
    kind,s=a
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        if kind=="loss": f=fl.fit(c.law,fl.draw(c.law,few.sample_rng("loss_confounded",s,0)))
        else: f=three.fit(three.law(4000,np.random.default_rng([4402,25,4000,s]),2.5)[0],"auto")
    pw=any(issubclass(x.category,PositivityWarning) for x in w)
    with warnings.catch_warnings(): warnings.simplefilter("ignore"); r=rule(f)
    return [dict(kind=kind,s=s,warned=pw,cl5=info(f),k=k,**v) for k,v in r.items()]
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex: D=pd.DataFrame([x for z in ex.map(one,[("loss",s) for s in range(150)]+[("three",s) for s in range(150)],chunksize=5) for x in z])
    for (kd,k),g in D.groupby(["kind","k"]):
        h=g[g.hold]; print(kd,k,"fits",len(g),"warned",g.warned.mean().round(3),"clip>5%",(g["cl5"]>.05).mean().round(3),"| held",len(h),"of which warned",h.warned.sum(),"| held H quartiles",h.H.quantile([.1,.25,.5,.9]).round(2).tolist(),"held R",h.R.quantile([.1,.5,.9]).round(3).tolist(),"| all H median",round(g.H.median(),2),"R med",round(g.R.median(),3),"T2",g.T2.mean().round(3))
