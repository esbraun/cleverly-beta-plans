"""One-pass prototype on the study's limit construction: reported over true SD at n=200,000 (projection on the GLM mechanism's scores), beside 4,000 rows."""
import sys;sys.path.insert(0,sys.argv[1]);sys.path.insert(0,sys.argv[2])
import est as E,inspect,numpy as np
from scipy.special import logit
from sklearn.linear_model import LogisticRegression as L
from tests.studies import projection_methods_law as W
s=inspect.getsource(E.one); assert "if se: return" in s
exec(s.replace("if se: return b*span,(D@Mi).std(0,ddof=1)/np.sqrt(n)*span","if se: return D@Mi,gs"),E.__dict__)
for r in range(4):
    n=200000;f=W.sample(n,np.random.default_rng([77,r]));A,Y,w1,w2=[f[k].to_numpy(float) for k in("A","Y","W1","W2")]
    m=L(C=np.inf,max_iter=2000,tol=1e-8).fit(np.c_[A,w1],Y);q=[logit(m.predict_proba(np.c_[np.full(n,a),w1])[:,1]) for a in(0.,1.)]
    X=np.c_[w1,w2];g=L(C=np.inf,max_iter=2000,tol=1e-8).fit(X,A).predict_proba(X)[:,1]
    D,gs=E.one(A,Y,1.,np.c_[np.ones(n),w1],q,g,np.eye(2),"cubic",se=True,g_lo=.01)
    S=np.c_[np.ones(n),X]*(A-gs)[:,None];R=D-S@np.linalg.lstsq(S,D,rcond=None)[0];print(r,(D.std(0)/R.std(0)).round(3),flush=True)
