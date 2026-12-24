import numpy as np, cleverly.longitudinal.hazard as hz
P=hz._per_survivor
def block(state,inputs,horizons):
    obs=hz._observed(state,inputs); ratio=P(obs.total,obs.survival); ix=[t-1 for t in horizons]
    assert inputs.weight is None
    inv=inputs.inverse_observed(); q=inputs.q_observed(); J=inputs.n_causes; F=obs.incidence
    rj=np.cumsum(inv[:,:,None]*(obs.residual+F*ratio[:,:,None]),axis=1); rr=np.cumsum(inv*ratio,axis=1)
    u=rj[:,ix,:].transpose(0,2,1)-F[:,ix,:].transpose(0,2,1)*rr[:,ix][:,None,:]
    terms=q[:,None,None,:]*u.transpose(1,2,0)[None]
    m=np.where(inputs.at_risk,inv,0.0); base=np.cumsum(m,axis=1)[:,ix]
    over=P(m,obs.survival); a=np.cumsum(over,axis=1)[:,ix]
    rows=np.empty((inputs.n_regimens,J,len(horizons),inputs.n)); w=np.abs(inputs.weights)[None]*q
    for j in range(J):
        b=np.cumsum(over*F[:,:,j],axis=1)[:,ix]
        per=base+(J-2)*(F[:,ix,j]*a-b)
        rows[:,j]=w[:,None,:]*per.T[None]
    return terms,rows
_orig_parts=hz._score_parts; _orig_loss=hz.walk_loss; _ob=hz._score_block
def install(check=False,fuse=True):
    if check:
        mx=[0]
        def b(s,i,h):
            t0,r0=_ob(s,i,h); t1,r1=block(s,i,h); mx[0]=max(mx[0],np.max(np.abs(r1-r0)/np.maximum(1e-300,np.abs(r0).max())),np.max(np.abs(t1-t0))); return t0,r0
        hz._score_block=b; return mx
    hz._score_block=block if fuse!="only" else _ob
    if not fuse: return
    ob=hz.HazardState.block
    last={}
    def parts(state,inputs,horizons):
        T=np.empty(inputs.at_risk.shape); it=[0]
        sb=hz._score_block
        def fused(s,i,h):
            o=sb(s,i,h); n=i.n; T[it[0]:it[0]+n]=hz._walk_terms_block(s,i); it[0]+=n; return o
        hz._score_block=fused
        try: out=_orig_parts(state,inputs,horizons)
        finally: hz._score_block=sb
        last["k"]=state; last["T"]=T; return out
    def loss(state,inputs,*,last_node=None):
        if last.get("k") is state and last_node is None:
            if last.get("w",(None,))[0] is not inputs: last["w"]=(inputs,*hz._walk_weights(inputs))
            _,c,b=last["w"]; return -float(np.sum(np.where(c,b*last["T"],0.0)))
        return _orig_loss(state,inputs,last_node=last_node)
    hz._score_parts=parts; hz.walk_loss=loss
