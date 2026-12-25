"""Adds to proto: the row form (S O^-1)^(1/2) of the root, and the silent share of each estimate."""
import numpy as np
from proto import *
import proto
def rowroot(stage,sol):
    U,D=designs(stage); w=sol.weights; n=len(w); r=np.column_stack(sol.residuals); T=r.shape[1]
    Uw=U*w[:,None,None]; Gi=np.linalg.inv(sol.gram)/n; Sig=(w[:,None]*r).T@r/w.sum()
    E=D@Gi                                  # r_i pulled by the summed score
    V=np.einsum('itp,ts,isq->pq',Uw,Sig,Uw)
    X=E@np.swapaxes(Uw,1,2)@Sig              # E_i U_i' S
    O=Sig-X-np.swapaxes(X,1,2)+E@V@np.swapaxes(E,1,2)
    ev,Q=np.linalg.eigh(Sig); h=(Q*np.sqrt(ev))@Q.T; hi=(Q/np.sqrt(ev))@Q.T
    a,q=np.linalg.eigh(hi@O@hi); a=np.maximum(a,1e-10)
    # (S O^-1)^(1/2) = S^(1/2) (S^(1/2) O^-1 S^(1/2))^(1/2) S^(-1/2)
    R=h@((q/np.sqrt(a)[:,None,:])@np.swapaxes(q,1,2))@hi
    s=np.einsum('itp,its,is->ip',Uw,R,r); return n*s@Gi.T
def silent_flags(design,w,y):
    rows=np.flatnonzero(w>0); one=np.ones((len(y),1),bool)
    cells,low,high=L._distinct_cells(design[:,None,:],w[:,None],one,y[:,None],rows)
    sc=np.linalg.norm(cells,axis=0); sc=np.where(sc>0,sc,1.); c=cells/sc; silent=high==low
    if not L._null_space(c[~silent]).shape[1]: return np.zeros(len(y),bool)
    alone=silent&(L._leverages(c,np.ones(len(c),bool))>1-1e-8)
    known=np.unique(np.concatenate([low,high]))
    if known.size<=2: alone|=L._separated(c,silent,~silent,np.where(low==known[-1],1.,-1.))
    N=L._null_space(c[~alone])
    if not N.shape[1]: return np.zeros(len(y),bool)
    d=design/sc; return np.linalg.norm(d@N,axis=1)>1e-6*np.linalg.norm(d,axis=1)
def shares(res,names):
    st,sol,data=CAP['stage'],CAP['sol'],CAP['data']; y=st.y; w=sol.weights
    n=data.n; flags=[silent_flags(np.hstack([S._phi(data,node),st.z[node.time-1]]),w,y) for node in CAP['nodes']]
    blips=[k for k in res.estimates if k.startswith('blip[')]
    mu=sol.mu0_loading; P=st.offsets[-1]; load={b:np.eye(P)[i] for i,b in enumerate(blips)}; load['ey_reference']=mu.gradient
    for g in CAP['regimens']: load[f'ey_regimen[{g.label}]']=S._level_curve(sol,S._regimen_inputs(data,CAP['nodes'],g.codes),sol.psi_curve,sol.mu0_curve)[2].gradient
    r=np.column_stack(sol.residuals); Sig=(w[:,None]*r).T@r/w.sum(); out={}
    for k in names:
        l=load[k] if k in load else load[f"ey_regimen[{k[12:-1].split(' vs ')[0]}]"]-load[f"ey_regimen[{k[12:-1].split(' vs ')[1]}]"]
        h=np.linalg.solve(sol.gram.T,l); cols=np.column_stack([w*(st.z_res[(t,t)]@h[st.offsets[t-1]:st.offsets[t]]) for t in range(1,len(flags)+1)])
        tot=np.einsum('it,ts,is->',cols,Sig,cols); out[k]=sum(float(Sig[t,t]*(cols[f,t]**2).sum()) for t,f in enumerate(flags))/tot
    return out
