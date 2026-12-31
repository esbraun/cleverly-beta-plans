"""Bootstrap: rank-only drop vs all; quadratic in raw year; solve-Gram-only failures; SE error at far origins."""
import warnings; warnings.simplefilter('ignore')
from oracle import *
import cleverly.msm as M
rc=lambda g:1/np.linalg.cond(g)
def sc(g): d=np.sqrt(np.diag(g)); return rc(g/np.outer(d,d))
r=np.random.default_rng(1); z=r.normal(size=1200)
print('terms 1,V,V^2 : raw rcond, scaled Gram rcond, scaled design rcond, centred scaled Gram rcond')
for nm,(m,s) in dict(age=(50,10),C=(37,.5),K=(310,.5),K5=(300,5),birth=(1950,10),year=(2015,3)).items():
    v=m+s*z; x=np.column_stack([np.ones(1200),v,v*v]); g=x.T@x/1200; c=v-v.mean(); y=np.column_stack([np.ones(1200),c,c*c])
    q=x/np.linalg.norm(x,axis=0); sv=np.linalg.svd(q,compute_uv=False)
    print(nm,'%.1e %.1e %.1e %.1e'%(rc(g),sc(g),sv[-1]/sv[0],sc(y.T@y)), 'plan:', 'refused' if min(rc(g),1)<1e-10 and sc(g)<1e-10 else 'admitted')
print('SE error of the simpler form, contrast at the mean of V and slope, relative')
for m in (310,2015,5000,20000.13,45000.13):
  for n in (1200,60000):
    z2=np.tile([-1.,1.],n//2); phi=np.column_stack([np.ones(n),m+z2]); tau=.5+.2*z2; noise=np.tile([-.1,-.1,.1,.1],n//4)
    b=M.solve_projection(phi[:,None,:],np.ones((n,1)),tau[:,None],np.ones(n))
    ic=np.linalg.solve(b.jacobian,(phi*(noise+tau-phi@b.beta)[:,None]).T).T@np.array([[1,m],[0,1.]]).T
    print(m,n,ic.std(0)/.1-1)
