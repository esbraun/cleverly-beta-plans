import numpy as np
from tests.studies import stratified_law as law, adaptive_iptw_properties as study
keys=[k for k in study.payloads(None) if k[0]=="st_known"]
v,_,a,y=np.array(law.SUPPORT).T
for j in range(3):
 for b in range(2):
  z=(v==j)&(a==b)
  u,t=[law.PROBS[z&(y==i)].sum() for i in (0,1)]
  p=(1-u)**3000+(1-t)**3000-2*(1-u-t)**3000
  print(j,b,"%.6g %.6g %.6g"%(p,1000*p,len(keys)*p))
hits=[]
for key in keys:
 f=study._draw(key)
 if (f.groupby(["V","A"]).Y.nunique()==1).any():hits.append(key)
print(len(keys),hits)
