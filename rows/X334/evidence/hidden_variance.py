"""The added variance of plan section 2 for one group: a treatment node, a level and a sign of the two policies' gap."""
import numpy as np
Z=1.959963984540054
def reach(order,mass,y,n,value=None):
    """Largest q * mass / n over the cuts of `order` whose observed outcomes take one value (`value`, if given). y is nan for a unit that is
    no follower."""
    o=np.argsort(-order,kind="stable");c=order[o];y=y[o];M=np.cumsum(mass[o]);seen=~np.isnan(y);ones=np.cumsum(seen&(y==1));zeros=np.cumsum(seen&(y==0))
    end=np.append(~np.isclose(c[1:],c[:-1],rtol=1e-9),True);k=end&((ones==0)|(zeros==0) if value is None else (ones if value==0 else zeros)==0)
    if not k.any(): return 0.
    m=np.maximum(ones,zeros)[k];return float(np.max(np.where(m>0,1-.025**(1/np.maximum(m,1)),1.)*M[k])/n)
def group(mass,g,y,resid,n,H=None,Q=None,last=None):
    """mass: w s |gap| of each unit, 0 outside the group. g: chance of the level. y: outcome of the followers, nan elsewhere. resid: Y - Q of the
    followers, 0 elsewhere. H: full weight to the end of each follower, 0 elsewhere, where nodes remain after the group's own.
    Q: predicted outcome of each unit at the level, at this node. last: prediction of the last node at the followers' own treatments."""
    use=mass>1e-12
    if not use.any(): return 0.
    c=mass/g;W=c if H is None else H;R=reach(c[use],mass[use],y[use],n)
    if Q is not None: R=max(R,reach(-Q[use],mass[use],y[use],n,0),reach(Q[use],mass[use],y[use],n,1))
    if H is not None:
        f=use&~np.isnan(y)&(H>0)
        if f.any():
            R=max(R,reach(H[f],H[f],y[f],n))
            if last is not None: R=max(R,reach(-last[f],H[f],y[f],n,0),reach(last[f],H[f],y[f],n,1))
    return max(0.,(R/Z)**2-np.sum((W*resid)[use]**2)/n**2)
