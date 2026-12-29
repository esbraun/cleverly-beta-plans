"""Own reading of plan section 2: loops over units and cut sets, no shared code."""
import numpy as np
from scipy.stats import norm
def ties_geq(x,cut): return (x>=cut)|(np.isclose(x,cut,rtol=1e-9,atol=0))
def best(order,mass,y,alpha,val=None):
    r=0.
    for c in np.unique(order):
        k=ties_geq(order,c); o=y[k]; o=o[~np.isnan(o)]
        if len(o):
            if val is None:
                if not np.all(o==o[0]): continue
            elif not np.all(o==val): continue
            q=1-(alpha/2)**(1/len(o)); d=max(o[0],1-o[0])
        else: q=1.;d=1.
        r=max(r,q*d*mass[k].sum())
    return r
def added(p1,p0,taken,gb,gr,ob,orr,y,Q1,Q0,R1,R0,w,active,alpha,omit=None):
    """lists over nodes. gb: bounded factor incl. retention at history; gr raw incl.;
    ob/orr: order denominators bounded/raw for each (policy) -> tuple of two lists; nan y = not a full follower"""
    n=len(w);K=len(p1);W=w.sum();z=norm.isf(alpha/2)
    rows=np.arange(n);G=[];s=w.astype(float).copy()
    for k in range(K):
        d=p1[k]-p0[k]; d=np.where(abs(d)<=1e-12*np.maximum(p1[k],p0[k]),0,d)
        for a in range(d.shape[1]):
            for sg,P,Q,R,j in((1,p1,Q1,R1,0),(-1,p0,Q0,R0,1)):
                M=np.where(active[k],s*np.clip(sg*d[:,a],0,None),0)
                U=M>0
                if not U.any(): continue
                H=np.where((taken[k]==a)&U,M/gb[k][:,a],0); e=H*R[k]; last=Q[k][:,a].copy()
                for l in range(k+1,K):
                    act=active[l]; t=taken[l]
                    rat=np.where(act,P[l][rows,t]/gb[l][rows,t],1.); H=H*rat
                    e=e+np.where(act,H*R[l],0); last=np.where(act,Q[l][rows,t],last)
                fol=(H>0)&~np.isnan(y); yy=np.where(fol,y,np.nan)
                r=max(best((M/ob[j][k][:,a])[U],M[U],yy[U],alpha),best((M/orr[j][k][:,a])[U],M[U],yy[U],alpha),
                      best(-Q[k][U,a],M[U],yy[U],alpha,0),best(Q[k][U,a],M[U],yy[U],alpha,1))
                if K>k+1 or (omit and omit[j][k]):
                    r=max(r,best(H[fol],H[fol],y[fol],alpha),best(-last[fol],H[fol],y[fol],alpha,0),best(last[fol],H[fol],y[fol],alpha,1))
                G.append((k,sg,e,(r/W/z)**2))
        s=np.where(active[k],s*np.minimum(p1[k],p0[k])[rows,taken[k]]/gb[k][rows,taken[k]],0)
    t=sum(g[1]*g[2] for g in G); q=sum(g[2]**2 for g in G); f=np.ones(n); f[q>0]=np.minimum(1,(t**2)[q>0]/q[q>0])
    V=np.zeros(K)
    for k,_,e,b in G: V[k]+=max(0,b-(f*e*e).sum()/W**2)
    return np.sqrt(V).sum()**2, t, G
