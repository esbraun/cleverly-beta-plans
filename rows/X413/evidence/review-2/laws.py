from pathlib import Path
import sys,warnings
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression,LinearRegression
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
T=np.vstack([np.loadtxt(f"scratch/grid{i}.txt") for i in range(2)])
T=T[T[:,0].argsort(),1:]
src=Path("plans/rows/X413/evidence/rev2/rule2.py").read_text()
exec(src.split('if __name__')[0]+'I=RegularGridInterpolator'+src.split('I=RegularGridInterpolator')[1].replace("np.load(F)","T"))
exec(src[src.index("def scan"):src.index("def limit_bias")].replace("def scan","def extended").replace("ok=m<=25","ok=m<=50").replace("m[ok],qb","np.minimum(m[ok],25),qb"))
def run(j,n,s,p,b,u,t,B):
 r=np.random.default_rng(6490+j)
 out=[]
 for i in range(B):
    x=r.binomial(1,s,n)
    g=np.where(x,p,.5)
    a=r.binomial(1,g)
    y=r.binomial(1,np.where(x,np.where(a,t,u),b)) if b else r.normal(t*x*a,1)
    f=TMLE(cross_fit=False,estimands=("ey1",),outcome_learner=LogisticRegression(C=1e6) if b else LinearRegression(),treatment_learner=LogisticRegression(),g_bounds=(.005,.995),random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=g).single()
    e=f["ey1"]
    if not e.supplies_inference: continue
    D=np.asarray(e.influence_curve)**2
    q=np.asarray(f.nuisance.outcome.arms[1.]) if b else None
    args=(1/g,g,np.ones(n),q,D,D.sum(),n,1 if b else 4*y.std())
    out.append([e.ci[0]<=b*(1-s)+s*t<=e.ci[1],e.support.label=="supported",scan(*args)[0]<=1,extended(*args)[0]<=1])
 C,S,U,V=np.array(out).T
 def show(k):
    a=k.sum()
    if a==0:return "0"
    v=C[k].mean()
    return f"{a} {v:.4f} {np.sqrt(v*(1-v)/a):.4f}"
 print(j,show(C|~C),show(S),show(U),show(V),flush=True)
laws=[(3000,.32,.03,.04,.001,.05),(3000,.32,.03,.04,.04,.04),(4000,.2,.04,.02,.002,.04),(2000,.05,.03,0,0,3),(2000,.05,.03,0,0,0),(3000,.35,.03,.05,.005,.06)]
for j in map(int,sys.argv[2:]):run(j,*laws[j],int(sys.argv[1]))
