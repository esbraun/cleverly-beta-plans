"""Backward hazard pass: change only held-out visit-two events; compare the training pseudo-outcomes of a fold."""
from common import *
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal import hazard_backward as hb
mode=sys.argv[1]; n=int(sys.argv[2]); D=int(sys.argv[3]); base_rate=float(sys.argv[4])
REC=[]
orig=hb.backward_pass
def spy(data,plan,initial,weight,cont,**kw):
    out=orig(data,plan,initial,weight,cont,**kw)
    if not kw.get("walk",True): REC.append((plan.label,out,weight))
    return out
hb.backward_pass=spy
def draw(s):
    r=np.random.default_rng(s); w=r.normal(size=n); a=r.binomial(1,ex(.8*w))
    h1=base_rate*np.exp(.8*np.clip(w,-3,3)+.3*a); y1=r.random(n)<h1
    l=r.binomial(1,ex(.5*w+.5*a)).astype(float)
    h2=base_rate*np.exp(.8*np.clip(w,-3,3)+.3*a+.9*l); y2=y1|(r.random(n)<h2)
    l=np.where(y1,np.nan,l)
    return pd.DataFrame(dict(W=w,A=a,Y1=y1.astype(int),L2=l,Y2=y2.astype(int)))
def fit(d,learner):
    REC.clear()
    return LTMLE({"t":1,"c":0},reference="c",horizons=[2],simultaneous=False,random_state=0,n_folds=2,survival_model="hazard",targeting="one_step",step_size=.01,
        outcome_learner=learner,pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],time_varying=[[],["L2"]])
def lr(): return DecisionTreeClassifier(random_state=0) if mode=="tree" else LogisticRegression()
for s in range(D):
    d=draw(s); r=fit(d,lr()); recs=list(REC); 
    e=r["ate_regimen[t vs c @ t=2]"]; R=r["risk_regimen[t @ t=2]"]
    print(s,"events",int(d.Y2.sum()),f"risk t {R.psi:.7f} ({R.plugin_std_error:.6f}) ate {e.psi:.7f} ({e.plugin_std_error:.6f}) {e.support.label if e.support else None}")
    if s<3:
        folds=r.nuisance.folds if hasattr(r,"nuisance") and hasattr(r.nuisance,"folds") else getattr(r,"folds",None)
        try: test=np.asarray(list(folds)[0][1])
        except Exception as x: print("folds?",x); break
        # ten times the held-out visit-two events among those still at risk
        d2=d.copy(); at=np.flatnonzero((d.Y1==0)&(d.Y2==0)); at=at[np.isin(at,test)]
        pick=np.random.default_rng(1).choice(at,int(9*d.Y2.sum()/2),replace=False); d2.loc[pick,"Y2"]=1
        r2=fit(d2,lr()); recs2=list(REC)
        train=np.setdiff1d(np.arange(n),test)
        for i,((lab,b,_),(lab2,b2,_)) in enumerate(zip(recs,recs2)):
            if i%2: continue  # the other fold trains on the changed rows
            p,q=b.panels[0],b2.panels[0]; keep=np.isin(p.rows,train)
            f=lambda z:getattr(z.inputs,"floor",None)
            fl=[getattr(f(z),"lower",.0005) for z in (b.panels[-1],b2.panels[-1])]
            if keep.sum()==0: continue
            same=np.array_equal(p.rows,q.rows)
            dp=np.abs(p.inputs.events[keep][:,1:]-q.inputs.events[np.isin(q.rows,train)][:,1:])
            m=p.inputs.events[keep][:,1:].mean()
            print("    ",lab,"visit-2 floor %.3g -> %.3g"%tuple(fl),"training pseudo-outcome: mean %.3g, largest change %.3g, mean change %.3g"%(m,dp.max(),dp.mean()))
