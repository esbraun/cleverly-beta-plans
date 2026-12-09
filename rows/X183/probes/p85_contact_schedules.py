"""Group D: make_contact_schedules (+ odds tilts) -- independent law + truth check."""
import numpy as np
from cleverly.datasets import make_contact_schedules, contact_schedules_truth
def expit(x): return 1/(1+np.exp(-x))
LV=("low","medium","high"); STEP=np.array([0,0.3,0.8])
def probs(w):
    L=np.stack([np.zeros(len(w)),0.5*w[:,0]-0.4*w[:,1],w[:,0]+0.4*w[:,2]],1)
    e=np.exp(L-L.max(1,keepdims=True)); return e/e.sum(1,keepdims=True)
def means(w): return expit((-0.1-0.6*w[:,0]-0.3*w[:,1]-0.3*w[:,2])[:,None]+STEP)

TILTS={"now":{},"more":{"medium":1.5,"high":2.0},"less":{"low":3.0},"onlyhigh":{"high":0.25,"medium":4.0}}
frame,truth=make_contact_schedules(n=1_000_000,seed=851,tilts=TILTS)
print("keys:",sorted(truth))
w=frame[["discharge_risk","age","baseline_support_need"]].to_numpy(); c=frame["cadence"].to_numpy().astype(str); y=frame["transition_score"].to_numpy()
idx=np.select([c=="low",c=="medium"],[0,1],2); n=len(y)
G=probs(w); M=means(w)
for k,L in enumerate(LV):
    d=(idx==k)-G[:,k]; print(f"LAW P({L}): z={d.mean()/(d.std()/np.sqrt(n)):.2f}; *risk z={(d*w[:,0]).mean()/((d*w[:,0]).std()/np.sqrt(n)):.2f}")
m=M[np.arange(n),idx]; d=y-m
print(f"LAW E[Y|A,W]: z={d.mean()/(d.std()/np.sqrt(n)):.2f}; by high z={d[idx==2].mean()/(d[idx==2].std()/np.sqrt((idx==2).sum())):.2f}")
v=d**2-m*(1-m)/9.0; print(f"LAW Var(Y|A,W)=m(1-m)/9: z={v.mean()/(v.std()/np.sqrt(n)):.2f}")
print("LAW Y in (0,1):", bool(((y>0)&(y<1)).all()))
def mc(seed,N=8_000_000,chunk=1_000_000):
    rng=np.random.default_rng(seed); acc={}
    for _ in range(N//chunk):
        w=rng.standard_normal((chunk,3)); G=probs(w); M=means(w)
        for k,L in enumerate(LV): acc.setdefault(f"ey[{L}]",[]).append(M[:,k])
        tm={}
        for name,f in TILTS.items():
            dlt=np.array([f.get(L,1.0) for L in LV]); T=G*dlt; T/=T.sum(1,keepdims=True)
            tm[name]=(T*M).sum(1); acc.setdefault(f"ey_ipsi[{name}]",[]).append(tm[name])
        for name in TILTS:
            if name!="now": acc.setdefault(f"ate_ipsi[{name} vs now]",[]).append(tm[name]-tm["now"])
    return {k:np.concatenate(v) for k,v in acc.items()},N
for seed in (8511,8512):
    V,N=mc(seed); print("TRUTH seed",seed, "keys match:", set(V)==set(truth))
    for k in sorted(truth):
        e=V[k].mean(); se=V[k].std()/np.sqrt(N); print(f"  {k}: lib={truth[k]:.6f} mc={e:.6f} se={se:.2e} gap/se={(truth[k]-e)/se:.2f}")
# IPW on generator data with known propensities
for k,L in enumerate(LV):
    arr=(idx==k)*y/G[:,k]; print(f"IPW ey[{L}]: {arr.mean():.5f} lib={truth[f'ey[{L}]']:.5f} gap/se={(truth[f'ey[{L}]']-arr.mean())/(arr.std()/np.sqrt(n)):.2f}")
for name,f in TILTS.items():
    dlt=np.array([f.get(L,1.0) for L in LV]); T=G*dlt; T/=T.sum(1,keepdims=True)
    arr=T[np.arange(n),idx]/G[np.arange(n),idx]*y
    print(f"IPW ey_ipsi[{name}]: {arr.mean():.5f} lib={truth[f'ey_ipsi[{name}]']:.5f} gap/se={(truth[f'ey_ipsi[{name}]']-arr.mean())/(arr.std()/np.sqrt(n)):.2f}")
print("obs mean Y", y.mean(), "lib ey_ipsi[now]", truth["ey_ipsi[now]"])
# reference option, identities, doc example
t2=contact_schedules_truth(TILTS,reference="more")
print("REF keys:", sorted(k for k in t2 if k.startswith("ate")))
print("ID ref:", all(abs(t2[f"ate_ipsi[{nm} vs more]"]-(t2[f"ey_ipsi[{nm}]"]-t2["ey_ipsi[more]"]))<1e-15 for nm in TILTS if nm!="more"))
print("ID empty tilt == current practice obs mean  (lib):", truth["ey_ipsi[now]"])
print("DOC example:", round(contact_schedules_truth({"now": {}, "more": {"medium": 1.5, "high": 2.0}})["ate_ipsi[more vs now]"],4))
print("No tilts keys:", sorted(make_contact_schedules(n=50,seed=1)[1]))
print("REPRO", make_contact_schedules(n=300,seed=5)[0].equals(make_contact_schedules(n=300,seed=5)[0]))
