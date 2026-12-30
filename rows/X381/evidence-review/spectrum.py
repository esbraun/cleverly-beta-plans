from common import *
for s in (np.arange(-2.,3.),np.random.default_rng(381).standard_t(2,1200)):
 for u,L in ((1.,0),(1e-12,0),(1e12,0),(1.,1e12)):
  axis=ec._axis("S",L+u*s,np.ones(len(s)))
  for b in (np.array([0.,0.]),np.array([.4,.7])):
   t,r=ec._log_ratio_numerators([axis],[b])
   m=np.vstack([t,r])
   sv=np.linalg.svd(m,compute_uv=False)
   print(len(s),u,L,b[1],np.sum(sv>1e-10*sv[0]),np.round(sv/sv[0],14))
for k in [1,10,1000,10000]:
 s=np.r_[np.linspace(-1,1,100),np.zeros(k)]
 w=np.r_[np.ones(100),np.zeros(k)]
 for j in [0,50]:
  a=ec._axis("S",np.roll(s[:100],-j).tolist() and np.r_[np.roll(s[:100],-j),s[100:]],w)
  z=ec._axis("Z",a.raw+1e-6,w)
  m=np.vstack(ec._log_ratio_numerators([a,z],[np.array([.1,.3])]*2))
  v=np.linalg.svd(m,compute_uv=False)
  print(k,j,v[5]/v[0])
