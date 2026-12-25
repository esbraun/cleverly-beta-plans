"""HI= sets another ceiling for the resid arm. Hazard LTMLE with the residual limit. rules: now, plan (2.2 floor per horizon, likelihood check), resid (same with the residual limit). Per-horizon walk.
argv: law n seconds seed0. law D (true hazard, constant propensity, c=-8, first visit x5, horizons 1 and 6); tree<c> or in<c> or leaf<c> (tree hazards: 2 folds, in-sample, in-sample with 3 rows a leaf; horizon 6)."""
import sys, time; from haz import *; import haz; from sklearn.tree import DecisionTreeClassifier; import cleverly.longitudinal.hazard as hm, guard2, dataclasses
law,n,lim,s0=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); D=law=="D"; c=-8. if D else float(law[-2:]); T=6
K=["now"]; F=[5e-4]; FL=[]; UP=[.9995]; HI=float(__import__("os").environ.get("HI",".9995"))
hm.HazardInputs.bounds=property(lambda s:(float(np.log(F[0]/(1-F[0]))),float(np.log(UP[0]/(1-UP[0])))))
raw=hm._secant_step; sph=guard2.solve; START=[1.]
def floor(I,init,t):
    h=init.hazards; i=np.arange(len(h)); out=[5e-4]
    for j in range(I.events.shape[2]):
        for l in (0,1):
            m=I.observed==l; R=I.at_risk[m,:t]; e=I.events[m,:t,j][R]; ev=e.sum()
            if ev<=0: continue
            s=np.sqrt((e*e).sum())
            if K[0]=="resid": s=min(s,np.sqrt(((e-h[m][:,:t,l,j][R])**2).sum()))
            out.append(max(s/R.sum()/max(1,np.log(ev)),1e-12))
    return min(out)
def solve(init,I,t,*k,**q):
    F[0]=5e-4 if K[0]=="now" else floor(I,init,t); FL.append(F[0]); init=dataclasses.replace(init,logits=np.clip(init.logits,*I.bounds)); z=sph(init,I,t,*k,**q); STAY.append(hm.walk_loss(z[0],I)); return z
STAY=[]; hm.solve_per_horizon=solve
class HV(H):
    def predict_proba(self,X):
        X=np.asarray(X,float); t=X[:,2] if X.shape[1]>2 else 0; p=hz(X[:,1],X[:,0],self.c); return np.c_[1-p,p]
def dr(s):
    if not D: return draw(n,c,s)
    r=np.random.default_rng(s); w=np.clip(r.normal(size=n),-3,3); a=(r.random(n)<ex(w))*1.; d={"W":w,"A":a}; al=np.ones(n,bool); y=np.zeros(n)
    for t in range(1,T+1):
        e=al&(r.random(n)<(5 if t==1 else 1)*hz(a,w,c)); y=np.where(e,1.,y); al&=~e; d[f"Y{t}"]=y.copy()
    return pd.DataFrame(d)
class HD(H):
    N=[0]
    def fit(self,X,y,sample_weight=None): self.k_=HD.N[0]; HD.N[0]+=1; return super().fit(X,y)
    def predict_proba(self,X): X=np.asarray(X,float); p=(5 if self.k_==0 else 1)*hz(X[:,1],X[:,0],self.c); return np.c_[1-p,p]
hs=[1,6] if D else [6]; w=np.clip(np.random.default_rng(0).normal(size=4*10**6),-3,3)
f1=5 if D else 1; Tr=[1-(1-f1*hz(a,w,c))*(1-hz(a,w,c))**(t-1) for t in hs for a in (1,0)]; Tr=[x.mean() for x in Tr]
Z=[]; t0=time.time(); s=s0
while time.time()-t0<lim:
    d=dr(s); o=[]
    for K[0] in ("now","plan","resid"):
        F[0]=5e-4 if K[0]=="now" else 1e-12; UP[0]=HI if K[0]=="resid" else .9995; hm._secant_step=raw if K[0]=="now" else guard2.step; FL.clear(); HD.N[0]=0
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            z=LTMLE({"t":1,"c":0},reference="c",horizons=hs,survival_model="hazard",targeting="iterative",n_folds=1 if D or law[:2] in("in","le") else 2,random_state=0,outcome_learner=HD(c) if D else DecisionTreeClassifier(random_state=0,min_samples_leaf=3 if law[0]=="l" else 1),treatment_learner=G(D),simultaneous=False).fit(d,outcome=[f"Y{t}" for t in range(1,T+1)],treatment="A",baseline=["W"])
        e=[z.estimates[f"risk_regimen[{k} @ t={t}]"] for t in hs for k in "tc"]
        o.append([x.psi for x in e]+[np.nan if x.std_error is None else x.std_error for x in e]+[np.mean([x.hazard.converged for x in z.fits.values()]),min(FL)])
    Z.append(o); s+=1
Z=np.array(Z,float); J=len(Tr); np.save(f"hr_{law}_{n}_{s0}_{HI}.npy",Z); print(law,n,"draws",len(Z),"events" if D else "", "truth",np.round(Tr,5))
for i,nm in enumerate(("now","plan","resid")): print(f"  {nm:6s}"," | ".join(f"b/se {(Z[:,i,j].mean()-Tr[j])/np.nanmean(Z[:,i,J+j]):6.2f} b/sd {(Z[:,i,j].mean()-Tr[j])/Z[:,i,j].std():6.2f} sd/now {Z[:,i,j].std()/Z[:,0,j].std():.3f} max {Z[:,i,j].max():.3f}" for j in range(J)),f"| conv {Z[:,i,-2].mean():.2f} floor {np.median(Z[:,i,-1]):.1e} runaway {(Z[:,i,:J]>.5).any(1).sum()}")
