"""The exact-fit silent rule on hard inputs: flags, and the drop in working variance. Needs PYTHONPATH=the cleverly-tmle checkout."""
import warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd, proto2 as P
from cleverly.longitudinal import StructuralNestedMean, structural as S
from cleverly.learners import GLM
from exact_fit import exact
n=2000
def fit(f,feat,kind):
    G=lambda k:GLM(family=k)
    return StructuralNestedMean(None,blip_features=feat,n_folds=5,random_state=1,simultaneous=False,outcome_learner=G('binomial' if kind=='bin' else 'gaussian'),treatment_learner=G('binomial'),regression_learner=G('gaussian')).fit(f,outcome='Y',treatment=['A1','A2'],baseline=['W'],time_varying=[[],['L2']],family='binomial' if kind=='bin' else 'gaussian')
def drop(res):
    st,sol,data=P.CAP['stage'],P.CAP['sol'],P.CAP['data']; w=sol.weights
    F=np.column_stack([exact(np.hstack([S._phi(data,nd),st.z[nd.time-1]]),w,st.y) for nd in P.CAP['nodes']])
    r=np.column_stack(sol.residuals); Sig=(w[:,None]*r).T@r/w.sum(); out={}
    names=[k for k in res.estimates if k.startswith('blip[')]
    for i,k in enumerate(names):
        h=np.linalg.solve(sol.gram.T,np.eye(len(names))[i]); C=np.column_stack([w*(st.z_res[(t,t)]@h[st.offsets[t-1]:st.offsets[t]]) for t in (1,2)])
        v=lambda C:np.einsum('it,ts,is->',C,Sig,C); out[k]=1-v(np.where(F,0,C))/v(C)
    return F.sum(0),out
def base(rng,K):
    W=rng.normal(size=n); A1=rng.integers(0,2,n); L2=rng.normal(size=n); A2=rng.integers(0,2,n); i=np.flatnonzero(A1==1); A2[i]=0; t=rng.choice(i,K,replace=False); A2[t]=1
    return W,A1,L2,A2,t
rng=np.random.default_rng(4); W,A1,L2,A2,t=base(rng,12); LF=['A1','L2',('A1','L2')]
zi=np.where(rng.random(n)<.35,rng.exponential(size=n),0.); b=(rng.random(n)<.3)*1.; cnt=rng.integers(0,3,n)*1.
def case(name,y,feat2,kind):
    f=pd.DataFrame(dict(W=W,A1=A1,L2=L2,A2=A2,Y=y))
    try: res=fit(f,{1:[],2:feat2},kind)
    except Exception as e: print(name,'refused',str(e)[:90]); return
    F,d=drop(res)
    r=P.CAP['sol'].residuals[1]; print(f"{name}: residual SD thin {np.sqrt(np.mean(r[t]**2)):.3f} all {r.std():.3f}; flagged by node {F}; variance drop "+', '.join(f"{k[5:-1]} {v:.3f}" for k,v in d.items()),flush=True)
def put(y,v): y=y.copy(); y[t]=v; return y
if __name__=='__main__':
    case('zero-inflated, 12 rows 0, continuous feature',put(zi,0),LF,'gau')
    case('binary, 12 rows 0, continuous feature',put(b,0),LF,'bin')
    case('binary, separated by L2, not constant',put(b,(L2[t]>0)*1.),LF,'bin')
    case('counts 0 to 2, 12 rows 0, additive features',put(cnt,0),['A1','L2'],'gau')
    case('counts 0 to 2, 12 rows 2, feature A1',put(cnt,2),['A1'],'gau')
    case('zero-inflated, 11 of 12 rows 0',put(zi,np.r_[np.zeros(11),1.]),['A1'],'gau')
    y=b.copy(); k=A1==1; y[k]=A2[k]; case('Y = A2 wherever A1 = 1',y,['A1'],'bin')
