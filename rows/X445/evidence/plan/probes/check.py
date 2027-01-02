from replay import *
from cleverly.inference import results as R
from cleverly.estimators import TMLE
from tests.unit.test_policy_ratio_interval import _ix,_lr
from unittest.mock import patch
from itertools import product
import cleverly
def fit(d,mode=0,c=0,w=0,targets=(*names,'ate','par'),**opts):
    return TMLE(outcome_learner=opts.pop('learner',_ix()),treatment_learner=_lr(),missingness_learner=_ix(),
        cross_fit=bool(mode),repeats=3 if mode in (2,4) else 1,cv_evaluation=mode>=3,
        n_folds=5,random_state=1,simultaneous=False,estimands=targets,**opts).fit(
        d.assign(wt=np.where((np.arange(len(d))//(4 if c and mode>=3 else 1))%13,1.,0.)),
        delta='R',outcome='Y',treatment='A',covariates=['W'],id='Z' if c else None,weights='wt' if w else None).single()
def replay(a,active,**kw):
    v,g=zip(*active)
    m=next(x._mar for x in v if x._mar)
    b=calc(v,g,np.zeros((5,2)),np.zeros(2000,int),keys=range(len(v)))[0]
    return replace(a,_mar=replace(m,gross=b))
def gap(a,b):
    return max(np.abs(np.subtract([a.std_error,*a.ci],[b.std_error,*b.ci])))
if __name__=='__main__':
    print(cleverly.__file__.endswith('src/cleverly/__init__.py'))
    for j,mode,c,w in product([3,2],range(5),range(2),range(2)):
        try:
            f=fit(data(j,0)[0],mode,c,w,targets=('ey1','ey0','ate') if mode>=3 else (*names,'ate','par'))
            out=[]
            for key,ks,g in [('ey1',names[:1],[1]),('ate',names[:2],[1,-1]),('par',names[2:]+['ey0'],[1,-1])]:
                if key not in f.estimates: continue
                def make(): return f.contrast(lambda x:x@g,ks,gradient=lambda x:np.array(g,float))
                a=make()
                with patch.object(R,'_missing_contrast',replay): b=make()
                out.extend([gap(v,f[key]) for v in (a,b)])
                if not c and not w and mode in (0,3):
                    print(key,[(v.std_error,v.ci,v.interval_scale,v.components is not None,v._added) for v in (f[key],a,b)])
            print(j,mode,c,w,*['%.6g'%v for v in out],flush=True)
        except Exception as err: print(j,mode,c,w,type(err).__name__,str(err)[:135])
