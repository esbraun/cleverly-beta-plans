"""python edges.py. Attack width, floor, replay and support. No library writes."""
from attack import *
from rule import check, S, orig, old, guard, before, classify, declare
from sklearn.preprocessing import PolynomialFeatures, SplineTransformer
from sklearn.pipeline import make_pipeline
from grid import Shares
from cleverly.learners import GLM
from cleverly.estimators.drtmle import ReducedFit
from contextlib import redirect_stdout
from copy import copy

class Unknown(LinearRegression):
    cleverly_learner_family='donsker'
class FalseWidth(Unknown):
    cleverly_learner_family='donsker'
    def cleverly_design_columns(self,p): return -2

def inspect():
    warnings.simplefilter('ignore')
    print('undeclared cubic',simple(M.L.CubicLeastSquares(),1))
    declare()
    for z in [Unknown(),FalseWidth(),M.L.CubicLeastSquares(),GLM(interactions=2),
              make_pipeline(PolynomialFeatures(3),LinearRegression()),
              make_pipeline(PolynomialFeatures(4),LinearRegression()),
              make_pipeline(SplineTransformer(n_knots=5,degree=3),LinearRegression())]:
        print(type(z).__name__,simple(z,1),simple(z,2))
    for kind in ['estimated_g','estimated_cf','estimated_g_cap','cubic','empty']:
        try:
            r=fitcase(kind)
            e=r.estimates['ate']
            print(kind,'base',e.psi,e.ci,e.support.label)
        except Exception as ex:
            print(kind,'base',type(ex).__name__,str(ex)[:100])
            continue
        install()
        a=fitcase(kind)
        compare(a,r)
        v=a.estimates['ate']
        print('agrees',v.support.label,'saved',loads(dumps(a)).estimates['ate'].support.label,
              'refit',a.estimator.refit(a.data).estimates['ate'].support.label,
              'retarget',a.estimator.retarget(a.data,a.nuisance,estimands=('ate',))[0]['ate'].support.label,
              'rr',a.ratio('ey1','ey0').support.label)
        DRTMLE._check_drtmle=check
        S.classify=before
        S._in_sample_learners=orig
        DRTMLE.guard_in_force=old
    install()
    f,_=M.draw('two','binary',1000,np.random.default_rng([50100,1000]))
    opts=dict(outcome='Y',treatment='A',covariates=['V','W'],treatment_probabilities={0:'p0',1:'p1'})
    settings=dict(outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),
         random_state=0,g_bounds=(.01,.99),estimands=('ate','ey0','ey1'),simultaneous=False)
    for j in (9,10,14,15):
        f['id']=np.arange(len(f))%j
        for g in [('Q','g'),()]:
            r=DRTMLE(**settings,guard=g,**reduced('tree')).fit(f,id='id',**opts).single()
            print(j,g,S.point_interval_floor(r.estimator,r.data),S.interval_floor(r.config.support_key),
                 [(k,e.inference,round(e.psi,6)) for k,e in r.estimates.items()])
    r=fitcase('qr')
    print('D06',r.estimates['ate'].support.row,r.estimates['ate'].ci)
    for kind in ['qr','repeats','boot','companion']:
        r=fitcase(kind)
        print(kind,'rr',r.ratio('ey1','ey0').psi,'or',r.ratio('ey1','ey0',kind='or').psi,
          'delta',r.contrast(lambda y:y[0]-y[1],['ey1','ey0']).psi,
          'companion',ReducedFit.evaluation(r) is not None)
    for kind in ['qr','estimated_g']:
        r=fitcase(kind)
        s=copy(r.estimator)
        for k,v in reduced('linear').items(): setattr(s,k,v)
        try:
            e=s.retarget(r.data,r.nuisance,estimands=('ate',))[0]['ate']
            print(kind,'changed to simple',e.psi,e.support.label)
        except Exception as ex: print(kind,type(ex).__name__,str(ex)[:120])
    for kind in ['qr','estimated_g']:
        r=fitcase(kind)
        print(kind,'reference',r.estimates['ate'].psi)
        for name in ['placebo','random_common_cause','subset']:
            # Apply the real refuter, count every refit mode.
            routes=[]
            old_refit=DRTMLE.refit
            def track(s,d,*a,**kw):
                t=old_refit(s,d,*a,**kw)
                routes.append((len(d.outcome),t.extra['drtmle'].guard_in_force,t.estimates['ate'].psi,t.estimates['ate'].support.label))
                return t
            DRTMLE.refit=track
            try: refute(r,tests=[name],n_replicates=3,random_state=361)
            finally: DRTMLE.refit=old_refit
            print(name,routes)
if __name__=='__main__':
    with Path(__file__).with_name('edges.txt').open('w',newline='\n') as h,redirect_stdout(h): inspect()
