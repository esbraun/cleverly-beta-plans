import numpy as np
from scipy.special import gammaln
from scipy.stats import norm
def c(nu): return np.sqrt(2/nu)*np.exp(gammaln((nu+1)/2)-gammaln(nu/2))
def p(R,nu,k=3.5,extra=0.0,center=None):
    mu=c(nu) if center is None else center
    sd=np.sqrt(((k-1)/4+1/(2*nu)+extra)/R); hw=2.576*sd
    return norm.cdf((1.07-hw-mu)/sd)-norm.cdf((0.93+hw-mu)/sd)
R=5200
for nu in (15,20,30,31,63): print(nu, round(c(nu),4), round(p(R,nu),4))
ps=[p(R,nu) for nu in (15,31,63,15,31,63,20,30,31)]
print('family9',round(np.prod(ps),4))
# with bootstrap MC term 1/(2*200) and kurtosis 4
print('boot df15 extra', round(p(R,15,extra=1/(2*200)),4), 'k=4',round(p(R,15,k=4.0),4))
# family counting arms as independent per (cell,arm): 4 arms x 6 cells + S3 2 + U 2 + P 1
