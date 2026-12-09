"""Group D: make_discharge_practices -- independent law + truth check."""
import itertools, numpy as np
from scipy.stats import norm
from cleverly.datasets import make_discharge_practices, PRACTICES
def expit(x): return 1/(1+np.exp(-x))
def ch_nav(r,ag,u): return expit(-0.3+0.7*r-0.3*ag+0.2*u)
def ch_fu(r,ag,nav): return expit(-0.8+1.5*nav+0.3*r-0.2*ag)
def ch_rev(r,ag,u): return expit(-0.2+0.5*u+0.3*ag)
def ch_tb(r,ag): return expit(0.1-0.2*r+0.3*ag)
def ch_hh(r,ag): return expit(-1.0+1.0*r+0.4*ag)
def Q(nav,fu,rev,r,ag,u): return expit(0.8+0.1*nav+0.6*fu+0.3*rev-0.8*r-0.3*ag-0.3*u)

def mc(seed,N=8_000_000,chunk=1_000_000):
    rng=np.random.default_rng(seed); cols={}
    for _ in range(N//chunk):
        r,ag,u=rng.standard_normal((3,chunk))
        nav=(rng.random(chunk)<ch_nav(r,ag,u))*1.0
        fu=(rng.random(chunk)<ch_fu(r,ag,nav))*1.0
        rev=(rng.random(chunk)<ch_rev(r,ag,u))*1.0
        tb=(rng.random(chunk)<ch_tb(r,ag))*1.0; hh=(rng.random(chunk)<ch_hh(r,ag))*1.0
        fu1=(rng.random(chunk)<ch_fu(r,ag,1.0))*1.0
        # Rao-Blackwellised versions where possible
        pf1,pf0=ch_fu(r,ag,1.0),ch_fu(r,ag,0.0); pr=ch_rev(r,ag,u); pn=ch_nav(r,ag,u)
        def EQ_fu(nv,pf): return pf*(pr*Q(nv,1,1,r,ag,u)+(1-pr)*Q(nv,1,0,r,ag,u))+(1-pf)*(pr*Q(nv,0,1,r,ag,u)+(1-pr)*Q(nv,0,0,r,ag,u))
        d={}
        d["rate"]=pn*EQ_fu(1,pf1)+(1-pn)*EQ_fu(0,pf0)
        d["share_nav"]=pn; d["share_fu"]=pn*pf1+(1-pn)*pf0; d["share_rev"]=pr
        d["share_tb"]=ch_tb(r,ag); d["share_hh"]=ch_hh(r,ag)
        # adjusted: draw A_{-c} from observed joint, contrast Q
        d["adj_nav"]=Q(1,fu,rev,r,ag,u)-Q(0,fu,rev,r,ag,u)
        d["adj_fu"]=Q(nav,1,rev,r,ag,u)-Q(nav,0,rev,r,ag,u)
        d["adj_rev"]=Q(nav,fu,1,r,ag,u)-Q(nav,fu,0,r,ag,u)
        d["adj_tb"]=np.zeros(chunk); d["adj_hh"]=np.zeros(chunk)
        # total: everyone vs no one; downstream follows
        d["tot_nav"]=EQ_fu(1,pf1)-EQ_fu(0,pf0)
        d["tot_fu"]=Q(nav,1,rev,r,ag,u)-Q(nav,0,rev,r,ag,u)
        d["tot_rev"]=Q(nav,fu,1,r,ag,u)-Q(nav,fu,0,r,ag,u)
        for k,v in d.items(): cols.setdefault(k,[]).append(v)
    return {k:np.concatenate(v) for k,v in cols.items()},N
key={"transition_navigation":"nav","followup_booked":"fu","medication_review":"rev","teach_back":"tb","home_health_referral":"hh"}

frame,truth=make_discharge_practices(n=1_000_000,seed=821)
print("keys:",sorted(truth))
r=frame["discharge_risk"].to_numpy();ag=frame["age"].to_numpy();u=frame["prior_utilization"].to_numpy()
P={k:frame[k].to_numpy() for k in PRACTICES}; y=frame["stayed_home"].to_numpy()
def zres(o,p,l): d=o-p; print(f"LAW {l}: z={d.mean()/(d.std()/np.sqrt(len(d))):.2f}")
nav,fu,rev,tb,hh=(P[k] for k in PRACTICES)
zres(nav,ch_nav(r,ag,u),"nav"); zres(nav*u,ch_nav(r,ag,u)*u,"nav*use")
zres(fu,ch_fu(r,ag,nav),"followup"); zres(fu*nav,ch_fu(r,ag,nav)*nav,"followup*nav")
zres(rev,ch_rev(r,ag,u),"review"); zres(rev*u,ch_rev(r,ag,u)*u,"review*use")
zres(tb,ch_tb(r,ag),"teach_back"); zres(hh,ch_hh(r,ag),"home_health"); zres(hh*r,ch_hh(r,ag)*r,"hh*risk")
q=Q(nav,fu,rev,r,ag,u); zres(y,q,"Y"); zres(y*fu,q*fu,"Y*fu"); zres(y*tb,q*tb,"Y*tb (tb not in Y)"); zres(y*hh,q*hh,"Y*hh")
for seed in (8211,8212):
    V,N=mc(seed); print("TRUTH seed",seed)
    def chk(k,arr):
        e=arr.mean(); se=arr.std()/np.sqrt(N)
        g=(truth[k]-e)/se if se>0 else (0.0 if truth[k]==e else np.inf)
        print(f"  {k}: lib={truth[k]:.6f} mc={e:.6f} se={se:.2e} gap/se={g:.2f}")
    chk("stayed_home_rate",V["rate"])
    for c in PRACTICES:
        s=key[c]; chk(f"share[{c}]",V[f"share_{s}"]); chk(f"adjusted[{c}]",V[f"adj_{s}"])
        chk(f"total[{c}]",V.get(f"tot_{s}",np.zeros(N)) if s in ("nav","fu","rev") else np.zeros(N))
# observed shares on generator data
for c in PRACTICES: print(f"OBS share {c}: {P[c].mean():.5f} lib={truth[f'share[{c}]']:.5f}")
print(f"OBS rate {y.mean():.5f} lib={truth['stayed_home_rate']:.5f}")
# IPW on generator data, total[nav] (adjusting W only) with known g
g=ch_nav(r,ag,u); arr=nav*y/g-(1-nav)*y/(1-g); print(f"IPW total[nav]: {arr.mean():.5f} se={arr.std()/1e3:.5f} lib={truth['total[transition_navigation]']:.5f}")
pf=ch_fu(r,ag,nav); arr=fu*y/pf-(1-fu)*y/(1-pf); print(f"IPW total[followup] (adj W,nav): {arr.mean():.5f} se={arr.std()/1e3:.5f} lib={truth['total[followup_booked]']:.5f}")
# doc claim: chance ranges over the 0.1%-99.9% cube
qq=norm.ppf([0.001,0.999]); corners=np.array(list(itertools.product(qq,qq,qq)))
R,A_,U=corners.T
for nm,vals in (("nav",ch_nav(R,A_,U)),("fu",np.r_[ch_fu(R,A_,0.0),ch_fu(R,A_,1.0)]),("rev",ch_rev(R,A_,U)),("tb",ch_tb(R,A_)),("hh",ch_hh(R,A_))):
    print(f"DOC range {nm}: {vals.min():.4f} to {vals.max():.4f}")
print("REPRO", make_discharge_practices(n=300,seed=5)[0].equals(make_discharge_practices(n=300,seed=5)[0]))
