import math, numpy as np
from tests.studies import mediation_static_sizing as sz
for R in (2000,2400,4000):
    print(R, [round(sz.p_row(m,1000,R,0.003),5) for m in (0.0,0.05,0.10,0.128)], [round(sz.p_row(m,400,R,0.003),5) for m in (0.0,0.10,0.128,0.16)])
print(sz.family_pass([(0.0,1000)]*105,35,2000,0.003))
print(sz._NODES[:3], sz._WEIGHTS.sum())
