"""X231 prototype 2: unit-share form IC*=(I-M_i)^{-1/2} IC_i, with Bell-McCaffrey df for the stacked equations."""
import sys, json, warnings, os
from collections import Counter
import proto as p, numpy as np, pandas as pd
from proto import *
from cleverly.inference.influence import LeverageCorrection
def isqrt(A):  # Denman-Beavers, batched
    Y=A.copy(); Z=np.broadcast_to(np.eye(A.shape[-1]),A.shape).copy()
    for _ in range(12):
        Y,Z=.5*(Y+np.linalg.inv(Z)),.5*(Z+np.linalg.inv(Y))
    return Z
def pieces(stage,sol):
    w=sol.weights;n=len(w);T=len(stage.y_res);off=stage.offsets;Pn=off[-1]
    A=np.zeros((n,T,Pn));D=np.zeros((n,T,Pn));r=np.zeros((n,T))
    for t in range(1,T+1):
        A[:,t-1,off[t-1]:off[t]]=w[:,None]*stage.z_res[(t,t)]; r[:,t-1]=stage.y_res[t-1]
        for j in range(t,T+1):
            D[:,t-1,off[j-1]:off[j]]=stage.z_res[(t,j)]; r[:,t-1]-=stage.z_res[(t,j)]@sol.psi[j-1]
    return A,D,r
def corrected(stage,sol):
    A,D,r=pieces(stage,sol); n,T,Pn=A.shape
    M=np.linalg.solve(sol.gram,np.einsum('ntp,ntq->npq',A,D))/n
    R=isqrt(np.eye(Pn)-M)
    ic=np.einsum('npq,nq->np',R,sol.psi_curve)
    ic[sol.psi_curve==0]=0
    Om=(r*sol.weights[:,None]).T@r/n
    L=np.linalg.solve(sol.gram,np.moveaxis(A,1,2))   # n,P,T
    V=np.einsum('npt,ts,nqs->npq',L,Om,L)
    return ic,M,R,V
def bm(c,M,R,V):
    x=np.einsum('npq,p->nq',R,c); Vs=V.sum(0)
    a=np.einsum('npq,nq->np',V,x); m=np.einsum('npq,np->nq',M,x)   # V_i x_i ; M_i' x_i
    d=np.einsum('np,np->n',x,a)
    U=np.hstack([a,m]); P=M.shape[1]; W=np.block([[np.zeros((P,P)),-np.eye(P)],[-np.eye(P),Vs]])
    UW=U@W; diag=np.einsum('np,np->n',UW,U); S=W@(U.T@U)
    return (d+diag).sum()**2/((d*d).sum()+2*(d*diag).sum()+np.trace(S@S))
def r04b(rng):
    s=lambda v:1/(1+np.exp(-v)); out=[];w=u=a=l=b=None
    keep=[];hits=[]
    # K ~ Bin(N,P)|K>=6; hits/misses by rejection from big blocks
    k=int(binom.ppf(rng.uniform(binom.cdf(5,N,.000514150583),1),N,.000514150583));k=max(k,6)
    H=[];Ms=[]
    while sum(len(h) for h in H)<k or not Ms:
        m=20000;w=rng.normal(size=m);u=rng.normal(size=m);a=(rng.uniform(size=m)<s(w)).astype(float);l=w+a+u
        b=(rng.uniform(size=m)<s(.5*l+6.4*a)).astype(float);h=(a==1)&(b==0);X=np.c_[w,a,l,b]
        H.append(X[h]);Ms.append(X[~h][:N])
    X=np.r_[np.vstack(H)[:k],Ms[0][:N-k]];X=X[rng.permutation(N)];w,a,l,b=X.T
    return pd.DataFrame(dict(W=w,A1=a.astype(int),L2=l,A2=b.astype(int),Y=w+l+a+(.5+.7*a)*b+rng.normal(size=N))),k
CODE={'rare10':1,'rare11':2,'dense':3,'r04b':4}
def one(arg):
    cell,i=arg; rng=np.random.default_rng([2312,CODE[cell],i+1]); f,k=r04b(rng) if cell=='r04b' else frame(cell,rng)
    try:
        with warnings.catch_warnings(record=True) as cw:
            warnings.simplefilter('always')
            res=StructuralNestedMean({"a":1,"n":0},reference="n",blip_features={1:[],2:["A1"]},outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),n_folds=5,random_state=i,simultaneous=False).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],family="gaussian")
    except CleverlyError as e: return dict(k=k,err=str(e)[:60])
    stage,sol=p.box['s']; ic,M,R,V=corrected(stage,sol)
    if i<3:
        old=curves(stage,sol)[0]['hc2']; print('form check',np.abs(old-ic).max(),flush=True)
    out=dict(k=k,warn=len(cw),e={})
    for name,cur in (('plain',sol.psi_curve),('hc2',ic),('hc2bm',ic)):
        rows=[]
        for q,key in enumerate(KEYS):
            e=res.estimates[key];c=cur[:,q] if q<3 else cur@C[q]
            ne=replace(e,influence_curve=c,variance=float(np.var(c,ddof=1)/N)); b=np.nan
            if name=='hc2bm':
                b=float(bm(C[q],M,R,V)); ne=replace(ne,leverage=LeverageCorrection(factor_count=b+1,label_count=b+1,allowance=0.,scales_variance=False))
            lo,hi=ne.ci;rows.append([e.psi-TRUTH[q],ne.std_error,int(lo<=TRUTH[q]<=hi),hi-lo,ne.effective_df,b])
        out['e'][name]=rows
    return out
if __name__=='__main__':
    R_=int(sys.argv[1])
    for cell in sys.argv[2:]:
        with ProcessPoolExecutor(4) as ex: rows=list(ex.map(one,[(cell,i) for i in range(R_)],chunksize=20))
        json.dump(rows,open(f'/tmp/x231/p2_{cell}.json','w'));ok=[x for x in rows if 'e' in x]
        print(cell,'ok',len(ok),Counter(x['err'] for x in rows if 'err' in x).most_common(3))
        for v in ('plain','hc2','hc2bm'):
            a=np.array([x['e'][v] for x in ok]);sd=a[:,:,0].std(0)
            print(' ',v,'cov',a[:,:,2].mean(0).round(4),'rmsSE',(np.sqrt((a[:,:,1]**2).mean(0))/sd).round(3),'width',a[:,:,3].mean(0).round(3),'df',np.median(a[:,:,4],0).round(1),'bm',np.median(a[:,:,5],0).round(1),flush=True)
