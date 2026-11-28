import numpy as np
from scipy.stats import norm, binom, t as tdist
z=norm.ppf(0.995)
def p(R,c):
    s=c/R**0.5; return 2*norm.cdf((0.07-z*s)/s)-1
for c in (0.726,0.756):
    print("c",c,[(R,round(p(R,c),4)) for R in (800,1600,2400)])
N=32
for R in (3200,3600,4000):
    a,b=p(R,0.726),p(R,0.756)
    print(R, round(a,5), round(a**N,4), round(b,5), round(b**N,4))
R=4000
lo=np.ceil(0.92*R); hi=np.floor(0.98*R)
cov=binom.cdf(hi,R,.95)-binom.cdf(lo-1,R,.95); print("cov row",cov, "1-cov",1-cov)
# bias equivalence: 99% two-sided Student interval inside +-0.25 SDs
se=1/np.sqrt(R); tq=tdist.ppf(0.995,R-1)
def bpass(b): return norm.cdf((0.25-b)/se - tq) - norm.cdf((-0.25-b)/se + tq)
for b in (0,0.15,0.2,0.209,0.21):
    print("bias",b,round(bpass(b),5), "32 rows", round(bpass(b)**N,4))
# undershoot fraction at which pass=1/2, S1 numbers
S=np.sqrt(.3*.2/.8); sg=np.sqrt(.2273); nu=np.sqrt(1.8842); nub=nu*1.0133
print("S",S,"S sigma nubar",S*sg*nub, "S sigma nu", S*sg*nu)
for sd in (0.0149,0.015):
    k=S*sg*nub/sd; b50=0.25-tq*se; print("sd",sd,"bias at 50%",b50,"undershoot",b50/k)
# exact endpoint 32-row at .972
kmin=3869
for c in (0.975,0.972):
    pr=1-binom.cdf(kmin-1,R,c); print("exact",c,pr,pr**N)
# total products at nominal
for c in (0.726,0.756):
    tot=p(R,c)**N*cov**N*bpass(0)**N
    print("total",c,round(tot,4))
