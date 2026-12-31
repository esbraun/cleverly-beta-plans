"""Separate update in each fold, flat correct regression, constant mechanism (plan section 2 step 6 law; X406's fault).
How the plan's two tests split thin folds from sound ones, by balanced and by random allocation."""
import numpy as np
V=10
for n,p in [(100,.5),(200,.5),(300,.5),(500,.5),(500,.2),(1000,.1)]:
    r=np.random.default_rng([3911,n,int(100*p)]); B=20000; m=n//V
    k1=r.binomial(m,p,(B,V)); k=np.stack([k1,m-k1]); occ=k.min((0,2))>0
    g=(k/m).mean(2,keepdims=True); surv=((np.maximum(k,1)-1)/m**2).sum(2)/(g[...,0]**2*(1/np.maximum(k,1)).sum(2))
    show=occ&(k.min((0,2))>=8)&(surv>=.8649).all(0)
    # points and SEs: arm effect = difference of k-row noise means; curve residuals from fitted arm means, scaled 1/g
    e=r.normal(size=(B,V,m)); idx=np.arange(m)<k1[...,None]
    def part(M,kk,gg):
        c=np.maximum(kk,1); mu=(e*M).sum(2)/c; ss=(((e-mu[...,None])*M)**2).sum(2)/(m*gg)**2
        return mu,ss
    a,sa=part(idx,k1,g[0]); b,sb=part(~idx,m-k1,g[1]); est=(a-b).mean(1); se=np.sqrt((sa+sb).sum(1))/V
    from scipy.stats import norm
    c=abs(est)<=norm.ppf(.975)*se; f=lambda s:f'{s.mean():.3f}'+(f' cov {c[s].mean():.3f}' if s.sum()>200 else '')
    print(f'n={n} treated={p}: both arms everywhere {f(occ)} | plan shows {f(show)} | hides {f(occ&~show)}')
