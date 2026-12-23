# extended known range [-W-,1+W-] from signed kernel weights, on the archived acceptance fits
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import numpy as np
from scipy.stats import norm
from cleverly.dose_response import equivalent_kernel
a=np.load('/tmp/acc/all.npy'); z=norm.ppf(.975)
def neg(h,x,lo,hi):
    L,U=max(lo,x-h),min(hi,x+h); g,w=np.polynomial.legendre.leggauss(400)
    t=(U-L)/2*g+(U+L)/2; k=equivalent_kernel(t,x,h,(lo,hi))
    return float(((U-L)/2*w)@np.maximum(-k,0))
sup={'contrast':(0,5),'strata':(0,5),'twin':(.5,5.5)}
def cov(d,m):
    p,s,t=d['psi'],d['se'],d['T']
    if m is None: lo,hi=p-z*s,p+z*s
    else:
        L,U=-m,1+m; f=lambda x:np.log((x-L)/(U-x)); sl=(U-L)/((p-L)*(U-p)); c=f(p); lo,hi,t=c-z*s*sl,c+z*s*sl,f(t)
    return '/'.join(f'{v:.3f}' for v in(((lo<=t)&(t<=hi)).mean(),(hi<t).mean(),(lo>t).mean()))
for c in('contrast','strata','alarm-a-2000','twin'):
    D=a[(a['cell']==c)&(a['k']>=60)]
    for h,x,st in sorted({(float(r['h']),float(r['a0']),str(r['st'])) for r in D[['h','a0','st']][:300000:7]}):
        d=D[(D['h']==h)&(D['a0']==x)&(D['st']==st)]
        if len(d)<2500: continue
        m=neg(h,x,*sup.get(c,(.5,4.5)))
        print(f"{c:13}{h:4}{x:6} {st:4} W-={m:.3f} T={d['T'][0]:.2f} k={d['k'].mean():.0f} m={len(d)} wald {cov(d,None)} logit01 {cov(d,0.)} logitW {cov(d,m)}")
