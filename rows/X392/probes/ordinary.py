from reproduce import *
from cleverly.bases import Linear
from sklearn.linear_model import LogisticRegression
from collections import Counter

def fit(d,known,proj,learner,**kw):
    roles={k:kw.pop(k) for k in ("weights","cluster","replicates","missingness") if k in kw}
    if known: roles["treatment_probabilities"]={0:"p0",1:"p1"}
    study=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=("S",),**roles))
    m=Modifiers(["S"])
    opts=dict(outcome_learner=learner,cross_fit=False,random_state=392)|kw
    if not known: opts["treatment_learner"]=LogisticRegression()
    if proj:
        return study.identify(ConditionalContrast(m,scale="log_ratio",model=Linear(["S"]))).estimate(**opts)
    return study.identify(ConditionalContrast(m)).assess_score("S",computed_from=["S"],score_kind="external",scale="log_ratio",**opts)

def sample(i,n=600):
    rng=np.random.default_rng([392,i,1])
    v=rng.normal(size=n)
    a=rng.integers(2,size=n)
    return pd.DataFrame(dict(S=v,A=a,Y=rng.binomial(1,expit(-.5+.2*v+a*(.4+.3*v))),p0=.5,p1=.5))

def slope(z,proj):
    return list(z.estimates.values())[-1] if proj else z["calibration[S]"]

if __name__=="__main__":
    counts=Counter()
    for proj in (False,True):
        for known in (True,False):
            for i in range(30):
                with warnings.catch_warnings(record=True) as w:
                    try:
                        b=slope(fit(sample(i),known,proj,LogisticRegression()),proj)
                        counts[proj,known,b.support.label,b.inference]+=1
                        if i==0: print(proj,known,b.psi,b.ci,[x.category.__name__ for x in w])
                    except Exception as err:
                        counts[proj,known,type(err).__name__]+=1
                        if i==0: print(str(err)[:200])
    print(counts)
