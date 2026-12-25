"""Hazard fits at horizons 1 and T where the first visit is rare: own floor per horizon (per-horizon solver, with the likelihood check) or the smallest over horizons (one-step walk). Tree hazards. The last argument divides the floor further, as a stress."""
import sys; from haz import *; from sklearn.tree import DecisionTreeClassifier; import cleverly.longitudinal.hazard as hm, guard2, dataclasses; K=float(sys.argv[7])
T=4; tg,n,h1,h2,a,b=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
ON=[False]; F=[5e-4]
def r(ev,N): return 5e-4 if ev<=0 else ev/N/(np.sqrt(ev)*max(1,np.log(ev)))
def fl(I,ts): return K*min([5e-4]+[r(I.events[I.observed==l,:t,j].sum(),I.at_risk[I.observed==l,:t].sum()) for t in ts for j in range(I.events.shape[2]) for l in (0,1)])
hm.HazardInputs.bounds=property(lambda s:(float(np.log(F[0]/(1-F[0]))),float(np.log(.9995/.0005))))
def clip(z,I): return dataclasses.replace(z,logits=np.clip(z.logits,*I.bounds))
raw=hm._secant_step; sph=guard2.solve; wc=hm.walk_curve; fh=hm.HazardState.from_hazards; S=[None]; H=[]
def solve(init,I,t,*k,**q): F[0]=fl(I,[t]) if ON[0] else 5e-4; H.append(F[0]); init=clip(init,I); return sph(init,I,t,*k,**q)
def walk(init,I,hs,*k,**q): F[0]=fl(I,hs) if ON[0] else 5e-4; H.append(F[0]); init=clip(init,I); q["max_steps"]=1000; s,f=wc(init,I,hs,*k,**q); S[0]=f.walk_loss_trace; return s,f
hm.solve_per_horizon=solve; hm.walk_curve=walk
for s in range(a,b):
    q=np.random.default_rng(s); w=np.clip(q.normal(size=n),-3,3); A=(q.random(n)<ex(w))*1.; d={"W":w,"A":A}; al=np.ones(n,bool); y=np.zeros(n)
    for t in range(1,T+1):
        e=al&(q.random(n)<np.minimum((h1 if t==1 else h2)*np.exp(.8*w+.3*A),.6)); y=np.where(e,1.,y); al&=~e; d[f"Y{t}"]=y.copy()
    o=[]
    for ON[0] in (False,True):
        hm._secant_step=guard2.step if ON[0] else raw; F[0]=1e-9 if ON[0] else 5e-4; H.clear(); S[0]=None
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            z=LTMLE({"t":1,"c":0},reference="c",horizons=[1,T],survival_model="hazard",targeting=tg,step_size=.01,n_folds=2,random_state=0,outcome_learner=DecisionTreeClassifier(random_state=0),treatment_learner=G(False),simultaneous=False).fit(pd.DataFrame(d),outcome=[f"Y{t}" for t in range(1,T+1)],treatment="A",baseline=["W"])
        o+=[round(z.estimates[f"risk_regimen[{k} @ t={t}]"].psi,6) for t in (1,T) for k in "tc"]+[float(all(x.hazard.converged for x in z.fits.values())),float(S[0] is not None and max(S[0])>S[0][0]*(1+1e-11))]
    print(s,*o,"%.1e"%min(H),flush=True)
