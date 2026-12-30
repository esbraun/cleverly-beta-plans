"""Ordinary user design: 3 visits, all 8 plans, persistent treatment, dose + W working model."""
from lib import *
P={f"p{a}{b}{c}":(a,b,c) for a in (0,1) for b in (0,1) for c in (0,1)}
def law(n,g,q,plan=None):
    W=g.normal(size=n); L=(g.random(n)<expit(.4*W)).astype(int); A=np.zeros(n,int); out=dict(W=W); cum=np.zeros(n)
    for t in range(3):
        out[f"L{t+1}"]=L
        A=(g.random(n)<expit(-.2-q/2+.4*W+.4*L+q*A)).astype(int) if plan is None else np.full(n,plan[t])
        out[f"A{t+1}"]=A; cum=cum+A
        p=expit(-1+.5*W+.6*L+.3*cum); L=(g.random(n)<expit(.4*W+.5*L-.5*A)).astype(int)
    out["Y"]=(g.random(n)<p).astype(int); return pd.DataFrame(out),p
X=lambda l,h,w:np.column_stack([np.ones(len(w)),np.full(len(w),float(sum(P[str(l)]))),np.asarray(w.W)])
def fit(d,b): return LTMLE(P,reference=None,msm=MSM(design=X,terms=("1","dose","W"),design_kind="known"),g_bounds=b,n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2","A3"],baseline=["W"],time_varying=[["L1"],["L2"],["L3"]])
def truth(q=0):
    n=400000; G=np.zeros((3,3)); v=np.zeros(3)
    for k in P:
        d,p=law(n,np.random.default_rng([5]),0,P[k]); x=X(k,1,d); G+=x.T@x; v+=x.T@p
    return dict(zip(("1","dose","W"),np.linalg.solve(G,v)))
def one(a):
    warnings.simplefilter("ignore"); q,n,b,s=a; d,_=law(n,np.random.default_rng([int(os.environ.get("RT","4402")),int(10*q),n,s]),q)
    try: r=rule(fit(d,b if b=="auto" else (b,1.))); z=rule(fit(d,(1e-6,1.)))
    except Exception as e: return [dict(q=q,n=n,b=str(b),s=s,k="lost",err=str(e)[:60])]
    return [dict(q=q,n=n,b=str(b),s=s,k=k,**v,lo0=z[k]["lo"],hi0=z[k]["hi"]) for k,v in r.items()]
if __name__=="__main__":
    T=truth(); print(T); jobs=[(q,n,b,s) for q,n,b in eval(sys.argv[2]) for s in range(int(sys.argv[1]))]
    with ProcessPoolExecutor(int(sys.argv[4])) as ex: D=pd.DataFrame([x for z in ex.map(one,jobs,chunksize=4) for x in z])
    D.to_parquet(sys.argv[3])
    for (q,n,b),g in D.groupby(["q","n","b"]): print("== persistence",q,"n",n,"bound",b,"lost",(g.k=="lost").sum(),"R<.95",(g.R<.95).sum(),"held",g.hold.sum()); table(g,T)
