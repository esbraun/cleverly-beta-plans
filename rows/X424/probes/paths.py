"""Surface checks, including nonzero examples. No study keys."""
from unittest.mock import patch
import runpy,warnings
import numpy as np
import surface as x
from surface import s
from cleverly.estimators import AdaptiveIPTW,CTMLE,DRTMLE
from cleverly.inference.delta import Transform

x.trace=True
warnings.simplefilter('ignore')
with x.candidate(),patch.object(s,'bind',x.bind):
    runpy.run_path(str(__import__('pathlib').Path(__file__).with_name('oracle.py')))
for name,route in [('few','plain'),('ref_p2','plain'),('complete','plain'),('complete','fold'),
                   ('few','strata'),('few','stack'),('few','repeat'),('few','id'),
                   ('few','reverse'),('few','weight'),('few','scaled')]:
    base=s.fit(name,5 if name=='few' else 8,route)[0]['paf']
    with x.candidate():
        f=s.fit(name,5 if name=='few' else 8,route)[0]
        e=f['paf']
        print(name,route,base.ci,e.ci,base.std_error,e.std_error,len(x.log))
        np.testing.assert_allclose(s.loads(s.dumps(f))['paf'].ci,e.ci)
        assert base.psi==e.psi
        if name=='few' and route=='plain':
            m=s.res.transform_estimate(e,Transform('twice',lambda u:2*u,lambda u:u/2,lambda u:2))
            print('mapped',e._contrast.bound,m._contrast.bound)
            assert m._contrast.bound==4*e._contrast.bound
from cleverly.exceptions import CapabilityError
from sklearn.linear_model import LinearRegression
for cls,kw,missing in ((AdaptiveIPTW,{'form':'one_step'},1),(AdaptiveIPTW,{},1),
                        (CTMLE,{},0),(DRTMLE,{},0),(DRTMLE,{},1),(CTMLE,{},1),
                        (CTMLE,dict(strategy='oat',oat_design='per_arm'),1)):
    if cls==DRTMLE: kw=dict(reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression())
    d,_=s.sample('ordinary',9)
    if not missing: d=d.dropna().reset_index(drop=True)
    with x.candidate():
        try:
            f=cls(outcome_learner=s.c.ix(),treatment_learner=s.c.lr(),missingness_learner=s.c.ix(),
                  simultaneous=False,cross_fit=False,random_state=9,estimands=('ate','par','paf'),**kw).fit(
                d,delta='R' if missing else None,treatment='A',outcome='Y',covariates=['W']).single()
        except CapabilityError as err:
            print(cls.__name__,str(err)[:155])
            assert missing and cls in (CTMLE,DRTMLE) and not kw.get("strategy") and "missing outcomes" in str(err)
            continue
        e=f['paf']
        print(cls.__name__,kw,e.inference,e.plugin_interval,len(x.log))
        assert x.log
