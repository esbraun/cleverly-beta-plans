"""Thin level held by few PSUs: replicate-linearized vs cluster fit of the same data, both arms present."""
import os; os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
from multiprocessing import Pool
def draw(seed,held,per=20,icc=0.6):
    rng=np.random.default_rng(seed); n=J*per; psu=np.repeat(np.arange(J),per)
    s=(psu<held).astype(float); w=rng.uniform(-1,1,n); a=rng.binomial(1,.5,n)
    u=rng.normal(0,icc,J)[psu]   # cluster-varying effect, mean zero
    y=w+a*(0.3+0.6*s+u)+rng.normal(0,1,n)
    f=pd.DataFrame(dict(A=a,W=w,S=s,Y=y,psu=psu,wt=1.0))
    return pd.concat([f,pd.DataFrame({f"jk{g}":np.where(psu==g,0.,J/(J-1)) for g in range(J)})],axis=1)
def one(x):
    held,seed=x; f=draw(seed,held); out=[]
    for t,r,c in (("rep",1,None),("clus",None,1)):
        e=effect(f,r,c).estimate(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,cross_fit=False,q_bounds=(-12.,14.)).estimates
        v=e["cate_projection[S]"]; lo,hi=v.ci if v.supplies_inference else (np.nan,)*2
        out.append((held,t,v.psi-.6,np.sqrt(v.variance),v.stamped_df or np.inf,v.supplies_inference,lo<=.6<=hi))
    return out
if __name__=="__main__":
    with Pool(4) as p: rows=sum(p.imap_unordered(one,[(h,s) for h in (1,2,3,4,8,20) for s in range(int(sys.argv[1]))],8),[])
    d=pd.DataFrame(rows,columns="held t err se df shown cov".split())
    g=d.groupby(["held","t"]).agg(n=("err","size"),sd=("err","std"),se=("se","mean"),df=("df","median"),shown=("shown","sum"),cov=("cov","sum")); g["cov|shown"]=g["cov"]/g.shown; print(g.round(3).to_string())
