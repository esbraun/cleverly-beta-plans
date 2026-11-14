import sys; sys.path.insert(0,'/home/user/cleverly-tmle/src'); sys.path.insert(0,'/home/user/cleverly-tmle'); sys.path.insert(0,'.')
import numpy as np, recon, grids3
import tests.studies.mtp_boundaries_common as L
from cleverly.learners.density import bin_edges, default_density_bins
for n in [2000, 20000]:
  rng=np.random.default_rng(1)
  w1=L.w1_draw(rng,n); w2=rng.integers(0,2,n); u=L.upper(w2); mu=L.mean1(w1,w2)
  a=L.tn_draw(rng,mu,u)
  K=default_density_bins(n)
  for name,e in [("equal-mass",bin_edges(a,K)),("rev2 grid",grids3.gap_edges(a,K))]:
    cdf=np.column_stack([L.tn_cdf(x,mu,u) for x in e]); p=np.diff(cdf,axis=1); p=np.clip(p,0,None)
    occ=np.histogram(a,e)[0]>0
    g0=L.tn_pdf(a,mu,u)
    for rd in ["step","cpoly"]:
      g=recon.step(p,e,a) if rd=="step" else recon.cpoly(p,e,a,occ)
      rat=g/g0
      sel=(w2==0)&(a>5.0)
      # ratio for p2 (a+1 held at u-1..u): r(a)= g(a-1)/g(a) for a<u... just read log error
      print(n,K,len(e)-1,name,rd,"all rows median |log g^/g0| %.3f"%np.median(np.abs(np.log(rat))),
            "W2=0,A>5: min g^/g0 %.3g median %.3g"%(rat[sel].min(),np.median(rat[sel])),
            "W2=1 A>7: min %.3g"%rat[(w2==1)&(a>7)].min())
print("--- share of rows with g^/g0 < 0.5 and < 1e-3 under cpoly, rev2 grid")
for n in [2000,20000]:
  rng=np.random.default_rng(1)
  w1=L.w1_draw(rng,n); w2=rng.integers(0,2,n); u=L.upper(w2); mu=L.mean1(w1,w2)
  a=L.tn_draw(rng,mu,u); e=grids3.gap_edges(a,default_density_bins(n))
  p=np.clip(np.diff(np.column_stack([L.tn_cdf(x,mu,u) for x in e]),axis=1),0,None); occ=np.histogram(a,e)[0]>0
  rat=recon.cpoly(p,e,a,occ)/L.tn_pdf(a,mu,u)
  print(n,"<0.5: %.4f  <1e-3: %.4f  (W2=0 rows only <0.5: %.4f)"%(np.mean(rat<0.5),np.mean(rat<1e-3),np.mean(rat[w2==0]<0.5)))
