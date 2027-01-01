from repro import *
from dataclasses import replace
from cleverly.inference._hidden import _full_levels
from scipy.stats import norm
warnings.filterwarnings("ignore")

def hard(u,x,b):
    L=np.repeat([0,1],[2800,28])
    a=(np.arange(len(L))%7==6).astype(int)
    w=((np.arange(len(L))//7)%100==1).astype(int)
    f=pd.DataFrame(dict(W=np.tile(w,2),L2=np.tile(L,2),B=np.repeat([1,0],len(L)),A=np.tile(a,2)))
    f["C1"]=f["C2"]=1
    f.loc[len(f)-1,"C2"]=0
    y=np.zeros(len(f))
    for j,k in enumerate((x,b)):
        y[np.flatnonzero((L+a==0)&(w==j))[:k]]=1
    y[np.flatnonzero(L*a)]=u
    y[-1]=np.nan
    f["Y"]=y
    rule=DynamicRegimen("mix",(1,lambda h:h["L2"]),rule_kind="known")
    r=LTMLE({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
        censoring_learner=LogisticRegression(),n_folds=1,random_state=387170011).fit(f,outcome="Y",
        treatment=["B","A"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
    return next(iter(r.estimates.values()))

def assess(e,first=False):
    a=e._before_level
    if a is None or not a.supplies_inference:
        return None
    r=a._record
    l=len(e._level_hits)
    groups=_full_levels(r,r,a.alpha,(1.,0.),(l,l))
    if not groups:
        return None
    c=r.final_score/r.population.weights.sum()
    z=norm.isf(a.alpha/2)
    m=np.logical_or.reduce([g[0] for g in groups])
    mass=sum(abs(c[m]))
    if len(r.population.nodes)==1:
        levels=np.unique(r.population.nodes[0].taken[m])
        mass=max(mass,np.average(r._policy(0)[:,levels].sum(axis=1),weights=r.population.weights))
    extra=max(mass/z,.5*np.linalg.norm(c[m]))
    if first: extra=sum(max(v,.25*sum(c[mask]**2))**.5 for mask,v in groups)
    return a,replace(a,variance=a.variance+extra**2),extra

if __name__=="__main__":
    for e in [fit(data(stream(2,3,2))).estimates["ey_regimen[rule]"],hard(0,42,0),hard(1,42,0)]:
        print(e.psi,e.inference,e._level_hits,e._before_level is not None)
        s=assess(e)
        if s: print(s[0].ci,s[1].ci,s[2])

def oracle(first=False):
    from scipy.stats import binom
    truth=54/2424
    out=np.zeros(7)
    for u in range(2):
        for x in range(18,76):
            for b in range(4):
                w=.5*binom.pmf(x,2376,42/2400)*binom.pmf(b,24,42/2400)
                e=hard(u,x,b)
                s=assess(e,first)
                if not s: continue
                a,t,h=s
                corrected=replace(a,psi=a.psi+(.5-u)*24/2424)
                full=replace(a,variance=a.variance+(24/2424/norm.isf(.025))**2)
                hit=lambda r:r.ci[0]<=truth<=r.ci[1]
                out+=w*np.array([1,hit(a),hit(t),hit(corrected),hit(full),np.ptp(a.ci),np.ptp(t.ci)])
    print(out)
