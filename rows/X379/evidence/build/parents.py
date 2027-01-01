"""Parent retention, forced losses, clone boundaries and group splits."""
import importlib,warnings
from unittest.mock import patch
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression as LR
from cleverly.learners import parametric as p,SuperLearner
from cleverly.estimators import TMLE
from cleverly import CausalStudy,PointTreatment,ATE
from cleverly.validation._learner_assessment import _refit,_shared_estimator,_frozen_options
from cleverly.inference.cluster_jackknife import leave_one_cluster_out
M=p.ParametricMechanism
boot=importlib.import_module("cleverly.inference.bootstrap")
original=boot._run_draws
solver=p.logistic_newton

def sample(seed,stress):
    g=np.random.default_rng(seed)
    x=g.normal(size=400)
    q=expit(-4+.1*x if stress else x)
    a=g.binomial(1,expit(x))
    return pd.DataFrame(dict(Q=q,A=a,Y=g.binomial(1,expit(x+a))))

def ensemble(d,groups=None):
    return SuperLearner([('null',DummyClassifier()),('poly',M())],task='classification',
        meta_learner='discrete',n_folds=3,random_state=0).fit(d[['Q']].values,d.A.values,groups=groups)

def run(d,kind,fault):
    calls=0
    retained={}
    def logged(design,call,*args,**kw):
        def record(draw):
            out=call(draw)
            retained[draw.replicate]=out['ate'][0]
            return out
        return original(design,record,*args,**kw)
    def injected(*args,**kw):
        nonlocal calls
        calls+=1
        first=1 if kind=='sl' else 2
        if (fault=='full' and len(args[1])==400) or (fault in ('drop','retry') and calls==first) or (fault=='drop' and calls==first+1):
            raise p.DataError("forced exhaustion")
        return solver(*args,**kw)
    with patch.object(p,'logistic_newton',injected),patch.object(boot,'_run_draws',logged),warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        if kind=='sl':
            sl=ensemble(d)
            info=sl.diagnostics_
            pred=sl.predict(d[['Q']].values[:1]).item()
            print(kind,fault,info.failed,info.cv_risk,pred,[x.category.__name__ for x in w])
            if fault!='compare': assert bool(info.failed)==(fault=='drop')
            return info.cv_risk,pred
        r=TMLE(estimands=('ate',),cross_fit=False,simultaneous=False,n_bootstrap=10,n_jobs=1,
            random_state=0,outcome_learner=LR(),treatment_learner=M()).fit(
            d,outcome='Y',treatment='A',covariates=['Q']).single()
        assert len(retained)==10-r.bootstrap.n_failed
        np.testing.assert_array_equal(list(retained.values()),r.bootstrap.draws['ate'])
        print(kind,fault,r['ate'].psi,r.bootstrap.n_failed,r['ate'].bootstrap.ci,[x.category.__name__ for x in w])
        return retained,r['ate'].psi

if __name__=="__main__":
    d=sample(0,False)
    for kind in ['sl','boot']:
        raw,x=run(d,kind,'raw')
        dropped,y=run(d,kind,'drop')
        recovered,z=run(d,kind,'retry')
        if kind=='sl':
            assert raw[0]==dropped[0]
            np.testing.assert_allclose(raw,recovered,rtol=0,atol=1e-10)
            assert abs(x-z)<1e-10 and x!=y
        else:
            assert x==y==z and len(dropped)==9
            assert all(raw[k]==v==recovered[k] for k,v in dropped.items())
            assert set(raw)==set(recovered)
        try: run(d,kind,'full')
        except p.DataError: print('full failure propagated')
        else: raise AssertionError(kind)
        run(sample(2,True),kind,'natural')

    groups=np.repeat(np.arange(100),4)
    sl=ensemble(d,groups)
    assert all(len(set(sl.folds_.assignment[groups==k]))==1 for k in range(100))
    print("groups intact")
    seen=[]
    fit=M.fit
    def spy(self,*args,**kw):
        seen.append((self,len(args[0])))
        return fit(self,*args,**kw)
    with patch.object(M,'fit',spy),warnings.catch_warnings():
        warnings.simplefilter('ignore')
        result=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=("Q",))).identify(ATE()).estimate(
            outcome_learner=LR(),treatment_learner=M(),cross_fit=False,random_state=1)
        refit=_refit(result,_shared_estimator(result,1.,7),seed=1,options=_frozen_options(result),replicate=0)
        assert refit['ate'].psi==result['ate'].psi
        keep=leave_one_cluster_out(groups,0)
        TMLE(estimands=("ate",),simultaneous=False,outcome_learner=LR(),treatment_learner=M(),cross_fit=False,random_state=1).fit(d.iloc[keep],outcome='Y',treatment='A',covariates=['Q'])
        assert seen[-1][1]==396 and len(seen)>=3 and len({id(a) for a,n in seen})==len(seen)
        print("assessment and deletion", [n for a,n in seen])
