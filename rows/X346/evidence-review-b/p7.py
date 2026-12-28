"""positional controls: identity method/estimator/question, custom provider, numbers vs shared, cost, own user policy"""
import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import tests.unit.test_settings_ownership as S; globals().update(vars(S))
import cleverly.learners._settled as Z, dataclasses
def t(name,f):
    try: print(name,'->',f(),flush=True)
    except BaseException as e: print(name,'!!',type(e).__name__,str(e)[:300],flush=True)
# case 'a users own method class' under sharing
def ctl():
    with pytest.MonkeyPatch.context() as p:
        share_as_before(p); p.setattr(Z,"settled",lambda e,m:e)
        r,c=CHANGED["a user's own method class"](); b=_refitted(r); c(); return b,_refitted(r)
t('own method class control',ctl)
# result.method vs estimator identity
r=CausalStudy(FRAME,design=POINT).identify(ATE()).estimate(**_point_settings())
t('method is est learner',lambda:(r.method.models.outcome_learner if hasattr(r.method,'models') else r.method.outcome_learner) is r.estimator.outcome_learner)
f=make_pipeline(StandardScaler(),Ridge())
t('frame evaluation arrow/nw',lambda:None)
# treat candidates generator/iterators
t('iter', lambda: own_copy(iter([1]),{}))
# concurrency: threads fitting the same estimator
from concurrent.futures import ThreadPoolExecutor
e=TMLE(estimands=("ate",),**_point_settings())
with ThreadPoolExecutor(4) as p:
    rs=list(p.map(lambda _:e.fit(FRAME,**ROLES).single(),range(8)))
print('threads',len({id(x.estimator.outcome_learner) for x in rs}),len({x.estimates['ate'].psi for x in rs}))
# generator shared between roles
g=np.random.RandomState(3)
def two(): 
    g=np.random.RandomState(3)
    return _point_fit(outcome_learner=RandomForestRegressor(5,random_state=g),treatment_learner=RandomForestClassifier(5,min_samples_leaf=30,random_state=g))[1]
a=_numbers(two())
with pytest.MonkeyPatch.context() as p:
    share_as_before(p); print('shared generator', a, _numbers(two()))
# RandomState as the estimator's own random_state
t('rs estimator',lambda:_numbers(_point_fit(random_state=np.random.RandomState(1))[1]))
t('gen estimator',lambda:_numbers(_point_fit(random_state=np.random.default_rng(1))[1]))
# dictionaries of settings held in hazard learners subclass w/ attrs
# learners in assessments: mutate a learner passed to assess? 
# saved-law
from cleverly.validation import FrozenReassignment
import inspect; print(inspect.signature(FrozenReassignment))
