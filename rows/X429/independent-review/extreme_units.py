import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'probes'))
from check import run; from norm import ip,raw,norm
import numpy as np
for c in (1e-9,1e-14,1e9,1e13):
  for m in (raw,norm):
    ip.solve_bounded_mechanism=m; o=[run(i,c,k) for i in range(6) for k in (True,False)]
    ip.solve_bounded_mechanism=norm; r=[run(i,1.,k) for i in range(6) for k in (True,False)]
    print(c,m.__name__,'caps',sum(bool(w) for *_,w in o),'of 12; max gap',max(abs(a[1].psi/c-b[1].psi) for a,b in zip(o,r)),{f.extra['adaptive_iptw'].stop for f,*_ in o})
