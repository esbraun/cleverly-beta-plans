import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0,'.')
from t12c import *
import t12
def pr(f,p):
    from sklearn.dummy import DummyClassifier
    from t12 import TMLE,GLM
    d=L.Design("whole",1,p,p+1,"logistic","logit")
    return TMLE(outcome_learner=L.outcome_learner(d),treatment_learner=DummyClassifier(strategy="prior"),cross_fit=False,simultaneous=False,random_state=0,n_jobs=1,estimands=("ate","ey1","ey0","rr","or"),reference=0).fit(f,outcome="Y",treatment="A",covariates=[f"W{i}" for i in range(p)],id="cluster").single()
def one(s,J,law,p):
    import warnings; warnings.simplefilter('ignore')
    r=np.random.default_rng([77,s+1,J,p]); m=20;c=np.repeat(np.arange(J),m);n=c.size
    w=r.normal(size=(J,p))[c]; ps=r.uniform(*law[1:],J) if law[0]=="u" else r.beta(law[1],law[1],J); a=(r.random(n)<ps[c]).astype(int)
    u0=r.uniform(.1,.7,J)[c];u1=r.uniform(.2,.8,J)[c]
    f=L._covariate_frame(w);f["A"]=a;f["Y"]=(r.random(n)<np.where(a==1,u1,u0)).astype(float);f["cluster"]=c
    x=pr(f,p); return [v for q,t in T.items() for e in [x[q]] for v in (e.ci[0]<=t<=e.ci[1],np.log(e.psi/t) if q in("rr","or") else e.psi-t,e.std_error)]
R=2000
for J,law,p in ((68,("b",.25),10),(68,("b",.25),20),(50,("u",.1,.9),20)):
    x=np.array(Parallel(4)(delayed(one)(s,J,law,p) for s in range(R)),float)
    print(J,law,p,[(q,round(x[:,3*i].mean(),4),round(x[:,3*i+2].mean()/x[:,3*i+1].std(ddof=1),4)) for i,q in enumerate(T)],flush=True)
