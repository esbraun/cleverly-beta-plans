from both import *
for scale in ("difference","log_ratio"):
 for seed in range(5):
  s=pattern(1200,0.,1.)
  out=[]
  for call in versions(frame(s,seed=seed),scale):
   for u in (1.,1e-20):
    try:
     a=call(S=u*s,Z=-u*s)
     e=list(a.estimates.values())[-1]
     out.append((round(e.psi/u,5),round(e.plugin_std_error/u,5),e.support.label))
    except Exception as err:out.append(type(err).__name__)
  print(scale,seed,out)
