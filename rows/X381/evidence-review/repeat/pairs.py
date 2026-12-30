from sweep import *
from cleverly.inference.results import estimate_covariance
for scale in ("difference","log_ratio"):
 for kwargs in [{},{"weights":"wt"},{"cluster":"psu"}]:
  d=frame(pattern(864,0.,1.),seed=381)
  d.wt=1+np.arange(len(d))%3
  run=hold(d,scale,**kwargs); b=d.S.to_numpy(); w=d.W.to_numpy()
  for k,(s,z) in enumerate([(b,-b),(b,w**2),(.2*b,.3*(1-b)),(b*1e14,w*1e-13),(b,b)]):
   try:
    a=run(s,z); e=[r[-1] for r in a.rows()];p=e[-1]
    delta=(e[0].influence_curve-e[3].influence_curve)-p.influence_curve
    print(scale,list(kwargs),k,"pt,se,curve",*(round(float(x),10) for x in [abs(e[0].psi-e[3].psi-p.psi)/p.plugin_std_error,p.plugin_std_error,np.linalg.norm(delta)/np.linalg.norm(p.influence_curve)]))
    if k==0:
     for u in [3e-17,1e-20,7e-27]:
      r=list(run(u*b,-u*b).rows())[-1][-1]
      print(u,r.support.label,"relative ratios",round(r.psi/(u*p.psi),9),round(r.plugin_std_error/(u*p.plugin_std_error),9))
   except Exception as x:print(k,type(x).__name__,str(x)[:65])
