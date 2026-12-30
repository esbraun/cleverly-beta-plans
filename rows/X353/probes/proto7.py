"""Rev 7. No cell without a follower; a cell that _limit_cells made and a cell without a follower keep the shipped loading; the unseen-history rule reads the shipped variance (DECIDE=old|new). Before: proto4.py brought to the text of plan rev 5, plus cuts by the cluster total (CLUSTER=1) and a wrong order (ORDER=inverse). Rev 4 was: the reach by cuts of the clever weight that the regimen would give each row, and paths without a follower. Probes only."""
import numpy as np
from scipy.stats import norm
import cleverly.longitudinal.hazard as hz, cleverly.longitudinal.sequential as sq, cleverly.longitudinal.estimator as est
from cleverly.inference.node_variance import BoundaryNode, NodeLoadings, hazard_bound
import os; BAND=float(os.environ.get("BAND","0"))
KEEP=[]; TRIM=False; STATE={}; CELL={}; INFO=[]; SHIPPED=None; ABSENT=False; CUTS=True
_infl=hz.influence; _bc=hz.HazardInputs.boundary_cells; _ship=est.boundary_loadings
def influence(state,inputs,horizons):
    for t in horizons: STATE[int(t)]=state
    return _infl(state,inputs,horizons)
hz.influence=influence
RAW={}; RAWINV={}; _cu=sq.Mechanism.cumulative_with_unbounded; _hi=hz.hazard_inputs
def cumulative_with_unbounded(self,data,plan,bounds):
    raw,b=_cu(self,data,plan,bounds); RAW[id(b)]=(b,raw); return raw,b
sq.Mechanism.cumulative_with_unbounded=cumulative_with_unbounded
def hazard_inputs(data,plans,cumulative,**k):
    x=_hi(data,plans,cumulative,**k); y=_hi(data,plans,[np.maximum(RAW[id(c)][1],1e-300) for c in cumulative],**k); RAWINV[id(x.inverse)]=(x.inverse,y.inverse); return x
hz.hazard_inputs=hazard_inputs
def followed(self,r,c):
    k=c.time-1; q=self.q[r]
    f=((q*self.observed_match[:,k,:])>0).any(1) if self.cells is not None and self.cells.ndim==3 else (q[np.arange(len(q)),self.observed]>0 if self.cells is None else np.ones(len(q),bool))
    return bool((f&c.rows).any())
def order_(w,q,iv,sel):
    top=((q*sel>0)&(iv>=1e200)).any(1)&(w>0); num=(q>0) if ORDER=='inverse' else q
    return np.where(top,np.inf,w*(num*np.where(iv<1e200,iv,0)*sel).sum(1))
def boundary_cells(self,r,t):
    cells=[c for c in _bc(self,r,t) if not ABSENT or followed(self,r,c)]; w=self.weights/self.weights.mean(); q=self.q[r]; S=None
    multi=self.cells is not None and self.cells.ndim==3
    def file(rows,k,sel):
        nonlocal S
        if S is None: S=STATE[int(t)].survival
        before=np.ones(q.shape) if k==0 else S[:,k-1]
        iv=self.inverse[:,k,:] if getattr(self,'weighted',False) else RAWINV[id(self.inverse)][1][:,k,:]; one=np.ones(len(w)) if getattr(self,'weighted',False) else order_(w,q,iv,sel); CELL[id(rows)]=(rows,one,w*(q*before*sel).sum(1)/len(w))
    for c in cells:
        k=c.time-1; i=np.flatnonzero(c.rows)[0]
        if self.cells is None: sel=np.zeros(q.shape,bool); sel[:,self.observed[i]]=True
        elif multi: sel=self.cells[:,k,:]==self.observed_cells[i,k]
        else: sel=self.cells==self.cells[i,0]
        file(c.rows,k,sel)
    if ABSENT and self.cells is None:
        gone=np.zeros(q.shape,bool); lv=np.arange(q.shape[1]); hit=self.observed[:,None]==lv
        for k in range(min(t,self.n_times)):
            fol=self.at_risk[:,k]&(self.weights>0); have=(hit&(q>0)&fol[:,None]).any(0); new=(q>0)&~have[None,:]&~gone
            if new.any():
                rows=np.zeros(len(w),bool); file(rows,k,new); gone|=new
                if CELL[id(rows)][2].sum()>1e-12 or ZEROMASS: cells.append(sq.BoundaryCell(k+1,rows,0.,1)); KEEP.append(rows)
    if multi and ABSENT:
        gone=np.zeros(q.shape,bool)
        for k in range(min(t,self.n_times)):
            key=self.cells[:,k,:]; fol=self.at_risk[:,k]&(self.weights>0)&((q*self.observed_match[:,k,:]*self.inverse[:,k,:])>0).any(1); have=np.unique(self.observed_cells[fol,k])
            new=(q>0)&~np.isin(key,have)&~gone
            if new.any():
                rows=np.zeros(len(w),bool); file(rows,k,new); gone|=new
                if CELL[id(rows)][2].sum()>1e-12 or ZEROMASS: cells.append(sq.BoundaryCell(k+1,rows,0.,1)); KEEP.append(rows)
    return tuple(cells)
hz.HazardInputs.boundary_cells=boundary_cells
ORDER=os.environ.get("ORDER","weight"); CLUSTER=os.environ.get("CLUSTER","1")=="1"; ZEROMASS=False
def digits(x):
    x=np.asarray(x,float); f=np.isfinite(x)&(x>0); y=x.copy(); e=np.floor(np.log10(x[f])); y[f]=np.round(x[f]/10**e,8)*10**e; return y
