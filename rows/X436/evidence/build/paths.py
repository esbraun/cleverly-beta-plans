import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from tests.unit import test_positive_observations as test
from tests.unit import test_replicate_weights as rw
warnings.simplefilter("ignore")

def verify(items,w):
    for name,e in items.items():
        assert e.positive_count==np.count_nonzero(w),(name,e.positive_count)
        np.testing.assert_array_equal(e.influence_curve[w==0],0)

def save(z):
    copy=loads(dumps(z))
    verify(copy.estimates,copy.data.weights)
    for name,e in z.estimates.items():
        assert copy.estimates[name].variance==e.variance
        assert copy.estimates[name].inference==e.inference

def point(features):
    f=rw._point_frame(48,12,74360546)
    f.loc[f.index%11==0,"wt"]=0
    f["s"]=f.psu%2
    if 'missing' in features:
        f.loc[f.index%9==1,'y']=np.nan
    lr=LogisticRegression(max_iter=500)
    kw={'id':'psu'} if 'clusters' in features else {}
    if 'missing' in features:
        f['delta']=f.y.notna().astype(int)
        kw['delta']='delta'
    if 'strata' in features:kw.update(strata=['s'])
    estimator=TMLE(n_folds=5,repeats=3 if 'repeat' in features else 1,n_jobs=1,
        random_state=74360547,simultaneous=False,outcome_learner=lr,treatment_learner=lr,
        missingness_learner=lr,n_bootstrap=3 if 'bootstrap' in features else 0)
    z=estimator.fit(f,outcome='y',treatment='a',covariates=['w1','s'],weights='wt',**kw).single()
    verify(z.estimates,z.data.weights)
    save(z)
    for draw in z.repeats:
        items,_=z.estimator.retarget(z.data,draw.nuisance,estimands=('ate',))
        verify(items,z.data.weights)
    print('point',features,'ok',flush=True)

for case in ('repeat','strata','clusters','missing','bootstrap','repeat clusters strata missing'):
    try:point(case)
    except Exception as e:print('error',case,type(e).__name__,str(e)[:230],flush=True)
for case in ({},{'engine':test.SDR},{'known':True},{'mixed':True},{'cluster':True,'mixed':True,'q':.85}):
    z=test.fit(80,**case)
    verify(z.estimates,z.data.weights)
    save(z)
    print('panel',case,'saved',flush=True)
    try:
        table=z.diagnostics.truncation_curve([.01]).to_frame()
        print('replay',len(table),flush=True)
    except Exception as e:print('replay error',type(e).__name__,str(e)[:180])
frame,design=rw._brr_frame(L=32,per=32,seed=74360548)
for mode in ('linearized','refit'):
    z=rw._fit(rw._tmle(replicate_variance=mode,estimands=['ate']),rw._data(frame,replicates=design))
    save(z)
    assert z["ate"].replicate.route == mode
    print('replicate',mode,z['ate'].inference)

