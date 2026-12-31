from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
import numpy as np
import warnings,sys
from tests.unit.test_adaptive_iptw_truncation import _estimator,make_missing_outcome_binary
from cleverly.estimators.serialize import dumps, loads
warnings.simplefilter('ignore')
for missing in [False, True]:
    d=make_missing_outcome_binary(2000 if "--known" in sys.argv else 400,seed=4)[0]
    if not missing:d=d.dropna().reset_index(drop=True)
    d['weights']=np.where(d.W1>0,2.,1.)
    d['group']=np.arange(len(d))//4
    d['stratum']=(d.W2>0).astype(int)
    for form in ['one_step','targeted']:
        for role,kw in [('plain',{}),('weights',dict(weights='weights')),('clusters',dict(id='group')),('strata',dict(strata='stratum'))]:
            names=('ey_obs','ey0','par','paf')
            print(missing,form,role,end=' ')
            try:
                m=_estimator(estimands=names,form=form,n_bootstrap=3 if '--bootstrap' in sys.argv else 0)
                f=m.fit(d,outcome='Y',treatment='A',delta='Delta' if missing else None,**kw,**({'treatment_probabilities':np.full((len(d),2),.5),**({'mechanism_law':'target'} if role=='weights' else {})} if '--known' in sys.argv else {})).single()
                saved=loads(dumps(f))
                replay,_=m.retarget(f.data,f.nuisance,estimands=names)
                for k,e in f.estimates.items():
                    if not k.startswith(('par','paf')):continue
                    assert (e._contrast is not None)==(role!='clusters')
                    assert saved[k].support.label==e.support.label
                    for q in [saved[k],replay[k]]:
                        assert q.interval_scale==e.interval_scale
                        np.testing.assert_allclose(q._added,e._added)
                        np.testing.assert_allclose(q.influence_curve,e.influence_curve)
                print('OK',f['par'].inference,f['par'].bootstrap is not None)
            except Exception as e:print(type(e).__name__,str(e)[:150])
