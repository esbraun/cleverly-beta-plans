"""The rule of plan 2.2 for a hazard fit, for any combination of the coefficients of all its causes and horizons.
The leading rows go by the solved loading over w max H, the silent parts through the walk's own linear map."""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import sim,numpy as np,copy
import cleverly.longitudinal.msm as M, cleverly.longitudinal.hazard as H
C={}
_w=H.MSMTargets.walk_piece
def wp(self,state,inputs,horizons): C['w']=(self,state,inputs,tuple(horizons)); return _w(self,state,inputs,horizons)
H.MSMTargets.walk_piece=wp
_r=H.read_constant_cells
def rc(data,model,fits): C.setdefault('f',[]).append((data,model,fits)); return _r(data,model,fits)
H.read_constant_cells=rc
_c=H.correct_working_model
def cw(p,j,data,**k): C['j']=j; return _c(p,j,data,**k)
H.correct_working_model=cw
def maps():
    """per cell: the share of its loading that reaches the residual of each node and cause"""
    tg,state,inputs,hz=C['w']; _,model,_=C['f'][0]; n,K,_=model.design.shape; T=max(hz); J=len(C['f'])
    P=np.zeros((K,n,T)); A=np.zeros((K,n,T,J)); ones=np.ones_like(model.design)
    for c in range(K):
        W=np.zeros_like(model.weights); W[:,c]=model.weights[:,c]
        mc,tc=copy.copy(model),copy.copy(tg); object.__setattr__(mc,'design',ones); object.__setattr__(mc,'weights',W); object.__setattr__(tc,'model',mc)
        s,e=tc._walk_design(state,inputs,hz); P[c]=s[:,:T,0]; A[c]=e[:,:T,:,0]
    return P,A
def shares(a,rep):
    """the share s at each cut of sim.CUTS, and the largest relative gap between the map and the solved loading"""
    tg,state,inputs,hz=C['w']; data,model,_=C['f'][0]; n=data.n; w=np.asarray(data.weights,float); J=len(C['f']); T=max(hz); K=model.design.shape[1]
    solve=np.linalg.inv(C['j']).T@a; G=solve.reshape(J,model.n_terms); ph=np.einsum('icp,jp->jic',model.design,G)
    if 'm' not in C: C['m']=maps()+(tg.walk_piece(state,inputs,hz),)
    P,A,pc=C['m']; U=(pc.design(np.arange(n))@solve).reshape(n,-1,J)*w[:,None,None]; R=np.asarray(pc.residual).reshape(n,-1,J)
    fits=[f[2] for f in C['f']]; hm=np.zeros((n,T)); hid=np.zeros(len(sim.CUTS)); err=0.
    for f in fits[0]:
        for nd in f.scored_nodes: hm[:,nd.time-1]=np.maximum(hm[:,nd.time-1],np.abs(nd.clever)*nd.trained_on)
    # the largest loading of any block before it cancels: rounding is read against it
    top=max((w*sum(P[c][:,t]*np.abs(ph[l][:,c])+sum(np.abs(A[c][:,t,j]*ph[j][:,c]) for j in range(J)) for c in range(K))).max() for l in range(J) for t in range(T))
    for l in range(J):
        obs,val=M.cell_outcomes(data,fits[l]); obs=obs&(w[:,None]*model.weights>0); F=np.zeros((J,n,K)); B=[]
        for j in range(J):
            if obs.any() and np.abs(G[j]).max()>0: F[j][obs]=sim.part(model.design[obs],val[obs],G[j])
        for t in range(T):
            shows=np.stack([(np.asarray(data.event_by(t+1),float)>0)|(f.horizon==t+1) for f in fits[l]],1)
            def through(X): return w*sum(P[c][:,t]*X[l][:,c]-sum(A[c][:,t,j]*X[j][:,c] for j in range(J)) for c in range(K))
            eta=U[:,t,l]; live=hm[:,t]>0; err=max(err,np.abs(through(ph)-eta).max()/top)
            eta=np.where(np.abs(eta)>1e-9*top,eta,0.)
            y=np.nan_to_num(np.asarray(data.event_by(t+1,fits[l][0].cause),float)); d=np.where(live,w*hm[:,t],1.)
            B.append(((eta/d)[live],eta[live],through(F*shows)[live],y[live],np.mean(R[live,t,l]**2)))
        s=np.array(sim.share2(B,rep)); hid+=rep*s/np.maximum(1-s,1e-300)
    return hid/(hid+rep),err
