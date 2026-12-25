"""Single-visit LTMLE and one-step point TMLE: cost outcome with no treatment effect, wide bounds, true outcome model, wrong propensity."""
import sys, repro; from repro import *
from cleverly.longitudinal import LTMLE
repro.qfun=lambda a,w,kind: np.exp(6.5+1.2*w)
class QL(Q):
    def predict(self,X): return np.exp(6.5+1.2*np.asarray(X,float)[:,0])/self.rng
w=np.clip(np.random.default_rng(0).normal(size=4*10**6),-3,3); Tr=np.exp(6.5+1.2*w).mean(); B_=1e6; n=5000
class QP(Q):
    def predict(self,X): return np.exp(6.5+1.2*np.asarray(X,float)[:,WC])/self.rng
def se(e): return e.se if hasattr(e,"se") else e.std_error
mode=sys.argv[1]
for al in (.9995,1-1e-9):
    Z=[]
    for s in range(12 if mode=="lt" else 6):
        d=repro.draw(n,"cost",s)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if mode=="lt":
                r=LTMLE({"t":1,"c":0},reference="c",n_folds=1,outcome_learner=QL(0,B_),treatment_learner=G(True),alpha=al,simultaneous=False,q_bounds=(0,B_)).fit(d,outcome="Y",treatment="A",baseline=["W"])
                es=[r.estimates[k] for k in r.estimates if k.startswith("ey_regimen")]
            else:
                # W is the non-binary column of the point design
                class QQ(QP):
                    def predict(self,X): return np.exp(6.5+1.2*pick(X)[1])/self.rng
                r=TMLE(outcome_learner=QQ(0,B_),treatment_learner=G(True),n_folds=1,cross_fit=False,targeting=mode,alpha=al,q_bounds=(0,B_)).fit(d,outcome="Y",treatment="A",covariates=["W"]).single()
                es=[r["ey1"],r["ey0"]]
            Z.append([x for e in es[:2] for x in (e.psi,se(e))])
    Z=np.array(Z); print(mode,"n",n,"alpha",al,[f"bias/se {(Z[:,2*i].mean()-Tr)/Z[:,2*i+1].mean():.2f}" for i in (0,1)],flush=True)
