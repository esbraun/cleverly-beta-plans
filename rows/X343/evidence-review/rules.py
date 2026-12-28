"""Rule variants of plan 2.2 on top of the plan's probe `sim.py`. Import before the probe modules use `share2`.
Usage of every script here: python <script> <folder of the plan's probes> ...
mode 0  the plan's rule (leading set of .9 and .8)
mode 1  also a separated top group: the entries of a side above the first gap in which the next loading is at most half of the
        last one, when the group has 3 entries or more. It counts only when the leading set varies and the group is silent
mode 2  mode 1, and only when the group holds at least half of the side's sum of squared loadings
mode 3  also the leading set of .5 in place of .9
mode 4  also the entries within .8 of the largest loading
A cut c in sim.CUTS codes both: its integer part is the mode, its fraction the share of the leading set."""
import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, sim
MODES=(0,1,2,3,4); sim.CUTS=tuple(m+.9 for m in MODES)
GAP=float(__import__('os').environ.get('GAP','.5'))  # the largest ratio of neighbouring loadings that counts as a gap
def one(l,eta,ep,y,s2,c):
    mode=int(c); c=c-mode; r=[]; top=np.abs(l).max(initial=0); vy=np.var(y); used=np.zeros(len(l),bool); tol=1e-14*max(1,np.abs(y).max())
    def vb(x,v):
        o=np.abs(y-v)>tol
        return min(s2,3/sim.eff(x)*np.mean((y[o]-v)**2)) if o.any() else s2
    for sg in(1,-1):
        S=E=V=0.; ix=np.flatnonzero(l*sg>1e-9*top)
        if len(ix):
            o=ix[np.argsort(-np.abs(l[ix]),kind='stable')]; q=np.abs(l[o]); cs=np.cumsum(q**2)
            def lead(c):
                m=min(np.searchsorted(cs,c*cs[-1]*(1-1e-12)),len(o)-1); return ix[np.abs(l[ix])>=q[m]*sim.TIE]
            def silent(G):
                v=y[G][0]; return np.ptp(y[G])<=tol and (len(G)>2 or np.mean(np.abs(y-v)<=tol)>=.05)
            G=lead(c); H=np.zeros(0,int)
            if silent(G): H=G
            elif np.ptp(y[G])>tol:
                if mode in(1,2):
                    g=np.flatnonzero(q[1:]<=GAP*q[:-1])
                    if len(g):
                        m=g[0]+1
                        if m>2 and (mode==1 or cs[m-1]>=.5*cs[-1]): H=o[:m]
                elif mode==3: H=lead(.5)
                elif mode==4: H=ix[np.abs(l[ix])>=.8*q[0]]
                if len(H) and not (len(H)>2 and silent(H)): H=H[:0]
                K=np.setdiff1d(G,H)
                if np.ptp(y[K])>tol: e=eta[K]**2*((y[K]-y[K].mean())**2-vy); E=e.sum(); V=np.sum((eta[K]**2*(y[K]-y[K].mean())**2)**2)
            if len(H): S+=vb(l[H],y[H][0])*np.sum(eta[H]**2); used[H]=True
        for v in np.unique(y[(ep!=0)&~used]):
            k=(ep*sg>0)&~used&(np.abs(y-v)<=tol)
            if k.any(): S+=vb(ep[k],v)*np.sum(ep[k]**2)
        r.append((S,E,V))
    return np.array(r)
sim.one=one
