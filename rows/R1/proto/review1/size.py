from scipy.stats import norm
from scipy.optimize import brentq
import numpy as np
P=lambda R,c: max(0,2*norm.cdf(0.07/(c/np.sqrt(2*R))-norm.ppf(0.995))-1)
for R,p in ((800,.16),(1600,.80),(2400,.95)):
    print("R=%d guide p=%.2f -> fitted c=%.3f"%(R,p,brentq(lambda c:P(R,c)-p,0.5,2)))
for c in (1.0,1.07,1.10,1.15,1.20):
    print("c=%.2f"%c, " ".join("R=%d row=%.3f K3=%.3f K4=%.3f K6=%.3f"%(R,P(R,c),P(R,c)**3,P(R,c)**4,P(R,c)**6) for R in (2400,3200)))
