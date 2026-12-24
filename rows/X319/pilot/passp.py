"""Pass probability of the plan's coverage gates: the exact 99% interval inside [lo, hi]."""
import numpy as np; from scipy import stats
def band(R, lo, hi):
    k=np.arange(int(.9*R), R+1); L=stats.beta.ppf(.005,k,R-k+1); U=np.where(k<R,stats.beta.ppf(.995,k+1,R-k),1.); ok=(L>=lo)&(U<=hi); return k[ok].min(),k[ok].max()
def p(R,lo,hi,c): a,b=band(R,lo,hi); return stats.binom.cdf(b,R,c)-stats.binom.cdf(a-1,R,c)
for R in (30000,60000): print("thin",R,{c:round(p(R,.94,.97,c),5) for c in (.92,.935,.943,.944,.945,.947,.95,.96,.965)})
for R in (20000,): print("dense",R,{c:round(p(R,.935,.965,c),5) for c in (.94,.942,.944,.945,.95,.955,.96)})
def fail_low(R,c): # control: whole interval below .95
    k=np.arange(int(.8*R),R); U=stats.beta.ppf(.995,k+1,R-k); m=k[U<.95].max(); return stats.binom.cdf(m,R,c)
print("control wholly below .95 at 60,000", {c:round(fail_low(60000,c),5) for c in (.90,.93,.94,.945)})
