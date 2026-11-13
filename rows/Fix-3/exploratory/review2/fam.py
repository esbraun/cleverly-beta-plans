import numpy as np
from scipy import stats
from scipy.stats import binom
R=2000
ks=np.arange(R+1)
lo = np.where(ks>0, stats.beta.ppf(.005, np.maximum(ks,1), R-ks+1), 0.)
cmin = ks[lo>=.92].min()
def two(p,R=2000,w=0.0):
    tot=0.
    Svals=np.arange(R+1); pS=binom.pmf(Svals,R,1-w); keep=pS>1e-13
    ks=np.arange(R+1); lo=np.where(ks>0, stats.beta.ppf(.005,np.maximum(ks,1),R-ks+1),0.); cmin=ks[lo>=.92].min()
    for S,ps in zip(Svals[keep],pS[keep]):
        C=np.arange(S+1); hi=np.where(C<S, stats.beta.ppf(.995,C+1,np.maximum(S-C,1)),1.)
        tot+=ps*binom.pmf(C,S,p)[(C>=cmin)&(hi<=.98)].sum()
    return tot
def one_lo(p,R): 
    ks=np.arange(R+1); lo=np.where(ks>0, stats.beta.ppf(.005,np.maximum(ks,1),R-ks+1),0.)
    return binom.pmf(ks,R,p)[lo>=.92].sum()
p95=two(.95); p95w=two(.95,w=.0003); p95r=two(.95,w=.0157)
print("cell p=.95 w=0:",round(p95,5)," w=.0003:",round(p95w,5)," w=.0157:",round(p95r,5))
print("R=1600 cell:", round(two(.95,1600),5), " R=2400:", round(two(.95,2400),5))
lev=two(.95,4000); print("R=4000 cell:", round(lev,6))
c12 = p95w*p95**11   # boundary_mean w=.0003, 11 others w=0
print("12 two-sided cells (plan assumption, rare_ate w=0):", round(c12,4), " x leverage cov:", round(c12*lev,4))
nh=one_lo(.95,2000); print("nonh1 one-sided p=.95 R=2000:", round(nh,4), " two estimands:", round(nh**2,4))
fam_plan = c12*lev*0.9999*0.987*1.0*nh
print("family as plan (one nonh1 clause, gain .987, SE .9999):", round(fam_plan,4))
print("family with two nonh1 clauses:", round(fam_plan*nh,4))
c12r = p95w*p95**10*p95r
print("family with rare_ate at w=.0157 (inherited constant cells):", round(c12r*lev*0.9999*0.987*nh*nh,4))
for p in (.964,.967,.970,.973,.976):
    print("logit_msm pass at p=%.3f:"%p, round(two(p),4))
preds = dict(boundary_mean=(.9547/(1-.0003),.0003), logit_msm=(.97,0), id_a=(.944,0), id_w=(.954,0), comp=(.9483,0),
             mar=(.945,0), rare_ey0=(.956,0), rare_ate=(.9556,.0157), st_ey1=(.9535,0), st_ate=(.948,0), ln06=(.9435,0))
prod=1
for k,(p,w) in preds.items():
    v=two(min(p,.9999),w=w); prod*=v; print(f"  predicted {k}: p={p:.4f} w={w}: {v:.4f}")
print("product at predicted readings (rare_ate with inheritance):", round(prod,3))
print("kish control P(upper>.98) at p=.974 R=2000:", round(1-binom.pmf(np.arange(R+1),R,.974)[np.where(np.arange(R+1)<R, stats.beta.ppf(.995,np.arange(R+1)+1,np.maximum(R-np.arange(R+1),1)),1.)<=.98].sum(),4))
print("normal control P(lower<.92) p=.9247:", round(1-one_lo(.9247,2000),4))
print("trigger-off at p=.848 R=2000 P(lower<.92):", round(1-one_lo(.848,2000),6))
print("b>=8 threshold: 0.005**(1/7), 0.005**(1/8):", round(.005**(1/7),4), round(.005**(1/8),4), " P(Pois(21)>=8):", round(stats.poisson.sf(7,21),6))
print("t/z-1 times nu at nu=250, 50, 20:", [round((stats.t.ppf(.975,v)/stats.norm.ppf(.975)-1)*v,3) for v in (250,50,20)])
print("coverage shift at nu=250:", round(2*(stats.t.cdf(stats.norm.ppf(.975)*stats.t.ppf(.975,250)/stats.norm.ppf(.975),1e9)-.975),5),
      " normal cov of z*t250/z:", round(2*stats.norm.cdf(stats.t.ppf(.975,250))-1-.95,5), " t5:", round(2*stats.norm.cdf(stats.t.ppf(.975,5))-1-.95,4))
