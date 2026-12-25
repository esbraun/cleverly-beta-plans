"""Three replicate designs: JK1 equal, JKn 2-3 per stratum, bootstrap (Rao-Wu). options: today / capped df only / full."""
import os; os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
import patchc
from scipy import stats
from multiprocessing import Pool
def design(kind,psu,rng):
    G=np.unique(psu); J=len(G)
    if kind=="JK1": return np.column_stack([np.where(psu==g,0.,J/(J-1)) for g in G]),dict(type="JK1")
    st=psu//2
    if kind=="JKn":
        return np.column_stack([np.where(psu==g,0.,np.where(st==g//2,2.,1.)) for g in G]),dict(type="JKn",strata="st")
    if kind=="boot":
        R=200; H=np.arange(J)//4; M=np.zeros((J,R))
        for h in np.unique(H):
            m=np.flatnonzero(H==h); nh=len(m)
            for r in range(R): M[m,r]=np.bincount(rng.integers(0,nh,nh-1),minlength=nh)*nh/(nh-1)
        return M[psu],dict(type="bootstrap",strata="h4")
def draw(seed,held,kind,per):
    rng=np.random.default_rng(seed); sizes=rng.integers(per//2,3*per//2+1,J); psu=np.repeat(np.arange(J),sizes); n=len(psu)
    pick=rng.permutation(J)[:held]
    s=np.isin(psu,pick).astype(float); w=rng.uniform(-1,1,n); a=rng.binomial(1,.5,n)
    y=w+a*(0.3+0.6*s+rng.normal(0,.6,J)[psu])+rng.normal(0,1,n)
    M,kw=design(kind,psu,rng)
    f=pd.DataFrame(dict(A=a,W=w,S=s,Y=y,psu=psu,wt=1.0,st=psu//2,h4=psu//4))
    f=pd.concat([f,pd.DataFrame(M,columns=[f"r{j}" for j in range(M.shape[1])])],axis=1)
    return f,ReplicateDesign(columns=tuple(f"r{j}" for j in range(M.shape[1])),**kw)
def one(x):
    kind,held,seed=x; f,d=draw(seed,held,kind,20); out=[]
    for t in ("today","full"):
        (patchc.on if t=="full" else patchc.off)()
        st=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","S"),weights="wt",replicates=d))
        e=st.identify(ConditionalContrast(Modifiers(["S"]),model=Linear(["S"]))).estimate(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,cross_fit=False,q_bounds=(-12.,14.)).estimates
        v=e["cate_projection[S]"]; b=v.psi-.6; se=np.sqrt(v.variance); df=v.reference_df or np.nan
        out.append((kind,held,t,b,se,df,v.supplies_inference,abs(b)<=stats.t.ppf(.975,df)*se if v.supplies_inference else False))
        if t=="full": o=out[0]; out.append((kind,held,"cap only",b,o[4],df,v.supplies_inference,abs(b)<=stats.t.ppf(.975,df)*o[4] if v.supplies_inference else False))
    return out
if __name__=="__main__":
    R=int(sys.argv[1])
    with Pool(4) as p: rows=sum(p.imap_unordered(one,[(k,h,s) for k in sys.argv[2:] for h in (1,2,4,6,10,20) for s in range(R)],8),[])
    d=pd.DataFrame(rows,columns="kind held t err se df shown cov".split())
    g=d.groupby(["kind","held","t"]).agg(n=("err","size"),sd=("err","std"),se=("se","mean"),df=("df","median"),shown=("shown","sum"),cov=("cov","sum")); g["cov|shown"]=g["cov"]/g.shown; print(g.round(3).to_string())
