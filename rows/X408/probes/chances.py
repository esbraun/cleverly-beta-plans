"""B input probabilities under independent laws. Polynomial integration on uniform ranges."""
import numpy as np
from numpy.polynomial.legendre import leggauss
# Tensor when K=3. Integrate v analytically for the uniform branch.
x,w=leggauss(302)
x=.7+.2*x
w=w/2
q=empty=ctl=0.
for n in (100,300,600):
    for u,wt in [(1.,1.),(x,w),(np.outer(x,x),np.outer(w,w))]:
        for t,forced,mix in [(1,False,.5),(.9,False,.25),(.9,True,.25)]:
            a=.5*t*u
            def power(b): return np.exp(n*np.log1p(-b))
            if forced:
                present=1.
                # All survivors removed, no terminal failures.
                l=1-a*(1-1/n)
                h=1-a*(1-12/n)
                bad=.5*power(a)+.5*(h**(n+1)-l**(n+1))/((h-l)*(n+1))
            else:
                present=.5+.5*(power(a/n)*(1-a/n)-power(12*a/n)*(1-12*a/n))/(11*a/n*(n+1))
                bad=power(a)
            q+=mix*np.sum(wt*(present-bad))/9
            empty+=mix*np.sum(wt*bad)/9
        # W=1, A=0 never follows target, survives with probability >= .6^K.
        k=np.ndim(u)+1
        ctl+=(1-.45*.6**k)**(n//2)/9
print("full, terminal empty, upper bound no control survivor",q,empty,ctl)
for N in (60,400):
    print(N,"no full, all full, some empty, no dynamic full, no static full, any control bound",
          (1-q)**N,q**N,-np.expm1(N*np.log1p(-empty)),(1-q/2)**N,(1-q/2)**N,N*ctl)
