import sys; sys.path.insert(0,'/home/user/cleverly-tmle/src'); sys.path.insert(0,'/home/user/cleverly-tmle'); sys.path.insert(0,'.')
import numpy as np, recon, grids3
import tests.studies.mtp_boundaries_common as L
from cleverly.learners.density import default_density_bins
for n in [2000,20000]:
  rng=np.random.default_rng(1)
  w1=L.w1_draw(rng,n); w2=rng.integers(0,2,n); u=L.upper(w2); mu=L.mean1(w1,w2)
  a=L.tn_draw(rng,mu,u); e=grids3.gap_edges(a,default_density_bins(n))
  p=np.clip(np.diff(np.column_stack([L.tn_cdf(x,mu,u) for x in e]),axis=1),0,None); occ=np.histogram(a,e)[0]>0
  g0=L.tn_pdf(a,mu,u)
  out={}
  out["cpoly (rev 2)"]=recon.cpoly(p,e,a,occ)
  out["uncorrected seg. polygon, renorm"]=recon.cpoly(p,e,a,occ,iters=-1)  # iters=-1 -> zero passes? check
  # row-wise break: occupancy & p>0
  g=np.empty(n)
  pats={}
  for i in range(n): pats.setdefault(tuple(occ&(p[i]>0)),[]).append(i)
  for pat,idx in pats.items():
      idx=np.array(idx); g[idx]=recon.cpoly(p[idx],e,a[idx],np.array(pat))
  out["cpoly, row-wise break at p_b=0"]=g
  out["histogram"]=recon.step(p,e,a)
  for k,v in out.items():
    rat=v/g0
    print(n,k,": share g^/g0<0.5 %.4f, min %.3g, median|log| %.4f"%(np.mean(rat<0.5),rat.min(),np.median(np.abs(np.log(rat)))))
