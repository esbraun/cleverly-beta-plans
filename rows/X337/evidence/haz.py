"""Rare-event panel: hazard LTMLE and iterated-mean LTMLE, true outcome model, wrong treatment model."""
import sys; from repro import *
from cleverly.longitudinal import LTMLE
T=6
def hz(a,w,c): return np.minimum(np.exp(c+1.3*w+.5*a),.5)
class H(ClassifierMixin,BaseEstimator):
    seen=[]
    def __init__(self,c=-8.): self.c=c
    def fit(self,X,y,sample_weight=None): self.classes_=np.array([0.,1.]); self.n_features_in_=np.shape(X)[1]; H.seen.append((getattr(X,"columns",None),np.asarray(X)[:3])); return self
    def predict_proba(self,X):
        X=np.asarray(X,float); a=X[:,AI]; w=X[:,WI]; p=hz(a,w,self.c); return np.c_[1-p,p]
AI,WI=1,0
def draw(n,c,s):
    r=np.random.default_rng(s); w=np.clip(r.normal(size=n),-3,3); a=(r.random(n)<ex(w)).astype(float); d={"W":w,"A":a}
    alive=np.ones(n,bool); y=np.zeros(n)
    for t in range(1,T+1):
        e=alive&(r.random(n)<hz(a,w,c)); y=np.where(e,1.,y); alive&=~e; d[f"Y{t}"]=y.copy()
    return pd.DataFrame(d)
def ex(x): return 1/(1+np.exp(-x))
def one(n,c,s,alpha,wrong=True,tg="iterative"):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        r=LTMLE({"t":1,"c":0},reference="c",horizons=[T],survival_model="hazard",targeting=tg,n_folds=1,outcome_learner=H(c),treatment_learner=G(wrong),alpha=alpha,simultaneous=False).fit(draw(n,c,s),outcome=[f"Y{t}" for t in range(1,T+1)],treatment="A",baseline=["W"])
    e=r.estimates; return [x for k in ("t","c") for x in (e[f"risk_regimen[{k} @ t={T}]"].psi,e[f"risk_regimen[{k} @ t={T}]"].se if hasattr(e[f"risk_regimen[{k} @ t={T}]"],"se") else e[f"risk_regimen[{k} @ t={T}]"].std_error)]+[len(ws)],r,ws
if __name__=="__main__":
    c=float(sys.argv[1]); n=int(sys.argv[2]); R=int(sys.argv[3])
    if R==0:
        o,r,ws=one(n,c,0,.9995); print(o,H.seen[0]); print([str(w.message)[:200] for w in ws]); print({k:getattr(v,"support",None) for k,v in r.estimates.items()}); sys.exit()
    w=np.clip(np.random.default_rng(0).normal(size=4*10**6),-3,3); Tr=[(1-(1-hz(a,w,c))**T).mean() for a in (1,0)]
    for wrong in (True,False):
        for al in (.9995,1-1e-9):
            Z=np.array([one(n,c,s,al,wrong)[0] for s in range(R)])
            print(f"c={c} n={n} R={R} g {'wrong' if wrong else 'right'} alpha={al}", [f"truth {Tr[i]:.5f} bias/se {(Z[:,2*i].mean()-Tr[i])/Z[:,2*i+1].mean():.2f}" for i in (0,1)],"warn",Z[:,-1].max(),flush=True)
