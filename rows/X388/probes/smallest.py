from reproduce import *
import cleverly.msm as msm
import cleverly.effect_modification as em
from cleverly.exceptions import DataError

base=msm.check_projection_rank
def check(g,terms,**kwargs):
    try:
        base(g,terms,**kwargs)
    except DataError:
        d=np.sqrt(np.diag(g))
        if not np.all(d>0):
            raise
        base(g/np.outer(d,d),terms,**kwargs)

def install():
    msm.check_projection_rank=em.check_projection_rank=check

if __name__=='__main__':
    install()
    for kind in ('effect','msm'):
        ref=list(fit(kind,0,1).estimates.values())[-1]
        for m,s in (cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)):
            with warnings.catch_warnings(record=True) as ws:
                e=list(fit(kind,m,s).estimates.values())[-1]
                print(kind,m,s,e.psi,e.ci,e.support.label,'differences per SD',
                    np.max(abs(np.array([e.psi,*e.ci])*s-[ref.psi,*ref.ci])),
                    np.max(abs(e.influence_curve*s-ref.influence_curve)),len(ws))
    # A fitted straight line, close to the normalized cutoff
    for n in (1200,12000,120000):
        z=np.tile([-1.,1.],n//2)
        x=np.column_stack([np.ones(n),45000+z])
        check(x.T@x,['1','x'])
        q=np.column_stack([np.zeros(n),.5+.2*z])
        b=em.EffectModificationSet(('1','x'),x,(0,1),(1,0)).project(q,np.ones(n))
        print(n,b.beta[1],np.max(abs(x@b.beta-q[:,1])),b.score,b.converged)
