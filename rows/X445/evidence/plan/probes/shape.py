from check import *
from check import _ix,_lr
from cleverly.estimators import DRTMLE
from sklearn.linear_model import LinearRegression
def adjusted(a,active,**kw):
    a=replay(a,active)
    return replace(a,components=None,bounds=(-1.,1.),skew_interval=False)
for j,w in product([2,3],[0,1]):
    d=data(j,0)[0]
    f=fit(d,3,w=w,targets=('ey1','ey0','ate'))
    with patch.object(R,'_missing_contrast',adjusted):
        a=hand(f,[1,-1])
        print('cv',j,w,gap(a,f['ate']),a.ci,f['ate'].ci,a.small_sample_df,f['ate'].small_sample_df)
for cls,kw in [(TMLE,dict(targeting='one_step')),(DRTMLE,dict(reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression()))]:
    f=cls(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),cross_fit=False,estimands=names[:2],random_state=1,simultaneous=False,**kw).fit(d,outcome='Y',treatment='A',covariates=['W'],delta='R').single()
    a=hand(f,[.5,.5])
    with patch.object(R,'_missing_contrast',replay):
        b=hand(f,[.5,.5])
    print(cls.__name__,a.std_error,b.std_error,b._added)
