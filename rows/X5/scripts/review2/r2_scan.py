"""Static and IPSI: every declared cell under the plan's undamped tilt and under a damped (backtracking)
tilt; flags any tilt left unsolved by the undamped solver."""
import sys, numpy as np, pop
from pop import ex, lg
from lawS import static_eff, static_sd, ipsi_sd, blocks
import r2_q2c_lib as d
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
    if t in("q1","q2","q3") and L.hasZ:
        for a in (0,1):
            f={"q1":-1.5*(2*a-1),"q2":2.0*(2*a-1),"q3":-3*(2*a-1)*W1w}[t]
            nu["Q"][:,a]=ex(lg(nu0["Q"][:,a])+f)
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
    if t=="r1" and L.hasZ:
        for a in (0,1):
            r=ex(lg(nu0["R"][:,a,1])+1.5*(2*M1-1)); nu["R"][:,a,1],nu["R"][:,a,0]=r,1-r
    return nu
U=pop.tilt; worst=[0.0]
def und(off,C,y,w,iters=200,tol=1e-14):
    b=U(off,C,y,w,iters=iters,tol=tol); mu=ex(off+C@b); worst[0]=max(worst[0],float(np.max(np.abs(C.T@(w*(y-mu)))))); return b
def run(c, solver):
    pop.tilt=solver; worst[0]=0.0
    nu={a:b.copy() for a,b in nu0.items()}; pk=None; us="plan"
    for t in c.split("+"):
        if t=="L1u": us="lemma1"
        elif t.startswith("p"): pk=t
        else: nu=version(nu,t)
    setp(pk or "p2")
    if fam=="static": e=static_eff(pop.static_fit(L,nu,blocks,pwrong=pk is not None,ustyle=us))
    else: e=pop.ipsi_effects(pop.ipsi_fit(L,nu,deltas,pwrong=pk is not None,max_iter=300),deltas)
    setp("p2"); return e, worst[0]
pop.tilt=d.damped
if fam=="static": th=pop.static_fit(L,nu0,blocks); e0=static_eff(th); sd=static_sd(L,nu0,th)
else: s=pop.ipsi_fit(L,nu0,deltas); e0=pop.ipsi_effects(s,deltas); sd=ipsi_sd(L,nu0,s,deltas)
for c in sys.argv[3].split(";"):
    eu,su=run(c,und); ed,_=run(c,d.damped)
    fu=" ".join(f"{(eu[k]-e0[k])/sd[k]:+.2f}" for k in e0); fd=" ".join(f"{(ed[k]-e0[k])/sd[k]:+.2f}" for k in e0)
    flag="  <-- undamped tilt unsolved" if su>1e-8 else ""
    print(f"{v} {c:10s} undamped ({fu})  damped ({fd})  undamped worst tilt score {su:.1e}{flag}", flush=True)
