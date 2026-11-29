import numpy as np, math
from scipy.stats import norm
Z99=2.5758; H=0.07; C=0.572
def rp(rho,R,c=C):
    s=math.sqrt(c/R); return float(np.clip(norm.cdf((1+H-rho)/s-Z99)-norm.cdf((1-H-rho)/s+Z99),0,1))
print("per-row", [(r, round(rp(r,4000),3)) for r in (1,0.99,0.98,0.975,0.97,0.96,0.95,0.94,1.06)])
# tau family by quadrature (independent: use scipy integrate)
from scipy.integrate import quad
for tau in (0,0.01,0.015,0.02,0.03):
    m = rp(1,4000) if tau==0 else quad(lambda x: rp(1+x,4000)*norm.pdf(x,0,tau), -8*tau,8*tau,limit=200)[0]
    print("tau",tau, round(m**27,4))
# bar crossing
from scipy.optimize import brentq
d=brentq(lambda d: rp(1-d,4000)-0.90, 0.0, 0.05); print("bar |dev|",round(d,4))
sd_ext=math.sqrt(C/4000); zb=norm.ppf(1-0.005/27); print("ext sd",round(sd_ext,4),"bonf thr",round(zb*sd_ext,4),"per-row99 thr",round(Z99*sd_ext,4))
print("reported red range: ", round(1-rp(1-d,4000),3), round(1-rp(1-zb*sd_ext,4000),3))
# c noise effect on R: rows c_i = max(C, C+N(0,sdc))
rng=np.random.default_rng(1)
def Rof(cs):
    for R in range(400,40001,400):
        if np.prod([2*norm.cdf(H/math.sqrt(c/R)-Z99)-1 for c in cs])>=0.95: return R
for sdc in (0.015,0.03,0.05):
    Rs=[Rof(np.maximum(C, C+rng.normal(0,sdc,27))) for _ in range(300)]
    v,cnt=np.unique(Rs,return_counts=True); print("sd_c",sdc, dict(zip(v.tolist(),(cnt/300).round(3).tolist())))
# ready() pass on the extended pilot (diagnose only: SE-ratio Bonferroni; ignore coverage), vs run family pass
def sim(trues, nsim=20000, corr=0.5):
    trues=np.asarray(trues); k=len(trues)
    laws=np.arange(k)%4
    passes=np.array([rp(t,4000) for t in trues]); runpass=passes.prod()
    ok=0; rep=[]
    for _ in range(nsim):
        e=math.sqrt(corr)*rng.normal(size=4)[laws]+math.sqrt(1-corr)*rng.normal(size=k)
        rh=trues+sd_ext*e
        if np.all(np.abs(rh-1)<=zb*sd_ext):
            ok+=1; rep.append(np.prod([rp(x,4000) for x in rh]))
    return ok/nsim, runpass, (np.median(rep) if rep else float('nan'))
for lab,tr in [("all 1",[1.0]*27),("one 0.97",[1.0]*26+[0.97]),("one 0.96",[1.0]*26+[0.96]),("one 0.95",[1.0]*26+[0.95]),("9 rows 0.97",[0.97]*9+[1.0]*18)]:
    a,b,c=sim(tr,4000); print(lab,"P(ready passes)",round(a,3),"run family pass",round(b,3),"median plug-in family pass when ready passes",round(c,3))
for tau in (0.01,0.015,0.02):
    oks=[];runs=[]
    for _ in range(400):
        tr=1+rng.normal(0,tau,27); a,b,_c=sim(tr,50); oks.append(a); runs.append(b)
    print("tau",tau,"P(ready)",round(np.mean(oks),3),"mean run pass",round(np.mean(runs),3), "P(ready & run red)", round(np.mean(np.array(oks)*(1-np.array(runs))),3))
