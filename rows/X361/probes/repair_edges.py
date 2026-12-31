"""Run python repair_edges.py. Two mutation checks from edges.py, in memory only."""
from attack import *
from rule import S, flexible
import importlib
from cleverly.exceptions import DataError
from cleverly.data.known_mechanism import divides_by_declaration
from copy import copy
from contextlib import redirect_stdout

install()
tm=importlib.import_module("cleverly.estimators.tmle")
floor=S.point_fit_floor_family
def route_floor(s,d):
    if isinstance(s,DRTMLE) and flexible(s,d) and divides_by_declaration(d):
        return None
    return floor(s,d)
S.point_fit_floor_family=tm.point_fit_floor_family=route_floor

def signature(s,d):
    return (s.guard,s.guard_in_force(d),s.reduction,s._foldwise(d),flexible(s,d),divides_by_declaration(d))
nuis=DRTMLE._nuisances
def stamped(s,data,*a,**kw):
    n,e=nuis(s,data,*a,**kw)
    object.__setattr__(n,'_route',signature(s,data))
    return n,e
DRTMLE._nuisances=stamped
target=DRTMLE._retarget_detailed
def check_route(s,data,nuisance,*a,**kw):
    if getattr(nuisance,'_route',None)!=signature(s,data):
        raise DataError('The cached DR-TMLE construction differs. Fit again.')
    return target(s,data,nuisance,*a,**kw)
DRTMLE._retarget_detailed=check_route

def run():
    warnings.simplefilter('ignore')
    f,_=M.draw('two','binary',1000,np.random.default_rng([50100,1000]))
    for j in (9,10,14,15):
        f['id']=np.arange(len(f))%j
        def clustered(g):
            return DRTMLE(guard=g,**reduced('tree'),outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),
                 random_state=0,g_bounds=(.01,.99),estimands=('ate','ey0','ey1'),simultaneous=False
                 ).fit(f,id='id',outcome='Y',treatment='A',covariates=['V','W'],treatment_probabilities={0:'p0',1:'p1'}).single()
        r=clustered(('Q','g'))
        compare(r,clustered(()))
        print(j,S.point_interval_floor(r.estimator,r.data),S.interval_floor(r.config.support_key),
             [(k,e.inference,round(e.psi,6)) for k,e in r.estimates.items()])
    for kind in ['qr','estimated_g','cubic','foldwise','repeats','boot','band','multi','natural']:
        r=fitcase(kind)
        s=copy(r.estimator)
        print(kind,r.estimates[next(iter(r.estimates))].support.label)
        if kind in ['qr','estimated_g','cubic']:
            for k,v in reduced('tree' if kind=='cubic' else 'linear').items(): setattr(s,k,v)
            try: s.retarget(r.data,r.nuisance,estimands=('ate',))
            except DataError as ex: print('caught',ex)
            else: raise AssertionError
    for known in [False,True]:
        for guard in [(),('Q',),('g',),('Q','g')]:
            s=DRTMLE(**reduced('s100'),guard=guard,cross_fit=False,simultaneous=False,
                random_state=0,outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),
                treatment_learner=LogisticRegression(C=np.inf,max_iter=2000),estimands=('ate',))
            r=s.fit(f,outcome='Y',treatment='A',covariates=['V','W'],
                treatment_probabilities={0:'p0',1:'p1'} if known else None).single()
            e=r.estimates['ate']
            print(known,guard,r.extra['drtmle'].guard_in_force,e.psi,e.ci,e.support.label,e.support.row)
if __name__=='__main__':
    with Path(__file__).with_name('repaired.txt').open('w',newline='\n') as h,redirect_stdout(h): run()
