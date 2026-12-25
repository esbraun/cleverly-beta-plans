"""1-nearest-neighbour version of seq.py with a third arm at 1e-9. Two-visit iterated-mean LTMLE, cost outcome to 1e6: today's pair against the rule (observation weights, the node's followers)."""
import sys, repro; from repro import *
from cleverly.longitudinal import LTMLE; import cleverly.longitudinal.sequential as sq, cleverly.fluctuation.iterative as it
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
B=[5e-4,1-5e-4]; RULE=[False]; it.shrink_probabilities=lambda p,a: np.clip(np.asarray(p,float),*B); S=sq.solve_fluctuation
def r(y):
    if y.sum()<=0: return 5e-4
    E=y.sum()**2/(y*y).sum(); return min(5e-4,y.mean()/(np.sqrt(E)*max(1,np.log(E))))
def wrapped(y,init,sub,w,obs=None,**k):
    z=np.clip(np.asarray(y)[obs],0,1); B[:]=(r(z),1-r(1-z)) if RULE[0] else (5e-4,1-5e-4)
    if RULE[0]==2: B[:]=(1e-9,1-1e-9)
    return S(y,init,sub,w,obs,**k)
sq.solve_fluctuation=wrapped
from sklearn.neighbors import KNeighborsClassifier as KC, KNeighborsRegressor as KR; P0=float(sys.argv[5])
mode,n,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); B_=1e6
f=lambda w: np.exp(6.5+1.2*w)
class QL(Q):
    def predict(self,X): return f(np.asarray(X,float)[:,0])/B_
class QB(QC):
    def predict_proba(self,X): p=np.minimum(P0*np.exp(1.3*np.asarray(X,float)[:,0]),.9); return np.c_[1-p,p]
    def predict(self,X): return self.predict_proba(X)[:,1]
class GG(G):
    def predict_proba(self,X): w=np.asarray(X,float)[:,0]; p=np.full(len(w),.5) if self.wrong else 1/(1+np.exp(-.7*w)); return np.c_[1-p,p]
def se(e): return e.se if hasattr(e,"se") else e.std_error
w=np.clip(np.random.default_rng(0).normal(size=4*10**6),-3,3); Tr=f(w).mean() if mode=="bias" else np.minimum(P0*np.exp(1.3*w),.9).mean()
Z=[]
for s in range(a,b):
    q=np.random.default_rng(s); w=np.clip(q.normal(size=n),-3,3); e=1/(1+np.exp(-.7*w)); A1=(q.random(n)<e)*1.; L=q.normal(size=n); A2=(q.random(n)<e)*1.
    y=f(w)*q.gamma(4,.25,n) if mode=="bias" else (q.random(n)<np.minimum(P0*np.exp(1.3*w),.9))*1.
    d=pd.DataFrame(dict(W=w,A1=A1,L=L,A2=A2,Y=y)); o=[]
    k=dict(outcome_learner=QL(0,B_),pseudo_learner=QL(0,B_),q_bounds=(0,B_),treatment_learner=GG(True)) if mode=="bias" else dict(outcome_learner=KC(1),pseudo_learner=KR(1),treatment_learner=GG(False))
    for RULE[0] in (0,1,2):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res=LTMLE({"t":1,"c":0},reference="c",n_folds=2,random_state=0,simultaneous=False,**k).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L"]])
        o+=[x for m in "tc" for x in (res.estimates[f"ey_regimen[{m}]"].psi,se(res.estimates[f"ey_regimen[{m}]"]))]
    Z.append(o)
Z=np.array(Z); np.save(f'sk_{n}_{P0}_{a}.npy',Z)
for i,nm in enumerate(("now","rule","tiny")): print(mode,n,len(Z),nm,[f"bias/se {(Z[:,4*i+2*j].mean()-Tr)/Z[:,4*i+2*j+1].mean():.2f} sd ratio {Z[:,4*i+2*j].std()/Z[:,2*j].std():.3f}" for j in (0,1)],flush=True)
