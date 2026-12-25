import re,numpy as np
from scipy.stats import beta,norm
rng=np.random.default_rng(1);D=20000
def cp(R,p0,n0):
    p=np.clip(p0+np.sqrt(p0*(1-p0)/n0)*rng.standard_normal(D),0,1);k=rng.binomial(R,p)
    return np.mean((beta.ppf(.005,k,R-k+1)>=.92)&(beta.ppf(.995,k+1,R-k)<=.98))
def sr(R,r0,n0,K=3.5):
    r=r0*(1+np.sqrt((K-1)/4/n0)*rng.standard_normal(D)); e=r*(1+np.sqrt((K-1)/4/R)*rng.standard_normal(D)); s=e*np.sqrt((K-1)/4/R)*2.576
    return np.mean((e-s>=.93)&(e+s<=1.07))
cell=None;out={}
for l in open(__file__.replace('pp.py','width-pilot.txt')):
    if l.startswith('j'): cell=l.split()[0]; continue
    m=re.search(r'(\w+) cov ([\d.]+) SEratio ([\d.]+)',l); out[cell,m[1]]=(float(m[2]),float(m[3]))
for R in (12000,20000,24000,28000,32000):
    miss={k:2-cp(R,v[0],4000)-sr(R,v[1],4000) for k,v in out.items()}
    print(R,'sum of misses',round(sum(miss.values()),4),{k[0]+k[1]:round(x,3) for k,x in miss.items() if x>.001})
print('t band',[ (R,round(cp(R,.9525,2400),4)) for R in (4000,5600)])
print('t band, 13 members',[(R,round(cp(R,.949,2000),4)) for R in (4000,5600)])
