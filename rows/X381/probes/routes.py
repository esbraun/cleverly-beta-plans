from reproduce import *
from unit import base,trial,cal,ec
from tests.unit.test_score_silent_cells import _jk1,ReplicateDesign
from cleverly.inference.results import smooth_contrast,estimate_covariance
from cleverly.estimators.serialize import dumps
import pickle
import pandas as pd
warnings.simplefilter("ignore")
units=(1.,1e-12,1e-10,1e-8,1e-4,1e4,1e8,1e10,1e12)
slope="calibration[S]"
inter="calibration[(intercept)]"

def capture(d,**kw):
    calls=[]
    def read(*args,**kwargs):
        calls.append((args,kwargs))
        return base(*args,**kwargs)
    ec.score_assessment=read
    try:
        fit(d,fixed=True,**kw)
    finally:
        ec.score_assessment=base
    return calls[0]

def attack(tag,d,design,settings,scale):
    ((f,data,scores),kw)=capture(d,design=design,scale=scale,**settings)
    fn=cal if scale=="log_ratio" else trial
    ref=None
    diff=[]
    for u in units:
        sc={k:x*(u if k=="S" else 1/u) for k,x in scores.items()}
        a=fn(f,data,sc,**kw)
        if tag=="iid" and u==1:
            try: dumps(a)
            except Exception as err: print("dumps",type(err).__name__)
        a=pickle.loads(pickle.dumps(a))
        e=a[slope]
        meta=(e.inference,e.support.label,a[inter].inference)
        ext=[e.psi*u,e.plugin_std_error*u,a[inter].psi,a[inter].plugin_std_error]
        if e.supplies_inference:
            ext+=list(np.array(e.ci)*u)
        if "Z" in scores:
            z=a.compared["calibration[Z]"]
            ext+=[z.psi/u,z.plugin_std_error/u]
        names=[inter,slope]
        derived=[]
        if tag=="iid":
            g=np.array([1.,.5*u])
            h=smooth_contrast(a.estimates,lambda x:float(x@g),names,n=len(d),gradient=lambda x:g)
            cov=estimate_covariance(a.estimates,names)
            derived=[h.psi,h.std_error,g@cov@g]
        vals=[ext,e.influence_curve*u,[e.score*u,e.score_offset*u],derived or [0.]]
        if ref is None:
            ref=vals
            print(tag,scale,meta,ext[:2],derived)
        diff.append([np.max(abs(np.subtract(a,b))) for a,b in zip(vals,ref)])
    print("max abs point/SE/CI, curve, equations, derived",np.max(diff,axis=0),meta,flush=True)

if __name__=="__main__":
    d=frame(pattern(1200,0.,1.))
    w=d.assign(wt=np.where(d.index%12==0,0.,1.+d.index%3))
    w.loc[w.wt==0,"S"]=1e18
    m=d.assign(seen=(d.index%11!=0).astype(int))
    m.loc[m.seen==0,"Y"]=np.nan
    columns=pd.DataFrame(_jk1(d.psu.to_numpy()),columns=[f"r{i}" for i in range(40)])
    r=pd.concat([d,columns],axis=1)
    const=d.copy()
    const.loc[(d.A==0)&(d.S==0),"Y"]=1
    empty=d.copy()
    empty.loc[d.S==1,"A"]=1
    cost=frame(pattern(1200,0.,1.),binary=False)
    cost.loc[cost.A==0,"Y"]=2.
    paired=d.assign(S=.1+.3*d.W,Z=.1*d.W**2+.1*d.S)
    for args in [
        ("iid",d,{},{}),("weights",w,dict(weights="wt"),{}),
        ("cluster",paired,dict(cluster="psu"),dict(cross_fit=True,n_folds=3)),
        ("jk",r,dict(weights="wt",replicates=ReplicateDesign(tuple(columns),"JK1")),{}),
        ("missing",m,dict(missingness="seen"),dict(missingness_learner=LogisticRegression())),
        ("constant",const,{},{}),("empty",empty,{},{}),("cost",cost,{},{}),
        ("fold",paired,{},dict(cross_fit=True,n_folds=3))]:
        for scale in (("difference","log_ratio") if args[0] in ("iid","fold","constant","cluster","jk") else ("difference",)):
            try: attack(*args,scale)
            except Exception as e: print(args[0],scale,type(e).__name__,str(e)[:170])
    for kw in [dict(repeats=2),dict(n_bootstrap=3),dict(cluster_variance="jackknife"),
               dict(replicate_variance="refit"),dict(stopping="scaled_var"),dict(target_weights=True)]:
        try: fit(d,fixed=True,design=dict(cluster="psu"),cross_fit=True,**kw)
        except Exception as e: print(kw,type(e).__name__,str(e)[:80])
