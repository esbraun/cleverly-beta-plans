"""Group D: make_navigation_doses + DOSE_PLANS -- independent law + truth check."""
import numpy as np
from cleverly.datasets import make_navigation_doses, DOSE_PLANS
def expit(x): return 1/(1+np.exp(-x))
def ps(w,H,M):
    h=H-4; m=(M-40)/10
    return expit(-0.2-0.6*w[:,0]+0.3*w[:,1]-0.3*w[:,2]+0.3*h+0.25*m+0.35*h*m-0.1*h**2)
def shift(x,step):
    if step is None: return x
    d,cap=step; return np.where(x+d<=cap,x+d,x)
print("DOSE_PLANS", DOSE_PLANS)
frame,truth=make_navigation_doses(n=1_000_000,seed=861)
print("keys:",sorted(truth))
w=frame[["discharge_risk","age","medication_burden"]].to_numpy();H=frame["navigator_hours"].to_numpy();M=frame["pharmacist_minutes"].to_numpy();y=frame["transition_success"].to_numpy()
n=len(y)
eh=H-(4+0.5*w[:,0]-0.3*w[:,1]); em=(M-(40+4*w[:,0]+3*w[:,2]))/10
print(f"LAW H resid mean z={eh.mean()*np.sqrt(n):.2f} sd={eh.std():.4f}; M resid mean z={em.mean()*np.sqrt(n):.2f} sd={em.std():.4f}; corr={np.corrcoef(eh,em)[0,1]:.4f}; corr(eh,W)={[round(np.corrcoef(eh,w[:,j])[0,1],4) for j in range(3)]}")
p=ps(w,H,M); d=y-p
for lab,f in (("1",1),("h",H-4),("m",(M-40)/10),("hm",(H-4)*(M-40)/10),("h^2",(H-4)**2)):
    x=d*f; print(f"LAW Y resid*{lab}: z={x.mean()/(x.std()/np.sqrt(n)):.2f}")
print("share H+0.5>7:",np.mean(H+0.5>7),"share M+5>70:",np.mean(M+5>70))
def mc(seed,N=8_000_000,chunk=1_000_000):
    rng=np.random.default_rng(seed); acc={}
    for _ in range(N//chunk):
        w=rng.standard_normal((chunk,3)); H=4+0.5*w[:,0]-0.3*w[:,1]+rng.standard_normal(chunk); M=40+4*w[:,0]+3*w[:,2]+10*rng.standard_normal(chunk)
        vals={nm:ps(w,shift(H,pl.get("navigator_hours")),shift(M,pl.get("pharmacist_minutes"))) for nm,pl in DOSE_PLANS.items()}
        for nm,v in vals.items():
            acc.setdefault(f"ey_policy[{nm}]",[]).append(v)
            if nm!="current practice": acc.setdefault(f"ate_policy[{nm} vs current practice]",[]).append(v-vals["current practice"])
    return {k:np.concatenate(v) for k,v in acc.items()},N
for seed in (8611,8612):
    V,N=mc(seed); print("TRUTH seed",seed,"keys match:",set(V)==set(truth))
    for k in sorted(truth):
        e=V[k].mean(); se=V[k].std()/np.sqrt(N); print(f"  {k}: lib={truth[k]:.6f} mc={e:.6f} se={se:.2e} gap/se={(truth[k]-e)/se:.2f}")
# second route on generator data: plug-in with the TRUE outcome model at shifted observed doses (no MC over W/doses beyond the frame)
for nm,pl in DOSE_PLANS.items():
    v=ps(w,shift(H,pl.get("navigator_hours")),shift(M,pl.get("pharmacist_minutes")))
    print(f"PLUGIN-on-frame ey_policy[{nm}]: {v.mean():.5f} lib={truth[f'ey_policy[{nm}]']:.5f} gap/se={(truth[f'ey_policy[{nm}]']-v.mean())/(v.std()/np.sqrt(n)):.2f}")
print("obs mean Y",y.mean(),"z vs lib current",(y.mean()-truth["ey_policy[current practice]"])/np.sqrt(y.var()/n))
T=truth; print("ID ate:", all(abs(T[f"ate_policy[{nm} vs current practice]"]-(T[f"ey_policy[{nm}]"]-T["ey_policy[current practice]"]))<1e-15 for nm in DOSE_PLANS if nm!="current practice"))
print("DOC example both:", round(T["ate_policy[both vs current practice]"],4))
print("REPRO", make_navigation_doses(n=300,seed=5)[0].equals(make_navigation_doses(n=300,seed=5)[0]))
