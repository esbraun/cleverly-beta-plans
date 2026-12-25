# reader's coverage among supported fits when the effect size varies over analyses: c ~ half normal(tau), grid interpolation
import sys,numpy as np; from rules import *
d=load(["b.csv"]); 
for sh in ("const","w1"):
    G={float(c.split(":")[2]):g for c,g in d.groupby("cfg") if c.split(":")[1]==sh}; cs=np.array(sorted(G))
    for tau in (.05,.1,.2,.4):
        x=np.linspace(0,1.5,3001); w=np.exp(-x**2/2/tau**2); w/=w.sum()
        o=f"{sh} tau {tau}: "
        for nm in ("every fit","plan","U<=.25","U<=.15"):
            for e,s in (("ext","se"),("ext1","sd1")):
                L=np.interp(x,cs,[ (RULES[nm](G[c],G[c][s])&G[c][e].notna()).mean() for c in cs]); M=np.interp(x,cs,[((RULES[nm](G[c],G[c][s])&(G[c][e]==0))).mean() for c in cs])
                o+=f" {nm}/{e} lab {w@L:.2f} cov {1-(w@M)/(w@L):.3f};"
        T=np.interp(x,cs,[G[c].today.mean() for c in cs]); T1=np.interp(x,cs,[G[c].today1.mean() for c in cs]); print(o,f"today {w@T:.3f} {w@T1:.3f}")
