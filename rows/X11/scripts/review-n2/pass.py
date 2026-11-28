from scipy.stats import norm
z=norm.ppf(0.995)
def p(R,c):
    s=c/R**0.5; return 2*norm.cdf((0.07-z*s)/s)-1
for c in (0.726,0.756):
    print("c",c,[ (R,round(p(R,c),5)) for R in (800,1600,2400)])
for R in (3200,3600,4000):
    a,b=p(R,0.726),p(R,0.756)
    print(R, round(a,5), round(a**30,4), round(b,5), round(b**30,4))
# coverage band [0.92,0.98] at R=4000 true .95
import numpy as np
from scipy.stats import binom
for R in (3600,4000):
    lo=np.ceil(0.92*R); hi=np.floor(0.98*R)
    print("cov",R, binom.cdf(hi,R,.95)-binom.cdf(lo-1,R,.95))
# exact endpoint: CP 99% lower bound >= 0.96 when true coverage .975
from scipy.stats import beta
for R in (3600,4000):
    k=np.arange(R+1); lb=beta.ppf(0.01,k,R-k+1)
    kmin=k[np.nan_to_num(lb)>=0.96].min()
    print("exact",R,kmin, 1-binom.cdf(kmin-1,R,0.975), "two-sided 99%:", end=" ")
    lb2=beta.ppf(0.005,k,R-k+1); kmin2=k[np.nan_to_num(lb2)>=0.96].min(); print(1-binom.cdf(kmin2-1,R,0.975))
