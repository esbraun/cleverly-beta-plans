from tests.studies import mtp_boundaries_common as c
import numpy as np
from scipy.integrate import quad
tot=0
for w2 in (0,1):
    u=c.upper(w2)
    f=lambda w1: c.w1_pdf(w1)*(1-c.tn_cdf(u-1, c.mean1(w1,w2), u))
    tot+=0.5*quad(f,-2.5,2.5,epsabs=1e-12)[0]
print(tot, c.share_at_least(lambda u: u-1, 1))
f=c.sample(4_000_000, 77)
u=c.upper(f.W2)
print((f.A1>=u-1).mean(), (f.A2>=u-1).mean())
