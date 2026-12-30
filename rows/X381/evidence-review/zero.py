from both import *
for seed in range(3):
 s=pattern(600,0.,1.)
 d=frame(s,seed=seed)
 off=d.index%10==0
 d.loc[off,"wt"]=0
 for scale in ("difference","log_ratio"):
  for call in versions(d,scale,weights="wt"):
   try:
    a=call(S=s,Z=np.where(off,.5,s))
    e=list(a.estimates.values())[-1]
    print(seed,scale,a.status,e.psi,e.plugin_std_error,e.inference,e.support.label)
   except Exception as err:print(type(err).__name__,str(err)[:50])
