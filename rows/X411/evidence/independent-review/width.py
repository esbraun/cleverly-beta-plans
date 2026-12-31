import numpy as np,warnings
warnings.filterwarnings("ignore")
from tests.studies import few_cluster_longitudinal_designs as S,clustered_panel_laws as L
D=L.DESIGNS_BY_NAME["k3_l3_none_end"];t=S.level_truth(D,"never",None,3)
for j in [39,60,100,200]:
 a=[]
 for i in range(200):
  f=L.draw(D,j,"equal40",411000+i)
  r,_=S.fit_draw(D,f,j,"ltmle_in_sample","known",exclude=tuple(z.name for z in L.regimens(D) if z.name!="never"))
  e=next(v for k,v in r.estimates.items() if k.startswith("ey"))
  if not i:print(j,e.support.reason,flush=True)
  m=(f[["A1","A2","A3"]]==0).all(axis=1).values
  a.append([e.ci[0]<=t<=e.ci[1],"columns" in e.support.reason,m.sum(),sum(m*(f.W2>1)),r.fits["never"].effective_n,e.effective_clusters])
 b=np.array(a)
 for q in [b,b[b[:,1]==0],b[(b[:,1]==0)&(b[:,4]>=20)&(b[:,5]>=40)]]:
  if len(q):print(j,len(q),q.mean(0).round(3),sum(q[:,3]<10),flush=True)
