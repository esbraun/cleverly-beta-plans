"""U from the initial and from the targeted hazards, held cells applied, against the move. m followers in the history, share ev of them with the event, more units there that the policy never sends."""
import sys; from base import *; import tr; from cleverly.longitudinal import hazard as H
class Bump(tr.Bump):
    def predict_proba(self,x):
        x=np.asarray(x); p=self.m.predict_proba(x)[:,1]
        if x.shape[1]>=3: p=p+self.d*(x[:,1]==0)
        return np.c_[1-p,p]
LAST={}; o=H._observed
def spy(state,inputs): LAST["s"]=state; return o(state,inputs)
H._observed=spy
def q1(h): p=np.where(np.asarray(h["W"])==1,.5,1.); return np.c_[1-p,p]
def q2(h): w=np.asarray(h["W"]); a=np.asarray(h["A1"]); p=np.where(a==0,.8*w,.5); return np.c_[1-p,p]
reg=DynamicRegimen("x",(Stochastic(q1,"a",density_kind="known"),Stochastic(q2,"b",density_kind="known")))
def go(m,ev,e0,e1,tl=.05):
    n=2000; g=np.random.default_rng(0); w=np.repeat([0,1],1000); a=np.r_[np.zeros(700),np.ones(300),np.zeros(m),np.ones(1000-m)].astype(int)
    k=round(ev*m); y=np.r_[g.binomial(1,e0,700),g.binomial(1,.05,300),np.ones(k),np.zeros(m-k),g.binomial(1,e1,1000-m)].astype(int)
    # nobody with W=1 and A1=0 is seen at visit 2: the survivors of the m are censored there by dropping them out of the policy (A2=2)
    b=np.where(a==1,g.integers(0,2,n),0); v=g.binomial(1,.18,n); c=np.where((w==1)&(a==0)&(y==0),0,1); d=pd.DataFrame(dict(W=w,A1=a,C1=1,A2=np.where(y,np.nan,b),C2=np.where(y,np.nan,c),Y1=y,Y2=np.where(c==0,np.nan,np.maximum(y,v))))
    E=[]; R=reg
    for D in (0.,.1):
        r=LTMLE({"x":R},horizons=[2],outcome_learner=Bump(D),treatment_learner=lr(),censoring_learner=DummyClassifier(),n_folds=1,random_state=0,simultaneous=False,survival_model="hazard",targeting="iterative").fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"],censoring=["C1","C2"]); e=next(iter(r.estimates.values())); E.append(e.psi)
        if D==0:
            U=z.read(r,d[["W"]].values)[0]; sl=H.path_slots(z.CAP["data"],z.CAP["list"],capped=False); vals=np.stack([p.values for p in sl.plans],2); q=np.asarray(sl.q[0]); miss=vals[:,0,:]==0
            st=LAST["s"]; UT=(q*st.survival[:,0,:]*miss).sum(1).mean(); ih=r.repeats[0].initial_hazards; UI=(q*(1-ih.hazards[:,0].sum(-1))*miss).sum(1).mean()
    print(f"followers {m} with event {ev}: U prototype {U[3]:.4f} B {U[4]:.2f} | initial {UI:.4f} targeted {UT:.4f} | move {(E[1]-E[0])/.1:.4f} {e.inference}",flush=True)
for a in ((1,1.,.05,.05),(5,1.,.05,.05),(20,1.,.05,.05),(20,0.,.6,.6),(20,0.,.05,.05),(20,.5,.05,.05),(20,.1,.3,.6),(100,.1,.3,.6),(100,.1,.1,.2),(300,.1,.3,.6)):
    try: go(*a)
    except Exception as x: print(a,type(x).__name__,str(x)[:200])
