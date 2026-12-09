"""Group D: navigation_data (= make_nonlinear_bounded renamed) -- independent law + truth check."""
import numpy as np
from cleverly.datasets import navigation_data, make_nonlinear_bounded
def expit(x): return 1/(1+np.exp(-x))
def g_(w): return 0.05+0.90*expit(0.6*w[:,0]-0.4*w[:,1]**2+0.5*w[:,1]*w[:,2]+0.3*(w[:,3]>0))
def q(w,a):
    b=-0.5+0.8*np.sin(1.5*w[:,0])+0.5*np.tanh(w[:,1]**2-1)-0.4*np.tanh(w[:,2]*w[:,3])+0.3*np.tanh(np.abs(w[:,3]))
    return expit(b+(0.9+0.4*np.tanh(w[:,0])-0.3*(w[:,1]>0))*a)
COLS=["discharge_risk","prior_utilization","medication_burden","age"]
frame,truth=navigation_data(n=1_000_000,seed=881)
raw,traw=make_nonlinear_bounded(1_000_000,seed=881)
print("keys:",sorted(truth))
print("RENAME columns:",list(frame.columns),"values equal:",bool(np.array_equal(frame.to_numpy(),raw.to_numpy())),"truth equal:",truth==traw)
w=frame[COLS].to_numpy();a=frame["transition_navigation"].to_numpy();y=frame["transition_score"].to_numpy();n=len(y)
G=g_(w); d=a-G; print(f"LAW A: z={d.mean()/(d.std()/np.sqrt(n)):.2f}; *W2^2 z={(d*w[:,1]**2).mean()/((d*w[:,1]**2).std()/np.sqrt(n)):.2f}; g range {G.min():.4f}-{G.max():.4f}")
m=np.where(a==1,q(w,1),q(w,0)); r=y-m
print(f"LAW Y mean: z={r.mean()/(r.std()/np.sqrt(n)):.2f}; *A z={(r*a).mean()/((r*a).std()/np.sqrt(n)):.2f}; *sin z={(r*np.sin(1.5*w[:,0])).mean()/((r*np.sin(1.5*w[:,0])).std()/np.sqrt(n)):.2f}")
v=r**2-m*(1-m)/13; print(f"LAW Var=m(1-m)/(1+12): z={v.mean()/(v.std()/np.sqrt(n)):.2f}; Y in (0,1): {bool(((y>0)&(y<1)).all())}; m range {m.min():.4f}-{m.max():.4f}")
def mc(seed,N=16_000_000,chunk=1_000_000):
    rng=np.random.default_rng(seed); acc={k:[] for k in ("q1","q0","e","ge","g","ce","c")}
    for _ in range(N//chunk):
        w=rng.standard_normal((chunk,4)); g=g_(w); q1=q(w,1); q0=q(w,0); e=q1-q0
        for k,v in (("q1",q1),("q0",q0),("e",e),("ge",g*e),("g",g),("ce",(1-g)*e),("c",1-g)): acc[k].append(v)
    V={k:np.concatenate(v) for k,v in acc.items()}; out={}
    for k,s in (("ey1","q1"),("ey0","q0"),("ate","e")): out[k]=(V[s].mean(),V[s].std()/np.sqrt(N))
    for k,nu,de in (("att","ge","g"),("atc","ce","c")):
        R=V[nu].mean()/V[de].mean(); out[k]=(R,((V[nu]-R*V[de])/V[de].mean()).std()/np.sqrt(N))
    return out
for seed in (8811,8812):
    o=mc(seed); print("TRUTH seed",seed)
    for k,(e,se) in o.items(): print(f"  {k}: lib={truth[k]:.6f} mc={e:.6f} se={se:.2e} gap={truth[k]-e:.2e} gap/se={(truth[k]-e)/se:.2f}")
i1=a*y/G; i0=(1-a)*y/(1-G)
for k,arr in (("ey1",i1),("ey0",i0),("ate",i1-i0)): print(f"IPW {k}: {arr.mean():.5f} lib={truth[k]:.5f} gap/se={(truth[k]-arr.mean())/(arr.std()/np.sqrt(n)):.2f}")
# sample_* keys on the returned frame
q1=q(w,1);q0=q(w,0);e=q1-q0
S={"ey1":q1.mean(),"ey0":q0.mean(),"ate":e.mean(),"att":(G*e).sum()/G.sum(),"atc":((1-G)*e).sum()/(1-G).sum()}
print("SAMPLE:",{k:f"{truth['sample_'+k]-v:.1e}" for k,v in S.items()})
print("ID ate:",abs(truth["ate"]-(truth["ey1"]-truth["ey0"]))<1e-12, abs(truth["sample_ate"]-(truth["sample_ey1"]-truth["sample_ey0"]))<1e-12)
f1,t1=navigation_data(n=500,seed=21); print("DOC ate seed21:",round(t1["ate"],3),"shape",f1.shape, "REPRO", f1.equals(navigation_data(n=500,seed=21)[0]))
