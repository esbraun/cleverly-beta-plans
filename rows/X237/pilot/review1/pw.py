import numpy as np
from scipy.stats import norm,binom,beta
f=lambda r:2*norm.cdf(1.959964*(1-r))-1
print({r:round(f(r),4) for r in(.01,.02,.0218,.0219,.025,.05,.052,.1,.108,.168,.25,.5)})
R=8000
def cov(p,lo=.92,hi=.98):
    k=np.arange(R+1); L=beta.ppf(.005,k,R-k+1); U=beta.ppf(.995,k+1,R-k); ok=(np.nan_to_num(L)>=lo)&(np.nan_to_num(U,nan=1)<=hi); return binom.pmf(k,R,p)[ok].sum()
z=2.5758
for rho in(1,.98,.97,.96,.955,.95):
    s=rho/np.sqrt(2*R)
    ps=norm.cdf((1.07-z*s-rho)/s)-norm.cdf((.93+z*s-rho)/s)
    print("SE/SD",rho,"sd",round(s,5),"halfwidth",round(z*s,4),"P(ratio in band)",round(ps,5),"slack/sd",round((rho-.93)/s-z,2),"P(cov)",round(cov(2*norm.cdf(1.96*rho)-1),5))
# controls
for rho,th in((.90,.95),(.75,.93)):
    s=rho/np.sqrt(2*R); print("control",rho,"P(upper<",th,")",norm.cdf((th-z*s-rho)/s), "slack",(th-rho)/s-z)
