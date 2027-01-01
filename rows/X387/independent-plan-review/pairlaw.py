"""The X385 counterexample read as a single mean (x), under the X387 plan rule."""
import sys; sys.path[:0]=["/tmp/rev","/home/user/cleverly-beta-plans/rows/X385/evidence/ratios-pairs-repair"]
from own import *
import fit as F
r=F.fit("z"); x=r.estimates["ey_regimen[x]"]
print(x.psi,x.inference,x._level_hits)
s=limit(x)
print("x risks .9 on S,D,T, .2 U?, truth range below")
for n,y in zip(("old","plan","limit"),s[:3]): print(n,y.psi,y.ci,y.std_error)
print("m",s[3])
# truth: x stratum masses S,D,T=20 each risk .9; U 20 risk .0/.2; C 160 rows observed mean .05
for u in (0,.2): print("truth",(60*.9+20*u+160*8/160)/240)
