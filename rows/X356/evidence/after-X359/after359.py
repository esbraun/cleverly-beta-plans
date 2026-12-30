"""X356 after X359: how much the coding of the basis still moves the corrected form of X359 (declared probabilities, nearest index), and what that costs.
The basis (1, age, sex) of measure.py, in several codings, in three rules for the columns that Q_r is fitted on:
 user: as coded.  gs: orthonormal under the weights, constant first, then the declared order.  axes: the canonical basis of X356 rev 3.
Each result is mapped to (1, age - 50, sex) and compared with the user's rule at that coding ("centred").
python after359.py draws first_seed laws outcomes learners sizes codings rules   (PYTHONPATH = library, X359 evidence, X359 evidence-check, X356 evidence; FOLDS=5 cross-fits)"""
import os,sys,warnings,time,numpy as np
from multiprocessing import Pool
from scipy.special import expit
import additive as D,fixed as F,measure as M,addform as AF
from sklearn.ensemble import HistGradientBoostingRegressor,RandomForestRegressor
from sklearn.linear_model import LassoCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
_r=M.reduced
def reduced(k):
    if k=="hgb": return dict(reduced_outcome_learner=HistGradientBoostingRegressor(max_iter=200,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=20,early_stopping=False,random_state=0))
    if k=="rf": return dict(reduced_outcome_learner=RandomForestRegressor(300,min_samples_leaf=10,random_state=0))
    if k=="lasso": return dict(reduced_outcome_learner=make_pipeline(StandardScaler(),LassoCV(cv=5,max_iter=5000,random_state=0)))
    if k=="sl":
        from cleverly.learners import SuperLearner
        return dict(reduced_outcome_learner=SuperLearner(task="regression",random_state=0))
    return _r(k)
M.reduced=reduced
# columns: (1, x, sex) with x centred at 50 (or 0) -> coded columns phi@B
CODE={"centred":np.eye(3),"raw":np.array([[1,50.,0],[0,1,0],[0,0,1]]),"year":np.array([[1,1950.,0],[0,1,0],[0,0,1]]),"sodium":np.array([[1,140.,0],[0,.4,0],[0,0,1]]),"tempC":np.array([[1,37.,0],[0,.05,0],[0,0,1]]),"tempF":np.array([[1,98.2,0],[0,.09,0],[0,0,1]]),"unit":np.diag([1,1000.,.01]),"shift10":np.array([[1,10.,0],[0,1,0],[0,0,1]]),"flip":np.array([[1,0,1.],[0,1,0],[0,0,-1]]),"rawflip":np.array([[1,50.,1],[0,1,0],[0,0,-1]]),"mix":np.array([[1,0,0],[0,1,.1],[0,5,-1.]]),"swap":np.array([[1.,0,0],[0,0,1],[0,1,0]])}
def gs(phi):
    n=len(phi);Q,R=np.linalg.qr(phi/np.sqrt(n));S=np.linalg.inv(R);return S*np.sign(np.diag(S))
def axes(phi):
    import canon;return canon.canon(phi,np.ones(len(phi)))
RULE={"user":lambda p:np.eye(p.shape[1]),"gs":gs,"axes":axes}
def go(t):
    law,out,k,n,s,cs,rs=t;warnings.simplefilter("ignore");r=np.random.default_rng([s,n]);f,_=M.draw(law,out,n,r);A,y,span,phi,q,g,T=F.prep(f,law,out)
    G=[1-g,g];h=[-phi/G[0][:,None],phi/G[1][:,None]];pick=lambda u:np.where((A==1)[:,None] if u[0].ndim==2 else A==1,u[1],u[0]);H=pick(h);Mi=np.linalg.inv(phi.T@phi/n)
    e,S=D.solve(y,pick(q),H,np.zeros(3))
    if abs(S/np.sqrt((H**2).mean(0))).max()>1e-9 or abs(e@H.T).max()>30: return None
    Q=[expit(q[a]+h[a]@e) for a in(0,1)];tau=Q[1]-Q[0];b0=Mi@(phi.T@tau/n);o={}
    J=np.diag([1,10. if law in M.TWO else 1.,1])   # the modifier enters with SD 10 in every law, so CODE gives the named SDs
    # prep centres age and sex at their sample means: phi@J is (1, age - 50, sex)
    if law not in M.TWO: J[0,1]=f.age.mean()-50;J[0,2]=f.sex.mean()
    K=np.linalg.inv(J)
    def rep(C): b=b0-Mi@C.mean(0);E=(phi*(tau-phi@b)[:,None]+H*(y-pick(Q))[:,None]-C)@Mi.T;return K@b*span,(E@K.T).std(0,ddof=1)/np.sqrt(n)*span
    o["tmle",""]=rep(np.zeros_like(phi))
    for c in cs:
        for w in rs:
            if w!="user" and c!=cs[0] and os.environ.get("GS1"): continue   # GS1=1: the design rules at the first coding only, where gsinv.py shows that they agree
            B=J@CODE[c];p=phi@B;o['rcond',c]=1/np.linalg.cond(p.T@p/n);L=B@RULE[w](p);o[w,c]=rep(AF.Cof(A,y,Q,phi@L,G,k,"n")@np.linalg.inv(L))
    return o
if __name__=="__main__":
    m,s0=map(int,sys.argv[1:3]);L=[x.split(",") for x in sys.argv[3:9]];z=lambda v,f=".3f":" ".join(f"{x:{f}}" for x in v)
    with Pool(4) as p:
        for l in L[0]:
            for out in L[1]:
                tr=M.truth(out,l).copy()
                if l not in M.TWO: tr[0]+=50*tr[1]
                else: tr[1]/=10
                for k in L[2]:
                    for n in map(int,L[3]):
                        t0=time.time();X=[x for x in p.imap_unordered(go,[(l,out,k,n,s0+s,L[4],L[5]) for s in range(m)],1) if x];RC={k[1]:[x.pop(k) for x in X] for k in [q for q in X[0] if q[0]=='rcond']};print(f"\n{l} {out} {k} n={n} folds {F.FOLDS}: fits {len(X)}/{m} ({time.time()-t0:.0f}s)",flush=True)
                        print("  smallest reciprocal condition, and fits the rank check admits (1e-10):",*[f"{c} {min(v):.0e} {sum(a>1e-10 for a in v)}" for c,v in RC.items()])
                        sd=np.array([x["tmle",""][0] for x in X]).std(0);ref=("user",L[4][0])
                        for a in X[0]:
                            b=np.array([x[a][0] for x in X]);se=np.array([x[a][1] for x in X]);d=np.array([abs(x[a][0]-x[ref][0])/x[ref][1] for x in X])
                            print(f"  {a[0]:5s}{a[1]:8s} cover",z((abs(b-tr)<1.96*se).mean(0)),"| spread/tmle",z(b.std(0)/sd),"| SE/spread",z(se.mean(0)/b.std(0)),"| move in SE: med",z(np.median(d,0),".2g"),"max",z(d.max(0),".2g"),flush=True)
