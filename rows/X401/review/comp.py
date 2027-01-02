"""Competing risks: D takes 20% at visit 1, then every follower of both plans has C at visit 2 (risks .945 and .999)."""
from rival import *
def dr(i):
    r=np.random.default_rng([0x401,0x99A,i]); w,a=r.integers(2,size=(2,2400)); D=r.random(2400)<.2
    b=np.where(D,np.nan,(r.random(2400)<.06)*1.); C=~D&(r.random(2400)<np.where(a,.945,.999))
    return pd.DataFrame(dict(W=w,A=a,B=b,C1=0.,C2=C*1.,D1=D*1.,D2=D*1.))
def ft(d,cls=SDR,msm=True):
    pl=[DynamicRegimen("a",(1,1)),DynamicRegimen("b",(0,1))]
    return cls(pl,msm=MSM(design=design,terms=("intercept","a"),design_kind="known") if msm else None,reference=None if msm else "b",simultaneous=False,n_folds=1,random_state=1,outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),horizons=[2]).fit(d,outcome={"C":["C1","C2"],"D":["D1","D2"]},treatment=["A","B"],baseline=["W"])
def hitsC(r):
    m=r.msm_fits[0]; assert m.cause=="C"
    return {(f.regimen.label,t) for f in m.fits for t in constant_nodes(f)}, {(f.regimen.label,s.time) for f in m.fits for s in f.steps if constant_target(s.regression_target if s.regression_target is not None else s.pseudo_outcome,s.trained_on&(f.obs_weights>0))==0}
if __name__=="__main__":
    warnings.simplefilter("ignore"); c=Counter(); tr=.8*(.945-.999); first=True
    for i in range(int(sys.argv[1]),int(sys.argv[2])):
        d=dr(i); m=(d.B==1)
        if not d.C2[m].all(): continue
        patch.S._set_variance=patch._old; r=ft(d); e=next(v for k,v in r.estimates.items() if "regimen[a" in k and k.endswith("C]") or "a" in k and "C" in k)
        both_,zero=hitsC(r); sh=e.supplies_inference
        patch.on(); q=ft(d).estimates[e.name]
        if first:
            first=False; patch.S._set_variance=patch._old
            print(i,int(m.sum()),e.name,e.psi,e.inference,e.ci if sh else None,"endpoint hits",both_,"zero hits",zero); print({n:x.inference for n,x in ft(d,msm=False).estimates.items()})
        c["shown today" if sh else e.inference,"rev1 shows" if not zero else "rev1 withholds","rival shows" if q.supplies_inference else "rival withholds",bool(e.ci[0]<=tr<=e.ci[1]) if sh else None]+=1
    print({str(k):v for k,v in c.items()})
