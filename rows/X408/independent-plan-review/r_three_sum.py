"""Total of the full plan minus the mean of two other plans; also T - .9 T0. Coverage of today's interval in full samples."""
import fix_sum
from routes import *
R3={"rule":RULE,"none":0,"all":1}
N=[f"cif_regimen[{p}, {c} @ t=2]" for p in R3 for c in "PQ"]
fs={"rule-(none+all)/2":np.array([1,1,-.5,-.5,-.5,-.5]),"rule-.9 none":np.array([1,1,-.9,-.9,0,0]),"rule-none":np.array([1,1,-1,-1,0,0.])}
T=.9975;q=.28;t0=(T+q)/2; tv=np.array([T,T,t0,t0,t0,t0])/2
out={k:[0,0] for k in fs};n=0
for s in range(200):
    d=law([408992,s],p=(.5,.995))
    if not (d.E2[d.W==d.A]==1).all(): continue
    n+=1; r=seeded(d,regimens=R3,reference="none")
    for k,b in fs.items():
        e=r.contrast(lambda x:float(x@b),N,gradient=lambda x:b); out[k][0]+=e.supplies_inference; out[k][1]+=abs(e.psi-tv@b)<=1.96*e.plugin_std_error
print("full",n,"[kept, covers today]",out)
