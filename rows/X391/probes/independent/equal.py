"""Equal weights. (1) ATT conditioning-arm counts are random: compare the plan's rule (smallest fold >= 8)
with the exact expected loss under equal row variance, sum 1/k^2 / sum 1/k <= .1351.
Law: worst case for the interval: all variance is in the effect among the treated (Y0 known, as signal law)."""
import numpy as np
from scipy.stats import t,norm
z=norm.ppf(.975)
for n,p,V in [(500,.2,10),(1000,.1,10),(1000,.12,10),(1000,.15,10),(2000,.06,10),(1000,.05,5),(400,.3,10)]:
    m=n//V; r=np.random.default_rng([39,n,int(100*p),V]); B=20000
    k=r.binomial(m,p,(B,V)); occ=k.min(1)>0
    kk=np.maximum(k,1)
    # fold mean of k uniforms(-1,1); sum of squares about own mean
    x=r.uniform(-1,1,(B//4,V,k.max())); K=k[:B//4]; M=np.arange(k.max())<K[...,None]
    mu=(x*M).sum(2)/np.maximum(K,1); ss=(((x-mu[...,None])**2)*M).sum(2)/np.maximum(K,1)**2
    se=np.sqrt(ss.sum(1))/V; cov=abs(mu.mean(1))<=z*se
    a=k.min(1)>=8; b=(1/kk**2).sum(1)/(1/kk).sum(1)<=.1351; b&=occ
    o4=occ[:B//4]; f=lambda s:f'{s.mean():.3f}'+(f' cov {cov[s[:B//4]].mean():.3f}' if s[:B//4].sum()>100 else '')
    print(f'n={n} treated={p} V={V} mean count {m*p:.0f}: with treated in every fold {occ.mean():.3f} cov {cov[o4].mean():.3f}| smallest>=8 shows {f(a)} | average-loss rule shows {f(b)} | dropped by the first only {f(b&~a)}')