def reach(share,mass,units,has,alpha):
    """max over cuts c of h(units with a follower and share>=c) * mass(share>=c)"""
    keep=(share>0)|has; share,mass,units,has=share[keep],mass[keep],units[keep],has[keep]
    if not CUTS: share=np.ones_like(share)
    if BAND: share=np.exp(np.floor(np.log(np.maximum(share,1e-12)/share.max())/np.log(BAND)+1e-9)*np.log(BAND))
    share=digits(share); o=np.argsort(-share,kind="stable"); s=digits(share)[o]; cum=np.cumsum(mass[o])
    first=np.zeros(len(o),bool); u=units[o]; hv=has[o]; idx=np.flatnonzero(hv); _,f=np.unique(u[idx],return_index=True); first[idx[f]]=True
    m=np.cumsum(first); end=np.append(s[1:]<s[:-1],True); m,cum=m[end],cum[end]
    h=np.where(m>0,1-(alpha/2)**(1/np.maximum(m,1)),1.); return float((h*cum).max())
def boundary_loadings(levels,*,weights,cluster,alpha,scale=1.0):
    global SHIPPED
    F=[(a,f,sq.boundary_cells(f)) for a,f in levels]; F=[x for x in F if x[2]]
    SHIPPED=None
    if not F: return None
    w=np.asarray(weights,float); n=len(w)
    units=np.arange(n) if cluster is None else np.unique(np.asarray(cluster),return_inverse=True)[1]; U=units.max()+1
    times=tuple(sorted({c.time for _,_,cs in F for c in cs})); col={t:i for i,t in enumerate(times)}
    L=np.zeros((U,len(F),len(times))); L0=np.zeros_like(L); nodes=[]; z=norm.ppf(1-alpha/2)
    for p,(name,f,cs) in enumerate(F):
        for c in cs:
            rows=np.asarray(c.rows,bool)&(w>0); coef=np.abs(sq.boundary_coefficient(f,c.time))*rows; has=coef>0
            m=np.unique(units[has]).size; h=hazard_bound(m,alpha) if m else 1.
            v=np.bincount(units,weights=coef,minlength=U)
            own=0.
            if rows.any(): h0=hazard_bound(np.unique(units[rows]).size,alpha); own=abs(scale)*c.terms*np.sqrt(h0*(1-h0))*v; L0[:,p,col[c.time]]+=own
            if f.hazard_clever is not None and (id(c.rows) not in CELL or not has.any()): L[:,p,col[c.time]]+=own; nodes.append(BoundaryNode(name,c.time,c.value,m,h)); continue
            if f.hazard_clever is not None: _,share,mass=CELL[id(c.rows)]
            else:
                st={s.time:s for s in f.steps}; W=np.asarray(f.obs_weights); num=np.ones(n) if f.cumulative_numerator is None else f.cumulative_numerator[:,c.time-1]; den=f.cumulative_unbounded[:,c.time-1]; share=np.ones(n) if (TRIM or (len(f.policy)>=c.time and f.policy[c.time-1] is not None)) else np.where(W*num>0,np.divide(W*num,den,out=np.full(n,np.inf),where=den>0),0.)
                mass=W/n if c.time==1 else W*st[c.time-1].clever*st[c.time].at_risk/n
            R=max(reach(share,mass,units,has,alpha),reach(share,coef/n,units,has,alpha)); RC=0.
            if cluster is not None and CLUSTER and has.any() and np.bincount(units[has]).max()>1: RC=reach(v[units],coef/n,units,has,alpha)
            R=max(R,RC)/z
            pc=min(h,.5); vec=c.terms*np.sqrt(pc*(1-pc))*v
            if not vec.any() and R>0: vec=(np.bincount(units,weights=w,minlength=U)>0)*1e-12
            b=np.sqrt((vec**2).sum())/n
            if R>b and b>0: vec=vec*R/b
            L[:,p,col[c.time]]+=abs(scale)*vec; nodes.append(BoundaryNode(name,c.time,c.value,m,h)); INFO.append((name,c.time,m,int(rows.sum()),R*z,float(mass.sum())))
    mk=lambda A:NodeLoadings(levels=tuple(x[0] for x in F),loadings=A,times=times,clustered=cluster is not None,n=n,nodes=tuple(nodes))
    SHIPPED=mk(L0); return mk(L)
est.boundary_loadings=boundary_loadings
def use(kind): est.boundary_loadings=_ship if kind=="ship" else boundary_loadings

DECIDE=os.environ.get("DECIDE","old"); _wu=est.with_unseen
def with_unseen(e,sh,var,support):
    if e.node is not None and DECIDE=="old" and est.boundary_loadings is boundary_loadings: var=var-e.node.node_variance+SHIPPED.bound(e.node.gradient)
    return _wu(e,sh,var,support)
est.with_unseen=with_unseen
import cleverly.inference.results as _res; _an=_res._analytic_variance
def _analytic_variance(e):
    """A contrast built later. It reads SHIPPED of the last fit, so call contrast() right after the fit."""
    v=_an(e); return v if e.node is None or DECIDE!="old" or est.boundary_loadings is not boundary_loadings else v-e.node.node_variance+SHIPPED.bound(e.node.gradient)
_res._analytic_variance=_analytic_variance
