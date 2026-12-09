"""Group D: make_home_support -- independent law + truth check."""
import numpy as np
from cleverly.datasets import make_home_support
def expit(x): return 1/(1+np.exp(-x))
LV=("family","alone","paid carer"); TAU={"family":0.02,"alone":0.14,"paid carer":0.06}
def g_(al,ca,age,r): return expit(-1.2+2.5*r+0.6*al-0.4*ca+0.03*(age-70))
def pz(a,r): return 0.35+0.30*a-0.15*r
def tau(tg,age): return tg+0.003*(age-70)
def home(a,z,al,tg,age,r): return 0.50-0.08*al-0.30*r-0.002*(age-70)+0.10*z+a*(tau(tg,age)+0.04*z)
def EY(a,al,tg,age,r):
    p=pz(a,r); return p*home(a,1,al,tg,age,r)+(1-p)*home(a,0,al,tg,age,r)

frame,truth=make_home_support(n=1_000_000,seed=841)
print("nkeys",len(truth))
age=frame["age"].to_numpy();r=frame["discharge_risk"].to_numpy();lv=frame["home_support"].to_numpy().astype(str)
a=frame["navigation"].to_numpy().astype(float);z=frame["pcp_visit_7d"].to_numpy().astype(float);y=frame["home_30"].to_numpy().astype(float)
al=(lv=="alone")*1.0;ca=(lv=="paid carer")*1.0;tg=np.select([lv=="family",lv=="alone"],[0.02,0.14],0.06)
n=len(y)
def zres(o,p,l): d=o-p; print(f"LAW {l}: z={d.mean()/(d.std()/np.sqrt(len(d))):.2f}")
for L,s in zip(LV,(0.5,0.3,0.2)):
    sh=(lv==L).mean(); print(f"LAW share {L}: {sh:.5f} exp {s} z={(sh-s)/np.sqrt(s*(1-s)/n):.2f}")
print("LAW age range",age.min(),age.max(),"mean z",(age.mean()-70)/(40/np.sqrt(12)/np.sqrt(n)),"risk mean z",(r.mean()-.5)/(np.sqrt(1/12)/np.sqrt(n)))
G=g_(al,ca,age,r); zres(a,G,"A"); zres(a*al,G*al,"A*alone"); zres(a*age,G*age,"A*age")
zres(z,pz(a,r),"Z"); zres(z*a,pz(a,r)*a,"Z*A")
H=home(a,z,al,tg,age,r); zres(y,H,"Y"); zres(y*a*al,H*a*al,"Y*A*alone"); zres(y*a*z,H*a*z,"Y*A*Z"); zres(y*a*age,H*a*age,"Y*A*age")
print("DOC ranges: g",G.min(),G.max()," pz",pz(a,r).min(),pz(a,r).max()," home",H.min(),H.max())

def mc(seed,N=6_000_000):
    rng=np.random.default_rng(seed)
    age=rng.uniform(50,90,N); r=rng.uniform(0,1,N); idx=rng.choice(3,size=N,p=(0.5,0.3,0.2))
    out={}
    tgs=np.array([0.02,0.14,0.06])[idx]; al=(idx==1)*1.0; ca=(idx==2)*1.0
    tot=EY(1,al,tgs,age,r)-EY(0,al,tgs,age,r); y0=EY(0,al,tgs,age,r); y1=EY(1,al,tgs,age,r)
    d0=home(1,0,al,tgs,age,r)-home(0,0,al,tgs,age,r); d1=home(1,1,al,tgs,age,r)-home(0,1,al,tgs,age,r)
    for k,L in enumerate(LV):
        m=idx==k; nm=m.sum()
        out[f"group_effect[{L}]"]=(tot[m].mean(),tot[m].std()/np.sqrt(nm))
        out[f"untreated_rate[{L}]"]=(y0[m].mean(),y0[m].std()/np.sqrt(nm))
        rr=y1[m].mean()/y0[m].mean(); inf=(y1[m]-rr*y0[m])/y0[m].mean()
        out[f"risk_ratio[{L}]"]=(rr,inf.std()/np.sqrt(nm))
        out[f"direct_effect[visit=0][{L}]"]=(d0[m].mean(),d0[m].std()/np.sqrt(nm))
        out[f"direct_effect[visit=1][{L}]"]=(d1[m].mean(),d1[m].std()/np.sqrt(nm))
    # projections by OLS of per-row conditional effects (CATE given all W) on the basis
    X=np.column_stack([np.ones(N),al,ca]); Xa=np.column_stack([np.ones(N),al,ca,age])
    for pre,target in (("indicators",tot),("direct[visit=0]",d0),("direct[visit=1]",d1)):
        b=np.linalg.lstsq(X,target,rcond=None)[0]
        for nmx,v in zip(("(intercept)","home_support[alone]","home_support[paid carer]"),b):
            out[f"{pre}:cate_projection[{nmx}]"]=(v,np.nan)
    b=np.linalg.lstsq(Xa,tot,rcond=None)[0]
    for nmx,v in zip(("(intercept)","home_support[alone]","home_support[paid carer]","age"),b):
        out[f"additive:cate_projection[{nmx}]"]=(v,np.nan)
    lr=[np.log(y1[idx==k].mean()/y0[idx==k].mean()) for k in range(3)]
    out["log_ratio:log_crr_projection[(intercept)]"]=(lr[0],np.nan)
    out["log_ratio:log_crr_projection[home_support[alone]]"]=(lr[1]-lr[0],np.nan)
    out["log_ratio:log_crr_projection[home_support[paid carer]]"]=(lr[2]-lr[0],np.nan)
    out["age_slope"]=(np.linalg.lstsq(Xa,d0,rcond=None)[0][3],np.nan)
    return out
for seed in (8411,8412):
    o=mc(seed); print("TRUTH seed",seed)
    print("  keys match:", set(o)==set(truth), sorted(set(truth)-set(o)), sorted(set(o)-set(truth)))
    for k in sorted(truth):
        if k not in o: continue
        e,se=o[k]; gap=truth[k]-e
        print(f"  {k}: lib={truth[k]:.6f} mc={e:.6f} gap={gap:.2e} gap/se={'n/a (deterministic-ish OLS)' if np.isnan(se) else f'{gap/se:.2f}'}")
# IPW group effects on generator data
for k,L in enumerate(LV):
    m=lv==L; arr=(a*y/G-(1-a)*y/(1-G))[m]
    print(f"IPW group_effect[{L}]: {arr.mean():.5f} lib={truth[f'group_effect[{L}]']:.5f} gap/se={(truth[f'group_effect[{L}]']-arr.mean())/(arr.std()/np.sqrt(m.sum())):.2f}")
    arr0=((1-a)*y/(1-G))[m]; print(f"IPW untreated_rate[{L}]: {arr0.mean():.5f} lib={truth[f'untreated_rate[{L}]']:.5f} gap/se={(truth[f'untreated_rate[{L}]']-arr0.mean())/(arr0.std()/np.sqrt(m.sum())):.2f}")
T=truth
print("ID rr:", all(abs(T[f"risk_ratio[{L}]"]-(T[f"untreated_rate[{L}]"]+T[f"group_effect[{L}]"])/T[f"untreated_rate[{L}]"])<1e-14 for L in LV))
print("DOC values:", [round(T[f"group_effect[{L}]"],4) for L in LV], [round(T[f"untreated_rate[{L}]"],4) for L in LV], [round(T[f"risk_ratio[{L}]"],3) for L in LV])
print("REPRO", make_home_support(n=300,seed=5)[0].equals(make_home_support(n=300,seed=5)[0]))
