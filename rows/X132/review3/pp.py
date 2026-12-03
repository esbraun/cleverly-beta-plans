# Exact pass probabilities of B-cell gates against 99% Clopper-Pearson bounds.
import numpy as np
from scipy.stats import beta, binom
def up(k,R,a=0.01): return np.where(k==R,1.0,beta.ppf(1-a/2,k+1,R-k))
def lo(k,R,a=0.01): return np.where(k==0,0.0,beta.ppf(a/2,k,R-k+1))
def p_upper(R,ceil,p):
    k=np.arange(R+1); return binom.pmf(k,R,p)[up(k,R)<=ceil].sum()
def p_lower(R,floor,p):
    k=np.arange(R+1); return binom.pmf(k,R,p)[lo(k,R)>=floor].sum()
for p in (0.05,0.052,0.055,0.06): print("B2 R=3200 ceil .075 at",p,round(p_upper(3200,.075,p),4))
for p in (0.021,0.05,0.055,0.06): print("B2L R=2000 ceil .075 at",p,round(p_upper(2000,.075,p),4))
for p in (0.85,0.86,0.88): print("B3 R=1000 floor .80 at",p,round(p_lower(1000,.80,p),4))
