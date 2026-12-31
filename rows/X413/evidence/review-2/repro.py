from pathlib import Path
import warnings, numpy as np, pandas as pd
from scipy.special import ndtr
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from cleverly.longitudinal import LTMLE
from cleverly.learners import GLM
warnings.filterwarnings("ignore")
p=Path("plans/rows/X413/evidence/rev2")
s=(p/"rule2.py").read_text()
exec(s.split("if __name__")[0].replace("norm.cdf","ndtr"))
T=np.vstack([np.loadtxt(f"scratch/grid{i}.txt") for i in range(2)])
T=T[T[:,0].argsort(),1:]
exec("I=RegularGridInterpolator"+s.split("I=RegularGridInterpolator")[1].replace("np.load(F)","T"))
v=(p/"visits3.py").read_text()
exec(v[v.index("def counts"):v.index("def one")])
r=np.random.default_rng(892)
n=272
x=np.repeat([0,1,2],[64,128,80])
g=np.choose(x,[.5,.25,.5])
p2=np.choose(x,[.125,.5,.5])
d=pd.DataFrame(dict(X=x,A1=r.binomial(1,g),A2=r.binomial(1,p2),
    Y=r.binomial(1,.45,n),g0=1-g,g1=g,p0=1-p2,p1=p2))
for a in (d,d.iloc[::-1].reset_index(drop=True)):
    f=LTMLE({"always":1,"never":0},reference="never",n_folds=1,
        outcome_learner=DummyClassifier(strategy="prior"),pseudo_learner=GLM(),
        simultaneous=False,random_state=1).fit(a,outcome="Y",baseline=["X"],
        treatment=["A1","A2"],time_varying=[[],[]],
        treatment_probabilities={"A1":{0:"g0",1:"g1"},"A2":{0:"p0",1:"p1"}})
    e=next(e for k,e in f.estimates.items() if k.startswith("ey") and "always" in k)
    h,u=counts(f,"always",np.asarray(e.influence_curve),a,n)
    z=a.A1==1
    b=a.p1[z].to_numpy()
    w=1/(a.g1[z].to_numpy()**2*b)
    fixed=b[w==32].sum()*w.sum()/(2*w[w==32].sum())
    print(e.support.label,*np.round([*e.ci,h,u,fixed],6))
exec(s[s.index("def scan"):s.index("def limit_bias")].replace("def scan","def extended")
     .replace("ok=m<=25","ok=m<=50").replace("m[ok],qb","np.minimum(m[ok],25),qb"))
for j,n,s0,p0,b,l,t,B in [(6491,3000,.32,.03,.04,.04,.04,1200),
                          (8643,2000,.08,.04,.1,.12,.72,800)]:
    r=np.random.default_rng(j)
    diff=0
    out=[]
    for i in range(B):
        x=r.binomial(1,s0,n)
        g=np.where(x,p0,.5)
        a=r.binomial(1,g)
        y=r.binomial(1,np.where(x,np.where(a,t,l),b))
        single=j==6491
        f=TMLE(cross_fit=False,estimands=("ey1",) if single else ("ey1","ey0","ate"),
            outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),
            g_bounds=(.005,.995),random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),
            outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=g).single()
        e=f["ey1" if single else "ate"]
        truth=b if single else s0*(t-l)
        flags=[]
        for k in ([1] if single else [0,1]):
            G=g if k else 1-g
            q=np.asarray(f.nuisance.outcome.arms[float(k)])
            D=np.asarray(f["ey"+str(k)].influence_curve)
            A=D if single else (a==k)/G*(y-q)+q-q.mean()
            flags.append([fn(1/G,G,np.ones(n),q,d*d,d@d,n,1)[0]>1
                          for fn,d in [(scan,D),(scan,A),(extended,D)]])
        u,v,w=~np.any(flags,axis=0)
        diff+=int(u!=v)
        out.append([e.ci[0]<=truth<=e.ci[1],e.support.label=="supported",u,v,w])
    C,S,U,V,W=np.array(out).T
    print(j,S.sum(),U.sum(),C[U].sum(),V.sum(),C[V].sum(),W.sum(),diff)
