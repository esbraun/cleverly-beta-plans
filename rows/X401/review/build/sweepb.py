"""Own detector (data + independent Jacobian) against the build; numerics against the build with the rule off."""
import sys; from check import *
from cleverly.longitudinal import estimator as E
warnings.simplefilter("ignore"); orig=E._msm_event_hits
def law(k,i):
    r=np.random.default_rng([0x402,k,i]); n=300; w,a=r.integers(2,size=(2,n)); K=3; ev=np.full(n,9)
    for t in range(1,4): ev=np.where((ev==9)&(r.random(n)<np.where(a,.015,.08)),t,ev)
    b=r.integers(2,size=(2,n))*1.
    return pd.DataFrame(dict(W=w,A=a,B=np.where(ev<=1,np.nan,b[0]),C=np.where(ev<=2,np.nan,b[1]),g=np.arange(n)%50,wt=np.where(r.random(n)<.2,0,r.integers(1,4,n))*1.,**{f"Y{t}":(ev<=t)*1. for t in (1,2,3)}))
D={"main":(("i","a","t"),lambda l,h,f:np.c_[np.ones(len(f)),np.full(len(f),l=="a"),np.full(len(f),h)]),
 "sat":(tuple(f"{l}{h}" for l in"ab" for h in(1,2,3)),lambda l,h,f:np.tile([float(l==x and h==y) for x in"ab" for y in(1,2,3)],(len(f),1))),
 "mod":(("i","a","w","aw"),lambda l,h,f:np.c_[np.ones(len(f)),np.full(len(f),l=="a"),f["W"],(l=="a")*np.asarray(f["W"])])}
bad=hit=n=changed=0
for i in range(int(sys.argv[2])):
    k=["main","sat","mod"][i%3]; d=law(i%3,i); link=["identity","logit"][i%2 and k!="mod"]; cls=[SDR,IPSI][(i//3)%2]; cl=(i//2)%2; wt=(i//4)%2
    terms,b=D[k]
    def go():
        pl={"a":1,"b":0} if cls is SDR else [DynamicRegimen(l,(v,Incremental(3.),Incremental(.5))) for l,v in (("a",1),("b",0))]
        return cls(pl,msm=MSM(design=b,terms=terms,link=link,design_kind="known"),simultaneous=False,n_folds=1,random_state=1,outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),horizons=[1,2,3]).fit(d,outcome=["Y1","Y2","Y3"],treatment="A" if cls is SDR else ["A","B","C"],baseline=["W"],**({"weights":"wt"} if wt else {}),**({"id":"g"} if cl else {}))
    try: E._msm_event_hits=orig; r=go()
    except Exception as x: print(i,k,link,type(x).__name__,str(x)[:150]); continue
    E._msm_event_hits=lambda *a:[]; o=go()
    live=d.wt.gt(0) if wt else np.ones(len(d),bool); m=r.msm_fits[0]; J=np.linalg.inv(m.projection.jacobian); flagged=[]
    for c,f in enumerate(m.fits):
        h=f.horizon; prev=np.zeros(len(d)); rows=[]
        who=(d.A==(f.regimen.label=="a")) 
        for t in range(1,h+1):
            rk=live&who&(prev==0); y=d[f"Y{t}"][rk]; prev=d[f"Y{t}"]
            if t==h and len(y) and y.nunique()==1: flagged.append((c,h))
    X=np.asarray(m.model.design)
    for j,t in enumerate(terms):
        want=any(np.abs(X[:,c]@J[j]).max()>1e-9*np.abs(X@J[j]).max() for c,_ in flagged); nm=f"msm_regimen[{t}]"; e,q=r.estimates[nm],o.estimates[nm]
        n+=1; hit+=want; bad+=(bool(e._event_hits)!=want) or (e.supplies_inference!=(q.supplies_inference and not want))
        changed+=not(e.psi==q.psi and e.plugin_std_error==q.plugin_std_error and np.array_equal(e.influence_curve,q.influence_curve) and np.array_equal(e.plugin_interval,q.plugin_interval,equal_nan=True))
        if (bool(e._event_hits)!=want): print("MISMATCH",i,k,nm,want,e._event_hits,flagged)
print("fits",sys.argv[2],"coefs",n,"expected hits",hit,"bad",bad,"numbers changed",changed)
