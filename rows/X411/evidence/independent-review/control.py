import numpy as np,warnings
warnings.filterwarnings("ignore")
from tests.studies import few_cluster_longitudinal_designs as S,clustered_panel_laws as L
base=L.treatment_probabilities
three=L.DESIGNS_BY_NAME["k3_l3_none_end"]
def binary(d,w,l):
 p=base(three,w,l)[:,0]
 return np.c_[p,1-p]
def balanced(d,w,l):
 return np.full((len(w),3),1/3)
for kind in ('flat','binary','original'):
 D=L.DESIGNS_BY_NAME["k3_l2_none_end"] if kind=='binary' else three
 t=S.level_truth(D,"never",None,3)
 L.treatment_probabilities=dict(flat=balanced,binary=binary,original=base)[kind]
 rows=[]
 for i in range(300):
  j=100
  f=L.draw(D,j,"equal40",411000+i)
  r,_=S.fit_draw(D,f,j,"ltmle_in_sample","known",exclude=tuple(z.name for z in L.regimens(D) if z.name!="never"))
  e=next(v for k,v in r.estimates.items() if k.startswith("ey"))
  m=(f[["A1","A2","A3"]]==0).all(axis=1).values
  tail=f.W2>1
  eff=r.fits["never"].effective_n
  if i==0: print(kind,e.support.reason[:300],e.effective_clusters,eff,t,flush=True)
  rows.append([e.ci[0]<=t<=e.ci[1],e.psi-t,e.std_error,eff,e.effective_clusters or 0,min(sum(m*f.Y),sum(m*(1-f.Y))),sum(tail*m)])
 a=np.array(rows)
 for mask in (np.ones(len(a),bool),(a[:,3]>=20)&(a[:,4]>=40)&(a[:,5]>=10)):
  b=a[mask]
  if len(b): print(kind,len(b),np.round(b.mean(0),4), 'sd',round(b[:,1].std(),4),'tail<10',sum(b[:,6]<10),flush=True)
