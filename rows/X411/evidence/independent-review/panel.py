import numpy as np, warnings
warnings.filterwarnings("ignore")
from tests.studies import few_cluster_longitudinal_designs as S,clustered_panel_laws as L
D=L.DESIGNS_BY_NAME["k3_l3_none_end"]; t=S.level_truth(D,"never",None,3)
for j in (39,100,200):
 rows=[]
 for i in range(200):
  f=L.draw(D,j,"equal40",411000+i)
  r,_=S.fit_draw(D,f,j,"ltmle_in_sample","known",exclude=tuple(z.name for z in L.regimens(D) if z.name!="never"))
  e=next(v for k,v in r.estimates.items() if k.startswith("ey"))
  if not i: print(t,e.support.label,e.ci,list(r.fits),flush=True)
  m=(f[["A1","A2","A3"]]==0).all(axis=1).values
  g=np.prod([L.treatment_probabilities(D,f.W2,f["L"+str(k)] if k>1 else 0)[:,0] for k in (1,2,3)],axis=0)
  w=m/g; z=w.reshape(j,40).sum(1)
  p=1/(1+np.exp(.4-.4*f.W1-.3*f.W2-.4*f.L3))
  oracle=(w*(f.Y-p)).mean()
  rows.append([e.ci[0]<=t<=e.ci[1],e.psi-t,np.sqrt(e.variance),w.sum()**2/(w@w),z.sum()**2/(z@z),w.max()/w.sum(),m.sum(),oracle,(m & (f.W2>1)).sum()])
 a=np.array(rows)
 def show(b):
  print(j,len(b),np.round(b.mean(0),4), 'sd',round(b[:,1].std(),4),'rmsSE',round(np.mean(b[:,2]**2)**.5,4),'oracle sd',round(b[:,7].std(),4),flush=True)
 show(a)
 for b in np.array_split(a[a[:,5].argsort()],2):show(b)
