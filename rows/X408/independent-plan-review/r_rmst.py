"""Restricted mean through 3 when the first hazard is small: full samples, closed form, 408994. Also share kept by the span rule."""
import numpy as np
for n in (100,600,2000):
 for h in (.005,.02,.05,.2):
  for dm in (1,3):
    g=np.random.default_rng([408994,n,int(h*1000),dm]); b=2*dm/n; p=np.array([h,1-h-b,b]); K=[]; C=[]
    while sum(map(len,K))<20000:
        x=g.multinomial(n,np.r_[p/4,p/4,.5],20000)[:,:6].reshape(-1,2,3); wn=g.binomial(1,.5,1)  # two strata of followers
        x=x[x[:,:,2].sum(1)==0]; c=x.sum(2); v=np.array([2.,1,0]); mu=x@v/c; var=x@(v*v)/c-mu**2
        L=mu.mean(1); se=np.sqrt((var/c).sum(1)/4+((mu-L[:,None])**2).mean(1)/n); t=p@v
        K.append((x[:,:,0].sum(1)>0)); C.append(abs(L-t)<=1.959964*se+1e-15)
    k,c=np.concatenate(K),np.concatenate(C); print(n,h,dm,"kept %.3f"%k.mean(),"coverage of the kept %.3f"%c[k].mean())
