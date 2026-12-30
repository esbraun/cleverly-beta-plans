from both import *
for seed in range(3):
 s=pattern(1200,0.,1.)
 for call in versions(frame(s,seed=seed)):
  for L,u in [(0,1),(1,1e-8),(1e12,1),(1,17*np.spacing(1.))]:
   try:
    a=call(S=L+u*s)
    g=np.array([1.,L])
    e=smooth_contrast(a.estimates,lambda x:x@g,[I,B],n=len(s),gradient=lambda x:g)
    c=estimate_covariance(a.estimates,[I,B])
    print(seed,L,u,a.status,*(round(float(x),6) for x in (a[B].psi*u,e.psi,e.plugin_std_error,g@c@g)))
   except Exception as err: print(type(err).__name__)
