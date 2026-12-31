import sys,os
sys.path.insert(0,os.getcwd())
import extend, inject
mode=sys.argv[1]
if mode=='probe': extend.observe_only()
elif mode=='on': inject.install(); inject.observe(True)
from tests.studies import learned_rule_fold_covariance as m
s=m.STUDY
k=('exceptional',350,m.PRIMARY_N)
def draw(k):
    x=m._sample(s,k)
    x.loc[771,['A','Y']]=[1.,0.]
    return x
def fit(k,x):return m._primary(s,k,x)
if mode=='probe':
    d=extend.fit(s.slug,k,dict(draw=draw,fit_one=fit))
    print(d)
    assert 'earlier' not in d
else:
    try:fit(k,draw(k))
    except RuntimeError as e:
        a=extend.withheld.held(e)
        print(mode,a.name,a.inference,a.psi,a.plugin_std_error)
