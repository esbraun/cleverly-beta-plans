"""Other kinds of fit, run once per library commit; prints every label so the two can be compared."""
import sys,json,warnings
warnings.simplefilter('ignore'); root,out=sys.argv[1:3]; sys.path[:0]=[root+'/src',root]
import cleverly,numpy as np; assert cleverly.__file__.startswith(root)
from cleverly.longitudinal import LTMLE
from tests.studies import point_survival_common as common
from tests.studies.curve_levels_replay import seed
law=common.THREE_ARM; O={}
def go(tag,n=2000,s=None,plans=None,data=None,**kw):
    a=dict(reference='arm0',outcome_learner=common.CellMeans('static',law),pseudo_learner=common.CellMeans('static',law),treatment_learner=common.CellProbabilities(),censoring_learner=common.CellMeans('retention',law),n_folds=1,simultaneous=False,max_iter=100,tol=1e-10,random_state=0)
    a.update(kw)
    try:
        d=law.container(law.draw(n,seed(0) if s is None else s)) if data is None else data
        r=LTMLE(plans or {'arm0':0,'arm1':1,'arm2':2},**a).fit(d)
    except Exception as e: O[tag]=f'{type(e).__name__}: {str(e)[:160]}'; return
    x={}
    for src,es in [('est',r.estimates),('rep',r.repeats[0].estimates)]:
        for k,e in es.items():
            x[src,k]=e.support.label
            if e.bootstrap is not None: x[src,k,'boot']=e.bootstrap.support.label
            for j,c in enumerate(e.components or ()): x[src,k,j]=c.support.label
    if r.simultaneous is not None: x['band']=r.simultaneous.support.label
    x['row']=next(iter(r.estimates.values())).support.row
    O[tag]={str(k):v for k,v in x.items()}
go('plain'); go('ref arm2',reference='arm2'); go('ref arm1',reference='arm1')
go('order',plans={'arm2':2,'arm0':0}); go('band',simultaneous=True); go('alpha .01',alpha=.01)
go('boot pct',n_bootstrap=60); go('boot bca',n_bootstrap=60,bootstrap_interval='bca')
go('isotonic',isotonic=True); go('split',n_folds=2); go('hazard',estimator='hazard') ; go('n1200',n=1200); go('n1700',n=1700,s=9);go('n4000',n=4000,s=9); go('n7000',n=7000,s=5)
go('rule to 2',plans={'arm0':0,'arm2':lambda *a,**k: np.full(2000,2)})
go('dyn',plans={'arm0':0,'dyn':lambda h: np.where(np.asarray(h)[:,0]>0,2,0)})
from cleverly.datasets import __name__ as _
try:
    raw=law.draw(2000,seed(0)); print(type(raw), getattr(raw,'columns',None))
except Exception as e: print(e)
json.dump(O,open(out,'w'),indent=1)
