from tests.studies import repeated_sizing as s
from tests.studies.evidence.registry import Margins
from scipy.stats import norm
import numpy as np
m=Margins(); z=norm.ppf(.995)
for d,a in [(10000,[.991,.981,.985]),(4000,[1.019,.983]),(3200,[1.0005,.9795])]:
    x={f"t{i}__arm{i}":v for i,v in enumerate(a)}
    corr=lambda names:np.eye(len(names))
    g=s.calibration_groups(x,d,corr); tau=s.heterogeneity_bound(g)
    p=s.calibration_family_pass_probability(m,5600,g,tau)
    print(d,s.calibration_pass(m,5600,np.array(a)),p,s.calibration_replicates(m,x,d,corr))
    for i,h in enumerate(g):print(a[i],s.calibration_family_pass_probability(m,5600,[h],tau))
for r,n in [(1.134,17600),(1.105,17600),(1.24,5600),(.984,5600)]:
    print('ratio',r,n,norm.cdf((r-1.07)*np.sqrt(n)/(.74*r)-z))
for b,c in [(.9,1.48),(.54,.96)]:
    print('growth',norm.cdf((c-b)*np.sqrt(1000/(2+(b*b+c*c)/2))-z))
for a in [.991,.981,.985,1.019,.983,.94,1.08]:
    print('plug-in',a,s.calibration_pass(m,5600,np.array([a]))[0])
u,v=np.polynomial.hermite.hermgauss(60)
r=1.134*(1+u*np.sqrt(2)*.74/np.sqrt(2000))
pr=np.dot(v,norm.cdf((r-1.07)*np.sqrt(17600)/(.74*r)-z))/np.sqrt(np.pi)
print('glm predictive',pr,'joint approximate',pr*.93952152*.98666554)
print('primary',s.primary_replicates(m,{'intercept':3820},4000,implementations=1))
print('bias',s.bias_equivalent_probability(m,np.array([.1,.15,.3]),2400),'negative',s.bias_discriminated_probability(m,.54,1000))
for b,c in [(.9,1.48),(.54,.96)]:
    sd=np.sqrt((2+(b*b+c*c)/2)/1000)
    print('growth predictive',norm.cdf(((c-b)/sd-z)/np.sqrt(1.5)))