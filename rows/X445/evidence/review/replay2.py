from show import data,hand,_mar_fit,np,warnings
from cleverly.inference import _hidden as H
from dataclasses import replace
from time import process_time
warnings.simplefilter('ignore')
names=['ey1','ey0','ey_obs']
def calc(f,g,Q,W,detail=False,keys=names):
    rec=[f[k]._record for k in keys[:len(g)]]
    x=rec[0].surface
    p=rec[0].population
    node=p.nodes[0]
    k=len(x.sizes)
    group=np.repeat(np.arange(k),x.sizes)
    ids=np.unique(x.units,return_inverse=True)[1]
    u=p.weights/np.bincount(group,p.weights)[group]
    w=u/k
    s=H._cluster_credit(sum(b*r.surface.curve for b,r in zip(g,rec))/(k*np.array(x.sizes)[group]),ids)**.5
    z=H.reference_quantile(.05)
    total=np.zeros(3)
    for a,U in enumerate(rec[0].predictions[0].T):
        own=node.taken==a
        seen=own & np.isfinite(p.outcome)&(w>0)&node.active
        mass=L=C=0
        moves=[]
        for b,r in zip(g,rec):
            h=r.chances[0][:,a]
            fixed=r.response is None
            mass+=b*h*w
            l=w*b*(h/node.bounded[:,a] if fixed else 1/r.response[:,a])
            L=L+l
            C=C+l*r.residuals[0]
            moves.append((b,h if fixed else own,r.surface.fitted[:,a if fixed else 0],np.array(r.surface.means)))
        mass=abs(mass)
        use=np.flatnonzero((mass>0)&node.active)
        credit=H._cluster_credit(np.where(seen,C,0.),ids)
        best=np.zeros(2); free=0.
        for order,v in [(abs(L),None),(mass/node.raw[:,a],None),(-U,0),(U,1)]:
            idx,ends,values,qs=H._qualifying_cuts(order[use],np.where(seen,p.outcome,np.nan)[use],.05,v,units=ids[use])
            for end,y,q in zip(ends,values,qs):
                ix=use[idx[:end+1]]
                empty=np.isnan(y)
                best[0]=max(best[0],(mass[ix].sum()*q/z)**2)
                truth=Q[a,W[p.rows[ix]]]
                for t in ([0,1] if empty else [q if y==0 else 1-q])+[truth]:
                    shift=0
                    for b,h,F,X in moves:
                        delta=np.bincount(group[ix],u[ix]*h[ix]*(t-F[ix]),minlength=k)
                        shift+=b*np.mean(np.clip(X+delta,0,1)-X)
                    m=int(np.ndim(t)>0)
                    d=abs(shift)/z
                    best[m]=max(best[m],d*d+(2*d*s if empty else 0))
                    if empty and not m: free=max(free,float((H._empty_radius(np.array([d*z]),np.array([s]),z,.05)[0]/z)**2-s*s))
        if detail: print('arm',a,'s',s,'best',best,'credit',credit)
        r=np.maximum(0,best-credit); total+=np.array([r[0],r[1],max(r[0],free)])
    return total

def compare(f,d,Q,g,a,verbose=False):
    B=calc(f,g,Q,d.W.values,verbose)
    mar=f['ey1']._mar
    T=sum(abs(b)*f[n]._added**.5 for b,n in zip(g,names))**2
    out=[a]+[replace(a,_mar=replace(mar,gross=b),_inherited_flag='') for b in (T,*B)]
    if verbose:
        for v in out: print(v.psi,v._added,v.std_error,v.ci)
    return np.array([v.ci for v in out])
if __name__=='__main__':
    for j,i in [(2,0),(3,0),(3,1)]:
        d,Q,p,t=data(j,i)
        f=_mar_fit(d)
        print(j,i,'truth',np.mean(Q@[1-p,p]))
        g=[.5,.5]
        compare(f,d,Q,g,hand(f,g),True)
        print('check',calc(f,[1,-1],Q,d.W.values)[0],f['ate']._mar.gross)
