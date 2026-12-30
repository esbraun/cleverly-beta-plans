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

for v in (1e-5,.01):
    counts=np.zeros((2,3),int)
    for i in range(30):
        d=frame(pattern(240,0.,1.),seed=i)
        s=.15+.25*d.W.to_numpy()
        run=hold(d.assign(S=s),"log_ratio",cross_fit=True,n_folds=3)
        for j,tol in enumerate([1e-10,1e-9]):
            pt.TARGETING_SPAN_RTOL=tol
            try:
                a=run(s,Z=s+v)
                counts[j,int(a.status!="supported")]+=1
            except ec.DataError: counts[j,2]+=1
            finally: pt.TARGETING_SPAN_RTOL=1e-10
    print(v,counts.tolist())

s=pattern(1200,0.,1.)
for scale in ("difference","log_ratio"):
    zero=[0,0]
    same=0
    for i in range(5):
        d=frame(s,seed=i)
        run=hold(d,scale)
        for j,u in enumerate((1.,1e-20)):
            a=run(u*s,Z=-u*s)
            e=list(a.estimates.values())[-1]
            zero[j]+=int(e.plugin_std_error==0)
            if not i: print(scale,u,round(e.psi/u,5),round(e.plugin_std_error/u,5),e.support.label)
        off=d.index%10==0
        d.loc[off,"wt"]=0
        z=np.where(off,.5,s)
        assert np.array_equal(s[~off],z[~off])
        try:
            a=hold(d,scale,weights="wt")(s,Z=z)
            same+=int(list(a.estimates.values())[-1].plugin_std_error==0)
        except ec.DataError: pass
    print(zero,same)

for i in range(3):
    d=frame(s,seed=i)
    run=hold(d)
    a=run(d.W,Z=(d.index%60==0).astype(float))
    print(i,a.status,a.compared.status)
    for x in (s,1+1e-8*s,2**52+16*s,1.5*(2**52+16*s)):
        try:
            a=run(x)
            g=np.array([1.,x[0]])
            c=estimate_covariance(a.estimates,[I,B])
            e=smooth_contrast(a.estimates,lambda b:b@g,[I,B],n=len(s))
            print(*(round(float(y),6) for y in (a[B].psi*np.ptp(x),g@c@g,e.plugin_std_error)))
        except (ec.DataError,np.linalg.LinAlgError) as err: print(type(err).__name__)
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
