"""Prototype of the exact trial score of X140 plan rev 4: the shipped operations on the cells a trial can move.
One level (the arm), nodes up to the horizon, every row; sums run over zero-padded arrays of the shipped shape, so every
reduction groups its terms as the shipped one does. Returns the shipped risk bit for bit, or None where today's code is used."""
from rule_common import *
PAD=[None]
_score_block=H._score_block
import inspect,re
src_=inspect.getsource(H._score_block).replace("def _score_block","def _padded_block")
src_=src_.replace("np.where(mask & nodes[None, :], inverse * size, 0.0).sum(axis=1)","_padsum(np.where(mask & nodes[None, :], inverse * size, 0.0))"); assert "_padsum" in src_
def _padsum(v):
    T=PAD[0]
    if T==v.shape[1]: return v.sum(axis=1)
    b=np.zeros((v.shape[0],T)) if v.flags.c_contiguous else np.zeros((T,v.shape[0])).T
    b[:,:v.shape[1]]=v; return b.sum(axis=1)
H._padsum=_padsum; exec(src_,H.__dict__)
ROWS=[None]; _score_parts=H._score_parts
def _parts_on(state,inputs,horizons):
    """The shipped score parts, computed on the rows that can score (arm, positive weight, at risk); the others are exact zeros."""
    on=ROWS[0]; n=inputs.n; terms=H._terms_buffer((1,1,1,n),(2,3,0,1)); terms[...]=0.; rows=np.zeros((1,1,1,n))
    ip=pp["sub"]; ip=replace(ip,inverse=inputs.inverse[on]) if pp.get("subinv") is not inputs.inverse else pp["subi"]
    pp["subinv"],pp["subi"]=inputs.inverse,ip
    for a,b in H._row_blocks(on.size):
        x,y=H._padded_block(H.HazardState(state.logits[on[a:b]],state.full),ip.block(a,b),horizons); terms[...,on[a:b]]=x; rows[...,on[a:b]]=y
    row=np.empty((1,n)[::-1]).T if not inputs.weighted else np.empty((1,n)); scale=np.empty((1,1,1)); row[...]=rows[:,0,0]; scale[:,0,0]=row.mean(axis=1)
    return terms,scale,rows
class Fallback(Exception): pass
newton0=H._newton
def _raise(*a,**k): raise Fallback
memo={}
def ret_exact(m,branch,train,terms,a,h):
    key=(id(m),branch,terms,a,h)
    for k in list(memo):
        if k==key: return memo[k]
    f=m._g2.get((branch,terms))
    if f is None: f=m._g2[(branch,terms)]=m._fit_retention(branch,train,terms)
    out=np.ones((m.data.n,h))
    for pred,ac,fit,fitted in f.parts:
        for k in ac:
            if k<h: out[pred,k]=C._HELD_RETENTION
        if fit is None: continue
        idx=np.flatnonzero(pred); ks=[k for k in fitted if k<h]
        if not ks: continue
        D=m._g2_design(idx,ks[0],fitted,terms,a); X=np.column_stack([np.ones(D.shape[0]),D])[:,fit.active]
        col=np.cumsum(fit.active)-1   # the buffer column of each design column
        for q,k in enumerate(ks):
            if q:
                for pos,on in ((fitted.index(ks[q-1]),0.),(fitted.index(k),1.)):
                    if pos>0 and fit.active[pos]: X[:,col[pos]]=on
            out[idx,k]=1.0-np.asarray(expit(X@fit.coef),dtype=float)
    memo[key]=out
    while len(memo)>2: del memo[next(iter(memo))]
    return out
gm={}
def g1_exact(m,branch,train,terms,a):
    key=(id(m),branch,terms,a)
    if gm.get("k")!=key: gm["k"],gm["v"]=key,m.treatment(branch,train,terms).probabilities[:,a]
    return gm["v"]
pp={}
def clipped(lam,ev,counted,w):
    l=np.clip(lam,C._LOSS_EPS,1.-C._LOSS_EPS); return np.where(counted,w[:,None]*(C.xlogy(ev,l)+C.xlogy(1.-ev,1.-l)),0.)
def exact(s,plan,branch,train,terms,start,horizon,weights):
    m=s.mechanisms; a=s.arm(plan); base=s.base[plan.label]; h=horizon; T=base.n_times; n=base.n
    p1=g1_exact(m,branch,train,terms[0],a); cens=bool(m.data.censoring_names)
    r=ret_exact(m,branch,train,terms[1],a,h) if cens else None
    lo,hi=m.bounds; inv=np.empty((n,h,1)); run=np.ones(n)
    for k in range(h):
        if k==0: run=run*p1
        if cens: run=run*r[:,k]
        inv[:,k,0]=1.0/bound(run,lo,hi)
    pk=(id(s),id(start),branch,plan.label,h)
    if pp.get("pk")!=pk:
        on=base.observed==a
        st=H.HazardState(np.ascontiguousarray(start.logits[:,:h,[a]]),None if start.full is None else start.full[:h,[a]])
        inp=replace(base,at_risk=base.at_risk[:,:h]&on[:,None],events=base.events[:,:h],observed=np.zeros(n,int),inverse=inv,q=np.ones((1,n,1)),weights=weights,empty=base.empty[:h,[a]],full=base.full[:h,[a]])
        full_in=replace(base,weights=weights); counted=full_in.at_risk&(weights!=0.)[:,None]&(np.arange(T)<h)[None,:]
        off=~on; cells=np.where(counted,weights[:,None]*H._walk_terms(start,full_in),0.); cells[on]=0.
        lam=start.hazards[full_in.rows,:,full_in.observed][:,:,0]; nclip=int((counted[off]&((lam[off]<C._LOSS_EPS)|(lam[off]>1.-C._LOSS_EPS))).sum())
        cc=clipped(lam,full_in.events[:,:,0],counted,weights); cc[on]=0.
        sr=np.flatnonzero(on&(weights!=0)&base.at_risk[:,0]); sub_=replace(inp,at_risk=inp.at_risk[sr],events=inp.events[sr],observed=np.zeros(sr.size,int),inverse=inv[sr],q=np.ones((1,sr.size,1)),weights=weights[sr])
        pp.clear(); pp.update(pk=pk,st=st,inp=inp,cells=cells,cc=cc,on=np.flatnonzero(on),nclip=nclip,sub=sub_,sr=sr,start=start)
    inp=replace(pp["inp"],inverse=inv); PAD[0]=T
    ROWS[0]=pp['sr']; H._score_parts,H._newton=_parts_on,_raise
    try: state,rec=H.solve_per_horizon(pp["st"],inp,h,((plan.label,None,h),),max_iter=s.max_iter,tol=s.tol,warn=False)
    except Fallback: return None
    finally: H._score_parts,H._newton=_score_parts,newton0
    on=pp["sr"]; sub_=pp["sub"]; lam=(ss:=H.HazardState(state.logits[on],state.full)).hazards[:,:,0,0]; c=sub_.at_risk
    k=pp["nclip"]+int((c&((lam<C._LOSS_EPS)|(lam>1.-C._LOSS_EPS))).sum())
    cells=pp["cells"] if k==0 else pp["cc"]
    cells[on,:h]=np.where(c,sub_.weights[:,None]*H._walk_terms(ss,sub_),0.) if k==0 else clipped(lam,sub_.events[:,:,0],c,sub_.weights)
    loss=-float(np.sum(cells))
    pen=C.source_penalty(inv[:,:,0],s.start.survival[:,:,a],s.start.hazards[:,:,a,0],weights,h) if s.penalty else 0.
    return loss+pen,rec.converged,rec.n_iter
