"""Cell 20's columns, the reach of the ratio readings, the gate at cell 33, and the share of a rare covariate in a g-formula's variance."""
import numpy as np
from scipy.stats import binom, norm
for n in (1600,1800,1900): k=binom.ppf(.0025,n,.25); print(f"cell 20, {n} clusters: 99.5% of draws keep at least {k:.0f} on both plans, {int(.02*k)} columns; share of draws with fewer than 400 on one plan {binom.cdf(399,n,.25):.2f}")
s=.005; z=norm.ppf(1-.01/20); print(f"z {z:.2f}")
for lim,t in ((.98,.96),(.98,.955),(.98,.97),(.96,.964),(.96,.956),(.96,.95)): print(f"reading at {lim}, true ratio {t}: P(flagged) {norm.cdf((lim-z*s-t)/s):.3f}")
f=.96-z*s; h=norm.ppf(.995)/np.sqrt(2*40000); print(f"reading at .96 flags half of the time at ratio {f:.4f}; for cell 33 (twin .992) SE/SD {f*.992:.3f}. The gate (99% interval above .93, half-width {h:.4f}) passes half of the time at {.93+h:.3f}")
for p,b in ((.05,.3),(.05,.5),(.05,.8)): c=b*b*p*(1-p); q=.2+b*np.array([0,1]); v=(1-p)*q[0]*(1-q[0])+p*min(q[1],1)*(1-min(q[1],1)); print(f"cell 36: binary covariate of risk {p}, effect {b} on the outcome (.2 without it): share of the residual variance {c/(c+v):.3f}, on equal rows")
print("fits", 20*40000+25*20000+2*20000+11*8000)
