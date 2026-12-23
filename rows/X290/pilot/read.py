import numpy as np
from scipy.stats import norm,t as T
a=np.load('/tmp/acc/all.npy'); z=norm.ppf(.975)
def lg(x): return np.log(x/(1-x))
def cov(d,kind):
    p,s,k,t=d['psi'],d['se'],d['k'],d['T']
    if kind=='wald': lo,hi=p-z*s,p+z*s
    if kind=='t': q=T.ppf(.975,np.maximum(k-1,1)); lo,hi=p-q*s,p+q*s
    if kind.startswith('logit'):
        q=z if kind=='logit' else T.ppf(.975,np.maximum(k-1,1))
        ok=(p>0)&(p<1); u=np.full(len(p),np.nan); u[ok]=lg(p[ok]); w=s/(p*(1-p))
        lt=lg(t); lo,hi=u-q*w,u+q*w; t=lt
    b=~(hi>=t); ab=~(lo<=t)&~b
    return 1-(b|ab).mean(),b.mean(),ab.mean()
print('bands; kind: cov/below/above')
for c in np.unique(a['cell']):
    for lo,hi in((60,80),(80,120),(120,200),(200,1e9)):
        d=a[(a['cell']==c)&(a['k']>=lo)&(a['k']<hi)]
        if len(d)<1500: continue
        print(f"{c:15}{lo:4}-{hi:<6g}{len(d):7}",' '.join(f"{k}:"+'/'.join(f"{v:.3f}" for v in cov(d,k)) for k in('wald','t','logit','logit_t')))
print('contrast h=1 a=.1, h=.5 a=.25')
for h,x in((1,.1),(.5,.25),(1,4.9)):
    d=a[(a['cell']=='contrast')&(a['h']==h)&(a['a0']==x)]
    print(h,x,len(d),{k:tuple(round(float(v),4) for v in cov(d,k)) for k in('wald','t','logit','logit_t')},'out of (0,1)',((d['psi']<=0)|(d['psi']>=1)).sum())
