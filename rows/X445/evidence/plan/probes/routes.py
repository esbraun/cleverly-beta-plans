from check import *
from cleverly.estimators.serialize import loads,dumps
from cleverly.inference.multiplier import simultaneous_bands
from sklearn.linear_model import LinearRegression
d,Q,p,t=data(3,0)
def test(k,fn):
    try: print(k,fn(),flush=True)
    except Exception as ex: print(k,type(ex).__name__,str(ex)[:160])
def mean(f):
    a=hand(f,[.5,.5])
    return a.inference,a.psi,a.std_error,a._added,a._inherited_flag!=''
def other(f):
    keys=[k for k,v in f.estimates.items() if v.scale=='level'][:2]
    print(keys)
    for g in ([1,-1],[.5,.5]):
        a=f.contrast(lambda x:x@g,keys)
        print(g,a.inference,a._restored,a._added,a.std_error,bool(a._inherited_flag))
    return sum(v._mar is not None for v in f.estimates.values())
def bands(f):
    a=hand(f,[.5,.5])
    x=dict(a=a,b=f['ey0'])
    z=simultaneous_bands(x,band_scale='identity',random_state=1844529071)
    return z.critical_value,z.bands['a'],R.estimate_covariance(x,None)
def bt(f):
    a=hand(f,[.5,.5])
    return a.std_error,a.bootstrap.diagnostic,a.bootstrap.hidden_variance
def ret(f):
    v,_=f.estimator.retarget(f.data,f.nuisance,estimands=f.config.estimands)
    return R.smooth_contrast(v,lambda x:x.mean(),names[:2],n=len(d)).std_error
f=fit(d)
b=fit(d,n_bootstrap=4)
for mode in (0,1):
    with patch.object(R,'_missing_contrast',replay if mode else R._missing_contrast):
        for fn,obj in [(bt,b),(bands,f),(ret,f),(mean,loads(dumps(f)))]:
            test(fn.__name__,lambda:fn(obj))
test('constant',lambda:mean(fit(d.assign(Y=d.Y*0))))
test('arm',lambda:mean(fit(d.assign(Y=d.Y.mask(d.A==1),R=d.R*(1-d.A)))))
test('bounded',lambda:mean(fit(d.assign(Y=d.Y+.25*d.W),targets=names[:2],learner=LinearRegression(),q_bounds=(-1.,2.),family='gaussian')))
test('cvpar',lambda:fit(d,3))
from tests.unit.test_constant_level import _transform_fit
test('long',lambda:other(_transform_fit('long')))
test('rule',lambda:other(_transform_fit('rule')))
from tests.unit.test_continuous_survival import _window_fit
test('survival',lambda:other(_window_fit(d.assign(L=d.W,time=np.arange(len(d))%20+1.,event=d.Y.fillna(0)),15.)))
