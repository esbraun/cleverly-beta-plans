from tests.studies import few_cluster_longitudinal_designs as D,few_cluster_sequential as S
import numpy as np
name="k3_l3_none_survival"; d=D.law.DESIGNS_BY_NAME[name]; print(d.top,flush=True)
x=0
for i in range(8000):
 f=D.law.draw(d,39,'equal40',D.draw_seed(name,'equal40',39,i,'property'),latent='scaled')
 a,b,c,u,v,y=(f[k].to_numpy() for k in ("A1","A2","A3","L2","L3","Y3"))
 k=(a==d.top)&(b==np.where(u==1,d.top,0))&(c==np.where(v==1,d.top,0))
 if k.any() and np.ptp(y[k]) and any(len(z) and not np.ptp(z) for arm in (b,c) for j in (0,d.top) for z in [y[k&(arm==j)]]):x+=1
 if i+1 in S.LOOKS:
  t=i+1; h=S.coverage_bound({"hits__t_reference":t-x},t,S.Z_FAIL)
  print(t,x,h.point,h.toward_fail,flush=True)
  if t>=3000 and h.toward_fail<.90:break
