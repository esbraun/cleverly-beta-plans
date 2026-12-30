from both import *
for seed in range(3):
 s=pattern(1200,0.,1.)
 for call in versions(frame(s,seed=seed)):
  for u in (1.,1e-8,1e-12,1e-20,1e-29):
   try:
    a=call(S=s*u,Z=(1-s)*u)
    e=list(a.estimates.values())[-1]
    print(seed,u,e.support.label,e.inference,round(e.psi/u,6),round(e.plugin_std_error/u,6),round(e.deciding[0].row_count,3))
   except Exception as err:print(type(err).__name__,str(err)[:40])
