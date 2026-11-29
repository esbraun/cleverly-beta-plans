"""Review 2: must-fail cells, bias in efficient SD (plan's unit) and in the SD of D at the wrong limits
(a proxy for the cell's own empirical SD, which the harness standardizes by), and the harness's
bias_discriminated probability at R = 1000."""
import sys, numpy as np, pop
from pop import ex, lg
from scipy.stats import norm
from lawS import static_eff, static_sd, ipsi_sd, blocks
deltas=[0.5,2.0]; v=sys.argv[1]; fam=sys.argv[2]
L=pop.law_S(v); nu0=L.truth
W1,W2,W3=L.W; W1w,W2w,W3w=L.Ww; M1,M2=L.M
X0=(L.Xwa,L.Xc,L.Xw_a,L.Xw)
def setp(k):
    n=len(L.p)
    if k=="p1":
        L.Xwa=lambda AA: np.ones((n,1)); L.Xc=lambda: np.ones((n,1)); L.Xw_a=lambda a: np.ones((L.nw,1)); L.Xw=lambda: np.ones((L.nw,1))
    else: L.Xwa,L.Xc,L.Xw_a,L.Xw=X0
def version(nu,t):
    if t=="g1": nu["G"]=ex(lg(nu0["G"])-4*W1w*W2w)
    if t=="g2": nu["G"]=pop.wrong_nuisances(L,{"g"})["G"]
    if t=="q1":
        for a in (0,1): nu["Q"][:,a]=ex(lg(nu0["Q"][:,a])-1.5*(2*a-1))
    if t=="b1":
        for a in (0,1):
            for z in (0,1): nu["B"][:,a,z]=ex(lg(nu0["B"][:,a,z])+2*(z-.5)*W1)
    if t=="b4":
        for a in (0,1):
            for z in (0,1): nu["B"][:,a,z]=ex(lg(nu0["B"][:,a,z])+(M2-.7)*W1)
    if t=="b2": nu["B"]=pop.wrong_nuisances(L,{"b"},"b")["B"]
    if t=="b3": nu["B"]=pop.wrong_nuisances(L,{"b"})["B"]
    if t=="h1": nu["H"]=pop.wrong_nuisances(L,{"h"},"h")["H"]
    if t=="h2": nu["H"]=pop.wrong_nuisances(L,{"h"})["H"]
    if t=="r1":
        for a in (0,1):
            r=ex(lg(nu0["R"][:,a,1])+1.5*(2*M1-1)); nu["R"][:,a,1],nu["R"][:,a,0]=r,1-r
    return nu
disc=lambda g: norm.cdf(np.sqrt(1000)*(abs(g)-0.25)-norm.ppf(.995))
if fam=="static":
    th0=pop.static_fit(L,nu0,blocks); e0=static_eff(th0); sd0=static_sd(L,nu0,th0)
else:
    s0=pop.ipsi_fit(L,nu0,deltas); e0=pop.ipsi_effects(s0,deltas); sd0=ipsi_sd(L,nu0,s0,deltas)
for c in sys.argv[3].split(";"):
    nu={a:b.copy() for a,b in nu0.items()}; pk=None
    for t in c.split("+"):
        if t.startswith("p"): pk=t
        else: nu=version(nu,t)
    setp(pk or "p2")
    if fam=="static":
        th=pop.static_fit(L,nu,blocks,pwrong=pk is not None); e=static_eff(th); sdw=static_sd(L,nu,th,) if pk is None else None
    else:
        est=pop.ipsi_fit(L,nu,deltas,pwrong=pk is not None); e=pop.ipsi_effects(est,deltas); sdw=ipsi_sd(L,nu,est,deltas) if pk is None else None
    setp("p2")
    best=max(e0,key=lambda k:abs(e[k]-e0[k])/sd0[k])
    zb=(e[best]-e0[best])/sd0[best]
    s=f"{v} {c:7s} largest {best}: bias/effSD {zb:+.3f} P(disc|effSD) {disc(zb):.3f}"
    if sdw is not None:
        zo=(e[best]-e0[best])/sdw[best]; s+=f" | SD(D at limits)/effSD {sdw[best]/sd0[best]:.3f} bias/ownSD {zo:+.3f} P(disc|ownSD) {disc(zo):.3f}"
    print(s, flush=True)
