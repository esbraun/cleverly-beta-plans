"""Prototype of the X353 bound, patched onto cleverly at run time. For probes only."""
import numpy as np
from scipy.stats import norm
import cleverly.longitudinal.hazard as hz, cleverly.longitudinal.sequential as sq, cleverly.longitudinal.estimator as est
from cleverly.inference.node_variance import BoundaryNode, NodeLoadings, hazard_bound
STATE={}; MASS={}; INFO=[]
_infl=hz.influence
def influence(state,inputs,horizons):
    for t in horizons: STATE[int(t)]=state
    return _infl(state,inputs,horizons)
hz.influence=influence
_bc=hz.HazardInputs.boundary_cells
def boundary_cells(self,r,t):
    cells=_bc(self,r,t)
    if not cells: return cells
    S=STATE[int(t)].survival; w=self.weights/self.weights.mean(); q=self.q[r]
    for c in cells:
        k=c.time-1; before=np.ones(S[:,0].shape) if k==0 else S[:,k-1]
        i=np.flatnonzero(c.rows)[0]
        if self.cells is None: sel=np.zeros(q.shape,bool); sel[:,self.observed[i]]=True
        elif self.cells.ndim==3: sel=self.cells[:,k,:]==self.observed_cells[i,k]
        else: sel=self.cells==self.cells[i,0]
        MASS[id(c.rows)]=(c.rows,float(np.mean(w*(q*before*sel).sum(1))))   # keeps rows alive, so ids stay unique
    return cells
hz.HazardInputs.boundary_cells=boundary_cells
SHIPPED=None
_ship=est.boundary_loadings
MODE={"reach":True,"mass":True}
def boundary_loadings(levels,*,weights,cluster,alpha,scale=1.0):
    global SHIPPED
    SHIPPED=_ship(levels,weights=weights,cluster=cluster,alpha=alpha,scale=scale)
    F=[(a,f,sq.boundary_cells(f)) for a,f in levels]; F=[x for x in F if x[2]]
    if not F: return None
    w=np.asarray(weights,float); n=len(w)
    units=np.arange(n) if cluster is None else np.unique(np.asarray(cluster),return_inverse=True)[1]; U=units.max()+1
    times=tuple(sorted({c.time for _,_,cs in F for c in cs})); col={t:i for i,t in enumerate(times)}
    L=np.zeros((U,len(F),len(times))); nodes=[]; z=norm.ppf(1-alpha/2)
    for p,(name,f,cs) in enumerate(F):
        for c in cs:
            rows=np.asarray(c.rows,bool)&(w>0); coef=np.abs(sq.boundary_coefficient(f,c.time))*rows
            m=np.unique(units[coef>0]).size; h=hazard_bound(m,alpha) if m else 1.
            v=np.bincount(units,weights=coef,minlength=U); a=v.sum()/n
            if f.hazard_clever is not None: M=MASS[id(c.rows)][1]
            elif c.time==1: M=1.
            else:
                st={s.time:s for s in f.steps}; M=float((np.asarray(f.obs_weights)*st[c.time-1].clever*st[c.time].at_risk).sum()/n)
            pc=min(h,.5); vec=c.terms*np.sqrt(pc*(1-pc))*v
            if not vec.any(): vec=np.bincount(units,weights=rows*1.,minlength=U)*1e-12
            R=h*max(a,M if MODE["mass"] else 0)/z; b=np.sqrt((vec**2).sum())/n
            if R>b: vec=vec*R/b
            L[:,p,col[c.time]]+=abs(scale)*vec; nodes.append(BoundaryNode(name,c.time,c.value,m,h)); INFO.append((name,c.time,m,int(rows.sum()),a,M))
    return NodeLoadings(levels=tuple(x[0] for x in F),loadings=L,times=times,clustered=cluster is not None,n=n,nodes=tuple(nodes))
def use(kind):
    est.boundary_loadings=_ship if kind=="ship" else boundary_loadings
