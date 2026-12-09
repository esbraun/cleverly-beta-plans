"""Group D: make_population_impact -- independent law + truth check."""
import numpy as np
from cleverly.datasets import make_population_impact
def expit(x): return 1/(1+np.exp(-x))
def g_(r,ag,u): return expit(-0.3+0.7*r-0.3*ag+0.2*u)
def pz(r,ag,a): return expit(-0.5+1.2*a-0.4*r+0.3*ag)
def py(r,ag,u,a,z): return expit(-0.4+0.5*a+0.8*z+0.4*a*r-0.6*r-0.2*ag-0.2*u)
def pd(r,ag,a): return expit(1.0+0.4*a-0.6*r+0.2*ag)
def m(r,ag,u,a):
    v=pz(r,ag,a); return v*py(r,ag,u,a,1)+(1-v)*py(r,ag,u,a,0)

def mc(seed,N=8_000_000,chunk=1_000_000):
    rng=np.random.default_rng(seed); cols={}
    for _ in range(N//chunk):
        r,ag,u=rng.standard_normal((3,chunk))
        g=g_(r,ag,u); m1=m(r,ag,u,1); m0=m(r,ag,u,0)
        d=dict(m1=m1,m0=m0,obs=g*m1+(1-g)*m0,g=g,geff=g*(m1-m0),ceff=(1-g)*(m1-m0),c=1-g,
               resp=g*pd(r,ag,1)+(1-g)*pd(r,ag,0))
        for z in (0,1):
            d[f"h1z{z}"]=py(r,ag,u,1,z); d[f"h0z{z}"]=py(r,ag,u,0,z)
        for k,v in d.items(): cols.setdefault(k,[]).append(v)
    return {k:np.concatenate(v) for k,v in cols.items()}, N

def delta_se(f, arrays, N, eps=1e-6):
    """SE of f(means) by delta method using numerical gradient."""
    means=np.array([a.mean() for a in arrays]); X=np.stack(arrays)
    grad=np.array([(f(means+eps*np.eye(len(means))[i])-f(means-eps*np.eye(len(means))[i]))/(2*eps) for i in range(len(means))])
    infl=grad@ (X-means[:,None]); return f(means), infl.std()/np.sqrt(N)

frame,truth=make_population_impact(n=1_000_000,seed=811)
print("keys:",sorted(truth))
r=frame["discharge_risk"].to_numpy();ag=frame["age"].to_numpy();u=frame["prior_utilization"].to_numpy()
a=frame["transition_navigation"].to_numpy();z=frame["pcp_visit_7d"].to_numpy();dl=frame["responded"].to_numpy();y=frame["top_box"].to_numpy()
n=len(a)
def zres(obs,p,label):
    d=obs-p; print(f"LAW {label}: z={d.mean()/(d.std()/np.sqrt(len(d))):.2f}")
zres(a,g_(r,ag,u),"A|W"); zres(a*r,g_(r,ag,u)*r,"A*risk")
zres(z,pz(r,ag,a),"Z|A,W"); zres(z*a,pz(r,ag,a)*a,"Z*A")
zres(dl,pd(r,ag,a),"Delta|A,W"); zres(dl*r,pd(r,ag,a)*r,"Delta*risk")
o=dl==1; yo=y[o]
zres(yo,py(r,ag,u,a,z)[o],"Y|A,Z,W among responders"); zres(yo*a[o]*r[o],(py(r,ag,u,a,z)*a*r)[o],"Y*A*risk")
print("LAW missing pattern:", bool(np.array_equal(np.isnan(y), dl==0)))
V,N=mc(8111)
for seed in (8111,8112):
    if seed==8112: V,N=mc(8112)
    est={}
    def chk(k,f,arrs):
        e,se=delta_se(f,arrs,N); est[k]=e
        print(f"  {k}: lib={truth[k]:.6f} mc={e:.6f} se={se:.2e} gap/se={(truth[k]-e)/se:.2f}")
    print("TRUTH seed",seed)
    chk("ey_obs",lambda x:x[0],[V["obs"]]); chk("ey1",lambda x:x[0],[V["m1"]]); chk("ey0",lambda x:x[0],[V["m0"]])
    chk("ate",lambda x:x[0]-x[1],[V["m1"],V["m0"]])
    chk("att",lambda x:x[0]/x[1],[V["geff"],V["g"]]); chk("atc",lambda x:x[0]/x[1],[V["ceff"],V["c"]])
    chk("rr",lambda x:x[0]/x[1],[V["m1"],V["m0"]])
    chk("or",lambda x:(x[0]/(1-x[0]))/(x[1]/(1-x[1])),[V["m1"],V["m0"]])
    chk("offered_share",lambda x:x[0],[V["g"]]); chk("response_rate",lambda x:x[0],[V["resp"]])
    for ref,key in ((0,"m0"),(1,"m1")):
        chk(f"par[reference={ref}]",lambda x:x[0]-x[1],[V["obs"],V[key]])
        chk(f"paf[reference={ref}]",lambda x:1-x[1]/x[0],[V["obs"],V[key]])
    for zz in (0,1):
        chk(f"cde_ey1[visit={zz}]",lambda x:x[0],[V[f"h1z{zz}"]]); chk(f"cde_ey0[visit={zz}]",lambda x:x[0],[V[f"h0z{zz}"]])
        chk(f"cde_ate[visit={zz}]",lambda x:x[0]-x[1],[V[f"h1z{zz}"],V[f"h0z{zz}"]])
        chk(f"cde_rr[visit={zz}]",lambda x:x[0]/x[1],[V[f"h1z{zz}"],V[f"h0z{zz}"]])
# IPW second route on generator data (known g, pi, P(Z|A,W))
g=g_(r,ag,u); pi=pd(r,ag,a); yy=np.nan_to_num(y)
def ipw(arr,k):
    print(f"IPW {k}: {arr.mean():.5f} lib={truth[k]:.5f} gap/se={(truth[k]-arr.mean())/(arr.std()/np.sqrt(n)):.2f}")
ipw(a*dl*yy/(g*pi),"ey1"); ipw((1-a)*dl*yy/((1-g)*pi),"ey0"); ipw(dl*yy/pi,"ey_obs")
for zz in (0,1):
    pzz=np.where(z==1,pz(r,ag,a),1-pz(r,ag,a))
    ipw(a*(z==zz)*dl*yy/(g*pzz*pi),f"cde_ey1[visit={zz}]"); ipw((1-a)*(z==zz)*dl*yy/((1-g)*pzz*pi),f"cde_ey0[visit={zz}]")
print("obs share A:", a.mean(), "lib offered_share", truth["offered_share"], "obs resp", dl.mean(), "lib", truth["response_rate"])
# identities
T=truth
print("ID", abs(T["ate"]-(T["ey1"]-T["ey0"]))<1e-15, abs(T["rr"]-T["ey1"]/T["ey0"])<1e-14,
      abs(T["par[reference=0]"]-(T["ey_obs"]-T["ey0"]))<1e-15, abs(T["paf[reference=1]"]-(1-T["ey1"]/T["ey_obs"]))<1e-14,
      all(abs(T[f"cde_ate[visit={q}]"]-(T[f"cde_ey1[visit={q}]"]-T[f"cde_ey0[visit={q}]"]))<1e-15 for q in (0,1)))
f2,t2=make_population_impact(n=500,seed=811); f3,t3=make_population_impact(n=500,seed=811)
print("REPRO", f2.equals(f3), t2==truth)
