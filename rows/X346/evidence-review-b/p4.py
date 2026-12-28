import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import mut
import tests.unit.test_settings_ownership as S; globals().update(vars(S))
# nested study-level fits: two kept results of nested fits share?
kept=[]
inner=Ridge()
shared_effect=[]
class Nested(LinearRegression):
    def fit(self,X,y,sample_weight=None):
        kept.append(_point_fit(outcome_learner=self.__class__.held)[1]); return super().fit(X,y,sample_weight)
Nested.held=inner
CausalStudy(FRAME,design=POINT).identify(ATE()).estimate(**{**_point_settings(outcome_learner=Nested(),missingness_learner=inner),"cross_fit":True,"n_folds":2})
print('nested share', len(kept), kept[0].estimator.outcome_learner is inner, len({id(k.estimator.outcome_learner) for k in kept}))
# progress callback in refute keeps fits
_,r=_point_fit()
got=[]
def cb(p): got.append(r.estimator.refit(r.data,random_state=0))
refute(r,estimand="ate",tests=("placebo",),n_replicates=3,random_state=1,progress=cb)
print('callback', len(got), len({id(g.estimator.outcome_learner) for g in got}))
if len(got)>1:
    b=_numbers(got[1].estimator.refit(got[1].data,random_state=0)); got[0].estimator.outcome_learner.set_params(alpha=1e6)
    print(b,_numbers(got[1].estimator.refit(got[1].data,random_state=0)))
