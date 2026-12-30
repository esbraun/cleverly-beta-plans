import numpy as np, warnings
from cleverly import effect_curves as ec, _pooled_targeting as pt
from cleverly.inference.results import smooth_contrast, estimate_covariance
from tests.unit.test_score_silent_cells import frame, pattern, assess
warnings.simplefilter("ignore")
I,B="calibration[(intercept)]","calibration[S]"
def hold(d,scale="difference",**kw):
    calls=[]
    fn=ec.score_assessment
    ec.score_assessment=lambda *a,**k:calls.append((a,k))
    try: assess(d,scale,**kw)
    finally: ec.score_assessment=fn
    (f,D,_),k=calls[0]
    return lambda s,**z:fn(f,D,dict(S=s,**z),**k)

for v in (2e-6,.01):
    flips=[0,0]
    for i in range(5):
        d=frame(pattern(600,0.,1.),seed=i)
        d.loc[300:,"wt"]=0
        s=.15+.25*d.W[:300]
        results=[]
        for j in (s.idxmin(),(s-.15).abs().idxmin()):
            r=d.loc[[j]+list(d.index.drop(j))].reset_index(drop=True)
            x=.15+.25*r.W
            run=hold(r,"log_ratio",weights="wt")
            orig=ec.arm_span_basis
            on=(r.wt.to_numpy()>0)[:,None]
            row=[]
            for mask in (False,True):
                if mask: ec.arm_span_basis=lambda t,b,k:orig(t*on,b*on,k)
                try:
                    a=run(x,Z=x+v)
                    row.append((int(a.span["rank"]),round(a[B].psi,5)))
                except ec.DataError: row.append(("fail",))
                finally: ec.arm_span_basis=orig
            results.append(row)
        if not i: print(v,results)
        for k in (0,1): flips[k]+=int(results[0][k][0]!=results[1][k][0])
    print(flips)
