"""Group D: make_randomized_pilot -- independent law + truth check (no library truth helpers)."""
import sys, numpy as np
from cleverly.datasets import make_randomized_pilot

def expit(x): return 1/(1+np.exp(-x))
def p_succ(a,s,p):
    h=(s>0).astype(float)
    return expit(-0.2 + a*(0.4+0.6*h) - 1.2*h - 0.3*s + 0.5*s**2 - 0.5*p)

def mc_truth(seed, N=8_000_000, chunk=1_000_000):
    rng=np.random.default_rng(seed)
    acc={k:[] for k in ("q1","q0","eff","g_eff","g","c_eff","c")}
    for _ in range(N//chunk):
        s=rng.standard_normal(chunk); p=rng.standard_normal(chunk)
        g=np.where(s>0,0.8,0.2)
        q1=p_succ(1,s,p); q0=p_succ(0,s,p); e=q1-q0
        acc["q1"].append(q1); acc["q0"].append(q0); acc["eff"].append(e)
        acc["g_eff"].append(g*e); acc["g"].append(g); acc["c_eff"].append((1-g)*e); acc["c"].append(1-g)
    v={k:np.concatenate(x) for k,x in acc.items()}
    out={}
    for k,src in (("ey1","q1"),("ey0","q0"),("ate","eff")):
        out[k]=(v[src].mean(), v[src].std()/np.sqrt(N))
    for k,num,den in (("att","g_eff","g"),("atc","c_eff","c")):
        r=v[num].mean()/v[den].mean()
        infl=(v[num]-r*v[den])/v[den].mean()
        out[k]=(r, infl.std()/np.sqrt(N))
    return out

frame, truth = make_randomized_pilot(n=1_000_000, seed=801)
print("truth keys:", sorted(truth))
# ---- law check
y=frame["transition_success"].to_numpy(); a=frame["transition_navigation"].to_numpy()
h=frame["high_risk"].to_numpy(); s=frame["discharge_risk"].to_numpy(); p=frame["prior_utilization"].to_numpy()
n=len(y)
print("LAW: high_risk == 1{S>0}:", bool(np.all(h==(s>0))))
print("LAW: chance cols:", bool(np.allclose(frame["chance_offer"], np.where(h==1,0.8,0.2))), bool(np.allclose(frame["chance_no_offer"]+frame["chance_offer"],1)))
for hv in (0,1):
    m=h==hv; r=a[m].mean(); se=np.sqrt(r*(1-r)/m.sum())
    print(f"LAW: P(A=1|H={hv}) obs={r:.5f} exp={0.2+0.6*hv} z={(r-(0.2+0.6*hv))/se:.2f}")
# Y given (A,S,P): residual check by cells
pr=p_succ(a,s,p)
for av in (0,1):
    for hv in (0,1):
        m=(a==av)&(h==hv)
        d=y[m]-pr[m]; print(f"LAW: E[Y-p|A={av},H={hv}] z={d.mean()/(d.std()/np.sqrt(m.sum())):.2f}")
d=y-pr; print(f"LAW: overall resid z={d.mean()/(d.std()/np.sqrt(n)):.2f}; S^2 weighted z={(d*s**2).mean()/((d*s**2).std()/np.sqrt(n)):.2f}")
for c in ("discharge_risk","prior_utilization","medication_burden","age"):
    x=frame[c].to_numpy(); print(f"LAW: {c} mean z={x.mean()*np.sqrt(n):.2f} sd={x.std():.4f}")
# ---- truth check
for seed in (8011, 8012):
    mc=mc_truth(seed)
    print(f"TRUTH seed={seed}")
    for k,(est,se) in mc.items():
        print(f"  {k}: lib={truth[k]:.6f} mc={est:.6f} se={se:.2e} gap/se={(truth[k]-est)/se:.2f}")
# ---- IPW (design chances known)
ipw1=np.mean(a*y/frame["chance_offer"]); ipw0=np.mean((1-a)*y/frame["chance_no_offer"])
i1=a*y/frame["chance_offer"].to_numpy(); i0=(1-a)*y/frame["chance_no_offer"].to_numpy()
for k,v,arr in (("ey1",ipw1,i1),("ey0",ipw0,i0),("ate",ipw1-ipw0,i1-i0)):
    se=arr.std()/np.sqrt(n); print(f"IPW {k}: {v:.5f} lib={truth[k]:.5f} gap/se={(truth[k]-v)/se:.2f}")
# att via IPW: E[A(Y - Y0hat)]/E[A] where Y0 mean among treated = E[(1-A) g/(1-g) Y]/E[A]
g=frame["chance_offer"].to_numpy()
att=(np.sum(a*y)-np.sum((1-a)*g/(1-g)*y))/np.sum(a)
atc=(np.sum(a*(1-g)/g*y)-np.sum((1-a)*y))/np.sum(1-a)
print(f"IPW att={att:.5f} lib={truth['att']:.5f}; atc={atc:.5f} lib={truth['atc']:.5f} (se ~1e-3)")
# ---- identities, reproducibility
print("ID ate=ey1-ey0:", abs(truth["ate"]-(truth["ey1"]-truth["ey0"]))<1e-15)
f2,t2=make_randomized_pilot(n=1000,seed=801); f3,t3=make_randomized_pilot(n=1000,seed=801)
print("REPRO same seed:", f2.equals(f3), "truth n-independent:", t2==truth)
