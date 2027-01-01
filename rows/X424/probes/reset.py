"""In-memory set rule for X424. Reuse the review cut masks."""
from dataclasses import replace
from unittest.mock import patch
from math import fsum,ulp
import numpy as np
import screen as s
from cleverly.inference import _hidden as H
from cleverly.inference.influence import _PolicyInterval as Policy

folds={}
before=[]
after=[]
bound=[]
pooled=Policy.pooled

def change(B,O,b,o,bt,ot):
    den=fsum((O,-o,ot))
    if den<=8*ulp(max(O,o,ot)):
        after.append(den)
        return None
    return B/O-min(1.,max(0.,fsum((B,-b,bt))))/den

def reach(order,y,alpha,value,weights,h,g,pred,group,means):
    idx,k,v,q=s.fix.cuts(order,y,alpha,value)
    best=0.
    last=0
    sums=np.zeros((len(means),4),dtype=np.longdouble)
    for end,seen,prob in zip(k+1,v,q):
        j=idx[last:end]
        last=end
        b=weights[j]*h[j]
        o=weights[j]*g[j]
        np.add.at(sums,group[j],np.column_stack((b,o,b*pred[j],o*pred[j])))
        for direction in (0,1):
            if np.isfinite(seen) and seen!=direction: continue
            to=prob if direction==0 else 1-prob
            diff=[]
            for (B,O),(wb,wo,fb,fo) in zip(means,sums):
                if direction and O-prob*wo<=0: before.append(float(O-prob*wo))
                d=change(B,O,float(fb),float(fo),float(to*wb),float(to*wo))
                if d is None: break
                diff.append(d)
            if len(diff)==len(means):
                z=abs(fsum(diff)/len(diff))
                if np.isfinite(z) and z<=np.sqrt(np.finfo(float).max)*H.reference_quantile(alpha):
                    best=max(best,z)
    return best

def calc(a,n,alpha,means,sizes):
    p=a.population
    w=p.weights
    group=np.repeat(np.arange(len(sizes)),sizes)
    unit=w/np.bincount(group,weights=w)[group]
    node=p.nodes[0]
    B,O=np.array(means).T
    b,c=(-1/O)[group],(B/O**2)[group]
    z=H.reference_quantile(alpha)
    add=0.
    for j,G in enumerate(n.chances[0].T):
        h=a.chances[0][:,j]
        mass=w*abs(b*h+c*G)
        use=mass>0
        L=w*b*h/node.bounded[:,j]
        U=w*c/n.response[:,j]
        f=(node.taken==j)&np.isfinite(p.outcome)
        y=np.where(f,p.outcome,np.nan)[use]
        credit=(((L*a.residuals[0]+U*n.residuals[0])[f]/w.sum())**2).sum()
        with np.errstate(divide='ignore'):
            raw=mass/np.where(G>0,node.raw[:,j],1.)
        pred=a.predictions[0][:,j]
        T=0.
        for x,val in ((abs(L+U),None),(raw,None),(-pred,0),(pred,1)):
            T=max(T,H._reach(x[use],mass[use],y,alpha,val)/w.sum(),
                  reach(x[use],y,alpha,val,unit[use],h[use],G[use],pred[use],group[use],means))
        add+=max(0.,(T/z)**2-credit)
    return add

def bind(e,a,n,B,O,**kw):
    old=s.original(e,a,n,B,O,**kw)
    if e.scale!='fraction' or old._contrast is None or n.tilt is not None: return old
    if kw.get('fold'):
        folds[id(a)]=(B,O)
        return old
    new=calc(a,n,e.alpha,[(B,O)],[len(a.population.rows)])
    assert new+1e-10>=old._contrast.bound
    return replace(old,_contrast=replace(old._contrast,bound=new))

def pool(parts,alpha,variance):
    old=pooled(parts,alpha,variance)
    if s.res.attributable is not bind: return old
    if parts[0].scale!='fraction' or not old or not parts[0]._contrast.fold: return old
    a,n,_=zip(*(x._contrast.fold for x in parts))
    new=calc(H.fold_record(list(a)),H.fold_record(list(n)),alpha,
             [folds.pop(id(x)) for x in a],[len(x.population.rows) for x in a])
    assert new+1e-10>=old.bound
    bound.append((old.bound,new))
    return replace(old,bound=new)

if __name__=='__main__':
    import runpy,sys
    from pathlib import Path
    with patch.object(s,'bind',bind),patch.object(Policy,'pooled',staticmethod(pool)):
        runpy.run_path(str(Path(__file__).with_name(sys.argv[1])))
    print('invalid',len(after),'fold bounds',bound[:3])
