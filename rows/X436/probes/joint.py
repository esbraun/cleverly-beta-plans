import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from cleverly.interventions import JointPolicy, ModifiedPolicy
from cleverly.validation import refute, planned_refits
from sklearn.linear_model import LogisticRegression

def one(a,h):
    return np.ones(len(a))

def example(seed=74360501):
    n=600
    r=np.random.default_rng(seed)
    a,b=r.binomial(1,.18,(2,n))
    w,d=r.normal(size=(2,n))
    y=r.binomial(1,1/(1+np.exp(-(.3*w+.4*a+.3*b+.2*d))))
    f=pd.DataFrame(dict(A=a,B=b,W=w,D=d,Y=y))
    change=ModifiedPolicy('one',apply=one,policy_kind='known')
    pol=JointPolicy('both',components={'A':change,'B':change},policy_kind='known')
    lr=LogisticRegression(max_iter=500)
    z=TMLE(policies=[pol],ratio='classifier',outcome_learner=lr,treatment_learner=lr,
           cross_fit=False,simultaneous=False,random_state=seed).fit(
        f,outcome='Y',covariates=['W'],treatment=['A','B','D'],continuous_treatment=['D']).single()
    print(z.estimates)
    from math import comb
    def miss(count): return comb(n-int(count),80)/comb(n,80)
    print("miss joint with both flags present",miss((a*b).sum())-miss(a.sum())-miss(b.sum())+miss((a|b).sum()))
    for j in range(100):
        s=seed+1+j
        child=int(np.random.SeedSequence([s,5]).spawn(1)[0].generate_state(1)[0])
        rows=np.random.default_rng(child).choice(n,80,replace=False)
        if (a*b)[rows].sum() or not (a[rows].sum() and b[rows].sum()): continue
        print(s,(a*b).sum(),a[rows].sum(),b[rows].sum())
        kw=dict(estimand=next(iter(z.estimates)),tests=('random_common_cause',),sample_limit=80,random_state=s,n_replicates=3)
        print(planned_refits(z,**kw))
        out=refute(z,**kw)
        print(out.sample,out.tests[0].values)
        assert child==out.sample.seed
        full=set(zip(a,b))
        part=set(zip(a[rows],b[rows]))
        print("lost",full-part)
        assert full-part=={(1,1)}
        prediction=1/(1+np.exp(-(.3*w[rows]+.7+.2*d[rows])))
        print("conditional mean",prediction.mean(),"gap / diagnostic SE",
              (out.sample.baseline_estimate-prediction.mean())/out.sample.baseline_std_error)
        for value in (.2,.8):
            alt=np.where(a*b,value,1/(1+np.exp(-(.3*w+.4*a+.3*b+.2*d))))
            assert np.all(alt[rows]==(1/(1+np.exp(-(.3*w+.4*a+.3*b+.2*d))))[rows])
        print("same sample likelihood, policy values .2 and .8")
        from unittest.mock import patch
        from cleverly.exceptions import DataError
        from cleverly.validation._sampled_refute import check_sample
        def guard(data,idx):
            x=np.asarray(data.treatment_components)[:,:2]
            keep=np.asarray(data.weights)>0
            lost=set(map(tuple,x[keep]))-set(map(tuple,x[idx][keep[idx]]))
            if lost & {(1,1)}:
                raise DataError("Sample lost (1, 1). Ask for a larger sample.")
            return check_sample(data,idx)
        for call,module in [(planned_refits,'_planned_refits'),(refute,'refute')]:
            with patch('cleverly.validation.'+module+'.check_sample',guard):
                try: call(z,**kw)
                except DataError as exc:
                    assert str(exc)=="Sample lost (1, 1). Ask for a larger sample."
                    print(module,exc)
                else: raise AssertionError(module)
        break

if __name__=='__main__': example()
