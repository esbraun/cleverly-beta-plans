"""Paired design combinations. Run inside each worktree."""
from pathlib import Path
import json, warnings, runpy, itertools
import cleverly as c
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.estimators.serialize import dumps,loads
tree=Path.cwd()
print(tree.name,Path(c.__file__).relative_to(tree))
t=runpy.run_path(str(tree.parent/'tmle/tests/unit/test_constant_arm_any_outcome.py'))
warnings.filterwarnings('ignore')
records={}
for fixed in (True,False):
    for strata,cluster,weights,missing in itertools.product([False,True],repeat=4):
        key=''.join(str(int(b)) for b in (fixed,strata,cluster,weights,missing))
        d=t['frame'](5.)
        i=np.arange(len(d))
        fields={}
        opts={'n_folds':2}
        if not fixed:d.loc[d.A==0,'Y']=d.W.abs()+1.
        if strata:fields['strata']='V'
        if cluster:
            d['site']=i//5
            fields['id']='site'
        if weights:
            d['weight']=1.+(i%3)/3
            fields['weights']='weight'
            if fixed:
                d.loc[i%17==0,'weight']=0
                d.loc[(i%17==0)&(d.A==0),'Y']=8.
        if missing:
            d['D']=(i%11!=0).astype(int)
            d.loc[d.D==0,'Y']=np.nan
            fields['delta']='D'
            opts['missingness_learner']=LogisticRegression()
        if strata+cluster+weights+missing<=1 or all((strata,cluster,weights,missing)):
            opts['n_bootstrap']=10
        def attempt():
            fit=t['point'](d,('att','ey1'),options=opts,**fields)
            def record(result):
                return {k:[e.psi.hex(),e.inference,e.support.label,e.support.row,*([float(e.std_error).hex(),*[float(v).hex() for v in e.ci]] if e.supplies_inference else [])] for k,e in result.estimates.items()}
            r=record(fit)
            assert record(loads(dumps(fit)))==r
            if 'n_bootstrap' in opts:assert fit.bootstrap.n_failed==0
            if tree.name=='tmle':
                assert t['held'](fit)=={k for k in r if k.startswith('att') and fixed}
            return r
        try:records[key]=attempt()
        except Exception as exc:
            print(key,type(exc).__name__,str(exc)[:180])
            records[key]=type(exc).__name__
        else:print(key,"pass",len(records[key]),"bootstrap" if 'n_bootstrap' in opts else "")
Path(__file__).with_name('options-'+tree.name+'.json').write_text(json.dumps(records,indent=1),newline='\n')
