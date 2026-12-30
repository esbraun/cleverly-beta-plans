from lib import *
P={"never":(0,0),"first":(1,0),"second":(0,1),"always":(1,1)}; N=list(P)
def law(n,g,a0,plan=None):
    W=g.normal(size=n); A1=(g.random(n)<expit(a0+.6*W)).astype(int) if plan is None else np.full(n,plan[0])
    L=(g.random(n)<expit(-.2+.6*W+.8*A1)).astype(int)
    A2=(g.random(n)<expit(a0+.6*W+.6*L)).astype(int) if plan is None else np.full(n,plan[1])
    p=expit(-.5+.7*W+.4*A1+.5*A2+.6*L); return pd.DataFrame(dict(W=W,A1=A1,L2=L,A2=A2,Y=(g.random(n)<p).astype(int)))
x,wt=np.polynomial.hermite_e.hermegauss(80); wt=wt/wt.sum()
def mu(a,b): p=expit(-.2+.6*x+.8*a); return sum(wt@(q*expit(-.5+.7*x+.4*a+.5*b+.6*l)) for l,q in ((1,p),(0,1-p)))
T={k:mu(*P[k])-mu(0,0) for k in N[1:]}
X=lambda l,h,w:np.column_stack([np.ones(len(w))]+[np.full(len(w),float(str(l)==k)) for k in N[1:]]+[w.W])
def fit(d,b): return LTMLE(P,reference=None,msm=MSM(design=X,terms=("1",*N[1:],"W"),design_kind="known"),g_bounds=b,n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]])
def one(a):
    warnings.simplefilter("ignore"); a0,n,s=a; d=law(n,np.random.default_rng([4401,int(-100*a0),n,s]),a0)
    try:
        r=rule(fit(d,"auto")); z={}
        if any(not v["hold"] and (v["T2"] or v["R"]<.95) for v in r.values()): z=rule(fit(d,(1e-6,1.)))
    except Exception as e: return [dict(a0=a0,n=n,s=s,k="lost",err=str(e)[:60])]
    return [dict(a0=a0,n=n,s=s,k=k,**v,lo0=z[k]["lo"] if z else np.nan,hi0=z[k]["hi"] if z else np.nan) for k,v in r.items()]
if __name__=="__main__":
    reps=int(sys.argv[1]); jobs=[(a0,n,s) for a0 in eval(sys.argv[2]) for n in eval(sys.argv[3]) for s in range(reps)]
    with ProcessPoolExecutor(3) as ex: D=pd.DataFrame([q for z in ex.map(one,jobs,chunksize=5) for q in z])
    D.to_parquet(sys.argv[4])
    for (a0,n),g in D.groupby(["a0","n"]): print("== a0",a0,"n",n,"lost",(g.k=="lost").sum()); g=g[g.k!="lost"].copy(); g["hold"]=g.hold.astype(bool); g["T2"]=g.T2.astype(bool); table(g,T); s=g[(g.k=="always")&~g.hold]; print("   always, not held: T2",dict(s[s.T2].st.value_counts()),"rest",dict(s[~s.T2].st.value_counts()),dict(s.lab.value_counts()))
