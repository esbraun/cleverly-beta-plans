from surfaces import surfaces
from base import data,fit,np,warnings
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference import results
from unittest.mock import patch
from read import cuts
from check import check
from dataclasses import replace


orig = results.attributable
def capture(x,a,n,b,o,**kw):
    if x.scale=="fraction":
        parts.append(dict(info,parts=(a,n,b,o)))
    return orig(x,a,n,b,o,**kw)


for route in "base reverse zero scale stack fold repeat constant0 constant1 jkrefit".split():
    d,t = data("few",2,"jk" if route=="jkrefit" else "ids")
    opts,kw,parts = {},{},[]
    info = {}
    if route=="reverse":
        d = d.iloc[::-1].reset_index(drop=True)
    if route in ["zero","scale"]:
        d["wt"] = (np.arange(len(d))%13!=0)*(37. if route=="scale" else 1.)
        kw["weights"] = "wt"
    if route.startswith("constant"):
        d.loc[d.R==1,"Y"] = int(route[-1])
    if route in ["stack","fold","repeat"]:
        opts.update(cross_fit=True,n_folds=5,cv_evaluation=route=="fold",repeats=3 if route=="repeat" else 1)
    if route=="jkrefit":
        opts.update(replicate_variance="refit")
    try:
        with warnings.catch_warnings(), patch.object(results,"attributable",capture), surfaces(info):
            warnings.simplefilter("ignore")
            f = fit(d,["par","paf","ey_obs","ey0"],"jk" if opts.get("replicate_variance") else "ids",opts,id="Z",**kw)
        x = f["paf"]
        assert loads(dumps(f))["paf"].ci==x.ci
        print(route,x.psi,x.ci,x.inference,len(parts),flush=True)
        if len(parts)==3:
            print(check(d,parts[-1],x,"paf",t["paf"],False))
        if route=="base":
            print("derived",f.contrast(lambda v: 1-v[0]/v[1],["ey0","ey_obs"]).ci)
            print("curve t",replace(x,curve_t_reference=True).ci)
    except Exception as exc:
        print(route,type(exc).__name__,str(exc)[:420])
