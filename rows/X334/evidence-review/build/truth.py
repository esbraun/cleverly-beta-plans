import sys; sys.path.insert(0,'/path/to/cleverly-tmle')
import numpy as np
from scipy.special import expit
from tests.studies.correlated_contrast_interval import _policy_truth,_longitudinal
print('mod',_policy_truth())
# independent: 2-D Gauss-Hermite x Gauss-Legendre
x,wx=np.polynomial.hermite_e.hermegauss(80); wx=wx/np.sqrt(2*np.pi)
t,wt=np.polynomial.legendre.leggauss(400)
lo,hi=-14,-.4; l=(t+1)/2*(hi-lo)+lo; wl=wt*(hi-lo)/2
W,L=np.meshgrid(x,l,indexing='ij')
f=(expit(-3.4+.5*W+.8*L+.3+1.6)-expit(-3.4+.5*W+.8*L+.3))*np.exp(-.5*(L-.4*W+.4)**2)/np.sqrt(2*np.pi)
print('gh',wx@f@wl)
r=np.random.default_rng(5);w=r.normal(size=20_000_000);l=.4*w-.4+r.normal(size=w.size)
d=np.where(l>-.4,0,expit(-3.1+.5*w+.8*l+1.6)-expit(-3.1+.5*w+.8*l));print('mc',d.mean(),d.std()/w.size**.5)
R=[[.56,.0007],[.0016,.22]]
m=lambda x,y:sum(R[a][b]*(x if a else 1-x)*(y if b else 1-y) for a in(0,1) for b in (0,1))
print('two_stoch',m(.72,.58)-m(.58,.72),_longitudinal('two_stochastic',np.random.default_rng(1),500)[1])
