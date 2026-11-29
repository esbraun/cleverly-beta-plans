import numpy as np
from scipy.special import gammaln
from scipy.stats import norm, t, binom, beta
def c(nu): return np.sqrt(2/nu)*np.exp(gammaln((nu+1)/2)-gammaln(nu/2))
def p_pass(R,nu,kurt=3.5,boot_extra=0.0):
    mu=c(nu)
    var=(kurt-1)/(4*R)+ (1/(2*nu)+boot_extra)/R
    sd=np.sqrt(var); hw=2.576*sd
    return norm.cdf((1.07-hw-mu)/sd)-norm.cdf((0.93+hw-mu)/sd), mu, sd
for R in (3200,4000,4800):
    out=[]
    for nu in (15,20,30,31,63):
        p,mu,sd=p_pass(R,nu); out.append((nu,round(mu,4),round(p,4)))
    print(R,out)
# family: cells df15,31,63 x configA,B ; plus S3 df20, U df30, poststrat df31
R=4800
ps=[p_pass(R,nu)[0] for nu in (15,31,63,15,31,63,20,30,31)]
print('family9',np.prod(ps))
# coverage G1: exact 99% lower (Clopper-Pearson one-sided) >=0.90 at true cov 0.95 (t exact) and 0.94
def g1(R,cov):
    ks=np.arange(R+1); pk=binom.pmf(ks,R,cov)
    low=beta.ppf(0.01,ks,R-ks+1); low[0]=0
    return pk[low>=0.90].sum()
print('G1',g1(4800,0.95),g1(4800,0.93))
# coverage with t(nu) when truth normal & variance chi2_nu -> exact 0.95; with normal ref:
for nu in (15,31,63):
    print(nu,'normal-ref cov', round(2*t.cdf(1.96,nu)-1,4))
# mutation control: Fay rho=0.5 read with BRR scale -> SE ratio *0.5 ; iid control paired ratio target
# iid control: paired ratio upper99 < 0.80 ; with true ratio r and sd of paired ratio ~ small
for r in (0.6,0.7,0.75):
    sd=np.sqrt(1/(2*4800)*0.5)  # paired: SD cancels, only SE noise; rough
    print('iid ratio',r,'power',norm.cdf((0.80-2.576*sd-r)/sd))
for R in (5200,5600,6000):
    ps=[p_pass(R,nu)[0] for nu in (15,31,63,15,31,63,20,30,31)]
    print(R,'family9',round(np.prod(ps),4),[round(x,4) for x in ps[:3]])
# LTMLE cell df31
print('ltmle 4000', p_pass(4000,31)[0], '4800',p_pass(4800,31)[0])
