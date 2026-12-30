from common import *
print(new)
for seed in range(3):
 s=pattern(1200,0.,1.)
 call=hold(frame(s,seed=seed))
 for L,u in [(0,1),(1,1e-8),(1e12,1),(1.7e18,8192),(1.7e18,4096),(1,17*np.spacing(1.))]:
  try:
   a=call(S=L+u*s)
   g=np.array([1.,L])
   e=smooth_contrast(a.estimates,lambda x:x@g,[I,B],n=len(s),gradient=lambda x:g)
   c=estimate_covariance(a.estimates,[I,B])
   print(seed,L,u,a.status,*(round(float(x),6) for x in (a[B].psi*u,a[B].plugin_std_error*u,e.psi,e.plugin_std_error,g@c@g)),e.inference)
  except Exception as err: print(type(err).__name__,str(err)[:75])

