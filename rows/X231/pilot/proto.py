"""X231 prototype: shipped SNMM variance against leverage-corrected residuals."""
import sys, json, warnings
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np, pandas as pd
from scipy.stats import binom
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean
from cleverly.longitudinal import structural as S
from cleverly.exceptions import CleverlyError
P=.0005141505829491666; N=2000
KEYS=("blip[A1:1:intercept]","blip[A2:1:intercept]","blip[A2:1:A1]","ate_regimen[a vs n]")
C=np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,1.]]); TRUTH=np.array([2,.5,.7,3.2])
box={}
_solve=S._solve
def solve(stage,w):
    s=_solve(stage,w); box['s']=(stage,s); return s
S._solve=solve
def curves(stage,sol):
    w=sol.weights; n=len(w); T=len(stage.y_res); off=stage.offsets; Pn=off[-1]
    A=np.zeros((n,T,Pn)); D=np.zeros((n,T,Pn)); r=np.zeros((n,T))
    for t in range(1,T+1):
        A[:,t-1,off[t-1]:off[t]]=w[:,None]*stage.z_res[(t,t)]
        r[:,t-1]=stage.y_res[t-1]
        for j in range(t,T+1):
            D[:,t-1,off[j-1]:off[j]]=stage.z_res[(t,j)]
            r[:,t-1]-=stage.z_res[(t,j)]@sol.psi[j-1]
    Gi=np.linalg.inv(sol.gram)
    H=np.einsum('ntp,pq,nsq->nts',D,Gi,A)/n
    I=np.eye(T)-H
    out={'plain':r,'hc3':np.linalg.solve(I,r[...,None])[...,0]}
    ev,V=np.linalg.eig(I)
    half=np.real(np.einsum('nij,nj,njk->nik',V,ev.astype(complex)**-.5,np.linalg.inv(V)))
    out['hc2']=np.einsum('nij,nj->ni',half,r)
    return {k:np.linalg.solve(sol.gram,np.einsum('ntp,nt->np',A,v).T).T for k,v in out.items()}, H
def frame(cell,rng):
    # cell: rare10 (A1=1,A2=0 rare), rare11 (A1=1,A2=1 rare), dense; kmin conditions K>=6
    r={'rare10':1-2*P,'rare11':2*P,'dense':.5}[cell]
    st=np.array([(w,a,b) for w in(0,1) for a in(0,1) for b in(0,1)])
    w,a,b=st.T; p=.25+.5*w; g=.5+(r-.5)*a
    joint=.5*np.where(a,p,1-p)*np.where(b,g,1-g)
    if cell=='dense': idx=rng.choice(8,size=N,p=joint); k=-1
    else:
        hit=(a==1)&(b==(0 if cell=='rare10' else 1)); m=joint[hit].sum()
        k=int(binom.ppf(rng.uniform(binom.cdf(5,N,m),1),N,m)); k=max(k,6)
        q=joint*hit; q2=joint*~hit
        idx=rng.permutation(np.r_[rng.choice(8,size=k,p=q/q.sum()),rng.choice(8,size=N-k,p=q2/q2.sum())])
    w,a,b=st[idx].T; l=w+a+rng.normal(size=N)
    return pd.DataFrame(dict(W=w,A1=a,L2=l,A2=b,Y=w+l+a+(.5+.7*a)*b+rng.normal(size=N))),k
def one(arg):
    cell,i=arg; rng=np.random.default_rng([231,{'rare10':1,'rare11':2,'dense':3}[cell],i+1]); f,k=frame(cell,rng)
    try:
        with warnings.catch_warnings(record=True) as c:
            warnings.simplefilter('always')
            res=StructuralNestedMean({"a":1,"n":0},reference="n",blip_features={1:[],2:["A1"]},outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),n_folds=5,random_state=i,simultaneous=False).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],family="gaussian")
    except CleverlyError as e: return dict(cell=cell,k=k,err=type(e).__name__)
    cv,H=curves(*box['s']); out=dict(cell=cell,k=k,warn=len(c),hmax=float(np.max(np.trace(H,axis1=1,axis2=2))),e={})
    for name,ic in cv.items():
        rows=[]
        for q,key in enumerate(KEYS):
            e=res.estimates[key]; curve=ic[:,q] if q<3 else ic@C[q]
            ne=replace(e,influence_curve=curve,variance=float(np.var(curve,ddof=1)/N))
            if name=='plain':
                assert np.isclose(ne.variance,e.variance) and np.allclose(ne.ci,e.ci)
            lo,hi=ne.ci; rows.append([e.psi-TRUTH[q],ne.std_error,int(lo<=TRUTH[q]<=hi),hi-lo,ne.effective_df])
        out['e'][name]=rows
    return out
if __name__=='__main__':
    R=int(sys.argv[1])
    for cell in sys.argv[2:]:
        with ProcessPoolExecutor(int(__import__('os').environ.get('J','4'))) as ex: rows=list(ex.map(one,[(cell,i) for i in range(R)],chunksize=20))
        ok=[x for x in rows if 'e' in x]
        json.dump(rows,open(f'/tmp/x231/{cell}.json','w'))
        print(cell,'ok',len(ok),'refused',len(rows)-len(ok),'warned',sum(x['warn']>0 for x in ok),'hmax',np.mean([x['hmax'] for x in ok]).round(3))
        for v in ('plain','hc2','hc3'):
            a=np.array([x['e'][v] for x in ok]); sd=a[:,:,0].std(0)
            print(' ',v,'cov',a[:,:,2].mean(0).round(4),'SEratio',(a[:,:,1].mean(0)/sd).round(3),'rmsSE',(np.sqrt((a[:,:,1]**2).mean(0))/sd).round(3),'width',a[:,:,3].mean(0).round(3),'df',np.median(a[:,:,4],0).round(1),flush=True)
