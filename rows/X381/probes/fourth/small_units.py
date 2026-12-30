"""Small two-score log-ratio fits over units (S times u, Z over u) and levels: what is lost against unit 1."""
import sys, warnings, numpy as np
from collections import Counter
warnings.simplefilter("ignore")
import pathlib
SRC=open(pathlib.Path(__file__).parents[1]/"third"/"routes3.py").read(); exec(SRC.split("def row(e)")[0])
part=int(sys.argv[1]); C=Counter(); mv={}
for n in (240,800):
    for i in range(part, 200 if n==240 else 100, 4):
        d=frame(pattern(n,0.,1.),seed=i); d=d.assign(S=.15+.25*d.W,Z=.08+.22*d.W**2+.02*d.S)
        (f,D,sc),k=capture(d,"log_ratio",cross_fit=True,n_folds=3)
        try: a0=shipped(f,D,sc,**k)
        except Exception: C[n,"fails at 1"]+=1; continue
        C[n,"fits"]+=1; C[n,"retry at 1"]+=a0.span["reduced"]>0
        for u,L in ((1e-12,0),(1e-4,0),(1e-2,0),(.1,0),(10,0),(100,0),(1e4,0),(1e12,0),(1,1e3),(3.6e12,1.7e18)):
            try: a=shipped(f,D,{"S":L+u*sc["S"],"Z":sc["Z"]/u},**k)
            except Exception as e: C[n,(u,L),"fails"]+=1; continue
            C[n,(u,L),"dropped"]+=a.span["out_of_span"]>1e-8
            e,b=a[SL],a0[SL]
            C[n,(u,L),"slope interval lost"]+=b.supplies_inference and not e.supplies_inference
            both=[x.status=="supported" and x.compared.status=="supported" for x in (a0,a)]
            C[n,(u,L),"supported lost"]+=both[0] and not both[1]; C[n,(u,L),"supported won"]+=both[1] and not both[0]
            mv.setdefault((n,(u,L)),[]).append(abs(e.psi*u-b.psi)/b.plugin_std_error)
for k,v in C.items(): print("C",k,v)
for k,v in mv.items(): print("M",k,*v)
