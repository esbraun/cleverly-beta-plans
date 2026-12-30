"""Second trial. Change projection coordinates only on failing raw Grams.
One tile in these examples. Keep the original Jacobian interface."""
from oracle import *
import cleverly.inference.influence as inf
from dataclasses import replace
old=msm.solve_projection_tiles
project=em.EffectModificationSet.project

def transform(x,w):
    g=x.T@(x*w[:,None])/w.sum()
    try:
        base(g,range(x.shape[1]))
        return None
    except DataError:
        check(g,range(x.shape[1]))
    a=x*np.sqrt(w/w.sum())[:,None]
    d=np.linalg.norm(a,axis=0)
    r=np.linalg.qr(a/d,mode='r')
    return r*d
def normalized(x,r):
    return np.linalg.solve(r.T,x.reshape(-1,len(r)).T).T.reshape(x.shape)
def back(b,r):
    return replace(b,beta=np.linalg.solve(r,b.beta),jacobian=r.T@b.jacobian@r)
def tiles(t,mass,p,link,*args,**kw):
    (x,h,q,w),=t()
    r=transform(x.reshape(-1,p),(w[:,None]*h).ravel())
    if r is None:
        return old(t,mass,p,link,*args,**kw)
    y=normalized(x,r)
    return back(old(lambda:iter([(y,h,q,w)]),mass,p,link,*args,**kw),r)
def effect(self,predictions,weights):
    r=transform(self.design,weights)
    if r is None:
        return project(self,predictions,weights)
    return back(project(replace(self,design=normalized(self.design,r)),predictions,weights),r)
def patch():
    install()
    msm.solve_projection_tiles=inf.solve_projection_tiles=tiles
    em.EffectModificationSet.project=effect
if __name__=='__main__':
    patch()
    for n in (1200,60000):
        for m,s in [(0,1),cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12),(45000.13,1)]:
            print(n,m,s,*law(m,s,n))
    for k in ['effect','msm']:
        b=fit(k,0,1)
        ref=list(b.estimates.values())[-1]
        for m,s in (cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)):
            e=list(fit(k,m,s).estimates.values())[-1]
            print(k,m,s,e.psi,e.ci,e.support.label,np.max(abs(np.array([e.psi,*e.ci])*s-[ref.psi,*ref.ci])),
                    np.max(abs(e.influence_curve*s-ref.influence_curve)))
