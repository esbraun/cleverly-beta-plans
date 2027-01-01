"""Prototype only. Read each solve at its BASE call site."""
import sys,importlib
from contextlib import contextmanager
from unittest.mock import patch
from dataclasses import replace
from math import fsum
import numpy as np
import reset as z
from cleverly.targets import base
tm=importlib.import_module('cleverly.estimators.tmle')
H=z.H
s=z.s
nat={}
parts={}
log=[]
mode='both'

def mean(y,q,*args,**kw):
    x=original(y,q,*args,**kw)
    nat[id(x)]=q.observed
    return x
original=base.natural_course_mean

def calc(a,n,alpha,data):
    pop=a.population
    node=pop.nodes[0]
    A=node.taken
    w=pop.weights
    sizes,B,O,F,D=zip(*data)
    j=np.repeat(np.arange(len(data)),sizes)
    unit=w/np.bincount(j,weights=w)[j]
    b,c=-1/np.array(O)[j],np.array(B)[j]/np.array(O)[j]**2
    F,D=np.concatenate(F),np.concatenate(D)
    total=0.
    for code,G in enumerate(n.chances[0].T):
        J=a.chances[0][:,code]
        mass=w*abs(b*J+c*G)
        use=mass>0
        if not use.any(): continue
        L=w*b*J/node.bounded[:,code]
        V=w*c/n.response[:,code]
        own=A==code
        obs=own&np.isfinite(pop.outcome)
        y=np.where(obs,pop.outcome,np.nan)[use]
        credit=(((L*a.residuals[0]+V*n.residuals[0])[obs]/w.sum())**2).sum()
        with np.errstate(divide='ignore'):
            raw=mass/np.where(G>0,node.raw[:,code],1.)
        U=a.predictions[0][:,code]
        best=0.
        for key,val in ((abs(L+V),None),(raw,None),(-U,0),(U,1)):
            best=max(best,H._reach(key[use],mass[use],y,alpha,val)/w.sum())
            ix,k,v,q=s.fix.cuts(key[use],y,alpha,val)
            idx=np.flatnonzero(use)[ix]
            last=0
            sums=np.zeros((len(data),4),dtype=np.longdouble)
            for end,seen,p in zip(k+1,v,q):
                at=idx[last:end]
                last=end
                x=unit[at]*J[at]
                o=unit[at]*own[at]
                np.add.at(sums,j[at],np.c_[x,o,x*F[at],o*D[at]])
                for T in ([0.,1.] if np.isnan(seen) else [p if seen==0 else 1-p]):
                    d=[z.change(u,h,float(f),float(g),float(T*l),float(T*r))
                       for u,h,(l,r,f,g) in zip(B,O,sums)]
                    if None not in d:
                        best=max(best,abs(fsum(d)/len(d)))
        total+=max(0.,(best/H.reference_quantile(alpha))**2-credit)
    return total

def score(a,n,alpha,data,old):
    new=calc(a,n,alpha,data)
    assert new+1e-10>=old.bound
    initial=z.calc(a,n,alpha,[(u,h) for _,u,h,*_ in data],[x[0] for x in data]) if mode=='both' else 0.
    log.append((old.bound,initial,new,1-data[0][1]/data[0][2]))
    return replace(old,bound=new)

def bind(e,a,n,B,O,**kw):
    old=s.original(e,a,n,B,O,**kw)
    if e.scale!='fraction' or not old._contrast or n.tilt is not None: return old
    f=sys._getframe(1).f_locals
    if 'updated' in f:
        F=f['updated'][:,f['ref']]
        key=f['natural_key']
        D=f['y'] if key is None else (key.regression_initial if f['initial'] else key.regression)[f['index']]
    else:
        ctx=f['context']
        F=ctx.targeted.arms[ctx.reference]
        D=ctx.scaled if np.all(ctx.observed) else nat[id(ctx.observed_mean)]
    w=a.population.weights
    gaps=np.average([F,D],axis=1,weights=w)-[B,O]
    if 'updated' not in f: assert max(abs(gaps))<1e-10,gaps
    if trace: print(e.name,B,O,'gaps',gaps,'range',np.ptp(F),np.ptp(D))
    part=len(w),B,O,F,D
    if kw.get('fold'):
        parts[id(a)]=part
        return old
    return replace(old,_contrast=score(a,n,e.alpha,[part],old._contrast))

trace=False
def pool(es,alpha,variance):
    x=z.pooled(es,alpha,variance)
    if not x or es[0].scale!='fraction' or not es[0]._contrast.fold: return x
    a,n,_=zip(*(e._contrast.fold for e in es))
    return score(H.fold_record(list(a)),H.fold_record(list(n)),alpha,[parts.pop(id(y)) for y in a],x)

@contextmanager
def candidate():
    nat.clear()
    log.clear()
    parts.clear()
    with patch.object(tm,'natural_course_mean',mean),patch.object(base,'natural_course_mean',mean),patch.object(
            s.res,'attributable',bind),patch.object(z.Policy,'pooled',staticmethod(pool)):
        yield
