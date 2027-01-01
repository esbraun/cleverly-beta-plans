import os,sys; os.chdir(os.environ["TMLE"]); sys.path[:0]=[os.environ["PROBES"]]
import alt,warnings
from real import np,pd,t,LTMLE,LinearRegression,LogisticRegression
from unittest.mock import patch
from multiprocessing import Pool
names=("b","a","g","x","gx","ag","ax","agx"); sd=.3*.7; sd=sd**.5
truth={"ag":-.4*sd}
F={c:alt.make(c) for c in(1e-9,1e-6)}
def one(s):
    warnings.simplefilter("ignore")
    rng=np.random.default_rng([417,s]); n=500
    a=rng.integers(2,size=n); w=(rng.random(n)<.3); v=rng.normal(size=n)
    rare=(a==1)&w; y=np.where(rare,(rng.random(n)<.02)*rng.uniform(0,10,n),rng.uniform(0,1,n))
    out=[]
    for f,c in ((np.float64,1e-9),(np.float32,1e-9),(np.float32,1e-6)):
        g=((w-.3)/sd).astype(f); x=v.astype(f); gx=g*x
        d=pd.DataFrame(dict(A=a,Y=y,G=g.astype(float),X=x.astype(float),GX=gx.astype(float)))
        def design(l,time,h):
            A=np.full(len(h),float(l=="always")); q=h[["G","X","GX"]].to_numpy(float); B=np.c_[np.ones(len(h)),q]
            return np.c_[B[:,:1],A,q,A*q[:,0],A*q[:,1],A*q[:,2]]
        msm=t["MSM"](design=design,terms=names,design_kind="known",link="identity")
        with patch("cleverly._model_scope._row_support",F[c]):
          r=LTMLE({"always":1,"never":0},n_folds=1,random_state=0,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),q_bounds=(-1.,12.),msm=msm).fit(d,treatment=["A"],baseline=["G","X","GX"],outcome="Y")
        e=r.estimates["msm_regimen[ag]"]
        out.append((e.ci[0]<=truth["ag"]<=e.ci[1]) if e.supplies_inference else None)
    return (not y[(a==1)&w].any(),*out)
if __name__=="__main__":
    with Pool(4) as p: R=p.map(one,range(400))
    for k,l in((1,"float64"),(2,"float32"),(3,"float32 cut 1e-6")):
      for flat in(True,False):
        q=[r[k] for r in R if r[0]==flat]; print(l,"group all zero" if flat else "other",len(q),"shown",sum(z is not None for z in q),"covers",sum(z is True for z in q))
