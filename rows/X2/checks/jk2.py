import numpy as np
rng=np.random.default_rng(7)
L=6; psu=np.repeat(np.arange(2*L),5); n=psu.size
w=rng.uniform(.5,2,n); D=rng.normal(size=n); psi=(w*D).sum()/w.sum(); IC=n*w/w.sum()*(D-psi)
T=np.bincount(psu,IC); karim=np.sum((T[0::2]-T[1::2])**2)/n**2
M=np.ones((n,L))
for h in range(L): M[psu==2*h,h]=0; M[psu==2*h+1,h]=2   # JK2: one replicate per stratum
t=M.T@IC/n; d=t-IC.sum()/n
print('JK2 rscale1/karim',round(np.sum(d**2)/karim,6),' JKn-derived rscale 1/2 /karim',round(0.5*np.sum(d**2)/karim,6))
pat=[tuple((M[i]==0).astype(int)) for i in range(n)]
groups={p for p in pat}; print('PSUs',2*L,'zero-pattern groups',len(groups),
  'rows in all-nonzero group',sum(1 for p in pat if sum(p)==0))
