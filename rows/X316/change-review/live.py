"""Labels of every estimate on real refits of the recorded draws; run once per library commit."""
import sys,json,warnings,dataclasses,time
warnings.simplefilter('ignore')
root,lo,step,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
sys.path[:0]=[root+'/src',root]
import cleverly; assert cleverly.__file__.startswith(root)
from cleverly.longitudinal import LTMLE
from tests.studies import point_survival_common as common
from tests.studies.curve_levels_replay import seed
law=common.THREE_ARM
def rec(e):
    s=e.support
    d=dict(psi=float(e.psi).hex(),se=float(e.std_error).hex(),ci=[float(x).hex() for x in e.ci],p=float(e.pvalue).hex() if e.pvalue is not None else None,label=s.label,reason=s.reason,ev=list(s.evidence),row=s.row,kind=getattr(e,'inference',None) and str(e.inference))
    if e.components: d['comp']=[rec(c) for c in e.components]
    return d
with open(out,'w') as f:
    for i in range(lo,1600,step):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            r=LTMLE({'arm0':0,'arm1':1,'arm2':2},reference='arm0',outcome_learner=common.CellMeans('static',law),pseudo_learner=common.CellMeans('static',law),treatment_learner=common.CellProbabilities(),censoring_learner=common.CellMeans('retention',law),n_folds=1,simultaneous=False,max_iter=100,tol=1e-10,random_state=0).fit(law.container(law.draw(2000,seed(i))))
        f.write(json.dumps(dict(i=i,est={k:rec(v) for k,v in r.estimates.items()},rep={k:rec(v) for k,v in r.repeats[0].estimates.items()},warn=sorted(str(x.message) for x in w)))+'\n')
