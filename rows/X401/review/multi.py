"""Price when one working model spans K visits: design (1, a, t[, a*t]). SDR. Plan rev 1 vs sized rule."""
from narrow import *
def draw5(i,n,K,ha,hb):
    r=np.random.default_rng([0x401,300+K,n,i]); w,a=r.integers(2,size=(2,n)); ev=np.full(n,99)
    for t in range(1,K+1):
        ev=np.where((ev==99)&(r.random(n)<np.where(a,ha,hb)),t,ev)
    return pd.DataFrame(dict(W=w,A=a,**{f"Y{t}":(ev<=t)*1. for t in range(1,K+1)}))
def basis(label,h,frame): return np.column_stack((np.ones(len(frame)),np.full(len(frame),float(label=="a")),np.full(len(frame),float(h))))
def fitk(d,K):
    return SDR({"a":1,"b":0},msm=MSM(design=basis,terms=("intercept","a","t"),design_kind="known"),simultaneous=False,n_folds=1,random_state=1,outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),horizons=list(range(1,K+1))).fit(d,outcome=[f"Y{t}" for t in range(1,K+1)],treatment="A",baseline=["W"])
if __name__=="__main__":
    warnings.simplefilter("ignore"); n,K,ha,hb,lo,hi=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
    X=np.array([[1,g,t] for g in (1,0) for t in range(1,K+1)],float); mu=np.array([1-(1-h)**t for h in (ha,hb) for t in range(1,K+1)])
    tr=dict(zip(("intercept","a","t"),np.linalg.lstsq(X,mu,rcond=None)[0])); c=Counter(); t0=time.time(); S=[]
    for i in range(lo,hi):
        r=fitk(draw5(i,n,K,ha,hb),K); H=hits(r); c["fits"]+=1; c["fits with a hit"]+=any(H.values())
        if any(H.values()): c["all three coefficients lost"]+=all(H.values())
        for name,h in H.items():
            e=r.estimates[name]; q=name[12:-1]
            if not e.supplies_inference: c[q,"already",e.inference]+=1; continue
            cov=e.ci[0]<=tr[q]<=e.ci[1]; c[q,"no hit","cov" if cov else "miss"]+=not h
            if h: s=share(r,name); S.append(s); c[q,"hit","sized shows" if s<=.1 else "sized withholds","cov" if cov else "miss"]+=1
    print(sys.argv[1:],{str(k):v for k,v in c.items()},"share",np.round(np.quantile(S,[0,.5,1]),3) if S else "",round(time.time()-t0))
