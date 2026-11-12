import sys; sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np
from tests.studies.evidence.registry import Margins
from tests.studies import repeated_sizing as rs
m=Margins()
for R in (1000,1200,1600,2000):
    print(R, [round(float(rs.bias_equivalent_probability(m,b,R)),4) for b in (0.0,0.10,0.15,0.20)], "discr", [round(rs.bias_discriminated_probability(m,g,R),4) for g in (0.40,0.45,0.5)])
p={R: float(rs.calibration_pass(m,R,np.array([1.0]))[0]) for R in (2000,2400,2800,3200)}
for k in range(1,9):
    best=min(R for R in p if p[R]**k>=0.95); print("k",k,"R",best,round(p[best]**k,4))
from scipy.stats import binom, beta
# one-sided upper CP 99.5% < bound probability when true coverage == bound
def bound_fail(R,c,conf=0.99):
    tail=(1-conf)/2
    k=np.arange(R+1); up=np.where(k<R, beta.ppf(1-tail,k+1,R-k),1.0)
    fail=k[up<c]; return float(binom.cdf(fail.max(),R,c)) if fail.size else 0.0
for R in (2800,3200): print("boundfail",R,round(bound_fail(R,0.9325),5), "witness share>=0.5 at true 0.7", float(binom.cdf(int(0.5*R)-1,R,0.7)))
# coverage band fail for control coverage 0.82
acc=rs.accepted_counts(m,3200); print("ctl in band prob @0.82", float(binom.cdf(acc[1],3200,0.82)-binom.cdf(acc[0]-1,3200,0.82)))
print("floor pass widened @0.95 R=3200", rs.coverage_floor_pass_probability(m,3200,0.95))
