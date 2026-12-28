"""Positivity holds. Coverage of the shipped hazard fit (outcome model without the interaction, right treatment model) by the largest unseen demand."""
import proto,sys,itertools
from late import *
from concurrent.futures import ProcessPoolExecutor
G=(-1,.5,2); B=.9
def hz(w,a,pr): return ex(-2.6+.4*w-.3*a-.3*pr+B*a*pr)
def dr(T,n,s):
    r=np.random.default_rng(s); w=r.normal(size=n); d={"W":w}; op=np.ones(n,bool); pr=np.zeros(n)
    for k in range(1,T+1):
        a=(r.random(n)<ex(G[0]+G[1]*w+G[2]*(pr-.5))).astype(float); y=r.random(n)<hz(w,a,pr)
        d[f"A{k}"]=np.where(op,a,np.nan); d[f"Y{k}"]=np.where(op,y,1.); op=op&~y; pr=a
    return pd.DataFrame(d)
def tr(T,q):
    x,wt=np.polynomial.hermite_e.hermegauss(40); wt=wt/wt.sum(); S={0:np.ones(40)}   # survivor mass by last arm
    for k in range(T):
        N={0:np.zeros(40),1:np.zeros(40)}
        for p,m in S.items():
            q1=q[0]+q[1]*p
            for a,qa in ((1,q1),(0,1-q1)): N[a]=N[a]+m*qa*(1-hz(x,a,p))
        S=N
    return 1-float(wt@(S[0]+S[1]))
def reg(T,q):
    def f(k):
        def g(h):
            p=np.full(len(h),q[0]) if k==1 else q[0]+q[1]*np.asarray(h[f"A{k-1}"],float)
            return np.c_[1-p,p]
        return Stochastic(g,f"s{k}",density_kind="known")
    return DynamicRegimen("late",tuple(f(k) for k in range(1,T+1)))
def FULL(s,T,n,q):
    # is the worst history unseen in the full sample too
    from cleverly.longitudinal.sequential import _fit_rows
    return proto.FULLD[-1]>=10
def one(a):
    T,n,q,m,s=a; proto.MODE=m; proto.LOG.clear()
    o=dict(reference="late",horizons=[T],outcome_learner=lr(),treatment_learner=lr(),random_state=0,n_folds=5,simultaneous=False)
    o.update(dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression()))
    try: r=LTMLE({"late":reg(T,q)},**o).fit(dr(T,n,s),outcome=[f"Y{k}" for k in range(1,T+1)],treatment=[f"A{k}" for k in range(1,T+1)],baseline=["W"])
    except Exception as e: return T,n,str(q),m,np.nan,np.nan,np.nan,np.nan,str(e)[:80]
    e=next(iter(r.estimates.values())); t=tr(T,q); ci=e.psi-1.96*e.plugin_std_error,e.psi+1.96*e.plugin_std_error
    return T,n,str(q),m,(1e6 if FULL(s,T,n,q) else max(x[2] for x in proto.LOG)),(e.psi-t)/e.plugin_std_error,ci[0]<=t<=ci[1],float(e.plugin_std_error),e.inference
if __name__=="__main__":
    k=int(sys.argv[1]); J=[(T,n,q,m,s) for m in sys.argv[2].split(",") for T,n in ((4,400),(4,1000)) for q in ((.5,0),(.2,.6)) for s in range(k)]
    with ProcessPoolExecutor(4) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=2)),columns="T n q m D z cov se inf".split())
    R.to_csv(f"benfold_{sys.argv[2]}.csv"); R["bin"]=pd.cut(R.D,[-1,5,10,30,1e9],right=False).astype(str); R["wh"]=R.inf!="influence_curve"; pd.set_option("display.width",200)
    print(R.groupby(["m","T","n","q","bin"]).agg(z=("z","mean"),sd=("z","std"),cov=("cov","mean"),se=("se","mean"),N=("z","count"),withheld=("wh","mean")).round(3).to_string()); print(R.inf.value_counts())
