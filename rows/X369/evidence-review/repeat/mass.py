import numpy as np
rng=np.random.default_rng(369)
for j in (101,10001,1000001):
    n=j//2
    h=rng.binomial(1,.2,100000)
    x,y=rng.binomial(n,.2,(2,len(h)))
    for w in (j**.5,2):
        t=n+w
        p=(w*h+x)/t
        dh=.5*w*(p-h)/n
        d0=.5*p/(t-1)
        d1=.5*(p-1)/(t-1)
        ss=dh**2+x*d1**2+(n-x)*d0**2+.25*y*(1-y/n)/(n-1)**2
        ds=dh+x*d1+(n-x)*d0
        ratio=(1-1/j)*(ss-ds**2/j)/(.04*((w*w+n)/t**2+1/n))
        print(j,round(w,2),*[round(ratio[h==k].mean(),4) for k in (0,1)])
