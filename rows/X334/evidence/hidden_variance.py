"""Reference implementation of the added variance, plan section 2. `added` is the sum for a contrast; `group` is one group alone.
A group is a treatment node, a level and a sign of the two policies' gap. All arrays run over the units of the fit."""
import numpy as np
from scipy.stats import norm
Z=1.959963984540054
def reach(order,mass,y,n,value=None,alpha=.05):
    """Largest q * d * mass / n over the cuts of `order` whose followers all show one outcome (0 going up the predictions, 1 going down, if
    `value` is given). y is on the unit scale, and nan for a unit that is no follower. Orders within 1e-9 of each other, relatively, are tied."""
    o=np.argsort(-order,kind="stable");c=order[o];y=y[o];M=np.cumsum(mass[o]);seen=~np.isnan(y);m=np.cumsum(seen)
    lo=np.minimum.accumulate(np.where(seen,y,np.inf));hi=np.maximum.accumulate(np.where(seen,y,-np.inf))
    end=np.append(~np.isclose(c[1:],c[:-1],rtol=1e-9,atol=0),True)
    k=end&((m==0)|((lo==hi) if value is None else (lo==value)&(hi==value)))
    if not k.any(): return 0.
    m,v=m[k],np.where(m[k]>0,lo[k],0.);q=np.where(m>0,1-(alpha/2)**(1/np.maximum(m,1)),1.);return float(np.max(q*np.maximum(v,1-v)*M[k])/n)
def group_reach(mass,g,y,n,H=None,Q=None,last=None,alpha=.05,free=None):
    """mass: w s |gap| of each unit, 0 outside the group. g: chance of the level. y: outcome of the followers, nan elsewhere.
    free: the same chance before the bound of the mechanism. The node weights are ordered by both chances, and the larger reach counts. H: full weight to the end of each follower, 0 elsewhere, where nodes remain after the group's own. Q: predicted outcome of each unit at
    the level, at this node. last: prediction of the last node at the followers' own treatments."""
    use=mass>0
    if not use.any(): return 0.
    R=max(reach((mass/np.broadcast_to(x,mass.shape))[use],mass[use],y[use],n,None,alpha) for x in((g,) if free is None else (g,free)))
    if Q is not None: R=max(R,reach(-Q[use],mass[use],y[use],n,0,alpha),reach(Q[use],mass[use],y[use],n,1,alpha))
    if H is not None:
        f=use&~np.isnan(y)&(H>0)
        if f.any():
            R=max(R,reach(H[f],H[f],y[f],n,None,alpha))
            if last is not None: R=max(R,reach(-last[f],H[f],y[f],n,0,alpha),reach(last[f],H[f],y[f],n,1,alpha))
    return R
def added(groups,n,alpha=.05):
    """groups: dicts with node, sign (of p1 - p0), e (what the group adds to the curve, whole: every residual at its weight, 0 for other
    units) and the arguments of group_reach."""
    z=norm.isf(alpha/2);S=sum(x["e"]**2 for x in groups);t=sum(x["sign"]*x["e"] for x in groups)
    f=np.minimum(1,np.divide(t**2,S,out=np.ones(n),where=S>0));node={}
    for x in groups:
        R=group_reach(**{k:v for k,v in x.items() if k not in("node","sign","e")},n=n,alpha=alpha)
        node[x["node"]]=node.get(x["node"],0.)+max(0.,(R/z)**2-np.sum(f*x["e"]**2)/n**2)
    return float(sum(np.sqrt(v) for v in node.values())**2)
def group(mass,g,y,resid,n,H=None,Q=None,last=None):
    """One group alone, whose only residual is the outcome's (0 for units that are no follower)."""
    W=mass/g if H is None else H
    return added([dict(node=0,sign=1,e=W*resid,mass=mass,g=g,y=y,H=H,Q=Q,last=last)],n)
if __name__=="__main__": # the cancelling path (1, 1): policies (.8, .2) and (.4, .4), chances .5, 100 rows a path, events on that path alone
    n=400;A=np.repeat([[0,0],[0,1],[1,0],[1,1]],100,axis=0);Y=np.zeros(n);Y[300:350]=1;r=np.where(np.arange(n)>=300,Y-.5,0);P1,P0=(.8,.2),(.4,.4);pr=lambda p,k,l:p[k] if l else 1-p[k];G=[]
    for l,F in((1,P1),(0,P0)):
        at=A[:,0]==l;H=np.where(at,.4/.5*np.where(A[:,1]==1,F[1],1-F[1])/.5,0);G.append(dict(node=1,sign=1 if l else -1,e=H*r,mass=np.full(n,.4),g=.5,y=np.where(at,Y,np.nan),H=H,Q=np.full(n,.5*F[1] if l else 0.),last=np.where(np.arange(n)>=300,.5,0.)))
    s=np.where(A[:,0]==1,.4,.2)/.5
    for l in(1,0): at=A[:,1]==l;G.append(dict(node=2,sign=-1 if l else 1,e=np.where(at,s*.2/.5*r,0),mass=s*.2,g=.5,y=np.where(at,Y,np.nan),Q=.5*l*A[:,0]))
    plain=sum(max(0,(group_reach(**{k:v for k,v in x.items() if k not in("node","sign","e")},n=n)/Z)**2-np.sum(x["e"]**2)/n**2) for x in G)
    print("curve weight of path (1, 1): %.3f; added variance %.8f; with plain squares and one sum %.8f"%(sum(x["sign"]*x["e"] for x in G)[300]/.5,added(G,n),plain))
