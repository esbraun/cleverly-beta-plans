from tests.studies import mtp_boundaries_common as c
import numpy as np
ov=lambda a,u: (c._branches(a,u)>=1.5)&(c._branches(a,u)<4)
print("p4 overlap", c.mass_where(ov,1,(0.5,5.5)), c.mass_where(ov,1,(0.5,5.5),order=160), c.mass_where(ov,2,(0.5,5.5)))
f=c.sample(1_000_000, 4002)
u=c.upper(f.W2)
print((f.A1>=u-1).mean(), (f.A2>=u-1).mean())
d=c._branches(f.A1,u); print(((d>=1.5)&(d<4)).mean())
