"""Rev 2 in-memory routing test. Run from probes. Reuses rev 1's support-reason stand-in."""
import warnings
from sklearn.pipeline import Pipeline
from cleverly.learners import SuperLearner
from contextlib import redirect_stdout
from unittest.mock import patch
import rule as r
from rule import np, S, DRTMLE, M
from attack import compare, fitcase
from grid import Means
from cleverly.data import CausalData
from cleverly.estimators.drtmle import _uses_foldwise
from cleverly.exceptions import CapabilityError
from sklearn.linear_model import LogisticRegression, Ridge, LassoCV
from sklearn.dummy import DummyRegressor, DummyClassifier
from tests.studies import drtmle_foldwise as F, drtmle_foldwise_properties as P
from tests.studies import canonical_known_mechanism_drtmle as K, drtmle_one_wrong as L

v1=r.flexible
def revised(s,d):
    if _uses_foldwise(s.guard,s.cross_fit,s.reduced_crossfit): return ()
    return v1(s,d)

def simple(z,p):
    try:
        if not S.donsker(z): return False
        leaf=z
        while type(leaf) is Pipeline:
            leaf=leaf.steps[-1][1]
        if isinstance(leaf,(tuple,SuperLearner)): return False
        if getattr(type(leaf),'cleverly_learner_family',None) in ('parametric','donsker'):
            if not {'cleverly_learner_family','cleverly_design_columns'}<=vars(type(leaf)).keys():
                return False
            if leaf is z and type(leaf.cleverly_design_columns(p)) is not int: return False
        width=r.design_columns(z,p,0,indicators=False)
        return not width.lower_bound and width.total<=3
    except Exception:
        return False

def install():
    r.simple=simple
    r.flexible=revised
    r.install()

def read(s,d):
    a=S.classify(s,d,('ate',))
    item=S.support_for(a,'influence_curve',estimand='ate')
    return item.row,item.label

def defaults(data):
    for cf in (True,False):
        for known,d in enumerate(data):
            args={} if cf else {'cross_fit':False}
            bare=DRTMLE(**args)
            try: bare.fit(d)
            except CapabilityError as ex:
                assert "['att', 'atc']" in str(ex)
            else: raise AssertionError('expected binary default refusal')
            s=DRTMLE(estimands=('ate',),**args)
            if r.flexible is revised and cf:
                with patch.object(r,'flexible',v1):
                    if known: assert not s.guard_in_force(d)
                    else: assert read(s,d)[1]=='experimental'
                assert s.guard_in_force(d)==('Q','g')
                assert read(s,d)[1]==('experimental' if known else 'supported')
                print('default mutation caught',known)
            print('default',cf,known,'refused ATT/ATC, ATE',s.guard_in_force(d),read(s,d),
                  'v1',v1(s,d),'v2',revised(s,d))

def multi():
    f=K.law.sample(2000,36100,arms=3)
    for cf in (True,False):
        for kn in (False,True):
            d=CausalData.from_frame(f,outcome='Y',treatment='A',covariates=K.COVARIATES,
                                    treatment_probabilities=K.PROBABILITIES[3] if kn else None)
            s=DRTMLE(cross_fit=cf)
            names=s._resolve_estimands_for_data(d).estimands
            a=S.classify(s,d,names)
            item=S.support_for(a,'influence_curve',estimand='ate')
            print('three arms',cf,kn,names,s.guard_in_force(d),item.row,item.label)
            assert item.label==('supported' if cf and not kn else 'experimental')

def arrays(a,b,label=True):
    compare(a,b)
    for k in a.estimates:
        x,y=a.estimates[k],b.estimates[k]
        np.testing.assert_array_equal(x.influence_curve,y.influence_curve)
        assert (x.psi,x.ci,x.plugin_std_error)==(y.psi,y.ci,y.plugin_std_error)
        if label: assert x.support.label==y.support.label
    for arm,x in a.nuisance.outcome.arms.items():
        np.testing.assert_array_equal(x,b.nuisance.outcome.arms[arm])
    assert a.extra['drtmle'].guard_in_force==b.extra['drtmle'].guard_in_force

def main():
    warnings.simplefilter('ignore')
    f,_=M.draw('two','binary',1000,np.random.default_rng([991361,0,1000]))
    data=[CausalData.from_frame(f,outcome='Y',treatment='A',covariates=['V','W'],
          treatment_probabilities={0:'p0',1:'p1'} if k else None) for k in (False,True)]
    defaults(data)
    multi()
    for z in [Ridge(),LassoCV(),DummyRegressor(),DummyClassifier()]:
        print(type(z).__name__,r.simple(z,1),simple(z,1),r.design_columns(z,1).total+1)
        assert not r.simple(z,1) and simple(z,1)
    g=P.GROUPS['spline_qr']
    x,_=P._draw((('spline_qr',0,0),))
    tests={'registered':lambda:F.fit_cleverly(x,g.scenario,g.fits[0][3]),
           'known':lambda:K.fit_cleverly(K.law.sample(2000,361136),('Q','g')),
           'cubic':lambda:L.fit(L.draw_law_l(4000,361136),'q_wrong_g_known'),
           'estimated':lambda:fitcase('estimated_g'),
           'qr':lambda:fitcase('qr'),
           'pooled':lambda:fitcase('pooled')}
    def estimated_pooled():
        return DRTMLE(estimands=('ate',),random_state=0,simultaneous=False,
            outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),
            treatment_learner=LogisticRegression(C=np.inf,max_iter=2000),
            **(r.reduced('linear')|{'reduced_outcome_learner':Means(100)}),
            reduced_crossfit='pooled').fit(data[0]).single()
    tests['estimated_pooled']=estimated_pooled
    refs={k:job() for k,job in tests.items()}
    empty={k:fitcase(k,()) for k in ('qr','pooled')}
    install()
    defaults(data)
    multi()
    for k,job in tests.items():
        a=job()
        b=empty.get(k,refs[k])
        arrays(a,b,k not in ('estimated','estimated_pooled','qr'))
        if k=='qr':
            print('empty with unused tree',b.estimates['ate'].support.label)
            arrays(a,fitcase('cubic',()))
        e=a.estimates['ate']
        extra=a.extra['drtmle']
        print(k,extra.guard_in_force,extra.reduced_crossfit,e.psi,e.ci,
              refs[k].estimates['ate'].support.label,e.support.label,e.support.row,flush=True)
        if k.startswith('estimated'):
            assert e.support.label=='experimental'
            assert revised(a.estimator,a.data)==('qr',)
        if k=='registered':
            assert e.support.label=='supported' and e.support.row=='D11'
            with patch.object(r,'flexible',v1):
                assert read(a.estimator,a.data)[1]=='experimental'
    for cf in (False,True):
        for j in (9,10,14,15):
            f['id']=np.arange(len(f))%j
            def fit(guard):
                return DRTMLE(guard=guard,**r.reduced('tree'),outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),
                    cross_fit=cf,reduced_crossfit='pooled',n_folds=5,random_state=0,
                    estimands=('ate','ey0','ey1'),simultaneous=False).fit(
                    f,id='id',outcome='Y',treatment='A',covariates=['V','W'],treatment_probabilities={0:'p0',1:'p1'}).single()
            a=fit(('Q','g'))
            compare(a,fit(()))
            floors=(S.point_interval_floor(a.estimator,a.data),S.interval_floor(a.config.support_key))
            print('cluster',cf,j,floors,a.estimates['ate'].inference)
            assert floors==(10,10)
    print('all paired checks passed')

if __name__=='__main__':
    with open('routing2.txt','w',newline='\n') as h,redirect_stdout(h): main()
